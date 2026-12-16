<!-- source: DeepWiki mcp.deepwiki.com · repo MeroZemory/ida-multi-mcp · page 1 Home · fetched 2026-11-16 -->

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

