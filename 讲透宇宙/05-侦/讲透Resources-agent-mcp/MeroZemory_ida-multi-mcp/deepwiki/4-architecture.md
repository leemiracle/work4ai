<!-- source: DeepWiki mcp.deepwiki.com · repo MeroZemory/ida-multi-mcp · page 4 Architecture · fetched 2026-11-16 -->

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

