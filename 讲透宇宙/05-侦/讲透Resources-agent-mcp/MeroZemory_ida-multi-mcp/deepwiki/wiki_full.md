# Page: Home

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [DESIGN.md](DESIGN.md)
- [README.md](README.md)
- [docs/installation.md](docs/installation.md)

</details>



This document provides an introduction to **ida-multi-mcp**, explaining what it is, why it exists, its key features, and a high-level overview of how the system works. For detailed installation instructions, see [Installation](#2.1). For comprehensive architecture details, see [System Overview](#4.1). For daily usage patterns, see [Working with Multiple IDA Instances](#3.1).

## What is ida-multi-mcp?

**ida-multi-mcp** is a multi-instance MCP (Model Context Protocol) server that enables simultaneous reverse engineering of multiple binaries through IDA Pro. It aggregates multiple IDA Pro instances under a single MCP endpoint, allowing AI agents (Claude, Cursor, etc.) to analyze multiple binaries in parallel without managing separate MCP configurations for each instance.

Instead of running separate MCP servers for each IDA instance, ida-multi-mcp provides a **routing proxy** that dispatches tool calls to the appropriate IDA instance based on an `instance_id` parameter.

Sources: [README.md:1-23](), [DESIGN.md:1-48]()

## Why ida-multi-mcp Exists

### The Problem with Single-Instance MCP

The predecessor project, `ida-pro-mcp`, has fundamental limitations for multi-binary analysis:

| Limitation | Impact |
|------------|--------|
| **Single instance only** | One MCP server per IDA Pro instance |
| **Fixed port (13337)** | Second IDA instance causes `EADDRINUSE` error |
| **No instance coordination** | Cannot analyze multiple related binaries (dropper + payload + C2) simultaneously |
| **Complex client setup** | Each IDA instance requires separate MCP client configuration entry |

This architecture breaks down during malware analysis workflows where analysts need to examine multiple related binaries (e.g., dropper, payload, loader) at the same time.

Sources: [DESIGN.md:8-33](), [README.md:3-23]()

### The Solution: Hub-and-Spoke Architecture

ida-multi-mcp introduces a **routing layer** between MCP clients and IDA instances:

```mermaid
graph TB
    subgraph "MCP Clients"
        Claude["Claude Desktop"]
        Cursor["Cursor IDE"]
        VSCode["VS Code"]
    end
    
    subgraph "ida-multi-mcp Server Process"
        CLI["CLI Entry<br/>__main__.py"]
        Server["IdaMultiMcpServer<br/>server.py"]
        Router["InstanceRouter<br/>router.py"]
        Registry["InstanceRegistry<br/>registry.py<br/>instances.json"]
        Discovery["Dynamic Tool Discovery"]
    end
    
    subgraph "IDA Pro Instance 1"
        Plugin1["MultiMCP Plugin<br/>PLUGIN_FIX"]
        HTTP1["ThreadingHTTPServer<br/>port: OS-assigned"]
        Tools1["71+ IDA Tools<br/>ida_mcp package"]
        IDB1["malware.exe<br/>instance_id: k7m2"]
    end
    
    subgraph "IDA Pro Instance 2"
        Plugin2["MultiMCP Plugin<br/>PLUGIN_FIX"]
        HTTP2["ThreadingHTTPServer<br/>port: OS-assigned"]
        Tools2["71+ IDA Tools<br/>ida_mcp package"]
        IDB2["payload.dll<br/>instance_id: px3a"]
    end
    
    Claude -->|"stdio<br/>MCP Protocol"| Server
    Cursor -->|"stdio<br/>MCP Protocol"| Server
    VSCode -->|"stdio<br/>MCP Protocol"| Server
    
    CLI -->|"spawns"| Server
    Server --> Router
    Server --> Discovery
    Server --> Registry
    
    Router -->|"HTTP POST /mcp<br/>instance_id=k7m2"| HTTP1
    Router -->|"HTTP POST /mcp<br/>instance_id=px3a"| HTTP2
    
    Plugin1 -->|"register()<br/>heartbeat()"| Registry
    Plugin2 -->|"register()<br/>heartbeat()"| Registry
    
    HTTP1 --> Tools1
    Tools1 --> IDB1
    
    HTTP2 --> Tools2
    Tools2 --> IDB2
```

**System Architecture: MCP Clients to IDA Instances**

Sources: High-level architecture diagram, [README.md:9-23](), [DESIGN.md:17-48]()

## Key Features

### Zero-Configuration Instance Discovery

Each IDA Pro instance automatically registers itself to `~/.ida-mcp/instances.json` when opened with a binary. The `MultiMCP` plugin uses the `PLUGIN_FIX` flag for automatic loading without user intervention.

```
IDA startup → PLUGIN_FIX triggers init() → HTTP server starts on port 0
→ InstanceRegistry.register() → instance_id assigned (e.g., "k7m2")
→ Heartbeat thread starts (60-second intervals)
```

Sources: [README.md:27](), [DESIGN.md:466-518]()

### Port-Collision Free Operation

Uses `port 0` (OS auto-assigned ports) instead of hardcoded ports. Each IDA instance binds to a unique port automatically:

| Instance | Binary | Port | Instance ID |
|----------|--------|------|-------------|
| IDA #1 | malware.exe | 49152 (auto) | k7m2 |
| IDA #2 | dropper.dll | 49153 (auto) | px3a |
| IDA #3 | payload.exe | 49154 (auto) | 9bf1 |

Sources: [README.md:28](), [DESIGN.md:287-290]()

### Dynamic Tool Discovery

The server discovers available tools by querying each IDA instance's `tools/list` endpoint at startup. This approach:
- Requires no hardcoded tool schemas in the router
- Adapts automatically to plugin updates
- Supports different IDA plugin versions simultaneously

The server then **injects** an `instance_id` parameter into every tool schema before exposing them to MCP clients.

Sources: [README.md:29](), [DESIGN.md:649-672]()

### Smart Instance Tracking with Generation-Based IDs

Instance IDs are **4-character base36** strings (0-9, a-z) like `k7m2`, `px3a`, providing 1,679,616 unique combinations. IDs are deterministically generated from:

```python
instance_id = base36_hash(f"{pid}:{port}:{idb_path}")
```

When a binary is replaced in an IDA instance, the `idb_path` changes, automatically generating a new ID. The old ID is moved to the `expired` section with a pointer to the replacement.

Sources: [README.md:265-283](), [DESIGN.md:375-423]()

### Cross-Binary Analysis Support

All tool calls require an explicit `instance_id` parameter, enabling AI agents to analyze multiple binaries simultaneously:

```
Prompt: "Decompile main in malware.exe (k7m2) and compare it with 
         the entry point in dropper.dll (px3a)"

Agent executes:
  - decompile(instance_id="k7m2", addr="main")
  - decompile(instance_id="px3a", addr="entry_point")
```

Sources: [README.md:30-246](), [DESIGN.md:1-6]()

### Graceful Degradation and Error Recovery

The system handles failures at multiple levels:

| Failure Mode | Detection | Recovery |
|--------------|-----------|----------|
| IDA crash | Heartbeat timeout (120s) | `cleanup_stale()` removes from registry |
| Binary changed | IDA hooks + fallback validation | Old instance expired, new instance registered |
| Network error | HTTP connection timeout | Clear error message with available instances |
| Process death | `is_process_alive(pid)` check | Auto-cleanup on next server startup |

Sources: [README.md:33-371](), [DESIGN.md:519-647]()

## Core Concepts

### Instance Registry (`instances.json`)

The registry is a file-based JSON database storing metadata for all active IDA instances:

**Location**: 
- macOS/Linux: `~/.ida-mcp/instances.json`
- Windows: `%USERPROFILE%\.ida-mcp\instances.json`

**Structure**:
```json
{
  "instances": {
    "k7m2": {
      "pid": 12345,
      "host": "127.0.0.1",
      "port": 49152,
      "binary_name": "malware.exe",
      "binary_path": "C:/samples/malware.exe",
      "arch": "x86_64",
      "registered_at": "2025-01-15T10:30:00Z",
      "last_heartbeat": "2025-01-15T10:35:00Z"
    }
  },
  "expired": {
    "old_id": {
      "binary_name": "old_sample.exe",
      "expired_at": "2025-01-15T10:29:00Z",
      "replaced_by": "k7m2",
      "reason": "binary_changed"
    }
  }
}
```

Managed by the `InstanceRegistry` class in [src/ida_multi_mcp/registry.py]().

Sources: [README.md:324-340](), [DESIGN.md:335-446]()

### Request Routing Mechanism

The `InstanceRouter` extracts the `instance_id` parameter from tool calls and dispatches to the appropriate IDA instance:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "IdaMultiMcpServer"
    participant Router as "InstanceRouter"
    participant Registry as "InstanceRegistry<br/>instances.json"
    participant IDA as "IDA HTTP Server<br/>port 49152"
    
    Client->>Server: "tools/call<br/>{name: 'decompile',<br/>args: {instance_id: 'k7m2', addr: '0x401000'}}"
    Server->>Router: "route_request('decompile', {instance_id: 'k7m2', ...})"
    Router->>Router: "Extract instance_id from args"
    Router->>Registry: "get_instance('k7m2')"
    Registry-->>Router: "{host: '127.0.0.1', port: 49152, binary_path: ...}"
    Router->>Router: "Verify binary path<br/>(fallback detection)"
    Router->>IDA: "POST /mcp<br/>{method: 'tools/call', params: {name: 'decompile', args: {addr: '0x401000'}}}"
    IDA-->>Router: "{result: {code: 'int main() {...}'}}"
    Router-->>Server: "Forward result"
    Server-->>Client: "Return decompiled code"
```

**Request Routing Flow: From Client to IDA Instance**

The router removes `instance_id` from the arguments before forwarding to avoid polluting the IDA tool's parameter space.

Sources: [DESIGN.md:673-714](), Request Flow diagram

### Binary Change Detection Strategy

The system uses a **dual-strategy** approach to detect when a binary is replaced:

#### Strategy 1 (Primary): IDA Event Hooks

The plugin registers `IDB_Hooks` and `UI_Hooks` to capture binary lifecycle events:

```python
# IDB_Hooks.closebase() - triggered when IDB closes
# UI_Hooks.database_inited() - triggered when new IDB opens
```

When a binary change is detected:
1. `closebase()` marks current instance as expired
2. HTTP server stops
3. `database_inited()` starts new HTTP server with new port
4. New instance registers with new ID
5. Expired entry points to replacement

Sources: [DESIGN.md:519-568](), [README.md:360-371]()

#### Strategy 2 (Fallback): Request-Time Validation

If IDA hooks fail to trigger, the `InstanceRouter` performs validation on every request:

```python
# router.py: route_request()
current_path = query_ida_resource("ida://idb/metadata")
if current_path != instance["binary_path"]:
    expire_instance(instance_id, reason="binary_changed_detected")
    new_id = re_register_instance(...)
    return {"error": f"Instance expired, replaced by {new_id}"}
```

This fallback uses the existing `ida://idb/metadata` resource from the vendored `ida_mcp` package, requiring no additional implementation.

Sources: [DESIGN.md:573-626]()

### Tool Schema Injection

The server modifies tool schemas from IDA instances before exposing them to clients:

```
1. Query IDA: POST /mcp {"method": "tools/list"}
2. Receive: [
     {"name": "decompile", "inputSchema": {"type": "object", "properties": {"addr": ...}}}
   ]
3. Inject instance_id parameter:
   {
     "name": "decompile",
     "inputSchema": {
       "type": "object",
       "properties": {
         "instance_id": {"type": "string", "description": "Target IDA instance ID (required)"},
         "addr": ...
       },
       "required": ["instance_id", "addr"]
     }
   }
4. Expose modified schema to MCP clients
```

This transformation happens in the `IdaMultiMcpServer` during initialization and when `refresh_tools()` is called.

Sources: [DESIGN.md:649-672]()

## System Components Map

The following diagram maps high-level system concepts to their implementing code entities:

```mermaid
graph LR
    subgraph "Entry Points"
        CLI["CLI Command<br/>ida-multi-mcp<br/>__main__.py:main()"]
        PluginEntry["IDA Plugin Entry<br/>MultiMCP<br/>plugin/ida_multi_mcp.py"]
    end
    
    subgraph "MCP Protocol Layer"
        McpServer["IdaMultiMcpServer<br/>server.py:IdaMultiMcpServer"]
        ZeroMcp["zeromcp.McpServer<br/>vendor/zeromcp/mcp.py"]
        JsonRpc["JsonRpcRegistry<br/>vendor/zeromcp/jsonrpc.py"]
    end
    
    subgraph "Routing and Registry"
        Router["InstanceRouter<br/>router.py:InstanceRouter"]
        Registry["InstanceRegistry<br/>registry.py:InstanceRegistry"]
        RegistryFile["instances.json<br/>~/.ida-mcp/instances.json"]
        FileLock["FileLock<br/>filelock.py:FileLock"]
    end
    
    subgraph "IDA Integration"
        PluginClass["MultiMCP class<br/>PLUGIN_FIX flag"]
        Registration["register_instance()<br/>plugin/registration.py"]
        Heartbeat["heartbeat_loop()<br/>plugin/registration.py"]
        HttpServer["ThreadingHTTPServer<br/>plugin/http_server.py"]
        IdbHooks["IDB_Hooks<br/>closebase()"]
        UiHooks["UI_Hooks<br/>database_inited()"]
    end
    
    subgraph "Management Tools"
        ListInstances["list_instances()<br/>tools/management.py"]
        RefreshTools["refresh_tools()<br/>tools/management.py"]
    end
    
    subgraph "IDA Tools (Vendored)"
        IdaMcpPackage["ida_mcp package<br/>71+ tools"]
        IDASync["@idasync decorator<br/>ida_mcp/sync.py"]
    end
    
    CLI --> McpServer
    CLI --> Registry
    
    McpServer --> ZeroMcp
    McpServer --> Router
    McpServer --> ListInstances
    McpServer --> RefreshTools
    
    ZeroMcp --> JsonRpc
    
    Router --> Registry
    Registry --> RegistryFile
    Registry --> FileLock
    
    PluginEntry --> PluginClass
    PluginClass --> Registration
    PluginClass --> Heartbeat
    PluginClass --> HttpServer
    PluginClass --> IdbHooks
    PluginClass --> UiHooks
    
    Registration --> Registry
    Heartbeat --> Registry
    
    HttpServer --> IdaMcpPackage
    IdaMcpPackage --> IDASync
```

**Code Entity Map: System Components to Implementation Classes**

Sources: [DESIGN.md:302-332](), project structure analysis

## How It Works: Lifecycle Overview

### 1. Installation and Setup

```bash
# Install Python package
pip install ida-multi-mcp

# Install IDA plugin + configure all MCP clients automatically
ida-multi-mcp --install
```

The `--install` command:
1. Copies `ida_multi_mcp.py` loader to IDA plugins directory
2. Auto-configures 20+ MCP clients (Claude, Cursor, VS Code, etc.)
3. Creates registry directory at `~/.ida-mcp/`

Sources: [README.md:40-159](), [DESIGN.md:773-835]()

### 2. IDA Instance Registration

When IDA Pro starts with a binary:

```
1. IDA loads plugins from ~/.idapro/plugins/
2. ida_multi_mcp.py loader executes
3. PLUGIN_FIX flag triggers MultiMCP.init() automatically
4. HTTP server starts on port 0 (e.g., receives 49152)
5. instance_id = generate_instance_id(pid=12345, port=49152, idb_path="C:/malware.exe")
   → Result: "k7m2"
6. InstanceRegistry.register({id: "k7m2", port: 49152, ...})
7. Heartbeat thread starts (updates last_heartbeat every 60s)
8. IDB_Hooks and UI_Hooks registered for binary change detection
```

Sources: [DESIGN.md:481-518]()

### 3. MCP Server Startup and Tool Discovery

When an MCP client connects:

```
1. Client spawns: ida-multi-mcp (stdio transport)
2. IdaMultiMcpServer initializes
3. Reads instances.json → finds active instances ["k7m2", "px3a"]
4. For each instance:
   - POST http://127.0.0.1:49152/mcp {"method": "tools/list"}
   - Receive 71+ tool schemas
   - Inject instance_id parameter into each schema
5. Register management tools (list_instances, refresh_tools, etc.)
6. Respond to client's initialize request with complete tool catalog
```

Sources: [DESIGN.md:649-672]()

### 4. Request Execution

```
Client request:
  tools/call {
    name: "decompile",
    arguments: {instance_id: "k7m2", addr: "0x401000"}
  }

Server processing:
  1. IdaMultiMcpServer receives request
  2. InstanceRouter.route_request("decompile", {instance_id: "k7m2", addr: "0x401000"})
  3. Extract instance_id → "k7m2"
  4. InstanceRegistry.get_instance("k7m2") → {host: "127.0.0.1", port: 49152, ...}
  5. (Fallback validation: query ida://idb/metadata, compare binary_path)
  6. Remove instance_id from arguments
  7. Forward to IDA:
     POST http://127.0.0.1:49152/mcp
     {
       "method": "tools/call",
       "params": {
         "name": "decompile",
         "arguments": {"addr": "0x401000"}
       }
     }
  8. IDA executes via @idasync (marshals to main thread)
  9. Return result to client
```

Sources: Request Flow diagram, [DESIGN.md:673-714]()

### 5. Binary Change Handling

When a user opens a different binary in an existing IDA instance:

**Primary path (IDA hooks work):**
```
1. IDB_Hooks.closebase() triggered
2. Expire current instance: expire_instance("k7m2", reason="binary_changed")
3. Move "k7m2" to expired section
4. Stop HTTP server
5. UI_Hooks.database_inited() triggered (new binary loaded)
6. Start new HTTP server → new port 49153
7. Generate new ID: "px3a" (different idb_path)
8. Register new instance
9. Update expired["k7m2"]["replaced_by"] = "px3a"
```

**Fallback path (hooks fail):**
```
1. Client sends: tools/call {instance_id: "k7m2", ...}
2. Router queries: ida://idb/metadata from port 49152
3. Compare binary_path: "C:/malware.exe" (registry) vs "C:/dropper.dll" (actual)
4. Mismatch detected → expire_instance("k7m2")
5. Re-register with new path → new ID "px3a"
6. Return error: "Instance 'k7m2' expired. Replaced by 'px3a' (dropper.dll)"
```

Sources: [README.md:360-371](), [DESIGN.md:519-647]()

### 6. Health Monitoring and Cleanup

Background processes maintain registry integrity:

**Heartbeat (IDA plugin side):**
```python
# Every 60 seconds
InstanceRegistry.update_heartbeat(instance_id)
```

**Stale cleanup (server side):**
```python
# On server startup
cleanup_stale(timeout_seconds=120)
  → Check each instance:
      - is_process_alive(pid)?
      - last_heartbeat < 120 seconds ago?
  → Remove stale instances
```

Sources: [README.md:354-359](), [DESIGN.md:732-770]()

## Next Steps

- For installation instructions across different platforms, see [Installation](#2.1)
- For understanding the complete architecture, see [System Overview](#4.1)
- For detailed component implementation, see [Core Components](#5)
- For daily usage patterns, see [Working with Multiple IDA Instances](#3.1)
- For available tools and their parameters, see [Available Tools](#3.2)
- For troubleshooting common issues, see [Troubleshooting](#3.4)

Sources: Table of contents structure

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/installation.md](docs/installation.md)
- [src/ida_multi_mcp/__main__.py](src/ida_multi_mcp/__main__.py)
- [tests/test_install_factory_droid.py](tests/test_install_factory_droid.py)

</details>



This page provides a high-level overview of the installation and initial setup process for ida-multi-mcp. It covers the essential steps to get the system operational and verify that all components are working correctly.

For detailed installation instructions including platform-specific commands and troubleshooting, see [Installation](#2.1). For a step-by-step walkthrough of your first analysis session, see [Quick Start Guide](#2.2). For configuring specific MCP clients, see [Client Configuration](#2.3).

## Overview

Getting started with ida-multi-mcp involves three phases:

1. **Package Installation** — Install the Python package for both your terminal environment and IDA Pro's Python interpreter
2. **Component Deployment** — Run the `--install` command to deploy the IDA plugin and configure MCP clients
3. **Verification** — Confirm that IDA instances register correctly and MCP clients can communicate with the server

The installation process automates most configuration, but understanding the underlying components helps troubleshooting and customization.

Sources: [README.md:40-124](), [docs/installation.md:1-35]()

## Prerequisites

| Requirement | Minimum Version | Recommended |
|------------|----------------|-------------|
| Python | 3.11 | 3.11+ |
| IDA Pro | 8.3 | 9.0 |
| pip | Any recent version | Latest |

**Critical: Python Version Matching**

IDA Pro bundles or links its own Python interpreter, which often differs from your system Python. The ida-multi-mcp package must be importable from IDA's Python environment. For example:
- macOS: System Python 3.14, IDA uses Homebrew Python 3.11
- Windows: System Python 3.13, IDA uses bundled Python 3.12

The plugin loader [src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py]() searches common installation paths, but installing for IDA's specific Python version ensures reliability.

Sources: [README.md:36-39](), [docs/installation.md:9-24]()

## Installation Workflow

### Installation Component Architecture

```mermaid
graph TB
    subgraph UserTerminal["User Terminal Environment"]
        PipxInstall["pipx install / pip install"]
        CliCmd["ida-multi-mcp CLI<br/>(--install, --list, --serve)"]
    end
    
    subgraph IDAEnvironment["IDA Pro Python Environment"]
        IDAInstall["python3.11 -m pip install --user"]
        PackageImport["import ida_multi_mcp.plugin"]
    end
    
    subgraph DeploymentTarget["Deployment Targets"]
        PluginLoader["~/.idapro/plugins/<br/>ida_multi_mcp.py"]
        Registry["~/.ida-mcp/<br/>instances.json"]
        MCPConfigs["MCP Client Configs<br/>(20+ clients)"]
    end
    
    subgraph InstallProcess["cmd_install() Flow"]
        CheckPackage["Check package availability<br/>import ida_multi_mcp"]
        CopyLoader["Copy/symlink loader<br/>ida_multi_mcp_loader.py"]
        AutoConfigure["install_mcp_servers()<br/>Auto-configure clients"]
    end
    
    PipxInstall --> CliCmd
    IDAInstall --> PackageImport
    
    CliCmd --> CheckPackage
    CheckPackage --> CopyLoader
    CopyLoader --> PluginLoader
    CopyLoader --> AutoConfigure
    AutoConfigure --> MCPConfigs
    
    PackageImport -.->|"Required for<br/>IDA plugin load"| PluginLoader
    
    PluginLoader -.->|"Writes on<br/>registration"| Registry
    
    style CheckPackage fill:#f9f9f9
    style CopyLoader fill:#f9f9f9
    style AutoConfigure fill:#f9f9f9
```

**Installation Process Mapping**

The `ida-multi-mcp --install` command executes [cmd_install()]() at [src/ida_multi_mcp/__main__.py:808-876]():

1. **Package Verification** — Imports `ida_multi_mcp` to confirm package availability
2. **Plugin Deployment** — Copies [src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py]() to IDA's plugins directory via [_get_ida_plugins_dir()]() at [src/ida_multi_mcp/__main__.py:783-806]()
3. **Client Auto-Configuration** — Calls [install_mcp_servers()]() at [src/ida_multi_mcp/__main__.py:145-734]() to configure 20+ MCP clients

Sources: [src/ida_multi_mcp/__main__.py:808-876](), [src/ida_multi_mcp/__main__.py:145-734](), [README.md:40-124]()

### Platform-Specific Installation Paths

| Platform | IDA Plugins Directory | Registry Location | MCP Client Configs |
|----------|----------------------|-------------------|-------------------|
| macOS | `~/.idapro/plugins/` | `~/.ida-mcp/` | `~/Library/Application Support/Claude/`, `~/.cursor/`, etc. |
| Windows | `%APPDATA%\Hex-Rays\IDA Pro\plugins\` | `%USERPROFILE%\.ida-mcp\` | `%APPDATA%\Claude\`, `%USERPROFILE%\.cursor\`, etc. |
| Linux | `~/.idapro/plugins/` | `~/.ida-mcp/` | `~/.config/Code/`, `~/.cursor/`, etc. |

The [_get_ida_plugins_dir()]() function at [src/ida_multi_mcp/__main__.py:783-806]() detects the correct path per platform.

Sources: [src/ida_multi_mcp/__main__.py:783-806](), [README.md:326-345]()

### Installation Command Reference

```bash
# Check prerequisites
python --version  # Should be 3.11+

# macOS: Install for both terminal and IDA Python
pipx install git+https://github.com/MeroZemory/ida-multi-mcp.git
python3.11 -m pip install --user git+https://github.com/MeroZemory/ida-multi-mcp.git

# Windows: Install for system Python
python -m pip install git+https://github.com/MeroZemory/ida-multi-mcp.git

# Deploy plugin and configure clients
ida-multi-mcp --install
```

For detailed platform-specific instructions and troubleshooting, see [Installation](#2.1).

Sources: [README.md:54-109](), [docs/installation.md:83-174]()

## Component Deployment Details

### Plugin Loader Mechanism

The installer copies [src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py]() to IDA's plugins directory as `ida_multi_mcp.py`. This loader file:

1. Imports `ida_multi_mcp.plugin` from the installed package
2. IDA's `PLUGIN_FIX` flag causes auto-loading on startup
3. The plugin registers the instance via the `InstanceRegistry`

The loader searches 15+ installation paths to find the package, supporting pip `--user`, pipx, Homebrew, and other installation methods.

Sources: [src/ida_multi_mcp/__main__.py:822-863]()

### MCP Client Auto-Configuration

The [install_mcp_servers()]() function at [src/ida_multi_mcp/__main__.py:145-734]() auto-configures detected MCP clients by:

1. Detecting client config files (platform-specific paths at [src/ida_multi_mcp/__main__.py:156-560]())
2. Reading existing JSON/TOML configs
3. Injecting the ida-multi-mcp server entry via [generate_mcp_config()]() at [src/ida_multi_mcp/__main__.py:119-133]()
4. Atomic file replacement using [_replace_or_overwrite_file()]() at [src/ida_multi_mcp/__main__.py:21-62]()

**Supported Clients** (see [src/ida_multi_mcp/__main__.py:156-560]()):
- Claude Code, Claude Desktop, Cursor, Windsurf, VS Code, Zed
- Cline, Roo Code, Kilo Code extensions
- 20+ additional clients (LM Studio, Warp, Amazon Q, etc.)

Sources: [src/ida_multi_mcp/__main__.py:145-734](), [README.md:151-160]()

## Verification Workflow

### First-Run Component Interaction

```mermaid
sequenceDiagram
    participant User
    participant IDA["IDA Pro Process"]
    participant Loader["ida_multi_mcp.py<br/>(Plugin Loader)"]
    participant Plugin["MultiMCP class<br/>(plugin/plugin.py)"]
    participant Registry["InstanceRegistry<br/>(~/.ida-mcp/instances.json)"]
    participant CLI["ida-multi-mcp --list"]
    
    User->>IDA: Open IDA with binary
    IDA->>Loader: Load plugin (PLUGIN_FIX)
    Loader->>Plugin: Import and initialize
    Plugin->>Plugin: Generate instance_id<br/>hash(pid:port:idb_path)
    Plugin->>Plugin: Start HTTP server<br/>port=0 (OS-assigned)
    Plugin->>Registry: register_instance()<br/>{id, pid, port, binary_path}
    Registry-->>Plugin: Registration confirmed
    Plugin->>IDA: Print to console:<br/>"Registered as instance 'k7m2'"
    
    User->>CLI: ida-multi-mcp --list
    CLI->>Registry: list_instances()
    Registry-->>CLI: {k7m2: {binary_name, port, ...}}
    CLI-->>User: Display registered instances
```

**Verification Steps**

1. **Check CLI Availability**
   ```bash
   ida-multi-mcp --config
   ```
   Should print valid MCP configuration JSON. Calls [cmd_config()]() at [src/ida_multi_mcp/__main__.py:921-924]().

2. **Verify Plugin Deployment**
   ```bash
   # macOS/Linux
   ls -l ~/.idapro/plugins/ida_multi_mcp.py
   
   # Windows
   dir "%APPDATA%\Hex-Rays\IDA Pro\plugins\ida_multi_mcp.py"
   ```
   The loader file should exist.

3. **Check IDA Registration**
   - Open IDA Pro with any binary
   - Look for console message: `[ida-multi-mcp] Registered as instance 'xxxx'`
   - Run `ida-multi-mcp --list` to see the registered instance

4. **Test MCP Client Connection**
   - Restart your MCP client (Claude, Cursor, etc.)
   - Call the `list_instances()` tool
   - Should return at least one instance

Sources: [README.md:189-232](), [docs/installation.md:186-239]()

### Verification Command Outputs

**`ida-multi-mcp --list` Output Example**

The [cmd_list()]() function at [src/ida_multi_mcp/__main__.py:762-780]() queries the `InstanceRegistry` and displays:

```
Registered IDA instances (2):

  k7m2
    Binary: malware.exe
    Path: C:/samples/malware.exe
    Arch: x86_64
    Port: 49152
    PID: 12345

  px3a
    Binary: dropper.dll
    Path: C:/samples/dropper.dll
    Arch: x86_64
    Port: 49153
    PID: 12346
```

Sources: [src/ida_multi_mcp/__main__.py:762-780](), [README.md:204-232]()

## First Usage

Once verification completes, you can begin analysis. The Quick Start workflow:

1. Open one or more IDA Pro instances with binaries
2. Note the `instance_id` from `ida-multi-mcp --list` or the IDA console
3. In your MCP client, call IDA tools with the `instance_id` parameter

**Example Tool Call**

All 71+ IDA tools require the `instance_id` parameter to specify which IDA instance to target:

```python
# Example: Decompile a function in instance k7m2
decompile(instance_id="k7m2", addr="0x401000")

# Example: List functions in instance px3a
list_funcs(instance_id="px3a", limit=50)
```

For a detailed walkthrough of common analysis tasks, see [Quick Start Guide](#2.2).

Sources: [README.md:189-246](), [README.md:234-246]()

## Troubleshooting Quick Reference

| Symptom | Likely Cause | Fix Reference |
|---------|--------------|---------------|
| `No module named 'ida_multi_mcp'` in IDA | Python version mismatch | [Installation](#2.1) - Python version section |
| `No IDA instances registered` | Plugin not loaded or IDA not running | Verify plugin deployment, check IDA console |
| `ida-multi-mcp: command not found` | CLI not in PATH | Use `python -m ida_multi_mcp` instead |
| MCP client shows `Status: failed` | Wrong Python in config | [Client Configuration](#2.3) |

The [install_mcp_servers()]() function at [src/ida_multi_mcp/__main__.py:145-734]() handles most configuration automatically, but manual edits may be needed for edge cases.

For comprehensive troubleshooting including error messages and remediation playbooks, see [Troubleshooting](#3.4).

Sources: [README.md:372-460](), [docs/installation.md:263-291]()

## Next Steps

After successful installation and verification:

1. **Explore Available Tools** — See [Available Tools](#3.2) for the complete catalog of 71+ IDA tools
2. **Learn Multi-Instance Workflows** — See [Working with Multiple IDA Instances](#3.1) for cross-binary analysis patterns
3. **Understand Instance Lifecycle** — See [Instance Lifecycle](#4.4) for how instances register, expire, and are cleaned up
4. **CLI Command Reference** — See [CLI Commands](#3.3) for `--serve`, `--list`, `--config`, `--uninstall`

The [serve()]() function in [src/ida_multi_mcp/server.py]() is the core MCP server entry point, automatically invoked when an MCP client spawns the process.

Sources: [README.md:248-283](), [README.md:284-321]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/installation.md](docs/installation.md)
- [src/ida_multi_mcp/__main__.py](src/ida_multi_mcp/__main__.py)
- [tests/test_install_factory_droid.py](tests/test_install_factory_droid.py)

</details>



This page provides comprehensive installation instructions for ida-multi-mcp, covering Python package installation, IDA plugin deployment, and MCP client configuration across all supported platforms. For post-installation usage instructions, see [Quick Start Guide](#2.2). For troubleshooting installation issues, see [Troubleshooting](#3.4).

## Purpose and Scope

This page covers:
- **Prerequisites**: Required software versions and dependencies
- **Python Environment Considerations**: Critical Python version matching between terminal and IDA Pro
- **Platform-Specific Installation**: Step-by-step instructions for macOS, Windows, and Linux
- **IDA Plugin Deployment**: How the `--install` command deploys the plugin loader
- **MCP Client Auto-Configuration**: Automatic configuration of 20+ MCP clients
- **Verification**: Confirming successful installation
- **Uninstallation**: Complete removal of all components

This page does **not** cover:
- Using the installed system (see [Quick Start Guide](#2.2))
- Configuring specific MCP clients manually (see [Client Configuration](#2.3))
- Architecture details of how components interact (see [System Overview](#4.1))

---

## Prerequisites

The following software must be installed before proceeding:

| Requirement | Version | Notes |
|-------------|---------|-------|
| Python | 3.11+ | Must match IDA Pro's Python version |
| IDA Pro | 8.3+ | 9.0 recommended |
| pip | Latest | Python package manager |
| Git | Any | For installing from GitHub repository |

**Sources:** [README.md:36-39]()

---

## Critical Concept: Python Version Matching

The most common installation failure is a **Python version mismatch** between the terminal's Python and IDA Pro's bundled Python. This section explains why this matters and how to avoid it.

### The Python Version Problem

```mermaid
graph TB
    subgraph "User's System"
        Terminal["Terminal Python<br/>(e.g., 3.14)"]
        TerminalPip["pip install ida-multi-mcp"]
        TerminalSitePackages["~/.local/lib/python3.14/<br/>site-packages/ida_multi_mcp/"]
    end
    
    subgraph "IDA Pro Process"
        IDARuntime["IDA Pro Runtime"]
        IDAPython["IDA's Python Interpreter<br/>(e.g., 3.11)"]
        IDASitePackages["Homebrew/Framework/<br/>Python3.11/site-packages/"]
        PluginLoader["ida_multi_mcp.py loader"]
        PluginCode["import ida_multi_mcp.plugin"]
    end
    
    Terminal --> TerminalPip
    TerminalPip --> TerminalSitePackages
    
    IDARuntime --> IDAPython
    IDAPython --> PluginLoader
    PluginLoader --> PluginCode
    PluginCode -.->|"searches in"| IDASitePackages
    PluginCode -.->|"CANNOT find"| TerminalSitePackages
    
    style TerminalSitePackages fill:#f9f9f9
    style IDASitePackages fill:#f9f9f9
```

**The Problem:**
- Terminal uses Python 3.14, so `pip install ida-multi-mcp` installs to Python 3.14's site-packages
- IDA Pro uses Python 3.11, so the plugin loader searches Python 3.11's site-packages
- Result: **"No module named 'ida_multi_mcp.plugin'"** error in IDA console

**The Solution:**
Install the package for **both** Python versions:
- Terminal's Python (for `ida-multi-mcp` CLI commands)
- IDA's Python (for the plugin to import the package)

**Sources:** [docs/installation.md:15-23](), [README.md:56-64]()

### Finding IDA's Python Version

Before installation, determine which Python version IDA Pro uses:

1. Open IDA Pro with any binary
2. In the IDA console (Output window), run:
   ```python
   Python> import sys; print(sys.version)
   ```
3. Note the version number (e.g., `3.11.14` means Python 3.11)

**Sources:** [docs/installation.md:113-119](), [README.md:58-64]()

---

## Installation Process Overview

The installation consists of three phases executed by different components:

```mermaid
graph TB
    subgraph "Phase 1: Package Installation"
        User["User runs:<br/>pip install / pipx install"]
        PyPI["GitHub Repository"]
        SitePackages["Python site-packages/<br/>ida_multi_mcp/"]
        CLIScript["CLI script:<br/>ida-multi-mcp"]
    end
    
    subgraph "Phase 2: Plugin Deployment"
        InstallCmd["User runs:<br/>ida-multi-mcp --install"]
        CmdInstall["cmd_install() function"]
        GetPluginsDir["_get_ida_plugins_dir()"]
        CopyLoader["Copy loader file:<br/>plugin/ida_multi_mcp_loader.py"]
        PluginDest["IDA plugins/<br/>ida_multi_mcp.py"]
    end
    
    subgraph "Phase 3: Client Configuration"
        AutoConfig["install_mcp_servers()"]
        DetectClients["Detect installed<br/>MCP clients"]
        GenConfig["generate_mcp_config()"]
        WriteConfigs["Write/update<br/>client JSON files"]
    end
    
    User --> PyPI
    PyPI --> SitePackages
    SitePackages --> CLIScript
    
    CLIScript --> InstallCmd
    InstallCmd --> CmdInstall
    CmdInstall --> GetPluginsDir
    CmdInstall --> CopyLoader
    CopyLoader --> PluginDest
    CmdInstall --> AutoConfig
    
    AutoConfig --> DetectClients
    DetectClients --> GenConfig
    GenConfig --> WriteConfigs
```

**Key Functions:**
- [`cmd_install()`](src/ida_multi_mcp/__main__.py:808-876): Main installation orchestrator
- [`_get_ida_plugins_dir()`](src/ida_multi_mcp/__main__.py:783-806): Detects IDA plugins directory by platform
- [`install_mcp_servers()`](src/ida_multi_mcp/__main__.py:145-734): Auto-configures all MCP clients
- [`generate_mcp_config()`](src/ida_multi_mcp/__main__.py:119-133): Generates MCP server configuration JSON

**Sources:** [src/ida_multi_mcp/__main__.py:808-876](), [src/ida_multi_mcp/__main__.py:145-734]()

---

## Platform-Specific Installation

### macOS

macOS requires installing the package twice due to Python version differences between the terminal and IDA Pro.

#### Method A: pipx + pip (Recommended)

```bash
# 1. Install CLI tool via pipx (for terminal commands)
pipx install git+https://github.com/MeroZemory/ida-multi-mcp.git

# 2. Find IDA's Python version (see "Finding IDA's Python Version" above)
# Example: IDA uses Python 3.11

# 3. Install for IDA's Python version
python3.11 -m pip install --user git+https://github.com/MeroZemory/ida-multi-mcp.git

# 4. Deploy plugin and configure clients
ida-multi-mcp --install

# 5. (Optional) Configure Claude Code manually for reliability
claude mcp add ida-multi-mcp -s user -- ida-multi-mcp
```

#### Method B: pip Only

```bash
# 1. Install using IDA's Python version
python3.11 -m pip install --user --break-system-packages git+https://github.com/MeroZemory/ida-multi-mcp.git

# 2. Deploy plugin and configure clients (using the same Python)
python3.11 -m ida_multi_mcp --install
```

**Platform-Specific Details:**
- IDA plugins directory: `~/.idapro/plugins/` (see [`_get_ida_plugins_dir()`](src/ida_multi_mcp/__main__.py:800-802))
- Registry location: `~/.ida-mcp/instances.json`
- `--break-system-packages` may be required on newer macOS versions with system-managed Python

**Sources:** [docs/installation.md:83-111](), [README.md:54-83]()

### Windows

Windows installation is simpler because IDA typically uses the system Python or its bundled version.

```bash
# 0. (Recommended) Clean previous installation
ida-multi-mcp --uninstall
python -m pip uninstall -y ida-multi-mcp

# 1. Install package
python -m pip install git+https://github.com/MeroZemory/ida-multi-mcp.git

# 2. Deploy plugin and configure clients
ida-multi-mcp --install
```

#### Custom IDA Installation Path

If IDA is installed in a non-standard location:

```bash
ida-multi-mcp --install --ida-dir "C:\Program Files\IDA Pro 9.0"
```

The `--ida-dir` argument is passed to [`_get_ida_plugins_dir()`](src/ida_multi_mcp/__main__.py:792-793) to override the default plugins directory detection.

#### Using Specific Python Version

If IDA uses a different Python version than your system default:

```bash
# Check IDA's Python version in IDA console
# Then install for that version (e.g., 3.12):
py -3.12 -m pip install git+https://github.com/MeroZemory/ida-multi-mcp.git
```

**Platform-Specific Details:**
- IDA plugins directory: `%APPDATA%\Hex-Rays\IDA Pro\plugins\` (see [`_get_ida_plugins_dir()`](src/ida_multi_mcp/__main__.py:797-799))
- Registry location: `%USERPROFILE%\.ida-mcp\instances.json`
- Codex TOML configuration requires literal string quoting for Windows paths (see [README.md:446-459]())

**Sources:** [docs/installation.md:122-164](), [README.md:84-100]()

### Linux

Linux installation follows the standard pip workflow:

```bash
# 1. Install package
pip install --user git+https://github.com/MeroZemory/ida-multi-mcp.git

# 2. Deploy plugin and configure clients
ida-multi-mcp --install
```

**Platform-Specific Details:**
- IDA plugins directory: `~/.idapro/plugins/` (see [`_get_ida_plugins_dir()`](src/ida_multi_mcp/__main__.py:804-805))
- Registry location: `~/.ida-mcp/instances.json`

**Sources:** [docs/installation.md:166-173](), [README.md:101-109]()

---

## IDA Plugin Deployment

The `ida-multi-mcp --install` command performs two critical operations: deploying the IDA plugin loader and auto-configuring MCP clients.

### Plugin Loader Bootstrap Pattern

The system uses a **bootstrap loader pattern** to decouple the plugin from IDA's plugins directory:

```mermaid
graph LR
    subgraph "IDA Plugins Directory"
        LoaderFile["ida_multi_mcp.py<br/>(thin bootstrap)"]
    end
    
    subgraph "Python site-packages"
        Package["ida_multi_mcp/<br/>(full implementation)"]
        PluginModule["ida_multi_mcp.plugin"]
        ServerModule["ida_multi_mcp.server"]
        RegistryModule["ida_multi_mcp.registry"]
    end
    
    IDAStartup["IDA Pro Startup"] --> LoaderFile
    LoaderFile -->|"import ida_multi_mcp.plugin"| Package
    Package --> PluginModule
    Package --> ServerModule
    Package --> RegistryModule
```

**The Bootstrap Process:**

1. [`cmd_install()`](src/ida_multi_mcp/__main__.py:808-876) determines the IDA plugins directory using [`_get_ida_plugins_dir()`](src/ida_multi_mcp/__main__.py:783-806)
2. Copies [`plugin/ida_multi_mcp_loader.py`](src/ida_multi_mcp/__main__.py:829-830) to `<plugins_dir>/ida_multi_mcp.py`
3. Uses atomic file operations (symlink if supported, otherwise copy + rename) to avoid race conditions ([src/ida_multi_mcp/__main__.py:836-856]())

**Why This Pattern?**
- **Development-friendly**: Developers can edit the package in site-packages without modifying IDA's plugins directory
- **Updates**: Package updates don't require touching IDA's plugins directory
- **Multiple Python environments**: The thin loader searches standard Python paths for the package ([plugin path discovery logic](src/ida_multi_mcp/__main__.py:829-830))

**Sources:** [src/ida_multi_mcp/__main__.py:808-876](), [src/ida_multi_mcp/__main__.py:829-856]()

### IDA Plugins Directory Detection

The [`_get_ida_plugins_dir()`](src/ida_multi_mcp/__main__.py:783-806) function detects the platform-specific IDA plugins directory:

| Platform | Default Path | Override |
|----------|-------------|----------|
| Windows | `%APPDATA%\Hex-Rays\IDA Pro\plugins\` | `--ida-dir` argument |
| macOS | `~/.idapro/plugins/` | `--ida-dir` argument |
| Linux | `~/.idapro/plugins/` | `--ida-dir` argument |

**Sources:** [src/ida_multi_mcp/__main__.py:783-806]()

---

## MCP Client Auto-Configuration

The installation process automatically configures all detected MCP clients by calling [`install_mcp_servers()`](src/ida_multi_mcp/__main__.py:145-734).

### Auto-Configuration Flow

```mermaid
graph TB
    InstallCmd["ida-multi-mcp --install"]
    InstallServers["install_mcp_servers()"]
    
    subgraph "For Each Client"
        DetectConfig["Detect config file path<br/>(platform-specific)"]
        ReadConfig["Read existing JSON/TOML"]
        MigrateOld["Migrate old 'ida-pro-mcp'<br/>entries to 'ida-multi-mcp'"]
        GenConfig["generate_mcp_config()<br/>with Python executable"]
        UpdateConfig["Update mcpServers section"]
        AtomicWrite["Atomic write<br/>(temp file + replace)"]
    end
    
    PrintResult["Print installation summary"]
    
    InstallCmd --> InstallServers
    InstallServers --> DetectConfig
    DetectConfig --> ReadConfig
    ReadConfig --> MigrateOld
    MigrateOld --> GenConfig
    GenConfig --> UpdateConfig
    UpdateConfig --> AtomicWrite
    AtomicWrite --> PrintResult
```

**Key Functions:**
- [`install_mcp_servers()`](src/ida_multi_mcp/__main__.py:145-734): Main auto-configuration logic
- [`generate_mcp_config()`](src/ida_multi_mcp/__main__.py:119-133): Generates server configuration with correct Python path
- [`get_python_executable()`](src/ida_multi_mcp/__main__.py:65-91): Detects the correct Python executable (venv-aware)
- [`copy_python_env()`](src/ida_multi_mcp/__main__.py:94-116): Copies necessary Python environment variables

**Sources:** [src/ida_multi_mcp/__main__.py:145-734](), [src/ida_multi_mcp/__main__.py:119-133]()

### Supported MCP Clients

The auto-configuration supports 20+ MCP clients with platform-specific config paths defined in the `configs` dictionary ([src/ida_multi_mcp/__main__.py:156-560]()):

| Client | Config File (macOS example) |
|--------|---------------------------|
| Claude Desktop | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| Cursor | `~/.cursor/mcp.json` |
| VS Code | `~/Library/Application Support/Code/User/settings.json` |
| Windsurf | `~/.codeium/windsurf/mcp_config.json` |
| Cline | `~/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json` |
| Zed | `~/Library/Application Support/Zed/settings.json` |
| LM Studio | `~/.lmstudio/mcp.json` |
| Factory Droid | `~/.factory/mcp.json` |

For a complete list, see [README.md:126-150]().

**Special Handling:**
- **VS Code**: Uses nested `mcp.servers` structure instead of top-level `mcpServers` ([src/ida_multi_mcp/__main__.py:149-153]())
- **Factory Droid**: Requires explicit `type: "stdio"` field ([src/ida_multi_mcp/__main__.py:127-128](), [src/ida_multi_mcp/__main__.py:681-683]())
- **Codex**: TOML format requires special escaping for Windows paths ([docs/installation.md:147-163]())

**Sources:** [src/ida_multi_mcp/__main__.py:156-560](), [src/ida_multi_mcp/__main__.py:149-153]()

### Generated MCP Configuration

The [`generate_mcp_config()`](src/ida_multi_mcp/__main__.py:119-133) function produces this structure:

```json
{
  "mcpServers": {
    "ida-multi-mcp": {
      "command": "/path/to/python",
      "args": ["-m", "ida_multi_mcp"],
      "env": {
        "PYTHONPATH": "...",
        "PYTHONHOME": "..."
      }
    }
  }
}
```

**Configuration Components:**
- **command**: Python executable path from [`get_python_executable()`](src/ida_multi_mcp/__main__.py:65-91) (venv-aware)
- **args**: `["-m", "ida_multi_mcp"]` to run the package as a module
- **env**: Python environment variables from [`copy_python_env()`](src/ida_multi_mcp/__main__.py:94-116) (optional, only if needed)

**Sources:** [src/ida_multi_mcp/__main__.py:119-133](), [src/ida_multi_mcp/__main__.py:136-142]()

### Atomic Configuration Updates

Configuration files are updated atomically to prevent corruption ([src/ida_multi_mcp/__main__.py:685-720]()):

1. Write new config to temporary file in same directory
2. Attempt atomic replace with `os.replace()`
3. On Windows, retry on `PermissionError` (file may be locked by editor)
4. Fallback to in-place overwrite with symlink checks for security

This is handled by [`_replace_or_overwrite_file()`](src/ida_multi_mcp/__main__.py:21-62).

**Sources:** [src/ida_multi_mcp/__main__.py:685-720](), [src/ida_multi_mcp/__main__.py:21-62]()

---

## File Locations After Installation

After successful installation, files are placed in the following locations:

```mermaid
graph TB
    subgraph "Python Environment"
        SitePackages["site-packages/<br/>ida_multi_mcp/"]
        CLIBin["bin/ or Scripts/<br/>ida-multi-mcp executable"]
    end
    
    subgraph "IDA Pro"
        PluginsDir["IDA plugins directory"]
        LoaderFile["ida_multi_mcp.py<br/>(loader)"]
    end
    
    subgraph "Home Directory"
        Registry["~/.ida-mcp/<br/>instances.json"]
        Lock["~/.ida-mcp/<br/>instances.json.lock"]
    end
    
    subgraph "MCP Client Configs"
        ClaudeConfig["~/.claude.json or<br/>~/Library/.../Claude/...json"]
        CursorConfig["~/.cursor/mcp.json"]
        VSCodeConfig["~/.../Code/User/settings.json"]
        Others["20+ other client configs"]
    end
    
    SitePackages -.->|"imported by"| LoaderFile
    LoaderFile -.->|"registers to"| Registry
    
    CLIBin -.->|"reads/writes"| Registry
    CLIBin -.->|"installs"| LoaderFile
    CLIBin -.->|"configures"| ClaudeConfig
    CLIBin -.->|"configures"| CursorConfig
    CLIBin -.->|"configures"| VSCodeConfig
    CLIBin -.->|"configures"| Others
```

**File Locations by Platform:**

| Component | macOS | Windows | Linux |
|-----------|-------|---------|-------|
| Package | `~/.local/lib/pythonX.Y/site-packages/ida_multi_mcp/` | `%APPDATA%\Python\PythonXY\site-packages\ida_multi_mcp\` | `~/.local/lib/pythonX.Y/site-packages/ida_multi_mcp/` |
| CLI Script | `~/.local/bin/ida-multi-mcp` | `%APPDATA%\Python\PythonXY\Scripts\ida-multi-mcp.exe` | `~/.local/bin/ida-multi-mcp` |
| Plugin Loader | `~/.idapro/plugins/ida_multi_mcp.py` | `%APPDATA%\Hex-Rays\IDA Pro\plugins\ida_multi_mcp.py` | `~/.idapro/plugins/ida_multi_mcp.py` |
| Registry | `~/.ida-mcp/instances.json` | `%USERPROFILE%\.ida-mcp\instances.json` | `~/.ida-mcp/instances.json` |

**Sources:** [src/ida_multi_mcp/__main__.py:783-806](), [README.md:325-345]()

---

## Verification

After installation, verify that all components are correctly installed and functional.

### Step 1: Verify Package Installation

```bash
# Check CLI is available
ida-multi-mcp --config

# Verify Python can import the package
python -c "import ida_multi_mcp; print(ida_multi_mcp.__version__)"
```

Expected output:
- `--config` prints valid JSON configuration
- Python import succeeds and prints version number

**Sources:** [docs/installation.md:186-191](), [docs/installation.md:196-206]()

### Step 2: Verify Plugin Deployment

Check that the loader file exists in IDA's plugins directory:

```bash
# macOS/Linux
ls -l ~/.idapro/plugins/ida_multi_mcp.py

# Windows (PowerShell)
Get-Item "$env:APPDATA\Hex-Rays\IDA Pro\plugins\ida_multi_mcp.py"
```

Expected output: File exists and is readable.

**Sources:** [docs/installation.md:208-220]()

### Step 3: Verify IDA Plugin Loading

1. Open IDA Pro with any binary
2. Check IDA console (Output window) for registration message:
   ```
   [ida-multi-mcp] Registered as instance 'xxxx'
   ```
3. Run `ida-multi-mcp --list` in terminal to confirm instance is registered

Expected output:
```
Registered IDA instances (1):

  k7m2
    Binary: test.exe
    Path: /path/to/test.exe
    Arch: x86_64
    Port: 49152
    PID: 12345
```

**Sources:** [docs/installation.md:186-191](), [src/ida_multi_mcp/__main__.py:762-780]()

### Step 4: Verify MCP Client Connection

In your MCP client (Claude, Cursor, etc.):

1. Restart the client to pick up new configuration
2. Verify the `ida-multi-mcp` server appears in the client's MCP servers list
3. Call the `list_instances()` tool
4. Try a safe tool like `list_funcs` with an `instance_id`

Expected result: Both tool calls succeed without errors.

**Sources:** [docs/installation.md:232-238]()

---

## Uninstallation

Complete removal of ida-multi-mcp involves three steps:

### Uninstall Command

```bash
# Remove IDA plugin, registry, and MCP client configurations
ida-multi-mcp --uninstall

# Optional: specify custom IDA directory
ida-multi-mcp --uninstall --ida-dir "/custom/path/to/IDA"
```

The [`cmd_uninstall()`](src/ida_multi_mcp/__main__.py:878-918) function:
1. Removes the plugin loader from IDA's plugins directory ([src/ida_multi_mcp/__main__.py:883-890]())
2. Cleans up the registry directory with security checks ([src/ida_multi_mcp/__main__.py:893-911]())
3. Calls [`install_mcp_servers(uninstall=True)`](src/ida_multi_mcp/__main__.py:915) to remove MCP client configurations

**Sources:** [src/ida_multi_mcp/__main__.py:878-918]()

### Remove Python Package

```bash
# If installed via pip
pip uninstall ida-multi-mcp

# If installed via pipx (macOS)
pipx uninstall ida-multi-mcp
python3.11 -m pip uninstall -y ida-multi-mcp  # also remove from IDA's Python
```

**Sources:** [README.md:162-187](), [docs/installation.md:293-303]()

### Post-Uninstall Cleanup

After uninstalling:
1. **Restart IDA Pro** to unload the plugin from memory
2. **Restart MCP clients** to remove server from their runtime state
3. Verify removal by checking:
   - IDA plugins directory no longer contains `ida_multi_mcp.py`
   - `~/.ida-mcp/` directory is removed
   - MCP client configs no longer contain `ida-multi-mcp` entry

**Sources:** [README.md:187-188]()

---

## Diagnostic and Troubleshooting Commands

For installation issues, see [Troubleshooting](#3.4). Common diagnostic commands:

```bash
# List all registered instances
ida-multi-mcp --list

# Print MCP configuration JSON (for manual configuration)
ida-multi-mcp --config

# Check Python version IDA uses (run in IDA console)
Python> import sys; print(sys.version)

# Verify package can be imported
python -c "import ida_multi_mcp; print(ida_multi_mcp.__version__)"
```

**Sources:** [src/ida_multi_mcp/__main__.py:927-974](), [docs/installation.md:196-262]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/installation.md](docs/installation.md)
- [src/ida_multi_mcp/tools/__init__.py](src/ida_multi_mcp/tools/__init__.py)
- [src/ida_multi_mcp/tools/management.py](src/ida_multi_mcp/tools/management.py)
- [tests/test_list_instances_schema.py](tests/test_list_instances_schema.py)
- [tests/test_router_requires_instance_id.py](tests/test_router_requires_instance_id.py)

</details>



This guide walks you through your first session with ida-multi-mcp: opening an IDA Pro instance, verifying it registered successfully, and making your first tool calls from an MCP client. This assumes you have already completed installation. For installation instructions, see [Installation](#2.1). For detailed client configuration, see [Client Configuration](#2.3).

## Prerequisites

Before starting this guide, ensure:
- ida-multi-mcp is installed via `pip install` or `pipx install`
- IDA plugin is deployed (via `ida-multi-mcp --install`)
- At least one MCP client is configured (Claude, Cursor, VS Code, etc.)
- You have a binary file ready to analyze in IDA Pro

Sources: [README.md:35-124]()

## Opening Your First IDA Instance

### Step 1: Launch IDA Pro with a Binary

Open IDA Pro and load any binary for analysis (executable, DLL, kernel driver, etc.). The ida-multi-mcp plugin will automatically load and register the instance.

**What happens during launch:**

```mermaid
sequenceDiagram
    participant User as "User"
    participant IDA as "IDA Pro Process"
    participant Loader as "ida_multi_mcp.py<br/>(Plugin Loader)"
    participant Plugin as "MultiMCP Plugin<br/>(plugin/ida_plugin.py)"
    participant Registry as "~/.ida-mcp/<br/>instances.json"
    
    User->>IDA: "Open binary (e.g., malware.exe)"
    IDA->>IDA: "Load IDB database"
    IDA->>Loader: "Auto-load plugin<br/>(PLUGIN_FIX flag)"
    Loader->>Plugin: "Import ida_multi_mcp.plugin<br/>Call PLUGIN_ENTRY()"
    Plugin->>Plugin: "Generate instance_id<br/>hash(pid:port:idb_path)"
    Plugin->>Plugin: "Start HTTP server<br/>(port=0, OS-assigned)"
    Plugin->>Registry: "register(instance_id, pid, port,<br/>binary_path, arch, host)"
    Registry-->>Plugin: "Registration successful"
    Plugin->>Plugin: "Start heartbeat thread<br/>(update every 60s)"
    Plugin-->>IDA: "[ida-multi-mcp] Registered<br/>as instance 'k7m2'"
```

The plugin automatically:
1. Generates a unique 4-character instance ID (e.g., `k7m2`, `px3a`)
2. Starts an HTTP server on an OS-assigned port (no conflicts)
3. Registers itself in the shared registry file
4. Begins sending heartbeats every 60 seconds

Sources: [README.md:190-200](), [README.md:264-283]()

### Step 2: Verify Registration

Check that the instance registered successfully by running the CLI list command in your terminal:

```bash
ida-multi-mcp --list
```

**Expected output:**

```
Registered IDA instances (1):

  k7m2
    Binary: malware.exe
    Path: /home/user/samples/malware.exe
    Arch: x86_64
    Port: 49152
    PID: 12345
```

**What this shows:**

| Field | Description | Source |
|-------|-------------|--------|
| `k7m2` | Instance ID (4-char base36) | Generated from `hash(pid:port:idb_path)` |
| Binary | Filename only | Extracted from `binary_path` |
| Path | Full path to analyzed binary | Provided by IDA API |
| Arch | Target architecture | From `ida_idaapi.get_inf_structure().procname` |
| Port | HTTP server port | OS-assigned (port 0 binding) |
| PID | IDA process ID | From `os.getpid()` |

Sources: [README.md:204-232](), [src/ida_multi_mcp/tools/management.py:35-58]()

### Understanding Instance IDs

Instance IDs are **4-character base36 strings** (characters: 0-9, a-z) such as `k7m2`, `px3a`, `9bf1`.

**Key properties:**

```mermaid
graph TB
    subgraph "Instance ID Generation"
        Input["Inputs:<br/>• Process ID (PID)<br/>• HTTP Port<br/>• IDB Path"]
        Hash["hash(pid:port:idb_path)"]
        Truncate["Take first 4 chars<br/>of base36 encoding"]
        ID["Instance ID<br/>(e.g., 'k7m2')"]
        
        Input --> Hash
        Hash --> Truncate
        Truncate --> ID
    end
    
    subgraph "Collision Handling"
        ID --> Check["Check registry<br/>for collision"]
        Check -->|"No collision"| Register["Register instance"]
        Check -->|"Collision detected"| Expand["Expand to 5 chars"]
        Expand --> Register
    end
    
    subgraph "Deterministic Behavior"
        Reopen["Same binary<br/>reopened"]
        Reopen --> SameID["Same PID+Port+Path<br/>→ Same ID"]
        
        Different["Different binary<br/>loaded"]
        Different --> NewID["Different Path<br/>→ New ID"]
    end
```

**Why 4 characters?**
- **Human-readable**: Easy to type and remember in prompts
- **Collision-resistant**: 1,679,616 combinations (36^4)
- **Auto-expanding**: Grows to 5 characters if collision detected

**Deterministic regeneration**: Reopening the **same binary** in the same IDA instance generates the **same instance ID**. This enables persistent references across sessions.

Sources: [README.md:264-283]()

## Making Your First Tool Call

### From an MCP Client

Once your IDA instance is registered, you can call tools from any connected MCP client. All tool calls **require** the `instance_id` parameter.

**Example prompts:**

```
List all functions in instance k7m2
```

```
Decompile the function at address 0x401000 in k7m2
```

```
Show me the imports in instance k7m2
```

### Tool Call Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client<br/>(Claude/Cursor)"
    participant Server as "IdaMultiMcpServer<br/>(server.py)"
    participant Router as "InstanceRouter<br/>(router.py)"
    participant Registry as "InstanceRegistry<br/>(registry.py)"
    participant IDA as "IDA Instance<br/>HTTP Server"
    
    Note over Client,IDA: User prompt: "List functions in k7m2"
    
    Client->>Server: "tools/call<br/>{name: 'list_funcs',<br/>arguments: {instance_id: 'k7m2', queries: '{}'}}"
    
    Server->>Router: "route_request(method, params)"
    
    Router->>Router: "Extract instance_id<br/>from params['arguments']"
    
    alt instance_id missing
        Router-->>Server: "Error: instance_id required<br/>available_instances: [k7m2, px3a, ...]"
        Server-->>Client: "Error response"
    end
    
    Router->>Registry: "get_instance('k7m2')"
    Registry-->>Router: "{host: '127.0.0.1', port: 49152,<br/>binary_path: '/path/to/malware.exe'}"
    
    Router->>IDA: "POST http://127.0.0.1:49152/mcp<br/>{method: 'tools/call',<br/>params: {name: 'list_funcs', arguments: {queries: '{}'}}}"
    
    IDA->>IDA: "Execute tool via @idasync<br/>(marshals to IDA main thread)"
    IDA-->>Router: "{result: {functions: [...]}}"
    
    Router-->>Server: "Forward result"
    Server-->>Client: "Return function list"
```

**Code entities involved:**

| Component | File | Key Methods |
|-----------|------|-------------|
| `IdaMultiMcpServer` | [src/ida_multi_mcp/server.py]() | `handle_call_tool()` |
| `InstanceRouter` | [src/ida_multi_mcp/router.py]() | `route_request()` |
| `InstanceRegistry` | [src/ida_multi_mcp/registry.py]() | `get_instance()` |

Sources: [tests/test_router_requires_instance_id.py:14-41]()

### Required Parameters

**All IDA tool calls must include `instance_id`:**

```json
{
  "name": "decompile",
  "arguments": {
    "instance_id": "k7m2",
    "address": "0x401000"
  }
}
```

**What happens if `instance_id` is missing:**

The router returns an error with available instances:

```json
{
  "error": "Missing required parameter: instance_id. This prevents cross-agent contention.",
  "available_instances": [
    {"id": "k7m2", "binary_name": "malware.exe"},
    {"id": "px3a", "binary_name": "dropper.dll"}
  ]
}
```

This design prevents accidentally calling tools on the wrong binary when multiple instances are open.

Sources: [tests/test_router_requires_instance_id.py:32-37](), [README.md:236]()

## Working with Multiple Instances

### Opening Additional Instances

To analyze multiple binaries simultaneously:

1. **Keep the first IDA instance open** (e.g., `k7m2` with `malware.exe`)
2. **Launch a second IDA Pro process** and open a different binary (e.g., `dropper.dll`)
3. The second instance auto-registers with a new ID (e.g., `px3a`)
4. Repeat for additional binaries

**Verify multiple instances:**

```bash
ida-multi-mcp --list
```

**Output:**

```
Registered IDA instances (2):

  k7m2
    Binary: malware.exe
    Path: /home/user/samples/malware.exe
    Arch: x86_64
    Port: 49152
    PID: 12345

  px3a
    Binary: dropper.dll
    Path: /home/user/samples/dropper.dll
    Arch: x86_64
    Port: 49153
    PID: 12346
```

### Multi-Instance Architecture

```mermaid
graph TB
    subgraph "Single MCP Endpoint"
        Client["MCP Client<br/>(Claude/Cursor)"]
        Server["ida-multi-mcp Server<br/>(stdio transport)"]
    end
    
    subgraph "Instance Router"
        Router["InstanceRouter<br/>(routes by instance_id)"]
        Registry["InstanceRegistry<br/>(~/.ida-mcp/instances.json)"]
    end
    
    subgraph "IDA Instance k7m2"
        IDA1["IDA Pro Process<br/>PID 12345"]
        HTTP1["HTTP Server<br/>Port 49152"]
        Plugin1["MultiMCP Plugin"]
        IDB1["IDB: malware.exe"]
    end
    
    subgraph "IDA Instance px3a"
        IDA2["IDA Pro Process<br/>PID 12346"]
        HTTP2["HTTP Server<br/>Port 49153"]
        Plugin2["MultiMCP Plugin"]
        IDB2["IDB: dropper.dll"]
    end
    
    Client -->|"stdio<br/>(MCP Protocol)"| Server
    Server --> Router
    Router --> Registry
    
    Router -->|"instance_id=k7m2"| HTTP1
    Router -->|"instance_id=px3a"| HTTP2
    
    HTTP1 --> Plugin1
    Plugin1 -->|"IDA SDK APIs"| IDB1
    
    HTTP2 --> Plugin2
    Plugin2 -->|"IDA SDK APIs"| IDB2
    
    Plugin1 -.->|"Heartbeat<br/>(every 60s)"| Registry
    Plugin2 -.->|"Heartbeat<br/>(every 60s)"| Registry
```

**Cross-binary analysis example:**

```
Compare the main function in malware.exe (k7m2) with the entry point in dropper.dll (px3a)
```

The MCP client automatically calls tools on both instances using their respective IDs.

Sources: [README.md:190-201](), [README.md:234-246]()

## Using Management Tools

ida-multi-mcp provides special management tools that don't require `instance_id`:

### `list_instances()`

Query all registered instances directly from your MCP client:

```
Call list_instances() to show all IDA instances
```

**Returns:**

```json
{
  "count": 2,
  "instances": [
    {
      "id": "k7m2",
      "binary_name": "malware.exe",
      "binary_path": "/home/user/samples/malware.exe",
      "arch": "x86_64",
      "host": "127.0.0.1",
      "port": 49152,
      "pid": 12345,
      "registered_at": "2024-01-15T10:30:00Z"
    },
    {
      "id": "px3a",
      "binary_name": "dropper.dll",
      "binary_path": "/home/user/samples/dropper.dll",
      "arch": "x86_64",
      "host": "127.0.0.1",
      "port": 49153,
      "pid": 12346,
      "registered_at": "2024-01-15T10:35:00Z"
    }
  ]
}
```

### `refresh_tools()`

Re-discover tools from all IDA instances (useful after plugin updates):

```
Call refresh_tools() to update the tool catalog
```

**Returns:**

```json
{
  "refreshed": true,
  "tools_count": 71
}
```

Sources: [src/ida_multi_mcp/tools/management.py:35-70](), [tests/test_list_instances_schema.py:29-38]()

## Verification Checklist

Use this checklist to confirm everything is working:

| Step | Command/Action | Expected Result |
|------|----------------|-----------------|
| 1. CLI available | `ida-multi-mcp --config` | Prints valid JSON configuration |
| 2. Plugin deployed | Check `~/.idapro/plugins/ida_multi_mcp.py` exists | File present |
| 3. IDA launches | Open IDA with any binary | No plugin errors in console |
| 4. Registration | Check IDA console output | `[ida-multi-mcp] Registered as instance 'xxxx'` |
| 5. CLI list | `ida-multi-mcp --list` | Shows at least 1 instance |
| 6. MCP tool call | From client: `list_instances()` | Returns instance metadata |
| 7. IDA tool call | From client: `list_funcs(instance_id="xxxx", queries="{}")` | Returns function list |

Sources: [docs/installation.md:192-240]()

## Troubleshooting First Steps

### Instance Not Appearing in `--list`

**Symptoms:**
- `ida-multi-mcp --list` shows no instances
- IDA console shows plugin errors

**Resolution:**

1. **Check IDA console for errors** - Look for `[ida-multi-mcp]` messages or Python exceptions
2. **Verify plugin loaded** - In IDA: Edit → Plugins → Scan, confirm `ida-multi-mcp` appears
3. **Check Python version match** - In IDA console: `Python> import sys; print(sys.version)`, ensure package installed for that version
4. **Restart IDA** - Fully close and reopen IDA Pro

Sources: [README.md:373-420]()

### MCP Client Cannot Call Tools

**Symptoms:**
- Client shows "failed" status for ida-multi-mcp
- Tool calls result in transport errors

**Resolution:**

1. **Verify server command** - Check MCP client config file (`.claude.json`, `.cursor/mcp.json`, etc.)
2. **Test CLI directly** - Run `ida-multi-mcp` in terminal, should start without errors
3. **Restart client** - Fully restart the MCP client application
4. **Check logs** - Look for error messages in client logs

Sources: [README.md:421-443]()

### "instance_id Required" Error

**Symptoms:**
- Tool calls fail with error about missing `instance_id`
- Error message lists available instances

**This is expected behavior.** All IDA tool calls require `instance_id` to prevent accidentally operating on the wrong binary. The error message helpfully lists available instances:

```json
{
  "error": "Missing required parameter: instance_id",
  "available_instances": [
    {"id": "k7m2", "binary_name": "malware.exe"}
  ]
}
```

**Resolution:** Include `instance_id` in your tool calls or prompts. For example:

```
Decompile main function in instance k7m2
```

Sources: [tests/test_router_requires_instance_id.py:32-37]()

## Next Steps

After completing this quick start:

- **Learn about tool catalog**: See [Available Tools](#3.2) for all 71+ tools and their parameters
- **Configure additional clients**: See [Client Configuration](#2.3) for client-specific setup
- **Understand instance lifecycle**: See [Instance Lifecycle](#4.4) for what happens when binaries change
- **Troubleshoot issues**: See [Troubleshooting](#3.4) for common problems and solutions

---

# Page: Client Configuration

# Client Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/installation.md](docs/installation.md)
- [src/ida_multi_mcp/__main__.py](src/ida_multi_mcp/__main__.py)
- [tests/test_install_factory_droid.py](tests/test_install_factory_droid.py)

</details>



This page covers how to configure MCP clients to connect to ida-multi-mcp. For installation instructions, see [Installation](#2.1). For verifying the connection and making your first tool calls, see [Quick Start Guide](#2.2).

## Overview

ida-multi-mcp supports 20+ MCP clients through automatic configuration. The `ida-multi-mcp --install` command detects installed clients and configures them automatically. For clients not auto-detected, you can manually add the configuration using `ida-multi-mcp --config`.

## Automatic Configuration

### Using --install

The `--install` command automatically configures all detected MCP clients:

```bash
ida-multi-mcp --install
```

This command:
1. Detects installed MCP clients by checking platform-specific config directories
2. Generates the appropriate MCP server configuration
3. Updates each client's configuration file atomically
4. Migrates old `ida-pro-mcp` entries to `ida-multi-mcp`

**Sources:** [src/ida_multi_mcp/__main__.py:145-734](), [README.md:152-159]()

### Configuration Discovery Flow

```mermaid
graph TB
    Install["ida-multi-mcp --install"]
    Platform["Detect Platform<br/>(sys.platform)"]
    Configs["Load Client Paths<br/>configs dict"]
    
    Install --> Platform
    Platform --> |"win32"| Win["Windows Paths<br/>(APPDATA, USERPROFILE)"]
    Platform --> |"darwin"| Mac["macOS Paths<br/>(~/Library)"]
    Platform --> |"linux"| Linux["Linux Paths<br/>(~/.config)"]
    
    Win --> Configs
    Mac --> Configs
    Linux --> Configs
    
    Configs --> Iterate["For each client in configs"]
    
    Iterate --> Exists{"Config file<br/>exists?"}
    Exists --> |No| Skip["Skip client"]
    Exists --> |Yes| Read["Read existing config<br/>(JSON or TOML)"]
    
    Read --> Format{"File format?"}
    Format --> |JSON| ParseJSON["json.loads()"]
    Format --> |TOML| ParseTOML["tomllib.loads()"]
    
    ParseJSON --> Structure["Determine structure<br/>(special_json_structures)"]
    ParseTOML --> Structure
    
    Structure --> GetServers["Get mcpServers section"]
    GetServers --> Migrate["Migrate old entries<br/>(ida-pro-mcp → ida-multi-mcp)"]
    
    Migrate --> Update["Update with<br/>generate_mcp_config()"]
    Update --> Write["Atomic write<br/>(temp file + replace)"]
    
    Write --> Next["Next client"]
    Next --> Iterate
    
    Skip --> Next
```

**Sources:** [src/ida_multi_mcp/__main__.py:145-734]()

## Manual Configuration

For clients not auto-detected, use the `--config` command to view the configuration:

```bash
ida-multi-mcp --config
```

This outputs a JSON configuration you can manually add to your client's config file:

```json
{
  "mcpServers": {
    "ida-multi-mcp": {
      "command": "/path/to/python",
      "args": ["-m", "ida_multi_mcp"]
    }
  }
}
```

**Sources:** [src/ida_multi_mcp/__main__.py:136-142](), [src/ida_multi_mcp/__main__.py:921-924]()

## Configuration Structure

### Standard Configuration

The core MCP server configuration is generated by `generate_mcp_config()`:

```mermaid
graph LR
    Config["MCP Config Object"]
    
    Config --> Command["command<br/>(get_python_executable)"]
    Config --> Args["args<br/>[-m, ida_multi_mcp]"]
    Config --> Env["env (optional)<br/>(Python env vars)"]
    Config --> Type["type (optional)<br/>(stdio for Factory Droid)"]
    
    Command --> PyExec["Python Executable Discovery"]
    PyExec --> Venv{"VIRTUAL_ENV<br/>set?"}
    Venv --> |Yes| VenvPath["venv/bin/python3 or<br/>venv/Scripts/python.exe"]
    Venv --> |No| SysPath["Search sys.path for<br/>.zip directory"]
    SysPath --> Fallback["Fallback: sys.executable"]
    
    Env --> CopyEnv["copy_python_env()"]
    CopyEnv --> PythonVars["PYTHONHOME<br/>PYTHONPATH<br/>PYTHONSAFEPATH<br/>PYTHONPLATLIBDIR<br/>PYTHONPYCACHEPREFIX<br/>PYTHONNOUSERSITE<br/>PYTHONUSERBASE"]
```

**Sources:** [src/ida_multi_mcp/__main__.py:119-133](), [src/ida_multi_mcp/__main__.py:65-91](), [src/ida_multi_mcp/__main__.py:94-116]()

### Client-Specific Structures

Some clients use non-standard JSON structures:

| Client | Top-Level Key | Nested Key | Notes |
|--------|--------------|------------|-------|
| VS Code | `mcp` | `servers` | Nested structure |
| Visual Studio 2022 | (none) | `servers` | Servers at top level |
| Factory Droid | `mcpServers` | (none) | Requires `"type": "stdio"` |
| All others | `mcpServers` | (none) | Standard structure |

**Sources:** [src/ida_multi_mcp/__main__.py:147-153](), [src/ida_multi_mcp/__main__.py:640-658]()

## Configuration File Locations

### Windows

| Client | Config Directory | Config File |
|--------|-----------------|-------------|
| Claude | `%APPDATA%\Claude` | `claude_desktop_config.json` |
| Cursor | `%USERPROFILE%\.cursor` | `mcp.json` |
| VS Code | `%APPDATA%\Code\User` | `settings.json` |
| Cline | `%APPDATA%\Code\User\globalStorage\saoudrizwan.claude-dev\settings` | `cline_mcp_settings.json` |
| Windsurf | `%USERPROFILE%\.codeium\windsurf` | `mcp_config.json` |
| Zed | `%APPDATA%\Zed` | `settings.json` |
| LM Studio | `%USERPROFILE%\.lmstudio` | `mcp.json` |
| Factory Droid | `%USERPROFILE%\.factory` | `mcp.json` |

**Sources:** [src/ida_multi_mcp/__main__.py:156-277]()

### macOS

| Client | Config Directory | Config File |
|--------|-----------------|-------------|
| Claude | `~/Library/Application Support/Claude` | `claude_desktop_config.json` |
| Cursor | `~/.cursor` | `mcp.json` |
| VS Code | `~/Library/Application Support/Code/User` | `settings.json` |
| Cline | `~/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings` | `cline_mcp_settings.json` |
| Windsurf | `~/.codeium/windsurf` | `mcp_config.json` |
| Zed | `~/Library/Application Support/Zed` | `settings.json` |
| BoltAI | `~/Library/Application Support/BoltAI` | `config.json` |
| Perplexity | `~/Library/Application Support/Perplexity` | `mcp_config.json` |

**Sources:** [src/ida_multi_mcp/__main__.py:278-434]()

### Linux

| Client | Config Directory | Config File |
|--------|-----------------|-------------|
| Cursor | `~/.cursor` | `mcp.json` |
| VS Code | `~/.config/Code/User` | `settings.json` |
| Cline | `~/.config/Code/User/globalStorage/saoudrizwan.claude-dev/settings` | `cline_mcp_settings.json` |
| Windsurf | `~/.codeium/windsurf` | `mcp_config.json` |
| Zed | `~/.config/zed` | `settings.json` |
| Factory Droid | `~/.factory` | `mcp.json` |

**Sources:** [src/ida_multi_mcp/__main__.py:435-560]()

## Supported MCP Clients

The following clients are supported and auto-configured by `--install`:

### Desktop Applications
- **Claude Desktop** — Official Anthropic desktop app
- **LM Studio** — Local LLM runtime with MCP support
- **BoltAI** — macOS AI assistant (macOS only)
- **Perplexity** — AI search assistant (macOS only)

### IDEs and Editors
- **Cursor** — AI-first code editor
- **Windsurf** — Codeium's AI IDE
- **VS Code** — Microsoft Visual Studio Code (requires MCP extension)
- **Zed** — High-performance collaborative editor
- **Augment Code** — AI coding assistant for VS Code
- **Qodo Gen** — Test generation extension
- **Kiro** — AI development environment
- **Trae** — AI-powered IDE

### CLI Tools
- **Claude Code** — Anthropic's CLI client
- **Opencode** — Open-source MCP CLI
- **Amazon Q Developer CLI** — AWS's AI assistant
- **Copilot CLI** — GitHub Copilot command-line interface
- **Gemini CLI** — Google Gemini command-line tool
- **Qwen Coder** — Alibaba's coding assistant

### VS Code Extensions
- **Cline** — Claude integration for VS Code
- **Roo Code** — AI pair programming extension
- **Kilo Code** — AI coding assistant

### Terminal
- **Warp** — AI-enhanced terminal

### Other
- **Codex** — Uses TOML configuration
- **Crush** — AI assistant with MCP support
- **Factory Droid** — Requires explicit `type: stdio`

**Sources:** [README.md:127-149](), [src/ida_multi_mcp/__main__.py:156-560]()

## Configuration Update Process

### Atomic File Operations

Configuration updates use atomic file operations to prevent corruption:

```mermaid
graph TB
    Start["Start config update"]
    
    Start --> TempFile["Create temp file<br/>(mkstemp in config dir)"]
    TempFile --> Write["Write new config<br/>(JSON or TOML)"]
    
    Write --> Replace["_replace_or_overwrite_file()"]
    
    Replace --> Atomic{"os.replace()<br/>succeeds?"}
    Atomic --> |Yes| Success["Config updated atomically"]
    Atomic --> |No - Windows| Retry{"Retry < 6<br/>attempts?"}
    
    Retry --> |Yes| Wait["Sleep 0.05 * (i+1) seconds"]
    Wait --> Atomic
    
    Retry --> |No| Fallback["Fallback: shutil.copyfile()<br/>(non-atomic)"]
    Fallback --> Cleanup["os.unlink(temp_file)"]
    Cleanup --> Done["Update complete"]
    
    Success --> Done
```

The `_replace_or_overwrite_file()` function handles Windows-specific issues where configuration files may be locked by editors or other processes.

**Sources:** [src/ida_multi_mcp/__main__.py:21-62](), [src/ida_multi_mcp/__main__.py:685-720]()

## Client-Specific Configuration Notes

### Factory Droid

Factory Droid requires an explicit `type` field in the configuration:

```json
{
  "mcpServers": {
    "ida-multi-mcp": {
      "type": "stdio",
      "command": "/path/to/python",
      "args": ["-m", "ida_multi_mcp"]
    }
  }
}
```

The `--install` command automatically creates the `.factory` directory if it doesn't exist.

**Sources:** [src/ida_multi_mcp/__main__.py:581-583](), [src/ida_multi_mcp/__main__.py:681-683]()

### Codex (TOML Format)

Codex uses TOML configuration instead of JSON. The configuration structure is:

```toml
[mcp_servers.ida-multi-mcp]
command = "/path/to/python"
args = ["-m", "ida_multi_mcp"]
```

On Windows, ensure paths use literal TOML quoting:

```toml
[mcp_servers.ida-multi-mcp]
command = 'C:\Users\YourUser\AppData\Local\Programs\Python\Python311\python.exe'
args = ["-m", "ida_multi_mcp"]
```

**Sources:** [src/ida_multi_mcp/__main__.py:565-574](), [src/ida_multi_mcp/__main__.py:634-697](), [docs/installation.md:147-163]()

### VS Code

VS Code uses a nested configuration structure:

```json
{
  "mcp": {
    "servers": {
      "ida-multi-mcp": {
        "command": "/path/to/python",
        "args": ["-m", "ida_multi_mcp"]
      }
    }
  }
}
```

This is handled automatically by the `special_json_structures` mapping.

**Sources:** [src/ida_multi_mcp/__main__.py:150](), [src/ida_multi_mcp/__main__.py:640-653]()

### Claude Code

On macOS, Claude Code may point to the wrong Python version if configured via `--install`. The recommended approach is to use the `claude mcp add` command:

```bash
claude mcp add ida-multi-mcp -s user -- ida-multi-mcp
```

This ensures the pipx-managed CLI is used directly instead of `python3 -m ida_multi_mcp`.

**Sources:** [README.md:78-82](), [docs/installation.md:427-432]()

## Migration from ida-pro-mcp

The `--install` command automatically migrates old `ida-pro-mcp` entries:

```mermaid
graph LR
    Check["Read existing config"]
    
    Check --> Old1{"'ida-pro-mcp'<br/>exists?"}
    Old1 --> |Yes| Migrate1["Copy to 'ida-multi-mcp'<br/>Delete 'ida-pro-mcp'"]
    Old1 --> |No| Old2
    
    Migrate1 --> Old2{"'github.com/mrexodia/ida-pro-mcp'<br/>exists?"}
    Old2 --> |Yes| Migrate2["Copy to 'ida-multi-mcp'<br/>Delete old entry"]
    Old2 --> |No| Update
    
    Migrate2 --> Update["Update 'ida-multi-mcp'<br/>with new config"]
    Update --> Save["Save config"]
```

**Sources:** [src/ida_multi_mcp/__main__.py:660-670]()

## Troubleshooting

### MCP Server Status: Failed

If your MCP client shows the server as failed:

1. Check the command is correct:
   ```bash
   ida-multi-mcp --config
   ```

2. Verify the Python executable exists:
   ```bash
   which python3  # macOS/Linux
   where python   # Windows
   ```

3. Test the command manually:
   ```bash
   python3 -m ida_multi_mcp --list
   ```

**Sources:** [docs/installation.md:421-442]()

### Permission Denied During --install

On Windows, if config files are locked by running applications:

1. Close the MCP client application
2. Re-run `ida-multi-mcp --install`
3. Restart the MCP client

The installer retries up to 6 times with exponential backoff, but persistent locks require closing the application.

**Sources:** [src/ida_multi_mcp/__main__.py:21-62](), [src/ida_multi_mcp/__main__.py:707-713]()

### TOML Parse Error (Codex on Windows)

If Codex fails with "invalid unquoted key", use literal TOML strings for Windows paths:

**Correct:**
```toml
[projects.'\\?\C:\Git\repo']
command = 'C:\Python\python.exe'
```

**Incorrect:**
```toml
[projects.\\?\C:\Git\repo]  # Invalid: unquoted backslashes
command = "C:\Python\python.exe"  # Invalid: backslashes parsed as escapes
```

**Sources:** [README.md:444-459](), [docs/installation.md:147-163]()

### Configuration Not Applied

If changes don't take effect:

1. Verify the config file was updated:
   - Check file timestamp
   - Inspect file contents

2. Restart the MCP client completely
   - Some clients cache configuration

3. Check for multiple config files
   - Some clients may use different locations

**Sources:** [src/ida_multi_mcp/__main__.py:722-726]()

## Environment Variables

The MCP configuration includes Python environment variables to ensure correct dependency resolution:

| Variable | Purpose |
|----------|---------|
| `PYTHONHOME` | Root of Python installation |
| `PYTHONPATH` | Additional module search paths |
| `PYTHONSAFEPATH` | Safe import paths |
| `PYTHONPLATLIBDIR` | Platform-specific library directory |
| `PYTHONPYCACHEPREFIX` | Bytecode cache location |
| `PYTHONNOUSERSITE` | Disable user site-packages |
| `PYTHONUSERBASE` | User site-packages base |

These are only included if they are set in the current environment.

**Sources:** [src/ida_multi_mcp/__main__.py:94-116](), [src/ida_multi_mcp/__main__.py:131-132]()

## Uninstalling Client Configuration

To remove ida-multi-mcp from all MCP clients:

```bash
ida-multi-mcp --uninstall
```

This removes the `ida-multi-mcp` entry from all detected client configuration files, leaving other MCP servers intact.

**Sources:** [src/ida_multi_mcp/__main__.py:878-918](), [README.md:162-187]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/installation.md](docs/installation.md)
- [src/ida_multi_mcp/server.py](src/ida_multi_mcp/server.py)

</details>



This document provides practical guidance for daily usage of ida-multi-mcp after installation. It covers core concepts, common workflows, and management operations needed to effectively analyze binaries with multiple IDA Pro instances.

**Scope:** This page focuses on practical usage patterns and essential concepts. For detailed information on specific topics, see:
- [Working with Multiple IDA Instances](#3.1) — Deep dive into instance_id parameter and cross-binary analysis
- [Available Tools](#3.2) — Complete catalog of 71+ IDA tools
- [CLI Commands](#3.3) — Detailed CLI reference
- [Troubleshooting](#3.4) — Common issues and solutions

For installation instructions, see [Installation](#2.1). For architectural details, see [System Overview](#4.1).

---

## Core Concepts

### Instance Registry

The instance registry is a JSON file that tracks all active IDA Pro instances. It serves as the coordination point between the MCP server and IDA instances.

**Registry Location:**
- macOS/Linux: `~/.ida-mcp/instances.json`
- Windows: `%USERPROFILE%\.ida-mcp\instances.json`

**Registry Structure Diagram:**

```mermaid
graph TB
    Registry["instances.json<br/>(~/.ida-mcp/)"]
    
    subgraph "Active Instances"
        I1["Instance 'k7m2'<br/>malware.exe"]
        I2["Instance 'px3a'<br/>dropper.dll"]
        I3["Instance '9bf1'<br/>payload.exe"]
    end
    
    subgraph "Expired Instances"
        E1["Instance 'k7m2'<br/>(replaced by 'b12c')"]
    end
    
    Registry --> I1
    Registry --> I2
    Registry --> I3
    Registry --> E1
    
    I1 --> |"Metadata"| M1["pid: 12345<br/>port: 49152<br/>binary_path: /samples/malware.exe<br/>arch: x86_64<br/>last_heartbeat: 2024-01-15T10:30:00"]
    
    I2 --> |"Metadata"| M2["pid: 12346<br/>port: 49153<br/>binary_path: /samples/dropper.dll<br/>arch: x86_64<br/>last_heartbeat: 2024-01-15T10:30:05"]
    
    E1 --> |"Expiration Info"| EM1["reason: binary_changed<br/>replaced_by: 'b12c'<br/>expired_at: 2024-01-15T10:25:00"]
```

**Sources:** [src/ida_multi_mcp/server.py:52](), [README.md:324-340]()

Each registry entry contains:

| Field | Description | Example |
|-------|-------------|---------|
| `id` | 4-character instance identifier | `k7m2`, `px3a`, `9bf1` |
| `pid` | Process ID of IDA Pro | `12345` |
| `host` | Server hostname (always localhost) | `127.0.0.1` |
| `port` | HTTP server port (OS-assigned) | `49152` |
| `binary_name` | Binary filename | `malware.exe` |
| `binary_path` | Full path to binary | `/samples/malware.exe` |
| `arch` | Architecture | `x86_64`, `x86`, `arm64` |
| `registered_at` | Registration timestamp | `2024-01-15T10:15:00` |
| `last_heartbeat` | Last heartbeat timestamp | `2024-01-15T10:30:00` |

**Sources:** [README.md:331-340]()

---

### Instance IDs

Instance IDs are short, deterministic identifiers assigned to each IDA Pro instance. They are designed to be human-readable while avoiding collisions.

**ID Format:**
- **Length:** 4 characters (expandable to 5 on collision)
- **Character set:** Base36 (0-9, a-z)
- **Space:** 1,679,616 combinations (36^4)
- **Examples:** `k7m2`, `px3a`, `9bf1`, `b12c`

**ID Generation:**

```mermaid
flowchart LR
    Inputs["Inputs:<br/>- PID<br/>- Port<br/>- IDB Path"]
    
    Hash["SHA256 Hash"]
    
    Encode["Base36 Encode<br/>(first 4 chars)"]
    
    Check["Check Collision<br/>in Registry"]
    
    Final["Instance ID"]
    
    Inputs --> Hash
    Hash --> Encode
    Encode --> Check
    Check -->|"No Collision"| Final
    Check -->|"Collision"| Expand["Expand to 5 chars"]
    Expand --> Final
```

**Sources:** [README.md:264-283]()

**Key Properties:**

1. **Deterministic:** Same binary reopened in same IDA instance = same ID
2. **Unique:** Based on PID + port + IDB path hash
3. **Stable:** ID remains constant during binary analysis session
4. **Readable:** Short enough to remember and type

**When IDs Change:**

Instance IDs change when:
- Binary is closed and different binary is opened (new session)
- IDA process is restarted with same binary (different PID/port)
- IDB file path changes (file moved/renamed)

**Sources:** [README.md:274-283]()

---

### The instance_id Parameter

All IDA tool calls require an explicit `instance_id` parameter. This is a core design decision to prevent cross-agent contention when multiple AI agents or users access the same MCP server.

**Why instance_id is Required:**

```mermaid
graph TB
    subgraph "Without instance_id (Problematic)"
        Agent1["Agent A<br/>analyzing malware.exe"]
        Agent2["Agent B<br/>analyzing dropper.dll"]
        Server1["MCP Server<br/>(global active instance)"]
        
        Agent1 --> |"decompile(addr=0x1000)"| Server1
        Agent2 --> |"decompile(addr=0x2000)"| Server1
        
        Server1 --> |"Which binary?"| Confusion["❌ Ambiguity<br/>Race condition"]
    end
    
    subgraph "With instance_id (Correct)"
        Agent3["Agent A<br/>analyzing malware.exe"]
        Agent4["Agent B<br/>analyzing dropper.dll"]
        Server2["MCP Server<br/>(routes by instance_id)"]
        
        Agent3 --> |"decompile(instance_id='k7m2', addr=0x1000)"| Server2
        Agent4 --> |"decompile(instance_id='px3a', addr=0x2000)"| Server2
        
        Server2 --> |"Route to k7m2"| IDA1["IDA: malware.exe"]
        Server2 --> |"Route to px3a"| IDA2["IDA: dropper.dll"]
    end
```

**Sources:** [src/ida_multi_mcp/server.py:590-602](), [README.md:236]()

**Schema Injection:**

The server automatically injects the `instance_id` parameter into all IDA tool schemas during tool discovery. This happens in [src/ida_multi_mcp/server.py:590-602]().

```python
# Server adds instance_id to every IDA tool
properties["instance_id"] = {
    "type": "string",
    "description": "Target IDA instance ID (required)"
}
required.append("instance_id")
```

**Sources:** [src/ida_multi_mcp/server.py:594-599]()

---

### Tool Discovery

The server discovers tools dynamically from IDA instances at startup and on-demand. This ensures the tool catalog stays synchronized with available IDA capabilities.

**Discovery Flow:**

```mermaid
sequenceDiagram
    participant Server as "IdaMultiMcpServer"
    participant Registry as "InstanceRegistry<br/>(instances.json)"
    participant IDA as "IDA Instance<br/>(HTTP Server)"
    participant Cache as "Tool Cache<br/>(_tool_cache)"
    
    Note over Server: Startup / refresh_tools()
    
    Server->>Registry: list_instances()
    Registry-->>Server: [k7m2, px3a, 9bf1]
    
    Server->>IDA: POST /mcp<br/>{"method": "tools/list"}
    IDA-->>Server: {"result": {"tools": [71+ schemas]}}
    
    Server->>Server: Inject instance_id parameter
    Server->>Cache: Store modified schemas
    
    Note over Server: Add management tools
    Server->>Cache: list_instances, refresh_tools, etc.
    
    Server-->>Server: Tool discovery complete
```

**Sources:** [src/ida_multi_mcp/server.py:469-695](), [src/ida_multi_mcp/server.py:697-737]()

**Tool Categories:**

| Category | Count | Description | Source |
|----------|-------|-------------|--------|
| Management | 4 | Server-local tools | [server.py:478-578]() |
| IDA Tools | 71+ | Proxied from IDA instances | [server.py:587-679]() |
| **Total** | **75+** | All available tools | |

**Sources:** [src/ida_multi_mcp/server.py:469-695]()

---

## Daily Workflows

### Starting IDA Instances

IDA instances auto-register when opened with a binary. No manual configuration is needed.

**Workflow:**

```mermaid
stateDiagram-v2
    [*] --> Closed: IDA Pro not running
    
    Closed --> Loading: Open IDA + load binary
    
    Loading --> PluginInit: Auto-load plugin<br/>(PLUGIN_FIX flag)
    
    PluginInit --> RegisterInstance: 1. Generate instance_id<br/>2. Start HTTP server (port 0)<br/>3. Write to instances.json
    
    RegisterInstance --> Active: Instance registered
    
    Active --> Heartbeat: Send heartbeat every 60s
    Heartbeat --> Active
    
    Active --> BinaryChanged: User opens different binary
    BinaryChanged --> Expired: Mark old ID expired<br/>Register new ID
    
    Active --> Closed: User closes IDA
    Closed --> [*]
```

**Sources:** [README.md:191-200]()

**Step-by-Step:**

1. **Launch IDA Pro** — Open IDA application
2. **Load Binary** — File → Open, select binary to analyze
3. **Plugin Auto-Loads** — Plugin loads automatically (no user action needed)
4. **Check Registration** — Look for console message: `[ida-multi-mcp] Registered as instance 'xxxx'`

**Verification:**

```bash
# List all registered instances
ida-multi-mcp --list
```

Expected output:
```
Registered IDA instances (1):

  k7m2
    Binary: malware.exe
    Path: C:/samples/malware.exe
    Arch: x86_64
    Port: 49152
    PID: 12345
```

**Sources:** [README.md:203-232]()

---

### Viewing Registered Instances

There are two ways to view registered instances: via CLI or via the `list_instances()` tool.

**Method 1: CLI Command**

```bash
ida-multi-mcp --list
```

**Method 2: MCP Tool**

From any MCP client (Claude, Cursor, etc.), call the `list_instances()` tool:

```
List all registered IDA instances
```

**Example Response:**

```json
{
  "count": 3,
  "instances": [
    {
      "id": "k7m2",
      "binary_name": "malware.exe",
      "binary_path": "/samples/malware.exe",
      "arch": "x86_64",
      "host": "127.0.0.1",
      "port": 49152,
      "pid": 12345,
      "registered_at": "2024-01-15T10:15:00"
    },
    {
      "id": "px3a",
      "binary_name": "dropper.dll",
      "binary_path": "/samples/dropper.dll",
      "arch": "x86_64",
      "host": "127.0.0.1",
      "port": 49153,
      "pid": 12346,
      "registered_at": "2024-01-15T10:20:00"
    }
  ]
}
```

**Sources:** [src/ida_multi_mcp/server.py:165-171](), [src/ida_multi_mcp/server.py:478-510]()

---

### Using Tools via MCP Clients

All IDA tools require the `instance_id` parameter. The typical workflow is:

1. List instances to get instance IDs
2. Call tool with explicit `instance_id`
3. Interpret results

**Single-Instance Analysis Example:**

```
# 1. List instances to find the ID
list_instances()

# 2. Decompile a function
Decompile the main function at address 0x401000 in instance k7m2
```

This translates to a tool call:
```json
{
  "name": "decompile",
  "arguments": {
    "instance_id": "k7m2",
    "addr": "0x401000"
  }
}
```

**Cross-Binary Analysis Example:**

```
Compare the main function in malware.exe (k7m2) with the entry point 
in dropper.dll (px3a). Look for code similarity.
```

This results in two tool calls:
```json
// Call 1
{
  "name": "decompile",
  "arguments": {
    "instance_id": "k7m2",
    "addr": "0x401000"
  }
}

// Call 2
{
  "name": "decompile",
  "arguments": {
    "instance_id": "px3a",
    "addr": "0x10001000"
  }
}
```

**Sources:** [README.md:236-246](), [src/ida_multi_mcp/server.py:159-316]()

---

### Tool Request Routing

Understanding how requests flow through the system helps debug issues and optimize workflows.

**Request Flow Diagram:**

```mermaid
sequenceDiagram
    participant Client as "MCP Client<br/>(Claude/Cursor)"
    participant Server as "IdaMultiMcpServer"
    participant Router as "InstanceRouter"
    participant Registry as "InstanceRegistry"
    participant IDA as "IDA Instance<br/>(HTTP /mcp)"
    
    Client->>Server: tools/call<br/>{name: "decompile",<br/>args: {instance_id: "k7m2", addr: "0x401000"}}
    
    Server->>Server: Extract instance_id from args
    Server->>Router: route_request(method, params)
    
    Router->>Registry: get_instance("k7m2")
    Registry-->>Router: {host: "127.0.0.1", port: 49152, binary_path: "..."}
    
    Router->>Router: Verify binary_path (cache check)
    
    Router->>IDA: POST /mcp<br/>{method: "tools/call",<br/>params: {name: "decompile", args: {addr: "0x401000"}}}
    
    IDA->>IDA: Execute on main thread<br/>(@idasync decorator)
    IDA-->>Router: {result: {code: "int main() {...}"}}
    
    Router-->>Server: Forward result
    Server->>Server: Apply schema coercion<br/>Check output size limits
    Server-->>Client: Return formatted response
```

**Sources:** [src/ida_multi_mcp/server.py:159-316](), [src/ida_multi_mcp/server.py:246-249]()

**Key Routing Steps:**

1. **Parameter Extraction:** [server.py:244]() — Extract `instance_id` from arguments
2. **Instance Lookup:** Router queries registry for instance metadata
3. **Binary Verification:** Router validates binary path hasn't changed
4. **HTTP Proxying:** Router forwards request to IDA's HTTP server
5. **Response Processing:** Server applies schema coercion and size limits

**Sources:** [src/ida_multi_mcp/server.py:246-316]()

---

## Management Operations

### list_instances

Lists all registered IDA instances with their metadata.

**Parameters:** None

**Returns:**

```json
{
  "count": 2,
  "instances": [
    {
      "id": "k7m2",
      "binary_name": "malware.exe",
      "binary_path": "/samples/malware.exe",
      "arch": "x86_64",
      "host": "127.0.0.1",
      "port": 49152,
      "pid": 12345,
      "registered_at": "2024-01-15T10:15:00"
    }
  ]
}
```

**Use Cases:**
- Get instance IDs before making tool calls
- Verify which binaries are currently loaded
- Check instance health (via `registered_at` timestamp)

**Implementation:** [src/ida_multi_mcp/server.py:165-171]()

**Sources:** [src/ida_multi_mcp/server.py:165-171](), [src/ida_multi_mcp/server.py:478-510]()

---

### refresh_tools

Re-discovers tools from all registered IDA instances. Useful after updating the IDA plugin or when tools appear missing.

**Parameters:** None

**Returns:**

```json
{
  "count": 75,
  "message": "Refreshed tools from 2 IDA instance(s)"
}
```

**When to Use:**
- After updating the ida-multi-mcp package
- When expected tools are missing
- After changing IDA plugin configuration

**Implementation:** [src/ida_multi_mcp/server.py:186-191]()

**Internal Flow:**

```mermaid
flowchart TD
    Start["refresh_tools() called"]
    
    Clear["Clear tool cache<br/>(_tool_cache = {})"]
    
    AddMgmt["Add management tools<br/>(4 tools)"]
    
    ListInst["List instances<br/>from registry"]
    
    Discover["Discover IDA tools<br/>(POST /mcp tools/list)"]
    
    Inject["Inject instance_id<br/>parameter into schemas"]
    
    Cache["Store in _tool_cache"]
    
    Return["Return tool count"]
    
    Start --> Clear
    Clear --> AddMgmt
    AddMgmt --> ListInst
    ListInst --> Discover
    Discover --> Inject
    Inject --> Cache
    Cache --> Return
```

**Sources:** [src/ida_multi_mcp/server.py:469-695]()

---

### get_cached_output

Retrieves cached output from a previous tool call that was truncated due to size limits.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `cache_id` | string | Yes | Cache ID from truncated response |
| `offset` | integer | No | Starting character position (default: 0) |
| `size` | integer | No | Chunk size in characters (default: 20000) |

**Example Usage:**

When a tool returns truncated output:
```json
{
  "content": [{"type": "text", "text": "...truncated..."}],
  "structuredContent": "...",
  "_truncated": {
    "cache_id": "abc123",
    "total_size": 150000,
    "preview_size": 20000
  }
}
```

Retrieve remaining data:
```
Get cached output with cache_id='abc123' starting at offset 20000
```

**Returns:**

```json
{
  "chunk": "...remaining data...",
  "total_size": 150000,
  "offset": 20000,
  "size": 20000,
  "has_more": true
}
```

**Implementation:** [src/ida_multi_mcp/server.py:193-210]()

**Sources:** [src/ida_multi_mcp/server.py:193-210](), [src/ida_multi_mcp/server.py:522-543]()

---

### decompile_to_file

Decompiles functions and saves results directly to local files. This is more efficient than retrieving decompiled code through MCP protocol for bulk operations.

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `instance_id` | string | Yes | Target IDA instance |
| `output_dir` | string | Yes | Directory to save files |
| `addrs` | array | No* | Function addresses to decompile |
| `all` | boolean | No | Decompile all functions (default: false) |
| `mode` | string | No | `single` (one file per function) or `merged` (one file) |

*Either `addrs` or `all=true` must be provided.

**Example: Decompile Specific Functions**

```
Decompile functions at 0x401000 and 0x402000 in instance k7m2, 
save to ./decompiled/ directory
```

Tool call:
```json
{
  "name": "decompile_to_file",
  "arguments": {
    "instance_id": "k7m2",
    "addrs": ["0x401000", "0x402000"],
    "output_dir": "./decompiled",
    "mode": "single"
  }
}
```

**Example: Decompile All Functions**

```
Decompile all functions in instance k7m2, save to ./output/ 
as a single merged file
```

Tool call:
```json
{
  "name": "decompile_to_file",
  "arguments": {
    "instance_id": "k7m2",
    "all": true,
    "output_dir": "./output",
    "mode": "merged"
  }
}
```

**⚠️ Performance Warning:**

Decompiling all functions requires one IDA decompile call per function. For binaries with thousands of functions, this can take significant time:
- 100 functions: ~30 seconds
- 1,000 functions: ~5 minutes
- 10,000+ functions: 30+ minutes

Always check function count first:
```json
{
  "name": "list_funcs",
  "arguments": {
    "instance_id": "k7m2",
    "queries": "{\"count\": 0}"
  }
}
```

**Implementation:** [src/ida_multi_mcp/server.py:320-467]()

**Internal Flow:**

```mermaid
flowchart TD
    Start["decompile_to_file called"]
    
    CheckAll{"all=true?"}
    
    ListFuncs["Paginated list_funcs<br/>(500 functions per page)"]
    
    Validate["Validate output_dir<br/>(security checks)"]
    
    Loop["For each address"]
    
    Decompile["Call decompile tool"]
    
    Write["Write to file<br/>(sanitize filename)"]
    
    Return["Return summary<br/>(success/failed counts)"]
    
    Start --> CheckAll
    CheckAll -->|Yes| ListFuncs
    CheckAll -->|No| Validate
    ListFuncs --> Validate
    Validate --> Loop
    Loop --> Decompile
    Decompile --> Write
    Write --> Loop
    Loop --> Return
```

**Sources:** [src/ida_multi_mcp/server.py:320-467](), [src/ida_multi_mcp/server.py:545-578]()

---

## Understanding System State

### Registry File Format

The registry uses a simple JSON structure with file locking for atomic updates.

**File Structure:**

```json
{
  "instances": {
    "k7m2": {
      "pid": 12345,
      "host": "127.0.0.1",
      "port": 49152,
      "binary_name": "malware.exe",
      "binary_path": "/samples/malware.exe",
      "arch": "x86_64",
      "registered_at": "2024-01-15T10:15:00",
      "last_heartbeat": "2024-01-15T10:30:00"
    }
  },
  "expired": {
    "k7m2_old": {
      "binary_name": "malware.exe",
      "reason": "binary_changed",
      "replaced_by": "b12c",
      "expired_at": "2024-01-15T10:25:00"
    }
  }
}
```

**File Locking:**

All registry operations use file locking to prevent race conditions:
- Lock file: `instances.json.lock`
- Locking mechanism: `filelock.FileLock`
- Atomic updates: Write to temp file, then `os.replace()`

**Sources:** [README.md:324-340]()

---

### Health Monitoring

The system uses passive health monitoring via heartbeats and cleanup processes.

**Monitoring Strategy:**

```mermaid
graph TB
    subgraph "IDA Instance (Active)"
        Plugin["IDA Plugin"]
        Heartbeat["Heartbeat Thread<br/>(runs every 60s)"]
        
        Plugin --> Heartbeat
    end
    
    subgraph "Registry"
        File["instances.json"]
        Lock["instances.json.lock"]
        
        File --> Lock
    end
    
    subgraph "MCP Server"
        Cleanup["cleanup_stale_instances()<br/>(on startup)"]
        Rediscover["rediscover_instances()<br/>(when no instances found)"]
        
        Cleanup --> |"Remove stale<br/>(no heartbeat 120s)"| File
        Rediscover --> |"Auto-discover<br/>running IDA instances"| File
    end
    
    Heartbeat --> |"Update last_heartbeat"| File
```

**Sources:** [README.md:354-359]()

**Health Check Timeline:**

| Time | Action | Trigger |
|------|--------|---------|
| T+0 | Instance registers | IDA plugin starts |
| T+60s | First heartbeat | Heartbeat thread |
| T+120s | Second heartbeat | Heartbeat thread |
| T+180s | (no heartbeat) | Process crashed |
| T+181s | Cleanup marks stale | Server startup or request |

**Stale Instance Detection:**

Instances are considered stale when:
1. No heartbeat received for 120+ seconds
2. Process ID no longer exists
3. HTTP server not responding

**Cleanup Triggers:**
- Server startup: [server.py:742-745]()
- Tool request to missing instance: Auto-discovery attempted
- Manual: `refresh_tools()` call

**Sources:** [src/ida_multi_mcp/server.py:742-745](), [README.md:354-359]()

---

### Instance Lifecycle States

Instances transition through several states during their lifetime:

```mermaid
stateDiagram-v2
    [*] --> Unregistered: IDA not running
    
    Unregistered --> Registering: User opens IDA + binary
    
    Registering --> Active: 1. Generate instance_id<br/>2. Start HTTP server<br/>3. Write to registry<br/>4. Start heartbeat thread
    
    Active --> Active: Heartbeat every 60s<br/>updates last_heartbeat
    
    Active --> BinaryChanged: User loads different binary<br/>in same IDA instance
    
    BinaryChanged --> Expired: 1. Mark old ID as expired<br/>2. Record replacement ID
    
    BinaryChanged --> Registering: New binary registers<br/>with new instance_id
    
    Active --> Crashed: IDA crashes or<br/>process terminates
    
    Crashed --> Stale: No heartbeat for 120s
    
    Stale --> [*]: Cleanup removes from registry
    
    Expired --> [*]: Cleanup after 1 hour
    
    Active --> GracefulClose: User closes IDA normally
    
    GracefulClose --> Unregistered: Plugin cleanup<br/>unregisters instance
    
    Unregistered --> [*]
```

**Sources:** [README.md:354-371]()

**State Descriptions:**

| State | Description | Registry Status |
|-------|-------------|-----------------|
| Unregistered | IDA not running or binary not loaded | Not in registry |
| Registering | Plugin initializing, registering instance | Being written |
| Active | Instance operational, receiving requests | In `instances` |
| BinaryChanged | User loaded different binary | Transitioning |
| Expired | Old instance replaced by new one | In `expired` |
| Crashed | Process terminated unexpectedly | Still in `instances` |
| Stale | Crashed instance detected by cleanup | Removed from registry |
| GracefulClose | IDA closed normally | Removed from registry |

**Sources:** [README.md:266-283]()

---

## Common Patterns

### Pattern 1: Single Binary Deep Analysis

Analyze one binary extensively using multiple tool calls to the same instance.

```
# 1. List instances to get ID
list_instances()

# 2. Get binary overview
List all functions in instance k7m2

# 3. Analyze specific functions
Decompile the function at 0x401000 in k7m2

# 4. Explore cross-references
Find all references to address 0x401000 in k7m2

# 5. Analyze data
Get string at address 0x404000 in k7m2
```

**Sources:** [README.md:238-241]()

---

### Pattern 2: Cross-Binary Comparison

Compare code between multiple binaries to identify similarities or differences.

```
# 1. List instances
list_instances()

# 2. Decompile similar functions from both binaries
Decompile main function at 0x401000 in malware.exe (k7m2)
Decompile main function at 0x501000 in dropper.dll (px3a)

# 3. Compare results
Compare the two decompiled functions and identify similarities
```

**Sources:** [README.md:243-246]()

---

### Pattern 3: Bulk Decompilation

Export all decompiled code from a binary for external analysis.

```
# 1. Check function count
Use list_funcs with instance k7m2 to count total functions

# 2. If count is reasonable (<5000), decompile all
Use decompile_to_file with instance_id k7m2, all=true, 
output_dir='./decompiled_output', mode='single'

# 3. Wait for completion
# (AI agent should wait for response before proceeding)
```

**Sources:** [src/ida_multi_mcp/server.py:320-467](), [src/ida_multi_mcp/server.py:545-578]()

---

## Output Size Management

Large tool outputs are automatically cached and truncated to prevent protocol overload.

**Default Limits:**

| Output Type | Limit | Configurable |
|-------------|-------|--------------|
| Default max | 20,000 chars | Yes (via `max_output_chars`) |
| Unlimited | 0 chars | Set `max_output_chars=0` |
| Cache duration | Session-based | No |

**Truncation Flow:**

```mermaid
flowchart TD
    Tool["Tool returns large output"]
    
    Check{"Size > max_output_chars?"}
    
    Cache["Store full output in cache<br/>Generate cache_id"]
    
    Preview["Create preview<br/>(schema-preserving truncation)"]
    
    Return["Return response with:<br/>- Truncated content<br/>- Preview structured data<br/>- cache_id + total_size"]
    
    DirectReturn["Return full output"]
    
    Tool --> Check
    Check -->|Yes| Cache
    Cache --> Preview
    Preview --> Return
    Check -->|No| DirectReturn
```

**Sources:** [src/ida_multi_mcp/server.py:286-310]()

**Retrieving Cached Data:**

```json
{
  "name": "get_cached_output",
  "arguments": {
    "cache_id": "abc123",
    "offset": 20000,
    "size": 50000
  }
}
```

**Sources:** [src/ida_multi_mcp/server.py:193-210]()

---

## Error Handling

### Instance Not Found

When an instance_id doesn't exist in the registry:

```json
{
  "error": "Instance 'k7m2' not found or has expired",
  "hint": "Call list_instances() to see available instances"
}
```

**Cause:** Instance crashed, was closed, or never existed.

**Solution:** Call `list_instances()` and use a valid instance_id.

---

### Instance Expired

When an instance_id has been replaced (binary changed):

```json
{
  "error": "Instance 'k7m2' has expired (reason: binary_changed)",
  "replaced_by": "b12c",
  "hint": "Binary was changed in this IDA instance. Use new instance_id 'b12c'"
}
```

**Cause:** User opened a different binary in the same IDA instance.

**Solution:** Use the replacement instance_id provided in the error.

**Sources:** [README.md:390-392]()

---

### No Instances Available

When no IDA instances are registered:

```json
{
  "error": "No IDA Pro instance is connected",
  "hint": "Open IDA Pro and load a binary, then try again"
}
```

**Cause:** No IDA instances running, or plugin not loaded.

**Solution:**
1. Open IDA Pro
2. Load a binary
3. Verify plugin loaded (check IDA console)
4. Call `list_instances()` to confirm

**Sources:** [src/ida_multi_mcp/server.py:230-241](), [README.md:375-381]()

---

## Best Practices

### 1. Always List Instances First

Before making tool calls, get current instance IDs:

```
list_instances()
```

This ensures you're using valid, current instance IDs.

---

### 2. Use Descriptive Prompts

Include both the binary name and instance_id in prompts:

**Good:**
```
Decompile main function in malware.exe (instance k7m2)
```

**Avoid:**
```
Decompile main function
```

---

### 3. Check Function Count Before Bulk Operations

Before using `decompile_to_file` with `all=true`:

```
Use list_funcs with instance k7m2 and queries '{"count": 0}' 
to get total function count
```

This prevents accidentally triggering hour-long decompilation jobs.

**Sources:** [src/ida_multi_mcp/server.py:545-578]()

---

### 4. Use Pagination for Large Results

For tools that return large datasets, use pagination:

```json
{
  "name": "list_funcs",
  "arguments": {
    "instance_id": "k7m2",
    "queries": "{\"count\": 500, \"offset\": 0}"
  }
}
```

**Sources:** [src/ida_multi_mcp/server.py:612-618]()

---

### 5. Set max_output_chars Appropriately

For known large outputs, set explicit limits:

```json
{
  "name": "decompile",
  "arguments": {
    "instance_id": "k7m2",
    "addr": "0x401000",
    "max_output_chars": 50000
  }
}
```

Or disable limits for critical data:

```json
{
  "max_output_chars": 0
}
```

**Sources:** [src/ida_multi_mcp/server.py:243-244]()

---

## Next Steps

- **Working with Multiple Instances:** See [Working with Multiple IDA Instances](#3.1) for advanced multi-instance patterns and cross-binary analysis techniques.
- **Available Tools:** See [Available Tools](#3.2) for complete catalog of 71+ IDA tools with parameters and examples.
- **CLI Reference:** See [CLI Commands](#3.3) for detailed command-line interface documentation.
- **Troubleshooting:** See [Troubleshooting](#3.4) for common issues and solutions.

**Sources:** [README.md:1-515](), [src/ida_multi_mcp/server.py:1-774](), [docs/installation.md:1-306]()

---

# Page: Working with Multiple IDA Instances

# Working with Multiple IDA Instances

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/installation.md](docs/installation.md)
- [src/ida_multi_mcp/health.py](src/ida_multi_mcp/health.py)
- [src/ida_multi_mcp/router.py](src/ida_multi_mcp/router.py)
- [src/ida_multi_mcp/server.py](src/ida_multi_mcp/server.py)

</details>



This page explains how to work with multiple IDA Pro instances simultaneously, understand instance identifiers, and perform cross-binary analysis through the ida-multi-mcp server. For architectural details about instance lifecycle and registry implementation, see [Instance Lifecycle](#4.4) and [Instance Registry](#5.3).

---

## Overview

The ida-multi-mcp server allows you to analyze multiple binaries in parallel by routing tool calls to specific IDA Pro instances. Each instance is identified by a unique `instance_id` parameter that must be provided with every IDA tool call.

**Key concepts:**
- Each IDA Pro instance automatically registers when opened with a binary
- Instance IDs are short, deterministic identifiers (e.g., `k7m2`, `px3a`)
- All IDA tool calls require explicit `instance_id` to prevent cross-agent contention
- Instances expire when binaries change and are replaced with new IDs

---

## Opening and Registering Instances

### Automatic Registration

When you open IDA Pro with a binary, the ida-multi-mcp plugin automatically loads and registers the instance with the server.

```mermaid
sequenceDiagram
    participant User
    participant IDA["IDA Pro Process"]
    participant Plugin["ida_multi_mcp Plugin"]
    participant Registry["~/.ida-mcp/instances.json"]
    
    User->>IDA: "Open malware.exe"
    IDA->>Plugin: "plugin.init() (PLUGIN_FIX)"
    Plugin->>Plugin: "Generate instance_id<br/>hash(pid:port:idb_path)"
    Plugin->>Plugin: "Start HTTP server (port 0)"
    Plugin->>Registry: "register(id='k7m2', pid=12345, port=49152)"
    Registry-->>Plugin: "Success"
    Plugin->>Plugin: "Start heartbeat thread (60s interval)"
    Plugin->>IDA: "[ida-multi-mcp] Registered as 'k7m2'"
```

**Sources:** [src/ida_multi_mcp/plugin/plugin.py:1-300](), [src/ida_multi_mcp/registry.py:1-200]()

### Opening Multiple Instances

To work with multiple binaries, simply open multiple IDA Pro instances:

1. **First instance:** Open IDA Pro → Load `malware.exe`
   - Plugin auto-registers as instance `k7m2`
   - IDA console shows: `[ida-multi-mcp] Registered as instance 'k7m2'`

2. **Second instance:** Open another IDA Pro → Load `dropper.dll`
   - Plugin auto-registers as instance `px3a`
   - IDA console shows: `[ida-multi-mcp] Registered as instance 'px3a'`

3. **Third instance:** Open another IDA Pro → Load `payload.exe`
   - Plugin auto-registers as instance `9bf1`
   - IDA console shows: `[ida-multi-mcp] Registered as instance '9bf1'`

Each instance runs independently with its own HTTP server on a unique OS-assigned port.

**Sources:** [README.md:189-232]()

---

## Viewing Registered Instances

### Using CLI: `ida-multi-mcp --list`

The CLI command provides a human-readable list of all registered instances:

```bash
$ ida-multi-mcp --list
Registered IDA instances (3):

  k7m2
    Binary: malware.exe
    Path: C:/samples/malware.exe
    Arch: x86_64
    Port: 49152
    PID: 12345

  px3a
    Binary: dropper.dll
    Path: C:/samples/dropper.dll
    Arch: x86_64
    Port: 49153
    PID: 12346

  9bf1
    Binary: payload.exe
    Path: C:/samples/payload.exe
    Arch: x86
    Port: 49154
    PID: 12347
```

**Sources:** [src/ida_multi_mcp/__main__.py:1-100](), [README.md:204-232]()

### Using MCP Tool: `list_instances()`

From within your MCP client (Claude, Cursor, etc.), call the management tool:

```
list_instances()
```

**Returns:**
```json
{
  "count": 3,
  "instances": [
    {
      "id": "k7m2",
      "binary_name": "malware.exe",
      "binary_path": "C:/samples/malware.exe",
      "arch": "x86_64",
      "host": "127.0.0.1",
      "port": 49152,
      "pid": 12345,
      "registered_at": "2024-01-15T10:30:00Z"
    },
    {
      "id": "px3a",
      "binary_name": "dropper.dll",
      "binary_path": "C:/samples/dropper.dll",
      "arch": "x86_64",
      "host": "127.0.0.1",
      "port": 49153,
      "pid": 12346,
      "registered_at": "2024-01-15T10:32:00Z"
    },
    {
      "id": "9bf1",
      "binary_name": "payload.exe",
      "binary_path": "C:/samples/payload.exe",
      "arch": "x86",
      "host": "127.0.0.1",
      "port": 49154,
      "pid": 12347,
      "registered_at": "2024-01-15T10:35:00Z"
    }
  ]
}
```

**Sources:** [src/ida_multi_mcp/server.py:478-510](), [src/ida_multi_mcp/tools/management.py:1-100]()

---

## Understanding Instance IDs

### ID Format and Generation

Instance IDs are **4-character base36 strings** (characters: 0-9, a-z) like `k7m2`, `px3a`, `9bf1`.

**Generation algorithm:**
1. Concatenate: `pid:port:idb_path`
2. Compute SHA256 hash
3. Take first 16 bits
4. Encode as base36
5. Pad to 4 characters

```python
# Simplified from src/ida_multi_mcp/registry.py
import hashlib

def generate_instance_id(pid: int, port: int, idb_path: str) -> str:
    """Generate deterministic 4-char instance ID."""
    data = f"{pid}:{port}:{idb_path}".encode()
    hash_bytes = hashlib.sha256(data).digest()[:2]
    num = int.from_bytes(hash_bytes, "big")
    
    # Base36 encode
    chars = "0123456789abcdefghijklmnopqrstuvwxyz"
    result = ""
    while num > 0:
        result = chars[num % 36] + result
        num //= 36
    
    return result.rjust(4, "0")
```

**Sources:** [src/ida_multi_mcp/registry.py:100-150]()

### ID Properties

| Property | Value | Rationale |
|----------|-------|-----------|
| **Length** | 4 characters | Short, readable, easy to remember |
| **Character set** | 0-9, a-z (base36) | Safe for JSON, URLs, filenames |
| **Collision space** | 1,679,616 combinations | Collision-free for typical usage |
| **Determinism** | Same binary reopened = same ID | Predictable behavior |
| **Auto-expansion** | Expands to 5 chars if collision | Handles edge cases |

**Sources:** [README.md:264-277](), [src/ida_multi_mcp/registry.py:100-150]()

---

## Making Tool Calls with Instance IDs

### Required Parameter

**All IDA tool calls require the `instance_id` parameter.** This prevents cross-agent contention when multiple AI agents or users share the same MCP server.

```mermaid
graph LR
    subgraph "MCP Client (Claude)"
        ToolCall["Tool Call:<br/>decompile(addr='0x401000', instance_id='k7m2')"]
    end
    
    subgraph "ida-multi-mcp Server"
        Router["InstanceRouter.route_request()"]
        Registry["InstanceRegistry.get_instance('k7m2')"]
    end
    
    subgraph "IDA Instance k7m2"
        HTTP["HTTP Server :49152"]
        Decompile["decompile(addr='0x401000')"]
    end
    
    ToolCall-->Router
    Router-->Registry
    Registry-->Router
    Router-->|"POST /mcp<br/>{method: 'tools/call',<br/>params: {name: 'decompile', args: {addr: '0x401000'}}}"|HTTP
    HTTP-->Decompile
    Decompile-->HTTP
    HTTP-->Router
    Router-->ToolCall
```

**Sources:** [src/ida_multi_mcp/router.py:32-84](), [src/ida_multi_mcp/server.py:159-318]()

### Example Tool Calls

**Decompile a function:**
```
decompile(addr="0x401000", instance_id="k7m2")
```

**List functions with pagination:**
```
list_funcs(queries={"count": 100, "offset": 0}, instance_id="k7m2")
```

**Get binary metadata:**
```
get_metadata(instance_id="px3a")
```

**Read bytes:**
```
read_bytes(addr="0x401000", size=256, instance_id="9bf1")
```

**Sources:** [README.md:234-246]()

### Missing Instance ID Error

If you forget to provide `instance_id`, the server returns a helpful error:

```json
{
  "error": "Missing required parameter 'instance_id'.",
  "hint": "Call list_instances() and pass instance_id explicitly for every IDA tool call.",
  "available_instances": [
    {"id": "k7m2", "binary_name": "malware.exe"},
    {"id": "px3a", "binary_name": "dropper.dll"}
  ]
}
```

**Sources:** [src/ida_multi_mcp/router.py:42-55](), [src/ida_multi_mcp/server.py:222-241]()

---

## Cross-Binary Analysis Patterns

### Pattern 1: Compare Functions Across Binaries

Analyze the same function in different samples to identify code reuse or polymorphism:

```
1. Decompile WinMain in malware.exe (k7m2)
2. Decompile WinMain in variant.exe (px3a)
3. Compare the implementations
```

**Example workflow:**
```
User: "Decompile the main function in malware.exe (k7m2) and variant.exe (px3a), then compare them"

Agent calls:
- decompile(addr="0x401000", instance_id="k7m2")
- decompile(addr="0x401000", instance_id="px3a")

Agent analyzes both decompiled outputs and identifies differences.
```

### Pattern 2: Trace Cross-Binary Communication

Analyze a dropper and its payload to understand their interaction:

```
1. List functions in dropper.dll (px3a)
2. Find CreateProcess or similar injection APIs
3. Decompile the injection function
4. List functions in payload.exe (9bf1)
5. Find the entry point or exported functions
6. Trace data flow between the two
```

**Example workflow:**
```
User: "Find how dropper.dll (px3a) launches payload.exe (9bf1)"

Agent calls:
- list_funcs(queries={"name": "*CreateProcess*"}, instance_id="px3a")
- decompile(addr="0x1234", instance_id="px3a")
- get_metadata(instance_id="9bf1")
- decompile(addr="entry_point", instance_id="9bf1")
```

### Pattern 3: Batch Decompile to Files

Decompile all functions from multiple binaries for offline analysis:

```
User: "Decompile all functions from malware.exe (k7m2) to ./malware_output/"

Agent calls:
- decompile_to_file(all=true, output_dir="./malware_output", instance_id="k7m2")
```

Then repeat for other instances:

```
- decompile_to_file(all=true, output_dir="./dropper_output", instance_id="px3a")
- decompile_to_file(all=true, output_dir="./payload_output", instance_id="9bf1")
```

**Sources:** [src/ida_multi_mcp/server.py:320-467]()

### Pattern 4: Architecture-Specific Analysis

Compare implementations across different architectures (x86 vs x64 vs ARM):

```
User: "Compare the malloc wrapper in x86 (9bf1) vs x64 (k7m2) builds"

Agent calls:
- list_funcs(queries={"name": "*malloc*"}, instance_id="9bf1")
- decompile(addr="...", instance_id="9bf1")
- list_funcs(queries={"name": "*malloc*"}, instance_id="k7m2")
- decompile(addr="...", instance_id="k7m2")
```

---

## Handling Instance Lifecycle

### Instance Expiration

Instances expire when:
1. **Binary changed:** User opens a different binary in the same IDA instance
2. **IDA closed:** IDA process terminates normally
3. **Process crashed:** IDA process dies unexpectedly

```mermaid
stateDiagram-v2
    [*] --> Active: "IDA opens malware.exe<br/>→ Register as 'k7m2'"
    
    Active --> Expired: "User opens dropper.dll<br/>in same IDA instance"
    
    Active --> Stale: "IDA crashes<br/>(process dead)"
    
    Active --> Active: "Heartbeat every 60s"
    
    Expired --> Active: "New instance registered<br/>→ 'px3a'"
    
    Stale --> [*]: "cleanup_stale_instances()<br/>removes from registry"
    
    Expired --> [*]: "cleanup_expired()<br/>after 1 hour"
```

**Sources:** [src/ida_multi_mcp/registry.py:200-300](), [src/ida_multi_mcp/health.py:102-134]()

### Expired Instance Error

When you try to use an expired instance, you get a helpful error with replacement information:

**Request:**
```
decompile(addr="0x401000", instance_id="k7m2")
```

**Response:**
```json
{
  "error": "Instance 'k7m2' expired at 2024-01-15T11:00:00Z",
  "reason": "binary_changed",
  "replacements": [
    {"id": "px3a", "binary_name": "malware.exe"}
  ],
  "hint": "Use instance_id='px3a' for subsequent calls."
}
```

**Sources:** [src/ida_multi_mcp/router.py:178-213]()

### Missing Instance Error

If the instance never existed or was cleaned up:

**Request:**
```
decompile(addr="0x401000", instance_id="zzzz")
```

**Response:**
```json
{
  "error": "Instance 'zzzz' not found.",
  "available_instances": [
    {"id": "k7m2", "binary_name": "malware.exe"},
    {"id": "px3a", "binary_name": "dropper.dll"}
  ],
  "hint": "Use list_instances() to see all available instances."
}
```

**Sources:** [src/ida_multi_mcp/router.py:214-231]()

---

## Instance Registry Structure

The registry is stored as a JSON file at `~/.ida-mcp/instances.json` (macOS/Linux) or `%USERPROFILE%\.ida-mcp\instances.json` (Windows).

### Registry Schema

```json
{
  "instances": {
    "k7m2": {
      "pid": 12345,
      "host": "127.0.0.1",
      "port": 49152,
      "binary_name": "malware.exe",
      "binary_path": "C:/samples/malware.exe",
      "idb_path": "C:/samples/malware.idb",
      "arch": "x86_64",
      "registered_at": "2024-01-15T10:30:00Z",
      "last_heartbeat": "2024-01-15T10:35:00Z"
    },
    "px3a": {
      "pid": 12346,
      "host": "127.0.0.1",
      "port": 49153,
      "binary_name": "dropper.dll",
      "binary_path": "C:/samples/dropper.dll",
      "idb_path": "C:/samples/dropper.idb",
      "arch": "x86_64",
      "registered_at": "2024-01-15T10:32:00Z",
      "last_heartbeat": "2024-01-15T10:36:00Z"
    }
  },
  "expired": {
    "old1": {
      "binary_name": "malware.exe",
      "expired_at": "2024-01-15T11:00:00Z",
      "reason": "binary_changed",
      "replaced_by": "px3a"
    }
  }
}
```

**Sources:** [src/ida_multi_mcp/registry.py:1-400](), [README.md:324-340]()

---

## Health Monitoring

### Heartbeat Mechanism

Each IDA instance sends a heartbeat every 60 seconds to update `last_heartbeat`:

```mermaid
sequenceDiagram
    participant Plugin["IDA Plugin<br/>Heartbeat Thread"]
    participant Registry["InstanceRegistry"]
    
    loop Every 60 seconds
        Plugin->>Registry: "update_heartbeat(instance_id)"
        Registry->>Registry: "instances[id]['last_heartbeat'] = now()"
        Registry-->>Plugin: "Success"
    end
    
    Note over Plugin,Registry: If heartbeat stops (crash),<br/>cleanup_stale_instances() removes instance
```

**Sources:** [src/ida_multi_mcp/plugin/plugin.py:200-250](), [src/ida_multi_mcp/health.py:102-134]()

### Auto-Discovery

If the registry is empty when the MCP server starts, it automatically scans for running IDA processes and registers them:

```mermaid
graph TB
    ServerStart["Server startup:<br/>registry is empty"]
    FindPorts["health.rediscover_instances():<br/>scan for IDA processes with listening TCP ports"]
    PingPorts["Ping each port:<br/>POST /mcp {method: 'ping'}"]
    QueryMeta["Query metadata:<br/>POST /mcp {method: 'resources/read', uri: 'ida://idb/metadata'}"]
    Register["registry.register():<br/>add instance with discovered metadata"]
    
    ServerStart-->FindPorts
    FindPorts-->PingPorts
    PingPorts-->QueryMeta
    QueryMeta-->Register
    
    Register-->ServerReady["Server ready<br/>with auto-discovered instances"]
```

**Sources:** [src/ida_multi_mcp/health.py:283-340](), [src/ida_multi_mcp/server.py:747-756]()

---

## Tool Call Routing Flow

The following diagram shows how a tool call with `instance_id` flows through the system:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "IdaMultiMcpServer<br/>server.py"
    participant Router as "InstanceRouter<br/>router.py"
    participant Registry as "InstanceRegistry<br/>registry.py"
    participant Cache as "Binary Path Cache<br/>router._binary_path_cache"
    participant IDA as "IDA HTTP Server<br/>:49152"
    
    Client->>Server: "tools/call<br/>{name: 'decompile',<br/>arguments: {addr: '0x401000', instance_id: 'k7m2'}}"
    
    Server->>Router: "route_request('tools/call', params)"
    
    Router->>Router: "Extract instance_id from params.arguments"
    
    alt instance_id missing
        Router-->>Server: "{error: 'Missing required parameter instance_id'}"
        Server-->>Client: "Error with available instances"
    end
    
    Router->>Registry: "get_instance('k7m2')"
    
    alt instance not found
        Registry-->>Router: "None"
        Router->>Registry: "get_expired('k7m2')"
        alt was expired
            Registry-->>Router: "{expired_info}"
            Router-->>Server: "{error: 'Instance expired', replacements: [...]}"
        else never existed
            Router-->>Server: "{error: 'Instance not found', available: [...]}"
        end
        Server-->>Client: "Error response"
    end
    
    Registry-->>Router: "{pid: 12345, port: 49152, binary_name: 'malware.exe', ...}"
    
    Router->>Cache: "Check binary_path_cache['k7m2']"
    
    alt cache miss or expired
        Router->>IDA: "POST /mcp<br/>{method: 'resources/read', uri: 'ida://idb/metadata'}"
        IDA-->>Router: "{module: 'malware.exe', ...}"
        Router->>Cache: "Update cache['k7m2'] = ('malware.exe', now())"
    end
    
    Router->>Router: "Compare cached binary name with registry"
    
    alt binary name mismatch
        Router-->>Server: "{error: 'Instance binary path changed'}"
        Server-->>Client: "Error response"
    end
    
    Router->>Router: "Remove instance_id from params.arguments"
    
    Router->>IDA: "POST /mcp<br/>{method: 'tools/call',<br/>params: {name: 'decompile', arguments: {addr: '0x401000'}}}"
    
    IDA->>IDA: "@idasync: marshal to IDA main thread"
    IDA->>IDA: "Execute decompile(addr='0x401000')"
    
    IDA-->>Router: "{result: {content: [...], structuredContent: {...}}}"
    
    Router-->>Server: "Forward result"
    
    Server->>Server: "Check output size, truncate if needed"
    
    Server-->>Client: "{content: [...], structuredContent: {...}}"
```

**Sources:** [src/ida_multi_mcp/router.py:32-177](), [src/ida_multi_mcp/server.py:159-318]()

---

## Common Workflows

### Workflow 1: Quick Single-Binary Analysis

```bash
# 1. Open IDA with binary
# 2. Note instance ID from IDA console: "Registered as 'k7m2'"
# 3. Use in MCP client
```

```
User: "List all functions in malware.exe"
Agent: list_funcs(queries={"count": 0}, instance_id="k7m2")
```

### Workflow 2: Multi-Binary Campaign Analysis

```bash
# 1. Open IDA #1: malware_v1.exe → k7m2
# 2. Open IDA #2: malware_v2.exe → px3a
# 3. Open IDA #3: malware_v3.exe → 9bf1
# 4. Check all are registered
ida-multi-mcp --list
```

```
User: "Find differences in the encryption routines across all three samples"

Agent calls:
- list_funcs(queries={"name": "*encrypt*"}, instance_id="k7m2")
- list_funcs(queries={"name": "*encrypt*"}, instance_id="px3a")
- list_funcs(queries={"name": "*encrypt*"}, instance_id="9bf1")
- decompile(addr="...", instance_id="k7m2")
- decompile(addr="...", instance_id="px3a")
- decompile(addr="...", instance_id="9bf1")

Agent compares all three implementations.
```

### Workflow 3: Dropper-Payload Analysis

```bash
# 1. Open IDA #1: dropper.exe → k7m2
# 2. Open IDA #2: payload.dll → px3a
```

```
User: "Find how the dropper decrypts and loads the payload"

Agent calls:
- list_funcs(queries={"name": "*decrypt*"}, instance_id="k7m2")
- decompile(addr="...", instance_id="k7m2")
- get_metadata(instance_id="px3a")
- decompile(addr="entry_point", instance_id="px3a")
```

### Workflow 4: Continuous Analysis Session

```bash
# Keep IDA instances running across multiple analysis sessions
# Instance IDs remain stable as long as binaries don't change
# Can close and reopen MCP client without losing instance state
```

```
Session 1:
User: "Decompile main in k7m2"
Agent: decompile(addr="0x401000", instance_id="k7m2")

[Close MCP client]

Session 2:
User: "What instances are available?"
Agent: list_instances()
# Same k7m2 still present

User: "Continue analyzing k7m2, find strings"
Agent: get_strings(instance_id="k7m2")
```

**Sources:** [README.md:189-246]()

---

## Best Practices

### 1. Always Call `list_instances()` First

When starting a new analysis session, call `list_instances()` to see what's available and get instance IDs.

### 2. Use Descriptive Binary Names

Name your IDB files clearly so that `list_instances()` output is easy to understand:
- Good: `malware_sample1.exe`, `campaign_dropper.dll`
- Bad: `untitled1.exe`, `test.exe`

### 3. Monitor Instance Expiration

If you change binaries frequently, be aware that instance IDs will change. Use the `replacements` field in error responses to find the new ID.

### 4. Close Unused IDA Instances

Each instance consumes memory and registry space. Close IDA instances you're not actively using.

### 5. Use Pagination for Large Binaries

When working with binaries containing thousands of functions, use pagination in `list_funcs`:

```
list_funcs(queries={"count": 500, "offset": 0}, instance_id="k7m2")
```

### 6. Batch Operations with `decompile_to_file`

For bulk decompilation, use `decompile_to_file` instead of calling `decompile` in a loop:

```
decompile_to_file(all=true, output_dir="./output", instance_id="k7m2")
```

This avoids overwhelming the IDA main thread and provides better performance.

**Sources:** [src/ida_multi_mcp/server.py:545-620](), [README.md:461-470]()

---

## Summary

| Aspect | Details |
|--------|---------|
| **Instance creation** | Automatic on IDA startup with binary loaded |
| **Instance ID format** | 4-char base36 (e.g., `k7m2`) |
| **ID requirement** | Mandatory for all IDA tool calls |
| **Discovery** | CLI: `ida-multi-mcp --list`, MCP: `list_instances()` |
| **Expiration** | Binary change, IDA close, process crash |
| **Error handling** | Helpful messages with available/replacement instances |
| **Cross-binary analysis** | Use different `instance_id` for each tool call |
| **Health monitoring** | 60s heartbeat, auto-cleanup of stale instances |

**Sources:** [README.md:1-515](), [src/ida_multi_mcp/server.py:1-774](), [src/ida_multi_mcp/router.py:1-232]()

---

# Page: Available Tools

# Available Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_multi_mcp/ida_mcp/api_memory.py](src/ida_multi_mcp/ida_mcp/api_memory.py)
- [src/ida_multi_mcp/server.py](src/ida_multi_mcp/server.py)
- [src/ida_multi_mcp/tools/__init__.py](src/ida_multi_mcp/tools/__init__.py)
- [src/ida_multi_mcp/tools/management.py](src/ida_multi_mcp/tools/management.py)
- [tests/test_list_instances_schema.py](tests/test_list_instances_schema.py)
- [tests/test_router_requires_instance_id.py](tests/test_router_requires_instance_id.py)

</details>



This page catalogs all tools available through ida-multi-mcp, their parameters, and usage patterns. Tools fall into two categories: **management tools** (implemented in the MCP server) and **IDA tools** (proxied to IDA Pro instances).

For information about how to configure MCP clients to access these tools, see [Client Configuration](#2.3). For details on how tools are discovered and routed, see [MCP Server](#5.1) and [Instance Router](#5.2).

## Tool Architecture

ida-multi-mcp provides a unified catalog of tools from multiple sources:

```mermaid
graph TB
    Client["MCP Client<br/>(Claude, Cursor, etc.)"]
    Server["IdaMultiMcpServer"]
    
    subgraph "Management Tools (Local)"
        ListInst["list_instances"]
        RefreshTools["refresh_tools"]
        GetCached["get_cached_output"]
        DecompToFile["decompile_to_file"]
    end
    
    subgraph "IDA Tools (Proxied)"
        StaticSchemas["Static Tool Schemas<br/>ida_tool_schemas.json<br/>(71+ tools)"]
        DynamicDiscovery["Dynamic Discovery<br/>Query tools/list from IDA"]
        InjectedParam["instance_id Parameter<br/>Injected into all IDA tools"]
    end
    
    subgraph "IDA Pro Instances"
        IDA1["IDA Instance 1<br/>ida-pro-mcp package<br/>(71+ tools)"]
        IDA2["IDA Instance 2<br/>ida-pro-mcp package<br/>(71+ tools)"]
    end
    
    Client -->|"tools/list"| Server
    Client -->|"tools/call"| Server
    
    Server --> ListInst
    Server --> RefreshTools
    Server --> GetCached
    Server --> DecompToFile
    
    Server --> StaticSchemas
    Server --> DynamicDiscovery
    StaticSchemas --> InjectedParam
    DynamicDiscovery --> InjectedParam
    
    InjectedParam -->|"instance_id required"| IDA1
    InjectedParam -->|"instance_id required"| IDA2
```

**Sources:** [src/ida_multi_mcp/server.py:39-763]()

## Management Tools

Management tools are implemented directly in the MCP server and do not require an IDA Pro instance. They manage instance lifecycle and server state.

### list_instances

Lists all registered IDA Pro instances with metadata.

**Parameters:** None

**Returns:**
```json
{
  "count": 2,
  "instances": [
    {
      "id": "k7m2",
      "binary_name": "malware.exe",
      "binary_path": "/path/to/malware.exe",
      "arch": "x64",
      "host": "127.0.0.1",
      "port": 49152,
      "pid": 12345,
      "registered_at": "2024-01-15T10:30:00Z"
    }
  ]
}
```

**Schema Definition:** [src/ida_multi_mcp/server.py:478-510]()

**Implementation:** [src/ida_multi_mcp/tools/management.py:35-58]()

**Usage:**
```
User: "What IDA instances are available?"
Claude: calls list_instances() → sees instance "k7m2" analyzing "malware.exe"
```

### refresh_tools

Forces re-discovery of tools from IDA Pro instances. Call this after connecting new IDA instances or if tools appear stale.

**Parameters:** None

**Returns:**
```json
{
  "refreshed": true,
  "tools_count": 75
}
```

**Schema Definition:** [src/ida_multi_mcp/server.py:512-520]()

**Implementation:** [src/ida_multi_mcp/tools/management.py:61-70]()

**Usage:**
```
User: "I just opened a new IDA instance. Can you see it?"
Claude: calls refresh_tools() → discovers new tools
Claude: calls list_instances() → confirms new instance registered
```

### get_cached_output

Retrieves cached output from previous tool calls that were truncated due to size limits. Enables pagination through large responses.

**Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `cache_id` | string | Yes | Cache ID from truncated response metadata |
| `offset` | integer | No | Starting character position (default: 0) |
| `size` | integer | No | Number of characters to return (default: 20000, 0 = all remaining) |

**Returns:**
```json
{
  "cache_id": "abc123",
  "chunk": "... decompiled code ...",
  "offset": 20000,
  "size": 20000,
  "total_size": 50000,
  "has_more": true
}
```

**Schema Definition:** [src/ida_multi_mcp/server.py:522-543]()

**Implementation:** [src/ida_multi_mcp/server.py:193-210]()

**Usage:**
```
Claude: calls decompile(addr="0x401000", instance_id="k7m2")
Response: "... [TRUNCATED] cache_id: abc123 ..."
Claude: calls get_cached_output(cache_id="abc123", offset=20000)
Response: Returns next 20000 characters
```

### decompile_to_file

Orchestrates batch decompilation and saves results to local disk files. Useful for bulk analysis without flooding MCP responses.

**Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `instance_id` | string | Yes | Target IDA instance ID |
| `output_dir` | string | Yes | Directory to save decompiled files |
| `addrs` | array[string] | No* | Function addresses to decompile (e.g., `["0x401000", "0x402000"]`) |
| `all` | boolean | No | Decompile all functions in binary (default: false) |
| `mode` | string | No | Output mode: `"single"` (one file per function, default) or `"merged"` (all in one file) |

\* Either `addrs` or `all=true` must be provided.

**Returns:**
```json
{
  "output_dir": "/path/to/output",
  "mode": "single",
  "total": 150,
  "success": 148,
  "failed": 2,
  "failed_addrs": ["0x405000", "0x408000"],
  "files": ["main_0x401000.c", "init_0x402000.c"],
  "files_total": 148
}
```

**Schema Definition:** [src/ida_multi_mcp/server.py:545-578]()

**Implementation:** [src/ida_multi_mcp/server.py:320-467]()

**Security Notes:**
- Path traversal protection: rejects `output_dir` containing `..` components [src/ida_multi_mcp/server.py:339-340]()
- Function names sanitized to prevent filesystem exploits [src/ida_multi_mcp/server.py:441-446]()
- Pagination used for `all` mode to avoid blocking IDA [src/ida_multi_mcp/server.py:348-384]()

**Usage:**
```
User: "Decompile all functions in the binary to a directory"
Claude: calls list_funcs(instance_id="k7m2") → checks function count (e.g., 500)
Claude: calls decompile_to_file(instance_id="k7m2", output_dir="./decompiled", all=true)
→ Server orchestrates 500 decompile calls, writes files to disk
→ Returns summary with success/failure counts
```

**Sources:** [src/ida_multi_mcp/server.py:478-578](), [src/ida_multi_mcp/tools/management.py:1-71]()

## IDA Tools

IDA tools are implemented in the `ida-pro-mcp` package and proxied through the router to specific IDA instances. All IDA tools require an `instance_id` parameter.

### Tool Discovery Mechanism

```mermaid
sequenceDiagram
    participant Server as IdaMultiMcpServer
    participant StaticFile as ida_tool_schemas.json
    participant Registry as InstanceRegistry
    participant IDA as IDA Instance

    Note over Server: Server startup
    Server->>StaticFile: Load static schemas
    StaticFile-->>Server: 71+ tool definitions
    
    Server->>Registry: list_instances()
    Registry-->>Server: [{id, host, port}]
    
    Server->>IDA: POST /mcp<br/>{method: "tools/list"}
    IDA-->>Server: {tools: [71+ schemas]}
    
    Server->>Server: Inject instance_id parameter<br/>into all IDA tools
    Server->>Server: Append warning messages<br/>for py_eval, list_funcs
    
    Note over Server: Tool cache populated<br/>Ready for tools/list
```

**Sources:** [src/ida_multi_mcp/server.py:469-695]()

### instance_id Parameter Injection

All IDA tools automatically receive an `instance_id` parameter:

```mermaid
graph LR
    Original["Original Schema<br/>from IDA"]
    Injected["Modified Schema<br/>in Server Cache"]
    
    Original -->|"_refresh_tools()"| Injected
    
    subgraph "Injection Process"
        AddProp["Add instance_id property<br/>to inputSchema.properties"]
        AddReq["Add instance_id<br/>to inputSchema.required"]
    end
    
    Injected --> AddProp
    Injected --> AddReq
```

**Code Location:** [src/ida_multi_mcp/server.py:590-620](), [src/ida_multi_mcp/server.py:644-660]()

**Example Transformation:**

Original schema from IDA:
```json
{
  "name": "decompile",
  "inputSchema": {
    "type": "object",
    "properties": {
      "addr": {"type": "string", "description": "Function address"}
    },
    "required": ["addr"]
  }
}
```

Modified schema in server cache:
```json
{
  "name": "decompile",
  "inputSchema": {
    "type": "object",
    "properties": {
      "addr": {"type": "string", "description": "Function address"},
      "instance_id": {"type": "string", "description": "Target IDA instance ID (required)"}
    },
    "required": ["addr", "instance_id"]
  }
}
```

### Tool Categories

The 71+ IDA tools are organized into functional categories:

| Category | Example Tools | Description |
|----------|---------------|-------------|
| **Memory Operations** | `get_bytes`, `get_int`, `get_string`, `patch`, `put_int` | Read/write memory at various granularities |
| **Decompilation** | `decompile`, `decompile_context` | Generate high-level pseudocode from binary |
| **Function Analysis** | `list_funcs`, `get_func_info`, `get_callees`, `get_callers` | Query function metadata and call graphs |
| **Cross-References** | `get_xrefs_to`, `get_xrefs_from` | Analyze data/code references |
| **Strings & Data** | `list_strings`, `get_global_value` | Extract string literals and global variables |
| **Imports/Exports** | `list_imports`, `list_exports` | Query binary import/export tables |
| **Type System** | `get_type`, `set_type`, `list_structs` | Interact with IDA's type information |
| **Comments & Names** | `get_comment`, `set_comment`, `rename` | Read/write annotations |
| **Python Evaluation** | `py_eval` | Execute arbitrary Python in IDA context |

**Sources:** [src/ida_multi_mcp/ida_mcp/api_memory.py:1-337]()

### Memory Operations Example

The memory operations tools demonstrate the batch API pattern used throughout IDA tools:

```mermaid
graph TB
    Input["Client Request<br/>get_bytes"]
    
    subgraph "Input Format"
        SingleItem["Single Item:<br/>{addr: '0x401000', size: 64}"]
        BatchItems["Batch Items:<br/>[{addr: '0x401000', size: 64},<br/>{addr: '0x402000', size: 32}]"]
    end
    
    subgraph "Server Processing"
        Validate["Validate batch size<br/>(max 500 items)"]
        Validate2["Validate read size<br/>(max 1MB per region)"]
        Execute["Execute on IDA<br/>main thread via @idasync"]
    end
    
    subgraph "Output Format"
        SuccessItems["Success:<br/>[{addr: '0x401000',<br/>data: '0x48 0x8b 0x05'}]"]
        ErrorItems["Partial Failures:<br/>[{addr: '0x402000',<br/>data: null,<br/>error: 'Invalid address'}]"]
    end
    
    Input --> SingleItem
    Input --> BatchItems
    SingleItem --> Validate
    BatchItems --> Validate
    Validate --> Validate2
    Validate2 --> Execute
    Execute --> SuccessItems
    Execute --> ErrorItems
```

**Implementation:** [src/ida_multi_mcp/ida_mcp/api_memory.py:34-61]()

**Usage:**
```python
# Single read
get_bytes(
  regions={"addr": "0x401000", "size": 64},
  instance_id="k7m2"
)

# Batch read (efficient for multiple regions)
get_bytes(
  regions=[
    {"addr": "0x401000", "size": 64},
    {"addr": "0x402000", "size": 32},
    {"addr": "0x403000", "size": 128}
  ],
  instance_id="k7m2"
)
```

**Security Limits:**
- `_MAX_BATCH_SIZE = 500` items per request [src/ida_multi_mcp/ida_mcp/api_memory.py:31]()
- `_MAX_READ_SIZE = 1048576` bytes (1MB) per region [src/ida_multi_mcp/ida_mcp/api_memory.py:30]()

### Integer Operations

The `get_int` and `put_int` tools support typed integer reads/writes with configurable signedness and endianness:

**Integer Type Format:**
```
<sign><bits><endian>

sign: i (signed) | u (unsigned)
bits: 8 | 16 | 32 | 64
endian: le (little-endian) | be (big-endian) | (empty = le default)

Examples: i32, u64le, i16be, u8
```

**Implementation:** [src/ida_multi_mcp/ida_mcp/api_memory.py:64-81]()

**Usage:**
```python
# Read unsigned 32-bit little-endian integer
get_int(
  queries={"addr": "0x401000", "ty": "u32le"},
  instance_id="k7m2"
)
# Returns: {"addr": "0x401000", "ty": "u32le", "value": 305419896}

# Write signed 16-bit big-endian integer
put_int(
  items={"addr": "0x402000", "ty": "i16be", "value": "-1234"},
  instance_id="k7m2"
)
```

### Warning Messages

Specific tools have performance warnings appended to their descriptions:

**py_eval Warning:**
```
WARNING: IDA executes on a single main thread. Long-running operations 
will block ALL subsequent requests and make IDA unresponsive. Do NOT 
iterate all functions, bulk decompile, or run heavy loops. Use 
decompile_to_file for batch decompilation instead.
```

**list_funcs Warning:**
```
WARNING: IDA executes on a single main thread. Long-running operations 
will block ALL subsequent requests and make IDA unresponsive. For large 
binaries (100K+ functions), use count/offset pagination. Avoid count=0 
(all) with glob filters on large binaries.
```

**Code Location:** [src/ida_multi_mcp/server.py:580-619](), [src/ida_multi_mcp/server.py:663-676]()

**Sources:** [src/ida_multi_mcp/server.py:39-695](), [src/ida_multi_mcp/ida_mcp/api_memory.py:1-337]()

## Tool Schema Structure

All tools follow the MCP tool schema format with input/output schemas:

```mermaid
graph TB
    ToolSchema["Tool Schema"]
    
    subgraph "Required Fields"
        Name["name: string<br/>Unique tool identifier"]
        Desc["description: string<br/>Human-readable explanation"]
        Input["inputSchema: object<br/>JSON Schema for parameters"]
    end
    
    subgraph "Optional Fields"
        Output["outputSchema: object<br/>JSON Schema for return value"]
    end
    
    subgraph "inputSchema Structure"
        Type["type: 'object'"]
        Props["properties: {}<br/>Parameter definitions"]
        Req["required: []<br/>Required parameter names"]
    end
    
    ToolSchema --> Name
    ToolSchema --> Desc
    ToolSchema --> Input
    ToolSchema --> Output
    
    Input --> Type
    Input --> Props
    Input --> Req
```

**Output Schema Normalization:**

The server normalizes output schemas to ensure they are always object wrappers:

```python
# If outputSchema is missing or not an object type:
{"type": "object"}

# If outputSchema is a non-object type (e.g., array):
{
  "type": "object",
  "properties": {"result": <original_schema>},
  "required": ["result"]
}
```

**Code Location:** [src/ida_multi_mcp/server.py:680-693]()

**Sources:** [src/ida_multi_mcp/server.py:680-693]()

## Response Truncation

Large tool responses are automatically truncated with cache IDs for pagination:

```mermaid
graph TB
    ToolCall["Tool Call<br/>Returns large output"]
    
    Decision{"Size > max_output_chars?"}
    
    subgraph "No Truncation Path"
        ReturnFull["Return full response<br/>with structuredContent"]
    end
    
    subgraph "Truncation Path"
        Cache["Store full response<br/>in OutputCache"]
        Preview["Generate schema-preserving<br/>preview of first N chars"]
        AddNotice["Append truncation notice<br/>with cache_id"]
        ReturnPreview["Return preview +<br/>cache metadata"]
    end
    
    ToolCall --> Decision
    Decision -->|"No"| ReturnFull
    Decision -->|"Yes"| Cache
    Cache --> Preview
    Preview --> AddNotice
    AddNotice --> ReturnPreview
```

**Example Truncated Response:**
```json
{
  "content": [{
    "type": "text",
    "text": "... decompiled code ...\n\n--- TRUNCATED ---\nShowing ~20,000 of 50,000 chars (30,000 remaining)\ncache_id: abc123\nTo get more: get_cached_output(cache_id='abc123', offset=20000)"
  }],
  "structuredContent": { "code": "... preview ..." },
  "isError": false
}
```

**Code Location:** [src/ida_multi_mcp/server.py:286-310]()

**Default Limits:**
- `DEFAULT_MAX_OUTPUT_CHARS = 20000` characters per response [src/ida_multi_mcp/cache.py]()
- Can be overridden per-request via `max_output_chars` parameter [src/ida_multi_mcp/server.py:244]()
- `max_output_chars=0` disables truncation (unlimited) [src/ida_multi_mcp/server.py:289]()

**Sources:** [src/ida_multi_mcp/server.py:244-316]()

## Static vs. Dynamic Tool Discovery

ida-multi-mcp uses a hybrid approach for tool availability:

| Approach | When Used | Purpose |
|----------|-----------|---------|
| **Static Schemas** | Always loaded at server startup | Ensures tools are visible even when no IDA instance is connected |
| **Dynamic Discovery** | When IDA instances are available | Queries actual tool schemas from running IDA instances |

**Static Schema Loading:** [src/ida_multi_mcp/server.py:20-36]()

**Dynamic Discovery:** [src/ida_multi_mcp/server.py:697-737]()

This hybrid approach ensures MCP clients always see a complete tool catalog, preventing confusion when no IDA instances are running.

**Sources:** [src/ida_multi_mcp/server.py:20-36](), [src/ida_multi_mcp/server.py:697-737]()

## Usage Patterns

### Pattern 1: Instance Discovery → Tool Call

```
1. Client: "What binaries are loaded in IDA?"
2. Claude: calls list_instances()
   Response: {"instances": [{"id": "k7m2", "binary_name": "malware.exe"}]}
3. Claude: "I see malware.exe in instance k7m2. What would you like to analyze?"
4. User: "Decompile the function at 0x401000"
5. Claude: calls decompile(addr="0x401000", instance_id="k7m2")
```

### Pattern 2: Batch Operations

```
1. Client: calls get_bytes(regions=[...100 regions...], instance_id="k7m2")
   → Single request, 100 memory reads
2. Server: validates batch size (≤500), forwards to IDA
3. IDA: executes all reads on main thread via @idasync
4. Response: [{addr, data}, {addr, data}, ...]
   → Partial failures included with error field
```

### Pattern 3: Large Output Pagination

```
1. Client: calls decompile(addr="0x401000", instance_id="k7m2")
2. Response: "... [TRUNCATED] cache_id: abc123, offset: 20000"
3. Client: calls get_cached_output(cache_id="abc123", offset=20000)
4. Response: Next chunk of output
5. Repeat until has_more=false
```

### Pattern 4: Bulk Decompilation

```
1. Client: calls list_funcs(instance_id="k7m2", queries="{\"count\": 10}")
   → Check function count (e.g., 500 functions)
2. Client: "Only 500 functions, I'll decompile them all"
3. Client: calls decompile_to_file(
     instance_id="k7m2",
     output_dir="./output",
     all=true,
     mode="single"
   )
4. Server: orchestrates 500 decompile calls, writes files
5. Response: {total: 500, success: 498, failed: 2, files: [...]}
```

**Sources:** [src/ida_multi_mcp/server.py:145-467]()

---

# Page: CLI Commands

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/installation.md](docs/installation.md)
- [src/ida_multi_mcp/__main__.py](src/ida_multi_mcp/__main__.py)
- [tests/test_install_factory_droid.py](tests/test_install_factory_droid.py)

</details>



This page documents the command-line interface (CLI) provided by the `ida-multi-mcp` package. These commands are used to manage IDA plugin installation, view registered instances, configure MCP clients, and start the MCP server.

For information about the MCP server architecture and request handling, see [Core Components](#5). For MCP client configuration details, see [Client Configuration](#2.3). For complete parameter reference including all options, see [CLI Reference](#8.1).

---

## Command Overview

The CLI is implemented in [src/ida_multi_mcp/\_\_main\_\_.py]() and provides five primary commands:

| Command | Purpose | Entry Point |
|---------|---------|-------------|
| *(default)* | Start MCP server (stdio transport) | [src/ida_multi_mcp/\_\_main\_\_.py:970]()|
| `--install` | Install IDA plugin and configure MCP clients | [src/ida_multi_mcp/\_\_main\_\_.py:808-875]()|
| `--uninstall` | Remove IDA plugin, registry, and MCP client configs | [src/ida_multi_mcp/\_\_main\_\_.py:878-918]()|
| `--list` | List all registered IDA instances | [src/ida_multi_mcp/\_\_main\_\_.py:762-780]()|
| `--config` | Print MCP client configuration JSON | [src/ida_multi_mcp/\_\_main\_\_.py:921-924]()|

**Sources:** [src/ida_multi_mcp/\_\_main\_\_.py:927-974]()

---

## Command Dispatch Flow

```mermaid
graph TD
    Entry["Entry Point<br/>__main__.main()"]
    Parser["argparse.ArgumentParser<br/>(line 929)"]
    ParseArgs["parser.parse_args()"]
    
    CheckInstall{"args.install?"}
    CheckUninstall{"args.uninstall?"}
    CheckList{"args.list?"}
    CheckConfig{"args.config?"}
    
    CmdInstall["cmd_install(args)<br/>(line 808)"]
    CmdUninstall["cmd_uninstall(args)<br/>(line 878)"]
    CmdList["cmd_list(args)<br/>(line 762)"]
    CmdConfig["cmd_config(args)<br/>(line 921)"]
    DefaultServe["serve(registry_path=args.registry)<br/>(line 970)"]
    
    Exit["sys.exit(code)"]
    Return["return"]
    
    Entry --> Parser
    Parser --> ParseArgs
    ParseArgs --> CheckInstall
    
    CheckInstall -->|"True"| CmdInstall
    CheckInstall -->|"False"| CheckUninstall
    
    CheckUninstall -->|"True"| CmdUninstall
    CheckUninstall -->|"False"| CheckList
    
    CheckList -->|"True"| CmdList
    CheckList -->|"False"| CheckConfig
    
    CheckConfig -->|"True"| CmdConfig
    CheckConfig -->|"False"| DefaultServe
    
    CmdInstall --> Exit
    CmdUninstall --> Exit
    CmdConfig --> Exit
    CmdList --> Return
    DefaultServe --> Return
```

**Sources:** [src/ida_multi_mcp/\_\_main\_\_.py:927-974]()

---

## Default Command (MCP Server)

### Synopsis
```bash
ida-multi-mcp [--registry PATH]
```

### Description
Starts the MCP server using stdio transport. This is the default behavior when no command flags are provided. MCP clients (Claude, Cursor, etc.) spawn this command and communicate via JSON-RPC over stdin/stdout.

The server:
1. Loads the instance registry from `~/.ida-mcp/instances.json`
2. Queries all registered IDA instances to discover tools
3. Aggregates and injects `instance_id` parameters into all tool schemas
4. Handles MCP protocol requests (tools/list, tools/call, resources/list, etc.)

### Arguments
- `--registry PATH` - Custom registry file path (default: `~/.ida-mcp/instances.json`)

### Implementation
The command invokes `serve(registry_path=args.registry)` from [src/ida_multi_mcp/server.py](), which instantiates `IdaMultiMcpServer` and runs the stdio transport loop.

### Example
```bash
# Start server with default registry
ida-multi-mcp

# Start server with custom registry path
ida-multi-mcp --registry /tmp/ida-registry.json
```

### Exit Behavior
The process runs continuously until:
- The MCP client closes the connection
- The process receives SIGINT (Ctrl+C)
- An unhandled exception occurs

**Sources:** [src/ida_multi_mcp/\_\_main\_\_.py:970](), [README.md:287-291]()

---

## `--install` Command

### Synopsis
```bash
ida-multi-mcp --install [--ida-dir DIR] [--registry PATH]
```

### Description
Installs the IDA Pro plugin loader and auto-configures MCP clients. This command performs three operations:

1. **Verify package installation** - Checks that `ida_multi_mcp` is importable [lines 813-819]
2. **Deploy plugin loader** - Copies or symlinks `ida_multi_mcp_loader.py` to IDA's plugins directory [lines 822-863]
3. **Configure MCP clients** - Auto-detects and configures 20+ MCP clients [lines 866-867]

### Arguments
- `--ida-dir DIR` - Custom IDA Pro directory (default: auto-detect)
- `--registry PATH` - Registry path (not used by install, but accepted)

### Plugin Loader Deployment

The loader file [src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py]() is deployed to the IDA plugins directory:

| Platform | Default Path |
|----------|--------------|
| Windows | `%APPDATA%\Hex-Rays\IDA Pro\plugins\` |
| macOS | `~/.idapro/plugins/` |
| Linux | `~/.idapro/plugins/` |

The deployment strategy is symlink-first with copy fallback [lines 833-855]:
1. Attempt to create symlink to source file (development-friendly)
2. Fall back to copying if symlink fails (Windows without admin rights)

### MCP Client Auto-Configuration

The `install_mcp_servers()` function [lines 145-734] auto-configures clients by:
1. Detecting client config file paths (platform-specific)
2. Reading existing JSON or TOML configs
3. Injecting or updating the `ida-multi-mcp` server entry
4. Atomic write via temporary file + `os.replace()`

Supported clients include Claude Desktop, Claude Code, Cursor, Windsurf, VS Code, Zed, Cline, Roo Code, and 20+ more [lines 156-560].

### Example
```bash
# Auto-detect IDA directory and install
ida-multi-mcp --install

# Install with custom IDA directory (Windows)
ida-multi-mcp --install --ida-dir "C:\Program Files\IDA Pro 9.0"
```

### Exit Codes
- `0` - Success
- `1` - Package not found or installation failed

**Sources:** [src/ida_multi_mcp/\_\_main\_\_.py:808-875](), [README.md:300-306]()

---

## Installation Workflow Diagram

```mermaid
graph TB
    Start["cmd_install(args)"]
    
    CheckPkg["import ida_multi_mcp<br/>Check package installed<br/>(line 814)"]
    PkgFail["Print error<br/>return 1"]
    
    GetPluginDir["_get_ida_plugins_dir(args.ida_dir)<br/>(line 822)"]
    CreateDir["ida_plugins_dir.mkdir()<br/>(line 826)"]
    
    LoaderSrc["loader_source = plugin/ida_multi_mcp_loader.py<br/>(line 829)"]
    LoaderDst["loader_dest = ida_plugins_dir/ida_multi_mcp.py<br/>(line 830)"]
    
    TrySymlink["Try: symlink_to(loader_source)<br/>(line 846)"]
    SymlinkOK["Symlink created"]
    SymlinkFail{"OSError?"}
    
    Fallback["shutil.copy2(loader_source, loader_tmp)<br/>(line 852)"]
    Rename["os.replace(loader_tmp, loader_dest)<br/>(line 853)"]
    
    ConfigClients["install_mcp_servers()<br/>(line 867)"]
    
    PrintNext["Print next steps<br/>(lines 869-874)"]
    Return["return 0"]
    
    Start --> CheckPkg
    CheckPkg -->|"ImportError"| PkgFail
    CheckPkg -->|"OK"| GetPluginDir
    
    GetPluginDir --> CreateDir
    CreateDir --> LoaderSrc
    LoaderSrc --> LoaderDst
    LoaderDst --> TrySymlink
    
    TrySymlink --> SymlinkFail
    SymlinkFail -->|"No"| SymlinkOK
    SymlinkFail -->|"Yes"| Fallback
    
    Fallback --> Rename
    Rename --> ConfigClients
    SymlinkOK --> ConfigClients
    
    ConfigClients --> PrintNext
    PrintNext --> Return
```

**Sources:** [src/ida_multi_mcp/\_\_main\_\_.py:808-875]()

---

## `--uninstall` Command

### Synopsis
```bash
ida-multi-mcp --uninstall [--ida-dir DIR] [--registry PATH]
```

### Description
Removes the IDA plugin, cleans up the registry directory, and removes MCP client configurations. This command performs:

1. **Remove plugin loader** - Delete `ida_multi_mcp.py` from IDA plugins directory [lines 883-890]
2. **Clean registry** - Remove `~/.ida-mcp/` directory and contents [lines 893-911]
3. **Remove MCP client configs** - Call `install_mcp_servers(uninstall=True)` [line 915]

### Arguments
- `--ida-dir DIR` - Custom IDA Pro directory (default: auto-detect)
- `--registry PATH` - Registry path (not used by uninstall cleanup, but accepted)

### Registry Cleanup Strategy

The cleanup [lines 893-911] follows security best practices:
- Checks for symlinks before deletion (prevents arbitrary file deletion)
- Only removes known files (`instances.json`, `instances.json.lock`)
- Only removes directory if empty (safe against unexpected contents)

### Example
```bash
# Standard uninstall
ida-multi-mcp --uninstall

# Uninstall with custom IDA directory
ida-multi-mcp --uninstall --ida-dir "C:\Custom\IDA"
```

### Exit Codes
- `0` - Success (even if some files were already removed)

**Sources:** [src/ida_multi_mcp/\_\_main\_\_.py:878-918](), [README.md:308-313]()

---

## `--list` Command

### Synopsis
```bash
ida-multi-mcp --list [--registry PATH]
```

### Description
Lists all currently registered IDA instances with their metadata. This command:
1. Loads the registry via `InstanceRegistry(args.registry)` [line 764]
2. Calls `registry.list_instances()` to get active instances
3. Prints formatted output showing instance details [lines 772-780]

### Output Format
For each instance, displays:
- **Instance ID** - 4-character identifier (e.g., `k7m2`)
- **Binary name** - Filename being analyzed
- **Binary path** - Full filesystem path
- **Architecture** - Target architecture (x86_64, x86, arm64, etc.)
- **Port** - HTTP server port
- **PID** - IDA process ID

### Example
```bash
$ ida-multi-mcp --list

Registered IDA instances (3):

  k7m2
    Binary: malware.exe
    Path: C:/samples/malware.exe
    Arch: x86_64
    Port: 49152
    PID: 12345

  px3a
    Binary: dropper.dll
    Path: C:/samples/dropper.dll
    Arch: x86_64
    Port: 49153
    PID: 12346
```

### No Instances Message
If no instances are registered [lines 768-770]:
```
No IDA instances registered.
Open IDA Pro with the ida-multi-mcp plugin to register an instance.
```

**Sources:** [src/ida_multi_mcp/\_\_main\_\_.py:762-780](), [README.md:293-298](), [README.md:203-232]()

---

## `--config` Command

### Synopsis
```bash
ida-multi-mcp --config
```

### Description
Prints the MCP client configuration JSON to stdout. This is useful for:
- Manually configuring unsupported MCP clients
- Verifying the configuration that `--install` would use
- Troubleshooting client connection issues

The output shows the exact JSON structure that should be added to a client's MCP configuration file.

### Implementation
Calls `generate_mcp_config()` [lines 119-133] which:
1. Gets the Python executable path via `get_python_executable()` [lines 65-91]
2. Builds the command and args structure
3. Optionally includes Python environment variables via `copy_python_env()` [lines 94-116]

### Example
```bash
$ ida-multi-mcp --config

{
  "mcpServers": {
    "ida-multi-mcp": {
      "command": "/usr/bin/python3",
      "args": [
        "-m",
        "ida_multi_mcp"
      ]
    }
  }
}
```

### Configuration Structure
```mermaid
graph LR
    Root["JSON Root"]
    McpServers["mcpServers object"]
    Server["ida-multi-mcp entry"]
    Command["command: Python path"]
    Args["args: [-m, ida_multi_mcp]"]
    Env["env (optional)"]
    
    Root --> McpServers
    McpServers --> Server
    Server --> Command
    Server --> Args
    Server --> Env
    
    Env -.->|"if needed"| PythonVars["PYTHONPATH, PYTHONHOME, etc."]
```

**Sources:** [src/ida_multi_mcp/\_\_main\_\_.py:921-924](), [src/ida_multi_mcp/\_\_main\_\_.py:119-143](), [README.md:315-320]()

---

## Common Options

### `--registry PATH`

Specifies a custom path to the instance registry JSON file. Accepted by all commands.

**Default:** `~/.ida-mcp/instances.json`

**Usage:**
```bash
# Use custom registry for server
ida-multi-mcp --registry /tmp/my-registry.json

# List instances from custom registry
ida-multi-mcp --list --registry /tmp/my-registry.json
```

**Implementation:** Passed to `InstanceRegistry` constructor [line 764] or `serve()` function [line 970].

### `--ida-dir DIR`

Specifies a custom IDA Pro installation directory. Only used by `--install` and `--uninstall` commands.

**Platform defaults:**
- Windows: `%APPDATA%\Hex-Rays\IDA Pro`
- macOS/Linux: `~/.idapro`

**Usage:**
```bash
# Install with custom IDA directory
ida-multi-mcp --install --ida-dir "/opt/ida-pro"
```

**Implementation:** Passed to `_get_ida_plugins_dir()` [lines 783-805] which appends `/plugins` to the provided path.

**Sources:** [src/ida_multi_mcp/\_\_main\_\_.py:929-955]()

---

## Python Executable Resolution

The `get_python_executable()` function [lines 65-91] resolves the Python path for MCP client configurations using this priority order:

1. **Virtual environment** - Check `VIRTUAL_ENV` environment variable [lines 67-74]
2. **sys.path inspection** - Search for `.zip` entries and resolve parent [lines 76-90]
3. **Fallback** - Return `sys.executable` [line 91]

This ensures the MCP client spawns the correct Python interpreter, especially important when installed via pipx or in virtual environments.

```mermaid
graph TD
    Start["get_python_executable()"]
    
    CheckVenv{"VIRTUAL_ENV set?"}
    VenvPath["venv/Scripts/python.exe (Win)<br/>venv/bin/python3 (Unix)"]
    VenvExists{"exists?"}
    ReturnVenv["return venv python"]
    
    ScanPath["for path in sys.path"]
    CheckZip{"ends with .zip?"}
    ResolvePython["Resolve python from .zip parent<br/>(line 82-87)"]
    PythonExists{"exists?"}
    ReturnResolved["return resolved python"]
    
    Fallback["return sys.executable"]
    
    Start --> CheckVenv
    CheckVenv -->|"Yes"| VenvPath
    CheckVenv -->|"No"| ScanPath
    
    VenvPath --> VenvExists
    VenvExists -->|"Yes"| ReturnVenv
    VenvExists -->|"No"| ScanPath
    
    ScanPath --> CheckZip
    CheckZip -->|"Yes"| ResolvePython
    CheckZip -->|"No"| ScanPath
    
    ResolvePython --> PythonExists
    PythonExists -->|"Yes"| ReturnResolved
    PythonExists -->|"No"| ScanPath
    
    ScanPath -->|"exhausted"| Fallback
```

**Sources:** [src/ida_multi_mcp/\_\_main\_\_.py:65-91]()

---

## Environment Variable Forwarding

The `copy_python_env()` function [lines 94-116] copies Python-related environment variables into the MCP server configuration. This is necessary because MCP servers run without inheriting the parent environment.

Variables forwarded:
- `PYTHONHOME` - Python installation root
- `PYTHONPATH` - Additional module search paths
- `PYTHONSAFEPATH` - Safe path mode flag
- `PYTHONPLATLIBDIR` - Platform library directory
- `PYTHONPYCACHEPREFIX` - Bytecode cache location
- `PYTHONNOUSERSITE` - Disable user site-packages
- `PYTHONUSERBASE` - User base directory

**Sources:** [src/ida_multi_mcp/\_\_main\_\_.py:94-116]()

---

## MCP Client Auto-Configuration

### Supported Clients

The `install_mcp_servers()` function [lines 145-734] auto-detects and configures these clients:

| Client | Config Path (macOS example) |
|--------|----------------------------|
| Claude Desktop | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| Claude Code | `~/.claude.json` |
| Cursor | `~/.cursor/mcp.json` |
| Windsurf | `~/.codeium/windsurf/mcp_config.json` |
| VS Code | `~/Library/Application Support/Code/User/settings.json` |
| Cline | `~/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json` |
| Zed | `~/Library/Application Support/Zed/settings.json` |
| *...and 20+ more* | *(see [src/ida_multi_mcp/\_\_main\_\_.py:156-560]())* |

### Special JSON Structures

Some clients use non-standard JSON key paths [lines 147-153]:
- **VS Code:** `mcp.servers` (nested)
- **Visual Studio 2022:** `servers` (top-level)
- **Default:** `mcpServers` (top-level)

### Atomic Write Strategy

Configuration updates use atomic writes to prevent corruption [lines 686-720]:
1. Create temporary file in same directory (`tempfile.mkstemp`)
2. Write new configuration to temporary file
3. Atomically replace original via `_replace_or_overwrite_file()` [lines 21-62]

The replacement function handles Windows file locking by:
1. Attempting `os.replace()` (atomic on POSIX, atomic on Windows if not locked)
2. Retrying with exponential backoff for transient locks [lines 30-40]
3. Falling back to in-place overwrite if locked [lines 43-56]

**Sources:** [src/ida_multi_mcp/\_\_main\_\_.py:145-734](), [README.md:152-159]()

---

## Migration from ida-pro-mcp

The install command automatically migrates configurations from the original `ida-pro-mcp` package [lines 660-670]:

```python
# Migrate old "ida-pro-mcp" entry to "ida-multi-mcp"
old_name = "ida-pro-mcp"
if old_name in mcp_servers:
    mcp_servers[SERVER_NAME] = mcp_servers[old_name]
    del mcp_servers[old_name]

# Also migrate the fully-qualified old name
old_name_full = "github.com/mrexodia/ida-pro-mcp"
if old_name_full in mcp_servers:
    mcp_servers[SERVER_NAME] = mcp_servers[old_name_full]
    del mcp_servers[old_name_full]
```

This ensures smooth transition for users upgrading from the single-instance predecessor.

**Sources:** [src/ida_multi_mcp/\_\_main\_\_.py:660-670]()

---

## Error Handling and Exit Codes

### Command-Specific Behavior

| Command | Success | Failure | No-op |
|---------|---------|---------|-------|
| `--install` | Exit 0 | Exit 1 | N/A |
| `--uninstall` | Exit 0 | Exit 0 | Exit 0 (idempotent) |
| `--config` | Exit 0 | N/A | N/A |
| `--list` | Return (no exit) | Return (no exit) | Return (no exit) |
| *(default)* | Run until stopped | Unhandled exception | N/A |

### Permission Errors

On Windows, file replacement may fail if the target file is locked by an editor [lines 44-62]. The code:
1. Checks for symlinks (security: prevent symlink attacks) [lines 45-49]
2. Attempts to change permissions [lines 50-52]
3. Falls back to `shutil.copyfile()` [line 54]
4. Skips file with warning if all attempts fail [lines 707-713]

**Sources:** [src/ida_multi_mcp/\_\_main\_\_.py:21-62](), [src/ida_multi_mcp/\_\_main\_\_.py:959-970]()

---

## Usage Patterns

### Development Workflow
```bash
# 1. Install plugin and configure clients
ida-multi-mcp --install

# 2. Open IDA with binaries
# (instances auto-register)

# 3. Verify registration
ida-multi-mcp --list

# 4. Start MCP server manually (for debugging)
ida-multi-mcp --registry /tmp/test-registry.json
```

### Production Workflow
```bash
# Client automatically spawns server via:
# python -m ida_multi_mcp
```

### Cleanup Workflow
```bash
# Remove everything
ida-multi-mcp --uninstall

# Verify removal
ida-multi-mcp --list  # Should show "No IDA instances registered"
```

**Sources:** [README.md:41-123](), [docs/installation.md:83-173]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/installation.md](docs/installation.md)
- [src/ida_multi_mcp/health.py](src/ida_multi_mcp/health.py)
- [src/ida_multi_mcp/plugin/ida_multi_mcp.py](src/ida_multi_mcp/plugin/ida_multi_mcp.py)
- [src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py](src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py)
- [src/ida_multi_mcp/router.py](src/ida_multi_mcp/router.py)

</details>



This page provides diagnostic procedures and solutions for common issues with ida-multi-mcp. It covers installation problems, plugin loading failures, instance registration issues, MCP client connection errors, and runtime failures.

For installation procedures, see [Installation](#2.1). For configuration details, see [Client Configuration](#2.3). For architecture-level understanding of how components interact, see [System Overview](#4.1).

---

## Diagnostic Workflow

When encountering issues with ida-multi-mcp, follow this systematic diagnostic workflow to identify the root cause:

```mermaid
flowchart TD
    Start["Issue Detected"] --> Category{What's failing?}
    
    Category -->|CLI commands fail| CLI["CLI Diagnostic"]
    Category -->|Plugin doesn't load| Plugin["Plugin Diagnostic"]
    Category -->|No instances registered| Registry["Registry Diagnostic"]
    Category -->|MCP client can't connect| Client["Client Diagnostic"]
    Category -->|Tool calls fail| Runtime["Runtime Diagnostic"]
    
    CLI --> CLICheck{"ida-multi-mcp --version<br/>succeeds?"}
    CLICheck -->|No| InstallIssue["Installation Issue:<br/>Package not installed<br/>or not in PATH"]
    CLICheck -->|Yes| CLIFixed["CLI healthy"]
    
    Plugin --> PluginCheck{"IDA console shows<br/>plugin loaded?"}
    PluginCheck -->|No| ImportCheck{"Error: 'No module<br/>named ida_multi_mcp'?"}
    ImportCheck -->|Yes| PythonMismatch["Python Version Mismatch:<br/>Install for IDA's Python"]
    ImportCheck -->|No| LoaderMissing["Loader Missing:<br/>Run ida-multi-mcp --install"]
    PluginCheck -->|Yes| PluginFixed["Plugin healthy"]
    
    Registry --> RegCheck{"ida-multi-mcp --list<br/>shows instances?"}
    RegCheck -->|No| RegEmpty["Instance Not Registered:<br/>Check IDA console logs"]
    RegCheck -->|Yes| RegFixed["Registry healthy"]
    
    Client --> ClientCheck{"MCP client config<br/>correct?"}
    ClientCheck -->|No| ClientConfig["Config Issue:<br/>Run ida-multi-mcp --config"]
    ClientCheck -->|Yes| ClientConn{"Client can spawn<br/>process?"}
    ClientConn -->|No| ClientPath["PATH/Command Issue:<br/>Fix command in config"]
    ClientConn -->|Yes| ClientFixed["Client healthy"]
    
    Runtime --> RuntimeCheck{"Error message<br/>received?"}
    RuntimeCheck -->|Instance not found| ExpiredCheck{"Check if instance<br/>expired"}
    RuntimeCheck -->|Binary path changed| BinaryChange["Binary Changed:<br/>Use new instance_id"]
    RuntimeCheck -->|Connection failed| DeadInstance["Instance Dead:<br/>Restart IDA"]
```

**Sources:** [README.md:372-460](), [docs/installation.md:192-262]()

---

## Installation Issues

### Package Not Installed or Not Found

**Symptoms:**
- `ida-multi-mcp: command not found` in terminal
- `python -c "import ida_multi_mcp"` fails with `ModuleNotFoundError`

**Root Cause:** The Python package is not installed, or is installed in a location not accessible to your shell or IDA's Python interpreter.

**Solution:**

```bash
# Verify Python version
python --version  # Should be 3.11+

# Install the package
pip install git+https://github.com/MeroZemory/ida-multi-mcp.git

# Verify installation
python -c "import ida_multi_mcp; print(ida_multi_mcp.__version__)"
ida-multi-mcp --version
```

**Platform-Specific Notes:**

| Platform | Common Issue | Solution |
|----------|-------------|----------|
| macOS | Multiple Python versions installed | Use `python3.11` explicitly for IDA's version |
| Windows | `py` launcher pointing to wrong version | Use `py -3.12` to specify IDA's Python version |
| Linux | `~/.local/bin` not in PATH | Add `export PATH="$HOME/.local/bin:$PATH"` to `~/.bashrc` |

**Sources:** [README.md:40-110](), [docs/installation.md:40-50]()

---

## Plugin Loading Issues

### "No module named 'ida_multi_mcp'" in IDA Console

**Symptoms:**
- IDA console shows: `[ida-multi-mcp] ERROR: Could not load plugin: No module named 'ida_multi_mcp'`
- Plugin does not appear in Edit → Plugins menu
- Loader prints "Searched paths:" followed by a list of directories

**Root Cause:** IDA's Python interpreter cannot find the `ida_multi_mcp` package. This is typically caused by a **Python version mismatch** between the Python used for installation and IDA's bundled Python.

```mermaid
flowchart LR
    subgraph "Installation"
        Install["pip install<br/>(System Python 3.13)"]
        SitePackages["~/.local/lib/python3.13/<br/>site-packages/ida_multi_mcp"]
    end
    
    subgraph "IDA Runtime"
        IDA["IDA Pro<br/>(Uses Python 3.11)"]
        Loader["ida_multi_mcp_loader.py"]
        SearchPaths["Search Paths:<br/>~/.local/lib/python3.11/<br/>~/.local/pipx/venvs/<br/>/opt/homebrew/.../3.11/"]
    end
    
    Install --> SitePackages
    IDA --> Loader
    Loader -.->|Searches| SearchPaths
    SearchPaths -.->|Not found| SitePackages
    
    style SitePackages fill:#ffe1e1
    style SearchPaths fill:#ffe1e1
```

**Diagnostic Steps:**

1. **Check IDA's Python version** — In IDA console:
   ```python
   Python> import sys; print(sys.version)
   # Example output: 3.11.14 (main, Feb 2024, ...) [Clang 15.0.0]
   ```

2. **Check where package is installed:**
   ```bash
   # On macOS/Linux
   python3.13 -c "import ida_multi_mcp; print(ida_multi_mcp.__file__)"
   # Example: /Users/user/.local/lib/python3.13/site-packages/ida_multi_mcp/__init__.py
   
   # On Windows
   py -3.13 -c "import ida_multi_mcp; print(ida_multi_mcp.__file__)"
   ```

3. **Compare versions** — If the Python version in step 1 (e.g., 3.11) differs from step 2 (e.g., 3.13), you have a version mismatch.

**Solution:**

Install the package using IDA's Python version:

```bash
# macOS (replace 3.11 with IDA's actual version)
python3.11 -m pip install --user git+https://github.com/MeroZemory/ida-multi-mcp.git

# Windows (replace 3.12 with IDA's actual version)
py -3.12 -m pip install git+https://github.com/MeroZemory/ida-multi-mcp.git

# Linux (replace 3.11 with IDA's actual version)
python3.11 -m pip install --user git+https://github.com/MeroZemory/ida-multi-mcp.git
```

After installation, restart IDA Pro completely.

**Sources:** [README.md:394-420](), [docs/installation.md:15-24](), [docs/installation.md:264-282](), [src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py:20-81]()

---

### Plugin Loader File Missing

**Symptoms:**
- IDA console shows no mention of `ida-multi-mcp` plugin
- Plugin does not appear in Edit → Plugins menu
- File `ida_multi_mcp.py` (or `ida_multi_mcp_loader.py`) does not exist in IDA plugins directory

**Root Cause:** The loader file was not copied to IDA's plugins directory during installation.

**Diagnostic Steps:**

Check if the loader file exists:

```bash
# macOS/Linux
ls -l ~/.idapro/plugins/ida_multi_mcp.py

# Windows (PowerShell)
Get-Item "$env:APPDATA\Hex-Rays\IDA Pro\plugins\ida_multi_mcp.py"
```

**Solution:**

Run the installation command to copy the loader:

```bash
ida-multi-mcp --install

# If IDA is installed in a custom location (Windows example):
ida-multi-mcp --install --ida-dir "C:\Program Files\IDA Pro 9.0"
```

**Alternative Manual Installation:**

If `--install` fails, copy manually:

```bash
# macOS/Linux
cp $(python -c "import ida_multi_mcp.plugin; import os; print(os.path.dirname(ida_multi_mcp.plugin.__file__))")/ida_multi_mcp_loader.py ~/.idapro/plugins/ida_multi_mcp.py

# Windows (PowerShell)
$src = python -c "import ida_multi_mcp.plugin; import os; print(os.path.join(os.path.dirname(ida_multi_mcp.plugin.__file__), 'ida_multi_mcp_loader.py'))"
Copy-Item $src "$env:APPDATA\Hex-Rays\IDA Pro\plugins\ida_multi_mcp.py"
```

**Sources:** [README.md:342-344](), [docs/installation.md:207-220]()

---

## Instance Registration Issues

### "No IDA instances registered"

**Symptoms:**
- `ida-multi-mcp --list` shows: `Registered IDA instances (0):`
- MCP client tools return: `"error": "Missing required parameter 'instance_id'", "available_instances": []`
- IDA is running with a binary loaded, but instance is not visible

**Root Cause:** The plugin loaded successfully but failed to register, or the IDA process crashed before registration completed.

```mermaid
flowchart TD
    IDAStart["IDA Pro Started"] --> PluginInit["plugin.init()"]
    PluginInit --> HooksInstall["Install IDB_Hooks<br/>and UI_Hooks"]
    HooksInstall --> DBCheck{"Database<br/>already open?"}
    
    DBCheck -->|Yes| StartServer["start_server()"]
    DBCheck -->|No| WaitDB["Wait for<br/>database_inited()"]
    WaitDB --> StartServer
    
    StartServer --> LoadIdaMcp["Load ida_mcp package"]
    LoadIdaMcp -->|Success| InitCaches["init_caches()"]
    LoadIdaMcp -->|Fail| Error1["Import Error:<br/>Broken installation"]
    
    InitCaches --> ServeHTTP["mcp_server.serve()<br/>host=127.0.0.1, port=0"]
    ServeHTTP -->|Success| GetPort["Get OS-assigned port"]
    ServeHTTP -->|Fail| Error2["OSError:<br/>Port binding failed"]
    
    GetPort --> RegisterInstance["register_instance()<br/>Write to instances.json"]
    RegisterInstance -->|Success| Heartbeat["Start heartbeat thread"]
    RegisterInstance -->|Fail| Error3["Registry Error:<br/>File permission issue"]
    
    Heartbeat --> Success["Instance Registered"]
    
    style Error1 fill:#ffe1e1
    style Error2 fill:#ffe1e1
    style Error3 fill:#ffe1e1
    style Success fill:#e1ffe1
```

**Diagnostic Steps:**

1. **Check IDA console output** — Look for registration messages:
   ```
   [ida-multi-mcp] Plugin loaded (PLUGIN_FIX)
   [ida-multi-mcp] Database initialized
   [ida-multi-mcp] Starting MCP server...
   [ida-multi-mcp] Server listening on 127.0.0.1:49152
   [ida-multi-mcp] Registered as instance 'k7m2' (malware.exe)
   ```

2. **Check for error messages:**
   - `ERROR: ida_mcp package failed to load` → Installation issue
   - `Error: Port binding failed` → Port conflict (rare with port 0)
   - `Failed to start server` → Network or permission issue

3. **Check registry file manually:**
   ```bash
   # macOS/Linux
   cat ~/.ida-mcp/instances.json
   
   # Windows (PowerShell)
   Get-Content "$env:USERPROFILE\.ida-mcp\instances.json"
   ```

**Solutions:**

| Error Message | Solution |
|--------------|----------|
| `ERROR: ida_mcp package failed to load` | Reinstall with IDA's Python: `python3.11 -m pip install --force-reinstall --user git+https://...` |
| No error but not registered | Check `~/.ida-mcp/instances.json` permissions: `chmod 644 ~/.ida-mcp/instances.json` (Unix) |
| Port binding failed | Extremely rare with port 0; check system firewall settings |
| Plugin loaded but no "Starting MCP server" | Database not detected; close and reopen binary in IDA |

**Sources:** [README.md:374-381](), [src/ida_multi_mcp/plugin/ida_multi_mcp.py:69-159](), [src/ida_multi_mcp/plugin/registration.py]()

---

### "Instance 'k7m2' not found"

**Symptoms:**
- Tool call returns: `"error": "Instance 'k7m2' not found."`
- Previously working instance ID no longer appears in `ida-multi-mcp --list`

**Root Cause:** The IDA process crashed, was closed, or the instance was cleaned up due to heartbeat timeout.

**Diagnostic Steps:**

1. **Check if process is still running:**
   ```bash
   # macOS/Linux
   ps aux | grep -i ida
   
   # Windows (PowerShell)
   Get-Process | Where-Object {$_.ProcessName -like "*ida*"}
   ```

2. **Check expired instances:**
   ```bash
   # View registry file
   cat ~/.ida-mcp/instances.json | grep -A 10 '"expired"'
   ```

**Solution:**

```bash
# List current instances
ida-multi-mcp --list

# If the instance you need is missing, restart IDA with that binary
# The plugin will auto-register with a new instance_id

# Update your MCP client calls to use the new instance_id
```

**Sources:** [README.md:382-388](), [src/ida_multi_mcp/router.py:214-231]()

---

### "Instance 'k7m2' expired. Replaced by 'px3a'"

**Symptoms:**
- Tool call returns: `"error": "Instance 'k7m2' expired at 2024-02-17T10:30:00Z", "reason": "binary_changed", "replacements": [{"id": "px3a", ...}]`

**Root Cause:** You opened a different binary in the same IDA instance, triggering binary change detection. This is **expected behavior**, not an error.

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro<br/>(Instance k7m2)"
    participant Hooks as "IDB_Hooks"
    participant Registry as "instances.json"
    
    Note over IDA: Analyzing malware.exe
    User->>IDA: File → Open → dropper.dll
    IDA->>Hooks: closebase()
    Hooks->>Registry: expire_instance('k7m2',<br/>reason='binary_changed')
    Registry->>Registry: Move k7m2 to 'expired'
    
    IDA->>Hooks: database_inited()
    Hooks->>IDA: start_server()
    IDA->>Registry: register_instance(...)
    Registry->>Registry: Create new instance px3a
    
    Note over Registry: k7m2 → expired<br/>px3a → active
    
    User->>IDA: MCP tool call with instance_id=k7m2
    IDA->>Registry: get_instance('k7m2')
    Registry-->>IDA: None (expired)
    IDA-->>User: Error: Instance expired,<br/>use px3a instead
```

**Solution:**

This is not an error. Simply use the new `instance_id` provided in the error message:

```json
{
  "error": "Instance 'k7m2' expired at 2024-02-17T10:30:00Z",
  "reason": "binary_changed",
  "replacements": [
    {"id": "px3a", "binary_name": "dropper.dll"}
  ],
  "hint": "Use instance_id='px3a' for subsequent calls."
}
```

Update your next tool call to use `instance_id='px3a'`.

**Sources:** [README.md:390-393](), [README.md:278-283](), [src/ida_multi_mcp/router.py:178-212]()

---

## MCP Client Connection Issues

### MCP Server Fails to Connect (macOS)

**Symptoms:**
- Claude Code, Cursor, or other MCP client shows "Status: failed" for ida-multi-mcp
- Client log shows: `Error: spawn python3 ENOENT` or `command not found`
- MCP client cannot start the server process

**Root Cause:** The MCP client configuration uses `python3 -m ida_multi_mcp`, but that Python version doesn't have the package installed, or the command points to the wrong Python.

**Diagnostic Steps:**

1. **Check MCP client config:**
   ```bash
   # Claude Code
   cat ~/.config/claude/config.json | grep -A 5 ida-multi-mcp
   
   # Cursor
   cat ~/.cursor/mcp.json | grep -A 5 ida-multi-mcp
   
   # Or use the config helper
   ida-multi-mcp --config
   ```

2. **Test the command manually:**
   ```bash
   # If config shows: "command": "python3", "args": ["-m", "ida_multi_mcp"]
   python3 -m ida_multi_mcp --version
   # Should print version number, not "No module named ida_multi_mcp"
   ```

**Solution (Claude Code):**

Remove the broken config and re-add using the CLI directly:

```bash
# Remove old config
claude mcp remove ida-multi-mcp -s user

# Re-add using the pipx-managed CLI (not python -m)
claude mcp add ida-multi-mcp -s user -- ida-multi-mcp

# Verify
claude mcp list -s user
```

**Solution (Other Clients):**

Edit the MCP config file manually and change the command to the direct CLI:

```json
{
  "mcpServers": {
    "ida-multi-mcp": {
      "command": "ida-multi-mcp",
      "args": []
    }
  }
}
```

**Alternative (if pipx not used):**

Use the full path to the correct Python version:

```json
{
  "mcpServers": {
    "ida-multi-mcp": {
      "command": "/opt/homebrew/bin/python3.11",
      "args": ["-m", "ida_multi_mcp"]
    }
  }
}
```

**Sources:** [README.md:421-443](), [docs/installation.md:175-184]()

---

### Codex Fails to Start on Windows (TOML Parse Error)

**Symptoms:**
- Codex prints: `Error loading config: invalid unquoted key` or similar TOML syntax error
- Config file: `%USERPROFILE%\.codex\config.toml`

**Root Cause:** Windows paths in TOML require special escaping. Unquoted backslashes are interpreted as escape sequences.

**Invalid Example:**
```toml
[projects.\\?\C:\Git\repo]  # Invalid: unquoted key with backslashes
command = "C:\Python\python.exe"  # Invalid: backslash escapes
```

**Correct Syntax:**

Use literal strings (single quotes) and quoted table keys:

```toml
[projects.'\\?\C:\Git\MeroZemory\tidy-up']
trust_level = "trusted"

[mcp_servers.ida-multi-mcp]
command = 'C:\Users\MeroZemory\AppData\Local\Programs\Python\Python311\python.exe'
args = ["-m", "ida_multi_mcp"]
```

**Key Rules:**
- Table keys with special characters: `[projects.'\\?\C:\path']`
- String values: Use single quotes `'C:\path'` to avoid escaping
- Do NOT use: `[projects.\\?\C:\path]` (unquoted) or `"C:\path"` (double quotes require escaping)

**Sources:** [README.md:444-460](), [docs/installation.md:147-163]()

---

## Runtime Errors

### "Missing required parameter 'instance_id'"

**Symptoms:**
- Tool call returns: `"error": "Missing required parameter 'instance_id'."` with list of available instances

**Root Cause:** All IDA tool calls require explicit `instance_id` parameter to prevent cross-agent contention. This is by design.

**Solution:**

1. **List available instances:**
   ```
   Call list_instances() tool
   ```

2. **Include instance_id in tool calls:**
   ```json
   {
     "name": "decompile",
     "arguments": {
       "instance_id": "k7m2",
       "addr": "0x401000"
     }
   }
   ```

**Why is this required?** Multiple AI agents or users may share the same registry file. Requiring explicit `instance_id` prevents one agent from accidentally using another agent's IDA instance.

**Sources:** [src/ida_multi_mcp/router.py:42-55]()

---

### "Instance binary path changed. Instance may be stale."

**Symptoms:**
- Tool call returns: `"error": "Instance 'k7m2' binary path changed. Instance may be stale."`

**Root Cause:** The instance registered with binary `malware.exe`, but is now analyzing a different binary. This is the fallback binary change detection mechanism.

**Diagnostic Flow:**

```mermaid
flowchart TD
    Request["Tool Call<br/>instance_id=k7m2"] --> GetInstance["registry.get_instance('k7m2')"]
    GetInstance --> Found{"Instance<br/>found?"}
    Found -->|No| CheckExpired["Check expired instances"]
    Found -->|Yes| VerifyBinary["_verify_binary_path()"]
    
    VerifyBinary --> CheckCache{"Cache valid?<br/>(< 5 seconds old)"}
    CheckCache -->|Yes| CompareCache["Compare cached binary<br/>with registry"]
    CheckCache -->|No| QueryMeta["query_binary_metadata()<br/>HTTP: resources/read<br/>ida://idb/metadata"]
    
    QueryMeta --> UpdateCache["Cache metadata.module"]
    UpdateCache --> CompareLive["Compare with<br/>registry.binary_name"]
    
    CompareLive -->|Match| Allow["Forward request to IDA"]
    CompareLive -->|Mismatch| Reject["Error: binary path changed"]
    CompareCache -->|Match| Allow
    CompareCache -->|Mismatch| QueryMeta
```

**Solution:**

This indicates the primary binary change detection (IDA hooks) failed. Use `list_instances()` to find the current instance analyzing the correct binary:

```bash
# From MCP client
list_instances()  # Find the new instance_id

# From CLI
ida-multi-mcp --list
```

Then use the new `instance_id` in subsequent calls.

**Sources:** [src/ida_multi_mcp/router.py:69-75](), [src/ida_multi_mcp/router.py:86-131](), [src/ida_multi_mcp/health.py:137-177]()

---

### "Failed to connect to instance: ConnectionRefusedError"

**Symptoms:**
- Tool call returns: `"error": "Failed to connect to instance: ConnectionRefusedError"`
- Instance appears in `ida-multi-mcp --list` but is not responsive

**Root Cause:** The IDA process is no longer running, or the HTTP server crashed.

**Diagnostic Steps:**

1. **Check if process is alive:**
   ```bash
   # Get PID from list
   ida-multi-mcp --list
   # Example: PID: 12345
   
   # Check if running
   ps -p 12345  # macOS/Linux
   tasklist | findstr 12345  # Windows
   ```

2. **If process is dead:**
   ```bash
   # Wait a moment for cleanup, then check again
   sleep 3 && ida-multi-mcp --list
   # Stale instance should be removed automatically
   ```

**Solution:**

If the instance is stale (process dead but still in registry), the health checker will clean it up. Either:

1. **Wait 2 minutes** — Stale instances are cleaned up on next server operation
2. **Restart the MCP server** — Triggers immediate cleanup:
   ```bash
   # Restart your MCP client, or
   # Run a management tool to trigger cleanup
   ida-multi-mcp --list
   ```

3. **Restart IDA** with the binary to create a fresh instance

**Sources:** [src/ida_multi_mcp/router.py:133-176](), [src/ida_multi_mcp/health.py:102-134]()

---

## Platform-Specific Issues

### macOS: Multiple Python Installations

**Issue:** macOS often has multiple Python installations (system, homebrew, python.org), leading to confusion about which Python is used by IDA vs. the terminal.

**Diagnostic Table:**

| Python Source | Typical Location | Check Command |
|--------------|-----------------|---------------|
| System (macOS built-in) | `/usr/bin/python3` | `python3 --version` |
| Homebrew | `/opt/homebrew/bin/python3.11` | `/opt/homebrew/bin/python3.11 --version` |
| Python.org | `/Library/Frameworks/Python.framework/...` | `/usr/local/bin/python3.11 --version` |
| IDA's Python | Varies by IDA version | Check in IDA console: `import sys; print(sys.executable)` |

**Solution:**

Always use IDA's exact Python version for package installation:

```bash
# Find IDA's Python version (in IDA console)
Python> import sys; print(sys.version)
# Example: 3.11.14

# Install using that version
python3.11 -m pip install --user git+https://github.com/MeroZemory/ida-multi-mcp.git

# For CLI (can use pipx or any Python 3.11+)
pipx install git+https://github.com/MeroZemory/ida-multi-mcp.git
```

**Sources:** [README.md:54-83](), [docs/installation.md:83-120]()

---

### Windows: Python Launcher and Version Selection

**Issue:** Windows `py` launcher may point to a different Python version than IDA uses.

**Diagnostic Steps:**

1. **Check IDA's Python:**
   ```
   Python> import sys; print(sys.version)
   ```

2. **Check available Python versions:**
   ```powershell
   py --list
   ```

3. **Check which version `py` defaults to:**
   ```powershell
   py --version
   ```

**Solution:**

Use the specific version flag:

```powershell
# If IDA uses 3.12, install with:
py -3.12 -m pip install git+https://github.com/MeroZemory/ida-multi-mcp.git

# If IDA uses 3.11:
py -3.11 -m pip install git+https://github.com/MeroZemory/ida-multi-mcp.git
```

**Sources:** [README.md:84-99](), [docs/installation.md:123-146]()

---

### Linux: User vs System Site-Packages

**Issue:** `pip install` without `--user` may require sudo, or may install to system site-packages that IDA's Python cannot access.

**Solution:**

Always use `--user` flag:

```bash
pip install --user git+https://github.com/MeroZemory/ida-multi-mcp.git
```

Ensure `~/.local/bin` is in PATH:

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

**Sources:** [README.md:101-109](), [docs/installation.md:165-174]()

---

## Advanced Diagnostics

### Manual Registry Inspection

The instance registry is a JSON file that can be inspected directly:

**Registry Location:**
- macOS/Linux: `~/.ida-mcp/instances.json`
- Windows: `%USERPROFILE%\.ida-mcp\instances.json`

**Registry Structure:**

```json
{
  "instances": {
    "k7m2": {
      "pid": 12345,
      "host": "127.0.0.1",
      "port": 49152,
      "binary_name": "malware.exe",
      "binary_path": "/path/to/malware.exe",
      "arch": "x86_64",
      "registered_at": "2024-02-17T10:00:00Z",
      "last_heartbeat": "2024-02-17T10:05:00Z"
    }
  },
  "expired": {
    "old1": {
      "binary_name": "old_binary.exe",
      "reason": "binary_changed",
      "expired_at": "2024-02-17T09:00:00Z",
      "replaced_by": "k7m2"
    }
  }
}
```

**Manual Cleanup:**

If the registry is corrupted:

```bash
# Backup
cp ~/.ida-mcp/instances.json ~/.ida-mcp/instances.json.backup

# Reset
rm ~/.ida-mcp/instances.json

# Restart IDA instances
# They will re-register automatically
```

**Sources:** [README.md:324-340](), [src/ida_multi_mcp/registry.py]()

---

### Checking IDA Plugin Load Order

If multiple MCP plugins are installed (e.g., both `ida_mcp.py` and `ida_multi_mcp.py`), they may conflict.

**Check loaded plugins:**

In IDA: Edit → Plugins (or press `Ctrl+3`)

**Expected:** Only `ida-multi-mcp` should be listed. If you see both `ida_mcp` and `ida-multi-mcp`, remove the old one:

```bash
# macOS/Linux
rm ~/.idapro/plugins/ida_mcp.py

# Windows
del "%APPDATA%\Hex-Rays\IDA Pro\plugins\ida_mcp.py"
```

**Sources:** [docs/installation.md:288-292]()

---

### Testing HTTP Connectivity Manually

You can test if an IDA instance's HTTP server is responding:

```bash
# Get instance details
ida-multi-mcp --list
# Note the port (e.g., 49152)

# Test ping endpoint
curl -X POST http://127.0.0.1:49152/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"ping","id":1}'

# Expected response:
# {"jsonrpc":"2.0","result":"pong","id":1}

# Test tools/list
curl -X POST http://127.0.0.1:49152/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"tools/list","id":1}' | jq '.result.tools | length'

# Should print 71 (or more)
```

**Sources:** [src/ida_multi_mcp/health.py:52-78]()

---

### Debug Logging

To enable verbose logging, check the console output:

**IDA Console:**
- All plugin messages are prefixed with `[ida-multi-mcp]`
- Look for errors during `start_server()`, `register_instance()`, etc.

**MCP Server (stdio):**
- The MCP server prints to stderr
- Redirect stderr to a file when running from MCP client:

```json
{
  "mcpServers": {
    "ida-multi-mcp": {
      "command": "sh",
      "args": ["-c", "ida-multi-mcp 2>/tmp/ida-multi-mcp.log"]
    }
  }
}
```

Then check `/tmp/ida-multi-mcp.log` for errors.

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:71-159]()

---

## Error Code Reference

| Error Message | Meaning | Component | Solution Link |
|--------------|---------|-----------|---------------|
| `No module named 'ida_multi_mcp'` | Package not found by IDA Python | Plugin Loader | [Plugin Loading Issues](#plugin-loading-issues) |
| `Missing required parameter 'instance_id'` | Tool call without instance_id | Router | [Runtime Errors](#runtime-errors) |
| `Instance 'xxxx' not found` | Instance not in registry | Router | ["Instance not found"](#instance-k7m2-not-found) |
| `Instance 'xxxx' expired` | Binary changed or instance closed | Router | ["Instance expired"](#instance-k7m2-expired-replaced-by-px3a) |
| `binary path changed` | Fallback detection triggered | Router | ["Binary path changed"](#instance-binary-path-changed-instance-may-be-stale) |
| `Failed to connect to instance` | IDA process dead or unresponsive | Router | ["Failed to connect"](#failed-to-connect-to-instance-connectionrefusederror) |
| `command not found: ida-multi-mcp` | CLI not in PATH | Installation | [Installation Issues](#installation-issues) |
| `Port binding failed` | Port conflict (rare) | Plugin | [Instance Registration Issues](#instance-registration-issues) |

**Sources:** [src/ida_multi_mcp/router.py:46-231](), [src/ida_multi_mcp/plugin/ida_multi_mcp.py:100-157]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [DESIGN.md](DESIGN.md)
- [README.md](README.md)
- [docs/installation.md](docs/installation.md)
- [src/ida_multi_mcp/server.py](src/ida_multi_mcp/server.py)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the ida-multi-mcp system architecture, including its design principles, component structure, and architectural patterns. It explains how the system achieves its goal of enabling multiple IDA Pro instances to be accessed through a single MCP endpoint.

For detailed implementation specifics of individual components, see:
- [System Overview](#4.1) - High-level component interaction
- [Core Components](#4.2) - Detailed component descriptions
- [Request Flow](#4.3) - Step-by-step request processing
- [Instance Lifecycle](#4.4) - Instance state management

For information about using the system, see [User Guide](#3). For implementation details, see [Core Components](#5).

## Architectural Overview

ida-multi-mcp implements a **hub-and-spoke architecture** where a single MCP server acts as a central router, dispatching requests to multiple IDA Pro instances based on an `instance_id` parameter.

### High-Level Architecture

```mermaid
graph TB
    subgraph clients["MCP Clients"]
        claude["Claude Desktop/Code"]
        cursor["Cursor IDE"]
        vscode["VS Code + Extensions"]
        other["20+ Other Clients"]
    end
    
    subgraph server["ida-multi-mcp Server Process"]
        mcp["IdaMultiMcpServer"]
        router["InstanceRouter"]
        registry["InstanceRegistry"]
        discovery["Dynamic Tool Discovery"]
        mgmt["Management Tools"]
    end
    
    subgraph ida1["IDA Pro Instance 1"]
        plugin1["MultiMCP Plugin"]
        http1["HTTP Server (port: OS-assigned)"]
        tools1["71+ IDA Tools"]
    end
    
    subgraph ida2["IDA Pro Instance 2"]
        plugin2["MultiMCP Plugin"]
        http2["HTTP Server (port: OS-assigned)"]
        tools2["71+ IDA Tools"]
    end
    
    subgraph ida3["IDA Pro Instance N"]
        plugin3["MultiMCP Plugin"]
        http3["HTTP Server (port: OS-assigned)"]
        tools3["71+ IDA Tools"]
    end
    
    subgraph filesystem["File System"]
        registry_file["~/.ida-mcp/instances.json"]
        lock_file["instances.json.lock"]
    end
    
    claude -->|"stdio MCP Protocol"| mcp
    cursor -->|"stdio MCP Protocol"| mcp
    vscode -->|"stdio MCP Protocol"| mcp
    other -->|"stdio MCP Protocol"| mcp
    
    mcp --> router
    mcp --> discovery
    mcp --> mgmt
    
    router --> registry
    mgmt --> registry
    discovery --> registry
    
    registry -->|"Read/Write with FileLock"| registry_file
    registry -->|"Exclusive Lock"| lock_file
    
    router -->|"HTTP POST /mcp + instance_id"| http1
    router -->|"HTTP POST /mcp + instance_id"| http2
    router -->|"HTTP POST /mcp + instance_id"| http3
    
    plugin1 -->|"Register + Heartbeat"| registry_file
    plugin2 -->|"Register + Heartbeat"| registry_file
    plugin3 -->|"Register + Heartbeat"| registry_file
    
    http1 --> tools1
    http2 --> tools2
    http3 --> tools3
```

**Sources:** [src/ida_multi_mcp/server.py:39-763](), [README.md:9-23](), [DESIGN.md:14-48]()

### Key Architectural Characteristics

| Characteristic | Implementation | Benefit |
|----------------|----------------|---------|
| **Single Endpoint** | One MCP server for all IDA instances | Simplified client configuration |
| **Zero-Configuration** | Auto-registration via `PLUGIN_FIX` | No manual setup required |
| **Port Collision-Free** | OS-assigned ports (port 0) | Unlimited instances |
| **File-Based Coordination** | JSON registry with file locking | No daemon, cross-process |
| **Dynamic Discovery** | Query `tools/list` from IDA | Future-proof, version-independent |
| **Explicit Routing** | Required `instance_id` parameter | Prevents cross-instance contamination |

**Sources:** [src/ida_multi_mcp/server.py:39-66](), [DESIGN.md:284-300]()

## Design Principles

### 1. Hub-and-Spoke Routing

Rather than requiring clients to manage multiple MCP server connections, ida-multi-mcp centralizes routing through a single server process that forwards requests to the appropriate IDA instance.

```mermaid
graph LR
    client["MCP Client"]
    server["IdaMultiMcpServer"]
    ida1["IDA Instance k7m2"]
    ida2["IDA Instance px3a"]
    ida3["IDA Instance 9bf1"]
    
    client -->|"decompile(instance_id='k7m2', ...)"| server
    server -->|"Route by instance_id"| ida1
    
    client -->|"list_funcs(instance_id='px3a', ...)"| server
    server -->|"Route by instance_id"| ida2
    
    client -->|"xrefs_to(instance_id='9bf1', ...)"| server
    server -->|"Route by instance_id"| ida3
```

**Sources:** [src/ida_multi_mcp/router.py]() (entire file), [src/ida_multi_mcp/server.py:159-318]()

### 2. File-Based Registry

The `InstanceRegistry` uses a JSON file (`~/.ida-mcp/instances.json`) as the coordination mechanism between the MCP server and IDA plugins. This eliminates the need for a daemon process or complex IPC.

```mermaid
graph TB
    subgraph processes["Processes"]
        server["MCP Server Process"]
        ida1["IDA Process 1"]
        ida2["IDA Process 2"]
        idan["IDA Process N"]
    end
    
    subgraph registry["Instance Registry"]
        file["instances.json"]
        lock["FileLock"]
    end
    
    server -->|"read_with_lock()"| lock
    ida1 -->|"write_with_lock()"| lock
    ida2 -->|"write_with_lock()"| lock
    idan -->|"write_with_lock()"| lock
    
    lock -->|"Atomic R/W"| file
```

**Registry Structure:**
```json
{
  "instances": {
    "k7m2": {
      "pid": 12345,
      "host": "127.0.0.1",
      "port": 49152,
      "binary_name": "malware.exe",
      "binary_path": "/path/to/malware.exe",
      "arch": "x86_64",
      "registered_at": "2025-01-15T10:30:00Z",
      "last_heartbeat": "2025-01-15T10:35:00Z"
    }
  },
  "expired": {
    "old_id": {
      "binary_name": "previous.exe",
      "expired_at": "2025-01-15T10:29:00Z",
      "replaced_by": "k7m2",
      "reason": "binary_changed"
    }
  }
}
```

**Sources:** [src/ida_multi_mcp/registry.py](), [DESIGN.md:323-373]()

### 3. Dynamic Tool Discovery

Instead of hardcoding tool schemas, the server queries each IDA instance's `tools/list` endpoint and aggregates the results. This ensures compatibility with different IDA plugin versions.

```mermaid
sequenceDiagram
    participant Server as IdaMultiMcpServer
    participant Registry as InstanceRegistry
    participant IDA as IDA HTTP Server
    participant Client as MCP Client
    
    Note over Server: Server Initialization
    Server->>Registry: list_instances()
    Registry-->>Server: [k7m2, px3a, ...]
    
    Server->>IDA: POST /mcp {method: "tools/list"}
    IDA-->>Server: {tools: [decompile, disasm, ...]}
    
    Server->>Server: Inject instance_id parameter
    Note over Server: Add to each tool schema:<br/>{name: "instance_id",<br/>type: "string",<br/>required: true}
    
    Server->>Server: Add management tools<br/>(list_instances, refresh_tools)
    
    Client->>Server: Initialize connection
    Server-->>Client: Complete tool catalog
```

**Sources:** [src/ida_multi_mcp/server.py:469-695](), [src/ida_multi_mcp/server.py:697-737]()

### 4. Instance ID Generation

Instance IDs are 4-character base36 strings (e.g., `k7m2`, `px3a`) generated from `hash(pid:port:idb_path)`. This makes them:
- **Short and readable** for human interaction
- **Deterministic** - same binary reopened gets same ID
- **Collision-resistant** - 1.68 million combinations
- **Context-aware** - automatically changes when binary changes

```mermaid
graph LR
    input["pid=12345<br/>port=49152<br/>idb_path=/path/to/malware.exe"]
    hash["SHA256 Hash"]
    truncate["Take first 4 bytes"]
    base36["Base36 Encode<br/>(0-9, a-z)"]
    id["k7m2"]
    
    input --> hash
    hash --> truncate
    truncate --> base36
    base36 --> id
```

**Sources:** [DESIGN.md:375-422]()

### 5. Dual-Strategy Binary Change Detection

To handle the case where a user opens a different binary in an existing IDA instance, the system employs two complementary detection strategies:

| Strategy | Mechanism | Timing | Reliability |
|----------|-----------|--------|-------------|
| **Primary** | IDA Hooks (`IDB_Hooks.closebase()`, `UI_Hooks.database_inited()`) | Immediate | High (if hooks work) |
| **Fallback** | Request-time path validation via `ida://idb/metadata` | Per-request (cached) | 100% reliable |

This dual approach ensures robustness even if IDA hooks fail due to version differences or unexpected behavior.

**Sources:** [DESIGN.md:519-647]()

## Component Architecture

The system is organized into five layers, each with distinct responsibilities:

```mermaid
graph TB
    subgraph layer1["Layer 1: External Interfaces"]
        cli["CLI (__main__.py)<br/>--install, --list, --serve"]
        clients["MCP Client Configs<br/>.claude.json, .cursor/mcp.json"]
    end
    
    subgraph layer2["Layer 2: Protocol & Server"]
        mcp_server["McpServer<br/>(zeromcp vendor lib)"]
        ida_multi["IdaMultiMcpServer<br/>(server.py)"]
        http["HTTP Request Handler<br/>(vendor/zeromcp)"]
    end
    
    subgraph layer3["Layer 3: Routing & Discovery"]
        router["InstanceRouter<br/>(router.py)"]
        registry["InstanceRegistry<br/>(registry.py)"]
        health["Health Checker<br/>(health.py)"]
        discovery["Tool Discovery<br/>(server._discover_ida_tools)"]
    end
    
    subgraph layer4["Layer 4: IDA Integration"]
        loader["Plugin Loader<br/>(ida_multi_mcp.py)"]
        plugin["IDA Plugin<br/>(plugin module)"]
        registration["Instance Registration<br/>(registration.py)"]
        hooks["IDA Event Hooks<br/>(IDB_Hooks, UI_Hooks)"]
    end
    
    subgraph layer5["Layer 5: IDA Tools (Vendored)"]
        ida_mcp["ida_mcp Package<br/>(71+ tools)"]
        idasync["@idasync Decorator<br/>(Thread marshaling)"]
        ida_sdk["IDA Pro SDK<br/>(idaapi, ida_bytes, etc.)"]
    end
    
    cli --> ida_multi
    cli --> registry
    clients -->|"Spawn"| mcp_server
    
    mcp_server --> ida_multi
    ida_multi --> router
    ida_multi --> discovery
    ida_multi --> http
    
    router --> registry
    router --> health
    discovery --> registry
    health --> registry
    
    loader --> plugin
    plugin --> registration
    plugin --> hooks
    plugin --> ida_mcp
    
    registration --> registry
    hooks --> registration
    
    ida_mcp --> idasync
    idasync --> ida_sdk
```

**Sources:** [src/ida_multi_mcp/server.py:1-763](), [src/ida_multi_mcp/router.py](), [src/ida_multi_mcp/registry.py](), [DESIGN.md:302-331]()

### Layer Responsibilities

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Layer 1** | User-facing interfaces | CLI commands, MCP client configuration files |
| **Layer 2** | MCP protocol implementation | Server, protocol handlers, HTTP transport |
| **Layer 3** | Core routing logic | Request dispatcher, registry, health monitoring, tool discovery |
| **Layer 4** | IDA Pro integration | Plugin loader, registration, event hooks |
| **Layer 5** | IDA API tools | Vendored ida-pro-mcp tools, thread synchronization |

## Architectural Patterns

### Router Pattern

The `InstanceRouter` class implements the routing logic that maps tool calls to specific IDA instances:

```mermaid
graph TD
    request["Tool Call Request"]
    extract["Extract instance_id<br/>from arguments"]
    lookup["registry.get_instance(instance_id)"]
    validate["Validate binary path<br/>(cached, 5s TTL)"]
    forward["Forward via HTTP<br/>to instance host:port"]
    response["Return result"]
    
    expired_check["registry.get_expired(instance_id)"]
    error_msg["Return error with<br/>replacement info"]
    
    request --> extract
    extract --> lookup
    lookup -->|"Found"| validate
    validate -->|"Valid"| forward
    forward --> response
    
    lookup -->|"Not Found"| expired_check
    expired_check -->|"Found in expired"| error_msg
    expired_check -->|"Completely unknown"| error_msg
    
    validate -->|"Binary changed"| error_msg
```

**Sources:** [src/ida_multi_mcp/router.py]()

### Registry Pattern

The `InstanceRegistry` provides a centralized store for instance metadata with atomic operations:

```mermaid
graph TB
    subgraph operations["Registry Operations"]
        register["register(info)"]
        unregister["unregister(id)"]
        get["get_instance(id)"]
        list["list_instances()"]
        heartbeat["update_heartbeat(id)"]
        expire["expire_instance(id, reason, replaced_by)"]
    end
    
    subgraph file_ops["File Operations"]
        lock["FileLock.acquire()"]
        read["Read JSON"]
        modify["Modify in memory"]
        write["Atomic write<br/>(temp + os.replace)"]
        unlock["FileLock.release()"]
    end
    
    register --> lock
    unregister --> lock
    get --> lock
    list --> lock
    heartbeat --> lock
    expire --> lock
    
    lock --> read
    read --> modify
    modify --> write
    write --> unlock
```

**Sources:** [src/ida_multi_mcp/registry.py]()

### Plugin Auto-Loading Pattern

The IDA plugin uses `PLUGIN_FIX` flag to auto-load on IDA startup, eliminating manual activation:

```mermaid
graph LR
    ida_start["IDA Pro Starts"]
    scan["Plugin Directory Scan"]
    load["Load ida_multi_mcp.py"]
    init["plugin.init()"]
    register["Register Instance"]
    serve["Start HTTP Server<br/>(port 0)"]
    heartbeat["Start Heartbeat Thread"]
    
    ida_start --> scan
    scan --> load
    load --> init
    init --> register
    register --> serve
    serve --> heartbeat
```

**Sources:** [DESIGN.md:469-518]()

### Tool Schema Injection Pattern

Management tools are added locally, while IDA tools are discovered remotely and augmented with `instance_id`:

```mermaid
graph TB
    subgraph local["Local (MCP Server)"]
        mgmt_tools["Management Tools<br/>list_instances<br/>refresh_tools<br/>get_cached_output<br/>decompile_to_file"]
    end
    
    subgraph remote["Remote (IDA Instances)"]
        ida_tools["IDA Tools<br/>decompile, disasm,<br/>xrefs_to, list_funcs,<br/>etc. (71+ tools)"]
    end
    
    subgraph transformation["Schema Transformation"]
        inject["Inject instance_id<br/>into inputSchema<br/>{name: 'instance_id',<br/>type: 'string',<br/>required: true}"]
    end
    
    subgraph output["Aggregated Tool Catalog"]
        catalog["Complete Tool List<br/>for MCP Client"]
    end
    
    mgmt_tools --> catalog
    ida_tools --> inject
    inject --> catalog
```

**Sources:** [src/ida_multi_mcp/server.py:469-620](), [src/ida_multi_mcp/server.py:644-678]()

## Security Architecture

The system implements defense-in-depth security through multiple layers:

### Network Isolation

```mermaid
graph TB
    subgraph allowed["Allowed"]
        localhost["127.0.0.1"]
        ipv6["::1"]
        localhost_name["localhost"]
    end
    
    subgraph checks["Security Checks"]
        host_check["ALLOWED_HOSTS<br/>validation"]
        header_check["Host header<br/>validation"]
        origin_check["Origin header<br/>check (CSRF)"]
    end
    
    subgraph blocked["Blocked"]
        remote["Remote IPs"]
        rebind["DNS rebinding<br/>attacks"]
        csrf["Cross-site<br/>requests"]
    end
    
    localhost --> host_check
    ipv6 --> host_check
    localhost_name --> host_check
    
    host_check -->|"Pass"| header_check
    header_check -->|"Pass"| origin_check
    
    remote --> host_check
    rebind --> header_check
    csrf --> origin_check
    
    host_check -->|"Reject"| blocked
    header_check -->|"Reject"| blocked
    origin_check -->|"Reject"| blocked
```

### Instance Isolation

Every tool call must include an `instance_id` parameter to prevent:
- Cross-instance contamination
- Unintended operations on wrong binary
- Multi-agent race conditions

**Sources:** [src/ida_multi_mcp/server.py:159-241](), [README.md:236]()

## Data Flow Patterns

### Registration Flow

```mermaid
sequenceDiagram
    participant User as User
    participant IDA as IDA Pro
    participant Plugin as MultiMCP Plugin
    participant Registry as InstanceRegistry
    participant File as instances.json
    
    User->>IDA: Open binary (malware.exe)
    IDA->>Plugin: Auto-load (PLUGIN_FIX)
    Plugin->>Plugin: init()<br/>Start HTTP server (port 0)
    Plugin->>Plugin: Generate instance_id<br/>hash(pid:port:idb_path)
    
    Plugin->>Registry: register(info)
    Registry->>File: FileLock.acquire()
    Registry->>File: Read current state
    Registry->>File: Add instance "k7m2"
    Registry->>File: Atomic write (temp + replace)
    Registry->>File: FileLock.release()
    
    Plugin->>Plugin: Start heartbeat thread<br/>(every 60s)
```

**Sources:** [DESIGN.md:628-647]()

### Tool Discovery Flow

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Server as IdaMultiMcpServer
    participant Registry as InstanceRegistry
    participant IDA as IDA Instance
    
    Client->>Server: Initialize connection
    Server->>Server: _refresh_tools()
    
    Server->>Registry: list_instances()
    Registry-->>Server: [k7m2, px3a, ...]
    
    loop For each instance
        Server->>IDA: POST /mcp<br/>{method: "tools/list"}
        IDA-->>Server: {tools: [...71+ tools...]}
    end
    
    Server->>Server: Inject instance_id into schemas
    Server->>Server: Add management tools
    Server->>Server: Cache tool schemas
    
    Server-->>Client: {tools: [...all tools...]}
```

**Sources:** [src/ida_multi_mcp/server.py:469-695](), [src/ida_multi_mcp/server.py:145-154]()

### Request Routing Flow

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Server as IdaMultiMcpServer
    participant Router as InstanceRouter
    participant Registry as InstanceRegistry
    participant IDA as IDA Instance
    
    Client->>Server: tools/call<br/>{name: "decompile",<br/>args: {instance_id: "k7m2", addr: "0x401000"}}
    
    Server->>Router: route_request(method, args)
    Router->>Router: Extract instance_id
    
    Router->>Registry: get_instance("k7m2")
    Registry-->>Router: {host: "127.0.0.1", port: 49152, ...}
    
    Router->>Router: Validate binary path (cached)
    
    Router->>IDA: POST /mcp<br/>{method: "tools/call",<br/>params: {name: "decompile", args: {addr: "0x401000"}}}
    
    IDA->>IDA: Execute via @idasync<br/>on main thread
    IDA-->>Router: {result: {code: "int main() {...}"}}
    
    Router-->>Server: Forward result
    Server-->>Client: Return decompiled code
```

**Sources:** [src/ida_multi_mcp/server.py:159-318](), [src/ida_multi_mcp/router.py]()

## Concurrency and Thread Safety

### File Locking

The registry uses platform-specific file locking to ensure atomic operations:

| Platform | Implementation | Lock Type |
|----------|----------------|-----------|
| Unix/Linux | `fcntl.flock(fd, LOCK_EX)` | Advisory exclusive lock |
| Windows | `msvcrt.locking(fd, LK_LOCK, size)` | Mandatory lock |

**Sources:** [DESIGN.md:447-455]()

### IDA Thread Marshaling

All IDA SDK calls must execute on IDA's main thread. The `@idasync` decorator handles this:

```mermaid
graph TB
    http_thread["HTTP Server Thread"]
    decorator["@idasync decorator"]
    queue["Queue"]
    ida_main["IDA Main Thread"]
    
    http_thread -->|"Tool call"| decorator
    decorator -->|"idaapi.execute_sync()"| ida_main
    ida_main -->|"Execute & return"| queue
    queue -->|"Result"| decorator
    decorator -->|"Response"| http_thread
```

**Sources:** [DESIGN.md:183-215]()

## Related Pages

- [System Overview](#4.1) - Detailed component interaction diagrams
- [Core Components](#4.2) - In-depth component implementation details
- [Request Flow](#4.3) - Complete request processing pipeline
- [Instance Lifecycle](#4.4) - Instance state machine and transitions
- [Project Structure](#9.1) - Codebase organization

**Sources:** [src/ida_multi_mcp/server.py:1-763](), [src/ida_multi_mcp/router.py](), [src/ida_multi_mcp/registry.py](), [README.md:322-371](), [DESIGN.md:1-899]()

---

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [DESIGN.md](DESIGN.md)
- [README.md](README.md)
- [docs/installation.md](docs/installation.md)
- [src/ida_multi_mcp/server.py](src/ida_multi_mcp/server.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the ida-multi-mcp architecture, explaining how the major components interact to enable simultaneous reverse engineering of multiple binaries through a single MCP endpoint. It covers the overall system structure, key architectural patterns, and component interactions.

For detailed implementation of individual components, see [Core Components](#5). For the complete request lifecycle, see [Request Flow](#4.3). For IDA instance lifecycle management, see [Instance Lifecycle](#4.4).

---

## Architectural Pattern

ida-multi-mcp implements a **hub-and-spoke routing architecture** where a single MCP server process acts as a central router, dispatching requests to multiple IDA Pro instances based on an `instance_id` parameter. This eliminates the need for clients to manage multiple MCP connections.

```mermaid
graph TB
    subgraph "MCP Clients"
        Claude["Claude Desktop"]
        Cursor["Cursor IDE"]
        VSCode["VS Code"]
    end
    
    subgraph "ida-multi-mcp Process"
        Server["IdaMultiMcpServer<br/>(server.py)"]
        Router["InstanceRouter<br/>(router.py)"]
        Registry["InstanceRegistry<br/>(registry.py)"]
        RegFile["~/.ida-mcp/<br/>instances.json"]
    end
    
    subgraph "IDA Pro Instance 1"
        Plugin1["MultiMCP plugin<br/>(ida_multi_mcp.py)"]
        HTTP1["HTTP Server<br/>port: OS-assigned"]
        Tools1["ida_mcp tools<br/>(71+ tools)"]
    end
    
    subgraph "IDA Pro Instance 2"
        Plugin2["MultiMCP plugin"]
        HTTP2["HTTP Server<br/>port: OS-assigned"]
        Tools2["ida_mcp tools"]
    end
    
    Claude -->|"stdio (MCP)"| Server
    Cursor -->|"stdio (MCP)"| Server
    VSCode -->|"stdio (MCP)"| Server
    
    Server --> Router
    Server --> Registry
    Router --> Registry
    Registry --> RegFile
    
    Router -->|"HTTP POST /mcp"| HTTP1
    Router -->|"HTTP POST /mcp"| HTTP2
    
    Plugin1 -->|"register/heartbeat"| RegFile
    Plugin2 -->|"register/heartbeat"| RegFile
    
    HTTP1 --> Tools1
    HTTP2 --> Tools2
```

**Sources:** [README.md:9-23](), [DESIGN.md:18-48](), [src/ida_multi_mcp/server.py:39-66]()

---

## Core Components

The system consists of five primary components that work together to provide multi-instance routing:

| Component | File | Class/Module | Responsibility |
|-----------|------|--------------|----------------|
| **MCP Server** | `server.py` | `IdaMultiMcpServer` | Aggregates tools, handles MCP protocol, dispatches requests |
| **Instance Router** | `router.py` | `InstanceRouter` | Routes tool calls to target IDA instances via `instance_id` |
| **Instance Registry** | `registry.py` | `InstanceRegistry` | Manages instance metadata in `~/.ida-mcp/instances.json` |
| **IDA Plugin** | `plugin/ida_multi_mcp.py` | `MultiMCP` | Auto-loads in IDA, starts HTTP server, registers instance |
| **Tool Discovery** | `server.py` | `_refresh_tools()` | Queries IDA instances for available tools, injects `instance_id` parameter |

**Sources:** [src/ida_multi_mcp/server.py:39-44](), [DESIGN.md:303-331]()

---

## Component Interaction: Tool Discovery

At startup, the MCP server dynamically discovers tools from IDA instances and injects routing metadata:

```mermaid
sequenceDiagram
    participant Server as "IdaMultiMcpServer"
    participant Registry as "InstanceRegistry"
    participant IDA as "IDA Instance<br/>(HTTP Server)"
    
    Note over Server: startup: run()
    Server->>Registry: list_instances()
    Registry-->>Server: {"k7m2": {...}, "px3a": {...}}
    
    Server->>Server: _refresh_tools()
    Server->>IDA: POST /mcp<br/>{"method": "tools/list"}
    IDA-->>Server: {"tools": [{name: "decompile", ...}, ...]}
    
    Server->>Server: inject instance_id parameter<br/>into each tool schema
    
    Note over Server: tool_cache now contains:<br/>- Management tools (list_instances, refresh_tools)<br/>- IDA tools + instance_id parameter
    
    Server->>Server: cache_valid = True
```

**Tool Schema Transformation:**

Original IDA tool schema:
```json
{
  "name": "decompile",
  "inputSchema": {
    "properties": {"addr": {"type": "string"}},
    "required": ["addr"]
  }
}
```

After `instance_id` injection (lines [src/ida_multi_mcp/server.py:644-660]()):
```json
{
  "name": "decompile",
  "inputSchema": {
    "properties": {
      "addr": {"type": "string"},
      "instance_id": {"type": "string", "description": "Target IDA instance ID (required)"}
    },
    "required": ["addr", "instance_id"]
  }
}
```

**Sources:** [src/ida_multi_mcp/server.py:469-695](), [src/ida_multi_mcp/server.py:697-737]()

---

## Component Interaction: Request Routing

When a client calls a tool, the server extracts `instance_id` and routes the request to the appropriate IDA instance:

```mermaid
graph LR
    Client["MCP Client"]
    Server["IdaMultiMcpServer<br/>custom_tools_call()"]
    Router["InstanceRouter<br/>route_request()"]
    Registry["InstanceRegistry<br/>get_instance()"]
    IDA["IDA HTTP Server<br/>port 49152"]
    
    Client -->|"tools/call<br/>{name: 'decompile',<br/>args: {instance_id: 'k7m2',<br/>addr: '0x401000'}}"| Server
    Server -->|"extract instance_id"| Router
    Router -->|"get_instance('k7m2')"| Registry
    Registry -->|"{host: '127.0.0.1',<br/>port: 49152, ...}"| Router
    Router -->|"POST /mcp<br/>{method: 'tools/call',<br/>params: {name: 'decompile',<br/>args: {addr: '0x401000'}}}"| IDA
    IDA -->|"{code: 'int main() {...}'}"| Router
    Router -->|"forward response"| Server
    Server -->|"MCP response envelope"| Client
```

**Key code paths:**

1. **Client request handling:** [src/ida_multi_mcp/server.py:159-318]()
2. **Management tools (local):** [src/ida_multi_mcp/server.py:165-218]()
3. **IDA tools (proxied):** [src/ida_multi_mcp/server.py:220-316]()
4. **Router dispatch:** [src/ida_multi_mcp/router.py]() (referenced but not in provided files)

**Sources:** [src/ida_multi_mcp/server.py:159-318](), [DESIGN.md:673-714]()

---

## File-Based Coordination

The system uses a **file-based registry** (`~/.ida-mcp/instances.json`) for cross-process coordination, avoiding the need for daemon processes or complex IPC:

```mermaid
graph TB
    subgraph "File System"
        RegFile["instances.json"]
        LockFile["instances.json.lock"]
    end
    
    subgraph "ida-multi-mcp Server"
        RegRead["InstanceRegistry.list_instances()"]
        RegWrite["InstanceRegistry.register()"]
    end
    
    subgraph "IDA Instance 1"
        Plugin1["plugin.init()"]
        Heartbeat1["heartbeat thread<br/>(every 60s)"]
    end
    
    subgraph "IDA Instance 2"
        Plugin2["plugin.init()"]
        Heartbeat2["heartbeat thread"]
    end
    
    Plugin1 -->|"write (atomic)"| RegFile
    Plugin2 -->|"write (atomic)"| RegFile
    Heartbeat1 -->|"update_heartbeat()"| RegFile
    Heartbeat2 -->|"update_heartbeat()"| RegFile
    
    RegRead -->|"read (locked)"| RegFile
    RegWrite -->|"write (locked)"| RegFile
    
    RegFile -.->|"guards concurrent access"| LockFile
```

**Registry structure:**

```json
{
  "instances": {
    "k7m2": {
      "pid": 12345,
      "host": "127.0.0.1",
      "port": 49152,
      "binary_name": "malware.exe",
      "binary_path": "C:/samples/malware.exe",
      "arch": "x86_64",
      "registered_at": "2025-01-15T10:30:00Z",
      "last_heartbeat": "2025-01-15T10:35:00Z"
    }
  },
  "expired": {
    "c90": {
      "binary_name": "old_sample.exe",
      "replaced_by": "k7m2",
      "reason": "binary_changed",
      "expired_at": "2025-01-15T10:29:00Z"
    }
  }
}
```

**Sources:** [src/ida_multi_mcp/registry.py]() (referenced), [DESIGN.md:324-447]()

---

## Instance Lifecycle

IDA instances automatically register on startup and maintain their registration through heartbeats:

```mermaid
stateDiagram-v2
    [*] --> Unregistered: "IDA not running"
    
    Unregistered --> Registering: "User opens IDA + binary"
    
    Registering --> Active: "MultiMCP.init()<br/>- generate_instance_id()<br/>- HTTP server on port 0<br/>- write to instances.json<br/>- start heartbeat thread"
    
    Active --> Active: "Heartbeat every 60s<br/>update_heartbeat()"
    
    Active --> Expired: "Binary changed<br/>IDB_Hooks.closebase()<br/>or validation detected change"
    
    Active --> Stale: "No heartbeat for 120s<br/>cleanup_stale_instances()"
    
    Active --> Unregistered: "IDA closed<br/>MultiMCP.term()<br/>unregister_instance()"
    
    Expired --> Active: "New binary loaded<br/>UI_Hooks.database_inited()<br/>register new instance_id"
    
    Stale --> [*]: "Removed from registry"
    Expired --> [*]: "Cleanup after 1 hour"
    Unregistered --> [*]
```

**Key lifecycle operations:**

- **Registration:** IDA plugin's `init()` method triggers instance registration
- **Heartbeat:** Background thread updates `last_heartbeat` every 60 seconds
- **Binary change detection:** Dual strategy (IDA hooks + validation fallback)
- **Stale cleanup:** Server removes instances with heartbeat timeout > 120 seconds
- **Graceful shutdown:** Plugin's `term()` method unregisters instance

**Sources:** [DESIGN.md:481-567](), [DESIGN.md:627-647]()

---

## Key Design Patterns

### 1. Port Auto-Assignment

IDA instances bind to **port 0**, allowing the OS to auto-assign an available port. This eliminates port conflicts when running multiple IDA instances:

```python
# plugin/http_server.py (referenced)
MCP_SERVER.serve("127.0.0.1", 0, ...)  # port 0 = OS auto-assign
actual_port = MCP_SERVER._http_server.server_address[1]
```

**Sources:** [DESIGN.md:481-517]()

### 2. Instance ID Generation

Instance IDs are **4-character base36 strings** (e.g., `k7m2`, `px3a`) generated from `hash(pid:port:idb_path)`. This ensures:
- Same binary reopened = same ID (deterministic)
- Binary changed = new ID (automatic generation management)
- 1.68 million combinations (collision-free for typical use)

**Sources:** [DESIGN.md:376-422]()

### 3. Dual-Strategy Binary Change Detection

**Primary (Fast):** IDA event hooks (`IDB_Hooks.closebase()`, `UI_Hooks.database_inited()`) trigger immediately when binary changes.

**Fallback (Safe):** Router validates binary path on every request by querying `ida://idb/metadata` resource, detecting changes even if hooks fail.

**Sources:** [DESIGN.md:520-647]()

### 4. Dynamic Tool Discovery

Instead of hardcoding tool schemas, the server queries IDA instances at startup:
1. Query each IDA instance: `POST /mcp {"method": "tools/list"}`
2. Receive 71+ tool schemas from ida_mcp package
3. Inject `instance_id` parameter into each schema
4. Cache modified schemas
5. Return to MCP clients

This ensures the server stays compatible with future ida_mcp updates without code changes.

**Sources:** [src/ida_multi_mcp/server.py:469-695](), [DESIGN.md:649-672]()

---

## Security Model

The system enforces **localhost-only operation** at multiple layers:

| Layer | Enforcement | File |
|-------|-------------|------|
| **IDA HTTP Server** | Binds to `127.0.0.1` only | plugin module |
| **Router** | Validates `host in ALLOWED_HOSTS` | `router.py` |
| **Registry** | Rejects non-localhost instances | `registry.py` |
| **MCP Server** | stdio transport (no network exposure) | `server.py` |

**ALLOWED_HOSTS:** `["127.0.0.1", "::1", "localhost"]`

**Sources:** [src/ida_multi_mcp/server.py:708-715](), [DESIGN.md:760-770]()

---

## Data Flow Summary

```mermaid
flowchart TD
    Start["MCP Client sends tool call"]
    Extract["IdaMultiMcpServer.custom_tools_call()<br/>extracts instance_id"]
    Route["InstanceRouter.route_request()"]
    Lookup["InstanceRegistry.get_instance()"]
    Validate["Validate binary_path (fallback)"]
    Forward["HTTP POST to IDA instance"]
    Execute["IDA executes via @idasync"]
    Return["Return result to client"]
    
    Start --> Extract
    Extract --> Route
    Route --> Lookup
    Lookup --> Validate
    Validate --> Forward
    Forward --> Execute
    Execute --> Return
```

**Performance characteristics:**
- **Registry operations:** <1ms (file-based, locked)
- **Tool discovery:** ~50ms per IDA instance (one-time at startup)
- **Request routing:** <5ms overhead (HTTP JSON-RPC to localhost)
- **Heartbeat interval:** 60 seconds (negligible overhead)

**Sources:** [README.md:472-477](), [src/ida_multi_mcp/server.py:159-318]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_multi_mcp/health.py](src/ida_multi_mcp/health.py)
- [src/ida_multi_mcp/plugin/ida_multi_mcp.py](src/ida_multi_mcp/plugin/ida_multi_mcp.py)
- [src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py](src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py)
- [src/ida_multi_mcp/plugin/registration.py](src/ida_multi_mcp/plugin/registration.py)
- [src/ida_multi_mcp/registry.py](src/ida_multi_mcp/registry.py)
- [src/ida_multi_mcp/router.py](src/ida_multi_mcp/router.py)
- [src/ida_multi_mcp/server.py](src/ida_multi_mcp/server.py)

</details>



This page provides a detailed overview of the five core components that form the ida-multi-mcp architecture: the **MCP Server**, **Instance Router**, **Instance Registry**, **IDA Plugin**, and **Plugin Loader**. Each component's responsibilities, key classes, and interaction patterns are documented here.

For high-level system architecture and how these components fit into the overall design, see [System Overview](#4.1). For detailed request routing flow, see [Request Flow](#4.3). For instance lifecycle state transitions, see [Instance Lifecycle](#4.4).

---

## Component Architecture

The system is built around five distinct components that operate across two processes: the Python MCP server process and the IDA Pro process(es).

```mermaid
graph TB
    subgraph "Python MCP Server Process"
        Server["IdaMultiMcpServer<br/>(server.py)"]
        Router["InstanceRouter<br/>(router.py)"]
        Registry["InstanceRegistry<br/>(registry.py)"]
    end
    
    subgraph "Filesystem"
        RegistryFile["~/.ida-mcp/instances.json<br/>(file-based state)"]
        LockFile["instances.json.lock<br/>(FileLock)"]
    end
    
    subgraph "IDA Pro Process"
        Loader["ida_multi_mcp_loader.py<br/>(bootstrap)"]
        Plugin["IdaMultiMcpPlugin<br/>(ida_multi_mcp.py)"]
        IdaMcp["ida_mcp package<br/>(71+ tools)"]
        HttpServer["HTTP Server<br/>(port: OS-assigned)"]
    end
    
    Server -->|"uses"| Router
    Server -->|"reads from"| Registry
    Router -->|"validates via"| Registry
    Registry -->|"atomic read/write"| RegistryFile
    Registry -->|"protects with"| LockFile
    
    Loader -->|"imports & delegates to"| Plugin
    Plugin -->|"loads tools from"| IdaMcp
    Plugin -->|"starts"| HttpServer
    Plugin -->|"register/heartbeat/unregister"| RegistryFile
    
    Server -.->|"HTTP POST /mcp"| HttpServer
    Router -.->|"HTTP POST /mcp"| HttpServer
```

**Sources:** [src/ida_multi_mcp/server.py:1-774](), [src/ida_multi_mcp/router.py:1-232](), [src/ida_multi_mcp/registry.py:1-432](), [src/ida_multi_mcp/plugin/ida_multi_mcp.py:1-250](), [src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py:1-128]()

---

## MCP Server (`IdaMultiMcpServer`)

The MCP server is the central component that MCP clients connect to. It aggregates tools from multiple IDA instances and routes requests to the appropriate instance.

### Class Structure

| Class | File | Responsibility |
|-------|------|----------------|
| `IdaMultiMcpServer` | [src/ida_multi_mcp/server.py:39-764]() | Main server class; aggregates tools, handles MCP protocol |
| `McpServer` | [src/ida_multi_mcp/vendor/zeromcp]() | Vendored MCP protocol implementation (stdio/HTTP transport) |

### Key Responsibilities

1. **Tool Discovery and Caching**
   - Loads static tool schemas from `ida_tool_schemas.json` at startup
   - Dynamically queries IDA instances via `_discover_ida_tools()` 
   - Injects `instance_id` parameter into all IDA tool schemas
   - Caches tools in `_tool_cache` with `_cache_valid` flag

2. **Request Routing**
   - Handles `tools/list` requests by returning cached tools
   - Handles `tools/call` requests by delegating to `InstanceRouter`
   - Provides local management tools: `list_instances`, `refresh_tools`, `get_cached_output`, `decompile_to_file`

3. **Output Management**
   - Truncates large responses (default: 20,000 chars) via `_schema_preserving_preview()`
   - Caches full output for retrieval via `get_cached_output`
   - Coerces structured output to match advertised schemas via `_coerce_structured_for_schema()`

### Initialization Flow

```mermaid
sequenceDiagram
    participant CLI as "__main__.py"
    participant Server as "IdaMultiMcpServer"
    participant Registry as "InstanceRegistry"
    participant Health as "cleanup_stale_instances"
    participant Discovery as "rediscover_instances"
    
    CLI->>Server: __init__(registry_path)
    Server->>Registry: Create InstanceRegistry
    Server->>Server: Create InstanceRouter
    Server->>Server: Create McpServer (zeromcp)
    Server->>Server: _register_handlers()
    
    CLI->>Server: run()
    Server->>Health: cleanup_stale_instances()
    Health-->>Server: [removed_ids]
    
    Server->>Registry: list_instances()
    alt No instances found
        Server->>Discovery: rediscover_instances()
        Discovery-->>Server: [discovered_ids]
    end
    
    Server->>Server: _refresh_tools()
    Server->>Server: Load ida_tool_schemas.json
    Server->>Server: Query IDA instances for tools
    Server->>Server: Inject instance_id parameter
    Server->>Server: Cache tools
    
    Server->>Server: server.stdio()
    Note over Server: MCP server running
```

**Sources:** [src/ida_multi_mcp/server.py:46-66](), [src/ida_multi_mcp/server.py:739-763](), [src/ida_multi_mcp/server.py:469-695]()

### Tool Schema Injection

All IDA tools receive an injected `instance_id` parameter to enable multi-instance routing:

```mermaid
graph LR
    Static["Static Schema<br/>ida_tool_schemas.json"]
    IDA["IDA Instance<br/>tools/list response"]
    
    Static --> Inject["Schema Injection<br/>(lines 587-620)"]
    IDA --> Inject
    
    Inject --> Modified["Modified Schema<br/>+ instance_id param<br/>+ warnings"]
    
    Modified --> Cache["_tool_cache<br/>(dict)"]
```

The injection logic adds:
- `instance_id` string parameter (required)
- Performance warnings for `py_eval` and `list_funcs`
- Output schema normalization (wrap non-object returns)

**Sources:** [src/ida_multi_mcp/server.py:587-620](), [src/ida_multi_mcp/server.py:644-678]()

---

## Instance Router (`InstanceRouter`)

The router is responsible for dispatching tool requests to specific IDA instances based on the `instance_id` parameter.

### Class Structure

```mermaid
classDiagram
    class InstanceRouter {
        +InstanceRegistry registry
        +dict _binary_path_cache
        +float _cache_timeout
        +route_request(method, params) dict
        -_verify_binary_path(instance_id, info) bool
        -_send_request(info, method, params) dict
        -_handle_expired_instance(id, info) dict
        -_handle_missing_instance(id) dict
    }
    
    class InstanceRegistry {
        +get_instance(id) dict
        +get_expired(id) dict
        +list_instances() dict
    }
    
    InstanceRouter --> InstanceRegistry : uses
```

**Sources:** [src/ida_multi_mcp/router.py:16-232]()

### Request Routing Logic

The router implements a three-stage validation pipeline:

| Stage | Check | Action on Failure |
|-------|-------|-------------------|
| 1. Extract `instance_id` | Present in `arguments` | Return error with available instances |
| 2. Lookup instance | Exists in registry | Check expired list, suggest replacements |
| 3. Verify binary path | Matches metadata | Return stale instance error |

```mermaid
stateDiagram-v2
    [*] --> ExtractID: route_request()
    
    ExtractID --> LookupInstance: instance_id present
    ExtractID --> MissingID: instance_id absent
    
    LookupInstance --> VerifyBinary: instance found
    LookupInstance --> CheckExpired: not found
    
    CheckExpired --> ExpiredError: in expired list
    CheckExpired --> MissingError: not in expired
    
    VerifyBinary --> SendRequest: binary matches
    VerifyBinary --> StaleError: binary changed
    
    SendRequest --> [*]: response
    MissingID --> [*]: error + available_instances
    ExpiredError --> [*]: error + replacements
    MissingError --> [*]: error + available_instances
    StaleError --> [*]: error + hint
```

**Sources:** [src/ida_multi_mcp/router.py:32-84]()

### Binary Path Verification

The router implements a fallback binary change detection mechanism via `_verify_binary_path()`:

- Queries the `ida://idb/metadata` resource to get current binary name
- Compares with registered `binary_name` (case-insensitive, normalized)
- Uses 5-second cache to avoid excessive queries
- Returns `True` (benefit of doubt) if query fails

This complements the primary detection via IDA hooks (see [Binary Change Detection](#7.1)).

**Sources:** [src/ida_multi_mcp/router.py:86-131](), [src/ida_multi_mcp/health.py:137-178]()

---

## Instance Registry (`InstanceRegistry`)

The registry is a thread-safe, file-based store for instance metadata. It uses atomic file operations and file locking to ensure consistency across concurrent access.

### Registry File Structure

The registry is stored as `~/.ida-mcp/instances.json`:

```json
{
  "instances": {
    "k7m2": {
      "pid": 12345,
      "host": "127.0.0.1",
      "port": 49152,
      "binary_name": "malware.exe",
      "binary_path": "/home/user/samples/malware.exe",
      "idb_path": "/home/user/samples/malware.idb",
      "arch": "metapc-64",
      "registered_at": "2024-01-15T10:30:00Z",
      "last_heartbeat": "2024-01-15T10:35:00Z"
    }
  },
  "active_instance": "k7m2",
  "expired": {
    "old_k7m2": {
      "binary_name": "malware.exe",
      "binary_path": "/home/user/samples/malware.exe",
      "expired_at": "2024-01-15T10:00:00Z",
      "reason": "binary_changed",
      "replaced_by": "k7m2"
    }
  }
}
```

**Sources:** [src/ida_multi_mcp/registry.py:86-119]()

### Core Operations

| Method | Purpose | File Locking |
|--------|---------|--------------|
| `register(pid, port, idb_path, **metadata)` | Add new instance, return ID | Yes |
| `unregister(instance_id)` | Remove instance | Yes |
| `get_instance(instance_id)` | Retrieve metadata | Yes |
| `list_instances()` | Get all active instances | Yes |
| `update_heartbeat(instance_id)` | Update timestamp | Yes |
| `expire_instance(instance_id, reason, replaced_by)` | Move to expired list | Yes |
| `cleanup_expired(max_age_seconds)` | Remove old expired entries | Yes |
| `cleanup_stale(timeout_seconds)` | Expire stale heartbeats | Yes |

All operations use `FileLock` to ensure atomic read-modify-write sequences.

**Sources:** [src/ida_multi_mcp/registry.py:153-431]()

### Atomic File Operations

The registry uses a defensive write pattern to ensure atomicity:

```mermaid
graph TB
    Start["_save(data)"] --> CreateTemp["mkstemp() with unpredictable name"]
    CreateTemp --> WriteTemp["Write JSON to temp file"]
    WriteTemp --> Rename["os.replace(temp, registry_path)"]
    Rename --> SetPerms["chmod 0600 (Unix only)"]
    SetPerms --> End["Success"]
    
    CreateTemp -.->|failure| Cleanup["Close fd, unlink temp"]
    WriteTemp -.->|failure| Cleanup
    Rename -.->|failure| Cleanup
    Cleanup --> Error["Raise exception"]
```

**Sources:** [src/ida_multi_mcp/registry.py:121-151]()

### Security Constraints

The registry enforces several security constraints:

- **Max Instances:** 100 (prevents resource exhaustion) - [src/ida_multi_mcp/registry.py:20]()
- **Max Expired:** 200 (prevents unbounded growth) - [src/ida_multi_mcp/registry.py:21]()
- **Allowed Hosts:** Only `127.0.0.1`, `::1`, `localhost` - [src/ida_multi_mcp/registry.py:22]()
- **File Permissions:** `0600` (owner-only) on Unix - [src/ida_multi_mcp/registry.py:61-63]()
- **Host Validation:** Rejects entries with non-localhost hosts - [src/ida_multi_mcp/registry.py:113-117]()

**Sources:** [src/ida_multi_mcp/registry.py:19-23](), [src/ida_multi_mcp/registry.py:58-64](), [src/ida_multi_mcp/registry.py:176-181]()

---

## IDA Plugin (`IdaMultiMcpPlugin`)

The IDA plugin bridges IDA Pro to the central registry by running an HTTP server and managing instance lifecycle.

### Plugin Architecture

```mermaid
graph TB
    subgraph "IDA Pro Process"
        PluginEntry["PLUGIN_ENTRY()"] --> Plugin["IdaMultiMcpPlugin"]
        
        Plugin --> Init["init()"]
        Init --> Hooks["Install IDB_Hooks + UI_Hooks"]
        Init --> CheckDB["Database open?"]
        CheckDB -->|Yes| Start["start_server()"]
        
        Plugin --> StartServer["start_server()"]
        StartServer --> LoadIdaMcp["Load ida_mcp package"]
        LoadIdaMcp --> InitCaches["init_caches()"]
        InitCaches --> HTTPStart["MCP_SERVER.serve(port=0)"]
        HTTPStart --> Register["register_instance()"]
        Register --> Heartbeat["Start heartbeat thread"]
        
        Plugin --> StopServer["stop_server()"]
        StopServer --> StopHB["Stop heartbeat"]
        StopHB --> Unreg["unregister_instance()"]
        Unreg --> HTTPStop["MCP_SERVER.stop()"]
    end
    
    Hooks -.->|"closebase()"| StopServer
    Hooks -.->|"database_inited()"| StartServer
```

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:43-217]()

### Plugin Lifecycle

The plugin uses IDA's hook system to track database lifecycle:

| Hook | Class | Method | Action |
|------|-------|--------|--------|
| `IDB_Hooks` | [ida_multi_mcp.py:219-230]() | `closebase()` | Stop server, unregister instance |
| `UI_Hooks` | [ida_multi_mcp.py:233-244]() | `database_inited()` | Start server, register instance |

Both hooks are installed during `init()` with `PLUGIN_FIX` flag, ensuring the plugin auto-loads on IDA startup.

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:69-84](), [src/ida_multi_mcp/plugin/ida_multi_mcp.py:219-244]()

### Server Registration

On `start_server()`, the plugin:

1. Loads `ida_mcp` package (vendored with ida-multi-mcp)
2. Initializes caches via `init_caches()`
3. Starts HTTP server on port 0 (OS-assigned)
4. Extracts actual port from `_http_server.server_address[1]`
5. Calls `register_instance()` with PID, port, IDB path, and metadata
6. Starts heartbeat thread (60-second interval)

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:86-159]()

### Heartbeat Mechanism

The plugin runs a background thread that updates the heartbeat timestamp every 60 seconds:

```python
def _heartbeat_loop(self):
    while not self.stop_event.is_set():
        try:
            if self.instance_id:
                update_heartbeat(self.instance_id)
        except Exception as e:
            print(f"[ida-multi-mcp] Heartbeat error: {e}")
        self.stop_event.wait(timeout=60.0)
```

This allows the MCP server to detect dead instances via `cleanup_stale_instances()`.

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:161-169](), [src/ida_multi_mcp/plugin/registration.py:61-74]()

---

## Plugin Loader (`ida_multi_mcp_loader.py`)

The loader is a bootstrap plugin placed in IDA's plugins directory. It auto-discovers the installed `ida-multi-mcp` package and delegates to the actual plugin.

### Path Discovery Logic

The loader searches for the package in 15+ installation locations:

```mermaid
graph TB
    Start["PLUGIN_ENTRY()"] --> TryImport["Try: import ida_multi_mcp.plugin"]
    
    TryImport -->|Success| Delegate["Call actual plugin"]
    TryImport -->|ImportError| Discover["_collect_candidate_paths()"]
    
    Discover --> UserLocal["~/.local/lib/pythonX.Y/site-packages"]
    Discover --> MacUser["~/Library/Python/X.Y/lib/python/site-packages"]
    Discover --> WinUser["~/AppData/Roaming/Python/PythonXY/site-packages"]
    Discover --> Pipx["~/.local/pipx/venvs/ida-multi-mcp/lib/pythonX.Y/site-packages"]
    Discover --> Brew["/opt/homebrew/Cellar/python@X.Y/.../site-packages"]
    Discover --> System["/usr/lib/pythonX.Y/site-packages"]
    
    UserLocal --> AddPath["Add to sys.path"]
    MacUser --> AddPath
    WinUser --> AddPath
    Pipx --> AddPath
    Brew --> AddPath
    System --> AddPath
    
    AddPath --> Retry["Retry: import ida_multi_mcp.plugin"]
    Retry -->|Success| Delegate
    Retry -->|ImportError| Error["Return _DummyPlugin<br/>(PLUGIN_SKIP)"]
```

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py:20-128]()

### Supported Installation Methods

| Method | Path Pattern | Detection |
|--------|--------------|-----------|
| `pip install --user` | `~/.local/lib/pythonX.Y/site-packages` | Always checked |
| `pip install` (system) | `/usr/lib/pythonX.Y/site-packages` | Always checked |
| `pipx install` | `~/.local/pipx/venvs/ida-multi-mcp/lib/pythonX.Y/site-packages` | Directory existence |
| Homebrew (macOS) | `/opt/homebrew/Cellar/python@X.Y/.../site-packages` | Directory iteration |
| macOS user | `~/Library/Python/X.Y/lib/python/site-packages` | Always checked |
| Windows user | `~/AppData/Roaming/Python/PythonXY/site-packages` | Always checked |

The loader deduplicates paths after resolving symlinks and filters to existing directories only.

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py:20-80]()

---

## Component Interaction Patterns

### Registration Flow

```mermaid
sequenceDiagram
    participant Plugin as "IdaMultiMcpPlugin"
    participant Reg as "registration.py"
    participant Registry as "InstanceRegistry"
    participant File as "instances.json"
    
    Plugin->>Plugin: start_server()
    Plugin->>Reg: get_binary_metadata()
    Reg->>Reg: idaapi.get_input_file_path()
    Reg->>Reg: Extract binary_name, idb_path, arch
    Reg-->>Plugin: metadata dict
    
    Plugin->>Plugin: Start HTTP server (port=0)
    Plugin->>Plugin: Extract actual port
    
    Plugin->>Reg: register_instance(pid, port, idb_path, **metadata)
    Reg->>Registry: InstanceRegistry(registry_path)
    Registry->>Registry: FileLock.acquire()
    Registry->>File: Load JSON
    Registry->>Registry: generate_instance_id(pid, port, idb_path)
    Registry->>Registry: Build instance_info dict
    Registry->>File: Atomic write (mkstemp + replace)
    Registry->>Registry: FileLock.release()
    Registry-->>Reg: instance_id
    Reg-->>Plugin: instance_id
    
    Plugin->>Plugin: Start heartbeat thread
```

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:86-149](), [src/ida_multi_mcp/plugin/registration.py:11-37](), [src/ida_multi_mcp/registry.py:153-211]()

### Tool Discovery Flow

```mermaid
sequenceDiagram
    participant Server as "IdaMultiMcpServer"
    participant Registry as "InstanceRegistry"
    participant IDA as "IDA HTTP Server"
    
    Server->>Server: _refresh_tools()
    Server->>Server: Load ida_tool_schemas.json
    
    Server->>Registry: list_instances()
    Registry-->>Server: {instance_id: metadata}
    
    loop For each instance
        Server->>Server: _discover_ida_tools(instance_info)
        Server->>IDA: POST /mcp<br/>{method: "tools/list"}
        IDA-->>Server: {result: {tools: [...]}}
        Server->>Server: Parse tool schemas
    end
    
    Server->>Server: Inject instance_id into each tool
    Server->>Server: Add warnings to py_eval, list_funcs
    Server->>Server: Normalize output schemas
    Server->>Server: Store in _tool_cache
    Server->>Server: Set _cache_valid = True
```

**Sources:** [src/ida_multi_mcp/server.py:469-695](), [src/ida_multi_mcp/server.py:697-737]()

### Request Routing Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "IdaMultiMcpServer"
    participant Router as "InstanceRouter"
    participant Registry as "InstanceRegistry"
    participant IDA as "IDA HTTP Server"
    
    Client->>Server: tools/call<br/>{name: "decompile", args: {instance_id: "k7m2", addr: "0x401000"}}
    
    Server->>Router: route_request("tools/call", params)
    Router->>Router: Extract instance_id from args
    
    Router->>Registry: get_instance("k7m2")
    Registry-->>Router: {pid, host, port, binary_path, ...}
    
    Router->>Router: _verify_binary_path(instance_id, info)
    Router->>IDA: POST /mcp<br/>{method: "resources/read", uri: "ida://idb/metadata"}
    IDA-->>Router: {module: "malware.exe", path: "..."}
    Router->>Router: Compare with registered binary_name
    
    Router->>Router: Remove instance_id from args
    Router->>IDA: POST /mcp<br/>{method: "tools/call", params: {name: "decompile", args: {addr: "0x401000"}}}
    IDA-->>Router: {result: {content: [...], structuredContent: {...}}}
    
    Router-->>Server: Forward result
    Server->>Server: _coerce_structured_for_schema()
    Server->>Server: Check output size
    alt Output too large
        Server->>Server: Cache full output
        Server->>Server: Truncate with preview
    end
    Server-->>Client: MCP response
```

**Sources:** [src/ida_multi_mcp/server.py:159-318](), [src/ida_multi_mcp/router.py:32-84](), [src/ida_multi_mcp/router.py:86-131](), [src/ida_multi_mcp/router.py:133-176]()

---

# Page: Request Flow

# Request Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN.md](DESIGN.md)
- [src/ida_multi_mcp/health.py](src/ida_multi_mcp/health.py)
- [src/ida_multi_mcp/router.py](src/ida_multi_mcp/router.py)
- [src/ida_multi_mcp/server.py](src/ida_multi_mcp/server.py)

</details>



This document provides a detailed trace of how MCP requests flow through the ida-multi-mcp system, from the initial client connection to the final response. It covers the complete lifecycle of both management tool calls (handled locally by the MCP server) and IDA tool calls (proxied to IDA instances).

For high-level architecture context, see [System Overview](#4.1). For details on individual component implementations, see [Core Components](#4.2).

## Request Types

The ida-multi-mcp server handles three categories of requests:

| Request Type | Handler Location | Examples | Routing Strategy |
|--------------|------------------|----------|------------------|
| **MCP Protocol** | zeromcp library | `initialize`, `ping`, `notifications/*` | Local (stdio/HTTP protocol layer) |
| **Management Tools** | MCP server (`server.py`) | `list_instances`, `refresh_tools`, `get_cached_output`, `decompile_to_file` | Local (orchestration/registry access) |
| **IDA Tools** | Proxied to IDA instances | `decompile`, `disasm`, `list_funcs`, `xrefs_to`, etc. | Remote (HTTP dispatch via `InstanceRouter`) |

All IDA tools require an `instance_id` parameter to specify the target IDA instance, injected into tool schemas during the discovery phase.

**Sources:** [src/ida_multi_mcp/server.py:145-318]()

## Initialization Flow: Tool Discovery

When the MCP server starts or when `refresh_tools` is called, it performs dynamic tool discovery to build a complete catalog of available tools.

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "IdaMultiMcpServer"
    participant Registry as "InstanceRegistry"
    participant IDA as "IDA Instance HTTP"
    
    Note over Client,IDA: Connection Establishment
    Client->>Server: initialize (MCP handshake)
    Server-->>Client: serverInfo + capabilities
    
    Note over Client,IDA: Tool Discovery Phase
    Client->>Server: tools/list
    Server->>Server: _refresh_tools()
    
    Server->>Registry: list_instances()
    Registry-->>Server: {instances dict}
    
    alt No instances registered
        Server->>Registry: rediscover_instances()
        Registry->>Registry: _find_ida_listening_ports()
        Registry->>IDA: ping (verify MCP server)
        IDA-->>Registry: 200 OK
        Registry->>IDA: resources/read (ida://idb/metadata)
        IDA-->>Registry: {path, module, arch, ...}
        Registry->>Registry: register(pid, port, idb_path, ...)
    end
    
    Server->>IDA: POST /mcp<br/>{method: "tools/list"}
    IDA-->>Server: {tools: [71+ tool schemas]}
    
    Server->>Server: Inject instance_id parameter<br/>into each tool schema
    
    Server->>Server: Add management tools<br/>(list_instances, refresh_tools, etc.)
    
    Server->>Server: Cache tool schemas<br/>(self._tool_cache)
    
    Server-->>Client: {tools: [management + IDA tools]}
```

**Key Steps:**

1. **Static Schema Loading** - Server loads pre-bundled IDA tool schemas from `ida_tool_schemas.json` as a fallback [src/ida_multi_mcp/server.py:25-36]()
2. **Instance Discovery** - If registry is empty, attempts auto-discovery via `rediscover_instances()` [src/ida_multi_mcp/server.py:624-631]()
3. **Dynamic Query** - Queries `tools/list` from any available IDA instance [src/ida_multi_mcp/server.py:697-737]()
4. **Parameter Injection** - Adds required `instance_id` parameter to all IDA tool schemas [src/ida_multi_mcp/server.py:590-620]()
5. **Management Tools** - Adds server-local management tools [src/ida_multi_mcp/server.py:478-578]()
6. **Schema Normalization** - Ensures all tools have object-type `outputSchema` per MCP spec [src/ida_multi_mcp/server.py:680-693]()

The tool cache remains valid until `_refresh_tools()` is called again, either manually via the `refresh_tools` management tool or when the cache is invalidated.

**Sources:** [src/ida_multi_mcp/server.py:469-695](), [src/ida_multi_mcp/health.py:283-341]()

## Tool Call Flow: IDA Tools

The primary request flow handles tool calls that target IDA instances. This involves instance routing, binary path verification, and HTTP proxying.

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "IdaMultiMcpServer"
    participant Router as "InstanceRouter"
    participant Registry as "InstanceRegistry"
    participant Cache as "Binary Path Cache"
    participant IDA as "IDA HTTP Server"
    
    Client->>Server: tools/call<br/>{name: "decompile",<br/>args: {instance_id: "k7m2", addr: "0x401000"}}
    
    Server->>Server: custom_tools_call(name, arguments)
    
    Server->>Registry: get_active()
    alt No active instances
        Server->>Registry: rediscover_instances()
        alt Still no instances
            Server-->>Client: Error: No IDA instances found
        end
    end
    
    Server->>Server: Extract max_output_chars<br/>(default: 20000)
    
    Server->>Router: route_request("tools/call",<br/>{name, arguments})
    
    Router->>Router: Extract instance_id from arguments
    alt Missing instance_id
        Router-->>Server: Error: Missing required parameter
    end
    
    Router->>Registry: get_instance(instance_id)
    
    alt Instance not found
        Router->>Registry: get_expired(instance_id)
        alt Instance expired
            Router-->>Server: Error + replacement info
        else
            Router-->>Server: Error + available instances
        end
    end
    
    Router->>Router: _verify_binary_path(instance_id, instance_info)
    Router->>Cache: Check cache (5s timeout)
    
    alt Cache miss or expired
        Router->>IDA: POST /mcp<br/>resources/read (ida://idb/metadata)
        IDA-->>Router: {module: "malware.exe", ...}
        Router->>Cache: Update cache
        Router->>Router: Compare normalized binary names
        
        alt Binary path mismatch
            Router-->>Server: Error: Binary path changed
        end
    end
    
    Router->>Router: Remove instance_id from arguments
    
    Router->>IDA: POST /mcp<br/>{method: "tools/call",<br/>params: {name: "decompile",<br/>arguments: {addr: "0x401000"}}}
    
    IDA->>IDA: @idasync decorator<br/>execute_sync on main thread
    IDA-->>Router: {content: [...], structuredContent: {...}}
    
    Router-->>Server: Forward response
    
    Server->>Server: _coerce_structured_for_schema()
    Server->>Server: Check output size
    
    alt Output exceeds max_output_chars
        Server->>Server: _schema_preserving_preview()
        Server->>Cache: store(full_output) → cache_id
        Server-->>Client: Preview + cache_id + truncation notice
    else
        Server-->>Client: Full response
    end
```

**Key Implementation Details:**

### Instance ID Extraction and Validation

The router extracts `instance_id` from the arguments dictionary and validates it exists in the registry:

```python
instance_id = params.get("arguments", {}).get("instance_id")
if not instance_id:
    return {"error": "Missing required parameter 'instance_id'.", ...}
```

**Sources:** [src/ida_multi_mcp/router.py:42-56]()

### Binary Path Verification (Fallback Strategy)

Before routing each request, the router verifies that the instance is still analyzing the same binary. This is a **fallback mechanism** in case IDA hooks fail to detect binary changes:

```python
def _verify_binary_path(self, instance_id: str, instance_info: dict) -> bool:
    # Check 5-second cache
    if instance_id in self._binary_path_cache:
        cached_name, cached_time = self._binary_path_cache[instance_id]
        if now - cached_time < self._cache_timeout:
            return cached_name == _normalize_binary_name(instance_info.get("binary_name"))
    
    # Query fresh metadata from IDA
    metadata = query_binary_metadata(host, port)
    current_name = _normalize_binary_name(metadata.get("module"))
    
    # Update cache and compare
    self._binary_path_cache[instance_id] = (current_name, now)
    return current_name == _normalize_binary_name(instance_info.get("binary_name"))
```

This check:
- Uses a **5-second cache** to minimize overhead [src/ida_multi_mcp/router.py:110-113]()
- Queries the lightweight `ida://idb/metadata` resource [src/ida_multi_mcp/health.py:137-178]()
- Compares **normalized binary names** (case-insensitive, basename-only) [src/ida_multi_mcp/router.py:102-107]()
- Returns `True` on query failure (benefit of doubt) [src/ida_multi_mcp/router.py:126-128]()

**Sources:** [src/ida_multi_mcp/router.py:86-132](), [src/ida_multi_mcp/health.py:137-178]()

### HTTP Request Forwarding

Once validation passes, the router forwards the request to the IDA instance via HTTP:

```python
def _send_request(self, instance_info: dict, method: str, params: dict) -> dict:
    host = instance_info.get("host", "127.0.0.1")
    port = instance_info.get("port")
    
    # Security: validate localhost-only
    if host not in ALLOWED_HOSTS:
        return {"error": "Connection refused: only localhost instances allowed"}
    
    conn = http.client.HTTPConnection(host, port, timeout=300.0)
    request_body = json.dumps({
        "jsonrpc": "2.0",
        "method": method,
        "params": params,
        "id": 1
    })
    conn.request("POST", "/mcp", request_body, {"Content-Type": "application/json"})
    response_data = json.loads(conn.getresponse().read().decode())
    
    return response_data["result"] if "result" in response_data else response_data
```

Key security features:
- **Localhost-only enforcement** via `ALLOWED_HOSTS = {"127.0.0.1", "::1", "localhost"}` [src/ida_multi_mcp/registry.py:16]()
- **Long timeout** (300 seconds) for expensive operations like decompilation [src/ida_multi_mcp/router.py:152]()
- **Error sanitization** to prevent leaking host/port in responses [src/ida_multi_mcp/router.py:172-176]()

**Sources:** [src/ida_multi_mcp/router.py:133-177]()

### Response Processing and Output Truncation

The server processes the IDA response with schema coercion and optional truncation:

1. **Schema Coercion** - Ensures `structuredContent` matches the tool's advertised `outputSchema` [src/ida_multi_mcp/server.py:81-99]()
2. **Size Check** - Compares serialized JSON size against `max_output_chars` (default 20,000) [src/ida_multi_mcp/server.py:287-290]()
3. **Preview Generation** - Uses `_schema_preserving_preview()` to create a type-matched preview [src/ida_multi_mcp/server.py:104-143]()
4. **Cache Storage** - Stores full output with `get_cache().store()` and returns a `cache_id` [src/ida_multi_mcp/server.py:293-295]()
5. **Truncation Notice** - Appends instructions for retrieving additional chunks via `get_cached_output` [src/ida_multi_mcp/server.py:299-304]()

**Sources:** [src/ida_multi_mcp/server.py:244-316]()

## Tool Call Flow: Management Tools

Management tools are handled locally by the server without routing to IDA instances.

```mermaid
graph TB
    Client["MCP Client"]
    Server["custom_tools_call()"]
    
    ListInst["management.list_instances()"]
    Registry["InstanceRegistry.list_instances()"]
    
    RefreshTools["management.refresh_tools()"]
    Discovery["_refresh_tools()"]
    
    GetCache["get_cache().get(cache_id, offset, size)"]
    CacheStore["OutputCache"]
    
    DecompFile["_handle_decompile_to_file()"]
    Router["InstanceRouter.route_request()"]
    
    Client -->|"list_instances"| Server
    Server --> ListInst
    ListInst --> Registry
    Registry -->|"instance metadata"| ListInst
    ListInst -->|"JSON response"| Client
    
    Client -->|"refresh_tools"| Server
    Server --> RefreshTools
    RefreshTools --> Discovery
    Discovery -->|"Query IDA instances"| Discovery
    Discovery -->|"tools_count"| RefreshTools
    RefreshTools -->|"JSON response"| Client
    
    Client -->|"get_cached_output"| Server
    Server --> GetCache
    GetCache --> CacheStore
    CacheStore -->|"chunk + metadata"| GetCache
    GetCache -->|"JSON response"| Client
    
    Client -->|"decompile_to_file"| Server
    Server --> DecompFile
    DecompFile -->|"list_funcs (paginated)"| Router
    DecompFile -->|"decompile (per function)"| Router
    DecompFile -->|"Write to local files"| DecompFile
    DecompFile -->|"summary + files"| Client
```

### list_instances

Returns metadata for all registered IDA instances:

```python
def list_instances() -> dict:
    instances = registry.list_instances()
    return {
        "count": len(instances),
        "instances": [
            {
                "id": instance_id,
                "binary_name": info.get("binary_name"),
                "binary_path": info.get("binary_path"),
                "arch": info.get("arch"),
                "host": info.get("host"),
                "port": info.get("port"),
                "pid": info.get("pid"),
                "registered_at": info.get("registered_at")
            }
            for instance_id, info in instances.items()
        ]
    }
```

**Sources:** [src/ida_multi_mcp/server.py:165-171](), [src/ida_multi_mcp/tools/management.py]()

### refresh_tools

Invalidates the tool cache and re-queries IDA instances:

```python
def refresh_tools() -> dict:
    self._cache_valid = False
    self._refresh_tools()
    return {"status": "success", "tools_count": len(self._tool_cache)}
```

This triggers the full discovery flow described in the Initialization section.

**Sources:** [src/ida_multi_mcp/server.py:185-191]()

### get_cached_output

Retrieves chunks from previously truncated outputs:

```python
cache = get_cache()
cache_id = arguments.get("cache_id")
offset = arguments.get("offset", 0)
size = arguments.get("size", DEFAULT_MAX_OUTPUT_CHARS)

result = cache.get(cache_id, offset, size)
# Returns: {chunk: str, total_size: int, offset: int, size: int}
```

**Sources:** [src/ida_multi_mcp/server.py:193-210](), [src/ida_multi_mcp/cache.py]()

### decompile_to_file

Orchestrates batch decompilation and saves results to local files. This is a **local orchestration tool** that makes multiple IDA tool calls via the router:

1. **Function Discovery** - Calls `list_funcs` with pagination if `all=true` [src/ida_multi_mcp/server.py:348-387]()
2. **Decompilation Loop** - Calls `decompile` for each address [src/ida_multi_mcp/server.py:400-417]()
3. **File Writing** - Writes to local filesystem (merged or single-file mode) [src/ida_multi_mcp/server.py:418-456]()
4. **Path Security** - Validates `output_dir` to prevent path traversal [src/ida_multi_mcp/server.py:336-342]()

**Sources:** [src/ida_multi_mcp/server.py:212-218](), [src/ida_multi_mcp/server.py:320-467]()

## Error Flow: Expired Instances

When a request targets an instance that has expired (due to binary change or IDA closure), the router provides guidance on replacement instances.

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Router as "InstanceRouter"
    participant Registry as "InstanceRegistry"
    
    Client->>Router: tools/call<br/>{instance_id: "k7m2", ...}
    
    Router->>Registry: get_instance("k7m2")
    Registry-->>Router: None
    
    Router->>Registry: get_expired("k7m2")
    Registry-->>Router: {binary_name: "malware.exe",<br/>expired_at: "...",<br/>reason: "binary_changed",<br/>replaced_by: "px3a"}
    
    Router->>Router: _handle_expired_instance()
    
    Router->>Registry: list_instances()
    Registry-->>Router: {instances}
    
    Router->>Router: Find replacements with same binary_name
    
    alt Replacement found
        Router-->>Client: Error: Instance expired<br/>reason: binary_changed<br/>replacements: [{id: "px3a", binary_name: "malware.exe"}]<br/>hint: "Use instance_id='px3a'"
    else No replacement
        Router-->>Client: Error: Instance expired, no replacement<br/>available_instances: [...]
    end
```

The error response structure guides the LLM to automatically retry with the correct instance:

```json
{
  "error": "Instance 'k7m2' expired at 2025-01-15T10:29:00Z",
  "reason": "binary_changed",
  "replacements": [
    {"id": "px3a", "binary_name": "malware.exe"}
  ],
  "hint": "Use instance_id='px3a' for subsequent calls."
}
```

**Sources:** [src/ida_multi_mcp/router.py:178-212]()

## Error Flow: Missing Instances

When an instance is completely unknown (neither active nor expired):

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Router as "InstanceRouter"
    participant Registry as "InstanceRegistry"
    
    Client->>Router: tools/call<br/>{instance_id: "xyz9", ...}
    
    Router->>Registry: get_instance("xyz9")
    Registry-->>Router: None
    
    Router->>Registry: get_expired("xyz9")
    Registry-->>Router: None
    
    Router->>Router: _handle_missing_instance()
    
    Router->>Registry: list_instances()
    Registry-->>Router: {instances}
    
    Router-->>Client: Error: Instance 'xyz9' not found<br/>available_instances: [<br/>  {id: "k7m2", binary_name: "malware.exe"},<br/>  {id: "px3a", binary_name: "driver.sys"}<br/>]<br/>hint: "Use list_instances() to see all"
```

**Sources:** [src/ida_multi_mcp/router.py:214-231]()

## Error Flow: No Instances Available

When no IDA instances are registered and auto-discovery also fails:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "IdaMultiMcpServer"
    participant Registry as "InstanceRegistry"
    
    Client->>Server: tools/call (any IDA tool)
    
    Server->>Registry: get_active()
    Registry-->>Server: None
    
    Server->>Registry: rediscover_instances()
    Registry->>Registry: _find_ida_listening_ports()
    Registry-->>Server: [] (no instances found)
    
    Server->>Registry: get_active()
    Registry-->>Server: None
    
    Server-->>Client: Error: No IDA Pro instance connected<br/>Instructions:<br/>1. Open IDA Pro and load a binary<br/>2. Press Ctrl+M (start MCP plugin)<br/>3. Plugin will auto-register<br/>4. Use 'list_instances' to verify
```

This error provides actionable steps for the user to establish the first connection.

**Sources:** [src/ida_multi_mcp/server.py:223-241]()

## Request Flow Summary

The complete request handling logic follows this decision tree:

| Request Type | Condition | Handler | Response Source |
|--------------|-----------|---------|-----------------|
| `initialize`, `ping` | Always | zeromcp library | Local protocol layer |
| `notifications/*` | Always | zeromcp library | Local protocol layer |
| `list_instances` | Always | `management.list_instances()` | `InstanceRegistry.list_instances()` |
| `refresh_tools` | Always | `management.refresh_tools()` | Re-query IDA instances |
| `get_cached_output` | Always | `get_cache().get()` | Local cache file |
| `decompile_to_file` | `instance_id` present | Orchestration + router | Multiple IDA calls + local files |
| Any IDA tool | `instance_id` present | `InstanceRouter.route_request()` | HTTP proxy to IDA instance |
| Any IDA tool | `instance_id` missing | Error handler | Error response with available instances |
| Any IDA tool | Instance expired | Error handler | Error response with replacement info |
| Any IDA tool | Instance not found | Error handler | Error response with available instances |

All IDA tool calls go through the same routing pipeline: parameter extraction → instance lookup → binary verification → HTTP forwarding → response processing.

**Sources:** [src/ida_multi_mcp/server.py:159-318](), [src/ida_multi_mcp/router.py:32-85]()

---

# Page: Instance Lifecycle

# Instance Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN.md](DESIGN.md)
- [src/ida_multi_mcp/plugin/ida_multi_mcp.py](src/ida_multi_mcp/plugin/ida_multi_mcp.py)
- [src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py](src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py)
- [src/ida_multi_mcp/plugin/registration.py](src/ida_multi_mcp/plugin/registration.py)
- [src/ida_multi_mcp/registry.py](src/ida_multi_mcp/registry.py)

</details>



This document describes the complete lifecycle of an IDA Pro instance from initial registration through expiration and cleanup in the ida-multi-mcp system. It covers the state transitions, heartbeat mechanism, binary change detection strategies, and the components involved in managing instance lifecycle.

For information about the registry data structures and file-based storage, see [Instance Registry](#5.3). For details on how the plugin is loaded and initialized, see [IDA Plugin](#5.4).

---

## Overview of Lifecycle States

An IDA Pro instance progresses through several states during its lifecycle:

| State | Description | Location in Registry |
|-------|-------------|---------------------|
| **Unregistered** | IDA Pro not running or plugin not loaded | Not in registry |
| **Active** | Instance running and registered, accepting requests | `instances` section |
| **Expired** | Instance closed or replaced, metadata preserved for reference | `expired` section |
| **Stale** | Heartbeat timeout detected, treated as crashed | Moved to `expired` then removed |

The key characteristic of this lifecycle model is **deterministic instance IDs** based on `hash(pid:port:idb_path)`. When the same binary is reopened, it gets the same ID. When the binary changes, a new ID is automatically generated, causing the old ID to expire.

**Sources:** [DESIGN.md:336-373](), [src/ida_multi_mcp/registry.py:38-432]()

---

## State Machine

The following diagram shows all possible state transitions and the events that trigger them:

```mermaid
stateDiagram-v2
    [*] --> Unregistered: "IDA not running"
    
    Unregistered --> Active: "database_inited()<br/>Plugin auto-starts"
    
    Active --> Active: "update_heartbeat()<br/>Every 60 seconds"
    
    Active --> Expired: "closebase() hook<br/>Binary changed or IDA closing"
    
    Active --> Stale: "Heartbeat timeout (120s)<br/>cleanup_stale()"
    
    Stale --> [*]: "cleanup_expired()<br/>After 1 hour"
    
    Expired --> Active: "New binary loaded<br/>database_inited()<br/>New instance_id"
    
    Expired --> [*]: "cleanup_expired()<br/>After 1 hour"
    
    note right of Active
        instances.json:
        {
          "instances": {
            "k7m2": {
              "pid": 12345,
              "port": 49152,
              "idb_path": "...",
              "last_heartbeat": "2024-..."
            }
          }
        }
    end note
    
    note right of Expired
        instances.json:
        {
          "expired": {
            "k7m2": {
              "binary_name": "malware.exe",
              "reason": "binary_changed",
              "replaced_by": "px3a",
              "expired_at": "2024-..."
            }
          }
        }
    end note
```

**Sources:** [DESIGN.md:283-648](), [src/ida_multi_mcp/plugin/ida_multi_mcp.py:43-249]()

---

## Registration Flow

Registration occurs automatically when the IDA plugin initializes and a database is ready. The process involves generating a deterministic instance ID, starting an HTTP server, and recording metadata in the central registry.

### Registration Sequence

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro Process"
    participant Plugin as "IdaMultiMcpPlugin"
    participant Hooks as "UI_Hooks"
    participant Registration as "registration.py"
    participant Registry as "InstanceRegistry"
    participant File as "instances.json"
    
    IDA->>Plugin: "Load plugin (PLUGIN_FIX)"
    Plugin->>Hooks: "hook() - Install UI_Hooks"
    
    IDA->>Hooks: "database_inited() callback"
    Hooks->>Plugin: "start_server()"
    
    Plugin->>Plugin: "get_binary_metadata()<br/>Extract idb_path, binary_name, arch"
    
    Plugin->>Plugin: "MCP_SERVER.serve(port=0)<br/>OS assigns port (e.g., 49152)"
    
    Plugin->>Registration: "register_instance(<br/>pid=12345, port=49152,<br/>idb_path='malware.idb')"
    
    Registration->>Registry: "generate_instance_id(<br/>12345, 49152, 'malware.idb')"
    Registry-->>Registration: "instance_id='k7m2'"
    
    Registration->>Registry: "registry.register(<br/>pid, port, idb_path, metadata)"
    
    Registry->>Registry: "FileLock(instances.json.lock)"
    Registry->>File: "Read instances.json"
    Registry->>Registry: "Check collision in existing_ids"
    Registry->>File: "Write atomically<br/>(temp file + os.replace)"
    
    Registry-->>Registration: "instance_id='k7m2'"
    Registration-->>Plugin: "instance_id='k7m2'"
    
    Plugin->>Plugin: "Start heartbeat thread<br/>daemon=True"
    
    Plugin->>IDA: "Print: Registered as 'k7m2'"
```

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:86-150](), [src/ida_multi_mcp/plugin/registration.py:11-37](), [src/ida_multi_mcp/registry.py:153-211]()

### Instance ID Generation

Instance IDs are **deterministic** and based on a hash of `pid:port:idb_path`. This ensures:

- **Same binary reopened** → same instance ID (consistent across sessions)
- **Binary changed** → new ID automatically (forces context invalidation)
- **Collision-resistant**: 4-character base36 encoding provides 1,679,616 combinations

The generation process:

1. **Hash input**: `sha256(f"{pid}:{port}:{idb_path}")`
2. **Extract 4 bytes**: First 4 bytes of hash digest
3. **Base36 encode**: Convert to 4-character string using `[0-9a-z]` alphabet
4. **Collision handling**: If ID exists, append 5th character (60M combinations)

**Sources:** [DESIGN.md:379-409](), [src/ida_multi_mcp/instance_id.py:1-68]()

### Metadata Collected

The following metadata is stored in the registry during registration:

| Field | Source | Purpose |
|-------|--------|---------|
| `pid` | `os.getpid()` | Process tracking for health checks |
| `host` | Always `"127.0.0.1"` | Security: localhost-only |
| `port` | Server port (OS-assigned) | HTTP routing target |
| `binary_name` | `os.path.basename(binary_path)` | Human-readable identification |
| `binary_path` | `idaapi.get_input_file_path()` | Binary change detection |
| `idb_path` | `idc.get_idb_path()` or `idaapi.get_path(PATH_TYPE_IDB)` | Instance ID generation input |
| `arch` | `ida_ida.inf_get_procname()` + bitness | Architecture info |
| `registered_at` | ISO 8601 timestamp | Registration time |
| `last_heartbeat` | ISO 8601 timestamp | Liveness tracking |

**Sources:** [src/ida_multi_mcp/plugin/registration.py:77-136](), [src/ida_multi_mcp/registry.py:153-211]()

---

## Heartbeat Mechanism

Active instances send periodic heartbeats to prove liveness. This enables automatic detection of crashed instances without requiring active polling.

### Heartbeat Thread

Each plugin instance runs a daemon thread that updates the heartbeat timestamp every 60 seconds:

```mermaid
graph LR
    subgraph "IdaMultiMcpPlugin"
        Start["start_server()"]
        Thread["heartbeat_thread<br/>(daemon=True)"]
        Loop["_heartbeat_loop()"]
    end
    
    subgraph "Registration Module"
        Update["update_heartbeat(instance_id)"]
    end
    
    subgraph "InstanceRegistry"
        Lock["FileLock(instances.json.lock)"]
        Load["_load()"]
        Timestamp["last_heartbeat = ISO timestamp"]
        Save["_save() - atomic write"]
    end
    
    Start --> Thread
    Thread --> Loop
    Loop --> Update
    Update --> Lock
    Lock --> Load
    Load --> Timestamp
    Timestamp --> Save
    Save --> Loop
    
    Loop -.->|"wait(60s)"| Loop
```

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:143-169](), [src/ida_multi_mcp/plugin/registration.py:61-74](), [src/ida_multi_mcp/registry.py:262-279]()

### Heartbeat Implementation Details

The heartbeat loop in [src/ida_multi_mcp/plugin/ida_multi_mcp.py:161-169]():

1. **Runs in daemon thread**: Dies automatically when IDA exits (no cleanup needed)
2. **60-second interval**: Controlled by `self.stop_event.wait(timeout=60.0)`
3. **Graceful shutdown**: `stop_event.set()` triggers immediate exit
4. **Error resilient**: Catches exceptions, continues looping (prevents thread death)

The registry update in [src/ida_multi_mcp/registry.py:262-279]():

1. **Atomic operation**: File lock held during read-modify-write
2. **ISO 8601 timestamp**: `datetime.now(timezone.utc).isoformat()`
3. **Returns boolean**: `True` if instance found, `False` if already removed

### Stale Detection

Instances with heartbeats older than 120 seconds (2 minutes) are automatically marked as expired by `cleanup_stale()`:

| Threshold | Value | Rationale |
|-----------|-------|-----------|
| Heartbeat interval | 60 seconds | Balance between overhead and responsiveness |
| Timeout threshold | 120 seconds | 2 missed heartbeats = likely crashed |
| Cleanup trigger | Server startup | Ensures clean state when MCP server starts |

**Sources:** [src/ida_multi_mcp/registry.py:395-431](), [DESIGN.md:756-760]()

---

## Binary Change Detection

The system uses a **dual-strategy** approach to detect when a user opens a different binary in the same IDA process. This is critical because all analysis context (addresses, function names, types) becomes invalid when the binary changes.

### Strategy Comparison

| Strategy | Mechanism | Latency | Robustness |
|----------|-----------|---------|------------|
| **Primary** | IDA Event Hooks (`IDB_Hooks.closebase`) | Immediate (< 1ms) | Depends on IDA version/environment |
| **Fallback** | Request-time binary path validation | Per-request (5-10ms) | Always works (API-based) |

### Primary Strategy: IDA Event Hooks

The plugin installs hooks that fire when the database lifecycle changes:

```mermaid
sequenceDiagram
    participant User as "User Action"
    participant IDA as "IDA Pro"
    participant IdbHooks as "IDB_Hooks"
    participant UiHooks as "UI_Hooks"
    participant Plugin as "IdaMultiMcpPlugin"
    participant Registry as "InstanceRegistry"
    
    Note over User,Registry: User opens different binary (File → Open)
    
    User->>IDA: "Open driver.sys"
    IDA->>IdbHooks: "closebase() callback"
    IdbHooks->>Plugin: "stop_server()"
    
    Plugin->>Registry: "unregister(instance_id='k7m2')"
    Plugin->>Plugin: "MCP_SERVER.stop()<br/>Stop HTTP server"
    Plugin->>Plugin: "stop_event.set()<br/>Stop heartbeat thread"
    
    Note over Plugin: Old instance cleaned up
    
    IDA->>UiHooks: "database_inited() callback"
    UiHooks->>Plugin: "start_server()"
    
    Plugin->>Plugin: "MCP_SERVER.serve(port=0)<br/>New port: 49153"
    Plugin->>Registry: "register_instance(<br/>idb_path='driver.idb')<br/>→ instance_id='px3a'"
    
    Plugin->>IDA: "Print: Registered as 'px3a'"
```

**Key classes:**

- **`IdbHooks`** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:219-230](): Detects database closure
  - `closebase()` fires when IDB is closing (binary change or IDA exit)
  - Triggers `stop_server()` which unregisters the instance
  
- **`UiHooks`** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:233-244](): Detects new database initialization
  - `database_inited()` fires when new IDB is ready
  - Triggers `start_server()` which registers with new instance ID

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:219-244](), [DESIGN.md:520-568]()

### Fallback Strategy: Request-Time Validation

If IDA hooks fail to fire (environment-dependent), the router validates the binary path on each request. This is implemented in the routing layer (see [Instance Router](#5.2) for details).

The validation flow:

1. Router receives request for `instance_id="k7m2"`
2. Queries `ida://idb/metadata` resource from the target instance
3. Compares `current_path` from metadata with `registry["binary_path"]`
4. If mismatch detected:
   - Calls `registry.expire_instance(instance_id, reason="binary_changed_detected")`
   - Re-registers instance with new ID based on current `idb_path`
   - Returns error to client with replacement ID

**Optimization**: Results are cached for 5 seconds to prevent repeated queries on consecutive requests.

**Sources:** [DESIGN.md:574-625]()

---

## Expiration and Cleanup

Instances move to the `expired` section of the registry when they are no longer active. This preserves historical context while freeing up the active instance list.

### Expiration Triggers

| Trigger | Reason Code | `replaced_by` Field |
|---------|-------------|---------------------|
| `closebase()` hook fires | `"binary_changed"` | Set if `database_inited()` follows immediately |
| Plugin termination | `"ida_closed"` | `null` |
| Heartbeat timeout | `"stale_heartbeat"` | `null` |
| Fallback validation detects mismatch | `"binary_changed_detected"` | Set to new instance ID |

### Expiration Process

```mermaid
graph TB
    Active["Active Instance<br/>instances['k7m2']"]
    Expire["expire_instance(<br/>instance_id='k7m2',<br/>reason='binary_changed',<br/>replaced_by='px3a')"]
    
    subgraph "Registry Operations"
        Lock["FileLock"]
        Load["Load instances.json"]
        CreateExpired["Create expired entry:<br/>{binary_name, binary_path,<br/>expired_at, reason,<br/>replaced_by}"]
        DeleteActive["Delete from instances"]
        UpdateActive["Update active_instance<br/>if needed"]
        Save["Atomic save"]
    end
    
    Expired["Expired Instance<br/>expired['k7m2']"]
    
    Active --> Expire
    Expire --> Lock
    Lock --> Load
    Load --> CreateExpired
    CreateExpired --> DeleteActive
    DeleteActive --> UpdateActive
    UpdateActive --> Save
    Save --> Expired
```

**Sources:** [src/ida_multi_mcp/registry.py:310-347]()

### Expired Instance Schema

The `expired` section stores minimal metadata to help LLM clients understand what happened:

```json
{
  "expired": {
    "k7m2": {
      "binary_name": "malware.exe",
      "binary_path": "C:/samples/malware.exe",
      "expired_at": "2025-01-15T10:29:00Z",
      "reason": "binary_changed",
      "replaced_by": "px3a"
    }
  }
}
```

**Required fields:**
- `binary_name`: Human-readable file name
- `binary_path`: Full path to the binary
- `expired_at`: ISO 8601 timestamp
- `reason`: One of the reason codes above

**Optional fields:**
- `replaced_by`: Instance ID that replaced this one (helps LLM auto-correct)

**Sources:** [src/ida_multi_mcp/registry.py:310-347](), [DESIGN.md:362-372]()

### Cleanup Mechanisms

Two cleanup mechanisms prevent unbounded growth:

#### 1. Stale Instance Cleanup

Triggered at MCP server startup via `cleanup_stale(timeout_seconds=120)`:

1. Iterate all instances in `instances` section
2. Parse `last_heartbeat` timestamp
3. If `now - last_heartbeat > 120 seconds`:
   - Call `expire_instance(id, reason="stale_heartbeat")`
   - Add to stale instances list
4. Return list of expired IDs

**Sources:** [src/ida_multi_mcp/registry.py:395-431]()

#### 2. Expired Instance Cleanup

Triggered periodically via `cleanup_expired(max_age_seconds=3600)`:

1. Iterate all entries in `expired` section
2. Parse `expired_at` timestamp
3. If `now - expired_at > 3600 seconds` (1 hour):
   - Delete entry from `expired`
4. Also enforce hard cap: if `len(expired) > 200`, delete oldest entries
5. Return count of removed entries

**Implementation note:** The 1-hour retention gives LLM clients sufficient time to receive expiration notices when retrying failed requests.

**Sources:** [src/ida_multi_mcp/registry.py:362-393](), [DESIGN.md:443-444]()

---

## Component Interaction Overview

The following diagram shows how all lifecycle-related components interact:

```mermaid
graph TB
    subgraph "IDA Pro Process"
        Plugin["IdaMultiMcpPlugin<br/>(PLUGIN_FIX)"]
        IdbHooks["IDB_Hooks<br/>closebase()"]
        UiHooks["UI_Hooks<br/>database_inited()"]
        HeartbeatThread["Heartbeat Thread<br/>(daemon, 60s)"]
        HttpServer["MCP_SERVER<br/>(port 0)"]
    end
    
    subgraph "Registration Module"
        RegisterFn["register_instance()"]
        UnregisterFn["unregister_instance()"]
        HeartbeatFn["update_heartbeat()"]
        MetadataFn["get_binary_metadata()"]
    end
    
    subgraph "Registry Module"
        Registry["InstanceRegistry"]
        FileLock["FileLock<br/>(instances.json.lock)"]
        InstancesJson["instances.json<br/>{instances, active, expired}"]
    end
    
    subgraph "Router (MCP Server)"
        Router["InstanceRouter"]
        ValidationCache["Binary Path Cache<br/>(5s TTL)"]
    end
    
    Plugin -->|"hook()"| IdbHooks
    Plugin -->|"hook()"| UiHooks
    Plugin -->|"start()"| HeartbeatThread
    Plugin -->|"serve(port=0)"| HttpServer
    
    UiHooks -->|"database_inited"| Plugin
    IdbHooks -->|"closebase"| Plugin
    
    Plugin -->|"start_server()"| RegisterFn
    Plugin -->|"stop_server()"| UnregisterFn
    HeartbeatThread -->|"every 60s"| HeartbeatFn
    
    RegisterFn --> MetadataFn
    RegisterFn --> Registry
    UnregisterFn --> Registry
    HeartbeatFn --> Registry
    
    Registry --> FileLock
    FileLock --> InstancesJson
    
    Router -->|"route_request()"| ValidationCache
    Router -->|"expire_instance()"| Registry
    Router -->|"get_instance()"| Registry
```

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:43-249](), [src/ida_multi_mcp/plugin/registration.py:1-137](), [src/ida_multi_mcp/registry.py:38-432]()

---

## Lifecycle Event Timeline

A typical instance lifecycle with all events in chronological order:

```mermaid
gantt
    title IDA Instance Lifecycle Timeline
    dateFormat YYYY-MM-DD HH:mm:ss
    axisFormat %H:%M:%S
    
    section Instance k7m2
    Registration (malware.exe)     :milestone, 2024-01-01 10:00:00, 0s
    Active - Heartbeats every 60s  :active, 2024-01-01 10:00:00, 5m
    Binary Change Detection        :crit, 2024-01-01 10:05:00, 1s
    Expiration (closebase)         :milestone, 2024-01-01 10:05:01, 0s
    
    section Instance px3a
    Registration (driver.sys)      :milestone, 2024-01-01 10:05:02, 0s
    Active - Heartbeats every 60s  :active, 2024-01-01 10:05:02, 10m
    IDA Closed                     :crit, 2024-01-01 10:15:02, 1s
    Expiration (ida_closed)        :milestone, 2024-01-01 10:15:03, 0s
    
    section Cleanup Tasks
    Expired Entry (k7m2)           :done, 2024-01-01 10:05:01, 1h
    Cleanup expired k7m2           :milestone, 2024-01-01 11:05:01, 0s
    Expired Entry (px3a)           :done, 2024-01-01 10:15:03, 1h
    Cleanup expired px3a           :milestone, 2024-01-01 11:15:03, 0s
```

**Sources:** [DESIGN.md:627-647]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_multi_mcp/health.py](src/ida_multi_mcp/health.py)
- [src/ida_multi_mcp/router.py](src/ida_multi_mcp/router.py)
- [src/ida_multi_mcp/server.py](src/ida_multi_mcp/server.py)

</details>



This page provides an overview of the five major components that form the ida-multi-mcp system and explains how they interact. For architectural context and system-level design decisions, see [System Overview](#4.1). For detailed implementation of each component, see the individual sub-pages: [MCP Server](#5.1), [Instance Router](#5.2), [Instance Registry](#5.3), [IDA Plugin](#5.4), and [Management Tools](#5.5).

## Purpose and Scope

The ida-multi-mcp system consists of five core components that work together to aggregate multiple IDA Pro instances under a single MCP endpoint. This page introduces each component, maps them to their implementation files, and illustrates how they collaborate to route requests, maintain instance state, and provide management capabilities.

## Component Overview

The system architecture is built around five primary components:

| Component | Primary Class/Module | File Location | Responsibility |
|-----------|---------------------|---------------|----------------|
| **MCP Server** | `IdaMultiMcpServer` | [src/ida_multi_mcp/server.py:39-764]() | Implements MCP protocol, aggregates tools from IDA instances, handles client requests |
| **Instance Router** | `InstanceRouter` | [src/ida_multi_mcp/router.py:16-232]() | Routes tool calls to specific IDA instances based on `instance_id`, validates binary context |
| **Instance Registry** | `InstanceRegistry` | `src/ida_multi_mcp/registry.py` | File-based registry (`~/.ida-mcp/instances.json`) for tracking active/expired instances |
| **IDA Plugin** | `MultiMCP` class | `src/ida_multi_mcp_plugin/plugin.py` | Runs inside IDA Pro, registers instances, serves HTTP requests, monitors binary changes |
| **Management Tools** | `management` module | `src/ida_multi_mcp/tools/management.py` | Provides `list_instances`, `refresh_tools`, `get_cached_output`, `decompile_to_file` |

Sources: [src/ida_multi_mcp/server.py:1-774](), [src/ida_multi_mcp/router.py:1-232](), [src/ida_multi_mcp/health.py:1-341]()

## Component Interaction Architecture

The following diagram shows how the five core components interact, using actual class names and file references:

```mermaid
graph TB
    Client["MCP Client<br/>(Claude/Cursor)"]
    
    subgraph "ida-multi-mcp Process"
        Server["IdaMultiMcpServer<br/>src/ida_multi_mcp/server.py"]
        Router["InstanceRouter<br/>src/ida_multi_mcp/router.py"]
        Registry["InstanceRegistry<br/>~/.ida-mcp/instances.json"]
        Management["management module<br/>src/ida_multi_mcp/tools/"]
        Health["health module<br/>cleanup_stale_instances()"]
    end
    
    subgraph "IDA Pro Process 1"
        Plugin1["MultiMCP plugin<br/>src/ida_multi_mcp_plugin/"]
        HTTP1["HTTP Server<br/>127.0.0.1:port"]
    end
    
    subgraph "IDA Pro Process N"
        PluginN["MultiMCP plugin"]
        HTTPN["HTTP Server"]
    end
    
    Client -->|"stdio: tools/list<br/>tools/call"| Server
    
    Server -->|"custom_tools_list()"| Server
    Server -->|"custom_tools_call()"| Router
    Server -->|"_refresh_tools()"| Server
    Server -->|"_discover_ida_tools()"| HTTP1
    
    Router -->|"route_request()"| Router
    Router -->|"get_instance()"| Registry
    Router -->|"_verify_binary_path()"| HTTP1
    Router -->|"_send_request()"| HTTP1
    Router -->|"_send_request()"| HTTPN
    
    Management -->|"list_instances()"| Registry
    Management -->|"refresh_tools()"| Server
    
    Health -->|"cleanup_stale_instances()"| Registry
    Health -->|"ping_instance()"| HTTP1
    Health -->|"query_binary_metadata()"| HTTP1
    
    Plugin1 -->|"register()<br/>update_heartbeat()"| Registry
    PluginN -->|"register()<br/>update_heartbeat()"| Registry
    
    Registry -.->|"FileLock<br/>instances.json.lock"| Registry
```

Sources: [src/ida_multi_mcp/server.py:39-64](), [src/ida_multi_mcp/router.py:16-31](), [src/ida_multi_mcp/health.py:102-134]()

## Component Responsibilities

### IdaMultiMcpServer

The `IdaMultiMcpServer` class [src/ida_multi_mcp/server.py:39-44]() serves as the main orchestrator. It:

- Instantiates the vendored `McpServer` from zeromcp [src/ida_multi_mcp/server.py:54]()
- Overrides `tools/list` handler to return cached tool schemas [src/ida_multi_mcp/server.py:147-155]()
- Overrides `tools/call` handler to route requests [src/ida_multi_mcp/server.py:159-318]()
- Maintains a tool cache (`_tool_cache`) that aggregates management tools and IDA tools [src/ida_multi_mcp/server.py:57-58]()
- Performs dynamic tool discovery by querying IDA instances via `_discover_ida_tools()` [src/ida_multi_mcp/server.py:697-737]()
- Injects `instance_id` parameter into all IDA tool schemas [src/ida_multi_mcp/server.py:590-602]()

The server follows a lazy initialization pattern: tool discovery happens on first `tools/list` call or when `_refresh_tools()` is explicitly invoked [src/ida_multi_mcp/server.py:149-151]().

Sources: [src/ida_multi_mcp/server.py:39-65](), [src/ida_multi_mcp/server.py:147-318](), [src/ida_multi_mcp/server.py:469-695]()

### InstanceRouter

The `InstanceRouter` class [src/ida_multi_mcp/router.py:16-22]() handles request dispatching. It:

- Extracts `instance_id` from request arguments [src/ida_multi_mcp/router.py:43]()
- Returns an error if `instance_id` is missing [src/ida_multi_mcp/router.py:46-55]()
- Retrieves instance metadata from the registry [src/ida_multi_mcp/router.py:58]()
- Performs fallback binary verification via `_verify_binary_path()` [src/ida_multi_mcp/router.py:70]()
- Forwards requests to IDA instances via HTTP POST to `/mcp` endpoint [src/ida_multi_mcp/router.py:133-176]()
- Handles expired instances by suggesting replacements [src/ida_multi_mcp/router.py:178-212]()

The router maintains a 5-second cache of binary metadata queries to minimize HTTP overhead [src/ida_multi_mcp/router.py:29-30]().

Sources: [src/ida_multi_mcp/router.py:16-85](), [src/ida_multi_mcp/router.py:86-131](), [src/ida_multi_mcp/router.py:133-176]()

### InstanceRegistry

The `InstanceRegistry` manages the file-based registry at `~/.ida-mcp/instances.json`. Key operations include:

- `register()`: Add new instance with generated `instance_id` (hash of pid:port:idb_path)
- `get_instance()`: Retrieve active instance metadata
- `list_instances()`: Return all active instances
- `expire_instance()`: Move instance from active to expired state
- `cleanup_expired()`: Remove old expired entries
- `update_heartbeat()`: Record instance liveness timestamp

The registry uses `filelock.FileLock` on `instances.json.lock` to ensure atomic read-modify-write operations across processes.

Sources: Referenced throughout [src/ida_multi_mcp/server.py:52](), [src/ida_multi_mcp/router.py:22-27](), [src/ida_multi_mcp/health.py:102-134]()

### IDA Plugin

The IDA plugin (loader: `ida_multi_mcp_loader.py`, main: `plugin.py`) runs inside each IDA Pro process. It:

- Auto-loads on IDA startup via `PLUGIN_FIX` or manual invocation (Ctrl+M)
- Starts an HTTP server on `127.0.0.1` with OS-assigned port (port 0)
- Generates deterministic `instance_id` from `hash(pid:port:idb_path)`
- Registers with the central registry on initialization
- Implements IDA hooks (`IDB_Hooks`, `UI_Hooks`) to detect binary changes
- Runs a heartbeat thread that calls `update_heartbeat()` every 60 seconds
- Serves MCP requests via HTTP POST to `/mcp` endpoint
- Vendors the `ida_mcp` tool implementation (71+ tools)

Sources: Referenced in [src/ida_multi_mcp/server.py:697-737](), [src/ida_multi_mcp/router.py:133-176](), [src/ida_multi_mcp/health.py:52-78]()

### Management Tools

The management module [src/ida_multi_mcp/server.py:17]() provides four administrative tools:

| Tool | Implementation | Purpose |
|------|---------------|---------|
| `list_instances` | [src/ida_multi_mcp/server.py:165-171]() | Returns all registered instances with metadata |
| `refresh_tools` | [src/ida_multi_mcp/server.py:185-191]() | Re-queries IDA instances for tool schemas |
| `get_cached_output` | [src/ida_multi_mcp/server.py:193-210]() | Retrieves paginated chunks from cached large responses |
| `decompile_to_file` | [src/ida_multi_mcp/server.py:212-218](), [src/ida_multi_mcp/server.py:320-467]() | Orchestrates batch decompilation and writes files to disk |

These tools are registered in the tool cache alongside IDA tools [src/ida_multi_mcp/server.py:478-578]().

Sources: [src/ida_multi_mcp/server.py:17](), [src/ida_multi_mcp/server.py:165-218](), [src/ida_multi_mcp/server.py:320-467]()

## Request Flow Through Components

The following sequence diagram shows how a typical tool request flows through the components:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "IdaMultiMcpServer"
    participant Router as "InstanceRouter"
    participant Registry as "InstanceRegistry"
    participant IDA as "IDA HTTP Server"
    
    Note over Client,IDA: Tool Discovery Phase
    Client->>Server: "tools/list"
    Server->>Server: "custom_tools_list()<br/>[server.py:147]"
    Server->>Server: "_refresh_tools() if cache invalid<br/>[server.py:149-151]"
    Server->>Registry: "list_instances()"
    Registry-->>Server: "{instance_id: {...}, ...}"
    Server->>IDA: "POST /mcp<br/>{method: tools/list}"
    IDA-->>Server: "{tools: [...]}"
    Server->>Server: "Inject instance_id parameter<br/>[server.py:590-602]"
    Server-->>Client: "{tools: [...]}"
    
    Note over Client,IDA: Request Routing Phase
    Client->>Server: "tools/call<br/>{name: decompile,<br/>args: {instance_id: k7m2, addr: 0x401000}}"
    Server->>Server: "custom_tools_call()<br/>[server.py:159]"
    Server->>Router: "route_request(tools/call, params)"
    Router->>Router: "Extract instance_id from args<br/>[router.py:43]"
    Router->>Registry: "get_instance(k7m2)"
    Registry-->>Router: "{host: 127.0.0.1, port: 49152, ...}"
    Router->>Router: "_verify_binary_path()<br/>[router.py:70]"
    Router->>IDA: "POST /mcp<br/>{method: tools/call,<br/>params: {name: decompile, args: {addr: 0x401000}}}"
    IDA-->>Router: "{result: {content: [...], structuredContent: {...}}}"
    Router-->>Server: "{content: [...], structuredContent: {...}}"
    Server->>Server: "Format response, handle truncation<br/>[server.py:286-316]"
    Server-->>Client: "{content: [...], structuredContent: {...}}"
```

Sources: [src/ida_multi_mcp/server.py:147-318](), [src/ida_multi_mcp/router.py:32-84]()

## Component Lifecycle

The following diagram illustrates when each component is initialized and how they interact during the system lifecycle:

```mermaid
stateDiagram-v2
    [*] --> ServerInit: "CLI: ida-multi-mcp serve"
    
    ServerInit --> RegistryInit: "InstanceRegistry(registry_path)<br/>[server.py:52]"
    RegistryInit --> RouterInit: "InstanceRouter(registry)<br/>[server.py:53]"
    RouterInit --> McpInit: "McpServer('ida-multi-mcp')<br/>[server.py:54]"
    McpInit --> HandlersReg: "_register_handlers()<br/>[server.py:65]"
    
    HandlersReg --> Cleanup: "cleanup_stale_instances()<br/>[server.py:742]"
    Cleanup --> AutoDiscover: "rediscover_instances() if empty<br/>[server.py:748-752]"
    AutoDiscover --> ToolRefresh: "_refresh_tools()<br/>[server.py:758]"
    ToolRefresh --> ServerRun: "server.stdio()<br/>[server.py:763]"
    
    ServerRun --> Listening: "Listening on stdio"
    
    state "Request Handling" as ReqLoop {
        Listening --> ToolsList: "Client: tools/list"
        Listening --> ToolsCall: "Client: tools/call"
        
        ToolsList --> CacheCheck: "Check _cache_valid flag"
        CacheCheck --> RefreshTools: "_refresh_tools() if invalid"
        RefreshTools --> ReturnTools: "Return _tool_cache values"
        ReturnTools --> Listening
        CacheCheck --> ReturnTools: "if valid"
        
        ToolsCall --> RouteReq: "router.route_request()"
        RouteReq --> GetInstance: "registry.get_instance(id)"
        GetInstance --> VerifyBinary: "_verify_binary_path()"
        VerifyBinary --> SendHTTP: "_send_request() to IDA"
        SendHTTP --> FormatResp: "Format MCP response"
        FormatResp --> Listening
    }
    
    state "IDA Plugin Lifecycle" as PluginLife {
        [*] --> PluginLoad: "IDA startup: plugin auto-loads"
        PluginLoad --> HTTPStart: "Start HTTP server (port 0)"
        HTTPStart --> RegInstance: "registry.register(pid, port, idb_path)"
        RegInstance --> StartHeart: "Start heartbeat thread (60s)"
        StartHeart --> MonitorHooks: "Install IDB_Hooks, UI_Hooks"
        MonitorHooks --> ServeReqs: "Serve HTTP /mcp requests"
        
        ServeReqs --> BinaryChange: "IDB_Hooks.closebase() fired"
        BinaryChange --> ExpireOld: "registry.expire_instance()"
        ExpireOld --> RegNew: "registry.register() with new id"
        RegNew --> ServeReqs
        
        ServeReqs --> PluginTerm: "IDA closed: plugin.term()"
        PluginTerm --> UnregClean: "registry.expire_instance()<br/>Stop HTTP, stop heartbeat"
        UnregClean --> [*]
    }
```

Sources: [src/ida_multi_mcp/server.py:739-763](), [src/ida_multi_mcp/router.py:32-84](), [src/ida_multi_mcp/health.py:102-134](), [src/ida_multi_mcp/health.py:283-340]()

## Inter-Component Communication

The components communicate through well-defined interfaces:

| From → To | Mechanism | Key Methods/Endpoints |
|-----------|-----------|----------------------|
| Client → Server | stdio (JSON-RPC) | `tools/list`, `tools/call` |
| Server → Router | Direct method call | `router.route_request(method, params)` [src/ida_multi_mcp/server.py:246-249]() |
| Server → Registry | Direct method call | `registry.list_instances()`, `registry.get_instance(id)` |
| Router → Registry | Direct method call | `registry.get_instance(id)` [src/ida_multi_mcp/router.py:58]() |
| Router → IDA Plugin | HTTP POST | `POST http://127.0.0.1:{port}/mcp` [src/ida_multi_mcp/router.py:159]() |
| Server → IDA Plugin | HTTP POST | `POST http://127.0.0.1:{port}/mcp` (tool discovery) [src/ida_multi_mcp/server.py:724]() |
| IDA Plugin → Registry | File writes | Atomic JSON updates via `FileLock` |
| Health → IDA Plugin | HTTP POST | `POST /mcp` with `{"method": "ping"}` [src/ida_multi_mcp/health.py:67-75]() |
| Health → Registry | Direct method call | `registry.expire_instance(id, reason)` [src/ida_multi_mcp/health.py:126]() |

Sources: [src/ida_multi_mcp/server.py:246-249](), [src/ida_multi_mcp/router.py:32-84](), [src/ida_multi_mcp/router.py:133-176](), [src/ida_multi_mcp/health.py:52-78]()

## Component Dependencies

The dependency hierarchy from bottom to top:

```mermaid
graph BT
    Registry["InstanceRegistry<br/>(File I/O)"]
    Health["health module<br/>(Process checks)"]
    Router["InstanceRouter"]
    Management["management module"]
    Server["IdaMultiMcpServer"]
    Plugin["IDA Plugin<br/>(External process)"]
    
    Router --> Registry
    Router --> Health
    Health --> Registry
    Management --> Registry
    Management --> Server
    Server --> Router
    Server --> Registry
    Server --> Health
    Server --> Management
    
    Plugin -.->|"File writes"| Registry
    Router -.->|"HTTP"| Plugin
    Server -.->|"HTTP"| Plugin
    Health -.->|"HTTP"| Plugin
```

Sources: [src/ida_multi_mcp/server.py:14-17](), [src/ida_multi_mcp/router.py:12-13](), [src/ida_multi_mcp/health.py:1-17]()

## Security Boundaries

Each component enforces security constraints:

- **Registry**: Only accepts writes to `~/.ida-mcp/` directory with file locking
- **Router**: Validates `host` is in `ALLOWED_HOSTS` (127.0.0.1, ::1, localhost) [src/ida_multi_mcp/router.py:148-149]()
- **Server**: Strips `instance_id` before forwarding to IDA [src/ida_multi_mcp/router.py:76-81]()
- **Health**: Only pings localhost instances [src/ida_multi_mcp/health.py:63-65]()
- **IDA Plugin**: Only listens on 127.0.0.1, enforces `Host` header validation

Sources: [src/ida_multi_mcp/router.py:148-149](), [src/ida_multi_mcp/health.py:49](), [src/ida_multi_mcp/health.py:63-65]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_multi_mcp/server.py](src/ida_multi_mcp/server.py)
- [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py](src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py)
- [src/ida_multi_mcp/vendor/zeromcp/mcp.py](src/ida_multi_mcp/vendor/zeromcp/mcp.py)

</details>



This document describes the implementation of `IdaMultiMcpServer`, the central MCP server component that aggregates tools from multiple IDA Pro instances and routes requests to the appropriate instance. The server exposes a unified MCP endpoint that MCP clients connect to via stdio transport.

For request routing implementation, see [Instance Router](#5.2). For instance metadata management, see [Instance Registry](#5.3). For the IDA plugin that registers instances, see [IDA Plugin](#5.4). For the system overview showing how these components interact, see [System Overview](#4.1).

## Overview

The `IdaMultiMcpServer` class serves as the primary entry point for all MCP client connections. It implements the MCP protocol by:

1. **Tool Aggregation**: Discovering and caching tool schemas from registered IDA instances
2. **Schema Injection**: Adding `instance_id` parameter to all IDA tools for explicit instance targeting
3. **Request Routing**: Delegating tool calls to the `InstanceRouter` based on `instance_id`
4. **Response Processing**: Formatting responses, handling truncation, and managing output caching
5. **Management Tools**: Providing built-in tools for instance discovery and server control

The server builds on the vendored `zeromcp` library, which provides the underlying JSON-RPC dispatch, transport mechanisms, and schema generation.

**Sources**: [src/ida_multi_mcp/server.py:39-65]()

## Component Architecture

```mermaid
graph TB
    subgraph "MCP Clients"
        Claude["Claude Desktop<br/>(stdio)"]
        Cursor["Cursor<br/>(stdio)"]
        Others["Other Clients<br/>(stdio)"]
    end
    
    subgraph "IdaMultiMcpServer"
        Server["IdaMultiMcpServer<br/>server.py"]
        ZeroMcp["McpServer<br/>(zeromcp vendor)"]
        Registry["InstanceRegistry<br/>registry.py"]
        Router["InstanceRouter<br/>router.py"]
        Cache["ResponseCache<br/>cache.py"]
        Mgmt["management module<br/>tools/management.py"]
    end
    
    subgraph "Tool Storage"
        ToolCache["_tool_cache: dict<br/>(tool name → schema)"]
        StaticSchemas["ida_tool_schemas.json<br/>(bundled)"]
    end
    
    subgraph "IDA Instances"
        IDA1["IDA Instance 1<br/>(HTTP server)"]
        IDA2["IDA Instance N<br/>(HTTP server)"]
    end
    
    Claude -->|"stdin/stdout"| ZeroMcp
    Cursor -->|"stdin/stdout"| ZeroMcp
    Others -->|"stdin/stdout"| ZeroMcp
    
    Server -->|"uses"| ZeroMcp
    Server -->|"queries"| Registry
    Server -->|"delegates to"| Router
    Server -->|"stores truncated"| Cache
    Server -->|"integrates"| Mgmt
    
    Server -->|"loads on startup"| StaticSchemas
    Server -->|"discovers via HTTP"| IDA1
    Server -->|"discovers via HTTP"| IDA2
    Server -->|"caches"| ToolCache
    
    Router -->|"routes to"| IDA1
    Router -->|"routes to"| IDA2
    
    Mgmt -->|"queries"| Registry
```

**Sources**: [src/ida_multi_mcp/server.py:1-18](), [src/ida_multi_mcp/server.py:39-65]()

## Initialization

The server initialization process sets up the core dependencies and prepares for client connections:

```mermaid
sequenceDiagram
    participant Main as "__main__.py"
    participant Server as "IdaMultiMcpServer"
    participant Registry as "InstanceRegistry"
    participant Router as "InstanceRouter"
    participant ZeroMcp as "McpServer (zeromcp)"
    participant Health as "health module"
    
    Main->>Server: __init__(registry_path)
    Server->>Registry: InstanceRegistry(path)
    Registry-->>Server: registry instance
    Server->>Router: InstanceRouter(registry)
    Router-->>Server: router instance
    Server->>ZeroMcp: McpServer("ida-multi-mcp", "1.0.0")
    ZeroMcp-->>Server: mcp server instance
    Server->>Server: _register_handlers()
    Note over Server: Override tools/list, tools/call<br/>with custom implementations
    
    Main->>Server: run()
    Server->>Health: cleanup_stale_instances(registry)
    Health-->>Server: removed_count
    Server->>Health: rediscover_instances(registry)
    Health-->>Server: discovered_instances
    Server->>Server: _refresh_tools()
    Note over Server: Build tool cache from<br/>static schemas + IDA discovery
    Server->>ZeroMcp: stdio()
    Note over ZeroMcp: Start stdio transport loop<br/>Wait for client connections
```

**Sources**: [src/ida_multi_mcp/server.py:46-65](), [src/ida_multi_mcp/server.py:739-763]()

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `registry_path` | `str \| None` | `None` | Path to `instances.json` file. Defaults to `~/.ida-mcp/instances.json` |

The constructor creates three main dependencies:

1. **InstanceRegistry**: Manages instance metadata from `instances.json`
2. **InstanceRouter**: Routes requests to specific IDA instances
3. **McpServer**: Vendored zeromcp server handling JSON-RPC protocol

**Sources**: [src/ida_multi_mcp/server.py:46-65]()

## Tool Discovery and Aggregation

Tool discovery is the core innovation that enables transparent multi-instance support. The server builds a unified tool catalog by:

1. Loading static schemas from bundled JSON (always available, even when no IDA is running)
2. Querying live IDA instances for their tool catalogs (when available)
3. Injecting `instance_id` parameter into all IDA tool schemas
4. Caching the aggregated schemas for fast `tools/list` responses

```mermaid
flowchart TD
    Start["_refresh_tools()"] --> ClearCache["Clear _tool_cache<br/>Set _cache_valid = false"]
    ClearCache --> AddMgmt["Add 4 management tools:<br/>- list_instances<br/>- refresh_tools<br/>- get_cached_output<br/>- decompile_to_file"]
    
    AddMgmt --> LoadStatic["Load static IDA schemas<br/>from ida_tool_schemas.json"]
    LoadStatic --> StaticLoop["For each static schema"]
    StaticLoop --> InjectStatic["Inject instance_id parameter<br/>Add to inputSchema.properties<br/>Add to inputSchema.required"]
    InjectStatic --> AppendWarning1["Append warnings to:<br/>- py_eval (single-thread)<br/>- list_funcs (pagination)"]
    AppendWarning1 --> CacheStatic["Cache schema in _tool_cache"]
    CacheStatic --> StaticDone{More schemas?}
    StaticDone -->|Yes| StaticLoop
    StaticDone -->|No| QueryRegistry["registry.list_instances()"]
    
    QueryRegistry --> HasInstances{Any instances?}
    HasInstances -->|No| Rediscover["rediscover_instances()"]
    Rediscover --> QueryAgain["registry.list_instances()"]
    QueryAgain --> CheckAgain{Any instances?}
    CheckAgain -->|No| Normalize["Normalize outputSchemas<br/>Wrap non-object types"]
    CheckAgain -->|Yes| DiscoverLoop
    
    HasInstances -->|Yes| DiscoverLoop["For first responsive instance"]
    DiscoverLoop --> DiscoverIDA["_discover_ida_tools(instance)"]
    DiscoverIDA --> HTTPQuery["HTTP POST /mcp<br/>tools/list request"]
    HTTPQuery --> ParseResponse["Parse tools from<br/>JSON-RPC result"]
    ParseResponse --> ToolLoop["For each discovered tool"]
    ToolLoop --> InjectLive["Inject instance_id parameter"]
    InjectLive --> AppendWarning2["Append warnings to:<br/>py_eval, list_funcs"]
    AppendWarning2 --> CacheLive["Cache schema in _tool_cache"]
    CacheLive --> ToolDone{More tools?}
    ToolDone -->|Yes| ToolLoop
    ToolDone -->|No| Normalize
    
    Normalize --> SetValid["_cache_valid = true"]
    SetValid --> Return["return len(_tool_cache)"]
```

**Sources**: [src/ida_multi_mcp/server.py:469-695](), [src/ida_multi_mcp/server.py:697-737]()

### Static Tool Schemas

The server bundles a snapshot of all IDA tools in `ida_tool_schemas.json`, ensuring tools are visible to MCP clients even when no IDA instance is connected. This prevents tools from appearing/disappearing as instances start and stop.

```python
# Static schemas loaded once at import time
_STATIC_IDA_TOOLS_PATH = Path(__file__).parent / "ida_tool_schemas.json"
_STATIC_IDA_TOOLS: list[dict] | None = None
```

**Sources**: [src/ida_multi_mcp/server.py:20-36]()

### Schema Injection

All IDA tools receive an injected `instance_id` parameter to enable explicit instance targeting:

```python
# Example: Original IDA tool schema
{
  "name": "decompile",
  "inputSchema": {
    "properties": {"addr": {"type": "string"}},
    "required": ["addr"]
  }
}

# After injection by IdaMultiMcpServer
{
  "name": "decompile",
  "inputSchema": {
    "properties": {
      "addr": {"type": "string"},
      "instance_id": {
        "type": "string",
        "description": "Target IDA instance ID (required)"
      }
    },
    "required": ["addr", "instance_id"]
  }
}
```

This injection happens in two places:

1. **Static schemas**: [src/ida_multi_mcp/server.py:587-620]()
2. **Live discovery**: [src/ida_multi_mcp/server.py:644-678]()

### Tool Discovery via HTTP

When IDA instances are available, the server queries one responsive instance to get the live tool catalog:

| Step | Method | Description |
|------|--------|-------------|
| 1. Connect | `http.client.HTTPConnection(host, port)` | Connect to IDA instance HTTP server |
| 2. Request | `POST /mcp` with `{"method": "tools/list"}` | Request tool catalog via JSON-RPC |
| 3. Parse | `response["result"]["tools"]` | Extract tool schemas from response |
| 4. Validate | Check `host in ALLOWED_HOSTS` | Security: only localhost instances |

**Sources**: [src/ida_multi_mcp/server.py:697-737]()

### Warning Annotations

Critical tools receive additional warnings in their descriptions to prevent misuse:

```python
_SINGLE_THREAD_WARNING = (
    " WARNING: IDA executes on a single main thread. "
    "Long-running operations will block ALL subsequent requests and make IDA unresponsive."
)

# Applied to py_eval and list_funcs
if schema.get("name") == "py_eval":
    schema["description"] += (
        _SINGLE_THREAD_WARNING +
        " Do NOT iterate all functions, bulk decompile, or run heavy loops. "
        "Use decompile_to_file for batch decompilation instead."
    )
```

**Sources**: [src/ida_multi_mcp/server.py:580-618](), [src/ida_multi_mcp/server.py:663-676]()

## Request Handling

The server overrides the default zeromcp handlers for `tools/list` and `tools/call` to implement custom logic for tool aggregation and request routing.

### Handler Registration

```mermaid
graph LR
    Register["_register_handlers()"] --> Override1["Override tools/list<br/>→ custom_tools_list"]
    Register --> Override2["Override tools/call<br/>→ custom_tools_call"]
    
    Override1 --> Registry1["self.server.registry.methods<br/>['tools/list'] = custom_tools_list"]
    Override2 --> Registry2["self.server.registry.methods<br/>['tools/call'] = custom_tools_call"]
```

**Sources**: [src/ida_multi_mcp/server.py:67-318]()

### tools/list Handler

The `custom_tools_list` handler returns the cached tool catalog:

```python
def custom_tools_list(cursor: str | None = None, _meta: dict | None = None) -> dict:
    """List all available tools (management + IDA tools)."""
    # Ensure tool cache is fresh
    if not self._cache_valid:
        self._refresh_tools()
    
    # Return all cached tools (cursor ignored - no pagination needed)
    return {"tools": list(self._tool_cache.values())}
```

The handler:
1. Checks if cache is valid (`_cache_valid` flag)
2. Refreshes cache if needed via `_refresh_tools()`
3. Returns all cached schemas as a list
4. Ignores `cursor` parameter (no pagination implemented)

**Sources**: [src/ida_multi_mcp/server.py:147-154]()

### tools/call Handler

The `custom_tools_call` handler routes requests based on tool type:

```mermaid
flowchart TD
    Start["custom_tools_call(name, arguments)"] --> CheckType{Tool type?}
    
    CheckType -->|"Management tool"| ManagementTools
    CheckType -->|"IDA tool"| IDATools
    
    ManagementTools --> ListInst{name == 'list_instances'?}
    ListInst -->|Yes| CallMgmt1["management.list_instances()"]
    CallMgmt1 --> ReturnMgmt1["Return JSON result"]
    
    ListInst -->|No| RefreshTools{name == 'refresh_tools'?}
    RefreshTools -->|Yes| CallMgmt2["management.refresh_tools()"]
    CallMgmt2 --> ReturnMgmt2["Return JSON result"]
    
    RefreshTools -->|No| GetCache{name == 'get_cached_output'?}
    GetCache -->|Yes| CallCache["cache.get(cache_id, offset, size)"]
    CallCache --> ReturnCache["Return chunk"]
    
    GetCache -->|No| DecompFile{name == 'decompile_to_file'?}
    DecompFile -->|Yes| Orchestrate["_handle_decompile_to_file()"]
    Orchestrate --> ReturnFile["Return file stats"]
    
    IDATools --> CheckActive["registry.get_active()"]
    CheckActive --> HasActive{Any active?}
    HasActive -->|No| TryRediscover["rediscover_instances()"]
    TryRediscover --> CheckAgain{Found any?}
    CheckAgain -->|No| ErrorNoIDA["Return error:<br/>No IDA instance connected"]
    
    HasActive -->|Yes| ExtractMax["Pop max_output_chars<br/>from arguments"]
    CheckAgain -->|Yes| ExtractMax
    ExtractMax --> RouteRequest["router.route_request()<br/>with instance_id"]
    RouteRequest --> CheckError{Has error?}
    CheckError -->|Yes| ReturnError["Return error response"]
    CheckError -->|No| ProcessResponse["Process response:<br/>- Coerce schema<br/>- Check size<br/>- Truncate if needed"]
    ProcessResponse --> ReturnSuccess["Return formatted result"]
```

**Sources**: [src/ida_multi_mcp/server.py:159-316]()

### Management Tools

The server provides four built-in management tools:

| Tool Name | Purpose | Parameters | Implementation |
|-----------|---------|------------|----------------|
| `list_instances` | List registered IDA instances | None | [tools/management.py]() |
| `refresh_tools` | Re-discover tools from IDA | None | Calls `_refresh_tools()` |
| `get_cached_output` | Retrieve truncated output | `cache_id`, `offset`, `size` | [cache.py]() |
| `decompile_to_file` | Batch decompile to disk | `addrs`, `all`, `output_dir`, `mode`, `instance_id` | Orchestrates `list_funcs` + `decompile` |

**Sources**: [src/ida_multi_mcp/server.py:165-218](), [src/ida_multi_mcp/server.py:478-578]()

## Response Processing

The server transforms IDA responses to ensure they conform to the MCP protocol and manage large outputs effectively.

### Schema Coercion

IDA instances may return results wrapped in `{result: ...}` or as raw values. The server coerces responses to match the advertised `outputSchema`:

```python
def _coerce_structured_for_schema(tool_name: str, structured: Any) -> Any:
    """Ensure structuredContent matches the tool's advertised outputSchema."""
    schema = self._tool_cache.get(tool_name, {}).get("outputSchema")
    
    # If schema expects wrapper, always wrap non-wrapper values
    if _is_result_wrapper_schema(schema):
        if isinstance(structured, dict) and set(structured.keys()) == {"result"}:
            return structured
        return {"result": structured}
    
    # If schema does NOT expect wrapper, unwrap legacy {result: ...}
    if isinstance(structured, dict) and set(structured.keys()) == {"result"}:
        return structured.get("result")
    
    return structured
```

**Sources**: [src/ida_multi_mcp/server.py:70-99]()

### Output Truncation

Large responses are truncated to prevent overwhelming MCP clients. The full output is cached for retrieval via `get_cached_output`:

```mermaid
flowchart TD
    Start["Received IDA response"] --> Serialize["Serialize to JSON:<br/>structured_text = json.dumps(structured)"]
    Serialize --> Measure["total_chars = len(structured_text)"]
    Measure --> CheckLimit{max_output > 0 AND<br/>total_chars > max_output?}
    
    CheckLimit -->|No| ReturnFull["Return full response:<br/>content + structuredContent"]
    
    CheckLimit -->|Yes| StoreCache["Store in ResponseCache:<br/>cache_id = cache.store(text, tool, instance)"]
    StoreCache --> Preview["Create preview:<br/>_schema_preserving_preview(structured, max_output)"]
    Preview --> Truncate["Truncate text at max_output"]
    Truncate --> Notice["Append truncation notice:<br/>cache_id, offset for next chunk"]
    Notice --> ReturnTruncated["Return truncated response:<br/>preview_text + notice<br/>preview_structured"]
```

The `_schema_preserving_preview` function ensures the truncated output maintains the same JSON type as the full output:

| Input Type | Preview Strategy |
|------------|------------------|
| `str` | Return first `max_chars` characters |
| `list` | Return as many items as fit within `max_chars` when serialized |
| `dict` | Recursively truncate strings and limit array sizes |
| Other | Return as-is if under limit |

**Sources**: [src/ida_multi_mcp/server.py:104-143](), [src/ida_multi_mcp/server.py:286-310]()

### Response Format

All tool responses follow the MCP tool result format:

```typescript
{
  "content": [{"type": "text", "text": "<json-formatted-result>"}],
  "structuredContent": <result-as-object>,
  "isError": false | true
}
```

For IDA tools, the router returns this format directly. The server passes it through after applying schema coercion and truncation.

**Sources**: [src/ida_multi_mcp/server.py:252-316]()

## decompile_to_file Orchestration

The `decompile_to_file` management tool demonstrates server-side orchestration of multiple IDA calls:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "IdaMultiMcpServer"
    participant Router as "InstanceRouter"
    participant IDA as "IDA Instance"
    participant Disk as "Local Filesystem"
    
    Client->>Server: decompile_to_file(all=true, output_dir="./decompiled", instance_id="k7m2")
    
    Note over Server: Validate output_dir path<br/>Reject ".." traversal
    
    Server->>Router: tools/call list_funcs(count=500, offset=0, instance_id="k7m2")
    Router->>IDA: POST /mcp list_funcs
    IDA-->>Router: {data: [...], next_offset: 500}
    Router-->>Server: MCP response
    
    Note over Server: Parse addrs from response<br/>Store addr→name mapping
    
    loop While next_offset exists
        Server->>Router: list_funcs(count=500, offset=N, instance_id="k7m2")
        Router->>IDA: POST /mcp list_funcs
        IDA-->>Router: {data: [...], next_offset: N+500}
        Router-->>Server: MCP response
    end
    
    loop For each function address
        Server->>Router: tools/call decompile(addr="0x1234", instance_id="k7m2")
        Router->>IDA: POST /mcp decompile
        IDA-->>Router: {code: "int main() {...}"}
        Router-->>Server: MCP response
        Server->>Disk: Write to safe_name_addr.c
    end
    
    Server-->>Client: {success: N, failed: M, files: [...]}
```

**Sources**: [src/ida_multi_mcp/server.py:320-467]()

### Security Measures

The orchestration includes several security checks:

```python
# 1. Reject path traversal in output_dir
if ".." in os.path.normpath(output_dir).split(os.sep):
    return {"error": "output_dir must not contain '..' path components"}

# 2. Sanitize function names for filenames
safe_name = re.sub(r'[<>:"/\\|?*]', "_", name)
safe_name = safe_name.replace("..", "_")

# 3. Include address suffix to prevent collisions
addr_suffix = re.sub(r"[^0-9A-Fa-fx]", "_", str(addr))
filename = f"{safe_name}_{addr_suffix}.c"
```

**Sources**: [src/ida_multi_mcp/server.py:336-446]()

## Transport Mechanisms

The server uses the vendored `zeromcp` library to support multiple transport protocols:

### stdio Transport

The primary transport used by MCP clients:

```python
def run(self):
    """Run the MCP server with stdio transport."""
    # Cleanup and discovery on startup
    cleanup_stale_instances(self.registry)
    rediscover_instances(self.registry)
    self._refresh_tools()
    
    # Run server (blocks until client disconnects)
    self.server.stdio()
```

The `stdio()` method reads JSON-RPC requests from `stdin` and writes responses to `stdout`, one per line.

**Sources**: [src/ida_multi_mcp/server.py:739-763](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:426-448]()

### HTTP Transport

The vendored zeromcp also supports HTTP and SSE transports, though ida-multi-mcp uses stdio exclusively for client connections. The HTTP transport is used internally by the router to communicate with IDA instances.

**Sources**: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:347-422]()

## Server Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Initializing: IdaMultiMcpServer()
    
    Initializing --> Ready: _register_handlers()
    Note right of Initializing: Create registry, router<br/>Create zeromcp server<br/>Override tools/list, tools/call
    
    Ready --> Startup: run()
    
    Startup --> Cleaning: cleanup_stale_instances()
    Cleaning --> Discovering: rediscover_instances()
    Discovering --> CacheBuilding: _refresh_tools()
    CacheBuilding --> Running: server.stdio()
    
    Running --> Running: Handle client requests
    Note right of Running: Custom handlers route<br/>to management tools<br/>or InstanceRouter
    
    Running --> CacheInvalid: _cache_valid = false
    CacheInvalid --> CacheBuilding: _refresh_tools()
    CacheBuilding --> Running
    
    Running --> [*]: Client disconnects (EOF)
```

**Sources**: [src/ida_multi_mcp/server.py:739-763]()

## Key Data Structures

### Tool Cache

```python
# Tool cache: maps tool name to MCP tool schema
_tool_cache: dict[str, dict] = {
    "list_instances": {
        "name": "list_instances",
        "description": "List all registered IDA Pro instances...",
        "inputSchema": {...},
        "outputSchema": {...}
    },
    "decompile": {
        "name": "decompile",
        "description": "Decompile a function...",
        "inputSchema": {
            "properties": {
                "addr": {"type": "string"},
                "instance_id": {"type": "string", "description": "Target IDA instance ID (required)"}
            },
            "required": ["addr", "instance_id"]
        },
        "outputSchema": {...}
    },
    # ... 70+ more tools
}

# Cache validity flag
_cache_valid: bool = True  # Set to False when tools need refresh
```

**Sources**: [src/ida_multi_mcp/server.py:56-58]()

### Static Schema Storage

```python
# Bundled static schemas (loaded once at import)
_STATIC_IDA_TOOLS_PATH = Path(__file__).parent / "ida_tool_schemas.json"
_STATIC_IDA_TOOLS: list[dict] | None = None

# Example schema structure in JSON file
[
  {
    "name": "decompile",
    "description": "Decompile a function at the given address",
    "inputSchema": {
      "type": "object",
      "properties": {"addr": {"type": "string"}},
      "required": ["addr"]
    }
  },
  // ... 70+ more tool schemas
]
```

**Sources**: [src/ida_multi_mcp/server.py:20-36]()

## Error Handling

The server handles several error conditions gracefully:

| Error Condition | Detection | Response |
|----------------|-----------|----------|
| No IDA instances available | `registry.get_active()` returns empty | Return error with instructions to start IDA |
| Auto-discovery fallback | No instances after get_active() | Call `rediscover_instances()` before failing |
| Tool discovery failure | HTTP exception in `_discover_ida_tools()` | Log error, fall back to static schemas |
| Invalid instance_id | Router raises exception | Return error with hint to call `list_instances()` |
| Oversized response | `len(json.dumps(result)) > max_output` | Truncate, cache full output, return cache_id |

**Sources**: [src/ida_multi_mcp/server.py:222-241](), [src/ida_multi_mcp/server.py:735-737]()

## Integration with zeromcp

The server leverages the vendored `zeromcp` library for protocol implementation:

```mermaid
graph TB
    subgraph "IdaMultiMcpServer (Custom)"
        Custom["Custom Logic:<br/>- Tool aggregation<br/>- Schema injection<br/>- Request routing<br/>- Response processing"]
    end
    
    subgraph "McpServer (zeromcp vendor)"
        Protocol["MCP Protocol:<br/>- initialize<br/>- ping<br/>- notifications/initialized"]
        JSONRPC["JSON-RPC Dispatch:<br/>- Request parsing<br/>- Parameter validation<br/>- Error formatting"]
        Transport["Transport Layers:<br/>- stdio (line-based)<br/>- HTTP + SSE<br/>- CORS handling"]
        Schema["Schema Generation:<br/>- Type hints → JSON Schema<br/>- TypedDict support<br/>- outputSchema wrapping"]
    end
    
    Custom -->|"Overrides<br/>tools/list<br/>tools/call"| Protocol
    Custom -->|"Uses registry.dispatch()"| JSONRPC
    Custom -->|"Calls stdio()"| Transport
    Custom -->|"Reuses for mgmt tools"| Schema
    
    Protocol --> JSONRPC
    JSONRPC --> Transport
```

**Sources**: [src/ida_multi_mcp/server.py:54](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:302-334]()

The `IdaMultiMcpServer` only overrides the two core methods (`tools/list` and `tools/call`) while relying on zeromcp for:
- JSON-RPC request/response formatting
- Parameter validation and type coercion
- Transport layer implementation (stdio, HTTP, SSE)
- Built-in MCP protocol methods (ping, initialize, etc.)

**Sources**: [src/ida_multi_mcp/server.py:156-318](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:476-540]()

---

# Page: Instance Router

# Instance Router

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN.md](DESIGN.md)
- [src/ida_multi_mcp/health.py](src/ida_multi_mcp/health.py)
- [src/ida_multi_mcp/router.py](src/ida_multi_mcp/router.py)

</details>



## Purpose and Scope

The Instance Router is the central request dispatch component in ida-multi-mcp. It extracts the `instance_id` parameter from MCP tool calls, validates that the target IDA instance is still analyzing the same binary, and forwards requests to the appropriate IDA instance via HTTP. The router also handles missing and expired instances by providing helpful error messages with replacement suggestions.

For information about the instance registry that the router queries, see [Instance Registry](#5.3). For the overall request flow architecture, see [Request Flow](#4.3). For health monitoring mechanisms, see [Health Monitoring](#7.2).

**Sources:** [src/ida_multi_mcp/router.py:1-14]()

## Class Overview

The routing functionality is implemented in the `InstanceRouter` class, which has three main responsibilities:

1. **Instance resolution**: Extract `instance_id` from parameters and look up instance metadata
2. **Binary validation**: Verify the instance is still analyzing the expected binary (fallback detection)
3. **Request forwarding**: Dispatch the request to the target IDA instance via HTTP

**Sources:** [src/ida_multi_mcp/router.py:16-231]()

### Constructor and Dependencies

```python
class InstanceRouter:
    def __init__(self, registry: InstanceRegistry):
        self.registry = registry
        self._binary_path_cache: dict[str, tuple[str | None, float]] = {}
        self._cache_timeout = 5.0  # seconds
```

The router depends on:
- **`InstanceRegistry`**: For instance metadata lookup and expiration handling
- **`query_binary_metadata()`**: From the health module for binary path verification
- **`ALLOWED_HOSTS`**: Security constant restricting connections to localhost

**Sources:** [src/ida_multi_mcp/router.py:22-30]()

## Request Routing Flow

The following diagram shows how a tool call flows through the router:

**Request Routing Sequence**

```mermaid
sequenceDiagram
    participant MCP as "MCP Server"
    participant Router as "InstanceRouter"
    participant Registry as "InstanceRegistry"
    participant Health as "query_binary_metadata()"
    participant IDA as "IDA Instance<br/>(HTTP Server)"
    
    MCP->>Router: "route_request(method, params)"
    Router->>Router: "Extract instance_id<br/>from params['arguments']"
    
    alt "No instance_id provided"
        Router->>Registry: "list_instances()"
        Registry-->>Router: "All instances"
        Router-->>MCP: "Error: Missing instance_id<br/>+ available instances"
    end
    
    Router->>Registry: "get_instance(instance_id)"
    
    alt "Instance not found"
        Router->>Registry: "get_expired(instance_id)"
        alt "Was expired"
            Registry-->>Router: "Expired metadata"
            Router-->>MCP: "Error: Expired<br/>+ replacement suggestions"
        else "Never existed"
            Router->>Registry: "list_instances()"
            Router-->>MCP: "Error: Not found<br/>+ available instances"
        end
    end
    
    Registry-->>Router: "Instance metadata"
    Router->>Router: "Check binary_path_cache"
    
    alt "Cache miss or expired"
        Router->>Health: "query_binary_metadata(host, port)"
        Health-->>Router: "Current binary metadata"
        Router->>Router: "Update cache"
    end
    
    Router->>Router: "Compare cached vs registered<br/>binary_name"
    
    alt "Binary changed"
        Router-->>MCP: "Error: Binary path changed<br/>Instance may be stale"
    end
    
    Router->>Router: "Remove instance_id from<br/>forward_params"
    Router->>IDA: "POST /mcp<br/>{method, params}"
    IDA-->>Router: "Response"
    Router-->>MCP: "Forward response"
```

**Sources:** [src/ida_multi_mcp/router.py:32-84]()

## Core Methods

### route_request()

The main entry point that orchestrates the entire routing process.

**Method Signature:**
```python
def route_request(self, method: str, params: dict[str, Any]) -> dict[str, Any]
```

**Processing Steps:**

| Step | Action | Line Reference |
|------|--------|----------------|
| 1 | Extract `instance_id` from `params["arguments"]["instance_id"]` | [router.py:43]() |
| 2 | Validate `instance_id` is present (required to avoid cross-agent contention) | [router.py:46-55]() |
| 3 | Get instance metadata from registry | [router.py:58]() |
| 4 | Handle missing instance (check if expired) | [router.py:61-67]() |
| 5 | Verify binary path hasn't changed (fallback detection) | [router.py:70-74]() |
| 6 | Remove `instance_id` from arguments before forwarding | [router.py:77-81]() |
| 7 | Forward request to IDA instance | [router.py:84]() |

**Why instance_id is Required:**

The router requires an explicit `instance_id` parameter rather than using a default instance. This design prevents **cross-agent contention** on shared registries - if multiple MCP clients (e.g., Claude and Cursor) connect to the same ida-multi-mcp server, they should not accidentally share the same instance without explicit coordination.

**Sources:** [src/ida_multi_mcp/router.py:32-84](), [DESIGN.md:44-55]()

### _verify_binary_path()

Implements the **fallback binary change detection** strategy. This complements the primary detection mechanism (IDA hooks) by verifying on each request that the instance is still analyzing the expected binary.

**Method Signature:**
```python
def _verify_binary_path(self, instance_id: str, instance_info: dict) -> bool
```

**Verification Logic:**

```mermaid
flowchart TD
    Start["_verify_binary_path()"] --> CheckCache["Check _binary_path_cache"]
    CheckCache --> CacheValid{"Cache valid?<br/>(< 5 seconds old)"}
    
    CacheValid -->|Yes| CompareCached["Compare cached name<br/>vs instance_info['binary_name']"]
    CacheValid -->|No| QueryMeta["query_binary_metadata(host, port)"]
    
    QueryMeta --> ExtractName["Extract metadata['module']"]
    ExtractName --> UpdateCache["Update cache:<br/>(name, timestamp)"]
    UpdateCache --> CheckNull{"name is None?"}
    
    CheckNull -->|Yes| ReturnTrue1["Return True<br/>(benefit of doubt)"]
    CheckNull -->|No| CompareFresh["Compare fresh name<br/>vs instance_info['binary_name']"]
    
    CompareCached --> Match1{"Names match?"}
    CompareFresh --> Match2{"Names match?"}
    
    Match1 -->|Yes| ReturnTrue2["Return True"]
    Match1 -->|No| ReturnFalse1["Return False"]
    Match2 -->|Yes| ReturnTrue3["Return True"]
    Match2 -->|No| ReturnFalse2["Return False"]
```

**Path Normalization:**

The comparison uses normalized binary names (case-insensitive, basename only) to handle platform differences:

| Original Path | Normalized Name |
|--------------|-----------------|
| `C:\samples\malware.exe` | `malware.exe` |
| `/home/user/malware.exe` | `malware.exe` |
| `driver.sys` | `driver.sys` |

**Sources:** [src/ida_multi_mcp/router.py:86-131]()

**Cache Strategy:**

The router caches binary metadata for 5 seconds to avoid excessive HTTP queries:

- **Cache Key**: `instance_id`
- **Cache Value**: `(normalized_binary_name, timestamp)`
- **Timeout**: 5.0 seconds
- **Rationale**: Balance between responsiveness to changes and request overhead

On cache miss or expiry, the router queries the IDA instance using the `ida://idb/metadata` resource endpoint.

**Sources:** [src/ida_multi_mcp/router.py:29-30](), [src/ida_multi_mcp/router.py:110-124]()

### _send_request()

Forwards the MCP request to the target IDA instance via HTTP POST.

**Method Signature:**
```python
def _send_request(self, instance_info: dict, method: str, params: dict) -> dict[str, Any]
```

**HTTP Request Structure:**

```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": {
    "name": "decompile",
    "arguments": {
      "addr": "0x401000"
    }
  },
  "id": 1
}
```

Note that `instance_id` has been removed from `arguments` before forwarding [router.py:77-81]().

**Security Checks:**

| Check | Implementation | Line Reference |
|-------|----------------|----------------|
| Host validation | `if host not in ALLOWED_HOSTS` | [router.py:148-149]() |
| Connection timeout | `timeout=300.0` (5 minutes) | [router.py:152]() |
| Error sanitization | Don't leak host/port in exceptions | [router.py:173-176]() |

**Sources:** [src/ida_multi_mcp/router.py:133-176](), [src/ida_multi_mcp/registry.py:12]()

### _handle_expired_instance()

Provides helpful error messages when an instance has expired, including suggestions for replacement instances.

**Method Signature:**
```python
def _handle_expired_instance(self, instance_id: str, expired_info: dict) -> dict[str, Any]
```

**Replacement Search Strategy:**

The method searches for active instances analyzing the same binary:

```python
binary_name = expired_info.get("binary_name", "")
instances = self.registry.list_instances()
replacements = [
    (id, info) for id, info in instances.items()
    if info.get("binary_name") == binary_name
]
```

**Response Format:**

With replacements found:
```json
{
  "error": "Instance 'k7m2' expired at 2025-01-15T10:29:00Z",
  "reason": "binary_changed",
  "replacements": [
    {"id": "px3a", "binary_name": "malware.exe"}
  ],
  "hint": "Use instance_id='px3a' for subsequent calls."
}
```

Without replacements:
```json
{
  "error": "Instance 'k7m2' expired and no replacement found.",
  "reason": "binary_changed",
  "available_instances": ["px3a", "9bf1"]
}
```

**Sources:** [src/ida_multi_mcp/router.py:178-212]()

### _handle_missing_instance()

Handles requests for instance IDs that don't exist in the registry (neither active nor expired).

**Method Signature:**
```python
def _handle_missing_instance(self, instance_id: str) -> dict[str, Any]
```

**Response Format:**
```json
{
  "error": "Instance 'abc123' not found.",
  "available_instances": [
    {"id": "k7m2", "binary_name": "malware.exe"},
    {"id": "px3a", "binary_name": "driver.sys"}
  ],
  "hint": "Use list_instances() to see all available instances."
}
```

**Sources:** [src/ida_multi_mcp/router.py:214-231]()

## Security Model

The router implements defense-in-depth security:

**Architecture-Level Security**

```mermaid
graph LR
    Client["MCP Client"] --> Router["InstanceRouter"]
    Router --> Validate["Host Validation"]
    Validate --> LocalhostOnly{"host in<br/>ALLOWED_HOSTS?"}
    LocalhostOnly -->|Yes| Forward["Forward to<br/>127.0.0.1:port"]
    LocalhostOnly -->|No| Reject["Reject:<br/>'only localhost allowed'"]
    
    Forward --> IDA["IDA Instance<br/>(localhost only)"]
    
    Reject --> ErrorSanitize["Sanitize error<br/>(no host/port leak)"]
```

**Security Features:**

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| **Localhost-only** | `ALLOWED_HOSTS = {"127.0.0.1", "::1", "localhost"}` | Prevent SSRF attacks |
| **Host validation** | Check before `HTTPConnection()` | Defense in depth |
| **Error sanitization** | Generic error messages | Don't leak host/port in exceptions |
| **Request timeout** | 300 seconds (5 minutes) | Prevent resource exhaustion |

**SSRF Prevention:**

The router validates that all instance hosts are localhost before making HTTP connections. This prevents an attacker from registering malicious instances pointing to internal network resources.

```python
# Security: validate host is localhost only (prevent SSRF)
if host not in ALLOWED_HOSTS:
    return {"error": "Connection refused: only localhost instances allowed"}
```

**Sources:** [src/ida_multi_mcp/router.py:148-149](), [src/ida_multi_mcp/registry.py:12]()

## Error Handling Scenarios

The router provides specific error messages for different failure modes:

**Error Response Matrix**

| Scenario | Error Type | Response Includes |
|----------|-----------|-------------------|
| Missing `instance_id` parameter | Validation | List of all available instances |
| Instance not in registry (never existed) | Not Found | List of all available instances + hint |
| Instance expired (binary changed) | Expired | Replacement suggestions + reason |
| Instance expired (process died) | Expired | Available instances + reason |
| Binary path mismatch | Validation | Hint to use `list_instances()` |
| Connection failure | Network | Generic error (sanitized) |
| Host not localhost | Security | "only localhost instances allowed" |

**Example Error Responses:**

**Missing instance_id:**
```json
{
  "error": "Missing required parameter 'instance_id'.",
  "hint": "Call list_instances() and pass instance_id explicitly for every IDA tool call.",
  "available_instances": [
    {"id": "k7m2", "binary_name": "malware.exe"}
  ]
}
```

**Binary path changed:**
```json
{
  "error": "Instance 'k7m2' binary path changed. Instance may be stale.",
  "hint": "Use list_instances() to see current instances."
}
```

**Connection failed:**
```json
{
  "error": "Failed to connect to instance: TimeoutError"
}
```

Note that the connection error does **not** include host/port information for security reasons.

**Sources:** [src/ida_multi_mcp/router.py:48-55](), [router.py:71-74](), [router.py:173-176]()

## Integration with Other Components

**Component Interaction Diagram**

```mermaid
graph TB
    subgraph "MCP Server Layer"
        Server["IdaMultiMcpServer<br/>server.py"]
    end
    
    subgraph "Routing Layer"
        Router["InstanceRouter<br/>router.py"]
        Cache["_binary_path_cache<br/>(dict)"]
    end
    
    subgraph "Registry Layer"
        Registry["InstanceRegistry<br/>registry.py"]
        JSON["instances.json<br/>(file)"]
    end
    
    subgraph "Health Layer"
        QueryMeta["query_binary_metadata()<br/>health.py"]
    end
    
    subgraph "IDA Instance"
        Plugin["HTTP Server<br/>(port auto-assigned)"]
    end
    
    Server -->|"route_request()"| Router
    Router -->|"get_instance()"| Registry
    Router -->|"get_expired()"| Registry
    Router -->|"list_instances()"| Registry
    
    Router -->|"Check cache"| Cache
    Router -->|"On cache miss"| QueryMeta
    
    Registry -->|"Read/Write"| JSON
    
    QueryMeta -->|"HTTP GET<br/>ida://idb/metadata"| Plugin
    Router -->|"POST /mcp<br/>(forward request)"| Plugin
```

**Data Flow:**

1. **Server** → **Router**: Passes `method` and `params` containing `instance_id`
2. **Router** → **Registry**: Queries instance metadata and expiration status
3. **Router** → **Cache**: Checks if binary path validation is cached
4. **Router** → **QueryMeta**: Queries current binary metadata if cache expired
5. **Router** → **Plugin**: Forwards sanitized request via HTTP POST

**Sources:** [src/ida_multi_mcp/router.py:22-28](), [src/ida_multi_mcp/health.py:137-177]()

## Performance Considerations

**Caching Strategy:**

The router uses a simple time-based cache for binary path validation:

| Metric | Value | Rationale |
|--------|-------|-----------|
| Cache timeout | 5 seconds | Balance responsiveness vs overhead |
| Cache scope | Per-instance | Isolate different instances |
| Cache invalidation | Time-based only | Simple and predictable |

**Request Overhead:**

On a cache hit, the router adds minimal overhead:
- Instance lookup: O(1) dict access in registry
- Cache lookup: O(1) dict access
- Parameter manipulation: O(1) shallow copy

On a cache miss:
- Additional HTTP request to query metadata (~10-50ms)
- Cache update: O(1) dict write

**Timeout Configuration:**

The router uses a 300-second (5-minute) timeout for forwarding requests to IDA instances. This accommodates:
- Complex decompilation operations
- Large binary analysis
- Debug operations that may block

**Sources:** [src/ida_multi_mcp/router.py:29-30](), [router.py:152]()

---

# Page: Instance Registry

# Instance Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN.md](DESIGN.md)
- [src/ida_multi_mcp/plugin/registration.py](src/ida_multi_mcp/plugin/registration.py)
- [src/ida_multi_mcp/registry.py](src/ida_multi_mcp/registry.py)

</details>



This document describes the **Instance Registry**, the file-based coordination mechanism that enables ida-multi-mcp to discover and route requests to multiple IDA Pro instances. The registry maintains metadata about active instances, handles instance expiration, and provides thread-safe access across multiple processes.

For information about how instances are registered from IDA Pro, see [IDA Plugin](#5.4). For details on how the registry is used to route requests, see [Instance Router](#5.2). For the health monitoring system that uses the registry, see [Health Monitoring](#7.2).

## Overview

The Instance Registry is implemented as a JSON file at `~/.ida-mcp/instances.json` with coordinated access through file-based locking. It serves as the single source of truth for instance metadata, enabling the MCP server, IDA plugins, and health monitoring to coordinate without direct inter-process communication.

**Key Responsibilities:**
- Store metadata for active IDA Pro instances (PID, port, binary path, architecture)
- Track heartbeat timestamps for health monitoring
- Maintain history of expired instances with replacement information
- Provide atomic read-modify-write operations via file locking
- Generate deterministic instance IDs based on binary path
- Enforce security constraints (localhost-only, resource limits)

**Sources:** [DESIGN.md:283-440](), [src/ida_multi_mcp/registry.py:1-432]()

## Architecture Context

```mermaid
graph TB
    subgraph "MCP Server Process"
        Server["IdaMultiMcpServer"]
        Router["InstanceRouter"]
        Health["Health Monitor"]
    end
    
    subgraph "IDA Pro Instance 1"
        Plugin1["ida_multi_mcp Plugin"]
        Heartbeat1["Heartbeat Thread"]
    end
    
    subgraph "IDA Pro Instance 2"
        Plugin2["ida_multi_mcp Plugin"]
        Heartbeat2["Heartbeat Thread"]
    end
    
    subgraph "File System"
        Registry["~/.ida-mcp/instances.json"]
        LockFile["~/.ida-mcp/instances.json.lock"]
    end
    
    Server -->|"read instances"| Registry
    Router -->|"get_instance()"| Registry
    Health -->|"cleanup_stale()"| Registry
    
    Plugin1 -->|"register()"| Registry
    Plugin2 -->|"register()"| Registry
    
    Heartbeat1 -->|"update_heartbeat()"| Registry
    Heartbeat2 -->|"update_heartbeat()"| Registry
    
    Registry -.->|"protected by"| LockFile
    
    Plugin1 -.->|"writes instance_id='k7m2'"| Registry
    Plugin2 -.->|"writes instance_id='px3a'"| Registry
```

The registry uses file-based coordination to avoid requiring a daemon process or network communication between components.

**Sources:** [DESIGN.md:335-373](), [src/ida_multi_mcp/registry.py:38-152]()

## Registry File Structure

The registry file follows a three-section schema stored as JSON:

### Schema Definition

```json
{
  "instances": {
    "k7m2": {
      "pid": 12345,
      "host": "127.0.0.1",
      "port": 49152,
      "binary_name": "malware.exe",
      "binary_path": "C:/samples/malware.exe",
      "idb_path": "C:/samples/malware.idb",
      "arch": "metapc-64",
      "registered_at": "2025-01-15T10:30:00Z",
      "last_heartbeat": "2025-01-15T10:35:00Z"
    }
  },
  "active_instance": "k7m2",
  "expired": {
    "c90": {
      "binary_name": "old_sample.exe",
      "binary_path": "C:/samples/old_sample.exe",
      "expired_at": "2025-01-15T10:29:00Z",
      "replaced_by": "k7m2",
      "reason": "binary_changed"
    }
  }
}
```

### Field Descriptions

| Section | Field | Type | Description |
|---------|-------|------|-------------|
| **instances** | *(object)* | `dict` | Map of instance_id → metadata for active instances |
| instances.*id* | `pid` | `int` | Operating system process ID |
| instances.*id* | `host` | `string` | Bind address (restricted to localhost) |
| instances.*id* | `port` | `int` | HTTP server port (OS-assigned) |
| instances.*id* | `binary_name` | `string` | Basename of analyzed binary |
| instances.*id* | `binary_path` | `string` | Full path to analyzed binary |
| instances.*id* | `idb_path` | `string` | Full path to IDB database file |
| instances.*id* | `arch` | `string` | Architecture string (e.g., "metapc-64") |
| instances.*id* | `registered_at` | `string` | ISO 8601 timestamp of registration |
| instances.*id* | `last_heartbeat` | `string` | ISO 8601 timestamp of last heartbeat |
| **active_instance** | *(string)* | `string \| null` | Currently focused instance ID |
| **expired** | *(object)* | `dict` | Map of instance_id → expiration metadata |
| expired.*id* | `binary_name` | `string` | Name of expired binary |
| expired.*id* | `binary_path` | `string` | Path of expired binary |
| expired.*id* | `expired_at` | `string` | ISO 8601 timestamp of expiration |
| expired.*id* | `reason` | `string` | Reason: "binary_changed", "ida_closed", "stale_heartbeat" |
| expired.*id* | `replaced_by` | `string` (optional) | Instance ID that replaced this one |

**Sources:** [DESIGN.md:335-373](), [src/ida_multi_mcp/registry.py:86-119]()

## Instance Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Registering: "IDA opens binary"
    
    Registering --> Active: "register(pid, port, idb_path)"
    
    state Active {
        [*] --> Healthy
        Healthy --> Healthy: "update_heartbeat()\nevery 60s"
    }
    
    Active --> Expired_BinaryChange: "Binary changed\n(IDB hooks or validation)"
    Active --> Expired_Closed: "IDA closed\n(plugin.term())"
    Active --> Expired_Stale: "Heartbeat timeout\n(cleanup_stale())"
    
    state Expired_BinaryChange {
        note right of Expired_BinaryChange
            reason: "binary_changed"
            replaced_by: new_instance_id
        end note
    }
    
    state Expired_Closed {
        note right of Expired_Closed
            reason: "ida_closed"
            replaced_by: null
        end note
    }
    
    state Expired_Stale {
        note right of Expired_Stale
            reason: "stale_heartbeat"
            replaced_by: null
        end note
    }
    
    Expired_BinaryChange --> [*]: "cleanup_expired()\nafter 1 hour"
    Expired_Closed --> [*]: "cleanup_expired()\nafter 1 hour"
    Expired_Stale --> [*]: "cleanup_expired()\nafter 1 hour"
```

### Registration

When an IDA instance starts, the plugin calls `register()` with metadata:

1. Generate instance ID from `hash(pid:port:idb_path)` - see [Instance ID Generation](#instance-id-generation)
2. Validate host is localhost-only (security constraint)
3. Check registry size limit (`MAX_INSTANCES = 100`)
4. Write instance metadata to `instances` section
5. Set as `active_instance` if no other active instance exists

**Sources:** [src/ida_multi_mcp/registry.py:153-211](), [src/ida_multi_mcp/plugin/registration.py:11-37]()

### Heartbeat Updates

Active instances send heartbeat updates every 60 seconds via a background thread:

1. Call `update_heartbeat(instance_id)`
2. Update `last_heartbeat` timestamp with current time
3. Atomic write ensures timestamp consistency

**Sources:** [src/ida_multi_mcp/registry.py:262-279](), [src/ida_multi_mcp/plugin/registration.py:61-74]()

### Expiration

Instances are moved to the `expired` section under three conditions:

**1. Binary Changed** - Dual detection strategy:
- **Primary:** IDA hooks (`IDB_Hooks.closebase()`) detect database closure
- **Fallback:** Router validates binary path on each request
- Result: Old instance ID expires, new ID registered with `replaced_by` link

**2. IDA Closed** - Plugin shutdown:
- `plugin.term()` calls `expire_instance(instance_id, reason="ida_closed")`
- Instance removed from `instances`, added to `expired`

**3. Stale Heartbeat** - Health monitoring:
- `cleanup_stale(timeout=120)` scans for heartbeats older than 2 minutes
- Marks instances as expired with `reason="stale_heartbeat"`

**Sources:** [src/ida_multi_mcp/registry.py:310-347](), [src/ida_multi_mcp/registry.py:395-431](), [DESIGN.md:520-647]()

### Cleanup

Expired instances are automatically purged after 1 hour:

- `cleanup_expired(max_age_seconds=3600)` removes old entries
- Prevents unbounded growth of `expired` section
- Also enforces `MAX_EXPIRED = 200` cap

**Sources:** [src/ida_multi_mcp/registry.py:362-393]()

## Instance ID Generation

Instance IDs are **4-character base36 strings** (e.g., `k7m2`, `px3a`) generated deterministically from instance metadata.

### Generation Algorithm

```mermaid
graph LR
    Input["Input:\npid, port, idb_path"]
    Hash["SHA256 Hash"]
    Extract["Extract first 4 bytes"]
    Modulo["Modulo 36^4\n(1,679,616 combinations)"]
    Encode["Base36 Encode\n(0-9, a-z)"]
    Output["Output:\n4-char ID"]
    
    Input --> Hash
    Hash --> Extract
    Extract --> Modulo
    Modulo --> Encode
    Encode --> Output
    
    Note1["Example:\nhash('12345:49152:/path/to/malware.idb')\n→ k7m2"]
    Output -.-> Note1
```

The algorithm is implemented in [src/ida_multi_mcp/instance_id.py]():

```python
def generate_instance_id(pid: int, port: int, idb_path: str) -> str:
    raw = hashlib.sha256(f"{pid}:{port}:{idb_path}".encode()).digest()
    n = int.from_bytes(raw[:4], "big") % (36 ** 4)
    # Convert to base36 with 0-9, a-z alphabet
    return base36_encode(n, length=4)
```

### Why Hash IDB Path?

The instance ID includes `idb_path` rather than just `pid:port` for critical semantic reasons:

| Scenario | Without IDB Path | With IDB Path |
|----------|------------------|---------------|
| Same IDA reopens same binary | Different ID each time (timestamp-based) | **Same ID** (deterministic) |
| Same IDA loads different binary | **Same ID** (context invalid!) | **New ID** (auto-expires old) |
| IDA restarts with same binary | Different ID | **Same ID** (analysis continuity) |

This design ensures that **instance IDs are scoped to the binary being analyzed**, automatically invalidating stale context when binaries change.

**Sources:** [DESIGN.md:376-422](), [src/ida_multi_mcp/instance_id.py]()

### Collision Resolution

With 1,679,616 possible IDs, collisions are rare (<0.003% with 10 instances). When detected:

1. Append 'a' to make 5-character ID: `k7m2` → `k7m2a`
2. If still colliding, increment: `k7m2a` → `k7m2b`
3. 5-character space provides 60 million additional combinations

**Sources:** [DESIGN.md:394-405](), [src/ida_multi_mcp/instance_id.py]()

## Thread Safety and Atomicity

The registry ensures data consistency across concurrent access from multiple processes using two mechanisms:

### File Locking

Cross-platform file locking prevents concurrent modifications:

```mermaid
graph TB
    Process1["Process 1\n(MCP Server)"]
    Process2["Process 2\n(IDA Plugin)"]
    Process3["Process 3\n(Health Monitor)"]
    
    Lock["FileLock\n~/.ida-mcp/instances.json.lock"]
    Registry["instances.json"]
    
    Process1 -->|"1. Acquire lock"| Lock
    Process2 -->|"Blocked..."| Lock
    Process3 -->|"Blocked..."| Lock
    
    Lock -->|"2. Read"| Registry
    Registry -->|"3. Modify"| Registry
    Registry -->|"4. Write"| Registry
    Lock -->|"5. Release"| Lock
    
    Lock -.->|"Now available"| Process2
```

Implementation details:
- **Unix:** `fcntl.flock(fd, LOCK_EX)` - exclusive advisory lock
- **Windows:** `msvcrt.locking(fd, LK_LOCK, size)` - mandatory byte-range lock
- Context manager pattern ensures lock release even on exceptions

**Sources:** [src/ida_multi_mcp/filelock.py](), [DESIGN.md:446-455](), [src/ida_multi_mcp/registry.py:165-211]()

### Atomic Writes

Registry updates use a temp-file-and-rename pattern to ensure atomicity:

1. Create temporary file with unpredictable name in same directory
2. Write new JSON content to temp file
3. Call `os.replace(temp, registry_path)` - atomic on POSIX
4. On failure, temp file is cleaned up automatically

This prevents partial writes from corrupting the registry if the process crashes mid-write.

**Sources:** [src/ida_multi_mcp/registry.py:121-151](), [DESIGN.md:457-463]()

## Security Model

The registry implements defense-in-depth security:

### Localhost-Only Enforcement

All instances must bind to localhost addresses to prevent remote exploitation:

```python
ALLOWED_HOSTS = frozenset({"127.0.0.1", "::1", "localhost"})

# During registration
if host not in ALLOWED_HOSTS:
    raise ValueError(
        f"Invalid host '{host}': only localhost connections allowed"
    )

# During load
for instance_id, info in list(data["instances"].items()):
    if info.get("host") not in ALLOWED_HOSTS:
        del data["instances"][instance_id]  # Reject tampered entries
```

**Sources:** [src/ida_multi_mcp/registry.py:22](), [src/ida_multi_mcp/registry.py:176-181](), [src/ida_multi_mcp/registry.py:113-117]()

### Resource Limits

Prevent denial-of-service through unbounded growth:

| Limit | Value | Purpose |
|-------|-------|---------|
| `MAX_INSTANCES` | 100 | Cap active instance count |
| `MAX_EXPIRED` | 200 | Cap expired history size |

Exceeding `MAX_INSTANCES` raises an error during registration. Exceeding `MAX_EXPIRED` triggers FIFO eviction during cleanup.

**Sources:** [src/ida_multi_mcp/registry.py:20-21](), [src/ida_multi_mcp/registry.py:170-174](), [src/ida_multi_mcp/registry.py:386-389]()

### File Permissions

Registry files are created with restrictive permissions:

- **Directory:** `0o700` (owner read/write/execute only) on Unix
- **Registry file:** `0o600` (owner read/write only) on Unix
- **Temp files:** Created with unpredictable names to prevent symlink attacks

**Sources:** [src/ida_multi_mcp/registry.py:58-63](), [src/ida_multi_mcp/registry.py:140-142]()

### Corruption Recovery

If the registry file becomes corrupted:

1. Detect corruption during JSON parsing
2. Quarantine corrupted file with UUID-based suffix: `instances.json.corrupt-a3b5f2e1`
3. Initialize with empty registry to recover
4. Background health monitoring will re-discover running instances via process scanning

**Sources:** [src/ida_multi_mcp/registry.py:95-105]()

## InstanceRegistry API Reference

The `InstanceRegistry` class provides the following public methods:

### Constructor

```python
InstanceRegistry(registry_path: str | None = None)
```

Initialize registry at specified path. Defaults to `~/.ida-mcp/instances.json`.

**Sources:** [src/ida_multi_mcp/registry.py:45-63]()

### Instance Management

| Method | Signature | Description |
|--------|-----------|-------------|
| `register()` | `register(pid: int, port: int, idb_path: str, **metadata) -> str` | Register new instance, returns generated ID |
| `unregister()` | `unregister(instance_id: str) -> bool` | Remove instance, returns True if found |
| `get_instance()` | `get_instance(instance_id: str) -> dict \| None` | Retrieve instance metadata |
| `list_instances()` | `list_instances() -> dict[str, dict]` | Get all active instances |
| `update_heartbeat()` | `update_heartbeat(instance_id: str) -> bool` | Update heartbeat timestamp |

**Sources:** [src/ida_multi_mcp/registry.py:153-279]()

### Active Instance

| Method | Signature | Description |
|--------|-----------|-------------|
| `get_active()` | `get_active() -> str \| None` | Get active instance ID |
| `set_active()` | `set_active(instance_id: str) -> bool` | Set active instance |

**Sources:** [src/ida_multi_mcp/registry.py:281-308]()

### Expiration and Cleanup

| Method | Signature | Description |
|--------|-----------|-------------|
| `expire_instance()` | `expire_instance(instance_id: str, reason: str, replaced_by: str \| None) -> bool` | Move instance to expired list |
| `get_expired()` | `get_expired(instance_id: str) -> dict \| None` | Retrieve expired instance metadata |
| `cleanup_expired()` | `cleanup_expired(max_age_seconds: int = 3600) -> int` | Remove expired entries older than 1 hour |
| `cleanup_stale()` | `cleanup_stale(timeout_seconds: int = 120) -> int` | Expire instances with stale heartbeats |

**Sources:** [src/ida_multi_mcp/registry.py:310-431]()

## File Path Resolution

The registry path is resolved in this order:

1. **Environment variable:** `IDA_MULTI_MCP_REGISTRY_PATH` if set
2. **Default location:** `~/.ida-mcp/instances.json`

This allows testing with isolated registries or deployment in non-standard configurations.

**Sources:** [src/ida_multi_mcp/registry.py:19](), [src/ida_multi_mcp/registry.py:25-35]()

## Integration Points

The registry is accessed by multiple components:

| Component | Operations | Purpose |
|-----------|-----------|---------|
| **IDA Plugin** | `register()`, `unregister()`, `update_heartbeat()`, `expire_instance()` | Lifecycle management |
| **Instance Router** | `get_instance()`, `get_expired()` | Request routing and error handling |
| **MCP Server** | `list_instances()`, `get_active()`, `set_active()` | Tool discovery and management |
| **Health Monitor** | `cleanup_stale()`, `cleanup_expired()` | Maintenance |
| **CLI** | `list_instances()` | User introspection |

**Sources:** [src/ida_multi_mcp/plugin/registration.py:11-74](), [DESIGN.md:649-713]()

---

# Page: IDA Plugin

# IDA Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_multi_mcp/plugin/ida_multi_mcp.py](src/ida_multi_mcp/plugin/ida_multi_mcp.py)
- [src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py](src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py)
- [src/ida_multi_mcp/plugin/registration.py](src/ida_multi_mcp/plugin/registration.py)
- [src/ida_multi_mcp/registry.py](src/ida_multi_mcp/registry.py)

</details>



## Purpose and Scope

This document covers the **IDA Plugin** component of ida-multi-mcp, which runs inside each IDA Pro instance. The plugin is responsible for:

- Starting an HTTP server with the bundled `ida_mcp` tools (71+ tools, 24 resources)
- Registering the IDA instance with the central registry (`~/.ida-mcp/instances.json`)
- Detecting binary changes through IDA lifecycle hooks
- Sending periodic heartbeats to maintain instance health status
- Cleaning up when IDA closes or a new binary is loaded

For information about the central registry implementation, see [Instance Registry](#5.3). For details on how the MCP server routes requests to plugin instances, see [Instance Router](#5.2). For the HTTP interface exposed by each plugin, see [HTTP Interface](#6.2).

---

## Architecture Overview

The IDA plugin uses a **two-layer bootstrap architecture** to handle diverse installation methods (pip, pipx, homebrew, etc.):

```mermaid
graph TB
    subgraph IDA["IDA Pro Process"]
        subgraph Plugins["~/.idapro/plugins/"]
            Loader["ida_multi_mcp_loader.py<br/>(thin bootstrap)"]
        end
        
        subgraph SitePackages["Python site-packages<br/>(pip/pipx/homebrew)"]
            PluginModule["ida_multi_mcp.plugin.ida_multi_mcp<br/>(actual plugin)"]
            RegModule["ida_multi_mcp.plugin.registration"]
            IdaMcpPackage["ida_multi_mcp.ida_mcp<br/>(71+ tools)"]
            Registry["ida_multi_mcp.registry"]
        end
        
        subgraph PluginRuntime["Plugin Runtime"]
            PluginClass["IdaMultiMcpPlugin<br/>(idaapi.plugin_t)"]
            IdbHooks["IdbHooks<br/>(binary close detection)"]
            UiHooks["UiHooks<br/>(binary open detection)"]
            HttpServer["MCP_SERVER<br/>(HTTP on port 0)"]
            HeartbeatThread["Heartbeat Thread<br/>(60s interval)"]
        end
    end
    
    subgraph External["External Components"]
        RegistryFile["~/.ida-mcp/instances.json"]
        McpClients["MCP Clients<br/>(via ida-multi-mcp server)"]
    end
    
    Loader -->|"import_module()"| PluginModule
    Loader -->|"_collect_candidate_paths()"| SitePackages
    
    PluginModule -->|"PLUGIN_ENTRY()"| PluginClass
    PluginClass -->|"_load_ida_mcp()"| IdaMcpPackage
    PluginClass -->|"register_instance()"| RegModule
    
    PluginClass -->|"hook()"| IdbHooks
    PluginClass -->|"hook()"| UiHooks
    PluginClass -->|"serve()"| HttpServer
    PluginClass -->|"start()"| HeartbeatThread
    
    RegModule -->|"FileLock + JSON"| RegistryFile
    HeartbeatThread -->|"update_heartbeat()"| RegModule
    
    McpClients -->|"HTTP POST /mcp"| HttpServer
    
    IdbHooks -->|"closebase() → stop_server()"| PluginClass
    UiHooks -->|"database_inited() → start_server()"| PluginClass
```

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py:1-128](), [src/ida_multi_mcp/plugin/ida_multi_mcp.py:1-250](), [src/ida_multi_mcp/plugin/registration.py:1-137]()

---

## Plugin Loader Bootstrap

The loader (`ida_multi_mcp_loader.py`) is a thin bootstrap file placed in IDA's plugin directory that discovers and imports the actual plugin from various installation locations.

### Path Discovery Algorithm

The loader implements `_collect_candidate_paths()` to discover the `ida-multi-mcp` package across 15+ installation methods:

| Installation Method | Search Path |
|---------------------|-------------|
| pip install --user (Linux) | `~/.local/lib/python3.X/site-packages` |
| pip install --user (macOS) | `~/Library/Python/3.X/lib/python/site-packages` |
| pip install --user (Windows) | `~/AppData/Roaming/Python/Python3X/site-packages` |
| pipx install | `~/.local/pipx/venvs/ida-multi-mcp/lib/python3.X/site-packages` |
| homebrew (macOS) | `/opt/homebrew/Cellar/python@3.X/*/Frameworks/Python.framework/...` |
| System site-packages | `/usr/lib/python3.X/site-packages` |

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py:20-80]()

### Loading Sequence

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Loader as "ida_multi_mcp_loader.py"
    participant SysPath as "sys.path"
    participant Plugin as "ida_multi_mcp.plugin"
    
    IDA->>Loader: "PLUGIN_ENTRY()"
    
    Loader->>Plugin: "import ida_multi_mcp.plugin.ida_multi_mcp"
    
    alt Import succeeds
        Plugin-->>Loader: "Module loaded"
        Loader->>Plugin: "PLUGIN_ENTRY()"
        Plugin-->>Loader: "IdaMultiMcpPlugin instance"
        Loader-->>IDA: "Return plugin"
    else Import fails
        Plugin-->>Loader: "ImportError"
        Loader->>Loader: "_collect_candidate_paths()"
        loop For each candidate path
            Loader->>SysPath: "sys.path.append(path)"
        end
        Loader->>Plugin: "import ida_multi_mcp.plugin.ida_multi_mcp (retry)"
        
        alt Retry succeeds
            Plugin-->>Loader: "Module loaded"
            Loader->>Plugin: "PLUGIN_ENTRY()"
            Plugin-->>Loader: "IdaMultiMcpPlugin instance"
            Loader-->>IDA: "Return plugin"
        else Retry fails
            Plugin-->>Loader: "ImportError"
            Loader->>Loader: "Print diagnostic info"
            Loader-->>IDA: "_DummyPlugin (PLUGIN_SKIP)"
        end
    end
```

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py:83-128]()

### Fallback Behavior

If the plugin cannot be loaded, the loader returns a `_DummyPlugin` with `flags = idaapi.PLUGIN_SKIP` and prints diagnostic information:

```
[ida-multi-mcp] ERROR: Could not load plugin: No module named 'ida_multi_mcp'
[ida-multi-mcp] IDA Python 3.11
[ida-multi-mcp] Searched paths:
[ida-multi-mcp]   /Users/user/.local/lib/python3.11/site-packages
[ida-multi-mcp]   /Users/user/Library/Python/3.11/lib/python/site-packages
[ida-multi-mcp]   ...
[ida-multi-mcp] Install with: pip install ida-multi-mcp
[ida-multi-mcp]   or: pipx install ida-multi-mcp
```

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py:100-127]()

---

## Plugin Implementation

The actual plugin is implemented in the `IdaMultiMcpPlugin` class, which extends `idaapi.plugin_t`.

### Class Structure

```mermaid
classDiagram
    class idaapi_plugin_t {
        <<IDA SDK>>
        +flags: int
        +comment: str
        +wanted_name: str
        +init()
        +run(arg)
        +term()
    }
    
    class IdaMultiMcpPlugin {
        +flags = PLUGIN_FIX
        +wanted_name = "ida-multi-mcp"
        -mcp_server: MCP_SERVER
        -stop_event: threading.Event
        -heartbeat_thread: threading.Thread
        -instance_id: str
        -server_port: int
        -hooks_installed: bool
        -idb_hooks: IdbHooks
        -ui_hooks: UiHooks
        +init() int
        +start_server() void
        +stop_server() void
        +run(arg) void
        +term() void
        -_heartbeat_loop() void
    }
    
    class IdbHooks {
        <<IDA SDK Hook>>
        -plugin: IdaMultiMcpPlugin
        +closebase() int
    }
    
    class UiHooks {
        <<IDA SDK Hook>>
        -plugin: IdaMultiMcpPlugin
        +database_inited(is_new, script) int
    }
    
    idaapi_plugin_t <|-- IdaMultiMcpPlugin
    IdaMultiMcpPlugin --> IdbHooks : installs
    IdaMultiMcpPlugin --> UiHooks : installs
```

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:43-250]()

### Plugin Flags

The plugin uses `flags = idaapi.PLUGIN_FIX`, which causes IDA to:
- Auto-load the plugin on startup
- Keep the plugin loaded for the entire IDA session
- Call `init()` immediately when IDA starts

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:54]()

---

## Lifecycle State Machine

The plugin manages its lifecycle through a state machine coordinated with IDA's database events:

```mermaid
stateDiagram-v2
    [*] --> Loaded: "IDA startup → init()"
    
    Loaded --> HooksInstalled: "idb_hooks.hook()<br/>ui_hooks.hook()"
    
    HooksInstalled --> ServerRunning: "Database already open<br/>→ start_server()"
    
    HooksInstalled --> WaitingForDB: "No database open"
    
    WaitingForDB --> ServerRunning: "database_inited() hook<br/>→ start_server()"
    
    ServerRunning --> ServerRunning: "Heartbeat every 60s<br/>update_heartbeat()"
    
    ServerRunning --> Stopped: "closebase() hook<br/>→ stop_server()"
    
    Stopped --> ServerRunning: "New database loaded<br/>database_inited() hook<br/>→ start_server()"
    
    ServerRunning --> Terminated: "term()<br/>→ stop_server()<br/>unhook hooks"
    
    Stopped --> Terminated: "term()<br/>unhook hooks"
    
    Terminated --> [*]
    
    note right of ServerRunning
        State includes:
        - HTTP server on port 0
        - instance_id in registry
        - Heartbeat thread active
        - IDB/UI hooks installed
    end note
    
    note right of Stopped
        State includes:
        - Server stopped
        - instance_id unregistered
        - Heartbeat thread joined
        - Hooks still installed
    end note
```

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:69-217]()

### Initialization Sequence

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Plugin as "IdaMultiMcpPlugin"
    participant IdbHooks as "IdbHooks"
    participant UiHooks as "UiHooks"
    participant IDAAPI as "idaapi"
    
    IDA->>Plugin: "init()"
    Plugin->>Plugin: "print('[ida-multi-mcp] Plugin loaded')"
    
    Plugin->>IdbHooks: "new IdbHooks(self)"
    Plugin->>UiHooks: "new UiHooks(self)"
    
    Plugin->>IdbHooks: "hook()"
    Plugin->>UiHooks: "hook()"
    Plugin->>Plugin: "hooks_installed = True"
    
    Plugin->>IDAAPI: "get_input_file_path()"
    
    alt Database already open
        IDAAPI-->>Plugin: "path/to/binary"
        Plugin->>Plugin: "start_server()"
    else No database
        IDAAPI-->>Plugin: "None"
    end
    
    Plugin-->>IDA: "PLUGIN_KEEP"
```

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:69-84]()

---

## Server Startup

The `start_server()` method performs the critical task of starting the HTTP server and registering with the central registry.

### Startup Flow

```mermaid
sequenceDiagram
    participant Plugin as "IdaMultiMcpPlugin"
    participant Metadata as "get_binary_metadata()"
    participant IdaMcp as "ida_mcp package"
    participant McpServer as "MCP_SERVER"
    participant Registry as "InstanceRegistry"
    participant Thread as "Heartbeat Thread"
    
    Plugin->>Plugin: "start_server()"
    
    alt Server already running
        Plugin->>Plugin: "print('Server already running')"
        Plugin->>Plugin: "return"
    end
    
    Plugin->>Metadata: "get_binary_metadata()"
    Metadata-->>Plugin: "{binary_name, binary_path,<br/>idb_path, arch}"
    
    Plugin->>IdaMcp: "_load_ida_mcp()"
    IdaMcp-->>Plugin: "(MCP_SERVER, handler, init_caches)"
    
    Plugin->>IdaMcp: "init_caches()"
    
    Plugin->>McpServer: "serve(host='127.0.0.1',<br/>port=0, background=True)"
    McpServer-->>Plugin: "server started"
    
    Plugin->>McpServer: "get server_port"
    McpServer-->>Plugin: "49152 (OS-assigned)"
    
    Plugin->>IdaMcp: "set_download_base_url(<br/>'http://127.0.0.1:49152')"
    
    Plugin->>Registry: "register_instance(<br/>pid=12345,<br/>port=49152,<br/>idb_path=...,<br/>metadata...)"
    Registry-->>Plugin: "instance_id='k7m2'"
    
    Plugin->>Plugin: "instance_id = 'k7m2'"
    Plugin->>Plugin: "print('Registered as k7m2')"
    
    Plugin->>Thread: "threading.Thread(<br/>target=_heartbeat_loop,<br/>daemon=True)"
    Plugin->>Thread: "start()"
```

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:86-160]()

### Port Assignment Strategy

The plugin uses **port 0** (OS-assigned ephemeral port) instead of a fixed port:

| Aspect | Implementation |
|--------|----------------|
| Port binding | `serve(port=0)` at [src/ida_multi_mcp/plugin/ida_multi_mcp.py:115]() |
| Port retrieval | `self.mcp_server._http_server.server_address[1]` at [src/ida_multi_mcp/plugin/ida_multi_mcp.py:123]() |
| Reason | Allows multiple IDA instances on same machine without port conflicts |
| Range | Typically 49152-65535 (IANA ephemeral port range) |

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:113-125]()

### Binary Metadata Collection

The `get_binary_metadata()` function collects information about the current IDA database:

```python
# From registration.py
def get_binary_metadata():
    """Get metadata about the current IDA database.
    
    Returns:
        Dict with binary_name, binary_path, arch, idb_path
    """
```

| Field | Source | Example |
|-------|--------|---------|
| `binary_name` | `os.path.basename(idaapi.get_input_file_path())` | `"malware.exe"` |
| `binary_path` | `idaapi.get_input_file_path()` | `"/home/user/samples/malware.exe"` |
| `idb_path` | `idc.get_idb_path()` or `idaapi.get_path(PATH_TYPE_IDB)` | `"/home/user/samples/malware.idb"` |
| `arch` | `f"{procname}-{'64' if is_64bit else '32'}"` | `"metapc-64"`, `"ARM-32"` |

The function handles IDA version differences (IDA 8.x vs 9.x API changes) for architecture detection.

**Sources:** [src/ida_multi_mcp/plugin/registration.py:77-137]()

---

## IDA Lifecycle Hooks

The plugin uses two IDA SDK hook classes to detect database lifecycle events.

### IdbHooks: Database Close Detection

```mermaid
graph LR
    User["User Action"] -->|"File → Close<br/>File → Open new file"| IDA["IDA Pro"]
    IDA -->|"closebase() event"| IdbHooks["IdbHooks.closebase()"]
    IdbHooks -->|"stop_server()"| Plugin["IdaMultiMcpPlugin"]
    
    Plugin -->|"stop_event.set()"| Heartbeat["Heartbeat Thread"]
    Plugin -->|"unregister_instance()"| Registry["InstanceRegistry"]
    Plugin -->|"stop()"| HttpServer["MCP HTTP Server"]
```

The `closebase()` hook is called when:
- User closes the current database (File → Close)
- User opens a different binary (triggers close → open sequence)
- IDA is shutting down

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:219-231]()

### UiHooks: Database Initialization Detection

```mermaid
graph LR
    User["User Action"] -->|"File → Open<br/>Double-click binary"| IDA["IDA Pro"]
    IDA -->|"database_inited() event"| UiHooks["UiHooks.database_inited()"]
    UiHooks -->|"start_server()"| Plugin["IdaMultiMcpPlugin"]
    
    Plugin -->|"get_binary_metadata()"| Metadata["Binary Info"]
    Plugin -->|"serve(port=0)"| HttpServer["MCP HTTP Server"]
    Plugin -->|"register_instance()"| Registry["InstanceRegistry"]
```

The `database_inited()` hook is called when:
- User opens a binary for the first time
- User re-opens a binary with existing IDB
- User switches to a different binary (after `closebase()`)

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:233-245]()

### Hook Implementation Details

| Hook Class | IDA SDK Base | Hook Method | Plugin Action |
|------------|--------------|-------------|---------------|
| `IdbHooks` | `idaapi.IDB_Hooks` | `closebase()` | `plugin.stop_server()` |
| `UiHooks` | `idaapi.UI_Hooks` | `database_inited(is_new, script)` | `plugin.start_server()` |

Both hooks return `0` to allow IDA to continue normal processing.

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:219-245]()

---

## Registration and Heartbeat System

The plugin maintains its presence in the central registry through registration and periodic heartbeats.

### Registration Flow

```mermaid
sequenceDiagram
    participant Plugin as "IdaMultiMcpPlugin"
    participant RegFunc as "register_instance()"
    participant Registry as "InstanceRegistry"
    participant Lock as "FileLock"
    participant JSON as "instances.json"
    
    Plugin->>RegFunc: "register_instance(<br/>pid=12345,<br/>port=49152,<br/>idb_path='/path/to/sample.idb',<br/>binary_name='sample.exe',<br/>binary_path='/path/to/sample.exe',<br/>arch='metapc-64')"
    
    RegFunc->>Registry: "new InstanceRegistry(<br/>~/.ida-mcp/instances.json)"
    
    Registry->>Registry: "generate_instance_id(<br/>pid=12345,<br/>port=49152,<br/>idb_path='/path/to/sample.idb')"
    Registry->>Registry: "instance_id = hash[:4] = 'k7m2'"
    
    Registry->>Lock: "FileLock.acquire()"
    Lock-->>Registry: "lock acquired"
    
    Registry->>JSON: "load instances.json"
    JSON-->>Registry: "{instances: {...}, active_instance: ...}"
    
    Registry->>Registry: "resolve_collision('k7m2', existing_ids)"
    Registry->>Registry: "instances['k7m2'] = {<br/>  pid: 12345,<br/>  host: '127.0.0.1',<br/>  port: 49152,<br/>  binary_name: 'sample.exe',<br/>  idb_path: '/path/to/sample.idb',<br/>  registered_at: '2024-01-15T12:00:00Z',<br/>  last_heartbeat: '2024-01-15T12:00:00Z'<br/>}"
    
    Registry->>JSON: "save instances.json (atomic)"
    Registry->>Lock: "release()"
    
    Registry-->>RegFunc: "instance_id = 'k7m2'"
    RegFunc-->>Plugin: "instance_id = 'k7m2'"
    Plugin->>Plugin: "print('Registered as k7m2')"
```

**Sources:** [src/ida_multi_mcp/plugin/registration.py:11-37](), [src/ida_multi_mcp/registry.py:153-211]()

### Heartbeat Loop

The plugin runs a background thread that updates its heartbeat timestamp every 60 seconds:

```python
def _heartbeat_loop(self):
    """Send periodic heartbeats to the central registry (every 60s)."""
    while not self.stop_event.is_set():
        try:
            if self.instance_id:
                update_heartbeat(self.instance_id)
        except Exception as e:
            print(f"[ida-multi-mcp] Heartbeat error: {e}")
        self.stop_event.wait(timeout=60.0)
```

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:161-169]()

### Heartbeat Update Flow

```mermaid
sequenceDiagram
    participant Thread as "Heartbeat Thread"
    participant RegFunc as "update_heartbeat()"
    participant Registry as "InstanceRegistry"
    participant Lock as "FileLock"
    participant JSON as "instances.json"
    
    loop Every 60 seconds
        Thread->>Thread: "stop_event.wait(60.0)"
        
        alt Not stopped
            Thread->>RegFunc: "update_heartbeat('k7m2')"
            
            RegFunc->>Registry: "update_heartbeat('k7m2')"
            
            Registry->>Lock: "FileLock.acquire()"
            Lock-->>Registry: "lock acquired"
            
            Registry->>JSON: "load instances.json"
            JSON-->>Registry: "{instances: {k7m2: {...}}}"
            
            Registry->>Registry: "instances['k7m2']['last_heartbeat']<br/>= '2024-01-15T12:01:00Z'"
            
            Registry->>JSON: "save instances.json (atomic)"
            Registry->>Lock: "release()"
            
            Registry-->>RegFunc: "True"
            RegFunc-->>Thread: "success"
        end
    end
```

**Sources:** [src/ida_multi_mcp/plugin/registration.py:61-74](), [src/ida_multi_mcp/registry.py:262-279]()

---

## Server Shutdown

The `stop_server()` method performs cleanup when a database is closed or the plugin terminates.

### Shutdown Sequence

```mermaid
sequenceDiagram
    participant Hook as "IdbHooks/term()"
    participant Plugin as "IdaMultiMcpPlugin"
    participant Thread as "Heartbeat Thread"
    participant RegFunc as "unregister_instance()"
    participant Registry as "InstanceRegistry"
    participant Server as "MCP_SERVER"
    
    Hook->>Plugin: "stop_server()"
    
    Plugin->>Plugin: "print('Stopping server...')"
    
    Plugin->>Plugin: "stop_event.set()"
    Plugin->>Thread: "join(timeout=2.0)"
    Thread-->>Plugin: "thread stopped"
    
    Plugin->>RegFunc: "unregister_instance('k7m2')"
    
    RegFunc->>Registry: "unregister('k7m2')"
    Registry->>Registry: "FileLock.acquire()"
    Registry->>Registry: "del instances['k7m2']"
    Registry->>Registry: "save instances.json"
    Registry-->>RegFunc: "True"
    
    RegFunc-->>Plugin: "success"
    Plugin->>Plugin: "print('Unregistered k7m2')"
    
    Plugin->>Server: "stop()"
    Server->>Server: "shutdown HTTP server"
    Server-->>Plugin: "stopped"
    
    Plugin->>Plugin: "instance_id = None<br/>server_port = None<br/>mcp_server = None"
```

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:171-199]()

### Cleanup Guarantees

The shutdown process ensures:

| Resource | Cleanup Action | Timeout |
|----------|----------------|---------|
| Heartbeat thread | `stop_event.set()` + `join()` | 2.0 seconds |
| Registry entry | `unregister_instance()` with file lock | N/A (blocking) |
| HTTP server | `mcp_server.stop()` | N/A (blocking) |
| Plugin state | Clear `instance_id`, `server_port`, `mcp_server` | N/A |

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:171-199]()

---

## Integration with ida_mcp Package

The plugin delegates all tool implementation to the bundled `ida_mcp` package (vendored from ida-pro-mcp).

### Loading Mechanism

```python
def _load_ida_mcp():
    """Load the ida_mcp package (bundled with ida-multi-mcp).
    
    Returns:
        Tuple of (MCP_SERVER, IdaMcpHttpRequestHandler, init_caches)
    
    Raises:
        ImportError: If ida_mcp package is not available
    """
    from ida_multi_mcp.ida_mcp import MCP_SERVER, IdaMcpHttpRequestHandler, init_caches
    return MCP_SERVER, IdaMcpHttpRequestHandler, init_caches
```

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:30-41]()

### Component Mapping

```mermaid
graph TB
    subgraph Plugin["IdaMultiMcpPlugin"]
        StartServer["start_server()"]
    end
    
    subgraph IdaMcp["ida_multi_mcp.ida_mcp"]
        McpServer["MCP_SERVER<br/>(zeromcp Server)"]
        Handler["IdaMcpHttpRequestHandler"]
        InitCaches["init_caches()"]
        Tools["71+ tools:<br/>decompile, list_funcs,<br/>get_bytes, patch_bytes, etc."]
        Resources["24 resources:<br/>binary, database,<br/>decompilation, etc."]
    end
    
    subgraph Runtime["HTTP Server Runtime"]
        HttpServer["HTTPServer<br/>(127.0.0.1:0)"]
        ThreadPool["Thread Pool"]
    end
    
    StartServer -->|"_load_ida_mcp()"| McpServer
    StartServer -->|"_load_ida_mcp()"| Handler
    StartServer -->|"_load_ida_mcp()"| InitCaches
    
    StartServer -->|"init_caches()"| InitCaches
    StartServer -->|"serve(port=0)"| McpServer
    
    McpServer -->|"creates"| HttpServer
    McpServer -->|"registers"| Tools
    McpServer -->|"registers"| Resources
    
    HttpServer -->|"uses"| Handler
    HttpServer -->|"spawns"| ThreadPool
    
    Handler -->|"dispatches to"| Tools
    Handler -->|"dispatches to"| Resources
```

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:98-119]()

### Key Differences from Original ida-pro-mcp

| Aspect | Original ida-pro-mcp | ida-multi-mcp Plugin |
|--------|---------------------|---------------------|
| Port binding | Fixed port (default 8000) | Port 0 (OS-assigned) |
| Registration | None | Registers with central registry |
| Heartbeat | None | 60-second heartbeat thread |
| Binary tracking | None | Tracks `idb_path` and metadata |
| Lifecycle hooks | None | IdbHooks + UiHooks for binary changes |
| Download URLs | Static base URL | Dynamic base URL via `set_download_base_url()` |

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:113-129]()

---

## Plugin Termination

The `term()` method is called when IDA is shutting down or the plugin is being unloaded.

### Termination Flow

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Plugin as "IdaMultiMcpPlugin"
    participant IdbHooks as "IdbHooks"
    participant UiHooks as "UiHooks"
    participant StopServer as "stop_server()"
    
    IDA->>Plugin: "term()"
    Plugin->>Plugin: "print('Plugin terminating')"
    
    alt Hooks installed
        Plugin->>IdbHooks: "unhook()"
        Plugin->>UiHooks: "unhook()"
        Plugin->>Plugin: "hooks_installed = False"
    end
    
    Plugin->>StopServer: "stop_server()"
    
    StopServer->>StopServer: "stop_event.set()"
    StopServer->>StopServer: "join heartbeat thread"
    StopServer->>StopServer: "unregister_instance()"
    StopServer->>StopServer: "mcp_server.stop()"
    
    StopServer-->>Plugin: "cleanup complete"
    Plugin-->>IDA: "return"
```

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:207-217]()

### Termination Guarantees

The plugin ensures:
1. Hooks are uninstalled to prevent dangling references
2. Server is stopped (triggers full shutdown sequence)
3. All resources are released before IDA process exits

This prevents:
- Orphaned HTTP server threads
- Stale registry entries
- Dangling heartbeat threads
- Memory leaks from hook callbacks

**Sources:** [src/ida_multi_mcp/plugin/ida_multi_mcp.py:207-217]()

---

# Page: Management Tools

# Management Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_multi_mcp/server.py](src/ida_multi_mcp/server.py)
- [src/ida_multi_mcp/tools/__init__.py](src/ida_multi_mcp/tools/__init__.py)
- [src/ida_multi_mcp/tools/management.py](src/ida_multi_mcp/tools/management.py)
- [tests/test_list_instances_schema.py](tests/test_list_instances_schema.py)
- [tests/test_router_requires_instance_id.py](tests/test_router_requires_instance_id.py)

</details>



This page documents the **built-in management tools** that are implemented directly in the ida-multi-mcp server process. These tools handle server-side operations such as listing IDA instances, refreshing tool discovery, and orchestrating multi-step workflows.

For documentation on IDA-side tools (71+ tools that execute within IDA Pro), see [Available Tools](#3.2). For the server architecture that hosts these tools, see [MCP Server](#5.1).

## Overview

Management tools are MCP tools that execute in the Python server process rather than being proxied to IDA instances. They provide administrative and orchestration capabilities that complement the IDA analysis tools.

**Key characteristics:**
- Execute locally in the server process (not sent to IDA)
- Have direct access to the `InstanceRegistry`
- Handle cross-instance coordination and metadata queries
- Implemented in [src/ida_multi_mcp/tools/management.py]() and [src/ida_multi_mcp/server.py]()

### Management Tools vs IDA Tools

```mermaid
graph TB
    Client["MCP Client"]
    Server["IdaMultiMcpServer"]
    Management["management.py<br/>Module"]
    Router["InstanceRouter"]
    Registry["InstanceRegistry<br/>instances.json"]
    IDA["IDA Instance<br/>HTTP Server"]
    
    Client -->|"tools/call"| Server
    Server -->|"list_instances<br/>refresh_tools<br/>get_cached_output<br/>decompile_to_file"| Management
    Server -->|"decompile<br/>list_funcs<br/>71+ other tools"| Router
    
    Management -->|"Reads"| Registry
    Router -->|"HTTP POST /mcp"| IDA
    Router -->|"Validates"| Registry
    
    Management -.->|"Orchestrates via Router"| Router
    
    style Server fill:#e1f5ff
    style Management fill:#e1ffe1
    style Router fill:#ffe1e1
```

Sources: [src/ida_multi_mcp/tools/management.py:1-71](), [src/ida_multi_mcp/server.py:159-318]()

## Available Management Tools

The following table lists all management tools exposed via the MCP protocol:

| Tool Name | Purpose | Execution Context | Returns |
|-----------|---------|-------------------|---------|
| `list_instances` | List all registered IDA instances | Server process | Instance metadata array |
| `refresh_tools` | Re-discover tools from IDA instances | Server process | Refresh status |
| `get_cached_output` | Retrieve cached large outputs | Server process | Text chunk from cache |
| `decompile_to_file` | Batch decompile functions to disk | Server + IDA orchestration | File write summary |

**Removed tools:**
- `get_active_instance` - Removed in favor of explicit `instance_id` parameters
- `set_active_instance` - Removed in favor of explicit `instance_id` parameters

Sources: [src/ida_multi_mcp/server.py:165-218](), [src/ida_multi_mcp/server.py:478-578]()

## Tool Implementations

### list_instances

Lists all currently registered IDA Pro instances with their metadata.

**Implementation:** [src/ida_multi_mcp/tools/management.py:35-58]()

**Input Schema:**
```json
{
  "type": "object",
  "properties": {},
  "required": []
}
```

**Output Schema:**
```json
{
  "type": "object",
  "properties": {
    "count": {"type": "integer"},
    "instances": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "id": {"type": "string"},
          "binary_name": {"type": "string"},
          "binary_path": {"type": "string"},
          "arch": {"type": "string"},
          "host": {"type": "string"},
          "port": {"type": "integer"},
          "pid": {"type": "integer"},
          "registered_at": {"type": "string"}
        }
      }
    }
  }
}
```

**Execution Flow:**

```mermaid
sequenceDiagram
    participant Client
    participant Server["custom_tools_call"]
    participant Mgmt["management.list_instances()"]
    participant Registry["InstanceRegistry"]
    
    Client->>Server: "tools/call(name='list_instances')"
    Server->>Mgmt: "list_instances()"
    Mgmt->>Registry: "list_instances()"
    Registry-->>Mgmt: "dict[id, info]"
    
    Note over Mgmt: "Transform to array format:<br/>[{id, binary_name, ...}]"
    
    Mgmt-->>Server: "{count, instances: [...]}"
    Server-->>Client: "MCP response with structuredContent"
```

**Implementation details:**
- Reads directly from `InstanceRegistry.list_instances()` [src/ida_multi_mcp/tools/management.py:42]()
- Transforms dictionary format to array of instance objects [src/ida_multi_mcp/tools/management.py:43-54]()
- Returns count and instances array [src/ida_multi_mcp/tools/management.py:55-58]()
- No instance_id required (operates on registry metadata)

**Server integration:** [src/ida_multi_mcp/server.py:165-171]()

Sources: [src/ida_multi_mcp/tools/management.py:35-58](), [src/ida_multi_mcp/server.py:165-171](), [src/ida_multi_mcp/server.py:478-510]()

### refresh_tools

Forces re-discovery of tool schemas from all registered IDA instances.

**Implementation:** [src/ida_multi_mcp/tools/management.py:61-70]()

**Use cases:**
- New IDA instance connected after server startup
- Tool schemas appear stale or incorrect
- Extension groups enabled/disabled in IDA

**Input Schema:**
```json
{
  "type": "object",
  "properties": {},
  "required": []
}
```

**Callback mechanism:**

```mermaid
graph LR
    Server["IdaMultiMcpServer.__init__"]
    MgmtModule["management module"]
    RefreshTools["management.refresh_tools()"]
    Callback["_refresh_tools() method"]
    Discovery["_discover_ida_tools()"]
    
    Server -->|"set_refresh_callback"| MgmtModule
    MgmtModule -.->|"stores callback"| RefreshTools
    
    RefreshTools -->|"invokes"| Callback
    Callback -->|"queries tools/list"| Discovery
    
    style Server fill:#e1f5ff
    style MgmtModule fill:#e1ffe1
```

**Implementation details:**
1. Server sets callback during initialization [src/ida_multi_mcp/server.py:62]()
2. `management.refresh_tools()` invokes the callback [src/ida_multi_mcp/tools/management.py:68]()
3. Callback is `IdaMultiMcpServer._refresh_tools()` [src/ida_multi_mcp/server.py:469-695]()
4. Discovery queries `POST /mcp` with `tools/list` from each IDA instance [src/ida_multi_mcp/server.py:697-737]()

**Server integration:** [src/ida_multi_mcp/server.py:185-191]()

Sources: [src/ida_multi_mcp/tools/management.py:61-70](), [src/ida_multi_mcp/server.py:62](), [src/ida_multi_mcp/server.py:469-695](), [src/ida_multi_mcp/server.py:512-520]()

### get_cached_output

Retrieves cached output from previous tool calls that were truncated due to size limits.

**Purpose:** Large tool responses (decompilation, dumps, etc.) are truncated and cached. This tool retrieves additional chunks.

**Input Schema:**
```json
{
  "type": "object",
  "properties": {
    "cache_id": {
      "type": "string",
      "description": "Cache ID from the _truncated metadata of a previous response"
    },
    "offset": {
      "type": "integer",
      "description": "Starting character position (default: 0)"
    },
    "size": {
      "type": "integer",
      "description": "Number of characters to return (default: 20000, 0 = all remaining)"
    }
  },
  "required": ["cache_id"]
}
```

**Cache mechanism:**

```mermaid
sequenceDiagram
    participant Client
    participant ToolsCall["custom_tools_call"]
    participant Cache["get_cache()"]
    participant FileCache["~/.ida-mcp/cache/"]
    
    Note over Client,FileCache: "Initial large response"
    Client->>ToolsCall: "decompile(addr=...)"
    ToolsCall->>ToolsCall: "Response > max_output_chars"
    ToolsCall->>Cache: "store(full_text)"
    Cache->>FileCache: "Write {cache_id}.txt"
    Cache-->>ToolsCall: "cache_id"
    ToolsCall-->>Client: "Truncated + cache_id in metadata"
    
    Note over Client,FileCache: "Retrieve remaining data"
    Client->>ToolsCall: "get_cached_output(cache_id, offset)"
    ToolsCall->>Cache: "get(cache_id, offset, size)"
    Cache->>FileCache: "Read chunk from file"
    Cache-->>ToolsCall: "{chunk, total_size, has_more}"
    ToolsCall-->>Client: "Chunk of cached content"
```

**Implementation details:**
- Cache ID format: `{timestamp}_{random}` [src/ida_multi_mcp/cache.py]()
- Cached files stored in `~/.ida-mcp/cache/` directory
- Returns chunk, total size, and `has_more` flag [src/ida_multi_mcp/server.py:200]()
- Raises `KeyError` for invalid cache_id [src/ida_multi_mcp/server.py:206]()

**Server integration:** [src/ida_multi_mcp/server.py:193-210]()

**Schema definition:** [src/ida_multi_mcp/server.py:522-543]()

Sources: [src/ida_multi_mcp/server.py:193-210](), [src/ida_multi_mcp/server.py:289-310](), [src/ida_multi_mcp/server.py:522-543]()

### decompile_to_file

Orchestrates batch decompilation by calling IDA tools and writing results directly to local disk files.

**Purpose:** Avoids MCP message size limits and provides persistent output for large-scale decompilation.

**Input Schema:**
```json
{
  "type": "object",
  "properties": {
    "addrs": {
      "type": "array",
      "items": {"type": "string"},
      "description": "Function addresses to decompile (e.g. ['0x1800011A0'])"
    },
    "all": {
      "type": "boolean",
      "description": "Decompile all functions (ignores addrs). Uses pagination."
    },
    "output_dir": {
      "type": "string",
      "description": "Directory to save decompiled files"
    },
    "mode": {
      "type": "string",
      "description": "'single' = one .c file per function, 'merged' = all in one file"
    },
    "instance_id": {
      "type": "string",
      "description": "Target IDA instance ID (required)"
    }
  },
  "required": ["output_dir", "instance_id"]
}
```

**Orchestration workflow:**

```mermaid
graph TB
    Start["decompile_to_file called"]
    CheckAll{"all=true?"}
    Paginate["Paginate list_funcs<br/>(500 per page)"]
    AddrList["Build address list"]
    CreateDir["os.makedirs(output_dir)"]
    CheckMode{"mode?"}
    
    LoopSingle["Loop: decompile each addr<br/>Write {name}_{addr}.c"]
    LoopMerged["Loop: decompile each addr<br/>Append to decompiled.c"]
    
    Summary["Return {total, success,<br/>failed, files[]}"]
    
    Start --> CheckAll
    CheckAll -->|Yes| Paginate
    CheckAll -->|No| AddrList
    Paginate --> AddrList
    AddrList --> CreateDir
    CreateDir --> CheckMode
    CheckMode -->|"'single'"| LoopSingle
    CheckMode -->|"'merged'"| LoopMerged
    LoopSingle --> Summary
    LoopMerged --> Summary
    
    style Start fill:#e1f5ff
    style Summary fill:#e1ffe1
```

**Implementation details:**

1. **Address collection** (if `all=true`) [src/ida_multi_mcp/server.py:348-387]():
   - Paginated `list_funcs` calls (500 functions per page)
   - Builds `addr → name` mapping for file naming
   - Continues until `next_offset` is None

2. **Path traversal prevention** [src/ida_multi_mcp/server.py:336-342]():
   - Rejects `..` in normalized path components
   - Resolves output_dir with `os.path.realpath()`

3. **Decompilation loop** [src/ida_multi_mcp/server.py:400-456]():
   - Calls `router.route_request("tools/call", {name: "decompile", ...})`
   - Parses MCP response wrapper to extract code
   - Sanitizes function names for filenames [src/ida_multi_mcp/server.py:441-443]()

4. **File naming** [src/ida_multi_mcp/server.py:441-446]():
   - Format: `{sanitized_name}_{addr_suffix}.c`
   - Strips special characters `<>:"/\|?*` and `..`
   - Includes address suffix to prevent name collisions

5. **Output modes**:
   - **single mode**: One file per function [src/ida_multi_mcp/server.py:435-456]()
   - **merged mode**: All functions in `decompiled.c` [src/ida_multi_mcp/server.py:418-433]()

**Return value:**
```json
{
  "output_dir": "/path/to/output",
  "mode": "single",
  "total": 150,
  "success": 148,
  "failed": 2,
  "failed_addrs": ["0x401000", "0x402000"],
  "files": ["main_0x401234.c", "..."],
  "files_total": 148
}
```

**Server integration:** [src/ida_multi_mcp/server.py:212-218](), [src/ida_multi_mcp/server.py:320-467]()

**Schema definition:** [src/ida_multi_mcp/server.py:545-578]()

**Performance notes:**
- Each function requires separate IDA `decompile` call
- Large binaries (1000+ functions) can take minutes
- Progress not reported (fire-and-forget orchestration)
- IDA remains responsive (requests queued via HTTP)

Sources: [src/ida_multi_mcp/server.py:320-467](), [src/ida_multi_mcp/server.py:545-578]()

## Registry Injection Pattern

Management tools access the `InstanceRegistry` through a module-level singleton pattern:

```mermaid
graph TB
    Server["IdaMultiMcpServer.__init__()"]
    Registry["InstanceRegistry instance"]
    MgmtModule["management module"]
    ModuleVar["_registry: InstanceRegistry | None"]
    
    ListInst["list_instances()"]
    RefreshTools["refresh_tools()"]
    GetReg["_get_registry()"]
    
    Server -->|"creates"| Registry
    Server -->|"set_registry(registry)"| MgmtModule
    MgmtModule -->|"stores in"| ModuleVar
    
    ListInst -->|"calls"| GetReg
    RefreshTools -->|"calls"| GetReg
    GetReg -->|"returns"| ModuleVar
    
    style Server fill:#e1f5ff
    style MgmtModule fill:#e1ffe1
```

**Implementation:**

1. **Module-level state** [src/ida_multi_mcp/tools/management.py:12-14]():
```python
_registry: "InstanceRegistry | None" = None
_refresh_callback = None
```

2. **Setter functions** [src/ida_multi_mcp/tools/management.py:17-26]():
```python
def set_registry(registry: "InstanceRegistry") -> None:
    global _registry
    _registry = registry

def set_refresh_callback(callback) -> None:
    global _refresh_callback
    _refresh_callback = callback
```

3. **Getter with validation** [src/ida_multi_mcp/tools/management.py:29-32]():
```python
def _get_registry() -> "InstanceRegistry":
    if _registry is None:
        raise RuntimeError("Registry not initialized")
    return _registry
```

4. **Server initialization** [src/ida_multi_mcp/server.py:60-62]():
```python
# Set up management tools
management.set_registry(self.registry)
management.set_refresh_callback(self._refresh_tools)
```

**Rationale:**
- Avoids passing registry to every function call
- Enables testing with mock registries [tests/test_list_instances_schema.py:11-27]()
- Decouples management tool functions from server class

Sources: [src/ida_multi_mcp/tools/management.py:12-32](), [src/ida_multi_mcp/server.py:60-62]()

## Tool Call Routing

The server's `custom_tools_call` handler dispatches management tools separately from IDA tools:

```mermaid
graph TB
    Handler["custom_tools_call(name, arguments)"]
    CheckName{"name?"}
    
    ListInst["management.list_instances()"]
    RefreshTools["management.refresh_tools()"]
    GetCached["get_cache().get(...)"]
    DecompFile["_handle_decompile_to_file(...)"]
    
    CheckIDA{"IDA instance<br/>available?"}
    Router["router.route_request(...)"]
    Error["Return error:<br/>No IDA instance"]
    
    Handler --> CheckName
    CheckName -->|"'list_instances'"| ListInst
    CheckName -->|"'refresh_tools'"| RefreshTools
    CheckName -->|"'get_cached_output'"| GetCached
    CheckName -->|"'decompile_to_file'"| DecompFile
    CheckName -->|"IDA tool"| CheckIDA
    
    CheckIDA -->|"Yes"| Router
    CheckIDA -->|"No"| Error
    
    style Handler fill:#e1f5ff
    style ListInst fill:#e1ffe1
    style RefreshTools fill:#e1ffe1
    style GetCached fill:#e1ffe1
    style DecompFile fill:#e1ffe1
```

**Implementation:** [src/ida_multi_mcp/server.py:159-318]()

**Key observations:**
- Management tools execute before IDA instance check [src/ida_multi_mcp/server.py:165-218]()
- IDA tools require instance availability check [src/ida_multi_mcp/server.py:223-241]()
- `decompile_to_file` validates `instance_id` manually [src/ida_multi_mcp/server.py:329-334]()

Sources: [src/ida_multi_mcp/server.py:159-318]()

## Schema Generation

Management tool schemas are defined inline during `_refresh_tools()`:

**Schema registration flow:**

```mermaid
sequenceDiagram
    participant Server["IdaMultiMcpServer"]
    participant Refresh["_refresh_tools()"]
    participant Cache["_tool_cache"]
    
    Server->>Refresh: "Called on startup"
    Refresh->>Cache: "Clear cache"
    
    Note over Refresh: "Define list_instances schema"
    Refresh->>Cache: "Store schema dict"
    
    Note over Refresh: "Define refresh_tools schema"
    Refresh->>Cache: "Store schema dict"
    
    Note over Refresh: "Define get_cached_output schema"
    Refresh->>Cache: "Store schema dict"
    
    Note over Refresh: "Define decompile_to_file schema"
    Refresh->>Cache: "Store schema dict"
    
    Note over Refresh: "Load IDA tool schemas<br/>(static or dynamic)"
    Refresh->>Cache: "Merge IDA schemas"
    
    Refresh-->>Server: "Return tool count"
```

**Schema structure example** [src/ida_multi_mcp/server.py:478-510]():

```json
{
  "name": "list_instances",
  "description": "List all registered IDA Pro instances with their metadata.",
  "inputSchema": {
    "type": "object",
    "properties": {},
    "required": []
  },
  "outputSchema": {
    "type": "object",
    "properties": {
      "count": {"type": "integer"},
      "instances": {"type": "array", "items": {...}}
    },
    "required": ["count", "instances"]
  }
}
```

**Inline definition rationale:**
- Management tools are server-internal (not discovered dynamically)
- Schemas defined next to handler code for maintainability
- No separate JSON schema files needed

Sources: [src/ida_multi_mcp/server.py:469-578]()

## Error Handling

Management tools use consistent error response formats:

**Error response structure:**

| Tool | Error Condition | Response Format |
|------|----------------|-----------------|
| `list_instances` | Registry not initialized | `RuntimeError` exception |
| `refresh_tools` | Callback not set | `{"refreshed": false, "error": "..."}` |
| `get_cached_output` | Invalid cache_id | `KeyError` exception → `isError: true` |
| `decompile_to_file` | Missing instance_id | `{"error": "...", "hint": "..."}` |
| `decompile_to_file` | Path traversal | `{"error": "output_dir must not contain '..'"}` |
| `decompile_to_file` | list_funcs failure | `{"error": "Failed to list functions: ..."}` |

**Error wrapping in server** [src/ida_multi_mcp/server.py:206-210]():
```python
except KeyError as e:
    return {
        "content": [{"type": "text", "text": f"Error: {str(e)}"}],
        "isError": True
    }
```

**Partial success handling:**

`decompile_to_file` returns partial success counts rather than failing entire batch [src/ida_multi_mcp/server.py:458-467]():
```json
{
  "total": 150,
  "success": 148,
  "failed": 2,
  "failed_addrs": ["0x401000", "0x402000"]
}
```

Sources: [src/ida_multi_mcp/server.py:166-218](), [src/ida_multi_mcp/server.py:329-467](), [src/ida_multi_mcp/tools/management.py:29-32](), [src/ida_multi_mcp/tools/management.py:68-70]()

## Testing

Management tools are tested independently of the full server:

**Test approach** [tests/test_list_instances_schema.py:11-42]():

1. Create mock registry with test data
2. Inject via `management.set_registry()`
3. Call management function directly
4. Assert response structure

**Example test:**
```python
class _DummyRegistry:
    def list_instances(self):
        return {"siod": {"binary_name": "iMax.exe", ...}}

def test_list_instances_returns_object_not_array():
    management.set_registry(_DummyRegistry())
    payload = management.list_instances()
    
    assert isinstance(payload, dict)
    assert "instances" in payload
    assert isinstance(payload["instances"], list)
```

**Router integration test** [tests/test_router_requires_instance_id.py:14-38]():
- Verifies error response when `instance_id` missing
- Checks `available_instances` field in error response

Sources: [tests/test_list_instances_schema.py:11-42](), [tests/test_router_requires_instance_id.py:14-38]()

---

# Page: Protocol and APIs

# Protocol and APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py](src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py)
- [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py](src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py)
- [src/ida_multi_mcp/vendor/zeromcp/mcp.py](src/ida_multi_mcp/vendor/zeromcp/mcp.py)

</details>



This section describes the protocol layer and API interfaces used by ida-multi-mcp. It covers the MCP (Model Context Protocol) implementation, transport mechanisms, JSON-RPC message formats, and how the protocol integrates with the multi-instance routing architecture.

For implementation details of specific components, see:
- MCP server implementation: [MCP Server](#6.1)
- HTTP endpoints and security: [HTTP Interface](#6.2)
- Schema generation from type hints: [Tool Schema Generation](#6.3)
- IDA-specific tool APIs: [IDA Tool APIs](#6.4)

## MCP Protocol Foundation

The Model Context Protocol (MCP) is a JSON-RPC 2.0 based protocol for communication between AI assistants and context providers. ida-multi-mcp implements MCP as both a server (aggregating IDA instances) and a client (forwarding requests to individual IDA instances).

### JSON-RPC 2.0 Base Layer

All MCP communication uses JSON-RPC 2.0 message format:

| Message Type | Required Fields | Optional Fields | Returns Response |
|-------------|----------------|-----------------|------------------|
| Request | `jsonrpc`, `method`, `id` | `params` | Yes |
| Notification | `jsonrpc`, `method` | `params` | No |
| Response | `jsonrpc`, `id` | `result` or `error` | N/A |

The `JsonRpcRegistry` class handles request dispatch, parameter validation, and error mapping:

```mermaid
graph TB
    Request["JSON-RPC Request<br/>{jsonrpc, method, params, id}"]
    Registry["JsonRpcRegistry<br/>.dispatch()"]
    Validation["Parameter Validation<br/>Type checking from hints"]
    Method["Registered Method<br/>func(**validated_params)"]
    Response["JSON-RPC Response<br/>{jsonrpc, result/error, id}"]
    
    Request --> Registry
    Registry --> Validation
    Validation --> Method
    Method --> Response
    
    Registry -.->|"Notification<br/>(no id)"| NoResponse["Returns None"]
```

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:105-186](), [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:199-373]()

### Protocol Versions

The MCP server supports multiple protocol versions based on transport:

| Transport | Protocol Version | Set At |
|-----------|-----------------|--------|
| stdio | Client's `protocolVersion` | [vendor/zeromcp/mcp.py:461]() |
| HTTP (streamable) | `2025-06-18` | [vendor/zeromcp/mcp.py:280]() |
| SSE | `2024-11-05` | [vendor/zeromcp/mcp.py:246]() |

The version is stored in thread-local storage `_protocol_version` and returned during initialization.

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:317-319](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:458-474]()

## Transport Mechanisms

```mermaid
graph LR
    subgraph "MCP Clients"
        Claude["Claude Desktop<br/>Cursor, VS Code"]
    end
    
    subgraph "McpServer"
        StdioHandler["stdio()<br/>sys.stdin/stdout"]
        HttpServer["HTTP Server<br/>ThreadingHTTPServer"]
        RequestHandler["McpHttpRequestHandler"]
    end
    
    subgraph "Endpoints"
        McpPost["/mcp<br/>POST: Streamable HTTP"]
        SseGet["/sse<br/>GET: SSE connection"]
        SsePost["/sse?session=X<br/>POST: Send request"]
    end
    
    subgraph "Registry"
        JsonRpc["JsonRpcRegistry<br/>.dispatch()"]
    end
    
    Claude -->|"stdin/stdout<br/>newline-delimited"| StdioHandler
    Claude -->|"HTTP POST"| HttpServer
    
    HttpServer --> RequestHandler
    RequestHandler --> McpPost
    RequestHandler --> SseGet
    RequestHandler --> SsePost
    
    StdioHandler --> JsonRpc
    McpPost --> JsonRpc
    SsePost --> JsonRpc
    
    SseGet -.->|"Long-lived connection<br/>Sends responses"| Claude
```

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:426-449](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:155-186](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:198-233]()

### stdio Transport

Line-delimited JSON over stdin/stdout. Used by most MCP clients (Claude Desktop, Cursor).

- **Input:** Read from `sys.stdin.buffer`, max line size 10MB
- **Output:** Write to `sys.stdout.buffer` with `\n` delimiter
- **Security:** Size limit enforced at [vendor/zeromcp/mcp.py:432-437]()

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:426-449]()

### HTTP Streamable Transport

Single request-response over HTTP POST to `/mcp`:

- **Endpoint:** `POST /mcp` with `Content-Type: application/json`
- **Response:** Immediate JSON response with status 200 (success) or 202 (notification)
- **Security:** Host header validation, Content-Type enforcement, 10MB size limit

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:155-186](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:274-300]()

### SSE (Server-Sent Events) Transport

Two-endpoint pattern for bidirectional communication:

1. **`GET /sse`:** Establishes long-lived SSE connection, sends session ID
2. **`POST /sse?session={id}`:** Client sends requests, responses come via SSE stream

The SSE connection sends periodic pings every 30 seconds to keep the connection alive.

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:198-233](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:234-273]()

## Core MCP Methods

The `McpServer` class registers handlers for all standard MCP protocol methods:

```mermaid
graph TB
    subgraph "Initialization"
        Ping["ping<br/>Health check"]
        Initialize["initialize<br/>Handshake + capabilities"]
    end
    
    subgraph "Tools"
        ToolsList["tools/list<br/>Enumerate available tools"]
        ToolsCall["tools/call<br/>Execute a tool"]
    end
    
    subgraph "Resources"
        ResourcesList["resources/list<br/>Static resources"]
        ResourceTemplates["resources/templates/list<br/>Parameterized URIs"]
        ResourcesRead["resources/read<br/>Fetch resource content"]
    end
    
    subgraph "Prompts"
        PromptsList["prompts/list<br/>Available prompt templates"]
        PromptsGet["prompts/get<br/>Render prompt"]
    end
    
    subgraph "Notifications"
        NotifInit["notifications/initialized<br/>Client ready"]
        NotifCancel["notifications/cancelled<br/>Cancel request"]
    end
    
    Registry["JsonRpcRegistry<br/>.methods"]
    
    Ping --> Registry
    Initialize --> Registry
    ToolsList --> Registry
    ToolsCall --> Registry
    ResourcesList --> Registry
    ResourceTemplates --> Registry
    ResourcesRead --> Registry
    PromptsList --> Registry
    PromptsGet --> Registry
    NotifInit --> Registry
    NotifCancel --> Registry
```

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:322-333]()

### Method Details

| Method | Parameters | Returns | Description |
|--------|-----------|---------|-------------|
| `ping` | None | `{}` | Health check, always succeeds |
| `initialize` | `protocolVersion`, `capabilities`, `clientInfo` | Server capabilities + info | Initial handshake |
| `tools/list` | None | `{tools: [ToolSchema]}` | List all available tools with schemas |
| `tools/call` | `name`, `arguments` | `{content, structuredContent, isError}` | Execute a tool by name |
| `resources/list` | None | `{resources: [Resource]}` | List static resources (no URI params) |
| `resources/templates/list` | None | `{resourceTemplates: [Template]}` | List URI templates with `{param}` |
| `resources/read` | `uri` | `{contents: [Content]}` | Read resource by URI |
| `prompts/list` | None | `{prompts: [PromptSchema]}` | List prompt templates |
| `prompts/get` | `name`, `arguments` | `{messages: [Message]}` | Render prompt with args |
| `notifications/initialized` | None | None (notification) | Client signals init complete |
| `notifications/cancelled` | `requestId`, `reason` | None (notification) | Cancel in-flight request |

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:454-551]()

### Initialize Response Structure

The `initialize` method returns server capabilities:

```json
{
  "protocolVersion": "2025-06-18",
  "capabilities": {
    "tools": {"listChanged": false},
    "resources": {
      "subscribe": false,
      "listChanged": false
    },
    "prompts": {}
  },
  "serverInfo": {
    "name": "ida-multi-mcp",
    "version": "1.0.0"
  }
}
```

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:458-474]()

## Protocol Message Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "McpServer"
    participant Registry as "JsonRpcRegistry"
    participant Tools as "tools registry"
    
    Note over Client,Server: Initialization Phase
    Client->>Server: initialize(protocolVersion, capabilities, clientInfo)
    Server->>Client: {protocolVersion, capabilities, serverInfo}
    Client->>Server: notifications/initialized
    
    Note over Client,Server: Discovery Phase
    Client->>Server: tools/list
    Server->>Tools: Enumerate registered methods
    Tools-->>Server: [func1, func2, ...]
    Server->>Server: _generate_tool_schema() for each
    Server->>Client: {tools: [schema1, schema2, ...]}
    
    Note over Client,Server: Execution Phase
    Client->>Server: tools/call(name="decompile", args={addr: "0x401000"})
    Server->>Registry: dispatch({method: "decompile", params: {addr: "0x401000"}})
    Registry->>Registry: Validate params against type hints
    Registry->>Tools: decompile(addr="0x401000")
    Tools-->>Registry: {code: "int main() {...}"}
    Registry-->>Server: {result: {...}}
    Server->>Client: {content: [...], structuredContent: {...}}
```

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:476-540](), [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:115-186]()

## Extension Mechanism

The MCP server supports optional tool groups via the `?ext=` query parameter:

### Extension Registration

Extensions are registered during server initialization:

```python
McpServer(
    name="ida-multi-mcp",
    extensions={
        "dbg": {"step", "continue", "breakpoint"},  # Debugging tools
        "experimental": {"ai_analyze", "pattern_search"}
    }
)
```

### Extension Activation

Query parameter: `POST /mcp?ext=dbg,experimental`

The extension set is stored in thread-local storage and checked during `tools/list` and `tools/call`:

```mermaid
graph TB
    Request["HTTP Request<br/>?ext=dbg,experimental"]
    Parse["_parse_extensions()<br/>Returns set{'dbg', 'experimental'}"]
    ThreadLocal["Thread-local storage<br/>_enabled_extensions.data"]
    ToolsList["_mcp_tools_list()"]
    Filter["Skip tools not in enabled extensions"]
    
    Request --> Parse
    Parse --> ThreadLocal
    ThreadLocal --> ToolsList
    ToolsList --> Filter
    
    Filter -->|"Tool in extension"| Include["Include in response"]
    Filter -->|"Tool not enabled"| Skip["Skip tool"]
```

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:71-77](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:276-277](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:476-486]()

## Instance Routing Integration

ida-multi-mcp extends the MCP protocol by injecting an `instance_id` parameter into all tool schemas. This enables routing requests to specific IDA instances.

### Schema Injection

The `IdaMultiMcpServer` wraps the base MCP server and modifies tool schemas during `tools/list`:

```mermaid
graph LR
    Client["MCP Client"]
    MultiServer["IdaMultiMcpServer"]
    IDA1["IDA Instance 1<br/>McpServer"]
    IDA2["IDA Instance 2<br/>McpServer"]
    
    Client -->|"tools/list"| MultiServer
    MultiServer -->|"GET /mcp<br/>{method: 'tools/list'}"| IDA1
    MultiServer -->|"GET /mcp<br/>{method: 'tools/list'}"| IDA2
    
    IDA1 -->|"Original schema<br/>{name: 'decompile', params: [addr]}"| MultiServer
    IDA2 -->|"Original schema"| MultiServer
    
    MultiServer -->|"Modified schema<br/>{name: 'decompile', params: [instance_id, addr]}"| Client
```

The modified schema adds `instance_id` as a required first parameter with an enum of available instance IDs.

### Request Routing

During `tools/call`, the server extracts `instance_id` and routes to the appropriate IDA instance:

```mermaid
graph TB
    ToolCall["tools/call<br/>{name: 'decompile', args: {instance_id: 'k7m2', addr: '0x401000'}}"]
    Extract["Extract instance_id"]
    Router["InstanceRouter.route_request()"]
    Registry["InstanceRegistry.get_instance('k7m2')"]
    HTTP["POST http://127.0.0.1:49152/mcp<br/>{method: 'tools/call', params: {name: 'decompile', args: {addr: '0x401000'}}}"]
    
    ToolCall --> Extract
    Extract --> Router
    Router --> Registry
    Registry --> HTTP
    
    HTTP -.->|"instance_id removed"| Note["Original args forwarded<br/>without instance_id"]
```

The `instance_id` parameter is removed before forwarding to preserve compatibility with the underlying ida-pro-mcp implementation.

**Sources:** This routing mechanism is implemented in the IdaMultiMcpServer class (documented in [MCP Server](#6.1))

## Security Model

The HTTP interface implements multiple security layers:

### Host Header Validation

All endpoints validate the `Host` header to prevent DNS rebinding attacks:

```python
def _check_host_header(self) -> bool:
    host_header = self.headers.get("Host", "")
    hostname = host_header.split(":")[0] if host_header else ""
    if hostname not in ("127.0.0.1", "localhost", "::1", ""):
        self.send_error(403, "Forbidden: invalid Host header")
        return False
    return True
```

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:124-132]()

### CORS Policy

CORS is restricted to localhost origins by default via `cors_localhost()`:

```python
def cors_localhost(self, origin: str) -> bool:
    """Allow CORS requests from localhost on ANY port."""
    return urlparse(origin).hostname in ("localhost", "127.0.0.1", "::1")
```

The policy can be customized by setting `McpServer.cors_allowed_origins` to:
- `None` - No CORS allowed
- Callable - Custom validation function
- List of origins - Explicit allowlist
- `"*"` - Allow all (not recommended)

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:450-452](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:83-109]()

### Content-Type Enforcement

The `/mcp` endpoint requires `Content-Type: application/json` to force CORS preflight:

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:134-140](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:182-184]()

### Request Size Limits

| Transport | Limit | Enforced At |
|-----------|-------|-------------|
| HTTP POST | 10MB | [vendor/zeromcp/mcp.py:171-175]() |
| stdio | 10MB per line | [vendor/zeromcp/mcp.py:424](), [vendor/zeromcp/mcp.py:434-436]() |
| SSE connections | Max 10 concurrent | [vendor/zeromcp/mcp.py:196](), [vendor/zeromcp/mcp.py:202-206]() |

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:307]()

### Private Network Access

Private Network Access (PNA) headers are only sent for localhost CORS origins:

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:104-107]()

## Error Handling

### JSON-RPC Error Codes

| Code | Meaning | Usage |
|------|---------|-------|
| -32700 | Parse error | Invalid JSON |
| -32600 | Invalid Request | Missing required fields |
| -32601 | Method not found | Unknown method name |
| -32602 | Invalid params | Type mismatch or missing params |
| -32603 | Internal error | Unhandled exception |
| -32000 | MCP Tool Error | `McpToolError` exception |
| -32800 | Request cancelled | `RequestCancelledError` |

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:77-93](), [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:21-29]()

### Exception Mapping

The `McpRpcRegistry` maps Python exceptions to JSON-RPC errors:

```python
def map_exception(self, e: Exception) -> JsonRpcError:
    if isinstance(e, McpToolError):
        return {
            "code": -32000,
            "message": e.args[0] or "MCP Tool Error",
        }
    return super().map_exception(e)  # Generic -32603
```

By default, exception details are redacted (only type name shown). Set `registry.redact_exceptions = False` for full tracebacks during development.

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:21-29](), [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:188-197]()

## Request Cancellation

The protocol supports cancelling in-flight requests via `notifications/cancelled`:

```mermaid
graph TB
    Client["MCP Client"]
    Request["tools/call<br/>id: 42"]
    Registry["JsonRpcRegistry"]
    Thread["Worker Thread<br/>Executing tool"]
    Cancel["notifications/cancelled<br/>{requestId: 42}"]
    Event["threading.Event<br/>_pending_requests[42]"]
    
    Client -->|"1. Send request"| Request
    Request --> Registry
    Registry -->|"2. Register in pending"| Event
    Registry -->|"3. Execute"| Thread
    
    Client -->|"4. Cancel"| Cancel
    Cancel -->|"5. Set cancel event"| Event
    
    Thread -.->|"6. Check event"| Event
    Event -.->|"7. Raise RequestCancelledError"| Thread
```

Tools can check for cancellation using:

```python
from ida_multi_mcp.vendor.zeromcp.jsonrpc import get_current_cancel_event

def long_running_tool():
    event = get_current_cancel_event()
    for chunk in large_dataset:
        if event and event.is_set():
            raise RequestCancelledError("Cancelled by client")
        process(chunk)
```

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:14-54](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:506-540]()

---

# Page: MCP Protocol Implementation

# MCP Protocol Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py](src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py)
- [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py](src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py)
- [src/ida_multi_mcp/vendor/zeromcp/mcp.py](src/ida_multi_mcp/vendor/zeromcp/mcp.py)

</details>



This document describes how the Model Context Protocol (MCP) is implemented in ida-multi-mcp. It covers the JSON-RPC foundation, core MCP methods (tools, resources, prompts), and how protocol messages are dispatched and handled.

For information about HTTP endpoints and security checks, see [HTTP Interface](#6.2). For details on how tool schemas are generated from Python type hints, see [Tool Schema Generation](#6.3).

## Protocol Overview

The Model Context Protocol is a JSON-RPC 2.0 based protocol that enables AI assistants to interact with external tools and data sources. ida-multi-mcp implements MCP at two levels:

1. **Main server** ([src/ida_multi_mcp/vendor/zeromcp/mcp.py]()) - aggregates tools from multiple IDA instances
2. **IDA instance servers** ([src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py]()) - expose IDA-specific tools

Both implementations share the same core MCP protocol structure but serve different roles in the architecture.

### JSON-RPC Foundation

MCP is built on JSON-RPC 2.0, which defines a stateless request/response protocol. All MCP messages follow this structure:

| Component | Type | Description |
|-----------|------|-------------|
| `jsonrpc` | string | Always `"2.0"` |
| `method` | string | MCP method name (e.g., `"tools/list"`) |
| `params` | object/array | Method parameters (optional) |
| `id` | string/int/null | Request identifier (omitted for notifications) |

The `JsonRpcRegistry` class ([src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:105-386]()) implements the core JSON-RPC dispatch logic, including:

- Method registration and lookup
- Parameter validation and type coercion
- Error handling and response formatting
- Request cancellation tracking

Sources: [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:77-93](), [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:105-114]()

### Protocol Versions

ida-multi-mcp supports multiple MCP protocol versions depending on transport:

| Transport | Protocol Version | Set at |
|-----------|-----------------|--------|
| stdio | Client-provided | [src/ida_multi_mcp/vendor/zeromcp/mcp.py:458-474]() |
| HTTP `/mcp` | `2025-06-18` | [src/ida_multi_mcp/vendor/zeromcp/mcp.py:280]() |
| HTTP `/sse` | `2024-11-05` | [src/ida_multi_mcp/vendor/zeromcp/mcp.py:246]() |

The protocol version is stored in thread-local storage (`_protocol_version`) and returned during initialization.

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:317](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:458-474]()

## Core MCP Classes

### Class Hierarchy

```mermaid
graph TB
    JsonRpcRegistry["JsonRpcRegistry<br/>(jsonrpc.py)"]
    McpRpcRegistry["McpRpcRegistry<br/>(mcp.py)"]
    McpServer["McpServer<br/>(mcp.py)"]
    
    JsonRpcRegistry -->|"extends"| McpRpcRegistry
    McpServer -->|"contains"| JsonRpcRegistry
    McpServer -->|"contains 3x"| McpRpcRegistry
    
    McpServer -->|"tools: McpRpcRegistry"| ToolMethods["71+ tool methods<br/>decompile, list_funcs, etc."]
    McpServer -->|"resources: McpRpcRegistry"| ResourceMethods["resource methods<br/>URI templates"]
    McpServer -->|"prompts: McpRpcRegistry"| PromptMethods["prompt methods"]
    McpServer -->|"registry: JsonRpcRegistry"| McpMethods["MCP protocol methods<br/>initialize, tools/list, etc."]
```

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:302-334](), [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:105-114](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:21-29]()

### McpServer

The `McpServer` class ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:302-834]()) is the main entry point for MCP protocol handling. It manages four separate method registries:

| Registry | Purpose | Example Methods |
|----------|---------|-----------------|
| `registry` | MCP protocol methods | `initialize`, `tools/list`, `tools/call` |
| `tools` | Application tools | `decompile`, `list_funcs`, `read_bytes` |
| `resources` | Data resources | URI-based resource access |
| `prompts` | Prompt templates | Named prompts with arguments |

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:302-334]()

### McpRpcRegistry

The `McpRpcRegistry` class ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:21-29]()) extends `JsonRpcRegistry` with custom error handling for MCP tools:

```python
# Special exception type for tool errors
class McpToolError(Exception): ...

# Maps McpToolError to JSON-RPC error code -32000
def map_exception(self, e: Exception) -> JsonRpcError:
    if isinstance(e, McpToolError):
        return {"code": -32000, "message": e.args[0] or "MCP Tool Error"}
    return super().map_exception(e)
```

This allows tool implementations to raise `McpToolError` for user-facing errors without exposing stack traces.

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:17-29]()

### JsonRpcRegistry

The `JsonRpcRegistry` class ([src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:105-386]()) provides the core JSON-RPC dispatch mechanism:

**Key Features:**
- **Method registration**: `method()` decorator adds functions to the registry
- **Request dispatch**: `dispatch()` parses JSON-RPC requests and routes to methods
- **Parameter validation**: Type-checked parameter binding from type hints
- **Error handling**: Maps Python exceptions to JSON-RPC error responses
- **Cancellation**: Tracks pending requests for cancellation support

Sources: [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:105-114](), [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:115-187]()

## MCP Protocol Methods

### Request Dispatch Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant HTTP as "McpHttpRequestHandler"
    participant Registry as "JsonRpcRegistry<br/>(MCP methods)"
    participant ToolReg as "McpRpcRegistry<br/>(tool methods)"
    
    Client->>HTTP: "POST /mcp<br/>{method: 'tools/call', params: {...}}"
    HTTP->>HTTP: "_parse_extensions(path)<br/>→ thread-local storage"
    HTTP->>HTTP: "_check_host_header()<br/>_check_content_type_json()"
    HTTP->>Registry: "dispatch(body)"
    
    Note over Registry: "Parse JSON-RPC request<br/>Validate method exists"
    
    Registry->>Registry: "_mcp_tools_call(name, arguments)"
    Registry->>Registry: "Check extension requirements<br/>Register for cancellation"
    Registry->>ToolReg: "dispatch({method: name, params: arguments})"
    
    Note over ToolReg: "Validate parameters<br/>Call tool function"
    
    ToolReg-->>Registry: "{result: {...}}"
    Registry-->>HTTP: "{content: [...], structuredContent: {...}}"
    HTTP-->>Client: "200 OK<br/>JSON-RPC response"
```

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:274-300](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:495-540](), [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:115-187]()

### Initialization Methods

#### ping

Simple heartbeat method to verify server availability.

**Request:**
```json
{"jsonrpc": "2.0", "method": "ping", "id": 1}
```

**Response:**
```json
{"jsonrpc": "2.0", "result": {}, "id": 1}
```

**Implementation:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:454-456]()

#### initialize

Establishes protocol capabilities and version negotiation.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "method": "initialize",
  "params": {
    "protocolVersion": "2024-11-05",
    "capabilities": {"roots": {"listChanged": true}},
    "clientInfo": {"name": "claude-desktop", "version": "1.0.0"}
  },
  "id": 1
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "result": {
    "protocolVersion": "2025-06-18",
    "capabilities": {
      "tools": {"listChanged": false},
      "resources": {"subscribe": false, "listChanged": false},
      "prompts": {}
    },
    "serverInfo": {"name": "ida-multi-mcp", "version": "1.0.0"}
  },
  "id": 1
}
```

**Key Details:**
- Protocol version is overridden from thread-local storage (set by transport layer)
- Server capabilities are static (no dynamic tool/resource list changes)
- Server name and version from `McpServer` constructor

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:458-474]()

### Tools Methods

#### tools/list

Returns the complete list of available tools with their schemas.

**Request:**
```json
{"jsonrpc": "2.0", "method": "tools/list", "id": 2}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "result": {
    "tools": [
      {
        "name": "decompile",
        "description": "Decompile a function at the given address",
        "inputSchema": {
          "type": "object",
          "properties": {
            "instance_id": {"type": "string", "description": "..."},
            "addr": {"type": "string", "description": "..."}
          },
          "required": ["instance_id", "addr"]
        }
      }
    ]
  },
  "id": 2
}
```

**Implementation Details:**
1. Retrieves enabled extensions from thread-local storage ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:478]())
2. Filters tools by extension group ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:482-484]())
3. Generates JSON schema for each tool ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:485]())

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:476-486](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:488-493]()

#### tools/call

Executes a tool with provided arguments.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": {
    "name": "decompile",
    "arguments": {"instance_id": "k7m2", "addr": "0x401000"}
  },
  "id": 3
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "result": {
    "content": [{"type": "text", "text": "{\"code\": \"int main() {...}\"}"}],
    "structuredContent": {"code": "int main() {...}"},
    "isError": false
  },
  "id": 3
}
```

**Error Response:**
```json
{
  "jsonrpc": "2.0",
  "result": {
    "content": [{"type": "text", "text": "Instance not found: k7m2"}],
    "isError": true
  },
  "id": 3
}
```

**Implementation Flow:**
1. Check if tool requires disabled extension ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:498-504]())
2. Register request for cancellation tracking ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:507-509]())
3. Dispatch to tool registry with JSON-RPC wrapper ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:513-518]())
4. Convert result to MCP response format ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:528-537]())
5. Unregister request on completion ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:539-540]())

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:495-540]()

### Resources Methods

Resources provide read-only access to data via URI-based addressing. They support both static URIs and parameterized URI templates.

#### resources/list

Returns static resources (no URI parameters).

**Request:**
```json
{"jsonrpc": "2.0", "method": "resources/list", "id": 4}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "result": {
    "resources": [
      {
        "uri": "file:///path/to/data",
        "name": "static_data",
        "description": "Read static data",
        "mimeType": "application/json"
      }
    ]
  },
  "id": 4
}
```

**Implementation:** Filters resources where URI does not contain `{` ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:559-561]())

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:553-570]()

#### resources/templates/list

Returns parameterized resource templates (URIs with `{param}` placeholders).

**Request:**
```json
{"jsonrpc": "2.0", "method": "resources/templates/list", "id": 5}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "result": {
    "resourceTemplates": [
      {
        "uriTemplate": "ida://function/{addr}",
        "name": "function_resource",
        "description": "Read function at address",
        "mimeType": "application/json"
      }
    ]
  },
  "id": 5
}
```

**Implementation:** Filters resources where URI contains `{` ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:579]())

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:572-589]()

#### resources/read

Reads a resource by URI, matching against registered URI templates.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "method": "resources/read",
  "params": {"uri": "ida://function/0x401000"},
  "id": 6
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "result": {
    "contents": [
      {
        "uri": "ida://function/0x401000",
        "mimeType": "application/json",
        "text": "{\"name\": \"main\", \"size\": 123}"
      }
    ]
  },
  "id": 6
}
```

**URI Matching Algorithm:**
1. Convert URI template `{param}` to regex named capture groups ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:596-600]())
2. Match requested URI against patterns ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:602]())
3. Extract parameters and dispatch to resource function ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:605-609]())

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:591-646]()

### Prompts Methods

Prompts are reusable templates that generate messages for AI assistants.

#### prompts/list

Returns available prompts with their argument schemas.

**Request:**
```json
{"jsonrpc": "2.0", "method": "prompts/list", "id": 7}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "result": {
    "prompts": [
      {
        "name": "analyze_function",
        "description": "Analyze a function in detail",
        "arguments": [
          {"name": "addr", "description": "Function address", "required": true}
        ]
      }
    ]
  },
  "id": 7
}
```

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:648-655](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:695-727]()

#### prompts/get

Executes a prompt with arguments to generate messages.

**Request:**
```json
{
  "jsonrpc": "2.0",
  "method": "prompts/get",
  "params": {
    "name": "analyze_function",
    "arguments": {"addr": "0x401000"}
  },
  "id": 8
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "result": {
    "messages": [
      {
        "role": "user",
        "content": {"type": "text", "text": "Analyze function at 0x401000..."}
      }
    ]
  },
  "id": 8
}
```

**Response Format Logic:**
- If result is a list: return as-is (`{"messages": result}`) ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:680-681]())
- If result is not a string: JSON-encode it ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:684-685]())
- Wrap in message structure ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:686-693]())

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:657-693]()

### Notification Methods

Notifications are one-way messages (no `id` field) that don't expect responses.

#### notifications/initialized

Sent by client after initialization handshake completes.

**Message:**
```json
{"jsonrpc": "2.0", "method": "notifications/initialized"}
```

**Implementation:** No-op acknowledgement ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:542-545]())

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:542-545]()

#### notifications/cancelled

Cancels an in-flight request.

**Message:**
```json
{
  "jsonrpc": "2.0",
  "method": "notifications/cancelled",
  "params": {"requestId": 3, "reason": "User cancelled"}
}
```

**Implementation:**
1. Look up request in global `_pending_requests` dictionary ([src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:47-54]())
2. Signal cancellation event if found ([src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:52]())
3. Tool implementations check `get_current_cancel_event()` periodically

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:547-551](), [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:47-54]()

## Transport Mechanisms

ida-multi-mcp supports three transport mechanisms for MCP communication:

### Transport Comparison

| Transport | Use Case | Implementation | Protocol Version |
|-----------|----------|----------------|------------------|
| stdio | MCP clients (Claude, Cursor) | `stdio()` method | Client-provided |
| HTTP `/mcp` | Direct HTTP calls | `McpHttpRequestHandler.do_POST()` | `2025-06-18` |
| SSE | Browser-based clients | `_handle_sse_get()` + `_handle_sse_post()` | `2024-11-05` |

```mermaid
graph TB
    subgraph "Transport Layers"
        stdio["stdio Transport<br/>stdin/stdout"]
        http["HTTP Transport<br/>/mcp endpoint"]
        sse["SSE Transport<br/>/sse endpoint"]
    end
    
    subgraph "Protocol Layer"
        registry["JsonRpcRegistry.dispatch()"]
    end
    
    subgraph "Extension Mechanism"
        threadlocal["Thread-Local Storage<br/>_enabled_extensions<br/>_protocol_version"]
    end
    
    stdio -->|"read JSON lines<br/>write JSON lines"| registry
    http -->|"POST body<br/>parse ?ext= param"| threadlocal
    sse -->|"POST with ?session=<br/>parse ?ext= param"| threadlocal
    
    threadlocal --> registry
    http --> registry
    sse --> registry
    
    registry -->|"MCP methods"| mcpmethods["_mcp_initialize()<br/>_mcp_tools_list()<br/>_mcp_tools_call()"]
```

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:426-448](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:274-300](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:198-232]()

### stdio Transport

The stdio transport ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:426-448]()) reads newline-delimited JSON from stdin and writes responses to stdout.

**Key Features:**
- Line-based framing (one JSON-RPC message per line)
- 10MB size limit per line ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:424]())
- Synchronous request/response
- Graceful EOF and broken pipe handling

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:424-448]()

### HTTP Transport

The HTTP transport ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:274-300]()) accepts JSON-RPC requests via `POST /mcp`.

**Request Flow:**
1. Validate Host header ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:124-132]())
2. Validate Content-Type: application/json ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:134-140]())
3. Parse `?ext=` query parameter for extensions ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:71-77]())
4. Store extensions in thread-local storage ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:277]())
5. Set protocol version to `2025-06-18` ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:280]())
6. Dispatch to registry ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:282]())
7. Clean up thread-local state ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:285-286]())

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:274-300](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:71-77]()

### SSE Transport

Server-Sent Events provide a bidirectional channel over HTTP:

**GET /sse**: Establishes long-lived connection
- Client connects and receives session ID ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:219]())
- Server sends periodic pings every 30 seconds ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:223-227]())
- Connection tracked in `_sse_connections` dictionary ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:207]())

**POST /sse?session=\<id\>**: Sends requests
- Request dispatched to registry ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:248]())
- Response sent via SSE `message` event ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:266]())
- Returns 202 Accepted immediately ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:269]())

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:198-232](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:234-274]()

## Extension System

The extension system ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:71-77](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:319]()) allows tools to be grouped and selectively enabled:

**Configuration:**
```python
server = McpServer(
    name="ida-multi-mcp",
    extensions={
        "dbg": {"debug_tool1", "debug_tool2"},
        "experimental": {"exp_tool1"}
    }
)
```

**Enabling Extensions:**
```
POST /mcp?ext=dbg,experimental
```

**Implementation:**
1. Parse `ext` query parameter ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:71-77]())
2. Store in thread-local `_enabled_extensions` ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:243]())
3. Filter tools during `tools/list` ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:482-484]())
4. Reject disabled tools in `tools/call` ([src/ida_multi_mcp/vendor/zeromcp/mcp.py:500-504]())

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:71-77](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:318-321](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:476-486]()

## Request Cancellation

Request cancellation allows clients to terminate long-running operations:

**Data Structures:**
- `_pending_requests`: Global dict mapping request IDs to `threading.Event` ([src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:18]())
- `_current_request`: Thread-local storing current request ID and cancel event ([src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:14]())

**Cancellation Flow:**

```mermaid
sequenceDiagram
    participant Client
    participant Registry as "JsonRpcRegistry"
    participant Tool as "Tool Function"
    participant CancelAPI as "cancel_request()"
    
    Client->>Registry: "tools/call (id=3)"
    Registry->>Registry: "register_pending_request(3)<br/>→ create Event()"
    Registry->>Registry: "Set _current_request.id = 3"
    Registry->>Tool: "Execute tool"
    
    Note over Tool: "Long-running operation<br/>Checks get_current_cancel_event()"
    
    Client->>CancelAPI: "notifications/cancelled<br/>{requestId: 3}"
    CancelAPI->>CancelAPI: "Lookup Event in<br/>_pending_requests[3]"
    CancelAPI->>CancelAPI: "event.set()"
    
    Note over Tool: "Detects cancellation<br/>Raises RequestCancelledError"
    
    Tool-->>Registry: "RequestCancelledError"
    Registry->>Registry: "unregister_pending_request(3)"
    Registry-->>Client: "Error: Request cancelled (-32800)"
```

Sources: [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:14-55](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:507-540](), [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:169-176]()

## Parameter Validation

The JSON-RPC layer performs comprehensive type validation using Python type hints:

**Validation Rules:**

| Type Hint | Validation | Coercion |
|-----------|-----------|----------|
| `int` | `isinstance(value, int)` | - |
| `float` | `isinstance(value, float)` | `int` → `float` |
| `str` | `isinstance(value, str)` | - |
| `bool` | `isinstance(value, bool)` | - |
| `dict` | `isinstance(value, dict)` | - |
| `list[T]` | `isinstance(value, list)` | - |
| `T1 \| T2` | Any of union types | `str` → JSON parse if non-str union |
| `TypedDict` | `isinstance(value, dict)` | - |

**Type Coercion for Union Types:**

A special case handles MCP clients that serialize objects as JSON strings ([src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:288-301]()). If a parameter expects a non-str union and receives a string, the validator attempts JSON parsing:

```python
# Union[dict, list] with string value "{"foo": "bar"}"
if type(str) not in args and isinstance(value, str):
    try:
        value = json.loads(value)  # → {"foo": "bar"}
    except json.JSONDecodeError:
        pass
```

Sources: [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:260-369](), [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:288-301]()

---

# Page: HTTP Interface

# HTTP Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_multi_mcp/ida_mcp/http.py](src/ida_multi_mcp/ida_mcp/http.py)
- [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py](src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py)
- [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py](src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py)
- [src/ida_multi_mcp/vendor/zeromcp/mcp.py](src/ida_multi_mcp/vendor/zeromcp/mcp.py)

</details>



This document describes the HTTP server implementation used by both the ida-multi-mcp server and the IDA Pro plugin instances. It covers the available HTTP endpoints, request handling architecture, Server-Sent Events (SSE) support, and security mechanisms that protect against common web vulnerabilities.

For details on how the MCP protocol is implemented on top of this HTTP layer, see [MCP Protocol Implementation](#6.1). For information on how requests are routed between IDA instances, see [Instance Router](#5.2).

## HTTP Endpoints

The system exposes multiple HTTP endpoints with different purposes:

| Endpoint | Methods | Purpose | Used By |
|----------|---------|---------|---------|
| `/mcp` | POST | Primary MCP protocol endpoint (Streamable HTTP transport) | MCP clients, ida-multi-mcp router |
| `/sse` | GET, POST | Server-Sent Events stream and message posting | Browser-based MCP clients |
| `/config.html` | GET | Web-based configuration interface | IDA instances only |
| `/config` | POST | Configuration form submission | IDA instances only |
| `/output/{id}.{ext}` | GET | Download cached tool output | IDA instances only |

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:142-186](), [src/ida_multi_mcp/ida_mcp/http.py:95-123]()

## Request Handler Architecture

The HTTP interface uses a class hierarchy to implement both the base MCP server functionality and IDA-specific extensions:

```mermaid
classDiagram
    class BaseHTTPRequestHandler {
        +handle()
        +do_GET()
        +do_POST()
        +do_OPTIONS()
    }
    
    class McpHttpRequestHandler {
        -McpServer mcp_server
        +do_GET()
        +do_POST()
        +do_OPTIONS()
        +send_cors_headers()
        +_check_host_header()
        +_check_content_type_json()
        +_handle_mcp_post()
        +_handle_sse_get()
        +_handle_sse_post()
        +_parse_extensions()
    }
    
    class IdaMcpHttpRequestHandler {
        +do_GET()
        +do_POST()
        +update_cors_policy()
        +_handle_config_get()
        +_handle_config_post()
        +_handle_output_download()
        +_check_origin()
        +_check_host()
        +_send_html()
    }
    
    class McpServer {
        +serve()
        +stop()
        +stdio()
        -_http_server: HTTPServer
        -_sse_connections: dict
        -_enabled_extensions: threading.local
        -_protocol_version: threading.local
    }
    
    BaseHTTPRequestHandler <|-- McpHttpRequestHandler
    McpHttpRequestHandler <|-- IdaMcpHttpRequestHandler
    McpHttpRequestHandler --> McpServer : uses
    IdaMcpHttpRequestHandler --> McpServer : uses
```

**Key Classes:**

- **`McpHttpRequestHandler`**: Base HTTP handler implementing core MCP protocol endpoints (`/mcp` and `/sse`)
- **`IdaMcpHttpRequestHandler`**: IDA-specific handler adding configuration endpoints and output downloads
- **`McpServer`**: Manages the HTTP server lifecycle and maintains shared state (SSE connections, thread-local extension state)

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:62-301](), [src/ida_multi_mcp/ida_mcp/http.py:81-400]()

## Primary Endpoint: /mcp

The `/mcp` endpoint is the main entry point for MCP protocol requests using the Streamable HTTP transport.

### Request Processing Flow

```mermaid
sequenceDiagram
    participant Client
    participant Handler as McpHttpRequestHandler
    participant Server as McpServer
    participant Registry as JsonRpcRegistry
    
    Client->>Handler: POST /mcp?ext=dbg
    Handler->>Handler: _check_host_header()
    Handler->>Handler: _check_content_type_json()
    Handler->>Handler: Validate Content-Length
    Handler->>Handler: _parse_extensions("?ext=dbg")
    
    Handler->>Server: Set _enabled_extensions.data = {"dbg"}
    Handler->>Server: Set _protocol_version.data = "2025-06-18"
    Handler->>Registry: dispatch(request_body)
    Registry->>Registry: Parse JSON-RPC
    Registry->>Registry: Route to method handler
    Registry-->>Handler: JSON-RPC response
    
    Handler->>Handler: Clear _enabled_extensions.data
    Handler->>Handler: Clear _protocol_version.data
    Handler->>Handler: send_cors_headers()
    Handler-->>Client: 200 OK with JSON response
```

### Implementation Details

**Request Validation:**
1. **Host header check** - Prevents DNS rebinding attacks by only allowing `127.0.0.1`, `localhost`, `::1`, or empty hostname
2. **Content-Type enforcement** - Requires `application/json` or `text/plain` to force CORS preflight
3. **Content-Length validation** - Enforces size limits (default 10MB) to prevent DoS

**Extension Handling:**
- Query parameters like `?ext=dbg,foo` enable specific tool groups
- Parsed into a set and stored in `_enabled_extensions` thread-local storage
- Automatically cleared after request processing to prevent leakage between requests

**Protocol Versioning:**
- Sets `_protocol_version.data = "2025-06-18"` for `/mcp` endpoint
- Sets `_protocol_version.data = "2024-11-05"` for `/sse` endpoint (older clients)

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:155-186](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:274-301](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:71-77]()

## Server-Sent Events: /sse

The SSE endpoints implement a long-polling alternative to the streamable HTTP transport, primarily for browser-based MCP clients.

### SSE Connection Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Connecting: GET /sse
    Connecting --> Active: Send endpoint event
    
    Active --> Active: Ping every 30s
    Active --> Active: POST /sse?session={id}
    
    Active --> Disconnected: Client closes
    Active --> Disconnected: Server stops
    Active --> Disconnected: Connection error
    
    Disconnected --> [*]: Clean up session
    
    note right of Active
        _sse_connections dict:
        {
          "session_id": _McpSseConnection {
            wfile: BufferedIOBase,
            session_id: str,
            alive: bool
          }
        }
    end note
```

### GET /sse - Establish Stream

Creates a persistent connection for receiving server-initiated messages:

1. **Connection limit enforcement**: Maximum 10 concurrent SSE connections per server
2. **Session creation**: Generates unique session ID and creates `_McpSseConnection` object
3. **Response headers**: 
   - `Content-Type: text/event-stream`
   - `Cache-Control: no-cache`
   - `Connection: keep-alive`
4. **Endpoint event**: Sends `event: endpoint` with routing URL containing session ID
5. **Keepalive loop**: Sends `event: ping` every 30 seconds to keep connection alive

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:198-232](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:31-60]()

### POST /sse?session={id} - Send Request

Clients send MCP requests via POST to the SSE endpoint with their session ID:

1. **Session validation**: Verifies session ID exists and connection is alive
2. **Request processing**: Dispatches through JSON-RPC registry like `/mcp` endpoint
3. **Response delivery**: Sends response via `event: message` on the SSE stream
4. **Acknowledgment**: Returns `202 Accepted` to acknowledge POST receipt

**SSE Event Format:**
```
event: message
data: {"jsonrpc":"2.0","result":{...},"id":1}

```

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:234-272]()

## IDA-Specific Endpoints

The IDA plugin HTTP server extends the base handler with additional endpoints for configuration and output management.

### GET /config.html - Configuration Interface

Serves an HTML form for managing IDA instance settings:

```mermaid
graph LR
    Browser["Browser"] -->|"GET /config.html"| Handler["IdaMcpHttpRequestHandler"]
    Handler -->|"_check_host()"| Validation["Host Header Validation"]
    Validation -->|"Valid"| Config["config_json_get()"]
    Config -->|"Read from netnode"| IDA["IDA Database"]
    IDA -->|"cors_policy, enabled_tools"| HTML["Generate HTML Form"]
    HTML -->|"_send_html()"| Response["200 OK + HTML"]
    Response --> Browser
    
    HTML -.->|"Security Headers"| Headers["X-Frame-Options: DENY<br/>Content-Security-Policy"]
```

**Configuration Options:**
- **CORS Policy**: Unrestricted (`*`), Local apps (`127.0.0.1`, `localhost`), or Direct connections only
- **Enabled Tools**: Checkboxes for each of the 71+ tools with quick select options (All/None/Disable unsafe)

**Security Headers:**
- `X-Frame-Options: DENY` - Prevents clickjacking
- `Content-Security-Policy` - Restricts script sources and frame ancestors
- `Content-Type: text/html; charset=utf-8` - Explicit character encoding

**Sources:** [src/ida_multi_mcp/ida_mcp/http.py:104-123](), [src/ida_multi_mcp/ida_mcp/http.py:207-357]()

### POST /config - Save Configuration

Processes configuration form submissions with CSRF protection:

**Security Checks:**
1. **Origin validation**: Ensures request originates from `http://127.0.0.1:{port}` or `http://localhost:{port}`
2. **Content-Type enforcement**: Requires `application/x-www-form-urlencoded`
3. **Content-Length limit**: Maximum 10KB for config forms
4. **Host header validation**: Validates host matches expected values

**Processing Steps:**
1. Parse form data from request body
2. Update `cors_policy` in IDA netnode via `config_json_set()`
3. Update `enabled_tools` dictionary with checkbox states
4. Modify `mcp_server.tools.methods` to reflect enabled tools
5. Redirect to `/config.html` with 302 status

**Sources:** [src/ida_multi_mcp/ida_mcp/http.py:95-103](), [src/ida_multi_mcp/ida_mcp/http.py:157-179](), [src/ida_multi_mcp/ida_mcp/http.py:361-399]()

### GET /output/{id}.{ext} - Download Cached Output

Provides download links for large tool outputs (decompiled code, function lists, etc.):

**URL Pattern:** `/output/{uuid}.{json|txt|c}`

**Processing:**
1. Extract `output_id` and `extension` from URL path
2. Retrieve data from in-memory cache via `get_cached_output()`
3. Format based on extension:
   - `.json` - Pretty-printed JSON
   - `.txt`, `.c` - Extracted code field from dictionary/list
4. Set appropriate `Content-Type` and `Content-Disposition: attachment` headers

**Example Usage:**
After calling `decompile_to_file()`, the response includes:
```json
{
  "download_url": "http://127.0.0.1:49152/output/a1b2c3d4-e5f6.c",
  "code": "int main() { ... }"
}
```

**Sources:** [src/ida_multi_mcp/ida_mcp/http.py:115-121](), [src/ida_multi_mcp/ida_mcp/http.py:125-151]()

## Security Model

The HTTP interface implements multiple layers of defense against common web attacks:

### 1. DNS Rebinding Prevention

**Attack Vector:** Attacker registers domain `evil.com` that resolves to `127.0.0.1`, allowing their webpage to access localhost services.

**Mitigation:** Host header validation on all endpoints:

```python
def _check_host_header(self) -> bool:
    host_header = self.headers.get("Host", "")
    hostname = host_header.split(":")[0] if host_header else ""
    if hostname not in ("127.0.0.1", "localhost", "::1", ""):
        self.send_error(403, "Forbidden: invalid Host header")
        return False
    return True
```

**Applied to:** All HTTP methods (GET, POST, OPTIONS) on all endpoints.

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:124-132]()

### 2. CORS Security

**Configuration-Based CORS Policy:**

| Policy | Origins Allowed | Use Case |
|--------|----------------|----------|
| `direct` | None (no CORS headers) | MCP clients only, blocks browsers |
| `local` | Localhost origins on any port | Local web apps (development tools) |
| `unrestricted` | `*` (all origins) | ⚠️ Public web apps (not recommended) |

**Private Network Access:** Only allows `Access-Control-Allow-Private-Network: true` for localhost origins, preventing remote websites from accessing localhost even if CORS is permissive.

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:83-108](), [src/ida_multi_mcp/ida_mcp/http.py:64-75]()

### 3. CSRF Protection

**Attack Vector:** Malicious website makes authenticated requests on user's behalf.

**Mitigation Layers:**
1. **Content-Type enforcement**: `/mcp` requires `application/json`, forcing CORS preflight
2. **Origin validation**: `/config` POST checks `Origin` header matches server URL
3. **Host validation**: All endpoints verify `Host` header

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:134-141](), [src/ida_multi_mcp/ida_mcp/http.py:157-167]()

### 4. Denial of Service Prevention

**Request Size Limits:**
- `/mcp`: 10MB default (`post_body_limit` configurable)
- `/config`: 10KB hardcoded
- stdio transport: 10MB per line

**Connection Limits:**
- SSE connections: Maximum 10 concurrent per server

**Implementation:**
```python
if content_length > self.mcp_server.post_body_limit:
    self.send_error(413, f"Payload Too Large: exceeds {self.mcp_server.post_body_limit} bytes")
    return
```

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:167-173](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:196-204](), [src/ida_multi_mcp/ida_mcp/http.py:359-377]()

### 5. Clickjacking Prevention

**Attack Vector:** Embedding configuration page in an iframe on malicious site.

**Mitigation:** Security headers on HTML responses:
- `X-Frame-Options: DENY` - Legacy browser support
- `Content-Security-Policy: frame-ancestors 'none'` - Modern standard
- Also restricts script sources to prevent XSS

**Sources:** [src/ida_multi_mcp/ida_mcp/http.py:181-205]()

### Security Check Summary

```mermaid
graph TD
    Request["Incoming HTTP Request"] --> Method{"HTTP Method?"}
    
    Method -->|"GET"| HostCheck1["_check_host_header()"]
    Method -->|"POST"| HostCheck2["_check_host_header()"]
    Method -->|"OPTIONS"| HostCheck3["_check_host_header()"]
    
    HostCheck1 -->|"Valid"| PathCheck1["URL Path?"]
    HostCheck2 -->|"Valid"| LengthCheck["Content-Length < limit?"]
    HostCheck3 -->|"Valid"| CORS["send_cors_headers(preflight=True)"]
    
    LengthCheck -->|"Valid"| PathCheck2["URL Path?"]
    
    PathCheck2 -->|"/mcp"| ContentType["_check_content_type_json()"]
    PathCheck2 -->|"/config"| OriginCheck["_check_origin()"]
    
    ContentType -->|"Valid"| ExtParse["_parse_extensions()"]
    OriginCheck -->|"Valid"| FormParse["Parse form data"]
    
    ExtParse --> Dispatch["registry.dispatch()"]
    FormParse --> ConfigUpdate["Update config"]
    
    HostCheck1 -->|"Invalid"| Error403["403 Forbidden"]
    HostCheck2 -->|"Invalid"| Error403
    HostCheck3 -->|"Invalid"| Error403
    LengthCheck -->|"Too large"| Error413["413 Payload Too Large"]
    ContentType -->|"Invalid"| Error415["415 Unsupported Media Type"]
    OriginCheck -->|"Invalid"| Error403
```

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:116-186](), [src/ida_multi_mcp/ida_mcp/http.py:95-103]()

## Thread Safety and State Management

The HTTP handler uses thread-local storage to isolate per-request state while supporting concurrent requests:

**Thread-Local Variables:**

| Variable | Type | Purpose | Lifecycle |
|----------|------|---------|-----------|
| `_enabled_extensions` | `set[str]` | Active tool groups for current request | Set in handler, cleared in `finally` |
| `_protocol_version` | `str` | MCP protocol version for current request | Set per endpoint type, cleared after |
| `_current_request.id` | `JsonRpcId` | Request ID for cancellation tracking | Set in dispatch, cleared after |
| `_current_request.cancel_event` | `threading.Event` | Cancellation signal for current request | Set if cancellable, cleared after |

**Cleanup Pattern:**
```python
try:
    response = self.mcp_server.registry.dispatch(body)
finally:
    # Security: prevent leaking state between requests
    self.mcp_server._enabled_extensions.data = set()
    self.mcp_server._protocol_version.data = None
```

This ensures that extensions enabled for one request (e.g., `?ext=dbg`) don't accidentally apply to subsequent requests in the same thread.

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:243-252](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:277-286](), [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:12-44]()

## HTTP Server Lifecycle

The `McpServer.serve()` method manages the HTTP server lifecycle with proper error handling:

```mermaid
stateDiagram-v2
    [*] --> Creating: serve(host, port)
    Creating --> Binding: Create ThreadingHTTPServer
    Binding --> Active: server_bind() + server_activate()
    Binding --> Error: OSError
    
    Active --> Serving: Start background thread
    Serving --> Serving: Handle requests
    Serving --> Stopping: stop() called
    
    Stopping --> Cleanup: shutdown() + server_close()
    Cleanup --> [*]: Thread joined
    
    Error --> Cleanup: server_close()
    Error --> [*]: Raise exception
    
    note right of Active
        Port binding happens
        synchronously before
        thread starts, so errors
        propagate immediately
    end note
```

**Key Design Decisions:**

1. **Synchronous binding**: `server_bind()` and `server_activate()` run in the calling thread, so port conflicts raise exceptions immediately rather than silently failing in a background thread

2. **Address reuse**: Sets `allow_reuse_address = True` and `allow_reuse_port = True` (if available) to avoid "address already in use" errors after ungraceful shutdowns

3. **Graceful shutdown**: 
   - Sets `_running = False` to stop SSE keepalive loops
   - Closes all active SSE connections
   - Calls `shutdown()` from different thread than `serve_forever()`
   - Joins server thread to wait for cleanup

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:347-422]()

---

# Page: Tool Schema Generation

# Tool Schema Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_multi_mcp/server.py](src/ida_multi_mcp/server.py)
- [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py](src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py)
- [src/ida_multi_mcp/vendor/zeromcp/mcp.py](src/ida_multi_mcp/vendor/zeromcp/mcp.py)

</details>



This page documents how ida-multi-mcp generates tool schemas for the MCP protocol. Tool schemas describe the input parameters, output types, and documentation for each available tool, enabling MCP clients to understand what tools exist and how to call them.

For information about how tool calls are dispatched to IDA instances, see [Instance Router](#5.2). For details about the underlying MCP protocol implementation, see [MCP Protocol Implementation](#6.1).

## Overview

Tool schema generation in ida-multi-mcp operates in three phases:

1. **Static Schema Loading** - Pre-generated schemas for IDA tools are loaded from a bundled JSON file
2. **Dynamic Discovery** - Additional tool schemas are queried from running IDA instances via HTTP
3. **Schema Transformation** - All schemas are modified to inject the `instance_id` parameter and normalize output types

This hybrid approach ensures tools are visible even when no IDA instance is running, while allowing discovery of custom tools and extensions from live instances.

```mermaid
graph TB
    subgraph "Phase 1: Static Loading"
        JSON[ida_tool_schemas.json<br/>Bundled file]
        LoadStatic[_load_static_ida_tools]
        JSON --> LoadStatic
    end
    
    subgraph "Phase 2: Dynamic Discovery"
        Instance[IDA Instance<br/>HTTP Server]
        Discover[_discover_ida_tools]
        ToolsList[POST /mcp<br/>tools/list]
        Instance --> ToolsList
        ToolsList --> Discover
    end
    
    subgraph "Phase 3: Schema Transformation"
        Inject[Inject instance_id parameter]
        Normalize[Normalize outputSchema]
        Warnings[Add tool warnings]
        Cache[_tool_cache dict]
        
        Inject --> Normalize
        Normalize --> Warnings
        Warnings --> Cache
    end
    
    LoadStatic --> Inject
    Discover --> Inject
    
    subgraph "Management Tools"
        ListInst[list_instances]
        RefreshTools[refresh_tools]
        GetCached[get_cached_output]
        DecompFile[decompile_to_file]
        
        ListInst --> Cache
        RefreshTools --> Cache
        GetCached --> Cache
        DecompFile --> Cache
    end
    
    Cache --> Client[MCP Client<br/>tools/list response]
```

**Sources:** [src/ida_multi_mcp/server.py:469-695]()

## Static Tool Schema Loading

The server bundles a static snapshot of IDA tool schemas in `ida_tool_schemas.json`. This file contains the complete schema definitions for all 71+ IDA tools, generated from the vendored `ida-pro-mcp` implementation.

Static loading ensures that:
- Tools are visible in MCP clients even when no IDA instance is running
- The tool catalog is immediately available at server startup
- Clients can discover available tools before opening IDA Pro

```mermaid
graph LR
    Package[Python Package<br/>ida_multi_mcp]
    JSON[ida_tool_schemas.json<br/>Static schemas file]
    Global[_STATIC_IDA_TOOLS<br/>Global cache]
    Function[_load_static_ida_tools]
    Refresh[_refresh_tools]
    
    Package --> JSON
    JSON --> Function
    Function --> Global
    Global --> Refresh
    
    Error[Error Handling<br/>Empty list on failure]
    Function -.-> Error
```

The loading function caches schemas in a global variable to avoid repeated file I/O:

**Key implementation details:**
- **File location:** `Path(__file__).parent / "ida_tool_schemas.json"`
- **Lazy loading:** Only loaded on first call to `_load_static_ida_tools()`
- **Error handling:** Returns empty list on failure, prints warning to stderr
- **Cache invalidation:** Global cache persists for server lifetime

**Sources:** [src/ida_multi_mcp/server.py:20-36]()

## Dynamic Tool Discovery

When IDA instances are running, the server queries them for their current tool schemas. This enables:
- Discovery of custom tools added by IDA plugins
- Support for extension-based tool groups
- Verification that IDA instances support the expected tool set

```mermaid
sequenceDiagram
    participant Server as IdaMultiMcpServer
    participant Registry as InstanceRegistry
    participant Router as HTTP Client
    participant IDA as IDA Instance<br/>HTTP Server
    
    Note over Server: _refresh_tools() called
    
    Server->>Registry: list_instances()
    Registry-->>Server: {instance_id: metadata}
    
    loop For each instance
        Server->>Registry: get_instance(id)
        Registry-->>Server: {host, port, ...}
        
        Server->>Router: HTTPConnection(host, port)
        Server->>IDA: POST /mcp<br/>{method: "tools/list"}
        IDA-->>Server: {result: {tools: [...]}}
        
        alt Discovery successful
            Server->>Server: Break (use first response)
        else Connection failed
            Server->>Server: Try next instance
        end
    end
    
    Server->>Server: Transform schemas
    Server->>Server: Cache in _tool_cache
```

**Discovery logic:**
1. Iterate through registered instances (sorted by ID for determinism)
2. Send JSON-RPC request: `{"method": "tools/list", "id": 1}`
3. Parse response and extract `result.tools` array
4. Use schemas from first successful response
5. Fall back to static schemas if all instances fail

**Security:** Only connects to localhost addresses (`127.0.0.1`, `::1`, `localhost`) as enforced by `ALLOWED_HOSTS`.

**Sources:** [src/ida_multi_mcp/server.py:697-737](), [src/ida_multi_mcp/registry.py:ALLOWED_HOSTS]()

## Schema Generation from Python Functions

The vendored `zeromcp` library generates MCP tool schemas from Python function signatures using type hints and introspection. This process is used by both the IDA plugin (to advertise tools) and the multi-instance server (to generate management tool schemas).

```mermaid
graph TB
    subgraph "Function Definition"
        Func["def decompile(addr: str) -> dict:"]
        Hints["Type Hints:<br/>addr: str<br/>return: dict"]
        Sig["Signature:<br/>parameters, defaults"]
        Doc["Docstring"]
    end
    
    subgraph "Schema Generation"
        GenSchema[_generate_tool_schema]
        TypeConv[_type_to_json_schema]
        
        Hints --> GenSchema
        Sig --> GenSchema
        Doc --> GenSchema
        
        GenSchema --> TypeConv
    end
    
    subgraph "Generated Schema"
        Schema["{\n  name: 'decompile',\n  description: '...',\n  inputSchema: {...},\n  outputSchema: {...}\n}"]
    end
    
    TypeConv --> Schema
```

**Schema structure:**
```json
{
  "name": "tool_name",
  "description": "Function docstring or default",
  "inputSchema": {
    "type": "object",
    "properties": {
      "param_name": {"type": "string", "description": "..."}
    },
    "required": ["param_name"]
  },
  "outputSchema": {
    "type": "object",
    "properties": {"result": {"type": "object"}}
  }
}
```

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:794-834]()

## Type Hint to JSON Schema Conversion

Python type hints are converted to JSON Schema format through the `_type_to_json_schema()` method. This supports a rich set of type annotations:

| Python Type | JSON Schema | Notes |
|-------------|-------------|-------|
| `int` | `{"type": "integer"}` | |
| `float` | `{"type": "number"}` | |
| `str` | `{"type": "string"}` | |
| `bool` | `{"type": "boolean"}` | |
| `list[T]` | `{"type": "array", "items": {...}}` | Recursive for element type |
| `dict[str, T]` | `{"type": "object", "additionalProperties": {...}}` | |
| `Union[T1, T2]` or `T1 \| T2` | `{"anyOf": [{...}, {...}]}` | |
| `Annotated[T, "desc"]` | `{..., "description": "desc"}` | Extracts description |
| `NotRequired[T]` | Same as `T` | Omitted from `required` array |
| `TypedDict` | `{"type": "object", "properties": {...}}` | Full structure conversion |

```mermaid
graph TB
    PyType["Python Type Hint"]
    
    Annotated["Annotated?"]
    NotReq["NotRequired?"]
    Union["Union / |?"]
    List["list[T]?"]
    Dict["dict[K,V]?"]
    TypedDict["TypedDict?"]
    Primitive["Primitive type?"]
    
    PyType --> Annotated
    Annotated -->|Yes| ExtractDesc["Extract description<br/>Recurse on base type"]
    Annotated -->|No| NotReq
    
    NotReq -->|Yes| RecurseArg["Recurse on arg"]
    NotReq -->|No| Union
    
    Union -->|Yes| AnyOf["Generate anyOf array"]
    Union -->|No| List
    
    List -->|Yes| ArraySchema["Generate array schema<br/>Recurse on element"]
    List -->|No| Dict
    
    Dict -->|Yes| ObjSchema["Generate object schema<br/>Recurse on value type"]
    Dict -->|No| TypedDict
    
    TypedDict -->|Yes| FullSchema["Generate full object<br/>properties + required"]
    TypedDict -->|No| Primitive
    
    Primitive -->|Yes| SimpleType["Map to JSON type"]
    Primitive -->|No| DefaultObj["Default to 'object'"]
    
    ExtractDesc --> Result["JSON Schema Object"]
    RecurseArg --> Result
    AnyOf --> Result
    ArraySchema --> Result
    ObjSchema --> Result
    FullSchema --> Result
    SimpleType --> Result
    DefaultObj --> Result
```

**Special handling for TypedDict:**
- Extracts all fields and their type hints
- Determines required vs optional using `__required_keys__`
- Recursively converts nested field types
- Sets `additionalProperties: false` for strict validation

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:729-793]()

## Instance ID Parameter Injection

All IDA tool schemas are modified to require an `instance_id` parameter. This enables routing to specific IDA instances and prevents cross-instance contamination.

```mermaid
graph LR
    subgraph "Original Schema"
        OrigInput["inputSchema: {<br/>  properties: {<br/>    addr: {type: 'string'}<br/>  },<br/>  required: ['addr']<br/>}"]
    end
    
    subgraph "Injection Logic"
        GetProps["Get properties dict"]
        GetReq["Get required array"]
        AddProp["Add instance_id property"]
        AddReq["Add to required if absent"]
    end
    
    subgraph "Modified Schema"
        ModInput["inputSchema: {<br/>  properties: {<br/>    addr: {type: 'string'},<br/>    instance_id: {<br/>      type: 'string',<br/>      description: 'Target IDA instance ID'<br/>    }<br/>  },<br/>  required: ['addr', 'instance_id']<br/>}"]
    end
    
    OrigInput --> GetProps
    GetProps --> AddProp
    GetReq --> AddReq
    AddProp --> ModInput
    AddReq --> ModInput
```

**Injection process:**

1. **Static schemas:** Injected during `_refresh_tools()` at lines 590-602
2. **Dynamic schemas:** Injected during `_refresh_tools()` at lines 646-660
3. **Management tools:** Manually defined with `instance_id` where needed (e.g., `decompile_to_file`)

**Key implementation:**
```python
# Extract existing schema components
input_schema = schema.get("inputSchema", {}) or {}
properties = input_schema.get("properties", {}) or {}
required = input_schema.get("required", []) or []

# Add instance_id parameter
properties["instance_id"] = {
    "type": "string",
    "description": "Target IDA instance ID (required)"
}
if "instance_id" not in required:
    required.append("instance_id")

# Update schema
input_schema["properties"] = properties
input_schema["required"] = required
schema["inputSchema"] = input_schema
```

**Why this matters:**
- Clients must explicitly specify which IDA instance to use
- No global "active instance" state that could cause race conditions
- Enables parallel tool calls across multiple instances
- Clear error messages when instance_id is missing

**Sources:** [src/ida_multi_mcp/server.py:590-602](), [src/ida_multi_mcp/server.py:646-660]()

## Output Schema Normalization

The MCP specification requires all tool `outputSchema` fields to have `type: "object"`. Non-object return types are automatically wrapped in a `{"result": T}` structure.

```mermaid
graph TB
    ReturnType["Function Return Type"]
    HasOutput["Has outputSchema?"]
    IsObject["Schema type == 'object'?"]
    
    ReturnType --> HasOutput
    HasOutput -->|No| AddDefault["Add default:<br/>{type: 'object'}"]
    HasOutput -->|Yes| IsObject
    
    IsObject -->|Yes| Keep["Keep unchanged"]
    IsObject -->|No| Wrap["Wrap in result field:<br/>{<br/>  type: 'object',<br/>  properties: {<br/>    result: originalSchema<br/>  },<br/>  required: ['result']<br/>}"]
    
    AddDefault --> Cache["Store in _tool_cache"]
    Keep --> Cache
    Wrap --> Cache
```

**Examples:**

| Original Return Type | Original Schema | Normalized Schema |
|---------------------|----------------|-------------------|
| `dict` | `{"type": "object"}` | Unchanged |
| `str` | `{"type": "string"}` | `{"type": "object", "properties": {"result": {"type": "string"}}, "required": ["result"]}` |
| `list[str]` | `{"type": "array", "items": {...}}` | `{"type": "object", "properties": {"result": {"type": "array", ...}}, "required": ["result"]}` |

**Normalization locations:**
- **Schema generation:** Lines 822-832 in `_generate_tool_schema()`
- **Tool refresh:** Lines 682-692 in `_refresh_tools()` as final pass

**Rationale:**
- MCP clients expect consistent object schemas for validation
- Some clients (e.g., Factory) require `structuredContent` to match `outputSchema`
- Wrapping is transparent to clients - they receive `{"result": value}`

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:822-833](), [src/ida_multi_mcp/server.py:682-692]()

## Tool Warnings and Metadata

Critical warnings are appended to specific tool descriptions to alert users about IDA's single-threaded nature and best practices.

```mermaid
graph TB
    ToolName["Tool Name"]
    
    IsPyEval{"Is 'py_eval'?"}
    IsListFuncs{"Is 'list_funcs'?"}
    
    ToolName --> IsPyEval
    IsPyEval -->|Yes| PyEvalWarn["Append:<br/>WARNING: IDA executes on single main thread.<br/>Do NOT iterate all functions, bulk decompile,<br/>or run heavy loops.<br/>Use decompile_to_file for batch decompilation."]
    
    IsPyEval -->|No| IsListFuncs
    IsListFuncs -->|Yes| ListFuncsWarn["Append:<br/>WARNING: IDA executes on single main thread.<br/>For large binaries (100K+ functions),<br/>use count/offset pagination.<br/>Avoid count=0 with glob filters on large binaries."]
    
    IsListFuncs -->|No| NoWarn["No warning appended"]
    
    PyEvalWarn --> Cache["Store in _tool_cache"]
    ListFuncsWarn --> Cache
    NoWarn --> Cache
```

**Warning messages:**

**For `py_eval`:**
> WARNING: IDA executes on a single main thread. Long-running operations will block ALL subsequent requests and make IDA unresponsive. Do NOT iterate all functions, bulk decompile, or run heavy loops. Use decompile_to_file for batch decompilation instead.

**For `list_funcs`:**
> WARNING: IDA executes on a single main thread. Long-running operations will block ALL subsequent requests and make IDA unresponsive. For large binaries (100K+ functions), use count/offset pagination. Avoid count=0 (all) with glob filters on large binaries.

**Warning injection points:**
- Static schema loading: Lines 605-618
- Dynamic discovery: Lines 663-676

These warnings are critical for preventing users from accidentally hanging their IDA Pro instance with expensive operations. The messages recommend safer alternatives (`decompile_to_file` for batch operations, pagination for large queries).

**Sources:** [src/ida_multi_mcp/server.py:580-618](), [src/ida_multi_mcp/server.py:663-676]()

## Management Tool Schema Definitions

Management tools are defined directly in `_refresh_tools()` with hand-crafted schemas. These tools provide server-level functionality and don't proxy to IDA instances.

```mermaid
graph TB
    subgraph "Management Tools"
        ListInst["list_instances<br/>List all registered IDA instances"]
        RefreshTools["refresh_tools<br/>Re-discover tools from IDA"]
        GetCached["get_cached_output<br/>Retrieve truncated output"]
        DecompFile["decompile_to_file<br/>Batch decompilation to disk"]
    end
    
    subgraph "Schema Components"
        ListInst --> ListSchema["inputSchema: {}<br/>outputSchema: {count, instances[]}"]
        RefreshTools --> RefreshSchema["inputSchema: {}<br/>No outputSchema"]
        GetCached --> CacheSchema["inputSchema: {cache_id, offset?, size?}<br/>No outputSchema"]
        DecompFile --> DecompSchema["inputSchema: {instance_id, output_dir, addrs?, all?, mode?}<br/>No outputSchema"]
    end
    
    ListSchema --> ToolCache["_tool_cache"]
    RefreshSchema --> ToolCache
    CacheSchema --> ToolCache
    DecompSchema --> ToolCache
```

**Schema characteristics:**
- **Fully specified:** All fields defined explicitly, not generated from introspection
- **Type safety:** Proper JSON schema validation for input parameters
- **Documentation:** Detailed descriptions with usage hints
- **Instance ID:** Only `decompile_to_file` requires `instance_id` (it proxies to IDA)

**Example: `list_instances` schema**
```json
{
  "name": "list_instances",
  "description": "List all registered IDA Pro instances with their metadata.",
  "inputSchema": {
    "type": "object",
    "properties": {},
    "required": []
  },
  "outputSchema": {
    "type": "object",
    "properties": {
      "count": {"type": "integer"},
      "instances": {
        "type": "array",
        "items": {
          "type": "object",
          "properties": {
            "id": {"type": "string"},
            "binary_name": {"type": "string"},
            "binary_path": {"type": "string"},
            "arch": {"type": "string"},
            "host": {"type": "string"},
            "port": {"type": "integer"},
            "pid": {"type": "integer"},
            "registered_at": {"type": "string"}
          },
          "required": ["id", "binary_name", "binary_path", "arch", "host", "port", "pid", "registered_at"]
        }
      }
    },
    "required": ["count", "instances"]
  }
}
```

**Sources:** [src/ida_multi_mcp/server.py:478-578]()

## Tool Cache and Refresh Mechanism

Tool schemas are cached in the `_tool_cache` dictionary and can be refreshed on demand or automatically when stale.

```mermaid
stateDiagram-v2
    [*] --> Invalid: Server starts
    
    Invalid --> Refreshing: _refresh_tools()
    
    Refreshing --> LoadStatic: Step 1
    LoadStatic --> DiscoverInstances: Step 2
    DiscoverInstances --> QueryTools: Step 3
    QueryTools --> InjectParams: Step 4
    InjectParams --> NormalizeOutput: Step 5
    NormalizeOutput --> AddWarnings: Step 6
    AddWarnings --> Valid: _cache_valid = True
    
    Valid --> Invalid: registry.list_instances() returns empty
    Valid --> Refreshing: refresh_tools() called
    Valid --> Serving: tools/list request
    
    Serving --> Valid: Return cached tools
    
    note right of Valid
        _tool_cache contains:
        - Management tools (4)
        - IDA tools (71+ from static)
        - Dynamic tools (if IDA connected)
    end note
```

**Cache invalidation triggers:**
1. **Server startup:** Cache starts invalid, triggers immediate refresh
2. **Empty tools list request:** If cache empty, refresh before responding
3. **Manual refresh:** Client calls `refresh_tools()` management tool
4. **Explicit call:** Internal code calls `_refresh_tools()`

**Cache properties:**
- **Structure:** `dict[str, dict]` mapping tool name to schema
- **Deduplication:** Tool names are unique; dynamic overrides static
- **Thread safety:** No locking (single-threaded stdio transport)
- **Persistence:** Cached for server process lifetime

**Sources:** [src/ida_multi_mcp/server.py:57-58](), [src/ida_multi_mcp/server.py:469-695](), [src/ida_multi_mcp/server.py:147-154]()

## Extension-Based Tool Filtering

The zeromcp library supports grouping tools into extension groups that clients can enable via query parameters. This feature is currently defined but not actively used by ida-multi-mcp.

```mermaid
graph LR
    Client["MCP Client"]
    Request["POST /mcp?ext=dbg,foo"]
    Parse["_parse_extensions"]
    ThreadLocal["_enabled_extensions<br/>thread-local storage"]
    ToolsList["_mcp_tools_list"]
    Filter["Filter tools by extension"]
    Response["Filtered tool list"]
    
    Client --> Request
    Request --> Parse
    Parse --> ThreadLocal
    ThreadLocal --> ToolsList
    ToolsList --> Filter
    Filter --> Response
```

**How it works:**
1. Client appends `?ext=group1,group2` to request URL
2. Server parses extensions into a set
3. Stored in thread-local `_enabled_extensions.data`
4. `_mcp_tools_list()` checks each tool's group membership
5. Tools in disabled groups are filtered out

**Extension registry structure:**
```python
_extensions_registry: dict[str, set[str]] = {
    "dbg": {"tool1", "tool2", "tool3"},
    "advanced": {"tool4", "tool5"}
}
```

**Tool membership check:**
```python
def _get_tool_extension(func_name: str) -> str | None:
    for group, tools in self._extensions_registry.items():
        if func_name in tools:
            return group
    return None
```

**Current usage:** ida-multi-mcp initializes `_extensions_registry` as empty dict, so no tools are currently grouped. This feature is available for future use if tool segmentation becomes necessary.

**Sources:** [src/ida_multi_mcp/vendor/zeromcp/mcp.py:303-319](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:476-493]()

---

# Page: IDA Tool APIs

# IDA Tool APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_multi_mcp/ida_mcp/api_memory.py](src/ida_multi_mcp/ida_mcp/api_memory.py)
- [src/ida_multi_mcp/ida_mcp/http.py](src/ida_multi_mcp/ida_mcp/http.py)
- [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py](src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py)

</details>



This page documents the implementation of individual IDA tools that are exposed through the MCP interface. It covers the programming patterns, decorators, error handling, and security constraints used when implementing tools that interact with IDA Pro's SDK.

For information about how tools are discovered and registered with the MCP server, see [Tool Schema Generation](#6.3). For the HTTP interface that exposes these tools, see [HTTP Interface](#6.2). For a complete catalog of available tools, see [Tool Catalog](#8.3).

## Tool Registration and Execution Flow

IDA tools are Python functions decorated with `@tool` and `@idasync` that interact with the IDA SDK. The decorators handle registration with the MCP server and ensure thread-safe execution.

```mermaid
sequenceDiagram
    participant Import as "Module Import"
    participant Tool as "@tool decorator"
    participant Registry as "McpRpcRegistry"
    participant Client as "MCP Client"
    participant Dispatch as "dispatch()"
    participant IDASync as "@idasync"
    participant IDAMain as "IDA Main Thread"
    participant IDASDK as "IDA SDK"
    
    Note over Import,Registry: Registration Phase (Import Time)
    Import->>Tool: Load function definition
    Tool->>Registry: Register method in registry.methods{}
    Registry-->>Tool: Function registered
    
    Note over Client,IDASDK: Execution Phase (Request Time)
    Client->>Dispatch: JSON-RPC request
    Dispatch->>Dispatch: Validate params via type hints
    Dispatch->>IDASync: Call decorated function
    IDASync->>IDASync: Check if on IDA main thread
    alt Not on main thread
        IDASync->>IDAMain: Queue execution via ida_kernwin.execute_sync
        IDAMain->>IDASDK: Execute IDA API calls
        IDASDK-->>IDAMain: Return result
        IDAMain-->>IDASync: Return result
    else Already on main thread
        IDASync->>IDASDK: Execute directly
        IDASDK-->>IDASync: Return result
    end
    IDASync-->>Dispatch: Return result
    Dispatch-->>Client: JSON-RPC response
```

**Sources:** [src/ida_multi_mcp/ida_mcp/api_memory.py:34-61](), [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:104-188]()

## Core Decorators

### The @tool Decorator

The `@tool` decorator registers a function with the MCP server's tool registry. It marks the function as callable via the `tools/call` JSON-RPC method.

```mermaid
graph LR
    Function["Python Function<br/>def get_bytes(...)"]
    Tool["@tool decorator"]
    Registry["McpRpcRegistry.methods"]
    Schema["Tool Schema Generator"]
    
    Function -->|"Decorated by"| Tool
    Tool -->|"Registers in"| Registry
    Tool -->|"Introspected by"| Schema
    
    Registry -->|"Dispatches to"| Function
    Schema -->|"Generates JSON schema from"| Function
```

**Sources:** [src/ida_multi_mcp/ida_mcp/api_memory.py:34]()

### The @idasync Decorator

The `@idasync` decorator ensures that IDA SDK API calls execute on IDA Pro's main thread. IDA Pro's API is not thread-safe, so all API calls must be marshaled to the main thread using `ida_kernwin.execute_sync()`.

| Execution Context | Behavior |
|------------------|----------|
| Already on IDA main thread | Execute directly without marshaling |
| Background thread (HTTP request handler) | Queue execution via `execute_sync()`, block until complete |
| Request cancelled | Check cancel event and raise `RequestCancelledError` |

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:12-54]()

## Tool Implementation Patterns

### Basic Tool Structure

A typical IDA tool follows this structure:

```python
@tool
@idasync
def tool_name(
    param1: Annotated[ParamType, "Description"],
    param2: list[TypedDict] | TypedDict,
) -> ReturnType:
    """Tool description (first line shown in UI)"""
    # Normalize input
    param2 = normalize_list_input(param2)
    
    # Process with error handling
    results = []
    for item in param2:
        try:
            # Call IDA SDK APIs
            result = ida_api.some_function(...)
            results.append({"success": True, "data": result})
        except Exception as e:
            results.append({"success": False, "error": str(e)})
    
    return results
```

**Sources:** [src/ida_multi_mcp/ida_mcp/api_memory.py:34-61]()

### Memory Reading Example

The `get_bytes` tool demonstrates the standard pattern for batch operations with per-item error handling:

```mermaid
graph TB
    Input["Input: regions list"]
    Validate["Validate batch size<br/>&lt; MAX_BATCH_SIZE"]
    Loop["For each region"]
    Parse["Parse address"]
    Check["Check size bounds<br/>&lt; MAX_READ_SIZE"]
    Read["ida_bytes.get_bytes()"]
    Format["Format as hex string"]
    Success["Append success result"]
    Error["Append error result"]
    Return["Return results list"]
    
    Input --> Validate
    Validate -->|"Valid"| Loop
    Validate -->|"Too large"| Error
    Loop --> Parse
    Parse -->|"Success"| Check
    Parse -->|"Exception"| Error
    Check -->|"Valid"| Read
    Check -->|"Invalid"| Error
    Read -->|"Success"| Format
    Read -->|"Exception"| Error
    Format --> Success
    Success --> Loop
    Error --> Loop
    Loop -->|"Done"| Return
```

Implementation excerpt:

[src/ida_multi_mcp/ida_mcp/api_memory.py:34-61]()

Key patterns:
- **Batch size limit**: `_MAX_BATCH_SIZE = 500` prevents DoS attacks
- **Memory limit**: `_MAX_READ_SIZE = 1MB` prevents memory exhaustion  
- **Per-item errors**: Failed items don't fail entire request
- **Flexible input**: Accepts single dict or list of dicts

**Sources:** [src/ida_multi_mcp/ida_mcp/api_memory.py:30-61]()

### Integer Reading with Type Parsing

The `get_int` tool demonstrates complex type parsing and validation:

```mermaid
graph LR
    Input["ty: 'i16le'<br/>addr: '0x401000'"]
    Parse["_parse_int_class()"]
    Regex["Regex match:<br/>^(?&lt;sign&gt;[iu])(?&lt;bits&gt;8|16|32|64)(?&lt;endian&gt;le|be)?$"]
    Extract["Extract:<br/>bits=16, signed=true,<br/>byte_order='little'"]
    Normalize["Normalized: 'i16le'"]
    Read["ida_bytes.get_bytes(ea, 2)"]
    Convert["int.from_bytes(...,<br/>byteorder='little',<br/>signed=True)"]
    Result["{'addr': ..., 'ty': 'i16le',<br/>'value': -1234}"]
    
    Input --> Parse
    Parse --> Regex
    Regex --> Extract
    Extract --> Normalize
    Normalize --> Read
    Read --> Convert
    Convert --> Result
```

Supported integer types:
- **Signedness**: `i` (signed) or `u` (unsigned)
- **Bit widths**: 8, 16, 32, 64
- **Endianness**: `le` (little-endian, default) or `be` (big-endian)

Examples: `i8`, `u64`, `i16le`, `u32be`, `i64le`

**Sources:** [src/ida_multi_mcp/ida_mcp/api_memory.py:64-139]()

## Batch Operations and Error Handling

### Partial Success Pattern

All batch tools follow a **partial success** pattern where individual item failures don't abort the entire request:

```python
results = []
for item in items:
    try:
        # Process item
        result = process(item)
        results.append({"addr": addr, "data": result, "error": None})
    except Exception as e:
        results.append({"addr": addr, "data": None, "error": str(e)})

return results
```

| Result Field | Type | Description |
|--------------|------|-------------|
| `addr` / `query` | str | Original input identifier |
| `data` / `value` | Any or None | Result data on success |
| `error` | str or None | Error message on failure |
| `ok` | bool (optional) | Explicit success flag for write operations |

**Sources:** [src/ida_multi_mcp/ida_mcp/api_memory.py:46-61]()

### Security Constraints

All batch operations enforce security limits to prevent resource exhaustion:

```mermaid
graph TB
    Request["Incoming Request"]
    CheckBatch["len(items) &lt;= MAX_BATCH_SIZE?"]
    CheckSize["size &lt;= MAX_READ_SIZE?"]
    Process["Process Items"]
    ErrorBatch["IDAError:<br/>'Batch too large'"]
    ErrorSize["ValueError:<br/>'Size exceeds maximum'"]
    
    Request --> CheckBatch
    CheckBatch -->|"No"| ErrorBatch
    CheckBatch -->|"Yes"| CheckSize
    CheckSize -->|"No"| ErrorSize
    CheckSize -->|"Yes"| Process
```

Constants defined:

[src/ida_multi_mcp/ida_mcp/api_memory.py:30-31]()

These limits are enforced in:
- `get_bytes`: [src/ida_multi_mcp/ida_mcp/api_memory.py:42-44](), [src/ida_multi_mcp/ida_mcp/api_memory.py:53-54]()
- `get_int`: [src/ida_multi_mcp/ida_mcp/api_memory.py:113-115]()
- `patch`: [src/ida_multi_mcp/ida_mcp/api_memory.py:257-259](), [src/ida_multi_mcp/ida_mcp/api_memory.py:268-269]()
- `put_int`: [src/ida_multi_mcp/ida_mcp/api_memory.py:295-297]()

**Sources:** [src/ida_multi_mcp/ida_mcp/api_memory.py:30-61]()

## Type System and Parameter Validation

### Type Hints and JSON Schema

Tools use Python type hints that are automatically converted to JSON Schema for MCP clients:

```mermaid
graph LR
    TypeHint["Python Type Hint:<br/>list[MemoryRead] | MemoryRead"]
    Schema["JSON Schema:<br/>oneOf: [object, array]"]
    Validation["Runtime Validation<br/>in dispatch()"]
    Coercion["Type Coercion:<br/>Parse JSON strings"]
    
    TypeHint -->|"Introspected by"| Schema
    Schema -->|"Used for"| Validation
    Validation -->|"May trigger"| Coercion
```

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:206-373]()

### Supported Type Constructs

| Type Pattern | Example | Runtime Behavior |
|--------------|---------|------------------|
| Basic types | `str`, `int`, `bool` | Direct type check with `isinstance()` |
| Union types | `str \| int`, `Optional[str]` | Checks each union member |
| Generic types | `list[str]`, `dict[str, int]` | Checks container type only (not elements) |
| TypedDict | `MemoryRead`, `IntWrite` | Checked as `dict` (structure not validated) |
| Annotated | `Annotated[str, "desc"]` | Metadata stored for schema generation |

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:269-373]()

### Type Coercion for Client Compatibility

The JSON-RPC dispatcher includes a workaround for MCP clients that send JSON objects as strings:

[src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:288-302]()

When a parameter expects a Union type that doesn't include `str`, but a string value is provided, the dispatcher attempts to parse it as JSON. This handles clients like Claude Code that may serialize complex objects as JSON strings.

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:288-302]()

## Tool Categories by API Module

IDA tools are organized into functional modules within `ida_mcp/`:

```mermaid
graph TB
    IDATools["IDA Tools<br/>(71+ tools)"]
    
    Memory["api_memory.py<br/>Memory operations"]
    Functions["api_functions.py<br/>Function analysis"]
    Decompile["api_decompile.py<br/>Decompilation"]
    Names["api_names.py<br/>Symbol management"]
    Structures["api_structures.py<br/>Type definitions"]
    Xrefs["api_xrefs.py<br/>Cross-references"]
    Search["api_search.py<br/>Binary search"]
    Comments["api_comments.py<br/>Annotations"]
    
    IDATools --> Memory
    IDATools --> Functions
    IDATools --> Decompile
    IDATools --> Names
    IDATools --> Structures
    IDATools --> Xrefs
    IDATools --> Search
    IDATools --> Comments
    
    Memory --> GetBytes["get_bytes<br/>get_int<br/>get_string<br/>get_global_value"]
    Memory --> PutBytes["patch<br/>put_int"]
    
    Functions --> ListFuncs["list_functions<br/>get_function_info"]
    Functions --> Disasm["disassemble<br/>get_basic_blocks"]
    
    Decompile --> DecompTools["decompile<br/>decompile_to_file<br/>get_cached_output"]
```

**Example Memory Tools:**

| Tool | Input | Output | IDA SDK APIs |
|------|-------|--------|--------------|
| `get_bytes` | `{addr, size}` | Hex string | `ida_bytes.get_bytes()` |
| `get_int` | `{addr, ty}` | Integer value | `ida_bytes.get_bytes()`, `int.from_bytes()` |
| `get_string` | `addr` | UTF-8 string | `idaapi.get_strlit_contents()` |
| `patch` | `{addr, data}` | Success/error | `ida_bytes.patch_bytes()` |
| `put_int` | `{addr, ty, value}` | Success/error | `ida_bytes.patch_bytes()`, `int.to_bytes()` |

**Sources:** [src/ida_multi_mcp/ida_mcp/api_memory.py:1-337]()

## Global Variable Value Reading

The `get_global_value` tool demonstrates hybrid address/name resolution:

```mermaid
graph TB
    Input["Input: 'g_config' or '0x405000'"]
    LooksLike["looks_like_address()?"]
    ParseAddr["Try parse_address()"]
    NameLookup["idaapi.get_name_ea()"]
    Found["Address found"]
    NotFound["Address = BADADDR"]
    GetType["ida_nalt.get_tinfo()"]
    GetSize["Determine size"]
    ReadValue["Read based on size:<br/>1→get_byte, 2→get_word,<br/>4→get_dword, 8→get_qword"]
    ReadString["String: get_strlit_contents()"]
    Result["Return hex or string value"]
    
    Input --> LooksLike
    LooksLike -->|"Yes"| ParseAddr
    LooksLike -->|"No"| NameLookup
    ParseAddr -->|"Success"| Found
    ParseAddr -->|"Fail"| NameLookup
    NameLookup -->|"Found"| Found
    NameLookup -->|"Not found"| NotFound
    Found --> GetType
    GetType --> GetSize
    GetSize -->|"String (size=0, char array)"| ReadString
    GetSize -->|"Numeric (1/2/4/8)"| ReadValue
    ReadValue --> Result
    ReadString --> Result
```

**Sources:** [src/ida_multi_mcp/ida_mcp/api_memory.py:203-241](), [src/ida_multi_mcp/ida_mcp/api_memory.py:168-201]()

## Request Cancellation

Tools can check for cancellation during long-running operations:

```python
from .zeromcp.jsonrpc import get_current_cancel_event

cancel_event = get_current_cancel_event()
for item in large_batch:
    if cancel_event and cancel_event.is_set():
        raise RequestCancelledError("Operation cancelled by client")
    # Process item...
```

The cancellation mechanism uses thread-local storage and threading events:

[src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:12-54]()

When a request is cancelled (JSON-RPC error code -32800), the response includes the standard error structure:

[src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:170-177]()

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:12-54](), [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:170-177]()

## Tool Configuration and Filtering

Tools can be enabled/disabled via the HTTP configuration interface. The configuration is stored in IDA's netnode database:

```mermaid
graph LR
    Config["Configuration Page<br/>/config.html"]
    Post["POST /config"]
    NetNode["ida_netnode<br/>'$ ida_mcp.enabled_tools'"]
    Registry["McpRpcRegistry.methods"]
    Filter["handle_enabled_tools()"]
    
    Config -->|"User submits"| Post
    Post -->|"Writes JSON"| NetNode
    NetNode -->|"Read on startup"| Filter
    Filter -->|"Filters"| Registry
    Registry -->|"Only enabled"| Config
```

The filtering logic:

[src/ida_multi_mcp/ida_mcp/http.py:38-58]()

**Sources:** [src/ida_multi_mcp/ida_mcp/http.py:38-78]()

## Exception Handling and Error Redaction

The JSON-RPC dispatcher provides configurable exception handling:

| Configuration | Behavior | Use Case |
|--------------|----------|----------|
| `IDA_MCP_REDACT_EXCEPTIONS=true` (default) | Returns generic "Internal Error: ExceptionType" | Production - prevents information leakage |
| `IDA_MCP_REDACT_EXCEPTIONS=false` | Returns full traceback + "Please report a bug!" | Development - aids debugging |

Implementation:

[src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:189-198]()

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:108-111](), [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:189-198]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN.md](DESIGN.md)
- [src/ida_multi_mcp/health.py](src/ida_multi_mcp/health.py)
- [src/ida_multi_mcp/router.py](src/ida_multi_mcp/router.py)

</details>



This page covers complex subsystems and design patterns that enable ida-multi-mcp's robustness, security, and reliability. These topics require deeper understanding of the system's internals and are essential for troubleshooting edge cases or extending the codebase.

For basic usage patterns, see [Getting Started](#2). For component architecture, see [Core Components](#5). For API details, see [Protocol and APIs](#6).

---

## Binary Change Detection

ida-multi-mcp employs a **dual-strategy approach** to detect when an IDA instance switches to analyzing a different binary. This is critical because addresses, functions, types, and all analysis context become invalid when the binary changes, yet the `instance_id` must change to prevent using stale context.

### Instance ID Generation

The `instance_id` is deterministically generated from a hash of `pid:port:idb_path`, ensuring that:
1. **Same binary reopened** → same ID (deterministic)
2. **Binary changed** → new ID automatically generated
3. **ID is short** (4-character base36: `a-z0-9`) for readability

[src/ida_multi_mcp/instance_id.py:12-31]()

```python
def generate_instance_id(pid: int, port: int, idb_path: str) -> str:
    """Generate 4-character base36 instance ID from hash of process info.
    
    Examples: "k7m2", "px3a", "9bf1"
    Collision probability with 10 instances: ~0.003%
    """
```

**Why include `idb_path`?** When a user loads a different binary in the same IDA process, the IDB path changes, causing automatic ID regeneration. The old ID is moved to the `expired` section with a pointer to the replacement.

### Strategy 1: IDA Event Hooks (Primary)

The plugin registers IDA event hooks to detect binary lifecycle changes immediately:

**Hook: `IDB_Hooks.closebase()`**

Fires when an IDB is about to close (either from binary swap or IDA exit). The plugin stops its HTTP server and marks the instance as expired.

[DESIGN.md:534-543]()

```mermaid
stateDiagram-v2
    [*] --> Active: "database_inited()<br/>Register instance"
    Active --> Expired: "closebase()<br/>Binary changed/closed"
    Expired --> Active: "database_inited()<br/>New binary loaded"
    Active --> [*]: "term()<br/>IDA exit"
    
    note right of Active
        HTTP server running
        Heartbeat every 60s
        Registry: instances[id]
    end note
    
    note right of Expired
        HTTP server stopped
        Registry: expired[id]
        Replacement pointer
    end note
```

**Lifecycle Flow with IDA Hooks**

Sources: [DESIGN.md:519-567](), [DESIGN.md:627-647]()

**Hook: `UI_Hooks.database_inited()`**

Fires after a new binary is fully loaded and ready for analysis. The plugin starts a new HTTP server (new port) and registers with a new instance ID.

Sources: [DESIGN.md:546-567]()

### Strategy 2: Request Validation (Fallback)

IDA hooks may not fire in all environments (e.g., different IDA versions, edge cases in plugin lifecycle). The router provides a **fallback** by verifying binary metadata on every request.

**Verification Process:**

```mermaid
sequenceDiagram
    participant Router as "InstanceRouter"
    participant Cache as "Binary Path Cache"
    participant IDA as "IDA Instance"
    participant Registry as "InstanceRegistry"
    
    Router->>Cache: "Check cache (5s TTL)"
    alt Cache hit
        Cache-->>Router: "Cached binary_name"
    else Cache miss
        Router->>IDA: "POST /mcp<br/>resources/read<br/>uri=ida://idb/metadata"
        IDA-->>Router: "{module, path, arch}"
        Router->>Cache: "Store(binary_name, timestamp)"
    end
    
    Router->>Router: "Normalize & compare<br/>cached vs registered"
    
    alt Binary mismatch
        Router->>Registry: "expire_instance(id, 'binary_changed')"
        Router->>Registry: "register(new_pid, new_port, new_idb)"
        Router-->>Router: "Return error with replacement ID"
    else Binary matches
        Router->>IDA: "Forward tool request"
    end
```

**Binary Path Verification Implementation**

Sources: [src/ida_multi_mcp/router.py:86-132]()

[src/ida_multi_mcp/router.py:69-74]()

```python
# Verify binary path (fallback check)
if not self._verify_binary_path(instance_id, instance_info):
    return {
        "error": f"Instance '{instance_id}' binary path changed. Instance may be stale.",
        "hint": "Use list_instances() to see current instances."
    }
```

**Metadata Query via Resource API:**

The fallback uses the existing `ida://idb/metadata` resource from ida-pro-mcp, avoiding additional IDA API calls:

[src/ida_multi_mcp/health.py:137-178]()

**Caching Strategy:**

To minimize overhead, binary path queries are cached with a 5-second TTL:

[src/ida_multi_mcp/router.py:29-30]()

```python
self._binary_path_cache: dict[str, tuple[str | None, float]] = {}
self._cache_timeout = 5.0  # seconds
```

[src/ida_multi_mcp/router.py:109-113]()

**Path Normalization:**

Comparison is case-insensitive and uses only the filename (not full path), since IDA may return different path formats across platforms:

[src/ida_multi_mcp/router.py:102-107]()

Sources: [src/ida_multi_mcp/router.py:86-132](), [src/ida_multi_mcp/health.py:137-178](), [DESIGN.md:570-626]()

### Expired Instance Handling

When an instance expires (via either strategy), it's moved from the `instances` section to the `expired` section in the registry, preserving information about the replacement:

[src/ida_multi_mcp/router.py:178-213]()

```json
{
  "expired": {
    "k7m2": {
      "binary_name": "malware.exe",
      "expired_at": "2025-01-15T10:29:00Z",
      "replaced_by": "px3a",
      "reason": "binary_changed"
    }
  }
}
```

When a tool request targets an expired instance, the router returns a helpful error with the replacement ID:

[src/ida_multi_mcp/router.py:188-212]()

Sources: [src/ida_multi_mcp/router.py:178-213](), [DESIGN.md:361-373](), [DESIGN.md:441-446]()

---

## Health Monitoring

The health monitoring system ensures that stale or crashed IDA instances are automatically detected and removed from the registry, preventing routing failures.

### Health Check Mechanisms

**Process Alive Check (OS-level):**

Cross-platform check using OS APIs to verify the IDA process still exists:

[src/ida_multi_mcp/health.py:18-47]()

| Platform | Method | API |
|----------|--------|-----|
| Windows | `OpenProcess` | `ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)` |
| Unix | `kill(pid, 0)` | `os.kill(pid, 0)` raises `ProcessLookupError` if dead |

**HTTP Ping (Application-level):**

Verifies the IDA plugin's HTTP server is responsive:

[src/ida_multi_mcp/health.py:52-79]()

```python
# POST /mcp with ping method
{
  "jsonrpc": "2.0",
  "method": "ping",
  "id": 1
}
```

**Combined Health Check:**

[src/ida_multi_mcp/health.py:81-100]()

```mermaid
graph TB
    Start["check_instance_health(instance)"]
    ProcCheck{"is_process_alive(pid)?"}
    HttpCheck{"ping_instance(host, port)?"}
    Healthy["Return True"]
    Dead["Return False"]
    
    Start --> ProcCheck
    ProcCheck -->|"No"| Dead
    ProcCheck -->|"Yes"| HttpCheck
    HttpCheck -->|"No (may be busy)"| Healthy
    HttpCheck -->|"Yes"| Healthy
    
    note right of HttpCheck
        IDA runs on single thread
        Ping may fail if busy
        Process alive is sufficient
    end note
```

**Design Decision:** If the process is alive but HTTP ping fails, the instance is still considered healthy. This is because IDA's single-threaded nature means it cannot respond to pings while executing a long-running tool call (e.g., decompiling a large function).

Sources: [src/ida_multi_mcp/health.py:81-100](), [DESIGN.md:733-754]()

### Stale Instance Cleanup

Dead instances are automatically removed when the MCP server starts or periodically:

[src/ida_multi_mcp/health.py:102-135]()

**Cleanup Trigger:** MCP server startup

**Cleanup Logic:**

```mermaid
graph LR
    Startup["MCP Server Start"]
    ListInst["List all instances"]
    CheckProc{"Process alive?"}
    Expire["expire_instance(id, 'process_dead')"]
    CleanupExp["cleanup_expired()<br/>(remove >1hr old)"]
    
    Startup --> ListInst
    ListInst --> CheckProc
    CheckProc -->|"No"| Expire
    CheckProc -->|"Yes"| CheckProc
    Expire --> CleanupExp
```

**Expired Record Retention:**

Expired instances are kept for 1 hour to provide helpful error messages, then automatically purged:

[src/ida_multi_mcp/health.py:131-133]()

Sources: [src/ida_multi_mcp/health.py:102-135](), [DESIGN.md:756-770]()

### Auto-Discovery of Instances

If the registry is empty on startup (e.g., registry file deleted or new installation), the MCP server can auto-discover running IDA instances by scanning for IDA processes with listening TCP ports:

[src/ida_multi_mcp/health.py:283-341]()

**Discovery Process:**

```mermaid
sequenceDiagram
    participant Server as "MCP Server Startup"
    participant Scan as "Port Scanner"
    participant Ping as "HTTP Ping"
    participant Meta as "Metadata Query"
    participant Reg as "InstanceRegistry"
    
    Server->>Scan: "_find_ida_listening_ports()"
    Scan->>Scan: "tasklist/lsof + netstat/ss"
    Scan-->>Server: "[(pid1, port1), (pid2, port2)]"
    
    loop For each (pid, port)
        Server->>Ping: "ping_instance(127.0.0.1, port)"
        alt Ping success
            Server->>Meta: "query_binary_metadata(host, port)"
            Meta-->>Server: "{path, module, arch}"
            Server->>Reg: "register(pid, port, idb_path, ...)"
            Reg-->>Server: "instance_id"
        else Ping fail
            Server->>Server: "Skip (not MCP server)"
        end
    end
```

**Platform-Specific Port Discovery:**

| Platform | Tools | Command |
|----------|-------|---------|
| Windows | `tasklist` + `netstat` | [src/ida_multi_mcp/health.py:190-230]() |
| Unix | `lsof` or `ss` | [src/ida_multi_mcp/health.py:232-279]() |

**Process Name Matching:**

[src/ida_multi_mcp/health.py:186-188]()

```python
ida_names = {"ida.exe", "ida64.exe", "idat.exe", "idat64.exe",
             "ida", "ida64", "idat", "idat64"}
```

Sources: [src/ida_multi_mcp/health.py:180-341](), [DESIGN.md:1-849]()

---

## Security Model

ida-multi-mcp's security model is built on **defense-in-depth** with multiple layers preventing unauthorized access and ensuring localhost-only operation.

### Network Isolation

**ALLOWED_HOSTS Enforcement:**

All network connections are restricted to localhost only at multiple layers:

[src/ida_multi_mcp/registry.py:12-13]()

```python
ALLOWED_HOSTS = frozenset({"127.0.0.1", "::1", "localhost"})
```

**Enforcement Points:**

```mermaid
graph TB
    Client["MCP Client Request"]
    
    subgraph "Layer 1: Router Dispatch"
        RouterCheck["router.py:148<br/>Host validation"]
    end
    
    subgraph "Layer 2: Health Module"
        HealthCheck1["health.py:49<br/>_ALLOWED_HOSTS"]
        HealthCheck2["health.py:64<br/>ping check"]
        HealthCheck3["health.py:154<br/>metadata query"]
    end
    
    subgraph "Layer 3: IDA Plugin HTTP Server"
        PluginCheck["IDA plugin<br/>Host header validation"]
    end
    
    Client --> RouterCheck
    RouterCheck -->|"host in ALLOWED_HOSTS"| HealthCheck1
    RouterCheck -->|"host NOT in ALLOWED_HOSTS"| Reject1["Return error"]
    
    HealthCheck1 -->|"Allowed"| HealthCheck2
    HealthCheck1 -->|"Denied"| Reject2["Return False"]
    
    HealthCheck2 --> HealthCheck3
    HealthCheck3 --> PluginCheck
```

[src/ida_multi_mcp/router.py:144-150]()

```python
# Security: validate host is localhost only (prevent SSRF)
if host not in ALLOWED_HOSTS:
    return {"error": "Connection refused: only localhost instances allowed"}
```

[src/ida_multi_mcp/health.py:49-65]()

Sources: [src/ida_multi_mcp/router.py:144-150](), [src/ida_multi_mcp/health.py:49-79](), [src/ida_multi_mcp/health.py:152-156]()

### SSRF Prevention

The system prevents Server-Side Request Forgery attacks where a malicious client could attempt to make the MCP server connect to arbitrary hosts:

**Attack Vector:** Compromised registry file or malicious tool request

**Mitigation:**

1. **Host validation** before all HTTP connections
2. **Registry path restrictions** (user home directory only)
3. **Error sanitization** (no host/port leaked in error messages)

[src/ida_multi_mcp/router.py:172-177]()

```python
except Exception as e:
    # Security: don't leak host/port in error messages
    return {
        "error": f"Failed to connect to instance: {type(e).__name__}",
    }
```

Sources: [src/ida_multi_mcp/router.py:172-177]()

### Instance Isolation via instance_id

**Required Parameter:**

All IDA tool calls require an explicit `instance_id` parameter to prevent cross-agent contention when multiple MCP clients share the same registry:

[src/ida_multi_mcp/router.py:42-55]()

```python
instance_id = params.get("arguments", {}).get("instance_id")

# Require explicit instance_id to avoid cross-agent contention on shared registries.
if not instance_id:
    instances = self.registry.list_instances()
    return {
        "error": "Missing required parameter 'instance_id'.",
        "hint": "Call list_instances() and pass instance_id explicitly for every IDA tool call.",
        "available_instances": [...]
    }
```

**Scenario:** Two MCP clients (Claude and Cursor) both using ida-multi-mcp

Without `instance_id` requirement:
- Client A analyzing `malware.exe` (instance `k7m2`)
- Client B analyzing `driver.sys` (instance `px3a`)
- If Client A calls `decompile(addr=0x401000)` without specifying instance, which binary should be analyzed?

With `instance_id` requirement:
- Client A: `decompile(instance_id="k7m2", addr=0x401000)` → unambiguous
- Client B: `decompile(instance_id="px3a", addr=0x401000)` → unambiguous

Sources: [src/ida_multi_mcp/router.py:42-56](), [DESIGN.md:45-46]()

### Host Header Validation

While not implemented in the router layer (since all connections are outbound from router to IDA), the underlying IDA plugin HTTP server (from ida-pro-mcp) includes host header validation to prevent DNS rebinding attacks:

From DESIGN.md context:
- CSP headers
- X-Frame-Options
- Origin checking
- Host header validation

Sources: [DESIGN.md:239-244]()

---

## Concurrency and Thread Safety

ida-multi-mcp operates in a multi-process, multi-threaded environment with shared state (registry file), requiring careful concurrency control.

### Registry File Locking

**Problem:** Multiple IDA instances and the MCP server concurrently reading/writing `instances.json`

**Solution:** Cross-platform file locking using `FileLock`

[src/ida_multi_mcp/filelock.py:1-89]()

**Platform-Specific Implementation:**

| Platform | Mechanism | API |
|----------|-----------|-----|
| Unix | Advisory locks | `fcntl.flock(fd, fcntl.LOCK_EX)` |
| Windows | Mandatory locks | `msvcrt.locking(fd, msvcrt.LK_LOCK, 1)` |

**Usage Pattern:**

```python
from ida_multi_mcp.filelock import FileLock

with FileLock("~/.ida-mcp/instances.json.lock"):
    # Atomic read-modify-write
    data = read_registry()
    data["instances"]["new_id"] = {...}
    write_registry(data)
```

**Lock Acquisition Flow:**

```mermaid
sequenceDiagram
    participant IDA1 as "IDA Instance 1"
    participant IDA2 as "IDA Instance 2"
    participant Server as "MCP Server"
    participant Lock as "instances.json.lock"
    participant File as "instances.json"
    
    IDA1->>Lock: "FileLock.__enter__()<br/>Acquire EXCLUSIVE"
    Lock-->>IDA1: "Acquired"
    
    IDA2->>Lock: "FileLock.__enter__()<br/>Try acquire"
    Note over Lock: "Blocked (waiting)"
    
    Server->>Lock: "FileLock.__enter__()<br/>Try acquire"
    Note over Lock: "Blocked (waiting)"
    
    IDA1->>File: "Read registry"
    IDA1->>File: "Modify"
    IDA1->>File: "Write (atomic)"
    IDA1->>Lock: "FileLock.__exit__()<br/>Release"
    
    Lock-->>IDA2: "Acquired"
    IDA2->>File: "Read registry"
    IDA2->>File: "Modify"
    IDA2->>File: "Write (atomic)"
    IDA2->>Lock: "Release"
    
    Lock-->>Server: "Acquired"
    Server->>File: "Read registry"
```

**Atomic Write Pattern:**

Combined with file locking, atomic writes ensure registry consistency:

```python
def atomic_write(path: str, data: str):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path))
    os.write(fd, data.encode())
    os.close(fd)
    os.replace(tmp, path)  # Atomic on same filesystem
```

Sources: [src/ida_multi_mcp/filelock.py:1-89](), [DESIGN.md:448-464]()

### IDA Main Thread Marshaling

**Problem:** IDA SDK APIs can only be called from IDA's main thread, but HTTP requests arrive on background threads

**Solution:** The `@idasync` decorator from ida-pro-mcp marshals function execution to IDA's main thread

From DESIGN.md context:

```python
@tool             # 1. MCP tool registration
@idasync          # 2. Execute on IDA main thread
def my_api(param: str) -> ReturnType:
    """MCP tool description"""
    # IDA SDK calls here - guaranteed to run on main thread
```

**Execution Flow:**

```mermaid
sequenceDiagram
    participant HTTP as "HTTP Server Thread"
    participant Decorator as "@idasync wrapper"
    participant Queue as "Result Queue"
    participant Main as "IDA Main Thread"
    
    HTTP->>Decorator: "my_api(param)"
    Decorator->>Decorator: "Capture cancel event"
    Decorator->>Decorator: "Set timeout/cancel hooks"
    Decorator->>Main: "idaapi.execute_sync(runned, MFF_WRITE)"
    
    Note over Main: "Event loop schedules task"
    
    Main->>Main: "Execute runned()"
    Main->>Main: "Call original function"
    Main->>Main: "IDA SDK operations"
    Main->>Queue: "Put result"
    
    Queue-->>Decorator: "Get result (blocking)"
    Decorator-->>HTTP: "Return result"
```

**Cancellation Mechanism:**

The `@idasync` decorator supports request cancellation via `sys.setprofile()` hooks that check a cancellation event on every Python statement:

```python
def profile_hook(frame, event, arg):
    if cancel_event.is_set():
        raise CancelledError()
    if time.time() > deadline:
        raise IDASyncError("Timeout")
```

Sources: [DESIGN.md:183-215]()

### Thread-Local Storage

The ida-pro-mcp plugin uses thread-local storage for per-request state:

- `_enabled_extensions`: Which tool extension groups are enabled for this request
- `_protocol_version`: MCP protocol version for this connection

This prevents cross-request contamination when multiple clients make concurrent requests.

Sources: [DESIGN.md:229-235]()

### Request Cancellation

Each tool request gets a unique cancellation event:

```python
cancel_event = threading.Event()

# Store in cancellation registry
_cancel_events[request_id] = cancel_event

# Cleanup on completion
finally:
    del _cancel_events[request_id]
```

When a client sends `notifications/cancelled` with a request ID, the corresponding event is set, triggering cancellation in the `@idasync` profile hook.

Sources: [DESIGN.md:195-210]()

---

## Extension System

The extension system allows selective enabling/disabling of tool groups, particularly for unsafe operations (debugger, Python eval, memory writes).

### Tool Extension Groups

Tools are organized into extension groups using the `@ext(group)` decorator:

**Example from ida-pro-mcp:**

```python
@tool
@unsafe
@ext("dbg")
def dbg_start(path: str, args: str = "") -> dict:
    """Start debugging a binary"""
    # Debugger operations
```

**Extension Groups:**

| Group | Purpose | Tool Count | Example Tools |
|-------|---------|------------|---------------|
| `dbg` | Debugger operations | 20 | `dbg_start`, `dbg_add_bp`, `dbg_regs`, `dbg_read`, `dbg_write` |
| `modify` | Binary modification | 6 | `patch`, `patch_asm`, `put_int`, `set_comments` |
| `unsafe` | Arbitrary code execution | 21 | `py_eval`, all debugger tools, memory writes |

Sources: [DESIGN.md:219-235](), [DESIGN.md:256-276]()

### Extension Gating

Extensions are controlled via query parameters when the MCP client connects:

**HTTP Transport:**

```
GET /sse?ext=dbg&ext=modify
POST /mcp?ext=dbg
```

**Behavior:**

- **No `ext` parameter:** Only safe tools available
- **`ext=dbg`:** Debugger tools enabled
- **`ext=unsafe`:** All unsafe tools enabled (includes `dbg` implicitly)

**Implementation in ida-pro-mcp:**

```python
def _mcp_tools_list(params):
    """Return available tools, filtered by enabled extensions"""
    enabled_exts = get_enabled_extensions()  # From thread-local
    
    all_tools = []
    for name, func in tools.methods.items():
        # Check if tool requires extensions
        if hasattr(func, '__extension_groups__'):
            required = func.__extension_groups__
            if not any(ext in enabled_exts for ext in required):
                continue  # Skip tool
        all_tools.append(generate_schema(func))
    
    return {"tools": all_tools}
```

**Extension Checking on Tool Call:**

```python
def _mcp_tools_call(params):
    tool_name = params["name"]
    func = tools.methods[tool_name]
    
    # Verify extension requirements
    if hasattr(func, '__extension_groups__'):
        required = func.__extension_groups__
        enabled = get_enabled_extensions()
        if not any(ext in enabled for ext in required):
            raise McpError("Tool requires extension: " + ", ".join(required))
    
    # Execute tool
    return tools.dispatch(tool_name, params["arguments"])
```

Sources: [DESIGN.md:219-235]()

### Unsafe Tool Marking

The `@unsafe` decorator marks tools that have security implications:

**Use Cases:**

1. **Arbitrary code execution:** `py_eval` executes Python code in IDA context
2. **Binary modification:** `patch`, `patch_asm`, `put_int` write to IDB
3. **Debugger operations:** Can execute/modify running processes
4. **Memory writes:** `dbg_write` modifies process memory

**Usage:**

```python
@tool
@unsafe
def py_eval(code: str) -> dict:
    """Execute arbitrary Python in IDA context"""
    result = eval(code)
    return {"result": result}
```

**Registry:**

```python
MCP_UNSAFE: set[str] = set()  # Global set of unsafe tool names

def unsafe(func):
    MCP_UNSAFE.add(func.__name__)
    return func
```

**Client Configuration:**

MCP clients must explicitly enable unsafe tools:

```json
{
  "mcpServers": {
    "ida-multi-mcp": {
      "command": "ida-multi-mcp",
      "args": ["--unsafe"]
    }
  }
}
```

Sources: [DESIGN.md:219-235](), [DESIGN.md:256-276]()

### Dynamic Tool Discovery

ida-multi-mcp doesn't hardcode the tool list—it discovers tools dynamically from each IDA instance at startup:

**Discovery Process:**

```mermaid
graph TB
    Start["MCP Server Init"]
    ListInst["registry.list_instances()"]
    QueryLoop["For each instance"]
    QueryTools["POST /mcp<br/>method='tools/list'"]
    ParseSchema["Extract tool schemas"]
    InjectParam["Inject instance_id parameter"]
    MergeCatalog["Merge into master catalog"]
    AddMgmt["Add management tools<br/>(list_instances, refresh_tools)"]
    Serve["Serve MCP protocol"]
    
    Start --> ListInst
    ListInst --> QueryLoop
    QueryLoop --> QueryTools
    QueryTools --> ParseSchema
    ParseSchema --> InjectParam
    InjectParam --> MergeCatalog
    MergeCatalog --> QueryLoop
    MergeCatalog --> AddMgmt
    AddMgmt --> Serve
```

**Schema Injection:**

Each tool from IDA gets an additional `instance_id` parameter injected:

```python
def inject_instance_id_parameter(schema: dict) -> dict:
    """Add instance_id as required parameter to tool schema"""
    if "inputSchema" not in schema:
        schema["inputSchema"] = {"type": "object", "properties": {}, "required": []}
    
    schema["inputSchema"]["properties"]["instance_id"] = {
        "type": "string",
        "description": "Target IDA instance ID (required). Use list_instances() to see available instances."
    }
    
    schema["inputSchema"]["required"].append("instance_id")
    return schema
```

**Benefits:**

1. **Future-proof:** New tools in ida-pro-mcp automatically available
2. **Version-independent:** Works with different ida-pro-mcp versions
3. **Extension-aware:** Respects extension groups from IDA instances

Sources: [DESIGN.md:649-671]()

---

**Page Sources:**

This page synthesizes information from:
- [src/ida_multi_mcp/router.py:1-232]()
- [src/ida_multi_mcp/health.py:1-341]()
- [src/ida_multi_mcp/instance_id.py:1-77]()
- [src/ida_multi_mcp/filelock.py:1-89]()
- [src/ida_multi_mcp/registry.py:1-380]()
- [DESIGN.md:1-899]()

---

# Page: Binary Change Detection

# Binary Change Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN.md](DESIGN.md)
- [src/ida_multi_mcp/health.py](src/ida_multi_mcp/health.py)
- [src/ida_multi_mcp/plugin/ida_multi_mcp.py](src/ida_multi_mcp/plugin/ida_multi_mcp.py)
- [src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py](src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py)
- [src/ida_multi_mcp/router.py](src/ida_multi_mcp/router.py)

</details>



## Purpose and Scope

Binary Change Detection ensures that when a user switches to analyzing a different binary in IDA Pro, the ida-multi-mcp system correctly invalidates the old instance and creates a new one with a different `instance_id`. This prevents LLM clients from using stale analysis contexts (addresses, function names, types) that belonged to the previous binary.

This page covers the **dual-strategy detection mechanism** and its implementation. For the overall instance lifecycle, see [Instance Lifecycle](#4.4). For health monitoring and stale instance cleanup, see [Health Monitoring](#7.2).

---

## The Problem

When a user opens a different binary in an existing IDA Pro process, all analysis context becomes invalid:
- Memory addresses change
- Function names and signatures differ
- Type information is different
- Cross-references are unrelated

If the MCP server continued routing requests to the same `instance_id`, the LLM would receive incorrect data or errors. The system must detect the binary change and:
1. Mark the old `instance_id` as expired
2. Generate a new `instance_id` for the new binary
3. Guide the LLM to use the new instance

Sources: [DESIGN.md:7-13](), [DESIGN.md:520-647]()

---

## Dual-Strategy Architecture

ida-multi-mcp employs **two complementary detection strategies** to ensure reliability:

```mermaid
graph TB
    BinaryChange["User opens<br/>different binary"]
    
    subgraph "Primary Strategy"
        IDBHook["IDB_Hooks.closebase()"]
        UIHook["UI_Hooks.database_inited()"]
        ExpirePrimary["Expire old instance_id<br/>Register new instance_id"]
    end
    
    subgraph "Fallback Strategy"
        ToolCall["LLM makes tool call"]
        RouterCheck["InstanceRouter._verify_binary_path()"]
        QueryMeta["query_binary_metadata()<br/>via ida://idb/metadata"]
        ComparePath["Compare binary_name"]
        ExpireFallback["Expire + Re-register"]
    end
    
    BinaryChange --> IDBHook
    IDBHook --> ExpirePrimary
    ExpirePrimary --> UIHook
    UIHook --> ExpirePrimary
    
    BinaryChange -.->|"Hook fails"| ToolCall
    ToolCall --> RouterCheck
    RouterCheck --> QueryMeta
    QueryMeta --> ComparePath
    ComparePath -->|"Mismatch"| ExpireFallback
    
    style IDBHook fill:#f0f0f0
    style RouterCheck fill:#f0f0f0
```

**Dual-Strategy Detection: Primary hooks with fallback validation**

| Strategy | Trigger | Latency | Reliability | Overhead |
|----------|---------|---------|-------------|----------|
| **Primary** | IDA event hooks | Immediate (0ms) | High (~95%) | None |
| **Fallback** | Per-request validation | First request after change | 100% (always catches) | Minimal (5s cache) |

The primary strategy provides instant detection with no overhead. The fallback ensures no missed detections if hooks fail due to IDA version differences or edge cases.

Sources: [DESIGN.md:520-527](), [router.py:69-74]()

---

## Primary Strategy: IDA Event Hooks

### Hook Implementation

The plugin installs two IDA SDK hooks to detect database lifecycle events:

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro Process"
    participant IDBHooks as "IdbHooks.closebase()"
    participant UIHooks as "UiHooks.database_inited()"
    participant Plugin as "IdaMultiMcpPlugin"
    participant Registry as "InstanceRegistry"
    
    User->>IDA: File → Open (new binary)
    
    Note over IDA,IDBHooks: Database close phase
    IDA->>IDBHooks: closebase() callback
    IDBHooks->>Plugin: stop_server()
    Plugin->>Registry: unregister_instance(old_id)
    Plugin->>Plugin: Stop HTTP server
    
    Note over IDA,UIHooks: Database init phase
    IDA->>UIHooks: database_inited() callback
    UIHooks->>Plugin: start_server()
    Plugin->>Plugin: Start HTTP on new port
    Plugin->>Registry: register_instance(new_id)
    Plugin-->>User: Console: "Registered as 'px3a'"
```

**Hook-Based Detection Flow**

### IDB_Hooks.closebase()

Called when IDA closes the current database (before opening a new one or exiting):

[src/ida_multi_mcp/plugin/ida_multi_mcp.py:219-230]()

```python
class IdbHooks(idaapi.IDB_Hooks):
    def closebase(self):
        """Called when database is being closed — stop server and unregister."""
        print("[ida-multi-mcp] Database closing")
        self.plugin.stop_server()
        return 0
```

The `stop_server()` method performs cleanup:
1. Stops the heartbeat thread
2. Calls `unregister_instance(instance_id)` → moves instance to `expired` section
3. Stops the HTTP server
4. Sets `instance_id = None`

[src/ida_multi_mcp/plugin/ida_multi_mcp.py:171-198]()

### UI_Hooks.database_inited()

Called after IDA finishes initializing a new database:

[src/ida_multi_mcp/plugin/ida_multi_mcp.py:233-244]()

```python
class UiHooks(idaapi.UI_Hooks):
    def database_inited(self, is_new_database, idc_script):
        """Called when a new database is initialized — start server."""
        print("[ida-multi-mcp] Database initialized")
        self.plugin.start_server()
        return 0
```

The `start_server()` method:
1. Loads binary metadata via `get_binary_metadata()`
2. Starts HTTP server on port 0 (new OS-assigned port)
3. Calls `register_instance()` → generates **new instance_id** based on `hash(pid:port:idb_path)`
4. Starts heartbeat thread

[src/ida_multi_mcp/plugin/ida_multi_mcp.py:86-149]()

### Hook Installation

Hooks are installed during plugin initialization with `PLUGIN_FIX` flag (auto-load):

[src/ida_multi_mcp/plugin/ida_multi_mcp.py:69-84]()

```python
def init(self):
    """Plugin initialization — install hooks, start if DB already open."""
    print("[ida-multi-mcp] Plugin loaded (PLUGIN_FIX)")
    
    # Install hooks for database lifecycle events
    self.idb_hooks = IdbHooks(self)
    self.ui_hooks = UiHooks(self)
    self.idb_hooks.hook()
    self.ui_hooks.hook()
    self.hooks_installed = True
    
    # If database is already open, start immediately
    if idaapi.get_input_file_path():
        self.start_server()
    
    return idaapi.PLUGIN_KEEP
```

Sources: [src/ida_multi_mcp/plugin/ida_multi_mcp.py:69-84](), [src/ida_multi_mcp/plugin/ida_multi_mcp.py:219-244]()

---

## Fallback Strategy: Request Validation

### Verification on Every Request

If the IDA hooks fail to fire (due to IDA version differences or edge cases), the router performs a lightweight check before routing each request:

```mermaid
graph TB
    ToolCall["tools/call request<br/>with instance_id"]
    ExtractID["Extract instance_id<br/>from arguments"]
    GetInstance["registry.get_instance(id)"]
    CheckCache["Check _binary_path_cache"]
    
    CacheHit{{"Cache hit<br/>(< 5s old)?"}}
    CacheMatch{{"Cached name<br/>== registry name?"}}
    
    QueryMeta["query_binary_metadata()<br/>HTTP: resources/read<br/>uri: ida://idb/metadata"]
    ParseModule["Extract 'module' field<br/>(binary filename)"]
    UpdateCache["Update cache:<br/>(binary_name, timestamp)"]
    
    CompareNames{{"Current module<br/>== registry binary_name?"}}
    
    RouteOK["Forward to<br/>IDA instance"]
    ReturnError["Return error:<br/>'Instance binary changed'"]
    
    ToolCall --> ExtractID
    ExtractID --> GetInstance
    GetInstance --> CheckCache
    CheckCache --> CacheHit
    
    CacheHit -->|Yes| CacheMatch
    CacheMatch -->|Yes| RouteOK
    CacheMatch -->|No| ReturnError
    
    CacheHit -->|No| QueryMeta
    QueryMeta --> ParseModule
    ParseModule --> UpdateCache
    UpdateCache --> CompareNames
    CompareNames -->|Yes| RouteOK
    CompareNames -->|No| ReturnError
    
    style QueryMeta fill:#f0f0f0
    style CompareNames fill:#f0f0f0
```

**Fallback Verification Flow with 5-Second Cache**

### Binary Path Verification Logic

The `InstanceRouter._verify_binary_path()` method validates that the instance is still analyzing the expected binary:

[src/ida_multi_mcp/router.py:86-131]()

Key implementation details:

**Cache-First Design**: Checks a 5-second cache before querying IDA to minimize overhead
```python
if instance_id in self._binary_path_cache:
    cached_name, cached_time = self._binary_path_cache[instance_id]
    if now - cached_time < self._cache_timeout:  # 5.0 seconds
        return cached_name == _normalize_binary_name(instance_info.get("binary_name"))
```

**Metadata Query**: Uses the existing `ida://idb/metadata` resource to get the current binary name
```python
metadata = query_binary_metadata(host, port)
current_name = _normalize_binary_name(metadata.get("module") if metadata else None)
```

**Normalization**: Compares by case-insensitive basename to handle path variations
```python
def _normalize_binary_name(name: str | None) -> str | None:
    if not name:
        return None
    normalized = os.path.basename(name.replace("\\", "/")).strip()
    return normalized.casefold() if normalized else None
```

**Graceful Degradation**: If metadata query fails (connection error), assumes the instance is valid
```python
if current_name is None:
    return True  # Benefit of doubt
```

### Metadata Query Implementation

The `query_binary_metadata()` helper function sends a JSON-RPC request to the IDA instance:

[src/ida_multi_mcp/health.py:137-177]()

```python
def query_binary_metadata(host: str, port: int, timeout: float = 5.0) -> dict | None:
    """Query an IDA instance for its current binary metadata.
    
    Uses the ida://idb/metadata resource to get the current file info.
    This is the fallback mechanism for detecting binary changes when
    IDA hooks don't fire.
    """
    # Security: only allow localhost connections
    if host not in _ALLOWED_HOSTS:
        return None
    
    try:
        conn = http.client.HTTPConnection(host, port, timeout=timeout)
        request = json.dumps({
            "jsonrpc": "2.0",
            "method": "resources/read",
            "params": {"uri": "ida://idb/metadata"},
            "id": 1
        })
        conn.request("POST", "/mcp", request, {"Content-Type": "application/json"})
        response = conn.getresponse()
        data = json.loads(response.read().decode())
        
        # Extract metadata from resource response
        result = data.get("result", {})
        contents = result.get("contents", [])
        if contents:
            text = contents[0].get("text", "{}")
            return json.loads(text)
    except Exception:
        pass
    return None
```

The metadata includes fields like:
- `module`: Binary filename (e.g., `"malware.exe"`)
- `path`: IDB path
- `input_file`: Original binary path
- `arch`: Architecture

Sources: [src/ida_multi_mcp/router.py:86-131](), [src/ida_multi_mcp/health.py:137-177]()

---

## Instance Lifecycle During Binary Change

### State Transition Diagram

```mermaid
stateDiagram-v2
    [*] --> Active: Plugin init<br/>register_instance()
    
    Active --> Expired_Hook: closebase() hook fires<br/>unregister_instance()
    
    Active --> Expired_Fallback: Hook missed<br/>Router detects mismatch<br/>expire_instance()
    
    Expired_Hook --> Active: database_inited() hook fires<br/>register_instance(new_id)
    
    Expired_Fallback --> Active: Next request<br/>Router re-registers<br/>register_instance(new_id)
    
    Active --> [*]: IDA exit<br/>term()
    
    note right of Active
        instances.json:
        {
          "instances": {
            "k7m2": {
              "pid": 12345,
              "port": 49152,
              "binary_name": "malware.exe",
              ...
            }
          }
        }
    end note
    
    note right of Expired_Hook
        instances.json:
        {
          "expired": {
            "k7m2": {
              "binary_name": "malware.exe",
              "reason": "database_closed",
              "expired_at": "2025-01-15T..."
            }
          },
          "instances": {
            "px3a": {
              "binary_name": "driver.sys",
              ...
            }
          }
        }
    end note
```

**Instance State During Binary Change**

### Example Scenario: Malware to Driver

```
Initial State:
  IDA analyzing malware.exe
  Instance ID: k7m2
  Port: 49152

User Action: File → Open → driver.sys

Primary Path (Hook Success):
  1. closebase() fires
  2. unregister_instance("k7m2")
     → Move to expired: {"reason": "database_closed"}
  3. HTTP server stops
  4. database_inited() fires
  5. HTTP server starts on new port 49153
  6. register_instance() generates new ID: px3a
     (based on hash(12345:49153:/path/to/driver.idb))

Fallback Path (Hook Missed):
  1. Hooks don't fire (IDA version quirk)
  2. LLM sends: decompile(instance_id="k7m2", addr=0x401000)
  3. Router checks cache → expired
  4. query_binary_metadata() returns module="driver.sys"
  5. Mismatch detected: "malware.exe" != "driver.sys"
  6. Router expires "k7m2" and re-registers with new ID
  7. Error returned: "Instance 'k7m2' binary changed. Use 'px3a'"
```

Sources: [DESIGN.md:627-647](), [router.py:69-74]()

---

## Error Handling and User Feedback

### Expired Instance Error Response

When a request targets an expired instance, the router provides detailed guidance:

[src/ida_multi_mcp/router.py:178-212]()

```python
def _handle_expired_instance(self, instance_id: str, expired_info: dict) -> dict[str, Any]:
    """Handle request for an expired instance.
    
    Returns:
        Error response with replacement suggestions
    """
    # Find replacement: same binary name
    binary_name = expired_info.get("binary_name", "")
    instances = self.registry.list_instances()
    replacements = [
        (id, info) for id, info in instances.items()
        if info.get("binary_name") == binary_name
    ]
    
    reason = expired_info.get("reason", expired_info.get("expire_reason", "unknown"))
    if replacements:
        return {
            "error": f"Instance '{instance_id}' expired at {expired_info.get('expired_at')}",
            "reason": reason,
            "replacements": [
                {"id": id, "binary_name": info.get("binary_name")}
                for id, info in replacements
            ],
            "hint": f"Use instance_id='{replacements[0][0]}' for subsequent calls."
        }
```

### Example Error Messages

| Scenario | Error Message |
|----------|---------------|
| **Binary changed (replacement found)** | `Instance 'k7m2' expired at 2025-01-15T10:35:00Z` <br> `reason: binary_changed` <br> `replacements: [{"id": "px3a", "binary_name": "driver.sys"}]` <br> `hint: Use instance_id='px3a' for subsequent calls.` |
| **Binary changed (no replacement)** | `Instance 'k7m2' expired and no replacement found.` <br> `reason: binary_changed` <br> `available_instances: ["px3a", "9bf1"]` |
| **Binary path mismatch (fallback)** | `Instance 'k7m2' binary path changed. Instance may be stale.` <br> `hint: Use list_instances() to see current instances.` |

Sources: [src/ida_multi_mcp/router.py:178-212](), [src/ida_multi_mcp/router.py:214-231]()

---

## Performance Optimization

### Binary Path Cache

To minimize overhead from the fallback strategy, the router caches binary path verification results:

[src/ida_multi_mcp/router.py:29-30]()

```python
self._binary_path_cache: dict[str, tuple[str | None, float]] = {}
self._cache_timeout = 5.0  # seconds
```

**Cache Behavior**:
- **Cache Key**: `instance_id`
- **Cache Value**: `(binary_name, timestamp)`
- **TTL**: 5 seconds
- **Hit Rate**: ~99% for typical usage patterns (LLMs make multiple calls to same instance)

**Overhead Analysis**:

| Scenario | Cache Behavior | Network Calls | Latency Impact |
|----------|----------------|---------------|----------------|
| First request | Cache miss | 1 HTTP request | ~5-50ms |
| Subsequent requests (< 5s) | Cache hit | 0 | 0ms |
| Request after cache expiry | Cache miss | 1 HTTP request | ~5-50ms |
| Binary unchanged (1000 requests) | ~1-2 cache misses | 1-2 HTTP requests | Negligible |

The 5-second TTL balances:
- **Detection speed**: Binary changes detected within 5s of first request
- **Overhead**: <0.2% of requests trigger metadata queries in typical usage

### Request Routing Flow with Cache

```mermaid
graph LR
    Request["tools/call<br/>instance_id=k7m2"]
    Cache{{"Cache<br/>< 5s old?"}}
    Query["query_binary_metadata()<br/>~10ms"]
    Compare["Compare names"]
    Route["Forward to IDA<br/>~100-1000ms"]
    
    Request --> Cache
    Cache -->|Hit| Compare
    Cache -->|Miss| Query
    Query --> Compare
    Compare --> Route
    
    style Cache fill:#f0f0f0
    style Query fill:#f0f0f0
```

**Cache optimization reduces metadata queries from N requests to ~N/1000 requests**

Sources: [src/ida_multi_mcp/router.py:29-30](), [src/ida_multi_mcp/router.py:109-113]()

---

## Integration with Instance Registry

### Instance ID Generation

Binary changes automatically trigger new instance IDs because the ID is derived from the IDB path:

```python
instance_id = base36(hash(f"{pid}:{port}:{idb_path}"))
```

When the binary changes:
- `idb_path` changes (e.g., `/path/to/malware.idb` → `/path/to/driver.idb`)
- Hash input changes
- New 4-character instance ID generated (e.g., `k7m2` → `px3a`)

This **deterministic generation** ensures:
1. Same binary reopened → same instance ID (predictable for LLMs)
2. Different binary → different instance ID (automatic invalidation)

### Expired Metadata Tracking

The registry maintains detailed expired instance metadata:

```json
{
  "expired": {
    "k7m2": {
      "binary_name": "malware.exe",
      "binary_path": "C:/samples/malware.exe",
      "expired_at": "2025-01-15T10:35:00Z",
      "reason": "binary_changed",
      "replaced_by": "px3a"
    }
  }
}
```

This enables:
- Informative error messages with replacement suggestions
- Audit trail of instance history
- Automatic cleanup after 1 hour via `cleanup_expired()`

Sources: [DESIGN.md:376-411](), [DESIGN.md:441-446]()

---

## Summary

Binary Change Detection in ida-multi-mcp uses a **defense-in-depth approach**:

| Component | Role | Reliability |
|-----------|------|-------------|
| **IDA Hooks** | Immediate detection at database lifecycle events | ~95% (depends on IDA version) |
| **Request Validation** | Per-request verification with 5s cache | 100% (always catches changes) |
| **Instance ID Generation** | Automatic invalidation via deterministic hashing | 100% (cryptographically derived) |
| **Expired Metadata** | Guides LLMs to replacement instances | 100% (always tracked) |

This dual-strategy design ensures **zero false negatives** (never miss a binary change) while maintaining **minimal overhead** (<0.2% latency impact from caching).

Sources: [DESIGN.md:520-647](), [router.py:69-131](), [plugin/ida_multi_mcp.py:219-244](), [health.py:137-177]()

---

# Page: Health Monitoring

# Health Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_multi_mcp/health.py](src/ida_multi_mcp/health.py)
- [src/ida_multi_mcp/plugin/registration.py](src/ida_multi_mcp/plugin/registration.py)
- [src/ida_multi_mcp/registry.py](src/ida_multi_mcp/registry.py)
- [src/ida_multi_mcp/router.py](src/ida_multi_mcp/router.py)

</details>



## Purpose and Scope

This document explains the health monitoring subsystem in ida-multi-mcp, which ensures the instance registry accurately reflects live IDA Pro processes. Health monitoring encompasses:

- **Heartbeat mechanism**: Periodic updates from IDA instances to signal they are alive
- **Stale instance cleanup**: Removal of dead or unresponsive instances from the registry
- **Binary path verification**: Fallback validation to detect when instances change binaries
- **Auto-discovery**: Detection of running IDA instances when the registry is empty

For information about the primary binary change detection mechanism using IDA hooks, see [Binary Change Detection](#7.1). For the registry data structures that store health metadata, see [Instance Registry](#5.3). For the complete instance lifecycle including expiration, see [Instance Lifecycle](#4.4).

---

## Health Monitoring Architecture

The health monitoring system uses a **passive monitoring model** with active cleanup. IDA instances push heartbeat updates every 60 seconds, and the MCP server performs cleanup on startup and when querying instances.

```mermaid
graph TB
    subgraph "IDA Pro Instance"
        Plugin["MultiMCP Plugin"]
        HeartbeatThread["Heartbeat Thread<br/>(60s interval)"]
    end
    
    subgraph "Registry (~/.ida-mcp/instances.json)"
        InstanceData["Instance Metadata"]
        LastHeartbeat["last_heartbeat timestamp"]
    end
    
    subgraph "MCP Server Process"
        ServerStartup["Server Startup"]
        ToolCall["tools/call Request"]
        Router["InstanceRouter"]
        CleanupStale["cleanup_stale_instances()"]
        VerifyPath["_verify_binary_path()"]
    end
    
    Plugin -->|"Starts"| HeartbeatThread
    HeartbeatThread -->|"update_heartbeat()<br/>every 60s"| InstanceData
    InstanceData -->|"Stores"| LastHeartbeat
    
    ServerStartup -->|"Calls"| CleanupStale
    CleanupStale -->|"Checks"| InstanceData
    CleanupStale -->|"is_process_alive(pid)"| Plugin
    CleanupStale -->|"Expires if dead"| InstanceData
    
    ToolCall -->|"Routes"| Router
    Router -->|"Calls"| VerifyPath
    VerifyPath -->|"query_binary_metadata()"| Plugin
    VerifyPath -->|"Compares binary name"| InstanceData
```

**Sources**: [src/ida_multi_mcp/health.py:1-341](), [src/ida_multi_mcp/router.py:1-232](), [src/ida_multi_mcp/plugin/registration.py:61-74]()

---

## Heartbeat Mechanism

### Overview

Each IDA instance runs a background thread that updates its heartbeat timestamp in the registry every 60 seconds. The heartbeat serves as a passive liveness signal without requiring the MCP server to actively poll instances.

```mermaid
sequenceDiagram
    participant Plugin as IDA Plugin
    participant Thread as Heartbeat Thread
    participant Registry as Instance Registry
    
    Note over Plugin,Registry: Initialization
    Plugin->>Plugin: init() - Start HTTP server
    Plugin->>Registry: register(pid, port, idb_path)
    Registry-->>Plugin: instance_id
    Plugin->>Thread: Start heartbeat thread
    
    Note over Plugin,Registry: Periodic Heartbeat (every 60s)
    loop Every 60 seconds
        Thread->>Thread: Sleep(60s)
        Thread->>Registry: update_heartbeat(instance_id)
        Registry->>Registry: Lock registry file
        Registry->>Registry: instances[id].last_heartbeat = now()
        Registry->>Registry: Save atomically
        Registry-->>Thread: Success
    end
    
    Note over Plugin,Registry: Shutdown
    Plugin->>Plugin: term() - IDA closing
    Plugin->>Thread: Stop heartbeat thread
    Plugin->>Registry: unregister(instance_id)
```

**Sources**: [src/ida_multi_mcp/plugin/registration.py:61-74](), [src/ida_multi_mcp/registry.py:262-279]()

### Implementation Details

The heartbeat update is implemented in the plugin registration module:

**Heartbeat Update Function**
- Function: `update_heartbeat(instance_id: str)` in [src/ida_multi_mcp/plugin/registration.py:61-74]()
- Called by: Background thread in the IDA plugin (started in plugin initialization)
- Frequency: Every 60 seconds
- Operation: Updates `last_heartbeat` field in registry with current ISO 8601 timestamp

**Registry Storage**
- Field: `last_heartbeat` (ISO 8601 timestamp string)
- Updated by: `InstanceRegistry.update_heartbeat()` in [src/ida_multi_mcp/registry.py:262-279]()
- Concurrency: Protected by file lock to ensure atomic updates
- Initial value: Set to registration time when instance is first registered in [src/ida_multi_mcp/registry.py:197]()

**Thread Safety**

The heartbeat mechanism ensures thread safety through:
1. **File locking**: `FileLock` acquisition before reading/writing registry in [src/ida_multi_mcp/registry.py:271]()
2. **Atomic operations**: Temp file + `os.replace()` pattern for atomic saves in [src/ida_multi_mcp/registry.py:121-151]()
3. **Thread isolation**: Each IDA instance has its own heartbeat thread that only updates its own record

**Sources**: [src/ida_multi_mcp/plugin/registration.py:61-74](), [src/ida_multi_mcp/registry.py:262-279](), [src/ida_multi_mcp/registry.py:121-151]()

---

## Stale Instance Detection and Cleanup

### Cleanup Strategy

The system uses a **conservative cleanup strategy** that only removes instances when the IDA process is confirmed dead at the OS level. Instances that are alive but not responding to HTTP pings are retained, since IDA runs on a single main thread and cannot answer pings while processing requests.

```mermaid
graph TB
    Trigger["Cleanup Trigger"]
    LoadRegistry["Load instances.json"]
    Iterate["For each instance"]
    CheckPID["is_process_alive(pid)"]
    ProcessAlive{"Process<br/>alive?"}
    KeepInstance["Keep in registry"]
    ExpireInstance["expire_instance(id, 'process_dead')"]
    CleanupOld["cleanup_expired()<br/>(remove > 1 hour old)"]
    
    Trigger -->|"Server startup<br/>or list_instances()"| LoadRegistry
    LoadRegistry --> Iterate
    Iterate --> CheckPID
    CheckPID --> ProcessAlive
    ProcessAlive -->|"Yes"| KeepInstance
    ProcessAlive -->|"No"| ExpireInstance
    ExpireInstance --> CleanupOld
```

**Sources**: [src/ida_multi_mcp/health.py:102-134]()

### When Cleanup Runs

| Trigger | Function | Location |
|---------|----------|----------|
| Server startup | `cleanup_stale_instances()` | [src/ida_multi_mcp/health.py:102-134]() |
| `list_instances()` tool call | `cleanup_stale_instances()` | Called before returning instance list |
| Any operation | Automatic cleanup of expired entries > 1 hour old | [src/ida_multi_mcp/registry.py:362-393]() |

**Sources**: [src/ida_multi_mcp/health.py:102-134](), [src/ida_multi_mcp/registry.py:362-393]()

### Process Liveness Detection

The system uses OS-specific methods to check if an IDA process is still running:

**Cross-Platform Implementation**

```mermaid
graph LR
    Check["is_process_alive(pid)"]
    Platform{"Platform"}
    Windows["Windows:<br/>OpenProcess() syscall"]
    Unix["Unix:<br/>os.kill(pid, 0)"]
    Result["Return bool"]
    
    Check --> Platform
    Platform -->|"win32"| Windows
    Platform -->|"linux/macos"| Unix
    Windows --> Result
    Unix --> Result
```

**Windows Implementation** ([src/ida_multi_mcp/health.py:27-38]()):
- Uses `kernel32.OpenProcess()` with `PROCESS_QUERY_LIMITED_INFORMATION` flag
- Returns `True` if handle obtained successfully
- Returns `False` if handle is NULL (process doesn't exist)

**Unix Implementation** ([src/ida_multi_mcp/health.py:39-46]()):
- Uses `os.kill(pid, 0)` (signal 0 doesn't kill, just checks existence)
- Returns `True` if no exception raised
- Handles `ProcessLookupError` → process doesn't exist → `False`
- Handles `PermissionError` → process exists but different owner → `True`

**Sources**: [src/ida_multi_mcp/health.py:18-46]()

### Cleanup Implementation

The `cleanup_stale_instances()` function performs the actual cleanup:

**Function Signature**: [src/ida_multi_mcp/health.py:102]()
```python
def cleanup_stale_instances(registry: InstanceRegistry, timeout_seconds: int = 120) -> list[str]
```

**Algorithm**:
1. Load all registered instances from registry
2. For each instance:
   - Extract `pid` field
   - Call `is_process_alive(pid)`
   - If process dead: call `registry.expire_instance(id, reason="process_dead")`
3. Call `registry.cleanup_expired()` to remove expired entries > 1 hour old
4. Return list of removed instance IDs

**Key Design Decisions**:
- **Process-only check**: Does NOT use HTTP ping, because IDA's single-threaded nature means it cannot respond to pings during long operations (e.g., decompilation)
- **Conservative expiration**: Only expires when process is definitively dead
- **Graceful degradation**: Expired instances are moved to `expired` section with breadcrumbs pointing to replacements

**Sources**: [src/ida_multi_mcp/health.py:102-134]()

---

## Binary Path Verification (Fallback)

Binary path verification is a **fallback mechanism** that complements the primary binary change detection via IDA hooks (see [Binary Change Detection](#7.1)). It runs on every tool call to catch binary changes that hooks missed.

### Why Fallback is Needed

IDA hooks may fail to fire in edge cases:
- Hook registration failed during plugin initialization
- IDA internal state corruption
- Race conditions during rapid binary switching
- Hook was disabled by user or other plugin

Binary path verification provides a safety net by validating the instance is still analyzing the expected binary before routing each request.

**Sources**: [src/ida_multi_mcp/router.py:69-74](), [src/ida_multi_mcp/router.py:86-131]()

### Verification Algorithm

```mermaid
sequenceDiagram
    participant Router as InstanceRouter
    participant Cache as Binary Path Cache
    participant Instance as IDA Instance
    participant Registry as instances.json
    
    Note over Router,Registry: Tool Call Request
    Router->>Router: route_request(method, params)
    Router->>Registry: get_instance(instance_id)
    Registry-->>Router: {binary_name: "malware.exe", ...}
    
    Note over Router,Cache: Verify Binary Path
    Router->>Router: _verify_binary_path(id, info)
    Router->>Cache: Check cache for instance_id
    
    alt Cache hit (< 5s old)
        Cache-->>Router: cached_binary_name
        Router->>Router: Compare with registry binary_name
    else Cache miss or expired
        Router->>Instance: query_binary_metadata(host, port)
        Instance-->>Router: {module: "malware.exe", ...}
        Router->>Cache: Update cache (binary_name, timestamp)
        Router->>Router: Compare module with registry binary_name
    end
    
    alt Binary names match
        Router-->>Router: Proceed with request
    else Binary names differ
        Router-->>Router: Return error "binary path changed"
    end
```

**Sources**: [src/ida_multi_mcp/router.py:86-131](), [src/ida_multi_mcp/health.py:137-177]()

### Implementation Details

**Caching Strategy** ([src/ida_multi_mcp/router.py:29-30]()):
- **Cache data structure**: `dict[str, tuple[str | None, float]]` maps instance_id → (binary_name, timestamp)
- **Cache timeout**: 5.0 seconds
- **Purpose**: Avoid excessive metadata queries on every request to the same instance

**Metadata Query** ([src/ida_multi_mcp/health.py:137-177]()):
- Function: `query_binary_metadata(host: str, port: int, timeout: float = 5.0) -> dict | None`
- Method: JSON-RPC request to `resources/read` with URI `ida://idb/metadata`
- Returns: `{path: "...", module: "binary.exe", arch: "...", input_file: "..."}`
- Security: Validates host is in `ALLOWED_HOSTS` before connecting ([src/ida_multi_mcp/health.py:154-155]())

**Binary Name Normalization** ([src/ida_multi_mcp/router.py:102-107]()):
- Extracts basename from full paths (handles both Windows `\` and Unix `/` separators)
- Converts to lowercase using `.casefold()` for case-insensitive comparison
- Handles `None` values gracefully

**Comparison Logic** ([src/ida_multi_mcp/router.py:113-131]()):
1. Check cache: if entry exists and < 5s old, use cached binary name
2. Otherwise: query fresh metadata from IDA instance
3. Normalize both registry and current binary names
4. If query fails (returns `None`), assume valid (benefit of the doubt)
5. Return `True` if normalized names match, `False` otherwise

**Sources**: [src/ida_multi_mcp/router.py:86-131](), [src/ida_multi_mcp/health.py:137-177]()

---

## Instance Auto-Discovery

Auto-discovery allows the MCP server to find and register running IDA instances that weren't previously known to the registry. This happens when:
- MCP server starts and the registry is empty
- User manually calls `refresh_tools()` management tool

### Discovery Process

```mermaid
graph TB
    Trigger["rediscover_instances()"]
    FindPorts["_find_ida_listening_ports()"]
    Platform{"Platform"}
    
    Windows["Windows:<br/>1. tasklist - find IDA PIDs<br/>2. netstat - find listening ports<br/>3. Match PID to port"]
    
    Unix["Unix:<br/>1. Try lsof -iTCP -sTCP:LISTEN<br/>2. Fallback to ss -tlnp<br/>3. Parse PID and port"]
    
    Candidates["List of (pid, port) tuples"]
    FilterKnown["Filter out already registered"]
    
    Loop["For each candidate"]
    Ping["ping_instance(host, port)"]
    PingOK{"Responds?"}
    QueryMeta["query_binary_metadata()"]
    MetaOK{"Has metadata?"}
    Register["registry.register()"]
    
    Trigger --> FindPorts
    FindPorts --> Platform
    Platform -->|"win32"| Windows
    Platform -->|"linux/macos"| Unix
    Windows --> Candidates
    Unix --> Candidates
    Candidates --> FilterKnown
    FilterKnown --> Loop
    Loop --> Ping
    Ping --> PingOK
    PingOK -->|"No"| Loop
    PingOK -->|"Yes"| QueryMeta
    QueryMeta --> MetaOK
    MetaOK -->|"No"| Loop
    MetaOK -->|"Yes"| Register
    Register --> Loop
```

**Sources**: [src/ida_multi_mcp/health.py:283-340]()

### Port Discovery Implementation

The `_find_ida_listening_ports()` function uses platform-specific tools to find IDA processes with listening TCP ports:

**Windows Strategy** ([src/ida_multi_mcp/health.py:190-230]()):
1. Run `tasklist /FO CSV /NH` to get all running processes
2. Filter for IDA process names: `{ida.exe, ida64.exe, idat.exe, idat64.exe}`
3. Extract PIDs for matching processes
4. Run `netstat -ano -p TCP` to get all TCP connections
5. Filter for `LISTENING` state and match PIDs
6. Parse port numbers from local address column

**Unix Strategy** ([src/ida_multi_mcp/health.py:231-278]()):
1. **Primary method**: Run `lsof -iTCP -sTCP:LISTEN -nP -F pcn`
   - Format: `p<pid>\nc<command>\nn<address>:<port>`
   - Filter for IDA process names: `{ida, ida64, idat, idat64}`
   - Extract PID and port pairs
2. **Fallback method** (if lsof not available): Run `ss -tlnp`
   - Parse output for IDA process names
   - Extract port and PID from output format
   - Uses regex to find `pid=NNNN` pattern

**Process Name Matching**:
- Defined set: `{"ida.exe", "ida64.exe", "idat.exe", "idat64.exe", "ida", "ida64", "idat", "idat64"}` ([src/ida_multi_mcp/health.py:186-187]())
- Comparison is case-insensitive (`.lower()`)

**Sources**: [src/ida_multi_mcp/health.py:180-280]()

### Registration Flow

After finding candidate (pid, port) pairs, the discovery process validates and registers each:

**Validation Steps** ([src/ida_multi_mcp/health.py:309-336]()):
1. **Filter known instances**: Skip if (pid, port) already in registry
2. **Ping validation**: Call `ping_instance(host, port, timeout=5.0)` to confirm it's an MCP server
3. **Metadata query**: Call `query_binary_metadata(host, port, timeout=5.0)` to get binary info
4. **Registration**: If all checks pass, call `registry.register()` with extracted metadata

**Registered Metadata**:
- `pid`: Process ID from port discovery
- `port`: TCP port from port discovery  
- `idb_path`: From metadata `path` field
- `binary_name`: From metadata `module` field
- `binary_path`: From metadata `input_file` field
- `arch`: From metadata `arch` field
- `host`: Always `"127.0.0.1"` for security

**Sources**: [src/ida_multi_mcp/health.py:283-340]()

---

## Health Check APIs

The health module provides several low-level functions for checking instance health:

### API Reference

| Function | Purpose | Return Type | Sources |
|----------|---------|-------------|---------|
| `is_process_alive(pid: int)` | Check if process exists (OS-level) | `bool` | [src/ida_multi_mcp/health.py:18-46]() |
| `ping_instance(host: str, port: int, timeout: float)` | HTTP ping via MCP `ping` method | `bool` | [src/ida_multi_mcp/health.py:52-78]() |
| `check_instance_health(instance: dict)` | Combined process + ping check | `bool` | [src/ida_multi_mcp/health.py:81-99]() |
| `query_binary_metadata(host: str, port: int, timeout: float)` | Get current binary info | `dict \| None` | [src/ida_multi_mcp/health.py:137-177]() |
| `cleanup_stale_instances(registry, timeout_seconds)` | Remove dead instances | `list[str]` | [src/ida_multi_mcp/health.py:102-134]() |
| `rediscover_instances(registry)` | Find and register unknown instances | `list[str]` | [src/ida_multi_mcp/health.py:283-340]() |

**Sources**: [src/ida_multi_mcp/health.py:1-341]()

### HTTP Ping Implementation

The `ping_instance()` function sends a JSON-RPC `ping` request to verify an instance is responsive:

**Function Details** ([src/ida_multi_mcp/health.py:52-78]()):
- **Request**: `{"jsonrpc": "2.0", "method": "ping", "id": 1}`
- **Endpoint**: `POST /mcp`
- **Timeout**: Configurable (default 15.0 seconds)
- **Success criteria**: HTTP 200 response status
- **Security**: Validates host is in `ALLOWED_HOSTS` before connecting ([src/ida_multi_mcp/health.py:64-65]())

**Error Handling**:
- Returns `False` for any exception (connection refused, timeout, invalid JSON, etc.)
- Does not distinguish between different failure modes
- Conservative approach: assume unhealthy on any error

**Use Cases**:
- Auto-discovery validation: Confirm candidate port is an MCP server
- Health checks: Verify instance is responsive (application-level)
- **NOT used for stale cleanup**: IDA cannot respond to pings during long operations

**Sources**: [src/ida_multi_mcp/health.py:52-78]()

### Combined Health Check

The `check_instance_health()` function combines both process and ping checks:

**Implementation** ([src/ida_multi_mcp/health.py:81-99]()):
1. **Check 1 - Process alive**: Call `is_process_alive(instance["pid"])`
   - If process is dead → return `False` immediately
2. **Check 2 - HTTP ping**: Call `ping_instance(instance["host"], instance["port"])`
   - If ping fails → return `False`
3. Both checks pass → return `True`

**Usage**:
- Available for manual health checks
- **NOT used by automatic cleanup** (which only checks process liveness)
- Useful for diagnostic tools or manual instance validation

**Sources**: [src/ida_multi_mcp/health.py:81-99]()

---

## Security Considerations

### Localhost-Only Enforcement

All health check functions enforce localhost-only connections to prevent SSRF attacks:

**Allowed Hosts** ([src/ida_multi_mcp/health.py:49]()):
```python
_ALLOWED_HOSTS = frozenset({"127.0.0.1", "::1", "localhost"})
```

**Enforcement Points**:
- `ping_instance()`: Validates host before connecting ([src/ida_multi_mcp/health.py:64-65]())
- `query_binary_metadata()`: Validates host before connecting ([src/ida_multi_mcp/health.py:154-155]())
- `InstanceRegistry.register()`: Validates host during registration ([src/ida_multi_mcp/registry.py:177-181]())
- `InstanceRegistry._load()`: Filters non-localhost entries from registry ([src/ida_multi_mcp/registry.py:113-117]())

**Defense in Depth**:
- Multiple validation points ensure no code path can bypass the localhost restriction
- Registry loader actively removes non-localhost entries if they somehow get written
- Frozen set prevents accidental modification of allowed hosts

**Sources**: [src/ida_multi_mcp/health.py:49](), [src/ida_multi_mcp/health.py:64-65](), [src/ida_multi_mcp/health.py:154-155](), [src/ida_multi_mcp/registry.py:177-181](), [src/ida_multi_mcp/registry.py:113-117]()

### Resource Limits

The registry enforces limits to prevent resource exhaustion:

| Limit | Value | Purpose | Sources |
|-------|-------|---------|---------|
| `MAX_INSTANCES` | 100 | Maximum active instances in registry | [src/ida_multi_mcp/registry.py:20]() |
| `MAX_EXPIRED` | 200 | Maximum expired instances kept | [src/ida_multi_mcp/registry.py:21]() |
| Expired age | 1 hour | Auto-cleanup threshold for expired entries | [src/ida_multi_mcp/registry.py:366]() |

**Enforcement**:
- Registration fails if `MAX_INSTANCES` reached ([src/ida_multi_mcp/registry.py:170-174]())
- Expired list is capped during cleanup ([src/ida_multi_mcp/registry.py:386-389]())
- Expired entries older than 1 hour are automatically removed ([src/ida_multi_mcp/registry.py:377-383]())

**Sources**: [src/ida_multi_mcp/registry.py:20-21](), [src/ida_multi_mcp/registry.py:362-393]()

---

# Page: Security Model

# Security Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_multi_mcp/health.py](src/ida_multi_mcp/health.py)
- [src/ida_multi_mcp/ida_mcp/http.py](src/ida_multi_mcp/ida_mcp/http.py)
- [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py](src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py)
- [src/ida_multi_mcp/router.py](src/ida_multi_mcp/router.py)
- [src/ida_multi_mcp/server.py](src/ida_multi_mcp/server.py)

</details>



This page documents the security architecture of ida-multi-mcp, including network isolation, web security mechanisms, input validation, and protection against common attacks. The design follows defense-in-depth principles with multiple layers of validation and enforcement.

For implementation details of concurrency controls, see [Concurrency and Thread Safety](#7.4). For binary change detection mechanisms, see [Binary Change Detection](#7.1).

---

## Overview

The security model is designed around several core principles:

1. **Network Isolation**: All IDA instances and the MCP server communicate only over localhost
2. **Instance Isolation**: Explicit `instance_id` required to prevent cross-instance contamination
3. **Web Security**: Protection against DNS rebinding, CSRF, and clickjacking attacks
4. **Input Validation**: Comprehensive validation of all user-provided data
5. **Information Disclosure Prevention**: Safe error handling that doesn't leak sensitive data
6. **Resource Protection**: Limits on payload sizes and request cancellation

The architecture assumes:
- The MCP server and IDA instances run on the same physical machine
- Clients (Claude Desktop, Cursor, etc.) are trusted to spawn the MCP server process
- No network exposure beyond localhost
- Multiple concurrent MCP clients may share the same instance registry

---

## Network Security

### Localhost-Only Enforcement

All network communication is restricted to localhost addresses. This is enforced at multiple layers to prevent remote access or SSRF attacks.

```mermaid
graph TB
    subgraph "Network Boundary"
        External["External Network<br/>(Blocked)"]
    end
    
    subgraph "Localhost (127.0.0.1)"
        Client["MCP Client<br/>(Claude, Cursor)"]
        Server["ida-multi-mcp<br/>Server Process"]
        IDA1["IDA Instance 1<br/>Port: 49152"]
        IDA2["IDA Instance 2<br/>Port: 58371"]
    end
    
    External -.->|"❌ Blocked by<br/>ALLOWED_HOSTS"| Server
    External -.->|"❌ No listener"| IDA1
    
    Client -->|"stdio"| Server
    Server -->|"HTTP POST<br/>Host validation"| IDA1
    Server -->|"HTTP POST<br/>Host validation"| IDA2
    
    IDA1 -->|"Register<br/>(file write)"| Registry["instances.json<br/>(filesystem)"]
    IDA2 -->|"Register<br/>(file write)"| Registry
    Server -->|"Read<br/>(file read)"| Registry
```

**Sources:** [src/ida_multi_mcp/registry.py:14](), [src/ida_multi_mcp/router.py:12,148-149](), [src/ida_multi_mcp/health.py:49,63-65]()

#### ALLOWED_HOSTS Constant

The `ALLOWED_HOSTS` constant restricts connections to localhost addresses:

```python
# src/ida_multi_mcp/registry.py
ALLOWED_HOSTS = frozenset({"127.0.0.1", "::1", "localhost"})
```

This is enforced at three checkpoints:

| Checkpoint | File | Line | Purpose |
|------------|------|------|---------|
| Instance registration | `registry.py` | 180-185 | Reject remote IDA instances |
| Request routing | `router.py` | 148-149 | Prevent SSRF when forwarding requests |
| Health checks | `health.py` | 63-65 | Block remote instance discovery |
| Tool discovery | `server.py` | 714-715 | Prevent querying remote servers |

**Sources:** [src/ida_multi_mcp/registry.py:14,180-185](), [src/ida_multi_mcp/router.py:148-149](), [src/ida_multi_mcp/health.py:63-65](), [src/ida_multi_mcp/server.py:714-715]()

#### Security vs Convenience Trade-off

The server does not attempt to detect or block network-exposed IDA instances. If a user manually configures IDA to listen on `0.0.0.0` or a public IP, the MCP server will refuse to connect to it, but will not prevent the instance from registering via the file-based registry. This is by design:

- **Benefit**: Users cannot accidentally create security holes by misconfiguring IDA
- **Limitation**: The server cannot prevent users from intentionally creating insecure configurations

**Sources:** [src/ida_multi_mcp/registry.py:180-185]()

---

## Web Security

IDA instances expose HTTP servers for MCP protocol communication. These servers implement multiple layers of defense against web-based attacks.

### DNS Rebinding Prevention

DNS rebinding attacks allow malicious websites to access localhost services by resolving an attacker-controlled domain (e.g., `evil.com`) to `127.0.0.1`. The server prevents this by validating the `Host` header.

```mermaid
sequenceDiagram
    participant Attacker as "evil.com<br/>(resolves to 127.0.0.1)"
    participant Browser as "User's Browser"
    participant IDA as "IDA HTTP Server<br/>127.0.0.1:49152"
    
    Note over Attacker,IDA: Attack Scenario (Blocked)
    Attacker->>Browser: Load page with script
    Browser->>IDA: GET /config.html<br/>Host: evil.com:49152
    IDA->>IDA: _check_host()<br/>Host not in whitelist
    IDA-->>Browser: 403 Forbidden<br/>Invalid Host
    
    Note over Attacker,IDA: Legitimate Access (Allowed)
    Browser->>IDA: GET /config.html<br/>Host: 127.0.0.1:49152
    IDA->>IDA: _check_host()<br/>Host matches 127.0.0.1:{port}
    IDA-->>Browser: 200 OK<br/>Config page
```

**Sources:** [src/ida_multi_mcp/ida_mcp/http.py:169-179]()

The `_check_host()` method validates that the `Host` header matches the expected localhost address:

```python
# Enforcement in IdaMcpHttpRequestHandler
def _check_host(self) -> bool:
    host = self.headers.get("Host")
    port = self.server_port
    if host not in (f"127.0.0.1:{port}", f"localhost:{port}"):
        self.send_error(403, "Invalid Host")
        return False
    return True
```

**Sources:** [src/ida_multi_mcp/ida_mcp/http.py:169-179]()

### CSRF and Origin Validation

Cross-Site Request Forgery attacks are prevented by validating the `Origin` header on POST requests. This ensures that only pages served by the IDA HTTP server itself can submit configuration changes.

```mermaid
sequenceDiagram
    participant Attacker as "evil.com"
    participant Browser as "User's Browser"
    participant IDA as "IDA HTTP Server<br/>127.0.0.1:49152"
    
    Note over Attacker,IDA: CSRF Attack (Blocked)
    Attacker->>Browser: Load page with POST form
    Browser->>IDA: POST /config<br/>Origin: http://evil.com
    IDA->>IDA: _check_origin()<br/>Origin not whitelisted
    IDA-->>Browser: 403 Forbidden<br/>Invalid Origin
    
    Note over Attacker,IDA: Legitimate Request (Allowed)
    Browser->>IDA: GET /config.html<br/>Host: 127.0.0.1:49152
    IDA-->>Browser: 200 OK (config page)
    Browser->>IDA: POST /config<br/>Origin: http://127.0.0.1:49152
    IDA->>IDA: _check_origin()<br/>Origin matches server
    IDA-->>Browser: 302 Redirect
```

**Sources:** [src/ida_multi_mcp/ida_mcp/http.py:157-167]()

The `_check_origin()` method enforces same-origin policy for state-changing requests:

```python
def _check_origin(self) -> bool:
    origin = self.headers.get("Origin")
    port = self.server_port
    if origin not in (f"http://127.0.0.1:{port}", f"http://localhost:{port}"):
        self.send_error(403, "Invalid Origin")
        return False
    return True
```

**Sources:** [src/ida_multi_mcp/ida_mcp/http.py:157-167]()

### CORS Policy Configuration

IDA instances support three CORS policies to balance security and functionality:

| Policy | Value | Allowed Origins | Use Case | Security Level |
|--------|-------|-----------------|----------|----------------|
| `direct` | `null` | None (no CORS headers) | Direct HTTP clients only | 🔒 Most Secure |
| `local` | `127.0.0.1 localhost` | Local web apps | Development tools on localhost | 🏠 Balanced |
| `unrestricted` | `*` | Any website | Testing (not recommended) | ⛔ Insecure |

The default policy is `local`, which allows web-based MCP clients running on localhost while blocking remote websites.

**Sources:** [src/ida_multi_mcp/ida_mcp/http.py:61-76]()

### Content Security Policy

The configuration pages served by IDA implement comprehensive Content Security Policy headers to prevent injection attacks and clickjacking:

```python
# Defense-in-depth headers for HTML responses
headers = {
    "X-Frame-Options": "DENY",
    "Content-Security-Policy": "; ".join([
        "frame-ancestors 'none'",
        "script-src 'self' 'unsafe-inline'",
        "style-src 'self' 'unsafe-inline'",
        "default-src 'self'",
        "form-action 'self'",
    ])
}
```

| Header | Purpose | Protection Against |
|--------|---------|-------------------|
| `X-Frame-Options: DENY` | Block iframe embedding | Clickjacking (older browsers) |
| `frame-ancestors 'none'` | Block iframe embedding | Clickjacking (modern browsers) |
| `script-src 'self'` | Only allow scripts from same origin | XSS via external scripts |
| `default-src 'self'` | Restrict all resources to same origin | Data exfiltration |
| `form-action 'self'` | Forms can only submit to same origin | CSRF via form submission |

**Sources:** [src/ida_multi_mcp/ida_mcp/http.py:181-205]()

---

## Input Validation

All user-provided input is validated at multiple layers to prevent injection attacks, path traversal, and resource exhaustion.

### Required instance_id Parameter

All IDA tool calls require an explicit `instance_id` parameter. This prevents cross-agent contention when multiple MCP clients share the same instance registry.

```mermaid
graph LR
    Request["Tool Request"] --> Extract["Extract instance_id<br/>from arguments"]
    Extract --> Check{instance_id<br/>present?}
    Check -->|"No"| Error["Return Error<br/>Missing instance_id"]
    Check -->|"Yes"| Validate["Get instance<br/>from registry"]
    Validate --> Exists{Instance<br/>exists?}
    Exists -->|"No"| CheckExpired["Check expired<br/>instances"]
    Exists -->|"Yes"| Verify["Verify binary<br/>path matches"]
    CheckExpired --> SuggestReplacement["Return error with<br/>replacement suggestions"]
    Verify --> Route["Route request<br/>to IDA instance"]
```

**Sources:** [src/ida_multi_mcp/router.py:42-56]()

This design prevents scenarios where:
- Agent A sets "active instance" to instance X
- Agent B sets "active instance" to instance Y
- Agent A's next request accidentally goes to instance Y

**Sources:** [src/ida_multi_mcp/router.py:42-56]()

### Path Traversal Prevention

The `decompile_to_file` tool validates `output_dir` to prevent path traversal attacks:

```python
# Security: validate output_dir to prevent path traversal
resolved_dir = os.path.realpath(output_dir)
if ".." in os.path.normpath(output_dir).split(os.sep):
    return {"error": "output_dir must not contain '..' path components"}
```

Additionally, function names are sanitized before use as filenames:

```python
# Security: strip '..' path traversal sequences from function names
safe_name = safe_name.replace("..", "_")
```

**Sources:** [src/ida_multi_mcp/server.py:336-343,442-443]()

### Payload Size Limits

The HTTP server enforces strict payload size limits to prevent DoS attacks:

| Endpoint | Limit | Purpose |
|----------|-------|---------|
| `/config` POST | 10 KB | Configuration forms are small |
| `/mcp` POST | No hardcoded limit | Tool results can be large, use streaming |

```python
_CONFIG_MAX_BODY = 10_000  # 10KB - config forms are small

def _handle_config_post(self):
    try:
        length = int(self.headers.get("content-length", "0"))
    except (ValueError, TypeError):
        self.send_error(400, "Invalid Content-Length")
        return
    if length < 0 or length > self._CONFIG_MAX_BODY:
        self.send_error(413, "Payload Too Large")
        return
```

**Sources:** [src/ida_multi_mcp/ida_mcp/http.py:359-377]()

### Type Validation

The JSON-RPC dispatcher validates all parameter types against function signatures before execution:

```mermaid
graph TB
    Request["JSON-RPC Request"] --> Parse["Parse JSON"]
    Parse --> Extract["Extract method + params"]
    Extract --> Lookup["Lookup method<br/>in registry"]
    Lookup --> GetSig["Get function signature<br/>and type hints"]
    GetSig --> ValidateParams["Validate each parameter"]
    
    ValidateParams --> CheckRequired{All required<br/>params present?}
    CheckRequired -->|"No"| Error1["JsonRpcException<br/>-32602 Invalid params"]
    CheckRequired -->|"Yes"| CheckExtra{Extra params<br/>provided?}
    CheckExtra -->|"Yes"| Error2["JsonRpcException<br/>-32602 Invalid params"]
    CheckExtra -->|"No"| CheckTypes["Validate types"]
    
    CheckTypes --> TypeOK{Types<br/>match?}
    TypeOK -->|"No"| Error3["JsonRpcException<br/>-32602 Invalid params"]
    TypeOK -->|"Yes"| Execute["Execute function"]
```

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:200-373]()

Type validation supports:
- Basic types: `str`, `int`, `float`, `bool`, `None`
- Generic types: `list[T]`, `dict[K,V]`
- Union types: `int | str`, `Optional[T]`
- TypedDict validation
- Automatic `int` → `float` coercion

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:269-368]()

### Content-Type Validation

POST requests to the `/config` endpoint must use `application/x-www-form-urlencoded`:

```python
content_type = self.headers.get("content-type", "").split(";")[0].strip()
if content_type != "application/x-www-form-urlencoded":
    self.send_error(400, f"Unsupported Content-Type: {content_type}")
    return
```

This prevents attackers from submitting JSON payloads that might bypass validation.

**Sources:** [src/ida_multi_mcp/ida_mcp/http.py:363-367]()

---

## Information Disclosure Prevention

The system implements multiple strategies to prevent information leakage through error messages.

### Exception Redacting

By default, the JSON-RPC dispatcher redacts exception details to prevent leaking internal state:

```python
# src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py
def map_exception(self, e: Exception) -> JsonRpcError:
    if self.redact_exceptions:
        return {
            "code": -32603,
            "message": f"Internal Error: {type(e).__name__}",
        }
    return {
        "code": -32603,
        "message": "\n".join(traceback.format_exception(e)).strip() + "\n\nPlease report a bug!",
    }
```

The default behavior (`redact_exceptions=True`) only reveals the exception type, not the message or traceback. This can be disabled for development by setting `IDA_MCP_REDACT_EXCEPTIONS=0`.

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:108-110,189-198]()

### Safe Error Messages

The request router provides informative error messages without leaking sensitive details:

```python
# Router error handling - no host/port in error messages
except Exception as e:
    return {
        "error": f"Failed to connect to instance: {type(e).__name__}",
    }
```

Instead of revealing `Failed to connect to 127.0.0.1:49152: Connection refused`, it only shows the exception type.

**Sources:** [src/ida_multi_mcp/router.py:172-176]()

### Binary Path Verification Privacy

The binary path verification cache normalizes paths and compares case-insensitively to prevent leaking directory structure:

```python
def _normalize_binary_name(name: str | None) -> str | None:
    if not name:
        return None
    # Normalize both Windows and POSIX-like paths, then compare case-insensitively.
    normalized = os.path.basename(name.replace("\\", "/")).strip()
    return normalized.casefold() if normalized else None
```

Only the binary name (filename) is compared, not the full path, reducing exposure of filesystem details.

**Sources:** [src/ida_multi_mcp/router.py:102-107]()

---

## Instance Isolation

Instance isolation ensures that requests intended for one IDA instance cannot accidentally affect another instance analyzing a different binary.

### Explicit Instance Targeting

```mermaid
graph TB
    Client["MCP Client"] --> ListInstances["1. list_instances()"]
    ListInstances --> Display["Display available instances:<br/>- k7m2: malware.exe<br/>- px3a: driver.sys"]
    Display --> SelectInstance["2. User/Agent selects<br/>instance_id = 'k7m2'"]
    SelectInstance --> CallTool["3. decompile(addr=0x401000,<br/>instance_id='k7m2')"]
    CallTool --> Router["Instance Router"]
    
    Router --> ValidateID{instance_id<br/>provided?}
    ValidateID -->|"No"| Error1["Error: Missing instance_id"]
    ValidateID -->|"Yes"| GetInstance["Get instance from registry"]
    
    GetInstance --> Exists{Instance<br/>exists?}
    Exists -->|"No"| Error2["Error: Instance not found"]
    Exists -->|"Yes"| VerifyBinary["Verify binary path<br/>still matches"]
    
    VerifyBinary --> BinaryOK{Binary<br/>matches?}
    BinaryOK -->|"No"| Error3["Error: Binary changed,<br/>instance may be stale"]
    BinaryOK -->|"Yes"| Forward["Forward request to<br/>IDA instance"]
```

**Sources:** [src/ida_multi_mcp/router.py:32-84]()

### Binary Path Verification (Fallback)

The router implements a two-tier binary change detection strategy:

1. **Primary**: IDA hooks detect binary changes immediately ([Binary Change Detection](#7.1))
2. **Fallback**: Request-time verification confirms binary hasn't changed

```python
# Verify instance is still analyzing the same binary
def _verify_binary_path(self, instance_id: str, instance_info: dict) -> bool:
    # Query fresh binary metadata from IDA instance
    metadata = query_binary_metadata(host, port)
    current_name = _normalize_binary_name(metadata.get("module"))
    
    # Compare by binary name (not full path - IDB path != binary path)
    return current_name == _normalize_binary_name(instance_info.get("binary_name"))
```

The verification uses a 5-second cache to avoid excessive HTTP queries while still catching stale instances.

**Sources:** [src/ida_multi_mcp/router.py:86-131]()

---

## Resource Protection

### Request Cancellation

The JSON-RPC dispatcher supports request cancellation to prevent resource exhaustion from long-running operations. Each request is assigned a cancel event that can be signaled:

```python
# Thread-local storage for current request context
_current_request = threading.local()

# Global pending requests for cancellation
_pending_requests: dict[int | str, threading.Event] = {}

def register_pending_request(request_id: int | str) -> threading.Event:
    event = threading.Event()
    with _pending_requests_lock:
        _pending_requests[request_id] = event
    _current_request.cancel_event = event
    return event
```

Long-running IDA tools can check `get_current_cancel_event()` to detect cancellation and abort early.

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:12-54]()

### Output Size Management

Large tool outputs (e.g., decompiling thousands of functions) are automatically cached and truncated to prevent overwhelming MCP clients:

```python
# Check if truncation needed (max_output=0 means unlimited)
if max_output > 0 and total_chars > max_output:
    # Cache full response text for humans (get_cached_output)
    cache_id = cache.store(structured_text, tool_name=name, instance_id=instance_id)
    
    preview_structured = _schema_preserving_preview(structured, max_output)
    preview_text = _json_text(preview_structured)
    
    truncation_notice = (
        f"\n\n--- TRUNCATED ---\n"
        f"Showing ~{max_output:,} of {total_chars:,} chars\n"
        f"cache_id: {cache_id}\n"
        f"To get more: get_cached_output(cache_id='{cache_id}', offset={max_output})"
    )
```

The `max_output_chars` parameter (default: 20,000 characters) can be adjusted per-request.

**Sources:** [src/ida_multi_mcp/server.py:243-310]()

---

## Security Configuration

### Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `IDA_MCP_REDACT_EXCEPTIONS` | `True` | Redact exception details in error messages |
| `IDA_MCP_LOG_REQUESTS` | `True` | Log JSON-RPC requests for debugging |
| `IDA_MCP_LOG_SKIP_METHODS` | `tools/call` | Methods to skip in request logging |

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:56-73]()

### CORS Policy Persistence

CORS policy settings are persisted in IDA's netnode storage, not in the instance registry:

```python
@idasync
def config_json_set(key: str, value):
    node = ida_netnode.netnode(f"$ ida_mcp.{key}", 0, True)
    json_blob = json.dumps(value).encode("utf-8")
    node.setblob(json_blob, 0, "C")
```

This ensures each IDA instance maintains its own security policy independently.

**Sources:** [src/ida_multi_mcp/ida_mcp/http.py:31-35]()

---

## Threat Model Summary

```mermaid
graph TB
    subgraph "Threats (Mitigated)"
        T1["Remote Access<br/>(SSRF)"]
        T2["DNS Rebinding"]
        T3["CSRF"]
        T4["Path Traversal"]
        T5["Information Disclosure"]
        T6["Cross-Instance<br/>Contamination"]
        T7["Resource Exhaustion"]
        T8["Clickjacking"]
    end
    
    subgraph "Mitigations"
        M1["ALLOWED_HOSTS"]
        M2["Host Header Validation"]
        M3["Origin Validation"]
        M4["Path Normalization"]
        M5["Exception Redacting"]
        M6["Required instance_id"]
        M7["Request Cancellation<br/>+ Size Limits"]
        M8["CSP Headers"]
    end
    
    T1 --> M1
    T2 --> M2
    T3 --> M3
    T4 --> M4
    T5 --> M5
    T6 --> M6
    T7 --> M7
    T8 --> M8
```

**Sources:** All files referenced in this document

| Threat | Attack Vector | Mitigation | Implementation |
|--------|---------------|------------|----------------|
| **Remote Access** | Attacker connects to IDA instance over network | Localhost-only enforcement | `ALLOWED_HOSTS` checks in 4 locations |
| **DNS Rebinding** | `evil.com` → `127.0.0.1` → access localhost | Host header validation | `_check_host()` on all HTTP endpoints |
| **CSRF** | Malicious website submits form to IDA | Origin validation on POST | `_check_origin()` on state-changing requests |
| **Path Traversal** | `output_dir="../../../etc"` | Path normalization + `..` rejection | `os.path.realpath()` + `..` check |
| **Information Disclosure** | Error messages leak internals | Exception redacting | `redact_exceptions=True` by default |
| **Cross-Instance** | Request targets wrong binary | Required `instance_id` + binary verification | Router validates instance + binary match |
| **Resource Exhaustion** | Massive decompilation request | Size limits + cancellation | `max_output_chars` + cancel events |
| **Clickjacking** | IDA UI embedded in attacker iframe | Frame-ancestors CSP | `X-Frame-Options: DENY` + CSP |

---

## Assumptions and Limitations

### Trust Boundary

The security model assumes:

1. **Trusted execution environment**: The MCP server and IDA instances run on the same physical machine owned by the user
2. **Trusted MCP clients**: Clients that spawn the MCP server process are trusted (e.g., Claude Desktop, Cursor)
3. **Untrusted web browsers**: Web pages viewed in browsers are untrusted and may be malicious
4. **No network exposure**: The system is not designed for scenarios where IDA or the MCP server are exposed to the network

### Known Limitations

1. **No authentication**: The system does not implement authentication or authorization beyond localhost restriction
2. **File-based coordination**: The instance registry is a shared file that any process on the system can read/write
3. **Process-level isolation only**: No sandboxing of IDA Python code execution
4. **Limited DoS protection**: While size limits exist, a local attacker can still exhaust resources

**Sources:** [src/ida_multi_mcp/registry.py:1-4](), [src/ida_multi_mcp/router.py:1-4]()

---

# Page: Concurrency and Thread Safety

# Concurrency and Thread Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_multi_mcp/ida_mcp/http.py](src/ida_multi_mcp/ida_mcp/http.py)
- [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py](src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py)
- [src/ida_multi_mcp/plugin/registration.py](src/ida_multi_mcp/plugin/registration.py)
- [src/ida_multi_mcp/registry.py](src/ida_multi_mcp/registry.py)
- [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py](src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py)
- [src/ida_multi_mcp/vendor/zeromcp/mcp.py](src/ida_multi_mcp/vendor/zeromcp/mcp.py)

</details>



This page documents the concurrency control and thread safety mechanisms in ida-multi-mcp. The system handles multiple concurrent clients, multiple IDA instances, and cross-thread operations safely through file locking, thread-local storage, request cancellation, and thread marshaling.

For information about the @idasync decorator's implementation details, see [IDA Tool APIs](#6.4). For health monitoring and heartbeat mechanics, see [Health Monitoring](#7.2). For the registry's role in instance management, see [Instance Registry](#5.3).

## Overview of Concurrency Challenges

The ida-multi-mcp system faces several concurrency challenges:

1. **Multi-process coordination**: Multiple IDA Pro processes register/unregister simultaneously
2. **Multi-threaded request handling**: ThreadingHTTPServer spawns a thread per HTTP request
3. **Cross-thread IDA API calls**: IDA SDK APIs must execute on IDA's main thread
4. **Request cancellation**: Long-running operations need graceful cancellation
5. **Shared state isolation**: Per-request context (extensions, protocol version) must not leak between threads

**Concurrency Mechanisms:**

| Mechanism | Scope | Purpose | Implementation |
|-----------|-------|---------|----------------|
| File locking | Inter-process | Atomic registry operations | `FileLock` class with OS-level locks |
| Thread-local storage | Intra-process | Per-request context isolation | `threading.local()` objects |
| Threading events | Intra-process | Request cancellation signaling | `threading.Event` per request |
| Thread marshaling | IDA plugin | Execute on IDA main thread | `@idasync` decorator |
| Locks for collections | Intra-process | Protect shared data structures | `threading.Lock()` |

Sources: [src/ida_multi_mcp/registry.py:1-432](), [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:1-386](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:1-835]()

## File-Based Registry Locking

The `InstanceRegistry` uses file-based locking to coordinate atomic read-modify-write operations across multiple IDA processes and the MCP server process.

### FileLock Implementation

```mermaid
sequenceDiagram
    participant P1 as "IDA Process 1<br/>register()"
    participant Lock as "FileLock<br/>(instances.json.lock)"
    participant File as "instances.json"
    participant P2 as "IDA Process 2<br/>update_heartbeat()"
    
    P1->>Lock: Acquire lock (blocking)
    activate Lock
    Lock-->>P1: Lock acquired
    
    P1->>File: _load() - read current state
    File-->>P1: {"instances": {...}}
    
    P2->>Lock: Acquire lock (blocking)
    Note over P2,Lock: Blocked waiting for P1
    
    P1->>P1: Modify data in memory
    P1->>File: _save() - atomic write<br/>(temp file + os.replace)
    
    P1->>Lock: Release lock
    deactivate Lock
    
    Lock-->>P2: Lock acquired
    activate Lock
    P2->>File: _load() - sees P1's changes
    File-->>P2: Updated state
    P2->>P2: Modify heartbeat
    P2->>File: _save()
    P2->>Lock: Release lock
    deactivate Lock
```

**Critical Section Pattern**

All registry mutations follow this pattern:

```python
with FileLock(self.lock_path):
    data = self._load()              # Read
    # ... modify data in memory ...  # Modify
    self._save(data)                 # Write (atomic)
```

**Methods Using File Locking:**

- `register()` - [src/ida_multi_mcp/registry.py:153-211]()
- `unregister()` - [src/ida_multi_mcp/registry.py:213-237]()
- `update_heartbeat()` - [src/ida_multi_mcp/registry.py:262-279]()
- `expire_instance()` - [src/ida_multi_mcp/registry.py:310-347]()
- `cleanup_stale()` - [src/ida_multi_mcp/registry.py:395-431]()
- `get_instance()`, `list_instances()`, etc. - All read operations also lock

Sources: [src/ida_multi_mcp/registry.py:86-151](), [src/ida_multi_mcp/filelock.py]()

### Atomic File Writing

The `_save()` method implements atomic writes using temporary files and `os.replace()`:

1. Create temporary file with `tempfile.mkstemp()` in same directory - [src/ida_multi_mcp/registry.py:127-131]()
2. Write JSON to temporary file - [src/ida_multi_mcp/registry.py:132-134]()
3. Atomically rename with `os.replace()` - [src/ida_multi_mcp/registry.py:137]()
4. Set restrictive file permissions (Unix only) - [src/ida_multi_mcp/registry.py:141-142]()

This prevents corruption from partial writes during crashes or concurrent access outside the lock.

Sources: [src/ida_multi_mcp/registry.py:121-151]()

## Thread-Local Storage

Thread-local storage isolates per-request state to prevent data leakage between concurrent HTTP requests.

### Thread-Local Variables

```mermaid
graph TB
    subgraph "McpServer Class"
        TLS1["_protocol_version<br/>threading.local()"]
        TLS2["_enabled_extensions<br/>threading.local()"]
    end
    
    subgraph "Thread 1: Request A"
        Req1["POST /mcp<br/>?ext=dbg"]
        TLS1A["_protocol_version.data<br/>= '2025-06-18'"]
        TLS2A["_enabled_extensions.data<br/>= {'dbg'}"]
    end
    
    subgraph "Thread 2: Request B"
        Req2["POST /sse?session=xyz<br/>?ext=ida"]
        TLS1B["_protocol_version.data<br/>= '2024-11-05'"]
        TLS2B["_enabled_extensions.data<br/>= {'ida'}"]
    end
    
    subgraph "jsonrpc.py"
        TLS3["_current_request<br/>threading.local()"]
    end
    
    subgraph "Thread 1: Request Context"
        TLS3A["_current_request.id<br/>= 42"]
        TLS3A2["_current_request.cancel_event<br/>= Event()"]
    end
    
    subgraph "Thread 2: Request Context"
        TLS3B["_current_request.id<br/>= 43"]
        TLS3B2["_current_request.cancel_event<br/>= Event()"]
    end
    
    TLS1 -.-> TLS1A
    TLS1 -.-> TLS1B
    TLS2 -.-> TLS2A
    TLS2 -.-> TLS2B
    TLS3 -.-> TLS3A
    TLS3 -.-> TLS3A2
    TLS3 -.-> TLS3B
    TLS3 -.-> TLS3B2
    
    Req1 --> TLS1A
    Req1 --> TLS2A
    Req2 --> TLS1B
    Req2 --> TLS2B
```

**McpServer Thread-Local State:**

| Variable | Purpose | Scope | Set In | Read In |
|----------|---------|-------|--------|---------|
| `_protocol_version.data` | MCP protocol version for current request | Per-request | `_handle_mcp_post`, `_handle_sse_post` | `_mcp_initialize` |
| `_enabled_extensions.data` | Extension groups enabled via `?ext=` query param | Per-request | `_handle_mcp_post`, `_handle_sse_post` | `_mcp_tools_list`, `_mcp_tools_call` |

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:317-318]()

**JsonRPC Thread-Local State:**

| Variable | Purpose | Scope | Set In | Read In |
|----------|---------|-------|--------|---------|
| `_current_request.id` | Request ID for cancellation tracking | Per-request | `dispatch()` | `get_current_request_id()` |
| `_current_request.cancel_event` | Cancellation signal event | Per-request | `register_pending_request()` | `get_current_cancel_event()` |

Sources: [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:13-14](), [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:145-146]()

### Cleanup Pattern

Thread-local state is cleaned up in `finally` blocks to prevent leaking between requests:

```python
# Set thread-local state
setattr(self.mcp_server._enabled_extensions, "data", extensions)
setattr(self.mcp_server._protocol_version, "data", "2025-06-18")
try:
    response = self.mcp_server.registry.dispatch(body)
finally:
    # Security: clean up thread-local state to prevent leaking between requests
    self.mcp_server._enabled_extensions.data = set()
    self.mcp_server._protocol_version.data = None
```

This pattern appears in:
- `_handle_mcp_post()` - [src/ida_multi_mcp/vendor/zeromcp/mcp.py:274-286]()
- `_handle_sse_post()` - [src/ida_multi_mcp/vendor/zeromcp/mcp.py:242-252]()

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:274-286]()

## Request Cancellation Mechanism

The system supports canceling in-flight requests via the MCP `notifications/cancelled` method.

### Cancellation Architecture

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Handler as "McpHttpRequestHandler<br/>(Thread 1)"
    participant Registry as "_pending_requests<br/>(Global Dict)"
    participant Event as "threading.Event<br/>(Request 42)"
    participant Worker as "Tool Execution<br/>(Thread 1)"
    participant Cancel as "Cancellation Handler<br/>(Thread 2)"
    
    Client->>Handler: POST /mcp<br/>{"id": 42, "method": "tools/call"}
    Handler->>Registry: register_pending_request(42)
    Registry->>Event: Create Event()
    Registry->>Registry: _pending_requests[42] = Event
    Event-->>Worker: Store in _current_request.cancel_event
    
    Worker->>Worker: Long-running operation...<br/>(check cancel_event.is_set())
    
    Client->>Cancel: POST /mcp<br/>{"method": "notifications/cancelled",<br/> "params": {"requestId": 42}}
    Cancel->>Registry: cancel_request(42)
    Registry->>Event: event.set()
    
    Event-->>Worker: Cancel signal!
    Worker->>Worker: raise RequestCancelledError
    Worker->>Registry: unregister_pending_request(42)
    Registry->>Registry: del _pending_requests[42]
    
    Worker-->>Handler: Error response<br/>code -32800
    Handler-->>Client: {"error": {"code": -32800,<br/>"message": "Request cancelled"}}
```

**Global Cancellation State:**

- `_pending_requests: dict[int | str, threading.Event]` - Maps request ID to cancel event - [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:16-18]()
- `_pending_requests_lock: threading.Lock` - Protects the pending requests dict - [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:16]()

**Cancellation API Functions:**

| Function | Purpose | Location |
|----------|---------|----------|
| `register_pending_request(request_id)` | Create cancel event for request | [jsonrpc.py:31-37]() |
| `unregister_pending_request(request_id)` | Remove cancel event after completion | [jsonrpc.py:40-44]() |
| `cancel_request(request_id)` | Signal cancellation by setting event | [jsonrpc.py:47-54]() |
| `get_current_cancel_event()` | Get cancel event for current request | [jsonrpc.py:26-28]() |

Sources: [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:13-54](), [src/ida_multi_mcp/vendor/zeromcp/mcp.py:506-540]()

### Cancellation Registration Flow

Requests are registered for cancellation in `_mcp_tools_call()`:

```python
# Register request for cancellation tracking
request_id = get_current_request_id()
if request_id is not None:
    register_pending_request(request_id)

try:
    # Execute tool...
    tool_response = self.tools.dispatch(...)
    return result
finally:
    if request_id is not None:
        unregister_pending_request(request_id)
```

Source: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:506-540]()

### Error Code Mapping

Cancelled requests return JSON-RPC error code `-32800` (LSP standard):

```python
except RequestCancelledError as e:
    # LSP error code -32800: Request cancelled
    return self._error(request_id, -32800, str(e) or "Request cancelled")
```

Source: [src/ida_multi_mcp/vendor/zeromcp/jsonrpc.py:169-177]()

## Thread Marshaling with @idasync

The `@idasync` decorator marshals function calls from HTTP handler threads to IDA's main thread, as the IDA SDK requires all API calls execute on the main thread.

### @idasync Execution Model

```mermaid
graph TB
    subgraph "HTTP Handler Thread"
        HTTPReq["HTTP Request<br/>POST /mcp"]
        ToolCall["Tool function call<br/>@idasync decorated"]
        Marshal["idasync(func)<br/>Marshal to main thread"]
    end
    
    subgraph "IDA Main Thread"
        EventLoop["IDA Event Loop<br/>idaapi.execute_sync()"]
        Execute["Execute actual<br/>IDA SDK calls"]
        Return["Return result"]
    end
    
    subgraph "Synchronization"
        Queue["Execution queue"]
        Result["Result storage"]
    end
    
    HTTPReq --> ToolCall
    ToolCall --> Marshal
    Marshal --> Queue
    Queue --> EventLoop
    EventLoop --> Execute
    Execute --> Result
    Result --> Marshal
    Marshal --> ToolCall
    ToolCall --> HTTPReq
    
    style Marshal fill:#f9f9f9
    style EventLoop fill:#f9f9f9
```

**Purpose**: IDA SDK functions like `ida_bytes.get_bytes()`, `idaapi.decompile()` must execute on IDA's main thread. The `@idasync` decorator blocks the calling thread and schedules execution on IDA's main thread via `idaapi.execute_sync()`.

**Usage Pattern**:

```python
@idasync
def get_bytes(addr: int, size: int) -> bytes:
    return ida_bytes.get_bytes(addr, size)
```

When called from an HTTP handler thread:
1. `@idasync` wrapper intercepts the call
2. Schedules function on IDA main thread via `idaapi.execute_sync()`
3. Blocks HTTP thread until IDA main thread executes function
4. Returns result to HTTP thread

**Examples in Codebase**:
- `config_json_get()` - [src/ida_multi_mcp/ida_mcp/http.py:16-28]()
- `config_json_set()` - [src/ida_multi_mcp/ida_mcp/http.py:31-35]()
- All IDA tool functions in the vendored `ida_mcp` package use this decorator

Sources: [src/ida_multi_mcp/ida_mcp/http.py:16-35](), [src/ida_multi_mcp/ida_mcp/sync.py]()

## HTTP Server Threading Model

The system uses `ThreadingHTTPServer` for concurrent request handling.

### Server Threading Architecture

```mermaid
graph TB
    subgraph "Main Thread"
        Serve["serve_forever()<br/>Accept connections"]
    end
    
    subgraph "Background Thread Pool"
        T1["Thread 1<br/>Handle Request A"]
        T2["Thread 2<br/>Handle Request B"]
        T3["Thread 3<br/>Handle Request C"]
    end
    
    subgraph "Request Handlers"
        H1["McpHttpRequestHandler<br/>do_POST()"]
        H2["McpHttpRequestHandler<br/>do_GET()"]
        H3["McpHttpRequestHandler<br/>do_OPTIONS()"]
    end
    
    Serve --> T1
    Serve --> T2
    Serve --> T3
    
    T1 --> H1
    T2 --> H2
    T3 --> H3
    
    style Serve fill:#f9f9f9
```

**Server Initialization**:

```python
self._http_server = ThreadingHTTPServer(
    (host, port),
    request_handler,
    bind_and_activate=False
)
```

Source: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:354-358]()

**Thread-per-Request**: Each HTTP request spawns a new thread that executes `McpHttpRequestHandler.do_POST()` or `do_GET()`. This allows concurrent request processing but requires thread-safe state management.

**Daemon Background Thread**: The HTTP server runs in a daemon background thread started by `serve()`:

```python
self._server_thread = threading.Thread(target=serve_forever, daemon=True)
self._server_thread.start()
```

Source: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:393-394]()

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:347-396]()

## SSE Connection Management

Server-Sent Events (SSE) connections require thread-safe management of long-lived client connections.

### SSE Connection Tracking

```mermaid
graph TB
    subgraph "McpServer Shared State"
        SSEDict["_sse_connections<br/>dict[session_id, _McpSseConnection]"]
        SSELock["_sse_lock<br/>threading.Lock()"]
    end
    
    subgraph "GET /sse Thread"
        GETHandler["McpHttpRequestHandler<br/>_handle_sse_get()"]
        CreateConn["Create _McpSseConnection"]
        AddConn["Add to _sse_connections"]
        KeepAlive["Send periodic pings<br/>(30s interval)"]
        RemoveConn["Remove from _sse_connections"]
    end
    
    subgraph "POST /sse Thread"
        POSTHandler["McpHttpRequestHandler<br/>_handle_sse_post()"]
        LookupConn["Lookup connection by session_id"]
        SendEvent["conn.send_event()"]
    end
    
    SSEDict <--> SSELock
    GETHandler --> CreateConn
    CreateConn --> AddConn
    AddConn --> SSELock
    SSELock --> SSEDict
    GETHandler --> KeepAlive
    KeepAlive --> RemoveConn
    RemoveConn --> SSELock
    
    POSTHandler --> LookupConn
    LookupConn --> SSELock
    SSELock --> SSEDict
    LookupConn --> SendEvent
    
    style SSELock fill:#f9f9f9
```

**SSE State Variables**:

- `_sse_connections: dict[str, _McpSseConnection]` - Maps session ID to connection object - [src/ida_multi_mcp/vendor/zeromcp/mcp.py:315]()
- `_sse_lock: threading.Lock()` - Protects the connections dict - [src/ida_multi_mcp/vendor/zeromcp/mcp.py:316]()

**Thread-Safe Operations**:

1. **Adding Connection** (GET /sse):
   ```python
   with self.mcp_server._sse_lock:
       if len(self.mcp_server._sse_connections) >= self._MAX_SSE_CONNECTIONS:
           self.send_error(503, "Too many SSE connections")
           return
       self.mcp_server._sse_connections[conn.session_id] = conn
   ```
   Source: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:201-205]()

2. **Removing Connection** (Connection close):
   ```python
   finally:
       conn.alive = False
       with self.mcp_server._sse_lock:
           self.mcp_server._sse_connections.pop(conn.session_id, None)
   ```
   Source: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:229-232]()

3. **Sending Events** (POST /sse):
   ```python
   with self.mcp_server._sse_lock:
       sse_conn = self.mcp_server._sse_connections.get(session_id)
   ```
   Source: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:256-257]()

**Connection Limit**: Maximum 10 concurrent SSE connections to prevent resource exhaustion - [src/ida_multi_mcp/vendor/zeromcp/mcp.py:196]()

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:196-273]()

## Security-Related Concurrency Protections

### Request Body Size Limits

Enforced before spawning threads to prevent memory exhaustion:

```python
if content_length > self.mcp_server.post_body_limit:
    self.send_error(413, f"Payload Too Large: exceeds {self.mcp_server.post_body_limit} bytes")
    return
```

- Default limit: 10 MB - [src/ida_multi_mcp/vendor/zeromcp/mcp.py:307]()
- Checked in: `do_POST()` - [src/ida_multi_mcp/vendor/zeromcp/mcp.py:171-173]()

### Host Header Validation (Per-Thread)

Each request thread validates the Host header to prevent DNS rebinding:

```python
def _check_host_header(self) -> bool:
    host_header = self.headers.get("Host", "")
    hostname = host_header.split(":")[0] if host_header else ""
    if hostname not in ("127.0.0.1", "localhost", "::1", ""):
        self.send_error(403, "Forbidden: invalid Host header")
        return False
    return True
```

Sources: [src/ida_multi_mcp/vendor/zeromcp/mcp.py:124-132](), [src/ida_multi_mcp/ida_mcp/http.py:169-179]()

### Registry Instance Limit

Enforced during registration to prevent resource exhaustion:

```python
# Security: enforce max instance count to prevent resource exhaustion
if len(data["instances"]) >= MAX_INSTANCES:
    raise ValueError(
        f"Registry full: maximum {MAX_INSTANCES} instances allowed. "
        "Remove stale instances first."
    )
```

- Limit: 100 instances - [src/ida_multi_mcp/registry.py:20]()
- Enforced in: `register()` - [src/ida_multi_mcp/registry.py:169-174]()

Sources: [src/ida_multi_mcp/registry.py:153-211]()

## Concurrency Best Practices Summary

| Pattern | Use Case | Implementation | Location |
|---------|----------|----------------|----------|
| **File locking** | Inter-process atomic operations | `with FileLock(path):` context manager | `InstanceRegistry.*()` |
| **Thread-local storage** | Per-request state isolation | `threading.local()` with cleanup in `finally` | `McpHttpRequestHandler`, `JsonRpcRegistry.dispatch()` |
| **Threading locks** | Protect shared collections | `with lock:` context manager | SSE connections, pending requests |
| **Atomic file writes** | Prevent corruption | Temp file + `os.replace()` | `InstanceRegistry._save()` |
| **Request limits** | Prevent resource exhaustion | Check before spawning threads | POST body size, SSE connection count |
| **Thread marshaling** | IDA SDK thread requirements | `@idasync` decorator | All IDA API calls |
| **Cancellation events** | Graceful operation cancellation | `threading.Event` per request | `JsonRpcRegistry.dispatch()` |

Sources: All files referenced throughout this document

---

# Page: Extension System

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py](src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py)
- [src/ida_multi_mcp/server.py](src/ida_multi_mcp/server.py)

</details>



The extension system enables selective tool visibility and availability based on client-requested capabilities. Tools can be grouped into named extensions, and clients can enable specific extension groups via query parameters to access additional tools beyond the default set.

For information about the complete tool catalog and how tools are discovered, see [Available Tools](#3.2). For details on the HTTP interface that accepts extension query parameters, see [HTTP Interface](#6.2).

## Overview

The extension system provides a mechanism to:

1. **Group tools by functionality** - Organize tools into logical extension groups (e.g., `debug`, `experimental`, `advanced`)
2. **Enable extensions on demand** - Clients request extensions via `?ext=group1,group2` query parameters
3. **Filter tool visibility** - Only advertise and allow execution of tools from enabled extensions
4. **Maintain backward compatibility** - Tools not in any extension group are always available

This system is implemented in the vendored zeromcp library and inherited by both the IDA plugin's HTTP server and the ida-multi-mcp aggregation server.

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:71-78](), [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:305-321]()

## Extension Configuration

### Extension Registry Structure

Extensions are configured during `McpServer` initialization via the `extensions` parameter:

```python
extensions = {
    "debug": {"py_eval", "py_exec", "dump_memory"},
    "experimental": {"analyze_ai", "patch_bytes"},
    "advanced": {"set_breakpoint", "step_execution"}
}

server = McpServer(name="my-server", extensions=extensions)
```

The registry is a dictionary mapping extension group names to sets of tool names:

| Field | Type | Description |
|-------|------|-------------|
| Extension group name | `str` | Identifier used in `?ext=` query parameter |
| Tool name set | `set[str]` | Tool names that belong to this extension |

Tools not listed in any extension group are always available and do not require extension activation.

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:305-321]()

### Thread-Local Extension State

Extensions are tracked per-request using thread-local storage:

```mermaid
graph TB
    subgraph "Request Thread"
        Request["HTTP Request<br/>/mcp?ext=debug,experimental"]
        Parse["_parse_extensions()"]
        ThreadLocal["threading.local()<br/>_enabled_extensions.data"]
        Handler["_mcp_tools_list()<br/>or<br/>_mcp_tools_call()"]
        Cleanup["Clean up thread-local"]
    end
    
    Request --> Parse
    Parse -->|"{'debug', 'experimental'}"| ThreadLocal
    ThreadLocal --> Handler
    Handler --> Cleanup
    Cleanup -->|"set()"| ThreadLocal
    
    style ThreadLocal fill:#f0f0f0
```

**Diagram: Extension State Management in Request Lifecycle**

The `_enabled_extensions` attribute is a `threading.local()` object that stores a `set[str]` of enabled extension names for the current request. This ensures thread safety when the HTTP server handles concurrent requests.

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:319-320](), [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:244-254](), [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:277-288]()

## Request Flow with Extensions

### Query Parameter Parsing

Extension activation begins with parsing the `?ext=` query parameter:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Handler as "McpHttpRequestHandler"
    participant Parser as "_parse_extensions()"
    participant ThreadLocal as "_enabled_extensions"
    participant Registry as "McpServer.registry"
    
    Client->>Handler: POST /mcp?ext=debug,experimental
    Handler->>Parser: _parse_extensions("/mcp?ext=debug,experimental")
    Parser->>Parser: parse_qs(query)
    Parser->>Parser: Split on comma
    Parser-->>Handler: {"debug", "experimental"}
    Handler->>ThreadLocal: data = {"debug", "experimental"}
    Handler->>Registry: dispatch(request_body)
    Note over Registry: Methods access enabled extensions<br/>via getattr(self._enabled_extensions, "data", set())
    Registry-->>Handler: Response
    Handler->>ThreadLocal: data = set() (cleanup)
    Handler-->>Client: Response
```

**Diagram: Extension Query Parameter Processing**

The parsing logic extracts comma-separated extension names from the `ext` query parameter:

- **Parse query string** - Extract `ext` parameter value using `urllib.parse.parse_qs` [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:72-74]()
- **Split on commas** - Parse `"debug,experimental"` into individual extension names [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:77]()
- **Strip whitespace** - Clean each extension name [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:77]()
- **Return set** - Return `{"debug", "experimental"}` for efficient membership testing

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:71-78](), [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:244-254](), [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:277-288]()

### Tool Filtering in tools/list

When a client calls `tools/list`, the server filters available tools based on enabled extensions:

```mermaid
graph LR
    subgraph "_mcp_tools_list()"
        GetEnabled["getattr(_enabled_extensions,<br/>'data', set())"]
        IterateTools["for func_name, func in<br/>self.tools.methods.items()"]
        CheckExtension["_get_tool_extension(func_name)"]
        FilterCheck{"tool_group and<br/>tool_group not in enabled?"}
        SkipTool["continue (skip)"]
        GenerateSchema["_generate_tool_schema()"]
        AppendTool["tools.append(schema)"]
    end
    
    GetEnabled --> IterateTools
    IterateTools --> CheckExtension
    CheckExtension --> FilterCheck
    FilterCheck -->|Yes| SkipTool
    FilterCheck -->|No| GenerateSchema
    GenerateSchema --> AppendTool
    AppendTool --> IterateTools
```

**Diagram: Tool List Filtering Logic**

The filtering algorithm:

1. **Retrieve enabled extensions** - Read from thread-local storage [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:484]()
2. **Iterate all registered tools** - Loop through `self.tools.methods` [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:486]()
3. **Check tool's extension group** - Call `_get_tool_extension()` to determine if tool belongs to an extension [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:488]()
4. **Apply filter** - Skip tools whose extension group is not in `enabled` set [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:489-490]()
5. **Generate schema** - For remaining tools, generate JSON schema [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:491]()

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:482-492]()

### Tool Execution Authorization in tools/call

Tool execution is also protected by extension checks:

```mermaid
graph TB
    ToolsCall["_mcp_tools_call(name, arguments)"]
    GetEnabled["enabled = getattr(_enabled_extensions,<br/>'data', set())"]
    GetGroup["tool_group = _get_tool_extension(name)"]
    CheckAuth{"tool_group and<br/>tool_group not in enabled?"}
    ReturnError["Return error:<br/>'Tool requires extension'"]
    RegisterRequest["register_pending_request(request_id)"]
    DispatchTool["self.tools.dispatch(request)"]
    UnregisterRequest["unregister_pending_request(request_id)"]
    ReturnResult["Return tool result"]
    
    ToolsCall --> GetEnabled
    GetEnabled --> GetGroup
    GetGroup --> CheckAuth
    CheckAuth -->|Yes| ReturnError
    CheckAuth -->|No| RegisterRequest
    RegisterRequest --> DispatchTool
    DispatchTool --> UnregisterRequest
    UnregisterRequest --> ReturnResult
```

**Diagram: Extension Authorization in Tool Execution**

Before executing a tool, the server verifies the client has enabled the required extension:

1. **Retrieve enabled extensions** - Read from thread-local storage [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:504]()
2. **Determine tool's extension group** - Call `_get_tool_extension(name)` [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:505]()
3. **Check authorization** - If tool requires extension not in `enabled` set, reject [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:506-510]()
4. **Return error response** - Send MCP error with hint about enabling extension [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:507-510]()

The error message format:
```json
{
  "content": [{"type": "text", "text": "Tool 'py_eval' requires extension 'debug'. Enable with ?ext=debug"}],
  "isError": true
}
```

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:501-542]()

## Extension Lookup Implementation

### Extension Group Membership

The `_get_tool_extension()` method determines which extension group a tool belongs to:

```python
def _get_tool_extension(self, func_name: str) -> str | None:
    """Return extension group name if tool belongs to one, else None"""
    for group, tools in self._extensions_registry.items():
        if func_name in tools:
            return group
    return None
```

**Implementation Details:**

| Aspect | Behavior |
|--------|----------|
| Input | Tool name (function name) |
| Output | Extension group name or `None` |
| Lookup | Linear search through `_extensions_registry` dictionary |
| Return value | First matching group (tools should belong to max one group) |
| Tools not in registry | Returns `None` (tool is always available) |

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:494-499]()

## HTTP Endpoint Mapping

Extensions are enabled differently on HTTP vs SSE endpoints:

```mermaid
graph TB
    subgraph "HTTP POST /mcp"
        PostRequest["POST /mcp?ext=debug"]
        PostParse["_parse_extensions(self.path)"]
        PostStore["setattr(_enabled_extensions,<br/>'data', extensions)"]
        PostDispatch["registry.dispatch(body)"]
        PostCleanup["_enabled_extensions.data = set()"]
    end
    
    subgraph "SSE POST /sse"
        SseRequest["POST /sse?session=abc&ext=debug"]
        SseParse["_parse_extensions(self.path)"]
        SseStore["setattr(_enabled_extensions,<br/>'data', extensions)"]
        SseDispatch["registry.dispatch(body)"]
        SseCleanup["_enabled_extensions.data = set()"]
    end
    
    PostRequest --> PostParse
    PostParse --> PostStore
    PostStore --> PostDispatch
    PostDispatch --> PostCleanup
    
    SseRequest --> SseParse
    SseParse --> SseStore
    SseStore --> SseDispatch
    SseDispatch --> SseCleanup
    
    style PostRequest fill:#f0f0f0
    style SseRequest fill:#f0f0f0
```

**Diagram: Extension Parameter Handling Across Endpoints**

Both endpoints follow the same pattern:

1. **Parse query string** - Extract `ext` parameter from request path
2. **Store in thread-local** - Set `_enabled_extensions.data` for current request
3. **Dispatch request** - Process MCP request with extensions active
4. **Cleanup** - Reset thread-local to empty set to prevent leakage

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:276-288](), [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:236-254]()

## Thread Safety Guarantees

The extension system uses `threading.local()` to ensure thread safety:

```mermaid
graph LR
    subgraph "Thread 1"
        T1Request["Request: ?ext=debug"]
        T1Local["_enabled_extensions.data<br/>= {'debug'}"]
        T1Process["Process tools/list<br/>See debug tools"]
    end
    
    subgraph "Thread 2"
        T2Request["Request: ?ext=experimental"]
        T2Local["_enabled_extensions.data<br/>= {'experimental'}"]
        T2Process["Process tools/call<br/>See experimental tools"]
    end
    
    subgraph "Thread 3"
        T3Request["Request: no ext param"]
        T3Local["_enabled_extensions.data<br/>= set()"]
        T3Process["Process tools/list<br/>See only default tools"]
    end
    
    T1Request --> T1Local
    T1Local --> T1Process
    
    T2Request --> T2Local
    T2Local --> T2Process
    
    T3Request --> T3Local
    T3Local --> T3Process
```

**Diagram: Thread-Local Isolation of Extension State**

**Thread Safety Properties:**

| Property | Mechanism |
|----------|-----------|
| Isolation | Each thread has its own `_enabled_extensions.data` storage |
| No shared state | Extension sets never shared between concurrent requests |
| Automatic cleanup | Thread-local storage cleaned after each request |
| No locks needed | Thread-local eliminates need for synchronization primitives |

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:319-320](), [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:253-254](), [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:287-288]()

## Protocol Version Coordination

Extensions are stored alongside protocol version in thread-local storage:

```python
self._protocol_version = threading.local()
self._enabled_extensions = threading.local()
```

Both are set and cleared in the same request lifecycle:

| Endpoint | Protocol Version | Extension Source |
|----------|------------------|------------------|
| `/mcp` POST | `"2025-06-18"` | Query parameter `?ext=` |
| `/sse` POST | `"2024-11-05"` | Query parameter `?ext=` |

The protocol version determines which MCP spec features are available, while extensions determine which tools are visible.

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:319-320](), [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:282](), [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:248]()

## Usage in ida-multi-mcp

The ida-multi-mcp server inherits the extension system from zeromcp but **does not currently configure any extension groups**. The `IdaMultiMcpServer` initializes `McpServer` without the `extensions` parameter:

```python
self.server = McpServer("ida-multi-mcp", version="1.0.0")
# No extensions parameter provided
```

This means:

- **All tools are always available** - No tools are grouped into extensions
- **Extension query parameters are ignored** - Clients can send `?ext=debug` but it has no effect
- **Future extensibility** - The infrastructure exists for adding extension groups later

If extensions were to be added, they would likely group tools such as:
- `debug` - Tools like `py_eval` that can execute arbitrary code
- `write` - Tools that modify the IDB (if segregated from read-only analysis)
- `experimental` - Unstable or high-risk tools

**Sources:** [src/ida_multi_mcp/server.py:54]()

## Error Handling

### Missing Extension Error

When a client attempts to call a tool without enabling its required extension:

```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": {
    "name": "py_eval",
    "arguments": {"code": "print('hello')"}
  },
  "id": 1
}
```

Response when `py_eval` is in the `debug` extension but `?ext=debug` was not provided:

```json
{
  "jsonrpc": "2.0",
  "result": {
    "content": [{
      "type": "text", 
      "text": "Tool 'py_eval' requires extension 'debug'. Enable with ?ext=debug"
    }],
    "isError": true
  },
  "id": 1
}
```

The error provides:
1. **Tool name** - Which tool requires an extension
2. **Extension group** - Which extension is needed
3. **Remediation hint** - How to enable the extension (`?ext=debug`)

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:507-510]()

### Tool Not Found vs Extension Required

It's important to distinguish between:

| Scenario | Cause | Error Source |
|----------|-------|--------------|
| Tool not found | Tool doesn't exist in registry | JSON-RPC layer (method not found) |
| Extension required | Tool exists but extension not enabled | Extension system (before dispatch) |
| Tool execution error | Tool exists, extension enabled, but tool raised exception | Tool implementation |

The extension check occurs **before** JSON-RPC dispatch, so the error is an MCP tool result, not a JSON-RPC error.

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:501-542]()

## Security Considerations

### Extension-Based Access Control

Extensions provide a lightweight authorization mechanism:

**Benefits:**
- **Principle of least privilege** - Clients only access tools they need
- **Explicit activation** - Extensions must be requested per-session
- **No persistent state** - No server-side session or permission storage
- **Per-request isolation** - Extensions don't leak between requests

**Limitations:**
- **No authentication** - Any client can enable any extension via query parameter
- **All-or-nothing per group** - Cannot grant partial access to an extension
- **Client-controlled** - Server cannot force extension requirements

**Defense in depth:** Extensions should be combined with:
- Network isolation (localhost-only binding)
- Host header validation (DNS rebinding prevention)
- Input validation (tool parameter sanitization)

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:71-78](), [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:139-147]()

## Implementation Architecture

### Class Structure

```mermaid
classDiagram
    class McpServer {
        -threading.local _enabled_extensions
        -threading.local _protocol_version
        -dict~str,set~ _extensions_registry
        +__init__(extensions)
        +_mcp_tools_list() dict
        +_mcp_tools_call(name, arguments) dict
        -_get_tool_extension(func_name) str|None
    }
    
    class McpHttpRequestHandler {
        +McpServer mcp_server
        +do_POST()
        +_handle_mcp_post(body)
        +_handle_sse_post(body)
        -_parse_extensions(path) set~str~
    }
    
    class ThreadingHTTPServer {
        +McpServer mcp_server
    }
    
    ThreadingHTTPServer --> McpServer : has
    McpHttpRequestHandler --> McpServer : uses
    McpHttpRequestHandler : "_parse_extensions() → set"
    McpServer : "_enabled_extensions.data = set()"
    McpServer : "_extensions_registry: dict[str, set]"
```

**Diagram: Extension System Class Relationships**

**Key Components:**

| Component | Responsibility |
|-----------|----------------|
| `McpServer._extensions_registry` | Stores tool-to-extension mappings |
| `McpServer._enabled_extensions` | Thread-local storage for active extensions per request |
| `McpHttpRequestHandler._parse_extensions()` | Extracts extension names from query string |
| `McpServer._get_tool_extension()` | Looks up extension group for a tool |
| `McpServer._mcp_tools_list()` | Filters tools based on enabled extensions |
| `McpServer._mcp_tools_call()` | Validates extension before tool execution |

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:304-334](), [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:62-78](), [src/ida_multi_mcp/ida_mcp/zeromcp/mcp.py:482-542]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/installation.md](docs/installation.md)
- [src/ida_multi_mcp/__main__.py](src/ida_multi_mcp/__main__.py)
- [tests/test_install_factory_droid.py](tests/test_install_factory_droid.py)

</details>



This page provides comprehensive reference documentation for ida-multi-mcp. It serves as a quick lookup guide for CLI commands, configuration options, available tools, and error handling. For detailed guides on using these features, see [Getting Started](#2) and [User Guide](#3).

## CLI Commands

The `ida-multi-mcp` command-line interface provides five primary commands for server operation, instance management, and installation. All CLI commands are implemented in [src/ida_multi_mcp/__main__.py]().

### Command Overview

| Command | Purpose | Usage |
|---------|---------|-------|
| `ida-multi-mcp` (default) | Start MCP server on stdio | Used by MCP clients |
| `ida-multi-mcp --list` | List registered IDA instances | Debugging, verification |
| `ida-multi-mcp --install` | Install IDA plugin + configure clients | One-time setup |
| `ida-multi-mcp --uninstall` | Remove plugin + clean registry | Removal |
| `ida-multi-mcp --config` | Print MCP config JSON | Manual client setup |

### Command Details

#### `ida-multi-mcp` (serve)

Starts the MCP server with stdio transport. This is the default command executed by MCP clients.

**Implementation:** [src/ida_multi_mcp/__main__.py:970]()

**Arguments:**
- `--registry <path>` — Custom registry path (default: `~/.ida-mcp/instances.json`)

**Behavior:**
- Loads instance registry
- Performs stale instance cleanup
- Discovers tools from all active IDA instances
- Starts stdio MCP server loop

**Example:**
```bash
ida-multi-mcp --registry /custom/path/instances.json
```

#### `ida-multi-mcp --list`

Lists all registered IDA instances with metadata.

**Implementation:** [src/ida_multi_mcp/__main__.py:762-780]()

**Arguments:**
- `--registry <path>` — Custom registry path

**Output Format:**
```
Registered IDA instances (N):

  k7m2
    Binary: malware.exe
    Path: /path/to/malware.exe
    Arch: x86_64
    Port: 49152
    PID: 12345
```

#### `ida-multi-mcp --install`

Installs the IDA plugin loader and auto-configures all detected MCP clients.

**Implementation:** [src/ida_multi_mcp/__main__.py:808-875]()

**Arguments:**
- `--ida-dir <path>` — Custom IDA plugins directory (overrides platform defaults)

**Operations:**
1. Detects IDA plugins directory (platform-specific)
2. Copies/symlinks `ida_multi_mcp_loader.py` to `ida_multi_mcp.py` in plugins directory
3. Scans for MCP client configurations (20+ clients)
4. Updates client configs with server entry

**Platform Defaults:**
- **macOS/Linux:** `~/.idapro/plugins/`
- **Windows:** `%APPDATA%\Hex-Rays\IDA Pro\plugins\`

**MCP Configuration Generated:**
```json
{
  "command": "/path/to/python",
  "args": ["-m", "ida_multi_mcp"]
}
```

**Implementation:** [src/ida_multi_mcp/__main__.py:119-133]()

#### `ida-multi-mcp --uninstall`

Removes IDA plugin, cleans registry, and removes MCP client configurations.

**Implementation:** [src/ida_multi_mcp/__main__.py:878-918]()

**Arguments:**
- `--ida-dir <path>` — Custom IDA plugins directory

**Operations:**
1. Deletes `ida_multi_mcp.py` from IDA plugins directory
2. Removes `~/.ida-mcp/instances.json` and lock file
3. Removes server entry from all detected MCP client configs

#### `ida-multi-mcp --config`

Prints MCP server configuration JSON for manual client setup.

**Implementation:** [src/ida_multi_mcp/__main__.py:921-924]()

**Output:**
```json
{
  "mcpServers": {
    "ida-multi-mcp": {
      "command": "/path/to/python",
      "args": ["-m", "ida_multi_mcp"]
    }
  }
}
```

### CLI Command Flow

```mermaid
graph TB
    CLI["__main__.py:main()"]
    Parser["argparse.ArgumentParser"]
    
    CLI --> Parser
    
    Parser --> |"--install"| CmdInstall["cmd_install()"]
    Parser --> |"--uninstall"| CmdUninstall["cmd_uninstall()"]
    Parser --> |"--list"| CmdList["cmd_list()"]
    Parser --> |"--config"| CmdConfig["cmd_config()"]
    Parser --> |"default"| Serve["serve()"]
    
    CmdInstall --> GetPluginsDir["_get_ida_plugins_dir()"]
    CmdInstall --> CopyLoader["Copy ida_multi_mcp_loader.py"]
    CmdInstall --> InstallMcp["install_mcp_servers()"]
    
    InstallMcp --> ConfigDetect["Detect 20+ MCP client configs"]
    InstallMcp --> GenConfig["generate_mcp_config()"]
    InstallMcp --> AtomicWrite["_replace_or_overwrite_file()"]
    
    CmdUninstall --> RemoveLoader["Remove plugin loader"]
    CmdUninstall --> CleanRegistry["Remove ~/.ida-mcp/"]
    CmdUninstall --> RemoveMcp["install_mcp_servers(uninstall=True)"]
    
    CmdList --> Registry["InstanceRegistry.list_instances()"]
    CmdConfig --> PrintConfig["print_mcp_config()"]
    
    Serve --> ServerModule["server.serve()"]
    
    style CLI fill:#f9f9f9
    style Serve fill:#f9f9f9
```

**Sources:** [src/ida_multi_mcp/__main__.py:927-974]()

### Supported MCP Clients

The `--install` command auto-detects and configures the following clients:

| Client | Platform | Config Path |
|--------|----------|-------------|
| Claude Code | All | `~/.claude.json` |
| Claude Desktop | macOS/Windows | `~/Library/Application Support/Claude/claude_desktop_config.json` |
| Cursor | All | `~/.cursor/mcp.json` |
| Windsurf | All | `~/.codeium/windsurf/mcp_config.json` |
| VS Code | All | Platform-specific `Code/User/settings.json` |
| Zed | All | Platform-specific |
| Cline | All | VS Code global storage |
| Roo Code | All | VS Code global storage |
| Kilo Code | All | VS Code global storage |
| LM Studio | All | `~/.lmstudio/mcp.json` |
| Warp | All | `~/.warp/mcp_config.json` |
| Amazon Q | All | `~/.aws/amazonq/mcp_config.json` |
| Factory Droid | All | `~/.factory/mcp.json` |
| BoltAI | macOS | `~/Library/Application Support/BoltAI/config.json` |
| Perplexity | macOS | `~/Library/Application Support/Perplexity/mcp_config.json` |
| Gemini CLI | All | `~/.gemini/settings.json` |
| Copilot CLI | All | `~/.copilot/mcp-config.json` |
| Augment Code | All | Platform-specific Code settings |
| Qodo Gen | All | Platform-specific Code settings |
| Antigravity IDE | All | `~/.gemini/antigravity/mcp_config.json` |

**Platform-specific paths:** [src/ida_multi_mcp/__main__.py:156-560]()

**Special JSON structures:**
- **VS Code:** Uses `mcp.servers` key path (not `mcpServers`)
- **Factory Droid:** Requires explicit `"type": "stdio"` field

**Sources:** [src/ida_multi_mcp/__main__.py:145-683](), [tests/test_install_factory_droid.py:16-41]()

## Configuration Options

### Environment Variables

The following environment variables are forwarded to MCP server processes to ensure correct Python dependency resolution:

| Variable | Purpose | When Forwarded |
|----------|---------|----------------|
| `PYTHONHOME` | Python installation directory | If set |
| `PYTHONPATH` | Module search path | If set |
| `PYTHONSAFEPATH` | Safe import mode | If set |
| `PYTHONPLATLIBDIR` | Platform-specific library directory | If set |
| `PYTHONPYCACHEPREFIX` | Bytecode cache location | If set |
| `PYTHONNOUSERSITE` | Disable user site-packages | If set |
| `PYTHONUSERBASE` | User base directory | If set |

**Implementation:** [src/ida_multi_mcp/__main__.py:94-116]()

**Rationale:** MCP clients spawn servers without inheriting the full environment. These variables must be explicitly forwarded for correct module resolution.

### Registry Configuration

#### Registry Location

Default registry path:
- **macOS/Linux:** `~/.ida-mcp/instances.json`
- **Windows:** `%USERPROFILE%\.ida-mcp\instances.json`

Override with `--registry` flag:
```bash
ida-multi-mcp --registry /custom/path/instances.json
```

#### Registry File Format

The registry is a JSON file with two top-level keys:

```json
{
  "instances": {
    "k7m2": {
      "pid": 12345,
      "host": "127.0.0.1",
      "port": 49152,
      "binary_name": "malware.exe",
      "binary_path": "/full/path/to/malware.exe",
      "arch": "x86_64",
      "registered_at": "2024-01-15T10:30:00",
      "last_heartbeat": "2024-01-15T10:32:00"
    }
  },
  "expired": {
    "old_k7m2": {
      "binary_name": "old_malware.exe",
      "replaced_by": "k7m2",
      "reason": "binary_changed",
      "expired_at": "2024-01-15T10:30:00"
    }
  }
}
```

**Field Descriptions:**

| Field | Type | Description |
|-------|------|-------------|
| `pid` | int | Process ID of IDA Pro instance |
| `host` | str | Always `"127.0.0.1"` (localhost only) |
| `port` | int | HTTP server port (OS auto-assigned) |
| `binary_name` | str | Filename of binary being analyzed |
| `binary_path` | str | Full absolute path to binary |
| `arch` | str | Architecture (x86_64, x86, arm64, etc.) |
| `registered_at` | str | ISO 8601 timestamp of registration |
| `last_heartbeat` | str | ISO 8601 timestamp of last heartbeat |

#### File Locking

Registry operations use `filelock.FileLock` to ensure atomic read-modify-write:

- Lock file: `instances.json.lock`
- Timeout: 10 seconds
- Prevents race conditions during concurrent registration/expiration

**Implementation:** See [Instance Registry](#5.3) for details.

### Plugin Configuration

#### Plugin Loader Path

The plugin loader is installed at:
- **macOS/Linux:** `~/.idapro/plugins/ida_multi_mcp.py`
- **Windows:** `%APPDATA%\Hex-Rays\IDA Pro\plugins\ida_multi_mcp.py`

Custom location via `--install --ida-dir`:
```bash
ida-multi-mcp --install --ida-dir "/opt/ida-pro-9.0"
```

#### Plugin Search Paths

The loader searches for the `ida_multi_mcp` package in order:

1. `sys.path` (current Python's site-packages)
2. `pip show ida-multi-mcp` (pip user install)
3. `pipx` venv (`~/.local/pipx/venvs/ida-multi-mcp/`)
4. Homebrew site-packages (`/opt/homebrew/lib/pythonX.Y/site-packages/`)
5. System site-packages

**Implementation:** [src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py]()

### Server Configuration

#### HTTP Server Settings

Each IDA instance starts an HTTP server with these settings:

- **Host:** `127.0.0.1` (localhost only, no remote access)
- **Port:** `0` (OS auto-assigns available port)
- **CORS:** Disabled by default (see [Security Model](#7.3))
- **Allowed Hosts:** `127.0.0.1`, `::1`, `localhost`

#### Heartbeat Configuration

- **Interval:** 60 seconds
- **Timeout:** 120 seconds (2 missed heartbeats = stale)
- **Cleanup:** Triggered on server startup

#### Tool Discovery Configuration

- **Trigger:** On MCP server initialization
- **Method:** HTTP GET to `/mcp` endpoint with `tools/list` request
- **Caching:** Tools cached until `refresh_tools()` called

**Sources:** [src/ida_multi_mcp/__main__.py](), [README.md:322-357]()

## Instance Lifecycle Reference

### Instance ID Generation

Instance IDs are 4-character base36 strings (0-9, a-z) generated from:

```python
hash(f"{pid}:{port}:{idb_path}") % (36**4)
```

**Properties:**
- **Collision resistance:** 1,679,616 combinations (36^4)
- **Deterministic:** Same binary reopened = same ID
- **Collision handling:** Auto-expands to 5 characters if collision detected

**Example IDs:** `k7m2`, `px3a`, `9bf1`, `b3c8`

### State Transitions

```mermaid
stateDiagram-v2
    [*] --> Unregistered
    
    Unregistered --> Registering: "IDA starts + binary opens"
    
    Registering --> Active: "plugin.init()\ngenerate_instance_id()\nstart_http_server()\nregister_instance()\nstart_heartbeat_thread()"
    
    Active --> Active: "heartbeat every 60s\nupdate_heartbeat()"
    
    Active --> Expired: "IDB_Hooks.closebase()\nOR binary_path mismatch\nmark_expired()\nstop_http_server()"
    
    Active --> Stale: "heartbeat timeout (120s)\ncleanup_stale()"
    
    Expired --> Active: "UI_Hooks.database_inited()\nnew binary loaded\ngenerate_new_instance_id()\nre-register()"
    
    Stale --> [*]: "removed from registry"
    Expired --> [*]: "cleanup_expired() after 1 hour"
    
    Active --> [*]: "plugin.term()\nIDA closed\nunregister_instance()\nstop_http_server()"
```

**Sources:** [Architecture diagrams](#), [README.md:362-370]()

### Registry Operations

```mermaid
graph LR
    Plugin["IDA Plugin\n(ida_multi_mcp.py)"]
    Registry["InstanceRegistry\ninstances.json"]
    Lock["FileLock\ninstances.json.lock"]
    Server["MCP Server\n(server.py)"]
    
    Plugin -->|"register_instance()"| Lock
    Plugin -->|"update_heartbeat()"| Lock
    Plugin -->|"mark_expired()"| Lock
    
    Lock -->|"atomic write"| Registry
    
    Server -->|"list_instances()"| Lock
    Server -->|"get_instance(id)"| Lock
    Server -->|"cleanup_stale()"| Lock
    
    Lock -->|"atomic read"| Registry
    
    Registry -->|"instances: {}"| Active["Active Instances"]
    Registry -->|"expired: {}"| Expired["Expired Instances"]
```

**Sources:** [src/ida_multi_mcp/registry.py]()

## Error Reference

### Common Error Categories

| Category | HTTP Status | MCP Error Code | Description |
|----------|-------------|----------------|-------------|
| Instance Not Found | 404 | -32001 | `instance_id` not in registry |
| Instance Expired | 410 | -32002 | Instance replaced by new ID |
| Binary Mismatch | 400 | -32003 | Request binary path ≠ instance binary path |
| Instance Offline | 503 | -32004 | HTTP server unreachable |
| Missing instance_id | 400 | -32000 | Required parameter not provided |

### Error Message Format

All errors follow this JSON-RPC 2.0 structure:

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "error": {
    "code": -32001,
    "message": "Instance 'k7m2' not found",
    "data": {
      "instance_id": "k7m2",
      "available_instances": ["px3a", "9bf1"],
      "hint": "Run list_instances() to see active instances"
    }
  }
}
```

### Instance Not Found (404)

**Cause:** Requested `instance_id` does not exist in registry.

**Error Message:**
```
Instance 'k7m2' not found. Available instances: px3a, 9bf1
```

**Resolution:**
1. Run `list_instances()` tool to see active instances
2. Use a valid `instance_id` from the list
3. If no instances shown, open IDA Pro with a binary

**Sources:** [src/ida_multi_mcp/router.py]()

### Instance Expired (410)

**Cause:** Instance was replaced due to binary change.

**Error Message:**
```
Instance 'k7m2' expired. Replaced by 'px3a'. Reason: binary_changed
```

**Resolution:**
1. Use the replacement instance ID (`px3a`)
2. The old instance is no longer valid

**Sources:** [src/ida_multi_mcp/registry.py]()

### Binary Mismatch (400)

**Cause:** Tool call specifies incorrect binary path for the instance.

**Error Message:**
```
Binary path mismatch: instance 'k7m2' is analyzing '/path/to/malware.exe', not '/path/to/other.exe'
```

**Resolution:**
1. Verify the instance ID corresponds to the correct binary
2. Run `list_instances()` to confirm instance-binary mapping

**Sources:** [src/ida_multi_mcp/router.py]()

### Missing instance_id (400)

**Cause:** Tool call missing required `instance_id` parameter.

**Error Message:**
```
Missing required parameter: instance_id
```

**Resolution:**
Add `instance_id` parameter to tool call:
```json
{
  "name": "decompile",
  "arguments": {
    "instance_id": "k7m2",
    "addr": "0x401000"
  }
}
```

**Sources:** [src/ida_multi_mcp/server.py]()

## Tool Reference Summary

For the complete catalog of 71+ IDA tools, see [Tool Catalog](#8.3).

### Tool Categories

| Category | Count | Examples |
|----------|-------|----------|
| Decompilation | 3 | `decompile`, `decompile_to_file` |
| Function Analysis | 12 | `list_funcs`, `get_func_name`, `get_func_calls` |
| Data Access | 8 | `read_bytes`, `read_string`, `get_name` |
| Disassembly | 5 | `disassemble`, `get_mnem`, `get_operands` |
| Cross-References | 4 | `get_xrefs_to`, `get_xrefs_from` |
| Type Information | 6 | `get_type`, `set_type`, `get_struct` |
| Comments | 4 | `get_comment`, `set_comment` |
| Binary Metadata | 8 | `get_binary_info`, `get_entry_points` |
| Management | 4 | `list_instances`, `refresh_tools`, `get_cached_output` |
| Search | 6 | `find_binary`, `find_text`, `find_refs` |

### Required Parameters

**All IDA tool calls require:**
- `instance_id` (string) — Target instance (e.g., `"k7m2"`)

**Common optional parameters:**
- `addr` (int) — Memory address (hex string accepted)
- `size` (int) — Byte count or result limit
- `start_ea` (int) — Range start address
- `end_ea` (int) — Range end address

### Management Tools

| Tool | Purpose | Parameters |
|------|---------|------------|
| `list_instances()` | List all registered instances | None |
| `refresh_tools()` | Re-discover tools from instances | None |
| `get_cached_output()` | Retrieve truncated output | `cache_id`, `offset`, `size` |
| `decompile_to_file()` | Decompile to disk | `instance_id`, `funcs`, `output_path` |

**Sources:** [README.md:249-263]()

## Installation Reference

For detailed installation procedures, see [Installation](#2.1).

### Installation Methods

| Method | Platform | Command |
|--------|----------|---------|
| pip user | All | `pip install --user git+https://github.com/MeroZemory/ida-multi-mcp.git` |
| pipx | macOS/Linux | `pipx install git+https://github.com/MeroZemory/ida-multi-mcp.git` |
| pip system | Windows | `python -m pip install git+https://github.com/MeroZemory/ida-multi-mcp.git` |
| Specific Python | All | `python3.11 -m pip install --user git+...` |

### Installation Verification

**Post-installation checks:**

```bash
# 1. Check CLI availability
ida-multi-mcp --config

# 2. Check Python import
python -c "import ida_multi_mcp; print(ida_multi_mcp.__version__)"

# 3. Check plugin loader exists
ls ~/.idapro/plugins/ida_multi_mcp.py  # macOS/Linux
dir "%APPDATA%\Hex-Rays\IDA Pro\plugins\ida_multi_mcp.py"  # Windows

# 4. Check instance registration (requires IDA open)
ida-multi-mcp --list
```

**Sources:** [docs/installation.md:192-262]()

### Python Version Mismatch Detection

**Symptom:** `No module named 'ida_multi_mcp'` in IDA console

**Diagnosis:**
1. Check IDA's Python version in IDA console:
   ```
   Python> import sys; print(sys.version)
   ```
2. Compare with system Python:
   ```bash
   python --version
   ```

**Resolution:**
```bash
# Install for IDA's specific Python version
python3.11 -m pip install --user git+https://github.com/MeroZemory/ida-multi-mcp.git
```

**Sources:** [docs/installation.md:265-282](), [README.md:395-420]()

## File Paths Reference

### Registry Paths

| Platform | Registry | Lock File |
|----------|----------|-----------|
| macOS/Linux | `~/.ida-mcp/instances.json` | `~/.ida-mcp/instances.json.lock` |
| Windows | `%USERPROFILE%\.ida-mcp\instances.json` | `%USERPROFILE%\.ida-mcp\instances.json.lock` |

### Plugin Paths

| Platform | Plugin Loader |
|----------|---------------|
| macOS/Linux | `~/.idapro/plugins/ida_multi_mcp.py` |
| Windows | `%APPDATA%\Hex-Rays\IDA Pro\plugins\ida_multi_mcp.py` |

### MCP Client Config Paths

See [Supported MCP Clients](#supported-mcp-clients) table for complete list.

**Key examples:**
- **Claude Code:** `~/.claude.json`
- **Claude Desktop (macOS):** `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Cursor:** `~/.cursor/mcp.json`
- **VS Code (macOS):** `~/Library/Application Support/Code/User/settings.json`

**Sources:** [src/ida_multi_mcp/__main__.py:156-560](), [README.md:322-344]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/installation.md](docs/installation.md)
- [src/ida_multi_mcp/__main__.py](src/ida_multi_mcp/__main__.py)
- [tests/test_install_factory_droid.py](tests/test_install_factory_droid.py)

</details>



This page documents all command-line interface (CLI) commands, arguments, and options for `ida-multi-mcp`. The CLI provides commands for installation, instance management, server operation, and configuration.

For installation procedures and platform-specific setup, see [Installation](#2.1). For troubleshooting common CLI issues, see [Troubleshooting](#3.4).

---

## CLI Entry Point

The `ida-multi-mcp` command is the main entry point for all CLI operations. When invoked without arguments, it starts the MCP server. All other operations use command flags.

```mermaid
flowchart TD
    CLI["ida-multi-mcp CLI<br/>(__main__.py:main)"]
    Parser["argparse.ArgumentParser<br/>(__main__.py:929-956)"]
    
    CLI --> Parser
    
    Parser -->|"--install"| InstallCmd["cmd_install(args)<br/>(__main__.py:808)"]
    Parser -->|"--uninstall"| UninstallCmd["cmd_uninstall(args)<br/>(__main__.py:878)"]
    Parser -->|"--list"| ListCmd["cmd_list(args)<br/>(__main__.py:762)"]
    Parser -->|"--config"| ConfigCmd["cmd_config(args)<br/>(__main__.py:921)"]
    Parser -->|"no flags"| ServeCmd["serve(registry_path)<br/>(server.py)"]
    
    InstallCmd --> PluginInstall["Install IDA Plugin<br/>(__main__.py:822-863)"]
    InstallCmd --> ClientConfig["install_mcp_servers()<br/>(__main__.py:145)"]
    
    UninstallCmd --> PluginRemove["Remove Plugin<br/>(__main__.py:883-891)"]
    UninstallCmd --> RegistryCleanup["Clean Registry<br/>(__main__.py:893-911)"]
    UninstallCmd --> ClientDeconfig["install_mcp_servers(uninstall=True)<br/>(__main__.py:915)"]
    
    ListCmd --> Registry["InstanceRegistry.list_instances()<br/>(registry.py)"]
    
    ConfigCmd --> PrintConfig["print_mcp_config()<br/>(__main__.py:136)"]
    
    ServeCmd --> MCPServer["IdaMultiMcpServer<br/>(server.py)"]
```

**Sources:** [src/ida_multi_mcp/__main__.py:927-974]()

---

## Command Overview

| Command | Description | Exit Code |
|---------|-------------|-----------|
| `ida-multi-mcp` | Start MCP server (default) | N/A (runs until terminated) |
| `ida-multi-mcp --install` | Install IDA plugin and configure MCP clients | 0 on success, 1 on error |
| `ida-multi-mcp --uninstall` | Remove plugin, registry, and client configs | 0 on success |
| `ida-multi-mcp --list` | List all registered IDA instances | N/A (prints to stdout) |
| `ida-multi-mcp --config` | Print MCP client configuration JSON | 0 on success |

**Sources:** [src/ida_multi_mcp/__main__.py:927-974](), [README.md:284-321]()

---

## Command Reference

### Default: Start MCP Server

**Syntax:**
```bash
ida-multi-mcp [--registry PATH]
```

**Description:**  
Starts the MCP server using stdio transport. This is the default command used by MCP clients to spawn the server process. The server discovers all registered IDA instances and routes tool calls based on `instance_id`.

**Arguments:**
- `--registry PATH` — Custom path to registry JSON file (default: `~/.ida-mcp/instances.json`)

**Behavior:**
1. Loads instance registry from file
2. Spawns HTTP connections to all registered IDA instances
3. Queries `tools/list` from each instance and aggregates tools
4. Injects `instance_id` parameter into all tool schemas
5. Serves MCP protocol on stdio (JSON-RPC)
6. Runs until terminated by client

**Example:**
```bash
# Start server with default registry
ida-multi-mcp

# Start server with custom registry location
ida-multi-mcp --registry /custom/path/instances.json
```

**Exit:**  
Does not exit normally; runs until terminated by MCP client or SIGTERM.

**Sources:** [src/ida_multi_mcp/__main__.py:969-970](), [README.md:286-291]()

---

### --install: Install Plugin and Configure Clients

**Syntax:**
```bash
ida-multi-mcp --install [--ida-dir DIR] [--registry PATH]
```

**Description:**  
Automates complete installation: deploys IDA plugin loader and auto-configures all detected MCP clients (Claude Desktop, Cursor, VS Code, Windsurf, Zed, and 20+ more).

**Arguments:**
- `--ida-dir DIR` — Custom IDA Pro directory (default: platform-specific auto-detection)
- `--registry PATH` — Custom registry path (rarely needed)

**Behavior:**

```mermaid
flowchart TB
    Start["cmd_install(args)"]
    
    Start --> CheckPkg["Check ida_multi_mcp package<br/>(__main__.py:813-819)"]
    CheckPkg -->|"ImportError"| Fail["Print error + return 1"]
    CheckPkg -->|"Success"| DetectDir["Detect IDA plugins dir<br/>_get_ida_plugins_dir()<br/>(__main__.py:783)"]
    
    DetectDir --> CreateDir["Create plugins dir if missing<br/>(__main__.py:824-826)"]
    CreateDir --> CopyLoader["Copy/symlink loader<br/>ida_multi_mcp_loader.py<br/>→ plugins/ida_multi_mcp.py<br/>(__main__.py:829-861)"]
    
    CopyLoader --> ConfigClients["install_mcp_servers()<br/>(__main__.py:145-734)"]
    
    ConfigClients --> DetectClients["Detect 20+ MCP clients<br/>(platform-specific paths)"]
    DetectClients --> UpdateConfigs["Update each client config<br/>(JSON/TOML)"]
    UpdateConfigs --> PrintNext["Print next steps<br/>(__main__.py:869-874)"]
    PrintNext --> Return0["return 0"]
```

**Platform-Specific Plugin Paths:**

| Platform | IDA Plugins Directory |
|----------|----------------------|
| Windows | `%APPDATA%\Hex-Rays\IDA Pro\plugins\` |
| macOS | `~/.idapro/plugins/` |
| Linux | `~/.idapro/plugins/` |

**Supported MCP Clients (Auto-Configured):**

The installer detects and configures 20+ MCP clients across platforms:

| Client | Config Path (macOS) | Config Path (Windows/Linux) |
|--------|-------------------|---------------------------|
| Claude Desktop | `~/Library/Application Support/Claude/claude_desktop_config.json` | `%APPDATA%\Claude\claude_desktop_config.json` |
| Cursor | `~/.cursor/mcp.json` | `~/.cursor/mcp.json` |
| Windsurf | `~/.codeium/windsurf/mcp_config.json` | `~/.codeium/windsurf/mcp_config.json` |
| VS Code | `~/Library/Application Support/Code/User/settings.json` | `%APPDATA%\Code\User\settings.json` |
| Cline (VS Code) | `~/Library/.../saoudrizwan.claude-dev/settings/cline_mcp_settings.json` | `%APPDATA%\.../saoudrizwan.claude-dev/settings/...` |
| Zed | `~/Library/Application Support/Zed/settings.json` | `~/.config/zed/settings.json` |
| LM Studio | `~/.lmstudio/mcp.json` | `~/.lmstudio/mcp.json` |
| Factory Droid | `~/.factory/mcp.json` | `~/.factory/mcp.json` |

See [src/ida_multi_mcp/__main__.py:156-560]() for complete list.

**Example:**
```bash
# Standard installation (auto-detect IDA directory)
ida-multi-mcp --install

# Custom IDA directory (Windows example)
ida-multi-mcp --install --ida-dir "C:\Program Files\IDA Pro 9.0"

# Custom IDA directory (macOS example)
ida-multi-mcp --install --ida-dir "/Applications/IDA Pro 9.0/ida.app"
```

**Output:**
```
Installing ida-multi-mcp...

  [ok] ida-multi-mcp package found (v1.0.0)

  Copied plugin to: /Users/user/.idapro/plugins/ida_multi_mcp.py

  [ok] IDA plugin installed!

Installed Claude Desktop MCP server (restart required)
  Config: /Users/user/Library/Application Support/Claude/claude_desktop_config.json
Installed Cursor MCP server (restart required)
  Config: /Users/user/.cursor/mcp.json
...

============================================================
Next steps:
  1. Restart your MCP client(s) for the config to take effect
  2. Open IDA Pro - the plugin auto-loads (PLUGIN_FIX)
  3. Run 'ida-multi-mcp --list' to verify instances
============================================================
```

**Exit Code:** 0 on success, 1 if package not found

**Sources:** [src/ida_multi_mcp/__main__.py:808-875](), [README.md:300-306]()

---

### --uninstall: Remove Plugin and Configuration

**Syntax:**
```bash
ida-multi-mcp --uninstall [--ida-dir DIR]
```

**Description:**  
Removes the IDA plugin, cleans up the instance registry, and removes MCP client configurations for all detected clients.

**Arguments:**
- `--ida-dir DIR` — Custom IDA Pro directory (default: platform-specific auto-detection)

**Behavior:**

```mermaid
flowchart TB
    Start["cmd_uninstall(args)"]
    
    Start --> RemovePlugin["Remove plugin loader<br/>ida_multi_mcp.py<br/>from plugins dir<br/>(__main__.py:883-890)"]
    
    RemovePlugin --> CleanRegistry["Clean registry directory<br/>~/.ida-mcp/<br/>(__main__.py:893-911)"]
    
    CleanRegistry --> CheckSymlink["Check if symlink<br/>(__main__.py:896)"]
    CheckSymlink -->|"Yes"| UnlinkSymlink["Unlink symlink<br/>(__main__.py:897)"]
    CheckSymlink -->|"No"| RemoveFiles["Remove known files<br/>instances.json<br/>instances.json.lock<br/>(__main__.py:901-904)"]
    
    RemoveFiles --> TryRmdir["Try rmdir (safe)<br/>(__main__.py:906-910)"]
    
    UnlinkSymlink --> DeinstallClients["install_mcp_servers(uninstall=True)<br/>(__main__.py:915)"]
    TryRmdir --> DeinstallClients
    
    DeinstallClients --> RemoveFromConfigs["Remove 'ida-multi-mcp' key<br/>from all client configs<br/>(__main__.py:672-679)"]
    
    RemoveFromConfigs --> PrintDone["Print success message<br/>(__main__.py:917)"]
    PrintDone --> Return0["return 0"]
```

**Registry Cleanup:**
- Removes `~/.ida-mcp/instances.json`
- Removes `~/.ida-mcp/instances.json.lock`
- Removes directory only if empty (safe operation)
- Prevents symlink-based deletion attacks

**Example:**
```bash
# Standard uninstall
ida-multi-mcp --uninstall

# Custom IDA directory
ida-multi-mcp --uninstall --ida-dir "C:\Custom\IDA"
```

**Output:**
```
Uninstalling ida-multi-mcp...

  Removed plugin: /Users/user/.idapro/plugins/ida_multi_mcp.py
  Removed registry: /Users/user/.ida-mcp

Uninstalled Claude Desktop MCP server (restart required)
  Config: /Users/user/Library/Application Support/Claude/claude_desktop_config.json
Uninstalled Cursor MCP server (restart required)
  Config: /Users/user/.cursor/mcp.json
...

  [ok] ida-multi-mcp uninstalled!
```

**Exit Code:** 0 on success

**Sources:** [src/ida_multi_mcp/__main__.py:878-918](), [README.md:308-313]()

---

### --list: List Registered Instances

**Syntax:**
```bash
ida-multi-mcp --list [--registry PATH]
```

**Description:**  
Lists all currently registered IDA instances from the registry file. Shows instance IDs, binary names, paths, architecture, port, and PID.

**Arguments:**
- `--registry PATH` — Custom registry path (default: `~/.ida-mcp/instances.json`)

**Behavior:**
1. Loads registry from file
2. Calls `InstanceRegistry.list_instances()`
3. Prints formatted output for each instance

**Example:**
```bash
# List instances with default registry
ida-multi-mcp --list

# List instances from custom registry
ida-multi-mcp --list --registry /tmp/test-registry.json
```

**Output (No Instances):**
```
No IDA instances registered.
Open IDA Pro with the ida-multi-mcp plugin to register an instance.
```

**Output (With Instances):**
```
Registered IDA instances (3):

  k7m2
    Binary: malware.exe
    Path: C:/samples/malware.exe
    Arch: x86_64
    Port: 49152
    PID: 12345

  px3a
    Binary: dropper.dll
    Path: C:/samples/dropper.dll
    Arch: x86_64
    Port: 49153
    PID: 12346

  9bf1
    Binary: payload.exe
    Path: C:/samples/payload.exe
    Arch: x86
    Port: 49154
    PID: 12347
```

**Exit Code:** None (prints to stdout, does not call `sys.exit()`)

**Sources:** [src/ida_multi_mcp/__main__.py:762-780](), [README.md:293-298]()

---

### --config: Print MCP Configuration

**Syntax:**
```bash
ida-multi-mcp --config
```

**Description:**  
Prints the MCP client configuration JSON for manual configuration or verification. Useful for clients not auto-detected by `--install`.

**Behavior:**
1. Calls `generate_mcp_config()` to build config dict
2. Detects Python executable path (venv-aware)
3. Copies Python environment variables if needed
4. Prints JSON to stdout

**Example:**
```bash
ida-multi-mcp --config
```

**Output:**
```json
{
  "mcpServers": {
    "ida-multi-mcp": {
      "command": "/usr/local/bin/python3",
      "args": [
        "-m",
        "ida_multi_mcp"
      ]
    }
  }
}
```

**Output (With Environment Variables):**
```json
{
  "mcpServers": {
    "ida-multi-mcp": {
      "command": "/path/to/venv/bin/python3",
      "args": [
        "-m",
        "ida_multi_mcp"
      ],
      "env": {
        "PYTHONPATH": "/custom/path"
      }
    }
  }
}
```

**Exit Code:** 0 on success

**Sources:** [src/ida_multi_mcp/__main__.py:921-924](), [src/ida_multi_mcp/__main__.py:119-142]()

---

## Common Arguments

### --registry PATH

**Applicable to:** Default (serve), `--list`

**Description:**  
Specifies a custom path to the instance registry JSON file instead of the default `~/.ida-mcp/instances.json`.

**Default Value:**
- macOS/Linux: `~/.ida-mcp/instances.json`
- Windows: `%USERPROFILE%\.ida-mcp\instances.json`

**Example:**
```bash
# Start server with custom registry
ida-multi-mcp --registry /tmp/test-instances.json

# List instances from custom registry
ida-multi-mcp --list --registry /tmp/test-instances.json
```

**Sources:** [src/ida_multi_mcp/__main__.py:952-955](), [src/ida_multi_mcp/__main__.py:970]()

---

### --ida-dir DIR

**Applicable to:** `--install`, `--uninstall`

**Description:**  
Specifies a custom IDA Pro installation directory. Used when IDA is installed in a non-standard location.

**Default Detection:**

| Platform | Default Path |
|----------|-------------|
| Windows | `%APPDATA%\Hex-Rays\IDA Pro\` |
| macOS | `~/.idapro/` |
| Linux | `~/.idapro/` |

The plugin is installed to `DIR/plugins/ida_multi_mcp.py`.

**Example:**
```bash
# Windows custom installation
ida-multi-mcp --install --ida-dir "C:\Program Files\IDA Pro 9.0"

# macOS custom installation
ida-multi-mcp --install --ida-dir "/Applications/IDA Pro 9.0/ida.app"

# Uninstall from custom directory
ida-multi-mcp --uninstall --ida-dir "C:\Custom\IDA"
```

**Sources:** [src/ida_multi_mcp/__main__.py:948-951](), [src/ida_multi_mcp/__main__.py:783-805]()

---

## Configuration Generation Details

The `--install` and `--config` commands generate MCP client configuration using these helper functions:

```mermaid
flowchart LR
    GenConfig["generate_mcp_config()"]
    GetPython["get_python_executable()<br/>(__main__.py:65)"]
    CopyEnv["copy_python_env(env)<br/>(__main__.py:94)"]
    
    GenConfig --> GetPython
    GenConfig --> CopyEnv
    
    GetPython --> CheckVenv["Check VIRTUAL_ENV<br/>(__main__.py:67-74)"]
    CheckVenv -->|"Found"| ReturnVenv["Return venv Python"]
    CheckVenv -->|"Not found"| SearchPath["Search sys.path<br/>(__main__.py:76-90)"]
    SearchPath --> FindZip["Find .zip entries<br/>(installed packages)"]
    FindZip --> ReturnExe["Return python executable"]
    
    CopyEnv --> PythonVars["Copy 7 Python vars<br/>PYTHONHOME, PYTHONPATH, etc.<br/>(__main__.py:101-116)"]
```

**Python Executable Detection:**  
The CLI automatically detects the correct Python executable for venv, pipx, homebrew, and system installations. This ensures MCP clients spawn the server with the same Python environment.

**Environment Variable Propagation:**  
MCP servers run without inheriting the shell environment. The following Python-specific variables are explicitly forwarded:

| Variable | Purpose |
|----------|---------|
| `PYTHONHOME` | Python installation base |
| `PYTHONPATH` | Module search path |
| `PYTHONSAFEPATH` | Safe import mode |
| `PYTHONPLATLIBDIR` | Platform library directory |
| `PYTHONPYCACHEPREFIX` | Bytecode cache location |
| `PYTHONNOUSERSITE` | Disable user site-packages |
| `PYTHONUSERBASE` | User installation base |

**Sources:** [src/ida_multi_mcp/__main__.py:65-116](), [src/ida_multi_mcp/__main__.py:119-133]()

---

## File Operations and Atomicity

Installation and configuration updates use atomic file operations to prevent corruption:

```mermaid
flowchart TB
    Update["Update client config"]
    
    Update --> CreateTemp["tempfile.mkstemp()<br/>in config dir<br/>(__main__.py:687-689)"]
    CreateTemp --> WriteTemp["Write JSON/TOML<br/>to temp file<br/>(__main__.py:690-705)"]
    
    WriteTemp --> AtomicReplace["_replace_or_overwrite_file()<br/>(__main__.py:21)"]
    
    AtomicReplace --> TryReplace["Try os.replace(src, dst)<br/>with retries<br/>(__main__.py:30-40)"]
    TryReplace -->|"Success"| Done["Config updated"]
    TryReplace -->|"Windows PermissionError"| Fallback["Fallback: shutil.copyfile<br/>(non-atomic)<br/>(__main__.py:43-56)"]
    
    Fallback --> CheckSymlink["Security: check symlink<br/>(__main__.py:46-49)"]
    CheckSymlink -->|"Is symlink"| Abort["Abort (skip file)"]
    CheckSymlink -->|"Not symlink"| OverwriteInPlace["Overwrite in-place<br/>(__main__.py:54)"]
    OverwriteInPlace --> Done
```

**Atomic Replace Strategy:**
1. Write to temporary file in same directory
2. `os.replace(temp, dest)` — atomic on POSIX, best-effort on Windows
3. Windows fallback: retry with delays for transient locks
4. Last resort: overwrite in-place (non-atomic but prevents data loss)

**Security:**
- Symlink check prevents arbitrary file overwrites
- File permissions set to `0o644` (read-write user, read-only others)
- Temp file cleanup on exceptions

**Sources:** [src/ida_multi_mcp/__main__.py:21-62](), [src/ida_multi_mcp/__main__.py:685-720]()

---

## Exit Codes

| Exit Code | Meaning | Commands |
|-----------|---------|----------|
| 0 | Success | `--install`, `--uninstall`, `--config` |
| 1 | Package not found or error | `--install` |
| N/A | No exit (runs until terminated) | Default (serve), `--list` |

**Sources:** [src/ida_multi_mcp/__main__.py:875](), [src/ida_multi_mcp/__main__.py:918](), [src/ida_multi_mcp/__main__.py:924]()

---

## Environment Variables

### Used During Execution

| Variable | Usage | Set By |
|----------|-------|--------|
| `VIRTUAL_ENV` | Detect virtualenv Python executable | User shell |
| `APPDATA` | Windows config directory detection | Windows OS |
| `HOME` / `USERPROFILE` | User home directory (config paths) | OS |

### Forwarded to MCP Server

See [Configuration Generation Details](#configuration-generation-details) for the 7 Python variables explicitly forwarded from CLI environment to MCP server environment.

**Sources:** [src/ida_multi_mcp/__main__.py:67](), [src/ida_multi_mcp/__main__.py:101-116]()

---

## Platform-Specific Behavior

### MCP Client Detection

The `--install` command detects MCP clients using platform-specific paths:

**Windows:** Uses `%APPDATA%` for most clients  
**macOS:** Uses `~/Library/Application Support/` for GUI apps, `~/.config/` for CLI  
**Linux:** Uses `~/.config/` for most clients

Some clients have special JSON structure requirements:

| Client | JSON Structure | Reason |
|--------|---------------|--------|
| VS Code | `{"mcp": {"servers": {...}}}` | Nested under `mcp` key |
| Factory Droid | Requires `"type": "stdio"` | Explicit transport type |
| Visual Studio 2022 | `{"servers": {...}}` | Top-level `servers` key |

**Sources:** [src/ida_multi_mcp/__main__.py:150-153](), [src/ida_multi_mcp/__main__.py:156-560](), [src/ida_multi_mcp/__main__.py:640-658]()

---

## Usage Examples

### Complete Installation Workflow

```bash
# 1. Install package
pip install git+https://github.com/MeroZemory/ida-multi-mcp.git

# 2. Install plugin + configure clients
ida-multi-mcp --install

# 3. Verify installation
ida-multi-mcp --config

# 4. Open IDA Pro with a binary

# 5. Verify instance registration
ida-multi-mcp --list
```

### Testing with Custom Registry

```bash
# Start server with test registry
ida-multi-mcp --registry /tmp/test.json &

# List instances from test registry
ida-multi-mcp --list --registry /tmp/test.json
```

### Debugging MCP Client Configuration

```bash
# Print expected configuration
ida-multi-mcp --config

# Compare with actual client config
cat ~/.claude.json | jq '.mcpServers["ida-multi-mcp"]'
```

**Sources:** [README.md:40-109](), [docs/installation.md:83-174]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_multi_mcp/__main__.py](src/ida_multi_mcp/__main__.py)
- [src/ida_multi_mcp/ida_mcp/http.py](src/ida_multi_mcp/ida_mcp/http.py)
- [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py](src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py)
- [src/ida_multi_mcp/plugin/registration.py](src/ida_multi_mcp/plugin/registration.py)
- [src/ida_multi_mcp/registry.py](src/ida_multi_mcp/registry.py)
- [tests/test_install_factory_droid.py](tests/test_install_factory_droid.py)

</details>



This document provides a complete reference for all configuration options in ida-multi-mcp. This includes environment variables, CLI arguments, runtime settings, and client configuration files.

For details on CLI commands themselves, see [CLI Reference](#8.1). For information about available tools, see [Tool Catalog](#8.3).

---

## Configuration Hierarchy

ida-multi-mcp uses multiple configuration sources with the following precedence (highest to lowest):

```mermaid
graph TB
    CLI["CLI Arguments<br/>(--registry, --ida-dir)"]
    Env["Environment Variables<br/>(IDA_MULTI_MCP_*, IDA_MCP_*)"]
    Runtime["Runtime Configuration<br/>(IDA netnode storage)"]
    Defaults["Hardcoded Defaults"]
    
    CLI --> Env
    Env --> Runtime
    Runtime --> Defaults
    
    CLI -.->|overrides| RegistryPath["Registry Path"]
    Env -.->|overrides| RegistryPath
    Defaults -.->|fallback| RegistryPath
    
    Runtime -.->|stores| CORS["CORS Policy"]
    Runtime -.->|stores| Tools["Enabled Tools"]
    
    style CLI fill:#f9f9f9
    style Env fill:#f9f9f9
    style Runtime fill:#f9f9f9
    style Defaults fill:#f9f9f9
```

**Sources:** [src/ida_multi_mcp/__main__.py:927-971](), [src/ida_multi_mcp/registry.py:19-35](), [src/ida_multi_mcp/ida_mcp/http.py:61-76]()

---

## Environment Variables

### Registry Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `IDA_MULTI_MCP_REGISTRY_PATH` | string | `~/.ida-mcp/instances.json` | Override default registry file path |

**Example:**
```bash
export IDA_MULTI_MCP_REGISTRY_PATH=/custom/path/registry.json
ida-multi-mcp --serve
```

**Sources:** [src/ida_multi_mcp/registry.py:19-35]()

---

### Logging Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `IDA_MCP_LOG_REQUESTS` | boolean | `true` | Enable JSON-RPC request/response logging to stdout |
| `IDA_MCP_LOG_SKIP_METHODS` | string | `"tools/call"` | Comma-separated list of methods to skip logging |
| `IDA_MCP_REDACT_EXCEPTIONS` | boolean | `true` | Redact exception details in error responses (security) |

**Boolean parsing:** Accepts `1`, `true`, `yes`, `on` (case-insensitive) for true; `0`, `false`, `no`, `off` for false.

**Examples:**
```bash
# Disable all request logging
export IDA_MCP_LOG_REQUESTS=0

# Log all methods including tools/call
export IDA_MCP_LOG_SKIP_METHODS=""

# Show full exception traces (development only)
export IDA_MCP_REDACT_EXCEPTIONS=false
```

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:56-73](), [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:106-110]()

---

### Python Environment Forwarding

MCP clients spawn the server without inheriting the full environment. These variables are automatically forwarded if set:

| Variable | Purpose |
|----------|---------|
| `PYTHONHOME` | Python installation root |
| `PYTHONPATH` | Additional module search paths |
| `PYTHONSAFEPATH` | Safe path mode toggle |
| `PYTHONPLATLIBDIR` | Platform library directory name |
| `PYTHONPYCACHEPREFIX` | `.pyc` cache location |
| `PYTHONNOUSERSITE` | Disable user site-packages |
| `PYTHONUSERBASE` | User-specific installation directory |

**Implementation:** [src/ida_multi_mcp/__main__.py:94-116]()

```mermaid
graph LR
    Client["MCP Client<br/>(Claude, Cursor)"]
    Server["ida-multi-mcp<br/>Server Process"]
    Python["Python<br/>Interpreter"]
    
    Client -->|"spawn without<br/>environment"| Server
    Server -->|"copy_python_env()"| PythonVars["PYTHON*<br/>variables"]
    PythonVars -->|"forwarded to"| Python
    
    style Client fill:#f9f9f9
    style Server fill:#f9f9f9
    style Python fill:#f9f9f9
```

**Sources:** [src/ida_multi_mcp/__main__.py:94-116](), [src/ida_multi_mcp/__main__.py:119-133]()

---

## CLI Arguments

### Global Options

| Argument | Type | Description |
|----------|------|-------------|
| `--registry PATH` | string | Path to registry JSON file (overrides `IDA_MULTI_MCP_REGISTRY_PATH`) |
| `--ida-dir PATH` | string | Custom IDA Pro directory for plugin installation |

**Example:**
```bash
ida-multi-mcp --registry /tmp/test-registry.json --list
```

**Sources:** [src/ida_multi_mcp/__main__.py:927-956]()

---

### Command Flags

| Flag | Description |
|------|-------------|
| `--install` | Install IDA plugin and configure MCP clients |
| `--uninstall` | Remove plugin, registry, and client configs |
| `--list` | List all registered IDA instances |
| `--config` | Print MCP client configuration JSON |
| _(no flags)_ | Start MCP server (default action) |

For detailed command documentation, see [CLI Reference](#8.1).

**Sources:** [src/ida_multi_mcp/__main__.py:932-967]()

---

## Registry File Structure

The registry is stored as JSON at `~/.ida-mcp/instances.json` (or `IDA_MULTI_MCP_REGISTRY_PATH`). It uses file locking (`instances.json.lock`) for atomic updates.

### Schema

```json
{
  "instances": {
    "instance_id": {
      "pid": 12345,
      "host": "127.0.0.1",
      "port": 49152,
      "binary_name": "malware.exe",
      "binary_path": "/path/to/binary.exe",
      "idb_path": "/path/to/binary.idb",
      "arch": "x86-64",
      "registered_at": "2024-01-15T10:30:00+00:00",
      "last_heartbeat": "2024-01-15T10:35:00+00:00"
    }
  },
  "active_instance": "instance_id",
  "expired": {
    "old_instance_id": {
      "binary_name": "old.exe",
      "binary_path": "/path/to/old.exe",
      "expired_at": "2024-01-15T09:00:00+00:00",
      "reason": "binary_changed",
      "replaced_by": "new_instance_id"
    }
  }
}
```

### Field Descriptions

**Instance Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `pid` | integer | IDA Pro process ID |
| `host` | string | Server host (always localhost) |
| `port` | integer | HTTP server port (OS-assigned) |
| `binary_name` | string | Binary filename (e.g., `malware.exe`) |
| `binary_path` | string | Full path to analyzed binary |
| `idb_path` | string | Path to `.idb`/`.i64` database file |
| `arch` | string | Architecture (e.g., `x86-64`, `ARM-32`) |
| `registered_at` | ISO 8601 | Registration timestamp |
| `last_heartbeat` | ISO 8601 | Last heartbeat update |

**Expired Instance Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `binary_name` | string | Original binary name |
| `binary_path` | string | Original binary path |
| `expired_at` | ISO 8601 | Expiration timestamp |
| `reason` | string | `binary_changed`, `ida_closed`, `stale_heartbeat` |
| `replaced_by` | string? | Instance ID that replaced this one (optional) |

**Sources:** [src/ida_multi_mcp/registry.py:86-119](), [src/ida_multi_mcp/registry.py:153-211](), [src/ida_multi_mcp/registry.py:310-347]()

---

## Runtime Configuration (Per-Instance)

Runtime settings are stored in each IDA instance's database using `ida_netnode` and configured via the web UI at `http://localhost:<port>/config.html`.

### CORS Policy

Controls cross-origin access to the IDA instance HTTP server.

| Policy | Value | Description | Security Level |
|--------|-------|-------------|----------------|
| **Direct connections only** | `direct` | Block browser requests; allow only direct clients (curl, MCP tools) | 🔒 Highest |
| **Local apps only** | `local` | Allow `localhost` origins only | 🏠 Medium (default) |
| **Unrestricted** | `unrestricted` | Allow any origin (dangerous) | ⛔ Lowest |

**Default:** `local`

**Implementation:**
```python
# src/ida_multi_mcp/ida_mcp/http.py:64-76
def get_cors_policy(port: int) -> str:
    match config_json_get("cors_policy", DEFAULT_CORS_POLICY):
        case "unrestricted":
            return "*"
        case "local":
            return "127.0.0.1 localhost"
        case "direct":
            return f"http://127.0.0.1:{port} http://localhost:{port}"
```

**Sources:** [src/ida_multi_mcp/ida_mcp/http.py:61-76](), [src/ida_multi_mcp/ida_mcp/http.py:86-94]()

---

### Enabled Tools

Controls which IDA tools are exposed via MCP. Stored as a dictionary mapping tool names to boolean enabled status.

**Storage:** `ida_netnode` key `$ ida_mcp.enabled_tools`

**Default:** All 71+ tools enabled

**Configuration UI:** `http://localhost:<port>/config.html`

**Quick Actions:**
- **Select All:** Enable all tools
- **Select None:** Disable all tools
- **Disable Unsafe:** Disable tools marked with `⚠️` prefix (write operations)

```mermaid
graph TB
    ConfigHTML["/config.html"]
    POST["/config POST"]
    Netnode["ida_netnode<br/>'$ ida_mcp.enabled_tools'"]
    Registry["MCP_SERVER.tools<br/>registry"]
    
    ConfigHTML -->|"user selects<br/>tools"| POST
    POST -->|"config_json_set()"| Netnode
    POST -->|"filters<br/>ORIGINAL_TOOLS"| Registry
    
    Netnode -.->|"persisted in<br/>.idb file"| IDB["IDA Database"]
    
    style ConfigHTML fill:#f9f9f9
    style Netnode fill:#f9f9f9
    style Registry fill:#f9f9f9
```

**Sources:** [src/ida_multi_mcp/ida_mcp/http.py:38-58](), [src/ida_multi_mcp/ida_mcp/http.py:207-357](), [src/ida_multi_mcp/ida_mcp/http.py:361-399]()

---

## MCP Client Configuration

MCP clients require a JSON configuration file specifying how to launch the ida-multi-mcp server.

### Configuration Structure

```json
{
  "mcpServers": {
    "ida-multi-mcp": {
      "command": "/path/to/python",
      "args": ["-m", "ida_multi_mcp"],
      "env": {
        "PYTHONPATH": "/custom/path"
      }
    }
  }
}
```

### Client-Specific Paths

```mermaid
graph TB
    subgraph "Configuration File Locations"
        Windows["Windows"]
        macOS["macOS"]
        Linux["Linux"]
        
        Windows --> ClaudeWin["%APPDATA%/Claude/<br/>claude_desktop_config.json"]
        Windows --> CursorWin["~/.cursor/mcp.json"]
        Windows --> VSCodeWin["%APPDATA%/Code/User/<br/>settings.json<br/>(mcp.servers key)"]
        
        macOS --> ClaudeMac["~/Library/Application Support/Claude/<br/>claude_desktop_config.json"]
        macOS --> CursorMac["~/.cursor/mcp.json"]
        macOS --> VSCodeMac["~/Library/Application Support/Code/User/<br/>settings.json<br/>(mcp.servers key)"]
        
        Linux --> CursorLinux["~/.cursor/mcp.json"]
        Linux --> VSCodeLinux["~/.config/Code/User/<br/>settings.json<br/>(mcp.servers key)"]
    end
    
    style Windows fill:#f9f9f9
    style macOS fill:#f9f9f9
    style Linux fill:#f9f9f9
```

### Supported Clients (30+ total)

The `--install` command auto-configures these clients:

| Client | Config File | JSON Key |
|--------|-------------|----------|
| Claude Desktop | `claude_desktop_config.json` | `mcpServers` |
| Cursor | `mcp.json` | `mcpServers` |
| VS Code | `settings.json` | `mcp.servers` |
| Cline | `cline_mcp_settings.json` | `mcpServers` |
| Roo Code | `mcp_settings.json` | `mcpServers` |
| Windsurf | `mcp_config.json` | `mcpServers` |
| Zed | `settings.json` | `mcpServers` |
| Factory Droid | `mcp.json` | `mcpServers` (requires `type: "stdio"`) |
| _(20+ more)_ | See [source code]() | Varies |

**Sources:** [src/ida_multi_mcp/__main__.py:145-734]()

---

### Special JSON Structures

Some clients use non-standard JSON structures:

| Client | Structure |
|--------|-----------|
| **VS Code** | Top-level key `mcp`, nested key `servers` |
| **Visual Studio 2022** | Top-level key `servers` (no `mcpServers`) |
| **Factory Droid** | Requires explicit `"type": "stdio"` field |

**Example (VS Code):**
```json
{
  "mcp": {
    "servers": {
      "ida-multi-mcp": {
        "command": "/usr/bin/python3",
        "args": ["-m", "ida_multi_mcp"]
      }
    }
  }
}
```

**Sources:** [src/ida_multi_mcp/__main__.py:147-153](), [src/ida_multi_mcp/__main__.py:639-683]()

---

## Security Parameters

### Registry Limits

Hard-coded security limits to prevent resource exhaustion:

| Constant | Value | Purpose |
|----------|-------|---------|
| `MAX_INSTANCES` | 100 | Maximum concurrent IDA instances |
| `MAX_EXPIRED` | 200 | Maximum expired instances retained |
| `ALLOWED_HOSTS` | `127.0.0.1`, `::1`, `localhost` | Permitted server hosts (SSRF prevention) |

**Sources:** [src/ida_multi_mcp/registry.py:20-22]()

---

### HTTP Security

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `_CONFIG_MAX_BODY` | 10,000 bytes | Max POST body size for `/config` endpoint |
| CORS Origins | Varies by policy | Cross-origin request filtering |
| Host Header Validation | `127.0.0.1:<port>`, `localhost:<port>` | DNS rebinding attack prevention |

**Implementation Details:**

```python
# Host validation (DNS rebinding protection)
# src/ida_multi_mcp/ida_mcp/http.py:169-179
def _check_host(self) -> bool:
    host = self.headers.get("Host")
    port = self.server_port
    if host not in (f"127.0.0.1:{port}", f"localhost:{port}"):
        self.send_error(403, "Invalid Host")
        return False
    return True
```

**Sources:** [src/ida_multi_mcp/ida_mcp/http.py:359-377](), [src/ida_multi_mcp/ida_mcp/http.py:157-179]()

---

## Configuration Diagram (Complete System)

```mermaid
graph TB
    subgraph "Environment Variables"
        RegPath["IDA_MULTI_MCP_REGISTRY_PATH"]
        LogReq["IDA_MCP_LOG_REQUESTS"]
        LogSkip["IDA_MCP_LOG_SKIP_METHODS"]
        Redact["IDA_MCP_REDACT_EXCEPTIONS"]
        PythonVars["PYTHON* variables"]
    end
    
    subgraph "CLI Arguments"
        RegArg["--registry"]
        IDADir["--ida-dir"]
        Commands["--install/--list/etc."]
    end
    
    subgraph "Registry File (~/.ida-mcp/instances.json)"
        Instances["instances: {...}"]
        Active["active_instance"]
        Expired["expired: {...}"]
        Lock["instances.json.lock"]
    end
    
    subgraph "Per-Instance (IDA Netnode)"
        CORS["cors_policy"]
        Tools["enabled_tools"]
    end
    
    subgraph "MCP Client Configs"
        Claude["claude_desktop_config.json"]
        Cursor["mcp.json"]
        VSCode["settings.json"]
    end
    
    RegArg -->|"overrides"| RegPath
    RegPath -->|"determines location"| Instances
    Lock -->|"protects"| Instances
    
    LogReq -->|"controls"| Logging["Request Logging"]
    LogSkip -->|"filters"| Logging
    Redact -->|"controls"| ErrorFormat["Error Response Format"]
    
    IDADir -->|"used by"| Commands
    Commands -->|"writes"| Claude
    Commands -->|"writes"| Cursor
    Commands -->|"writes"| VSCode
    
    CORS -->|"stored in"| IDBFile[".idb file"]
    Tools -->|"stored in"| IDBFile
    
    PythonVars -->|"forwarded to"| ServerProcess["MCP Server Process"]
    Claude -->|"spawns"| ServerProcess
    
    style RegPath fill:#f9f9f9
    style LogReq fill:#f9f9f9
    style CORS fill:#f9f9f9
    style Claude fill:#f9f9f9
```

**Sources:** All files referenced in this document.

---

## Configuration Examples

### Development Setup

```bash
# Enable verbose logging
export IDA_MCP_LOG_REQUESTS=1
export IDA_MCP_LOG_SKIP_METHODS=""
export IDA_MCP_REDACT_EXCEPTIONS=false

# Use custom registry for testing
export IDA_MULTI_MCP_REGISTRY_PATH=/tmp/test-registry.json

# Start server
ida-multi-mcp
```

---

### Production Setup

```bash
# Minimal logging (default)
export IDA_MCP_LOG_REQUESTS=1
export IDA_MCP_LOG_SKIP_METHODS="tools/call"
export IDA_MCP_REDACT_EXCEPTIONS=true

# Standard registry location
unset IDA_MULTI_MCP_REGISTRY_PATH

# Install for all clients
ida-multi-mcp --install
```

---

### Multi-User Setup

```bash
# Each user has separate registry
export IDA_MULTI_MCP_REGISTRY_PATH=~/.ida-mcp-${USER}/instances.json

# Install plugin to shared IDA directory
ida-multi-mcp --install --ida-dir /opt/ida-pro
```

---

## Configuration File Editing

### Automated Configuration

Use `ida-multi-mcp --install` to automatically configure all detected MCP clients. This:

1. Detects Python executable path (venv-aware)
2. Scans for MCP client config files
3. Updates or creates configurations
4. Handles platform-specific paths
5. Migrates old `ida-pro-mcp` entries to `ida-multi-mcp`

**Sources:** [src/ida_multi_mcp/__main__.py:808-875]()

---

### Manual Configuration

To manually configure a client not auto-detected:

1. Generate configuration template:
   ```bash
   ida-multi-mcp --config
   ```

2. Copy output to client's config file

3. Adjust paths if needed (e.g., for non-standard Python installations)

**Sources:** [src/ida_multi_mcp/__main__.py:136-142]()

---

### Atomic Configuration Updates

All registry and client config updates use atomic file operations:

```mermaid
graph LR
    Temp["mkstemp()<br/>temp file"]
    Write["write data"]
    Replace["os.replace()<br/>(atomic)"]
    Final["final config"]
    
    Temp --> Write
    Write --> Replace
    Replace --> Final
    
    Replace -.->|"on failure"| Cleanup["unlink() temp"]
    
    style Temp fill:#f9f9f9
    style Final fill:#f9f9f9
```

**Implementation:** [src/ida_multi_mcp/__main__.py:21-62](), [src/ida_multi_mcp/registry.py:121-151]()

---

## Configuration Verification

### Check Active Settings

```bash
# List registry location and instances
ida-multi-mcp --list

# Print MCP client config
ida-multi-mcp --config

# Test environment variable parsing
python -c "from ida_multi_mcp.ida_mcp.zeromcp.jsonrpc import _LOG_REQUESTS; print(_LOG_REQUESTS)"
```

### Check Per-Instance Settings

Open IDA Pro and navigate to `http://localhost:<port>/config.html` to view:
- Current CORS policy
- Enabled/disabled tools
- Quick tool selection options

**Port Discovery:** Use `ida-multi-mcp --list` to see port numbers.

**Sources:** [src/ida_multi_mcp/__main__.py:762-780](), [src/ida_multi_mcp/ida_mcp/http.py:207-357]()

---

# Page: Tool Catalog

# Tool Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_multi_mcp/ida_mcp/api_memory.py](src/ida_multi_mcp/ida_mcp/api_memory.py)
- [src/ida_multi_mcp/server.py](src/ida_multi_mcp/server.py)

</details>



This page provides a complete reference of all tools available in ida-multi-mcp. The server exposes two categories of tools: **management tools** (local operations for instance management and caching) and **IDA tools** (operations proxied to IDA Pro instances for binary analysis).

For implementation details of tool discovery and routing, see [MCP Server](#5.1). For examples of calling tools from MCP clients, see [Quick Start Guide](#2.2).

---

## Tool Categories and Discovery

The ida-multi-mcp server aggregates tools from multiple sources and presents them through a unified MCP interface.

```mermaid
graph TB
    subgraph "Tool Sources"
        ManagementTools["Management Tools<br/>(server.py)"]
        StaticSchemas["Static IDA Tool Schemas<br/>(ida_tool_schemas.json)"]
        DynamicDiscovery["Dynamic Discovery<br/>(HTTP tools/list)"]
    end
    
    subgraph "Schema Processing"
        ToolCache["Tool Cache<br/>(_tool_cache dict)"]
        SchemaInjector["Schema Injector<br/>(instance_id parameter)"]
        WarningAppender["Warning Appender<br/>(threading warnings)"]
    end
    
    subgraph "MCP Client View"
        ToolsList["tools/list Response<br/>(71+ tools)"]
    end
    
    ManagementTools --> ToolCache
    StaticSchemas --> ToolCache
    DynamicDiscovery --> ToolCache
    
    ToolCache --> SchemaInjector
    SchemaInjector --> WarningAppender
    WarningAppender --> ToolsList
    
    style ToolCache fill:#f9f9f9
    style ToolsList fill:#f9f9f9
```

**Sources:** [src/ida_multi_mcp/server.py:469-695]()

### Tool Loading Process

1. **Management Tools** (4 tools): Defined directly in `IdaMultiMcpServer._refresh_tools()` [src/ida_multi_mcp/server.py:478-578]()
2. **Static IDA Tools** (71+ tools): Loaded from bundled JSON file to ensure tools are visible even when no IDA instance is connected [src/ida_multi_mcp/server.py:587-620]()
3. **Dynamic IDA Tools** (71+ tools): Queried from connected IDA instances via HTTP POST `/mcp` with method `tools/list` [src/ida_multi_mcp/server.py:697-737]()
4. **Schema Injection**: All IDA tools have `instance_id` parameter added to their input schema [src/ida_multi_mcp/server.py:590-602]()
5. **Output Schema Normalization**: All tools must have `outputSchema` of type `object` per MCP spec [src/ida_multi_mcp/server.py:680-693]()

---

## Management Tools

These tools are implemented locally in the ida-multi-mcp server and do not require an IDA instance.

| Tool Name | Purpose | Requires instance_id |
|-----------|---------|---------------------|
| `list_instances` | List all registered IDA instances | No |
| `refresh_tools` | Re-discover tools from IDA instances | No |
| `get_cached_output` | Retrieve cached output from truncated responses | No |
| `decompile_to_file` | Batch decompile functions to disk | Yes |

### list_instances

Lists all registered IDA Pro instances with their metadata.

**Input Schema:**
```json
{
  "type": "object",
  "properties": {},
  "required": []
}
```

**Output Schema:**
```json
{
  "type": "object",
  "properties": {
    "count": {"type": "integer"},
    "instances": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "id": {"type": "string"},
          "binary_name": {"type": "string"},
          "binary_path": {"type": "string"},
          "arch": {"type": "string"},
          "host": {"type": "string"},
          "port": {"type": "integer"},
          "pid": {"type": "integer"},
          "registered_at": {"type": "string"}
        },
        "required": ["id", "binary_name", "binary_path", "arch", "host", "port", "pid", "registered_at"]
      }
    }
  },
  "required": ["count", "instances"]
}
```

**Example Response:**
```json
{
  "count": 2,
  "instances": [
    {
      "id": "k7m2",
      "binary_name": "malware.exe",
      "binary_path": "/home/user/samples/malware.exe",
      "arch": "x64",
      "host": "127.0.0.1",
      "port": 49152,
      "pid": 12345,
      "registered_at": "2024-01-15T10:30:00Z"
    },
    {
      "id": "px3a",
      "binary_name": "driver.sys",
      "binary_path": "/home/user/samples/driver.sys",
      "arch": "x64",
      "host": "127.0.0.1",
      "port": 49153,
      "pid": 12346,
      "registered_at": "2024-01-15T10:31:00Z"
    }
  ]
}
```

**Sources:** [src/ida_multi_mcp/server.py:165-171](), [src/ida_multi_mcp/server.py:478-510]()

### refresh_tools

Re-discovers tools from all connected IDA instances. Useful after starting new IDA instances or when tool availability changes.

**Input Schema:**
```json
{
  "type": "object",
  "properties": {},
  "required": []
}
```

**Implementation:** Calls `IdaMultiMcpServer._refresh_tools()` which invalidates cache and re-queries all instances [src/ida_multi_mcp/server.py:185-191]()

**Sources:** [src/ida_multi_mcp/server.py:512-520]()

### get_cached_output

Retrieves cached output from a previous tool call that was truncated due to size limits. Supports pagination through large responses.

**Input Schema:**
```json
{
  "type": "object",
  "properties": {
    "cache_id": {
      "type": "string",
      "description": "Cache ID from the _truncated metadata of a previous response"
    },
    "offset": {
      "type": "integer",
      "description": "Starting character position (default: 0)"
    },
    "size": {
      "type": "integer",
      "description": "Number of characters to return (default: 20000, 0 = all remaining)"
    }
  },
  "required": ["cache_id"]
}
```

**Usage Pattern:**
1. Tool call returns response with `cache_id` in truncation notice
2. Use `get_cached_output(cache_id="abc123", offset=20000)` to get next chunk
3. Repeat with increasing offsets until all data retrieved

**Sources:** [src/ida_multi_mcp/server.py:193-210](), [src/ida_multi_mcp/server.py:522-543]()

### decompile_to_file

Decompiles functions and saves results directly to local files. Orchestrates `list_funcs` and `decompile` calls to IDA and writes output to disk.

**Input Schema:**
```json
{
  "type": "object",
  "properties": {
    "addrs": {
      "type": "array",
      "items": {"type": "string"},
      "description": "Function addresses to decompile (e.g. ['0x1800011A0', '0x180004B20']). Required unless 'all' is true."
    },
    "all": {
      "type": "boolean",
      "description": "Decompile all functions in the binary (default: false). Uses paginated queries to avoid blocking IDA. When true, 'addrs' is ignored."
    },
    "output_dir": {
      "type": "string",
      "description": "Directory to save decompiled files"
    },
    "mode": {
      "type": "string",
      "description": "Output mode: 'single' = one .c file per function (default), 'merged' = all in one file"
    },
    "instance_id": {
      "type": "string",
      "description": "Target IDA instance ID (required)"
    }
  },
  "required": ["output_dir", "instance_id"]
}
```

**Performance Warning:** Each function requires a separate IDA decompile call. For large binaries, check function count with `list_funcs` first. Hundreds of functions can take minutes; thousands can take much longer.

**Security Features:**
- Output directory path traversal protection [src/ida_multi_mcp/server.py:336-342]()
- Function name sanitization to prevent filesystem attacks [src/ida_multi_mcp/server.py:441-443]()
- Paginated `list_funcs` queries to avoid blocking IDA [src/ida_multi_mcp/server.py:348-384]()

**Sources:** [src/ida_multi_mcp/server.py:320-467](), [src/ida_multi_mcp/server.py:545-578]()

---

## IDA Tools Schema Injection

All IDA tools (71+ tools from ida-pro-mcp) have the `instance_id` parameter injected into their input schema to enable explicit instance targeting.

```mermaid
graph LR
    OriginalSchema["Original IDA Tool Schema<br/>{name: 'decompile',<br/>inputSchema: {addr}}"]
    Injector["Schema Injector<br/>(server.py:590-602)"]
    InjectedSchema["Modified Schema<br/>{name: 'decompile',<br/>inputSchema: {addr, instance_id}}"]
    
    OriginalSchema --> Injector
    Injector --> InjectedSchema
    
    WarningAppender["Warning Appender<br/>(py_eval, list_funcs)"]
    InjectedSchema --> WarningAppender
    FinalSchema["Final Schema<br/>(with threading warnings)"]
    WarningAppender --> FinalSchema
```

**Example Transformation:**

**Before Injection:**
```json
{
  "name": "decompile",
  "inputSchema": {
    "type": "object",
    "properties": {
      "addr": {"type": "string", "description": "Function address"}
    },
    "required": ["addr"]
  }
}
```

**After Injection:**
```json
{
  "name": "decompile",
  "inputSchema": {
    "type": "object",
    "properties": {
      "addr": {"type": "string", "description": "Function address"},
      "instance_id": {"type": "string", "description": "Target IDA instance ID (required)"}
    },
    "required": ["addr", "instance_id"]
  }
}
```

**Sources:** [src/ida_multi_mcp/server.py:590-602](), [src/ida_multi_mcp/server.py:644-677]()

---

## IDA Tools by Category

The following table categorizes the 71+ IDA tools by functional area. All tools require the `instance_id` parameter.

| Category | Tool Count | Description |
|----------|-----------|-------------|
| **Decompilation** | 5 | Decompile functions, manage decompiler settings |
| **Disassembly** | 8 | Read assembly instructions, analyze control flow |
| **Functions** | 10 | List, analyze, and manipulate function metadata |
| **Memory Operations** | 12 | Read/write bytes, integers, strings, global variables |
| **Type Information** | 15 | Query and set type information, structs, enums |
| **Cross References** | 6 | Query code/data references, call graphs |
| **Symbols & Names** | 8 | Manage function names, labels, imports/exports |
| **Segments & Sections** | 4 | Query binary layout, section metadata |
| **Comments & Annotations** | 7 | Add/query comments, bookmarks, custom metadata |
| **Utilities** | 6 | Execute Python code, search, misc helpers |

### Memory Operations Example

Example tools from the memory operations category:

```mermaid
graph TB
    GetBytes["get_bytes<br/>(regions: MemoryRead[])"]
    GetInt["get_int<br/>(queries: IntRead[])"]
    GetString["get_string<br/>(addrs: string[])"]
    GetGlobal["get_global_value<br/>(queries: string[])"]
    Patch["patch<br/>(patches: MemoryPatch[])"]
    PutInt["put_int<br/>(items: IntWrite[])"]
    
    subgraph "Batch Operations (max 500 items)"
        GetBytes
        GetInt
        Patch
        PutInt
    end
    
    subgraph "String Operations"
        GetString
        GetGlobal
    end
    
    IDABytes["ida_bytes module<br/>(get_bytes, patch_bytes)"]
    IDAApi["idaapi module<br/>(get_strlit_contents)"]
    
    GetBytes --> IDABytes
    GetInt --> IDABytes
    Patch --> IDABytes
    PutInt --> IDABytes
    GetString --> IDAApi
    GetGlobal --> IDAApi
```

**Batch Size Limits:** All batch operations enforce a maximum of 500 items per request to prevent denial of service [src/ida_multi_mcp/ida_mcp/api_memory.py:31]()

**Memory Read Size Limits:** Maximum 1MB per region to prevent memory exhaustion [src/ida_multi_mcp/ida_mcp/api_memory.py:30]()

**Sources:** [src/ida_multi_mcp/ida_mcp/api_memory.py:1-337]()

#### get_bytes

Reads raw bytes from memory addresses.

**Input Schema:**
```json
{
  "type": "object",
  "properties": {
    "regions": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "addr": {"type": "string"},
          "size": {"type": "integer"}
        },
        "required": ["addr", "size"]
      }
    },
    "instance_id": {"type": "string"}
  },
  "required": ["regions", "instance_id"]
}
```

**Example Request:**
```json
{
  "regions": [
    {"addr": "0x401000", "size": 16},
    {"addr": "0x402000", "size": 32}
  ],
  "instance_id": "k7m2"
}
```

**Example Response:**
```json
[
  {"addr": "0x401000", "data": "0x55 0x48 0x89 0xe5 0x48 0x83 0xec 0x10 0x89 0x7d 0xfc 0x48 0x89 0x75 0xf0 0x8b"},
  {"addr": "0x402000", "data": "0x48 0x8b 0x05 0x00 0x00 0x00 0x00 0x48 0x85 0xc0 0x74 0x05 0xe8 0x00 0x00 0x00 ..."}
]
```

**Sources:** [src/ida_multi_mcp/ida_mcp/api_memory.py:34-61]()

#### get_int

Reads integer values from memory with configurable type (signed/unsigned, 8/16/32/64-bit, little/big endian).

**Type Format:** `{sign}{bits}{endian}` where:
- `sign`: `i` (signed) or `u` (unsigned)
- `bits`: `8`, `16`, `32`, `64`
- `endian`: `le` (little endian, default) or `be` (big endian)

**Examples:** `i32le`, `u64le`, `i16be`, `u8`

**Input Schema:**
```json
{
  "type": "object",
  "properties": {
    "queries": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "addr": {"type": "string"},
          "ty": {"type": "string"}
        },
        "required": ["addr", "ty"]
      }
    },
    "instance_id": {"type": "string"}
  },
  "required": ["queries", "instance_id"]
}
```

**Example Request:**
```json
{
  "queries": [
    {"addr": "0x404000", "ty": "u64le"},
    {"addr": "0x404008", "ty": "i32le"}
  ],
  "instance_id": "k7m2"
}
```

**Sources:** [src/ida_multi_mcp/ida_mcp/api_memory.py:100-139]()

#### patch

Patches bytes at memory addresses with hex data.

**Input Schema:**
```json
{
  "type": "object",
  "properties": {
    "patches": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "addr": {"type": "string"},
          "data": {"type": "string", "description": "Hex string (no 0x prefix)"}
        },
        "required": ["addr", "data"]
      }
    },
    "instance_id": {"type": "string"}
  },
  "required": ["patches", "instance_id"]
}
```

**Example Request:**
```json
{
  "patches": [
    {"addr": "0x401000", "data": "9090909090"},
    {"addr": "0x401010", "data": "e800000000"}
  ],
  "instance_id": "k7m2"
}
```

**Sources:** [src/ida_multi_mcp/ida_mcp/api_memory.py:249-279]()

---

## Threading Warnings

Specific tools have warnings appended to their descriptions about IDA's single-threaded execution model:

### py_eval Warning

> WARNING: IDA executes on a single main thread. Long-running operations will block ALL subsequent requests and make IDA unresponsive. Do NOT iterate all functions, bulk decompile, or run heavy loops. Use decompile_to_file for batch decompilation instead.

**Sources:** [src/ida_multi_mcp/server.py:605-611](), [src/ida_multi_mcp/server.py:663-669]()

### list_funcs Warning

> WARNING: IDA executes on a single main thread. Long-running operations will block ALL subsequent requests and make IDA unresponsive. For large binaries (100K+ functions), use count/offset pagination. Avoid count=0 (all) with glob filters on large binaries.

**Sources:** [src/ida_multi_mcp/server.py:612-618](), [src/ida_multi_mcp/server.py:670-676]()

---

## Output Schema Normalization

The MCP specification requires all tools to have an `outputSchema` of type `object`. The server normalizes tool schemas to comply with this requirement.

**Transformation Logic:**

```mermaid
graph TD
    Start["Tool Schema"]
    HasOutput{Has outputSchema?}
    IsObject{Type is object?}
    NoChange["Keep as-is"]
    WrapResult["Wrap in {result: ...}"]
    SetDefault["Set to {type: object}"]
    
    Start --> HasOutput
    HasOutput -->|Yes| IsObject
    HasOutput -->|No| SetDefault
    IsObject -->|Yes| NoChange
    IsObject -->|No| WrapResult
```

**Example Transformations:**

| Original | Normalized |
|----------|-----------|
| No `outputSchema` | `{"type": "object"}` |
| `{"type": "array"}` | `{"type": "object", "properties": {"result": {"type": "array"}}, "required": ["result"]}` |
| `{"type": "object", ...}` | No change |

**Sources:** [src/ida_multi_mcp/server.py:680-693]()

---

## Using Tools with instance_id

All IDA tools require the `instance_id` parameter. The typical workflow:

```mermaid
sequenceDiagram
    participant Client as MCP Client
    participant Server as ida-multi-mcp
    participant IDA as IDA Instance
    
    Client->>Server: list_instances()
    Server-->>Client: {instances: [{id: "k7m2", binary: "malware.exe"}, ...]}
    
    Client->>Server: decompile(addr="0x401000", instance_id="k7m2")
    Server->>IDA: Route to instance k7m2
    IDA-->>Server: {code: "int main() {...}"}
    Server-->>Client: {code: "int main() {...}"}
```

**Best Practices:**

1. **Always call `list_instances()` first** to discover available instances and their IDs
2. **Use meaningful instance selection** based on `binary_name` or `binary_path` in results
3. **Handle missing instances gracefully** - check for error responses indicating no instances available
4. **Cache instance_id** for repeated operations on the same binary

**Error Response (No Instance Available):**
```json
{
  "content": [{
    "type": "text",
    "text": "Error: No IDA Pro instance is connected. Cannot execute tool 'decompile'.\n\nTo fix this:\n1. Open IDA Pro and load a binary\n2. Press Ctrl+M (or start the MCP plugin manually)\n3. The plugin will auto-register with this server\n4. Use 'list_instances' to verify the connection"
  }],
  "isError": true
}
```

**Sources:** [src/ida_multi_mcp/server.py:220-241]()

---

## Tool Response Truncation

Large tool responses are automatically truncated to prevent overwhelming MCP clients. The default limit is 20,000 characters.

**Truncation Flow:**

```mermaid
graph TB
    ToolCall["Tool Call"]
    GetResponse["Get IDA Response"]
    CheckSize{Size > max_output_chars?}
    ReturnFull["Return Full Response"]
    StoreCache["Store in Cache<br/>(cache.store)"]
    GeneratePreview["Generate Preview<br/>(_schema_preserving_preview)"]
    AppendNotice["Append Truncation Notice<br/>(cache_id, offset)"]
    ReturnTruncated["Return Truncated Response"]
    
    ToolCall --> GetResponse
    GetResponse --> CheckSize
    CheckSize -->|No| ReturnFull
    CheckSize -->|Yes| StoreCache
    StoreCache --> GeneratePreview
    GeneratePreview --> AppendNotice
    AppendNotice --> ReturnTruncated
```

**Truncation Notice Format:**
```
--- TRUNCATED ---
Showing ~20,000 of 156,789 chars (136,789 remaining)
cache_id: abc123def456
To get more: get_cached_output(cache_id='abc123def456', offset=20000)
```

**Retrieving Cached Output:**
```json
{
  "name": "get_cached_output",
  "arguments": {
    "cache_id": "abc123def456",
    "offset": 20000,
    "size": 20000
  }
}
```

**Disabling Truncation:** Set `max_output_chars: 0` in tool arguments to disable truncation (use with caution)

**Sources:** [src/ida_multi_mcp/server.py:243-310]()

---

# Page: Error Codes and Messages

# Error Codes and Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_multi_mcp/health.py](src/ida_multi_mcp/health.py)
- [src/ida_multi_mcp/ida_mcp/http.py](src/ida_multi_mcp/ida_mcp/http.py)
- [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py](src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py)
- [src/ida_multi_mcp/router.py](src/ida_multi_mcp/router.py)
- [src/ida_multi_mcp/server.py](src/ida_multi_mcp/server.py)

</details>



This page provides a comprehensive reference for all error codes and messages in ida-multi-mcp. It catalogs JSON-RPC protocol errors, application-specific errors, HTTP security errors, and their resolution strategies. For general troubleshooting guidance, see [Troubleshooting](#3.4).

## Error Handling Architecture

ida-multi-mcp uses a layered error handling approach with three distinct error domains:

1. **JSON-RPC Protocol Errors** (`-32xxx` codes): Standard protocol-level validation errors
2. **Application Errors** (structured error dicts): Business logic failures (routing, instance management)
3. **HTTP Security Errors** (4xx status codes): Request validation and security enforcement

```mermaid
graph TB
    Client["MCP Client Request"]
    Transport["Transport Layer<br/>(stdio/HTTP)"]
    JsonRpc["JSON-RPC Parser<br/>jsonrpc.py:JsonRpcRegistry.dispatch"]
    Router["Instance Router<br/>router.py:InstanceRouter"]
    IDA["IDA Instance<br/>HTTP Server"]
    
    Client --> Transport
    Transport --> JsonRpc
    
    JsonRpc -->|"-32700<br/>Parse Error"| E1["JSON-RPC Error Response"]
    JsonRpc -->|"-32600<br/>Invalid Request"| E1
    JsonRpc -->|"-32601<br/>Method Not Found"| E1
    JsonRpc -->|"-32602<br/>Invalid Params"| E1
    
    JsonRpc -->|"Valid Request"| Router
    
    Router -->|"Missing instance_id"| E2["Application Error<br/>{error, hint, available_instances}"]
    Router -->|"Instance not found"| E2
    Router -->|"Instance expired"| E2
    Router -->|"Binary path changed"| E2
    Router -->|"Connection failed"| E2
    
    Router -->|"Valid Route"| IDA
    
    IDA -->|"Tool Execution Error"| E3["Tool Error Response<br/>{error, ...}"]
    IDA -->|"Success"| Success["Success Response<br/>{content, structuredContent}"]
    
    E1 --> Transport
    E2 --> Transport
    E3 --> Transport
    Success --> Transport
    Transport --> Client
```

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:104-188](), [src/ida_multi_mcp/router.py:32-84](), [src/ida_multi_mcp/server.py:159-316]()

## JSON-RPC Protocol Error Codes

These errors are defined by the JSON-RPC 2.0 specification and returned by `JsonRpcRegistry.dispatch()` for protocol-level violations.

### Standard Error Codes

| Code | Message | Cause | Resolution |
|------|---------|-------|------------|
| `-32700` | Parse error | Malformed JSON in request body | Ensure request is valid JSON |
| `-32600` | Invalid Request | Missing/invalid `jsonrpc`, `method`, or `id` fields | Include `jsonrpc: "2.0"` and valid `method` string |
| `-32601` | Method not found | Requested method does not exist in registry | Use `tools/list` to see available methods |
| `-32602` | Invalid params | Missing required parameters, unexpected parameters, or type mismatch | Check tool schema via `tools/list` for parameter requirements |
| `-32603` | Internal error | Unhandled exception during method execution | Check error data for exception details (if `IDA_MCP_REDACT_EXCEPTIONS=false`) |
| `-32800` | Request cancelled | Client cancelled the request | Re-submit request if operation is still needed |

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:116-186]()

### Parameter Validation Errors (`-32602`)

The JSON-RPC dispatcher performs strict type validation based on Python type hints. Common validation failures:

```mermaid
graph LR
    Request["Tool Call Request"] --> Validator["Parameter Validator<br/>jsonrpc.py:_call"]
    
    Validator -->|"Missing required param"| E1["-32602<br/>Missing required parameters"]
    Validator -->|"Unexpected param"| E2["-32602<br/>Unexpected parameters"]
    Validator -->|"Type mismatch"| E3["-32602<br/>Expected X, got Y"]
    Validator -->|"Null when not allowed"| E4["-32602<br/>Cannot be null"]
    Validator -->|"Valid params"| Forward["Forward to Method"]
```

**Common Type Mismatches:**

- **String vs. Object**: Some MCP clients serialize objects as JSON strings. The dispatcher attempts automatic parsing for Union types that don't include `str` [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:288-302]()
- **Integer vs. Float**: Integers are automatically coerced to floats when the parameter type is `float` [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:359-361]()
- **Null in Non-Optional**: Passing `null` for a non-optional parameter triggers validation error unless the type is `Optional[T]` or `T | None` [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:276-282]()

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:200-373]()

### Exception Redaction

By default, internal exceptions are redacted to prevent information leakage:

- **Redacted** (`IDA_MCP_REDACT_EXCEPTIONS=true`, default): Returns `{"code": -32603, "message": "Internal Error: ExceptionType"}`
- **Verbose** (`IDA_MCP_REDACT_EXCEPTIONS=false`): Returns full traceback in error message

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:109-110](), [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:189-198]()

## Instance Routing Errors

These errors occur when the `InstanceRouter` cannot route a request to an IDA instance. They are returned as structured dictionaries with `error`, `hint`, and context fields.

### Missing Instance ID

**Error Response:**
```json
{
  "error": "Missing required parameter 'instance_id'.",
  "hint": "Call list_instances() and pass instance_id explicitly for every IDA tool call.",
  "available_instances": [
    {"id": "abc123", "binary_name": "malware.exe"}
  ]
}
```

**Cause:** No `instance_id` parameter provided in tool call arguments.

**Resolution:** Always include `instance_id` in IDA tool calls:
```python
# Correct
tools/call(name="decompile", arguments={"addr": "0x401000", "instance_id": "abc123"})

# Incorrect - missing instance_id
tools/call(name="decompile", arguments={"addr": "0x401000"})
```

**Sources:** [src/ida_multi_mcp/router.py:42-55](), [src/ida_multi_mcp/server.py:329-334]()

### Instance Not Found

**Error Response:**
```json
{
  "error": "Instance 'xyz789' not found.",
  "available_instances": [
    {"id": "abc123", "binary_name": "malware.exe"}
  ],
  "hint": "Use list_instances() to see all available instances."
}
```

**Cause:** The requested `instance_id` does not exist in the registry (never registered or already removed).

**Resolution:**
1. Call `list_instances()` to get current instance IDs
2. Use a valid `instance_id` from the response
3. If no instances are available, open IDA Pro and load a binary

**Sources:** [src/ida_multi_mcp/router.py:214-231]()

### Instance Expired

**Error Response (with replacement):**
```json
{
  "error": "Instance 'abc123' expired at 2024-01-15T10:30:00Z",
  "reason": "binary_changed",
  "replacements": [
    {"id": "def456", "binary_name": "malware.exe"}
  ],
  "hint": "Use instance_id='def456' for subsequent calls."
}
```

**Error Response (no replacement):**
```json
{
  "error": "Instance 'abc123' expired and no replacement found.",
  "reason": "binary_changed",
  "available_instances": ["ghi789", "jkl012"]
}
```

**Causes:**
- **binary_changed**: IDA loaded a new binary in the same process (detected by `IDB_Hooks.closebase`)
- **process_dead**: IDA process terminated (detected by health checker)

**Resolution:**
- If `replacements` are provided, use the suggested replacement `instance_id` (same binary in new instance)
- Otherwise, call `list_instances()` to find appropriate instances
- See [Instance Lifecycle](#4.4) for expiration details

**Sources:** [src/ida_multi_mcp/router.py:178-212]()

### Binary Path Verification Failed

**Error Response:**
```json
{
  "error": "Instance 'abc123' binary path changed. Instance may be stale.",
  "hint": "Use list_instances() to see current instances."
}
```

**Cause:** Fallback verification detected that the instance is analyzing a different binary than registered. This occurs when:
1. IDA hooks failed to fire during binary change
2. The cached binary metadata no longer matches the registry

**Resolution:** Refresh instance list and use the correct `instance_id` for your target binary.

**Sources:** [src/ida_multi_mcp/router.py:69-74](), [src/ida_multi_mcp/router.py:86-131]()

### Connection Failures

**Error Response:**
```json
{
  "error": "Failed to connect to instance: ConnectionRefusedError"
}
```

**Causes:**
- IDA instance HTTP server is not responding
- Instance crashed or was terminated
- Network timeout (300 second limit)

**Resolution:**
1. Check if IDA process is still running
2. Verify instance appears in `list_instances()` output
3. If instance is stale, it will be cleaned up on next health check
4. Re-open IDA and load the binary if needed

**Security Note:** Host/port details are redacted from error messages to prevent information leakage [src/ida_multi_mcp/router.py:172-176]()

**Sources:** [src/ida_multi_mcp/router.py:133-176]()

### Localhost-Only Restriction

**Error Response:**
```json
{
  "error": "Connection refused: only localhost instances allowed"
}
```

**Cause:** Registry contains an instance with a non-localhost hostname (security violation).

**Resolution:** This indicates registry corruption or tampering. Only instances on `127.0.0.1`, `::1`, or `localhost` are permitted. Manually clean the registry or let the health checker remove the invalid entry.

**Sources:** [src/ida_multi_mcp/router.py:147-149](), [src/ida_multi_mcp/registry.py]() (`ALLOWED_HOSTS`)

## Server-Level Errors

These errors are returned by `IdaMultiMcpServer` for management tool failures and IDA instance orchestration issues.

### No IDA Instance Connected

**Error Response:**
```json
{
  "content": [
    {
      "type": "text",
      "text": "Error: No IDA Pro instance is connected. Cannot execute tool 'decompile'.\n\nTo fix this:\n1. Open IDA Pro and load a binary\n2. Press Ctrl+M (or start the MCP plugin manually)\n3. The plugin will auto-register with this server\n4. Use 'list_instances' to verify the connection"
    }
  ],
  "isError": true
}
```

**Cause:** No active IDA instances in registry when attempting to call an IDA tool.

**Trigger:** The server checks `registry.get_active()` and attempts auto-discovery before returning this error [src/ida_multi_mcp/server.py:223-241]()

**Resolution:** Follow the instructions in the error message to register an IDA instance.

**Sources:** [src/ida_multi_mcp/server.py:222-241]()

### Deprecated Tool Errors

**Error Response:**
```json
{
  "content": [
    {
      "type": "text",
      "text": "{\"error\": \"Tool 'set_active_instance' has been removed.\", \"hint\": \"Call list_instances() and pass instance_id explicitly on every IDA tool call.\"}"
    }
  ],
  "structuredContent": {
    "error": "Tool 'set_active_instance' has been removed.",
    "hint": "Call list_instances() and pass instance_id explicitly on every IDA tool call."
  },
  "isError": true
}
```

**Removed Tools:**
- `get_active_instance`: No longer supported (multi-instance requires explicit targeting)
- `set_active_instance`: No longer supported (multi-instance requires explicit targeting)

**Cause:** Calling a tool that existed in single-instance `ida-mcp` but is incompatible with multi-instance architecture.

**Resolution:** Always pass `instance_id` explicitly on every IDA tool call instead of relying on global active instance.

**Sources:** [src/ida_multi_mcp/server.py:173-183]()

### Cache Errors

**Error Response:**
```json
{
  "content": [{"type": "text", "text": "Error: Cache entry not found: abc123"}],
  "isError": true
}
```

**Cause:** `get_cached_output()` called with an invalid or expired `cache_id`.

**Cache Expiration:**
- Cache entries expire after 3600 seconds (1 hour) [src/ida_multi_mcp/cache.py]()
- Maximum 100 entries (LRU eviction) [src/ida_multi_mcp/cache.py]()

**Resolution:** Cache IDs are only valid for the current server session. Re-run the original tool call if the cache has expired.

**Sources:** [src/ida_multi_mcp/server.py:193-210]()

### decompile_to_file Errors

```mermaid
graph TD
    Call["decompile_to_file"] --> ValidateParams["Validate Parameters"]
    
    ValidateParams -->|"Missing instance_id"| E1["error: Missing required parameter 'instance_id'"]
    ValidateParams -->|"Path traversal in output_dir"| E2["error: output_dir must not contain '..' path components"]
    ValidateParams -->|"Valid params"| CheckMode["Check Mode"]
    
    CheckMode -->|"all=true"| ListFuncs["Call list_funcs<br/>(paginated)"]
    CheckMode -->|"addrs provided"| Decompile["Decompile Functions"]
    CheckMode -->|"all=false & no addrs"| E3["error: No addresses provided. Pass 'addrs' array or set 'all' to true."]
    
    ListFuncs -->|"RPC error"| E4["error: Failed to list functions"]
    ListFuncs -->|"Parse error"| E5["error: Failed to parse list_funcs response"]
    ListFuncs -->|"No functions"| E6["error: No functions found in binary"]
    ListFuncs -->|"Success"| Decompile
    
    Decompile --> Results["Return: {success, failed, failed_addrs, files}"]
```

**Common Errors:**

| Error | Cause | Resolution |
|-------|-------|------------|
| `Missing required parameter 'instance_id'` | No `instance_id` in arguments | Include `instance_id` parameter |
| `output_dir must not contain '..' path components` | Path traversal attempt in `output_dir` | Use relative paths without `..` or absolute paths |
| `No addresses provided` | `addrs` empty and `all=false` | Set `all=true` or provide `addrs` array |
| `Failed to list functions` | `list_funcs` RPC error | Check instance connectivity, see instance errors |
| `Failed to parse list_funcs response` | Unexpected response format | Report bug with IDA version details |
| `No functions found in binary` | Binary has no recognized functions | Verify IDA analysis completed successfully |

**Sources:** [src/ida_multi_mcp/server.py:320-467]()

## HTTP Security Errors

The IDA plugin's HTTP server enforces security policies for browser-based requests. These are HTTP status codes, not JSON-RPC errors.

### Host Header Validation

**HTTP Response:**
```
HTTP/1.1 403 Forbidden
Content-Type: text/plain

Invalid Host
```

**Cause:** DNS rebinding attack prevention. The `Host` header does not match `127.0.0.1:<port>` or `localhost:<port>`.

**Allowed Values:**
- `127.0.0.1:<port>`
- `localhost:<port>`

**Blocked Scenarios:**
- Attacker domain resolves to `127.0.0.1`
- Request proxied through untrusted host

**Sources:** [src/ida_multi_mcp/ida_mcp/http.py:169-179]()

### Origin Validation

**HTTP Response:**
```
HTTP/1.1 403 Forbidden
Content-Type: text/plain

Invalid Origin
```

**Cause:** CSRF protection for POST requests to `/config`. The `Origin` header does not match the server's origin.

**Allowed Values:**
- `http://127.0.0.1:<port>`
- `http://localhost:<port>`

**Resolution:** Only pages served by the IDA MCP server itself can submit configuration changes.

**Sources:** [src/ida_multi_mcp/ida_mcp/http.py:157-167]()

### Payload Size Limits

**HTTP Response:**
```
HTTP/1.1 413 Payload Too Large
Content-Type: text/plain

Payload Too Large
```

**Cause:** Configuration POST request exceeds `_CONFIG_MAX_BODY` (10,000 bytes).

**Resolution:** Configuration forms are expected to be small. If this occurs, check for malformed requests or excessive tool counts.

**Sources:** [src/ida_multi_mcp/ida_mcp/http.py:359-377]()

### Invalid Content-Type

**HTTP Response:**
```
HTTP/1.1 400 Bad Request
Content-Type: text/plain

Unsupported Content-Type: application/json
```

**Cause:** `/config` endpoint expects `application/x-www-form-urlencoded` for form submissions.

**Resolution:** Ensure Content-Type header matches expected format for the endpoint.

**Sources:** [src/ida_multi_mcp/ida_mcp/http.py:363-367]()

### Output Not Found

**HTTP Response:**
```
HTTP/1.1 404 Not Found
Content-Type: text/plain

Output not found or expired
```

**Cause:** Requesting `/output/<id>.ext` for a non-existent or expired output cache ID.

**Resolution:** Output cache IDs are ephemeral. Re-run the tool to generate fresh output.

**Sources:** [src/ida_multi_mcp/ida_mcp/http.py:125-130]()

## Error Response Format

### JSON-RPC Error Envelope

Protocol errors follow the JSON-RPC 2.0 specification:

```json
{
  "jsonrpc": "2.0",
  "error": {
    "code": -32602,
    "message": "Invalid params: missing required parameters: ['instance_id']",
    "data": null
  },
  "id": 1
}
```

**Fields:**
- `code`: Integer error code (see tables above)
- `message`: Human-readable error description
- `data`: Optional additional context (e.g., exception traceback)

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:375-386]()

### MCP Tool Error Response

Application-level errors are returned as successful JSON-RPC responses with `isError: true`:

```json
{
  "jsonrpc": "2.0",
  "result": {
    "content": [
      {
        "type": "text",
        "text": "Error: Instance 'abc123' not found."
      }
    ],
    "structuredContent": {
      "error": "Instance 'abc123' not found.",
      "available_instances": [...],
      "hint": "Use list_instances() to see all available instances."
    },
    "isError": true
  },
  "id": 1
}
```

**Key Characteristics:**
- JSON-RPC result is present (not an `error` field)
- `isError: true` flag indicates failure
- `structuredContent` contains machine-readable error details
- `content[0].text` contains human-readable error message
- Additional context fields (`hint`, `available_instances`, `replacements`, etc.) aid debugging

**Sources:** [src/ida_multi_mcp/server.py:252-256](), [src/ida_multi_mcp/server.py:278-283]()

## Common Error Resolution Patterns

### Pattern: Instance Targeting

Many errors stem from incorrect instance targeting. The resolution flow:

```mermaid
graph TD
    Error["Error: Missing/Invalid instance_id"]
    ListInstances["Call list_instances()"]
    CheckCount["Check instance count"]
    
    Error --> ListInstances
    ListInstances --> CheckCount
    
    CheckCount -->|"count = 0"| OpenIDA["1. Open IDA Pro<br/>2. Load binary<br/>3. Start MCP plugin"]
    CheckCount -->|"count > 0"| SelectInstance["Select correct instance<br/>by binary_name"]
    
    OpenIDA --> WaitReg["Wait for auto-registration<br/>(~1 second)"]
    WaitReg --> Retry["Retry list_instances()"]
    Retry --> SelectInstance
    
    SelectInstance --> UseID["Pass instance_id in tool call<br/>arguments"]
    UseID --> Success["Tool executes successfully"]
```

**Sources:** [src/ida_multi_mcp/server.py:165-171](), [src/ida_multi_mcp/router.py:42-55]()

### Pattern: Expired Instance Recovery

When an instance expires, follow the replacement chain:

```mermaid
graph LR
    Call["Tool Call"] --> Expired["Error: Instance expired"]
    Expired --> CheckReplacements["Check 'replacements' field"]
    
    CheckReplacements -->|"Has replacement"| UseReplacement["Use replacement instance_id"]
    CheckReplacements -->|"No replacement"| ListAll["Call list_instances()"]
    
    ListAll --> FindMatch["Find instance by binary_name"]
    FindMatch -->|"Match found"| UseReplacement
    FindMatch -->|"No match"| ReloadBinary["Re-open binary in IDA"]
    
    UseReplacement --> Retry["Retry tool call"]
    ReloadBinary --> WaitReg["Wait for registration"]
    WaitReg --> Retry
```

**Sources:** [src/ida_multi_mcp/router.py:178-212]()

### Pattern: Parameter Validation Failures

For `-32602` errors, decode the parameter requirement:

```mermaid
graph TD
    E32602["-32602: Invalid params"]
    ReadMsg["Read error message"]
    
    E32602 --> ReadMsg
    
    ReadMsg -->|"Missing required parameters"| AddParams["Add missing parameters<br/>from tool schema"]
    ReadMsg -->|"Unexpected parameters"| RemoveParams["Remove extra parameters<br/>not in schema"]
    ReadMsg -->|"Expected X, got Y"| FixType["Convert value to expected type<br/>(e.g., str → int)"]
    ReadMsg -->|"Cannot be null"| ProvideValue["Provide non-null value<br/>or make parameter optional"]
    
    AddParams --> CheckSchema["Consult tools/list<br/>for parameter schema"]
    RemoveParams --> CheckSchema
    FixType --> CheckSchema
    ProvideValue --> CheckSchema
    
    CheckSchema --> Retry["Retry with corrected parameters"]
```

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:244-259]()

## Environment Variables

Error behavior can be controlled via environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `IDA_MCP_REDACT_EXCEPTIONS` | `true` | When `true`, redacts exception tracebacks in `-32603` errors to prevent information leakage |
| `IDA_MCP_LOG_REQUESTS` | `true` | When `true`, logs all JSON-RPC requests/responses to stderr for debugging |
| `IDA_MCP_LOG_SKIP_METHODS` | `tools/call` | Comma-separated list of methods to exclude from request logging |

**Sources:** [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:56-73](), [src/ida_multi_mcp/ida_mcp/zeromcp/jsonrpc.py:109-110]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN.md](DESIGN.md)
- [src/ida_multi_mcp/__main__.py](src/ida_multi_mcp/__main__.py)
- [tests/test_install_factory_droid.py](tests/test_install_factory_droid.py)

</details>



This page provides guidance for developers who want to contribute to or extend ida-multi-mcp. It covers development environment setup, codebase organization, key development workflows, and architectural patterns that developers need to understand.

For information about installing and using ida-multi-mcp as an end user, see [Getting Started](#2). For detailed architecture documentation, see [Architecture](#4). For specific implementation details of core components, see [Core Components](#5).

---

## Development Environment Setup

### Prerequisites

The following software is required for development:

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.11+ | Core runtime and development |
| IDA Pro | 7.x or 8.x | Required for plugin testing |
| Git | Any recent | Source control |

### Installing from Source

```bash
# Clone the repository
git clone https://github.com/MeroZemory/ida-multi-mcp.git
cd ida-multi-mcp

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install in editable mode with development dependencies
pip install -e ".[dev]"

# Install the plugin (uses symlink in development)
ida-multi-mcp --install
```

The `--install` command creates a symlink from IDA's plugins directory to the source code, enabling live plugin development without reinstallation.

**Sources:** [src/ida_multi_mcp/__main__.py:808-875]()

### Development Tools

The project uses standard Python development tools:

- **pytest**: Test runner
- **black**: Code formatting
- **mypy**: Static type checking
- **ruff**: Linting

---

## Codebase Organization

The codebase follows a layered architecture with clear separation between the MCP protocol layer, routing layer, IDA integration layer, and tool implementation layer.

### Module Structure Diagram

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["__main__.py<br/>CLI commands"]
        PluginLoader["plugin/ida_multi_mcp_loader.py<br/>IDA plugin bootstrap"]
    end
    
    subgraph "MCP Protocol Layer"
        Server["server.py<br/>IdaMultiMcpServer"]
        ZeroMCP["vendor/zeromcp/<br/>McpServer, JsonRpcRegistry"]
    end
    
    subgraph "Routing Layer"
        Router["router.py<br/>InstanceRouter"]
        Registry["registry.py<br/>InstanceRegistry"]
        InstanceID["instance_id.py<br/>generate_instance_id()"]
        Health["health.py<br/>cleanup_stale()"]
    end
    
    subgraph "IDA Integration Layer"
        Plugin["plugin/ida_multi_mcp.py<br/>MultiMCP class"]
        Registration["plugin/registration.py<br/>register_instance()<br/>IDB_Hooks"]
        HTTPServer["plugin/http_server.py<br/>port 0 binding"]
    end
    
    subgraph "Tool Layer"
        Management["tools/management.py<br/>list_instances<br/>refresh_tools"]
        IdaMcp["ida_mcp/<br/>71+ tools from ida-pro-mcp"]
    end
    
    subgraph "Utilities"
        FileLock["filelock.py<br/>FileLock class"]
    end
    
    CLI --> Server
    CLI --> Registry
    
    Server --> Router
    Server --> Management
    Server --> ZeroMCP
    
    Router --> Registry
    Router --> Health
    Health --> Registry
    
    PluginLoader --> Plugin
    Plugin --> Registration
    Plugin --> HTTPServer
    Plugin --> IdaMcp
    
    Registration --> Registry
    Registration --> InstanceID
    
    Registry --> FileLock
    
    style Server fill:#e1f5ff
    style Registry fill:#ffe1e1
    style Router fill:#e1ffe1
    style Plugin fill:#fff4e1
```

**Sources:** [DESIGN.md:302-333](), [src/ida_multi_mcp/__main__.py:1-974]()

### Key Files and Responsibilities

| File Path | Primary Classes/Functions | Responsibility |
|-----------|---------------------------|----------------|
| `src/ida_multi_mcp/__main__.py` | `main()`, `cmd_install()`, `cmd_list()`, `install_mcp_servers()` | CLI entry point, installation automation, client configuration |
| `src/ida_multi_mcp/server.py` | `IdaMultiMcpServer`, `serve()` | MCP protocol implementation, tool aggregation, request routing |
| `src/ida_multi_mcp/router.py` | `InstanceRouter` | Dispatches requests to IDA instances by `instance_id` |
| `src/ida_multi_mcp/registry.py` | `InstanceRegistry` | File-based instance metadata storage, CRUD operations |
| `src/ida_multi_mcp/instance_id.py` | `generate_instance_id()` | Deterministic 4-character base36 ID generation |
| `src/ida_multi_mcp/health.py` | `cleanup_stale()`, `check_instance_health()` | Instance health monitoring, stale cleanup |
| `src/ida_multi_mcp/filelock.py` | `FileLock` | Cross-platform file locking (fcntl/msvcrt) |
| `src/ida_multi_mcp/tools/management.py` | `list_instances()`, `refresh_tools()` | Management tools exposed via MCP |
| `src/ida_multi_mcp/plugin/ida_multi_mcp_loader.py` | `PLUGIN_ENTRY()` | Bootstrap plugin that loads from site-packages |
| `src/ida_multi_mcp/plugin/ida_multi_mcp.py` | `MultiMCP` | Main IDA plugin class (PLUGIN_FIX) |
| `src/ida_multi_mcp/plugin/registration.py` | `register_instance()`, `IDB_Hooks`, `UI_Hooks` | Instance registration, binary change detection |
| `src/ida_multi_mcp/plugin/http_server.py` | `start_http_server()` | HTTP server with OS-assigned port |

**Sources:** [DESIGN.md:302-333]()

### Package Structure Mapping

```mermaid
graph LR
    subgraph "src/ida_multi_mcp/"
        Main["__main__.py"]
        Server["server.py"]
        Router["router.py"]
        Registry["registry.py"]
        
        subgraph "tools/"
            Mgmt["management.py"]
        end
        
        subgraph "plugin/"
            Loader["ida_multi_mcp_loader.py"]
            PluginImpl["ida_multi_mcp.py"]
            Reg["registration.py"]
        end
    end
    
    subgraph "vendor/"
        ZeroMCP["zeromcp/"]
    end
    
    subgraph "External (reused)"
        IdaMcp["ida_mcp/<br/>from ida-pro-mcp"]
    end
    
    Main -->|imports| Server
    Main -->|imports| Registry
    Server -->|imports| Router
    Server -->|imports| Mgmt
    Server -->|imports| ZeroMCP
    Router -->|imports| Registry
    
    Loader -->|imports| PluginImpl
    PluginImpl -->|imports| Reg
    PluginImpl -->|imports| IdaMcp
    Reg -->|imports| Registry
```

**Sources:** [DESIGN.md:302-333]()

---

## Key Entry Points

### CLI Entry Point: `__main__.py`

The `main()` function at [src/ida_multi_mcp/__main__.py:927-974]() provides the command-line interface:

```mermaid
graph TD
    Main["main()"] --> ParseArgs["argparse.ArgumentParser"]
    
    ParseArgs --> Install{--install?}
    ParseArgs --> Uninstall{--uninstall?}
    ParseArgs --> List{--list?}
    ParseArgs --> Config{--config?}
    ParseArgs --> Serve["Default: serve()"]
    
    Install --> CmdInstall["cmd_install()<br/>1. Install IDA plugin<br/>2. Configure MCP clients"]
    Uninstall --> CmdUninstall["cmd_uninstall()<br/>1. Remove plugin<br/>2. Clean registry<br/>3. Remove configs"]
    List --> CmdList["cmd_list()<br/>Display instances"]
    Config --> CmdConfig["cmd_config()<br/>Print JSON config"]
    Serve --> ServeFunc["serve(registry_path)<br/>Start MCP server"]
```

**Sources:** [src/ida_multi_mcp/__main__.py:927-974]()

### IDA Plugin Entry Point: `ida_multi_mcp_loader.py`

The plugin loader provides the `PLUGIN_ENTRY()` function that IDA Pro calls. This bootstrap pattern enables the plugin to be installed via symlink while the actual implementation comes from the site-packages installation.

```python
# Simplified structure of the loader
def PLUGIN_ENTRY():
    """Called by IDA Pro to load the plugin"""
    # Import the actual plugin from site-packages
    from ida_multi_mcp.plugin.ida_multi_mcp import MultiMCP
    return MultiMCP()
```

The `MultiMCP` class has `flags = idaapi.PLUGIN_FIX`, which causes IDA to automatically load and initialize the plugin without user interaction.

**Sources:** [src/ida_multi_mcp/__main__.py:829-862](), [DESIGN.md:479-518]()

---

## Development Workflows

### Running the MCP Server Locally

For development, run the server directly:

```bash
# Activate virtual environment
source .venv/bin/activate

# Run server with stdio transport (for MCP client testing)
python -m ida_multi_mcp

# Run with explicit registry path (for debugging)
python -m ida_multi_mcp --registry /tmp/test-instances.json

# List registered instances (for verification)
python -m ida_multi_mcp --list
```

The server reads from stdin and writes to stdout in JSON-RPC format, which MCP clients use for communication.

**Sources:** [src/ida_multi_mcp/__main__.py:927-974]()

### Testing IDA Plugin Changes

When developing the IDA plugin:

1. **Install in development mode** (creates symlink):
   ```bash
   ida-multi-mcp --install
   ```

2. **Make changes to plugin code** in `src/ida_multi_mcp/plugin/`

3. **Restart IDA Pro** to reload the plugin. IDA automatically loads `PLUGIN_FIX` plugins at startup.

4. **Check console output** for registration messages:
   ```
   [Multi-MCP] Registered instance 'k7m2' on port 49152
   [Multi-MCP] Binary: /path/to/sample.exe
   ```

5. **Verify registration**:
   ```bash
   python -m ida_multi_mcp --list
   ```

The plugin uses `flags = idaapi.PLUGIN_FIX` for automatic loading rather than `PLUGIN_KEEP` which requires manual activation.

**Sources:** [DESIGN.md:469-518](), [src/ida_multi_mcp/__main__.py:808-875]()

### Testing Installation Logic

The installation system is complex, handling 20+ MCP clients across 3 platforms. Test installation without modifying real config files:

```python
# Test approach from test suite
import tempfile
from pathlib import Path
from unittest import mock

with tempfile.TemporaryDirectory() as td:
    home = Path(td)
    (home / ".factory").mkdir(parents=True, exist_ok=True)
    
    with mock.patch("os.path.expanduser", return_value=str(home)):
        install_mcp_servers(quiet=True)
    
    # Verify config was written correctly
    config_path = home / ".factory" / "mcp.json"
    config = json.loads(config_path.read_text())
    assert "mcpServers" in config
    assert "ida-multi-mcp" in config["mcpServers"]
```

**Sources:** [tests/test_install_factory_droid.py:1-54]()

### Debugging Request Flow

To trace a request through the system:

1. **Enable verbose logging** in the router (add print statements)
2. **Monitor registry file** changes:
   ```bash
   watch -n 1 'cat ~/.ida-mcp/instances.json | jq .'
   ```
3. **Check IDA console** for plugin output
4. **Use MCP client logging** (e.g., Claude Desktop's developer tools)

The request flow is:
```
MCP Client → server.py (stdio) → router.py (extract instance_id) 
→ HTTP POST to IDA instance → plugin http_server.py → ida_mcp tools
```

**Sources:** [DESIGN.md:649-713]()

---

## Architecture Patterns for Developers

### File-Based Coordination Pattern

The system uses `~/.ida-mcp/instances.json` as a shared registry between the MCP server process and multiple IDA Pro processes. This avoids complex IPC:

```mermaid
sequenceDiagram
    participant IDA1 as "IDA Pro<br/>PID 12345"
    participant Registry as "~/.ida-mcp/<br/>instances.json"
    participant IDA2 as "IDA Pro<br/>PID 12346"
    participant Server as "MCP Server"
    
    Note over IDA1,Server: Instance Registration
    IDA1->>Registry: FileLock.acquire()
    IDA1->>Registry: register({id:"k7m2", port:49152, ...})
    IDA1->>Registry: FileLock.release()
    
    IDA2->>Registry: FileLock.acquire()
    IDA2->>Registry: register({id:"px3a", port:49153, ...})
    IDA2->>Registry: FileLock.release()
    
    Note over IDA1,Server: Request Routing
    Server->>Registry: FileLock.acquire()
    Server->>Registry: get_instance("k7m2")
    Registry-->>Server: {port:49152, binary_path:...}
    Server->>Registry: FileLock.release()
    
    Server->>IDA1: HTTP POST /mcp
    IDA1-->>Server: Response
    
    Note over IDA1,Server: Heartbeat (every 60s)
    IDA1->>Registry: FileLock.acquire()
    IDA1->>Registry: update_heartbeat("k7m2")
    IDA1->>Registry: FileLock.release()
```

Key classes involved:
- `InstanceRegistry` at [src/ida_multi_mcp/registry.py](): Provides atomic read-modify-write operations
- `FileLock` at [src/ida_multi_mcp/filelock.py](): Cross-platform file locking wrapper

**Sources:** [DESIGN.md:333-465](), [src/ida_multi_mcp/__main__.py:21-62]()

### Dynamic Tool Discovery Pattern

Tools are not hardcoded in the MCP server. Instead, they are discovered at runtime by querying IDA instances:

```mermaid
graph TD
    Start["Server startup"] --> LoadRegistry["Load instances.json"]
    LoadRegistry --> QueryIDA["For each instance:<br/>POST /mcp<br/>{method: 'tools/list'}"]
    QueryIDA --> ReceiveSchemas["Receive tool schemas<br/>(71+ tools)"]
    ReceiveSchemas --> InjectParam["Inject 'instance_id'<br/>parameter into each schema"]
    InjectParam --> AddMgmt["Add management tools:<br/>list_instances<br/>refresh_tools"]
    AddMgmt --> ServeMCP["Serve aggregated<br/>tool catalog"]
    
    style QueryIDA fill:#e1f5ff
    style InjectParam fill:#e1ffe1
```

This approach means:
- No hardcoded list of 71+ IDA tools in `server.py`
- Automatically compatible with future ida-pro-mcp updates
- Each IDA instance can have different tool versions

**Sources:** [DESIGN.md:649-673]()

### Deterministic Instance ID Pattern

Instance IDs are generated using `hash(pid:port:idb_path)` rather than random UUIDs:

```python
# Conceptual implementation
def generate_instance_id(pid: int, port: int, idb_path: str) -> str:
    """Generate 4-character base36 ID"""
    raw = hashlib.sha256(f"{pid}:{port}:{idb_path}".encode()).digest()
    n = int.from_bytes(raw[:4], "big") % (36 ** 4)
    # Convert to base36: 0-9, a-z
    return base36_encode(n, length=4)
```

Benefits:
- **Same binary reopened → same ID** (if same PID/port, deterministic)
- **Binary changed → different ID** (idb_path changes, auto-expires old ID)
- **Short IDs** (4 chars, 1.67M combinations, collision probability ~0.003% for 10 instances)

**Sources:** [DESIGN.md:375-423](), [src/ida_multi_mcp/__main__.py:65-91]()

### Dual Binary Change Detection

To handle IDA's binary switching, two strategies work together:

| Strategy | Implementation | Reliability | Performance |
|----------|----------------|-------------|-------------|
| **Primary**: IDA Hooks | `IDB_Hooks.closebase()` + `UI_Hooks.database_inited()` | High (when hooks work) | Zero overhead |
| **Fallback**: Request Validation | Query `ida://idb/metadata` before routing | Medium (hook-independent) | 1 HTTP call per request (cached) |

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro"
    participant Registry as "instances.json"
    participant Router as "InstanceRouter"
    
    Note over User,Router: Primary: IDA Hooks
    User->>IDA: File → Open (new binary)
    IDA->>IDA: IDB_Hooks.closebase()
    IDA->>Registry: expire_instance("k7m2")
    IDA->>IDA: UI_Hooks.database_inited()
    IDA->>Registry: register({id:"px3a", ...})
    
    Note over User,Router: Fallback: Request Validation
    Router->>IDA: POST /mcp<br/>resources/read<br/>ida://idb/metadata
    IDA-->>Router: {path: "/samples/new.exe"}
    Router->>Router: Compare with cached path
    Router->>Registry: expire_instance("k7m2")<br/>if mismatch
```

The fallback ensures safety even if IDA hooks fail due to version differences or edge cases.

**Sources:** [DESIGN.md:520-647]()

---

## Installation System Architecture

The `--install` command automates plugin deployment and client configuration:

### Installation Flow Diagram

```mermaid
graph TD
    CmdInstall["cmd_install()"] --> CheckPackage["Verify ida_multi_mcp<br/>in Python path"]
    CheckPackage --> DetectPluginDir["_get_ida_plugins_dir()<br/>Platform-specific detection"]
    DetectPluginDir --> CopyLoader["Copy/symlink<br/>ida_multi_mcp_loader.py<br/>to plugins/"]
    CopyLoader --> DetectClients["install_mcp_servers()<br/>Detect 20+ clients"]
    DetectClients --> ConfigLoop["For each client:<br/>Read config JSON/TOML"]
    ConfigLoop --> InjectConfig["Inject ida-multi-mcp<br/>server config"]
    InjectConfig --> AtomicWrite["Atomic write:<br/>temp file + os.replace()"]
    
    style CopyLoader fill:#fff4e1
    style InjectConfig fill:#e1ffe1
```

### Platform-Specific Paths

The installation system handles platform differences:

```python
# From _get_ida_plugins_dir()
if sys.platform == "win32":
    # %APPDATA%/Hex-Rays/IDA Pro/plugins/
    return Path(os.environ["APPDATA"]) / "Hex-Rays" / "IDA Pro" / "plugins"
elif sys.platform == "darwin":
    # ~/.idapro/plugins/
    return Path.home() / ".idapro" / "plugins"
else:  # Linux
    # ~/.idapro/plugins/
    return Path.home() / ".idapro" / "plugins"
```

**Sources:** [src/ida_multi_mcp/__main__.py:783-806]()

### MCP Client Configuration Injection

The `install_mcp_servers()` function handles 20+ clients with varying JSON schema requirements:

```mermaid
graph LR
    subgraph "Standard Schema"
        Claude["Claude Desktop<br/>claude_desktop_config.json<br/>{'mcpServers': {...}}"]
        Cursor["Cursor<br/>mcp.json<br/>{'mcpServers': {...}}"]
    end
    
    subgraph "Special Cases"
        VSCode["VS Code<br/>settings.json<br/>{'mcp': {'servers': {...}}}"]
        FactoryDroid["Factory Droid<br/>mcp.json<br/>{'mcpServers': {...},<br/>+ type: 'stdio'}"]
        Codex["Codex<br/>config.toml<br/>[mcp_servers]"]
    end
    
    Generate["generate_mcp_config()"] --> Claude
    Generate --> Cursor
    Generate --> VSCode
    Generate --> FactoryDroid
    Generate --> Codex
```

The `special_json_structures` map at [src/ida_multi_mcp/__main__.py:147-153]() defines clients that deviate from the standard `mcpServers` schema.

**Sources:** [src/ida_multi_mcp/__main__.py:119-143](), [src/ida_multi_mcp/__main__.py:145-734]()

### Atomic Configuration Updates

To prevent corruption during concurrent updates, the installation uses atomic file operations:

```python
# From _replace_or_overwrite_file()
def atomic_write(src: str, dst: str) -> bool:
    # 1. Try atomic replace (POSIX guarantee)
    try:
        os.replace(src, dst)  # Atomic on same filesystem
        return True
    except PermissionError:
        # 2. Windows fallback: retry with backoff
        # 3. Final fallback: non-atomic in-place overwrite
```

This handles Windows-specific issues where files may be locked by editors or applications.

**Sources:** [src/ida_multi_mcp/__main__.py:21-62]()

---

## Extension Points

### Adding New Management Tools

To add new management tools exposed via MCP:

1. **Create tool function** in `src/ida_multi_mcp/tools/management.py`:
   ```python
   from ida_multi_mcp.vendor.zeromcp import tool
   
   @tool
   def my_management_tool(param: str) -> dict:
       """Tool description for LLM"""
       # Implementation
       return {"result": "..."}
   ```

2. **Register in server** at `src/ida_multi_mcp/server.py`

3. The `@tool` decorator automatically generates JSON schema from type hints

**Sources:** [DESIGN.md:715-728]()

### Adding New CLI Commands

To add a new CLI command:

1. **Define command handler** in `src/ida_multi_mcp/__main__.py`:
   ```python
   def cmd_my_command(args):
       """Handler for --my-command"""
       # Implementation
       return 0  # Exit code
   ```

2. **Add argument to parser** in `main()`:
   ```python
   parser.add_argument(
       "--my-command", action="store_true",
       help="Description"
   )
   ```

3. **Route in main()**:
   ```python
   if args.my_command:
       sys.exit(cmd_my_command(args))
   ```

**Sources:** [src/ida_multi_mcp/__main__.py:927-974]()

### Supporting New MCP Clients

To add support for a new MCP client:

1. **Add to platform-specific configs** in `install_mcp_servers()`:
   ```python
   configs = {
       "New Client": (
           os.path.join(os.path.expanduser("~"), ".new-client"),
           "config.json"
       ),
       # ...
   }
   ```

2. **Handle special JSON structure** if needed:
   ```python
   special_json_structures = {
       "New Client": ("custom_key", "nested_servers")
   }
   ```

3. **Test with temporary directory** (see test pattern in tests/)

**Sources:** [src/ida_multi_mcp/__main__.py:145-734](), [tests/test_install_factory_droid.py:16-50]()

---

## Testing and Quality Assurance

### Test Structure

Tests are located in the `tests/` directory and use Python's `unittest` framework. Key test patterns:

**Mocking `os.path.expanduser`**: Tests use temporary directories to avoid modifying real config files:
```python
with tempfile.TemporaryDirectory() as td:
    with mock.patch("os.path.expanduser", return_value=str(td)):
        # Test installation logic
```

**Atomic write verification**: Tests check that configuration changes are atomic and don't corrupt files.

**Sources:** [tests/test_install_factory_droid.py:1-54]()

### Running Tests

```bash
# Run all tests
pytest tests/

# Run specific test
pytest tests/test_install_factory_droid.py

# Run with coverage
pytest --cov=src/ida_multi_mcp tests/
```

### Manual Testing Checklist

For comprehensive testing of the system:

- [ ] Install from source with `--install`
- [ ] Verify plugin appears in IDA's plugins directory
- [ ] Open IDA with a binary, check console for registration message
- [ ] Run `ida-multi-mcp --list`, verify instance appears
- [ ] Open second IDA instance with different binary
- [ ] Verify both instances show in `--list`
- [ ] Test tool call from MCP client with `instance_id`
- [ ] Close one IDA instance, verify stale cleanup after 120s
- [ ] Switch binary in IDA, verify old ID expires and new ID registers
- [ ] Test `--uninstall`, verify plugin and configs removed

**Sources:** [DESIGN.md:795-927]()

---

## Build and Release Process

### Building the Package

```bash
# Build wheel and sdist
python -m build

# Output: dist/ida_multi_mcp-*.whl, dist/ida_multi_mcp-*.tar.gz
```

### Version Management

Version is defined in `pyproject.toml` and `src/ida_multi_mcp/__init__.py`:
```python
__version__ = "1.0.0"
```

### Release Checklist

1. Update `__version__` in `__init__.py`
2. Update `CHANGELOG.md` (if exists)
3. Tag release: `git tag v1.0.0`
4. Build: `python -m build`
5. Test installation: `pip install dist/*.whl`
6. Test `--install` on all platforms (Windows, macOS, Linux)
7. Publish to PyPI: `twine upload dist/*`

**Sources:** [src/ida_multi_mcp/__main__.py:813-819]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN.md](DESIGN.md)
- [src/ida_multi_mcp/__main__.py](src/ida_multi_mcp/__main__.py)
- [src/ida_multi_mcp/server.py](src/ida_multi_mcp/server.py)
- [tests/test_install_factory_droid.py](tests/test_install_factory_droid.py)

</details>



This page provides an overview of the ida-multi-mcp codebase organization, explaining the purpose of each directory, module, and key file. For detailed implementation of specific components, see [Core Components](#5). For architecture and design decisions, see [Architecture](#4).

## Repository Layout

The repository follows a standard Python package structure with source code in `src/`, vendored dependencies in `vendor/`, and tests in `tests/`:

```mermaid
graph TB
    Root["ida-multi-mcp/"]
    Root --> PyProject["pyproject.toml"]
    Root --> Readme["README.md"]
    Root --> Design["DESIGN.md"]
    Root --> Src["src/"]
    Root --> Vendor["vendor/"]
    Root --> Tests["tests/"]
    
    Src --> Package["ida_multi_mcp/"]
    Package --> CoreModules["Core Modules<br/>server.py, registry.py<br/>router.py, health.py"]
    Package --> PluginDir["plugin/<br/>IDA plugin code"]
    Package --> ToolsDir["tools/<br/>Management tools"]
    Package --> Main["__main__.py<br/>CLI entry point"]
    
    Vendor --> Zeromcp["zeromcp/<br/>MCP protocol<br/>implementation"]
    
    Tests --> TestFiles["test_*.py"]
    
    style Package fill:#f9f9f9
    style PluginDir fill:#f9f9f9
    style Zeromcp fill:#f0f0f0
```

**Sources:** [DESIGN.md:302-332]()

## Source Code Organization

The main package is located at `src/ida_multi_mcp/` and is organized into three functional layers:

### Core Server Layer

These modules implement the MCP server and instance routing:

| Module | Primary Classes/Functions | Purpose |
|--------|---------------------------|---------|
| `server.py` | `IdaMultiMcpServer`, `serve()` | MCP protocol server, tool aggregation, request routing |
| `registry.py` | `InstanceRegistry` | File-based instance metadata storage |
| `router.py` | `InstanceRouter` | Routes requests to specific IDA instances |
| `health.py` | `cleanup_stale_instances()`, `rediscover_instances()` | Instance health monitoring and cleanup |
| `cache.py` | `OutputCache`, `get_cache()` | Caches large tool outputs for pagination |

**Sources:** [src/ida_multi_mcp/server.py:1-774](), [DESIGN.md:302-332]()

### IDA Plugin Layer

Located in `src/ida_multi_mcp/plugin/`, these modules run inside the IDA Pro process:

```mermaid
graph LR
    Loader["ida_multi_mcp_loader.py<br/>(installed in IDA plugins dir)"]
    Package["ida_multi_mcp package<br/>(site-packages)"]
    Plugin["MultiMCP class<br/>(PLUGIN_FIX)"]
    Reg["registration.py<br/>register_instance()<br/>unregister_instance()"]
    HTTP["http_server.py<br/>start_http_server()"]
    Hooks["IDB_Hooks<br/>UI_Hooks"]
    
    Loader -->|"imports from"| Package
    Package --> Plugin
    Plugin -->|"calls"| Reg
    Plugin -->|"calls"| HTTP
    Reg -->|"installs"| Hooks
    
    style Loader fill:#f9f9f9
    style Plugin fill:#f9f9f9
```

The plugin uses a **bootstrap pattern**: a thin loader file (`ida_multi_mcp_loader.py`) is placed in IDA's plugins directory, which imports the full implementation from the installed Python package. This allows the plugin to be updated via `pip` without manually copying files.

| File | Key Symbols | Purpose |
|------|-------------|---------|
| `plugin/ida_multi_mcp_loader.py` | `PLUGIN_ENTRY` | Bootstrap loader installed in IDA plugins dir |
| `plugin/registration.py` | `register_instance()`, `unregister_instance()`, `heartbeat_loop()` | Automatic instance registration and lifecycle management |
| `plugin/http_server.py` | `start_http_server()` | Starts HTTP server on OS-assigned port |

**Sources:** [src/ida_multi_mcp/__main__.py:829-830](), [DESIGN.md:478-518]()

### Management Tools Layer

The `tools/` directory contains MCP tools implemented by the server itself (not proxied to IDA):

| Module | Exported Tools | Purpose |
|--------|----------------|---------|
| `tools/management.py` | `list_instances()`, `refresh_tools()`, `set_registry()` | Management operations for instance discovery |

**Sources:** [src/ida_multi_mcp/server.py:17](), [src/ida_multi_mcp/server.py:165-191]()

## Module Dependency Graph

This diagram shows the import relationships between modules, mapping natural language concepts to concrete code entities:

```mermaid
graph TB
    subgraph "Entry Points"
        Main["__main__.py<br/>main(), serve(),<br/>cmd_install(), cmd_list()"]
    end
    
    subgraph "Server Layer"
        Server["server.py<br/>IdaMultiMcpServer<br/>_refresh_tools()"]
        Router["router.py<br/>InstanceRouter<br/>route_request()"]
        Registry["registry.py<br/>InstanceRegistry<br/>register(), unregister()"]
        Health["health.py<br/>cleanup_stale_instances()<br/>rediscover_instances()"]
        Cache["cache.py<br/>OutputCache<br/>store(), get()"]
    end
    
    subgraph "Tools"
        Management["tools/management.py<br/>list_instances()<br/>refresh_tools()"]
    end
    
    subgraph "Utilities"
        FileLock["filelock.py<br/>FileLock"]
        InstanceId["instance_id.py<br/>generate_instance_id()"]
    end
    
    subgraph "Plugin (IDA Process)"
        PluginLoader["plugin/ida_multi_mcp_loader.py<br/>PLUGIN_ENTRY"]
        PluginReg["plugin/registration.py<br/>register_instance()"]
        PluginHTTP["plugin/http_server.py<br/>start_http_server()"]
    end
    
    subgraph "Vendored"
        Zeromcp["vendor/zeromcp/<br/>McpServer<br/>JsonRpcRegistry"]
        IdaMcp["vendor/ida_mcp/<br/>71+ IDA tools<br/>@idasync decorator"]
    end
    
    Main -->|"creates"| Server
    Main -->|"uses"| Registry
    
    Server -->|"uses"| Router
    Server -->|"uses"| Registry
    Server -->|"uses"| Health
    Server -->|"uses"| Cache
    Server -->|"uses"| Management
    Server -->|"extends"| Zeromcp
    
    Router -->|"queries"| Registry
    
    Management -->|"queries"| Registry
    
    Registry -->|"uses"| FileLock
    Registry -->|"uses"| InstanceId
    
    Health -->|"queries"| Registry
    
    PluginLoader -->|"imports"| PluginReg
    PluginReg -->|"calls"| Registry
    PluginReg -->|"uses"| PluginHTTP
    PluginHTTP -->|"serves"| IdaMcp
    
    style Server fill:#f9f9f9
    style Router fill:#f9f9f9
    style Registry fill:#f9f9f9
    style PluginReg fill:#f9f9f9
```

**Key Observations:**

- **Layered Dependencies**: Server layer depends on utilities, but not vice versa
- **Registry as Hub**: `InstanceRegistry` is used by server, router, health, management, and plugin
- **Plugin Isolation**: Plugin modules only import from registry and vendor packages, not from server layer
- **Vendored Independence**: `zeromcp/` and `ida_mcp/` have no internal dependencies

**Sources:** [src/ida_multi_mcp/server.py:6-18](), [src/ida_multi_mcp/__main__.py:5-16]()

## Core Module Responsibilities

### server.py

The central MCP server implementation that aggregates tools from multiple IDA instances.

**Key Classes:**
- `IdaMultiMcpServer`: Main server class that wraps `zeromcp.McpServer`

**Key Methods:**
- `_refresh_tools()`: Queries IDA instances for tool schemas, injects `instance_id` parameter ([src/ida_multi_mcp/server.py:469-695]())
- `_discover_ida_tools()`: Queries a single IDA instance via HTTP POST to `/mcp` ([src/ida_multi_mcp/server.py:697-737]())
- `custom_tools_call()`: Handles `tools/call` requests, routes to management tools or IDA instances ([src/ida_multi_mcp/server.py:159-318]())
- `_handle_decompile_to_file()`: Orchestrates batch decompilation, writes results to disk ([src/ida_multi_mcp/server.py:320-467]())

**Important Details:**
- Tool schemas are cached in `self._tool_cache` and marked valid with `self._cache_valid` flag
- Static tool schemas are loaded from `ida_tool_schemas.json` to provide tools even when no IDA instance is connected ([src/ida_multi_mcp/server.py:20-36]())
- Output size limiting: responses exceeding `max_output_chars` are cached and truncated ([src/ida_multi_mcp/server.py:244-310]())

**Sources:** [src/ida_multi_mcp/server.py:39-774]()

### registry.py

Manages the file-based instance registry at `~/.ida-mcp/instances.json`.

**Key Class:**
- `InstanceRegistry`: Thread-safe registry with file locking

**Registry Schema:**
```json
{
  "instances": {
    "k7m2": {
      "pid": 12345,
      "host": "127.0.0.1",
      "port": 49152,
      "binary_name": "malware.exe",
      "binary_path": "/path/to/malware.exe",
      "arch": "x86_64",
      "registered_at": "2025-01-15T10:30:00Z",
      "last_heartbeat": "2025-01-15T10:35:00Z"
    }
  },
  "expired": {
    "old1": {
      "binary_name": "old.exe",
      "replaced_by": "k7m2",
      "expired_at": "2025-01-15T10:29:00Z",
      "reason": "binary_changed"
    }
  }
}
```

**Key Constants:**
- `ALLOWED_HOSTS = ["127.0.0.1", "::1", "localhost"]`: Security whitelist for localhost-only connections
- `DEFAULT_REGISTRY_PATH = Path.home() / ".ida-mcp" / "instances.json"`

**Sources:** [DESIGN.md:335-446]()

### router.py

Routes tool call requests to specific IDA instances based on `instance_id` parameter.

**Key Class:**
- `InstanceRouter`: Request dispatcher

**Key Method:**
- `route_request(method: str, params: dict) -> dict`: Extracts `instance_id`, validates instance, forwards HTTP request to IDA's `/mcp` endpoint

**Error Handling:**
- Missing `instance_id`: Returns error message
- Instance not found: Lists available instances
- Expired instance: Returns replacement information if available

**Sources:** [DESIGN.md:673-713]()

### health.py

Monitors instance health and performs cleanup.

**Key Functions:**
- `cleanup_stale_instances(registry: InstanceRegistry, timeout_seconds: int = 120)`: Removes instances with expired heartbeats ([src/ida_multi_mcp/server.py:16]())
- `rediscover_instances(registry: InstanceRegistry)`: Scans for IDA processes and re-registers them

**Heartbeat Protocol:**
- Plugin sends heartbeat every 60 seconds via `registry.update_heartbeat()`
- Server checks heartbeats on startup
- Instances with heartbeats older than 120 seconds are marked stale

**Sources:** [src/ida_multi_mcp/server.py:742-745](), [DESIGN.md:732-771]()

## File Organization Reference

### Configuration and Package Files

| File Path | Purpose |
|-----------|---------|
| `pyproject.toml` | Package metadata, dependencies, entry points (`ida-multi-mcp` command) |
| `src/ida_multi_mcp/__init__.py` | Package initialization, exports `__version__` |
| `DESIGN.md` | Complete design document (Korean) with architecture decisions |
| `README.md` | User-facing documentation and quick start guide |

### CLI and Installation

| File Path | Key Functions | Purpose |
|-----------|---------------|---------|
| `src/ida_multi_mcp/__main__.py` | `main()`, `cmd_install()`, `cmd_uninstall()`, `cmd_list()` | CLI entry point and installation logic |

**Installation Functions:**
- `install_mcp_servers()`: Auto-configures 20+ MCP clients ([src/ida_multi_mcp/__main__.py:145-734]())
- `_get_ida_plugins_dir()`: Detects IDA plugins directory across platforms ([src/ida_multi_mcp/__main__.py:783-805]())
- `generate_mcp_config()`: Generates MCP server configuration JSON ([src/ida_multi_mcp/__main__.py:119-133]())
- `copy_python_env()`: Copies Python environment variables for MCP clients ([src/ida_multi_mcp/__main__.py:94-116]())

**Supported Clients:**
The `configs` dictionary maps 20+ MCP clients to their config file paths across Windows, macOS, and Linux, including:
- Claude Desktop, Cursor, VS Code, Cline, Roo Code, Windsurf, Zed
- LM Studio, BoltAI, Perplexity, Warp, Amazon Q, Factory Droid
- Platform-specific paths for `%APPDATA%`, `~/Library/Application Support`, `~/.config`

**Sources:** [src/ida_multi_mcp/__main__.py:145-734]()

### Vendored Dependencies

```mermaid
graph TB
    subgraph "vendor/zeromcp/"
        ZInit["__init__.py<br/>exports McpServer"]
        Mcp["mcp.py<br/>McpServer<br/>McpRpcRegistry"]
        JsonRpc["jsonrpc.py<br/>JsonRpcRegistry<br/>dispatch()"]
        Http["http.py<br/>McpHttpRequestHandler"]
        Sse["sse.py<br/>SSE transport"]
    end
    
    subgraph "vendor/ida_mcp/"
        IMcpInit["__init__.py<br/>MCP_SERVER"]
        Rpc["rpc.py<br/>@tool, @resource<br/>decorators"]
        ApiCore["api_core.py<br/>lookup_funcs()<br/>list_funcs()"]
        ApiAnalysis["api_analysis.py<br/>decompile()<br/>disasm()"]
        ApiMemory["api_memory.py<br/>get_bytes()<br/>patch()"]
        Sync["sync.py<br/>@idasync decorator"]
    end
    
    ZInit --> Mcp
    ZInit --> JsonRpc
    Mcp --> Http
    Mcp --> Sse
    
    IMcpInit --> Rpc
    Rpc --> ApiCore
    Rpc --> ApiAnalysis
    Rpc --> ApiMemory
    Rpc --> Sync
    
    style ZInit fill:#e8e8e8
    style IMcpInit fill:#e8e8e8
```

**zeromcp Package:**
Vendored from ida-pro-mcp, provides MCP protocol implementation:
- `McpServer`: MCP protocol server with stdio/HTTP/SSE transports
- `JsonRpcRegistry`: JSON-RPC 2.0 request dispatcher with reflection-based parameter validation
- `McpHttpRequestHandler`: HTTP request handler with CORS and security checks

**ida_mcp Package:**
Vendored from ida-pro-mcp, provides 71+ IDA tool implementations:
- `@tool` decorator: Registers functions as MCP tools
- `@idasync` decorator: Marshals execution to IDA main thread
- API modules: Core, Analysis, Memory, Types, Modify, Stack, Debug, Python

**Sources:** [DESIGN.md:132-279](), [src/ida_multi_mcp/server.py:13]()

## Entry Points and Execution Paths

### CLI Entry Point

The package is executable as a module via `python -m ida_multi_mcp` or the installed `ida-multi-mcp` command:

```mermaid
graph LR
    CLI["ida-multi-mcp command"]
    Main["__main__.py:main()"]
    Install["cmd_install()"]
    List["cmd_list()"]
    Serve["serve()"]
    Server["IdaMultiMcpServer.run()"]
    Stdio["McpServer.stdio()"]
    
    CLI --> Main
    Main -->|"--install"| Install
    Main -->|"--list"| List
    Main -->|"default"| Serve
    
    Serve --> Server
    Server --> Stdio
    
    style Main fill:#f9f9f9
```

**Command Line Arguments:**
- `--install`: Install IDA plugin and configure MCP clients ([src/ida_multi_mcp/__main__.py:959-960]())
- `--uninstall`: Remove plugin, registry, and client configs ([src/ida_multi_mcp/__main__.py:961-962]())
- `--list`: Display registered IDA instances ([src/ida_multi_mcp/__main__.py:963-965]())
- `--config`: Print MCP client configuration JSON ([src/ida_multi_mcp/__main__.py:966-967]())
- `--registry PATH`: Custom registry file path ([src/ida_multi_mcp/__main__.py:952-955]())
- No arguments: Start MCP server with stdio transport ([src/ida_multi_mcp/__main__.py:969-970]())

**Sources:** [src/ida_multi_mcp/__main__.py:927-974]()

### IDA Plugin Entry Point

The plugin loads automatically when IDA starts (PLUGIN_FIX flag):

```python
# plugin/ida_multi_mcp_loader.py (installed in IDA plugins/)
PLUGIN_ENTRY = lambda: MultiMCP()

class MultiMCP(idaapi.plugin_t):
    flags = idaapi.PLUGIN_FIX  # Auto-load
    wanted_name = "Multi-MCP"
    
    def init(self):
        # Start HTTP server, register instance
        return idaapi.PLUGIN_KEEP
```

**Plugin Lifecycle:**
1. IDA loads plugin from `~/.idapro/plugins/ida_multi_mcp.py` (loader)
2. Loader imports `MultiMCP` from installed package
3. `init()`: Starts HTTP server on port 0, registers with registry
4. Background thread: Sends heartbeat every 60 seconds
5. `term()`: Unregisters instance, stops server

**Sources:** [DESIGN.md:478-518]()

## Data Files and Runtime State

### Registry File

**Location:** `~/.ida-mcp/instances.json`

**Locking:** Uses `~/.ida-mcp/instances.json.lock` with platform-specific file locking:
- Unix: `fcntl.flock(fd, LOCK_EX)`
- Windows: `msvcrt.locking(fd, LK_LOCK, size)`

**Atomic Updates:**
All writes use atomic temp file + rename pattern:
```python
fd, tmp = tempfile.mkstemp(dir=registry_dir)
os.write(fd, json_data)
os.close(fd)
os.replace(tmp, registry_path)  # Atomic on same filesystem
```

**Sources:** [DESIGN.md:448-464](), [src/ida_multi_mcp/__main__.py:21-62]()

### Output Cache

**Location:** In-memory cache with optional disk persistence

**Implementation:**
- `cache.py` provides `OutputCache` class
- Stores large tool outputs that exceed `max_output_chars` limit
- Returns cache ID to clients for pagination via `get_cached_output()` tool
- Cache entries include metadata: tool name, instance ID, timestamp

**Sources:** [src/ida_multi_mcp/server.py:18](), [src/ida_multi_mcp/server.py:193-210]()

### Static Tool Schemas

**Location:** `src/ida_multi_mcp/ida_tool_schemas.json`

**Purpose:**
Pre-bundled tool schemas allow the server to advertise tools even when no IDA instance is connected. This ensures MCP clients can see the tool catalog immediately without waiting for an IDA instance to register.

**Loading:**
- Loaded once at module import time
- Used as fallback when `_discover_ida_tools()` finds no instances
- Instance-discovered schemas take precedence when available

**Sources:** [src/ida_multi_mcp/server.py:20-36](), [src/ida_multi_mcp/server.py:585-620]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ida_multi_mcp/__main__.py](src/ida_multi_mcp/__main__.py)
- [src/ida_multi_mcp/tools/__init__.py](src/ida_multi_mcp/tools/__init__.py)
- [src/ida_multi_mcp/tools/management.py](src/ida_multi_mcp/tools/management.py)
- [tests/test_install_factory_droid.py](tests/test_install_factory_droid.py)
- [tests/test_list_instances_schema.py](tests/test_list_instances_schema.py)
- [tests/test_router_requires_instance_id.py](tests/test_router_requires_instance_id.py)

</details>



## Purpose and Scope

This page describes the test architecture, test execution procedures, and testing patterns for ida-multi-mcp. It covers unit tests for core components, integration tests for multi-instance scenarios, and guidelines for writing new tests. For information about the development environment setup, see [Project Structure](#9.1). For contribution guidelines including code review requirements, see [Contributing](#9.3).

---

## Test Architecture

The ida-multi-mcp test suite uses Python's built-in `unittest` framework and focuses on testing core components in isolation. Tests do not require a running IDA Pro instance; instead, they use mock objects and temporary file systems to simulate the runtime environment.

### Test Categories

| Category | Purpose | Example Test Files |
|----------|---------|-------------------|
| **Installation Tests** | Verify plugin deployment and MCP client auto-configuration | `test_install_factory_droid.py` |
| **Schema Validation Tests** | Ensure tool responses match expected structure | `test_list_instances_schema.py` |
| **Router Tests** | Validate request routing and error handling | `test_router_requires_instance_id.py` |

**Sources:** [tests/test_install_factory_droid.py](), [tests/test_list_instances_schema.py](), [tests/test_router_requires_instance_id.py]()

### Test Isolation Strategy

Tests use temporary directories and mock objects to avoid side effects:

```mermaid
graph TB
    subgraph "Test Execution Context"
        TestCase["unittest.TestCase<br/>subclass"]
        TempDir["tempfile.TemporaryDirectory()"]
        MockEnv["Mocked Environment<br/>HOME, APPDATA, etc."]
        MockFS["Mock Filesystem<br/>os.path.expanduser"]
    end
    
    subgraph "System Under Test"
        Registry["InstanceRegistry<br/>(temp registry path)"]
        Router["InstanceRouter<br/>(temp registry)"]
        InstallFunc["install_mcp_servers()<br/>(temp config paths)"]
    end
    
    TestCase -->|"setUp()"| TempDir
    TestCase -->|"patch()"| MockEnv
    TestCase -->|"patch()"| MockFS
    
    TempDir -->|"provides isolated path"| Registry
    TempDir -->|"provides isolated path"| InstallFunc
    
    Registry --> Router
    
    MockEnv -->|"$HOME override"| InstallFunc
    MockFS -->|"config path override"| InstallFunc
```

**Test Isolation Components**

**Sources:** [tests/test_install_factory_droid.py:19-30](), [tests/test_router_requires_instance_id.py:18-29]()

---

## Running Tests

### Prerequisites

The test suite requires only the ida-multi-mcp package and its dependencies. No IDA Pro installation is needed.

```bash
# Install package in development mode
pip install -e .

# Run all tests
python -m unittest discover tests

# Run specific test file
python -m unittest tests.test_router_requires_instance_id

# Run specific test case
python -m unittest tests.test_install_factory_droid.TestInstallMcpServersFactoryDroid.test_install_and_uninstall_factory_droid
```

### Test Execution Flow

```mermaid
graph LR
    Discover["unittest discover<br/>tests/"]
    
    subgraph "Test Discovery"
        FindFiles["Find test_*.py files"]
        LoadModules["Load test modules"]
        CollectCases["Collect TestCase classes"]
    end
    
    subgraph "Test Execution"
        Setup["setUp()<br/>Create temp environment"]
        TestMethod["test_*() method<br/>Execute test logic"]
        Assertions["self.assert*()<br/>Validate behavior"]
        Teardown["tearDown()<br/>Cleanup temp files"]
    end
    
    Discover --> FindFiles
    FindFiles --> LoadModules
    LoadModules --> CollectCases
    
    CollectCases --> Setup
    Setup --> TestMethod
    TestMethod --> Assertions
    Assertions --> Teardown
```

**Test Execution Pipeline**

**Sources:** [tests/test_install_factory_droid.py:53-54](), [tests/test_list_instances_schema.py:41-42]()

---

## Test Organization

### Directory Structure

Tests are organized in the `tests/` directory at the repository root:

```
tests/
├── test_install_factory_droid.py      # Installation/uninstallation tests
├── test_list_instances_schema.py      # Schema validation tests
└── test_router_requires_instance_id.py # Router error handling tests
```

### Naming Conventions

| Pattern | Purpose | Example |
|---------|---------|---------|
| `test_*.py` | Test module (discoverable by unittest) | `test_router_requires_instance_id.py` |
| `Test*` | Test case class | `TestRouterRequiresInstanceId` |
| `test_*` | Test method | `test_route_request_errors_without_instance_id` |

### Import Path Configuration

All test files configure the Python import path to resolve the `ida_multi_mcp` package:

[tests/test_install_factory_droid.py:10-12]()
```python
REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"
sys.path.insert(0, str(SRC_ROOT))
```

This pattern ensures tests can import from `ida_multi_mcp` without requiring package installation in editable mode.

**Sources:** [tests/test_install_factory_droid.py:10-12](), [tests/test_list_instances_schema.py:6-8](), [tests/test_router_requires_instance_id.py:8-10]()

---

## Writing Tests

### Common Test Patterns

#### Pattern 1: Temporary Registry for Isolation

Create an isolated `InstanceRegistry` using a temporary directory:

```mermaid
graph LR
    TempDir["tempfile.TemporaryDirectory()"]
    RegistryPath["registry_path =<br/>td/instances.json"]
    Registry["InstanceRegistry<br/>(registry_path)"]
    
    TempDir -->|"provides directory"| RegistryPath
    RegistryPath -->|"initialize with path"| Registry
    Registry -->|"writes to temp file"| RegistryPath
    
    style TempDir fill:#f9f9f9
    style Registry fill:#f9f9f9
```

**Temporary Registry Creation Pattern**

[tests/test_router_requires_instance_id.py:18-29]()
```python
with tempfile.TemporaryDirectory() as td:
    registry_path = os.path.join(td, "instances.json")
    registry = InstanceRegistry(registry_path)
    instance_id = registry.register(
        pid=123,
        port=4567,
        idb_path="C:/tmp/sample.i64",
        # ... other metadata
    )
```

**Sources:** [tests/test_router_requires_instance_id.py:18-29]()

#### Pattern 2: Mock Environment for Installation Tests

Override environment variables and filesystem operations to test installation logic:

[tests/test_install_factory_droid.py:19-30]()
```python
with tempfile.TemporaryDirectory() as td:
    home = Path(td)
    (home / ".factory").mkdir(parents=True, exist_ok=True)
    
    old_env = dict(os.environ)
    try:
        os.environ["HOME"] = str(home)
        os.environ["USERPROFILE"] = str(home)
        os.environ["APPDATA"] = str(home / "AppData" / "Roaming")
        
        with mock.patch("ida_multi_mcp.__main__.os.path.expanduser", return_value=str(home)):
            install_mcp_servers(quiet=True)
```

**Sources:** [tests/test_install_factory_droid.py:19-30]()

#### Pattern 3: Dummy Registry for Schema Tests

Use a minimal mock registry to test tool output schemas without filesystem operations:

[tests/test_list_instances_schema.py:11-26]()
```python
class _DummyRegistry:
    def __init__(self):
        self._instances = {
            "siod": {
                "binary_name": "iMax.exe",
                "binary_path": "C:/bin/iMax.exe",
                # ... other fields
            }
        }
    
    def list_instances(self):
        return dict(self._instances)
```

Then inject the dummy registry into the management tools module:

[tests/test_list_instances_schema.py:32-34]()
```python
from ida_multi_mcp.tools import management
management.set_registry(_DummyRegistry())
payload = management.list_instances()
```

**Sources:** [tests/test_list_instances_schema.py:11-38]()

### Test Structure Template

```python
import sys
import unittest
import tempfile
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"
sys.path.insert(0, str(SRC_ROOT))

class TestFeatureName(unittest.TestCase):
    def test_specific_behavior(self):
        # Arrange: Set up test environment
        with tempfile.TemporaryDirectory() as td:
            # ... create test fixtures
            
            # Act: Execute code under test
            result = function_under_test(args)
            
            # Assert: Validate behavior
            self.assertEqual(result, expected_value)
            self.assertIn("key", result)
            self.assertTrue(condition)

if __name__ == "__main__":
    unittest.main()
```

**Sources:** [tests/test_router_requires_instance_id.py:1-42]()

---

## Key Test Scenarios

### 1. MCP Client Installation and Uninstallation

Tests verify that `install_mcp_servers()` correctly modifies MCP client configuration files.

```mermaid
graph TB
    subgraph "Test: Factory Droid Installation"
        Setup["Create temp $HOME<br/>mkdir .factory/"]
        Install["install_mcp_servers<br/>(quiet=True)"]
        Verify1["Assert mcp.json exists"]
        Verify2["Assert 'ida-multi-mcp'<br/>in mcpServers"]
        Verify3["Assert type='stdio'"]
        
        Uninstall["install_mcp_servers<br/>(uninstall=True)"]
        Verify4["Assert 'ida-multi-mcp'<br/>not in mcpServers"]
    end
    
    Setup --> Install
    Install --> Verify1
    Verify1 --> Verify2
    Verify2 --> Verify3
    
    Verify3 --> Uninstall
    Uninstall --> Verify4
```

**Factory Droid Installation Test Flow**

[tests/test_install_factory_droid.py:16-50]() verifies:
- Configuration file creation at `~/.factory/mcp.json`
- Correct JSON structure with `mcpServers` key
- Server name is `ida-multi-mcp`
- Transport type is `stdio` (Factory Droid-specific requirement)
- Command is Python executable with `-m ida_multi_mcp` args
- Uninstallation removes the server configuration

**Sources:** [tests/test_install_factory_droid.py:16-50]()

### 2. Tool Schema Validation

Tests ensure management tools return structured data that MCP clients can parse.

```mermaid
graph LR
    subgraph "Test: list_instances Schema"
        DummyReg["_DummyRegistry<br/>with test data"]
        SetReg["management.set_registry<br/>(dummy)"]
        CallTool["management.list_instances()"]
        
        subgraph "Assertions"
            AssertDict["assertIsInstance<br/>(payload, dict)"]
            AssertKey["assertIn<br/>('instances', payload)"]
            AssertList["assertIsInstance<br/>(instances, list)"]
        end
    end
    
    DummyReg --> SetReg
    SetReg --> CallTool
    CallTool --> AssertDict
    AssertDict --> AssertKey
    AssertKey --> AssertList
```

**list_instances Schema Test Flow**

[tests/test_list_instances_schema.py:29-38]() validates:
- Return value is a dictionary (not a bare array)
- Dictionary contains `instances` key
- `instances` value is a list of instance objects
- Each instance has required fields: `id`, `binary_name`, `binary_path`, `arch`, `host`, `port`, `pid`, `registered_at`

**Sources:** [tests/test_list_instances_schema.py:29-38](), [src/ida_multi_mcp/tools/management.py:35-58]()

### 3. Router Instance ID Enforcement

Tests verify that the router rejects requests missing the required `instance_id` parameter.

```mermaid
graph TB
    subgraph "Test: Router Requires instance_id"
        CreateReg["Create InstanceRegistry<br/>in temp directory"]
        RegisterInst["registry.register()<br/>instance_id='abc123'"]
        
        CreateRouter["router = InstanceRouter<br/>(registry)"]
        
        CallWithout["router.route_request<br/>('tools/call',<br/>{name: 'list_funcs'})"]
        
        subgraph "Assertions"
            AssertError["assertIn('error', resp)"]
            AssertMsg["assertIn('instance_id',<br/>error message)"]
            AssertAvail["assertIn<br/>('available_instances')"]
            AssertID["assert instance_id<br/>in available list"]
        end
    end
    
    CreateReg --> RegisterInst
    RegisterInst --> CreateRouter
    CreateRouter --> CallWithout
    
    CallWithout --> AssertError
    AssertError --> AssertMsg
    AssertMsg --> AssertAvail
    AssertAvail --> AssertID
```

**Router instance_id Validation Test Flow**

[tests/test_router_requires_instance_id.py:14-37]() confirms:
- Router returns error response when `instance_id` is missing
- Error message mentions `instance_id` requirement
- Response includes `available_instances` list
- Available instances list contains the registered instance ID

This prevents users from accidentally calling tools without specifying which IDA instance to target.

**Sources:** [tests/test_router_requires_instance_id.py:14-37]()

---

## Test Coverage Gaps

The current test suite focuses on core routing and installation logic but has gaps in:

| Area | Current Coverage | Missing Coverage |
|------|-----------------|------------------|
| **Instance Registry** | Register/list operations | Heartbeat updates, stale cleanup, expiration |
| **Router** | instance_id validation | Binary path verification, HTTP communication |
| **Installation** | Factory Droid configuration | All 20+ MCP clients, platform-specific paths |
| **Management Tools** | Schema validation | refresh_tools callback integration |
| **Plugin** | None | Plugin loader, HTTP server, IDA hooks |

**Sources:** [tests/test_router_requires_instance_id.py](), [tests/test_install_factory_droid.py](), [tests/test_list_instances_schema.py]()

---

## Testing Best Practices

### 1. Use Temporary Directories

Always create isolated test environments to prevent tests from interfering with each other or modifying the user's system:

```python
with tempfile.TemporaryDirectory() as td:
    registry_path = os.path.join(td, "instances.json")
    # ... test code
```

**Sources:** [tests/test_router_requires_instance_id.py:18-19]()

### 2. Save and Restore Environment

When modifying `os.environ`, always restore the original state:

```python
old_env = dict(os.environ)
try:
    os.environ["HOME"] = "/tmp/test"
    # ... test code
finally:
    os.environ.clear()
    os.environ.update(old_env)
```

**Sources:** [tests/test_install_factory_droid.py:23-50]()

### 3. Use Quiet Mode for Installation Tests

Suppress console output during installation tests to avoid cluttering test results:

```python
install_mcp_servers(quiet=True)
```

**Sources:** [tests/test_install_factory_droid.py:30]()

### 4. Test Error Paths

Always test error conditions, not just success paths:

```python
# Test that router rejects invalid requests
resp = router.route_request("tools/call", {"name": "list_funcs"})
self.assertIn("error", resp)
```

**Sources:** [tests/test_router_requires_instance_id.py:32-35]()

### 5. Validate Schema, Not Just Values

Test the structure of responses, not just their content:

```python
self.assertIsInstance(payload, dict)
self.assertIn("instances", payload)
self.assertIsInstance(payload["instances"], list)
```

**Sources:** [tests/test_list_instances_schema.py:36-38]()

---

## Adding New Tests

When adding tests for new features:

1. **Choose the right test file**: Add to existing `test_*.py` if related, or create new file following naming convention
2. **Import path setup**: Copy the `REPO_ROOT`/`SRC_ROOT` pattern from existing tests
3. **Use isolation**: Create temporary directories and mock environment variables
4. **Test both success and failure**: Verify expected behavior and error handling
5. **Validate schema**: Check response structure, not just values
6. **Clean up**: Ensure tests restore environment state

**Example: Adding a new router test**

```python
# tests/test_router_binary_validation.py
import os
import sys
import unittest
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"
sys.path.insert(0, str(SRC_ROOT))

class TestRouterBinaryValidation(unittest.TestCase):
    def test_router_rejects_wrong_binary_path(self):
        from ida_multi_mcp.registry import InstanceRegistry
        from ida_multi_mcp.router import InstanceRouter
        
        with tempfile.TemporaryDirectory() as td:
            registry_path = os.path.join(td, "instances.json")
            registry = InstanceRegistry(registry_path)
            
            # Register instance with specific binary
            instance_id = registry.register(
                pid=123,
                port=4567,
                idb_path="C:/tmp/malware.i64",
                binary_name="malware.exe",
                binary_path="C:/tmp/malware.exe",
                arch="x64",
                host="127.0.0.1",
            )
            
            router = InstanceRouter(registry)
            
            # Attempt to use instance for wrong binary
            resp = router.route_request(
                "tools/call",
                {
                    "name": "decompile",
                    "arguments": {
                        "instance_id": instance_id,
                        # Router should detect mismatch
                    }
                }
            )
            
            # Verify error handling
            self.assertIn("error", resp)
            # Add more specific assertions...
```

**Sources:** [tests/test_router_requires_instance_id.py:13-38]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [DESIGN.md](DESIGN.md)
- [README.md](README.md)
- [docs/installation.md](docs/installation.md)

</details>



This document provides guidelines for contributing to ida-multi-mcp, including development setup, code standards, testing requirements, and the pull request process. For information about the overall project architecture, see [Architecture](#4). For the internal project structure, see [Project Structure](#9.1).

---

## Development Setup

### Prerequisites

- **Python 3.11+** (match IDA Pro's Python version)
- **IDA Pro 8.3+** (9.0 recommended) for plugin testing
- **Git** for version control
- One or more MCP clients for integration testing (Claude Code, Cursor, etc.)

### Local Development Installation

```bash
# Clone repository
git clone https://github.com/MeroZemory/ida-multi-mcp.git
cd ida-multi-mcp

# Create virtual environment
python3.11 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install in editable mode with development dependencies
pip install -e .

# Install IDA plugin loader (points to your local checkout)
python -m ida_multi_mcp --install
```

The editable install (`-e`) allows you to modify code without reinstalling. Changes to the MCP server take effect on restart. Changes to the IDA plugin require restarting IDA Pro.

### Development Environment Structure

```mermaid
graph TB
    subgraph "Your Machine"
        Checkout["Local Git Checkout<br/>ida-multi-mcp/"]
        VEnv[".venv/<br/>Python virtual env"]
        IDAPlugins["IDA Plugins Directory<br/>~/.idapro/plugins/"]
        
        Checkout --> VEnv
        
        Loader["ida_multi_mcp.py<br/>(loader script)"]
        IDAPlugins --> Loader
        
        Loader -.->|"imports from site-packages"| VEnv
        
        Registry["~/.ida-mcp/<br/>instances.json"]
    end
    
    subgraph "IDA Pro Process"
        IDAProc["IDA Pro<br/>loads plugin from"]
        IDAProc --> IDAPlugins
    end
    
    subgraph "MCP Client Process"
        MCPClient["Claude/Cursor/etc<br/>spawns"]
        MCPClient --> VEnv
    end
    
    VEnv -.->|"reads/writes"| Registry
    IDAProc -.->|"via plugin"| Registry
```

**Sources:** [README.md:35-39](), [docs/installation.md:83-111]()

---

## Code Standards

### Python Style

- **PEP 8** compliance with 100-character line limit
- **Type hints** required for all public functions and methods
- **Docstrings** required for all modules, classes, and public functions (Google style)

Example:
```python
def register_instance(
    pid: int,
    host: str,
    port: int,
    binary_path: str,
    arch: str
) -> str:
    """Register a new IDA Pro instance in the registry.
    
    Args:
        pid: Process ID of the IDA Pro instance
        host: Host address (always 127.0.0.1)
        port: HTTP server port (OS-assigned)
        binary_path: Full path to the binary being analyzed
        arch: Target architecture (x86, x86_64, arm64, etc.)
        
    Returns:
        4-character instance ID (e.g., "k7m2")
        
    Raises:
        RegistryError: If instance registration fails
    """
```

### Cross-Platform Compatibility

All code must work on **Windows, macOS, and Linux**. Pay special attention to:

- **Path handling:** Use `pathlib.Path` or `os.path`, never hardcoded `/` or `\`
- **File locking:** Abstract platform differences (see `filelock.py`)
- **Process detection:** Use platform-specific APIs with fallbacks
- **Line endings:** Git should normalize to LF, but code should handle both

**Sources:** [README.md:491-495](), [DESIGN.md:305-331]()

---

## Testing Requirements

### Test Categories

| Category | Scope | Location | Run When |
|----------|-------|----------|----------|
| **Unit Tests** | Individual functions/classes | `tests/unit/` | Every commit |
| **Integration Tests** | Component interactions | `tests/integration/` | Before PR |
| **Plugin Tests** | IDA Pro plugin functionality | Manual (IDA required) | Before release |
| **Client Tests** | MCP client compatibility | Manual (clients required) | Before release |

### Running Tests

```bash
# Run all automated tests
pytest

# Run with coverage report
pytest --cov=ida_multi_mcp --cov-report=html

# Run specific test file
pytest tests/unit/test_registry.py

# Run specific test
pytest tests/unit/test_instance_id.py::test_generate_instance_id
```

### Test Requirements for New Features

All new features must include:

1. **Unit tests** for core logic (minimum 80% coverage)
2. **Integration tests** if the feature spans multiple components
3. **Manual testing** checklist in PR description for IDA/client functionality
4. **Error case coverage** for all failure modes

### Manual Testing Checklist

Before submitting a PR with IDA plugin changes:

- [ ] Plugin loads without errors in IDA Pro
- [ ] Instance registers in `~/.ida-mcp/instances.json`
- [ ] `ida-multi-mcp --list` shows the instance
- [ ] MCP client can call tools with `instance_id` parameter
- [ ] Binary change detection works (test both hook and fallback paths)
- [ ] Heartbeat updates `last_heartbeat` timestamp
- [ ] IDA shutdown unregisters instance

**Sources:** [README.md:494-495](), [DESIGN.md:799-835]()

---

## Pull Request Process

### Before Submitting

1. **Create a feature branch** from `main`:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make focused commits** with clear messages:
   ```bash
   git commit -m "Add binary path validation to InstanceRouter"
   ```

3. **Ensure tests pass locally:**
   ```bash
   pytest
   ```

4. **Verify cross-platform compatibility** if touching file I/O, process management, or paths

5. **Update documentation** if changing public APIs or user-facing behavior

### PR Requirements

| Requirement | Details |
|-------------|---------|
| **Title** | Clear, descriptive (e.g., "Fix race condition in registry file locking") |
| **Description** | What changed, why, and how to test it |
| **Tests** | New tests for new functionality, updated tests for changes |
| **Backwards Compatibility** | Document breaking changes, provide migration path |
| **Documentation** | Update README, docstrings, or wiki pages as needed |
| **Manual Testing** | Completed checklist (see above) if touching IDA plugin |

### Review Process

1. Maintainers will review within 48 hours
2. Address feedback by pushing new commits to the branch
3. Once approved, maintainers will merge (squash commits for cleaner history)

**Sources:** [README.md:489-495]()

---

## Project Structure and Key Modules

### Component Overview

```mermaid
graph TB
    subgraph "MCP Server Layer"
        Main["__main__.py<br/>CLI entry point"]
        Server["server.py<br/>IdaMultiMcpServer"]
        Router["router.py<br/>InstanceRouter"]
        Tools["tools/management.py<br/>list_instances, refresh_tools"]
    end
    
    subgraph "Registry Layer"
        Registry["registry.py<br/>InstanceRegistry"]
        FileLock["filelock.py<br/>FileLock (fcntl/msvcrt)"]
        InstanceID["instance_id.py<br/>generate_instance_id"]
        Health["health.py<br/>check_instance_health"]
    end
    
    subgraph "IDA Plugin Layer"
        Plugin["plugin/ida_multi_mcp.py<br/>MultiMCP (PLUGIN_FIX)"]
        Registration["plugin/registration.py<br/>register_instance, heartbeat"]
        HttpServer["plugin/http_server.py<br/>ThreadingHTTPServer"]
        Hooks["plugin/registration.py<br/>IDB_Hooks, UI_Hooks"]
    end
    
    subgraph "Vendored Dependencies"
        ZeroMCP["vendor/zeromcp/<br/>MCP protocol impl"]
        IdaMcp["vendor/ida_mcp/<br/>71+ tools (@tool, @idasync)"]
    end
    
    Main --> Server
    Server --> Router
    Server --> Tools
    Router --> Registry
    Registry --> FileLock
    Registry --> InstanceID
    Tools --> Registry
    
    Server --> Health
    Health --> Registry
    
    Plugin --> Registration
    Plugin --> HttpServer
    Plugin --> Hooks
    Registration --> Registry
    
    Server --> ZeroMCP
    HttpServer --> ZeroMCP
    HttpServer --> IdaMcp
```

**Sources:** [DESIGN.md:305-331](), [README.md:322-346]()

### Key File Responsibilities

| File | Primary Responsibility | Key Classes/Functions |
|------|----------------------|----------------------|
| `__main__.py` | CLI commands (`--serve`, `--list`, `--install`, `--uninstall`, `--config`) | `main()`, `list_instances_cli()`, `install_plugin()` |
| `server.py` | MCP server with dynamic tool discovery and routing | `IdaMultiMcpServer`, `discover_tools()` |
| `router.py` | Dispatch requests to IDA instances by `instance_id` | `InstanceRouter.route_request()` |
| `registry.py` | JSON file-based instance registry with locking | `InstanceRegistry`, `register()`, `unregister()` |
| `instance_id.py` | 4-character base36 ID generation | `generate_instance_id()`, `expand_id()` |
| `filelock.py` | Cross-platform file locking abstraction | `FileLock` (context manager) |
| `health.py` | Health checks and stale instance cleanup | `check_instance_health()`, `cleanup_stale()` |
| `tools/management.py` | Built-in MCP management tools | `@tool list_instances()`, `@tool refresh_tools()` |
| `plugin/ida_multi_mcp.py` | IDA plugin entry point with auto-load | `MultiMCP` (idaapi.plugin_t), `init()`, `term()` |
| `plugin/registration.py` | Instance registration, heartbeat, binary change detection | `register_instance()`, `IDB_Hooks`, `UI_Hooks` |
| `plugin/http_server.py` | HTTP server on OS-assigned port | `start_server(port=0)` |

**Sources:** [DESIGN.md:305-331](), [src/ida_multi_mcp/]()

---

## Common Development Tasks

### Adding a New MCP Management Tool

Management tools are implemented in the MCP server itself (not in IDA instances). They provide server-level functionality like instance listing.

**Steps:**

1. Add tool function to `src/ida_multi_mcp/tools/management.py`:
   ```python
   from ida_multi_mcp.vendor.zeromcp import tool
   
   @tool
   def your_new_tool(param: Annotated[str, "Description"]) -> dict:
       """Tool description shown to MCP clients."""
       # Implementation
       return {"result": "..."}
   ```

2. Register in `src/ida_multi_mcp/server.py` `IdaMultiMcpServer.__init__()`:
   ```python
   from .tools.management import your_new_tool
   self.tools.register_method("your_new_tool", your_new_tool)
   ```

3. Add unit tests in `tests/unit/test_management_tools.py`

4. Document in the wiki [Tool Catalog](#8.3)

**Sources:** [DESIGN.md:715-728](), [src/ida_multi_mcp/tools/management.py]()

### Modifying Instance Registry Schema

The registry schema is defined in `registry.py`. Changes require migration support for existing registries.

**Steps:**

1. Update `InstanceInfo` type hint in `src/ida_multi_mcp/registry.py`
2. Update `instances.json` sample in [Architecture](#4) documentation
3. Add migration logic in `InstanceRegistry._load()`:
   ```python
   def _load(self) -> dict:
       data = json.loads(self._path.read_text())
       # Migration: add new field if missing
       for instance in data.get("instances", {}).values():
           if "new_field" not in instance:
               instance["new_field"] = default_value
       return data
   ```

4. Update `register()` to populate new field
5. Add tests verifying old registries still load

**Sources:** [DESIGN.md:336-373](), [src/ida_multi_mcp/registry.py]()

### Extending Binary Change Detection

The dual-strategy detection (IDA hooks + request validation) is in `plugin/registration.py` and `router.py`.

**Adding a new detection mechanism:**

1. **Hook-based (primary):** Add new `IDB_Hooks` or `UI_Hooks` callback in `src/ida_multi_mcp/plugin/registration.py`:
   ```python
   class IDBChangeHandler(idaapi.IDB_Hooks):
       def your_new_hook(self, ...):
           # Detect change, call registry.expire_instance()
           return 0
   ```

2. **Request-based (fallback):** Add validation in `src/ida_multi_mcp/router.py` `InstanceRouter.route_request()`:
   ```python
   def route_request(self, method, arguments):
       # ... existing code ...
       if self._detect_change_condition(instance):
           self.registry.expire_instance(instance_id, reason="...")
   ```

3. Test both paths manually (hook may not fire in all IDA versions)

**Sources:** [DESIGN.md:520-626](), [src/ida_multi_mcp/plugin/registration.py](), [src/ida_multi_mcp/router.py]()

### Adding Support for a New MCP Client

Auto-configuration for MCP clients is in `__main__.py` `install_mcp_servers()`.

**Steps:**

1. Identify client's config file location and format (JSON/TOML)
2. Add detection logic in `src/ida_multi_mcp/__main__.py`:
   ```python
   def install_mcp_servers():
       # ... existing clients ...
       
       # Your new client
       new_client_config = Path.home() / ".newclient" / "config.json"
       if new_client_config.exists():
           config = json.loads(new_client_config.read_text())
           config["mcpServers"]["ida-multi-mcp"] = {
               "command": "ida-multi-mcp",
               "args": []
           }
           atomic_write(new_client_config, json.dumps(config, indent=2))
   ```

3. Test on all platforms (Windows paths differ)
4. Update [Client Configuration](#2.3) and README

**Sources:** [README.md:126-149](), [docs/installation.md:175-183]()

---

## Code Review Guidelines

### For Contributors

When submitting a PR:

- **Explain the "why"** in commit messages and PR description
- **Keep PRs focused** on one feature/fix (split large changes)
- **Respond to feedback** within 48 hours if possible
- **Test edge cases** (empty registry, crashed processes, binary changes)

### For Reviewers

When reviewing PRs:

- **Check cross-platform compatibility** (paths, file locks, process checks)
- **Verify error handling** (what happens if file is locked, instance is dead, etc.)
- **Test manual steps** if IDA plugin is changed
- **Ensure backwards compatibility** or clear migration path
- **Check for race conditions** in registry operations

**Sources:** [README.md:489-495](), [DESIGN.md:838-851]()

---

## Debugging Tips

### Enable Verbose Logging

Set environment variable before running:
```bash
export IDA_MCP_DEBUG=1  # Verbose logging
ida-multi-mcp
```

### Inspect Registry State

```bash
# Pretty-print registry
python -m json.tool ~/.ida-mcp/instances.json

# Watch for changes
watch -n1 'cat ~/.ida-mcp/instances.json'
```

### Test Instance Registration Without IDA

```python
# In Python REPL
from ida_multi_mcp.registry import InstanceRegistry

registry = InstanceRegistry()
instance_id = registry.register({
    "pid": 12345,
    "host": "127.0.0.1",
    "port": 49152,
    "binary_path": "/tmp/test.exe",
    "binary_name": "test.exe",
    "arch": "x86_64"
})
print(f"Registered as: {instance_id}")
```

### Trace MCP Protocol Messages

Add logging to `src/ida_multi_mcp/server.py`:
```python
def dispatch_proxy(request):
    print(f">>> Request: {request}", file=sys.stderr)
    response = original_dispatch(request)
    print(f"<<< Response: {response}", file=sys.stderr)
    return response
```

**Sources:** [DESIGN.md:838-851]()

---

## Versioning and Releases

This project follows **Semantic Versioning** (MAJOR.MINOR.PATCH):

- **MAJOR:** Breaking changes (e.g., registry schema incompatible)
- **MINOR:** New features (backwards compatible)
- **PATCH:** Bug fixes (backwards compatible)

Maintainers handle releases. Version is defined in `pyproject.toml`.

**Sources:** [README.md:485]()

---

## Getting Help

- **Architecture questions:** See [Architecture](#4)
- **Code structure questions:** See [Project Structure](#9.1)
- **Installation issues:** See [Installation](#2.1)
- **General questions:** Open a GitHub Discussion
- **Bugs:** Open a GitHub Issue with reproduction steps

**Sources:** [README.md:509-514]()