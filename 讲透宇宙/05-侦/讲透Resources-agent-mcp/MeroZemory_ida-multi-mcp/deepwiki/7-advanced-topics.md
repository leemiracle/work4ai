<!-- source: DeepWiki mcp.deepwiki.com · repo MeroZemory/ida-multi-mcp · page 7 Advanced Topics · fetched 2026-11-16 -->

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

