<!-- source: DeepWiki mcp.deepwiki.com · repo MeroZemory/ida-multi-mcp · page 5 Core Components · fetched 2026-11-16 -->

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

