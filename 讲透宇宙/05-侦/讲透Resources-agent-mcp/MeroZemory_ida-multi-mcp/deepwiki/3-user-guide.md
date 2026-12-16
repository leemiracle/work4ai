<!-- source: DeepWiki mcp.deepwiki.com · repo MeroZemory/ida-multi-mcp · page 3 User Guide · fetched 2026-11-16 -->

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

