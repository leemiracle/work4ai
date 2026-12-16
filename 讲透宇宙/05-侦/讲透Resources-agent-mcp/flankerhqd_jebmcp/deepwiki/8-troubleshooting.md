<!-- source: DeepWiki mcp.deepwiki.com · repo flankerhqd/jebmcp · page 8 Troubleshooting · fetched 2026-11-16 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jeb-mcp/src/jeb_mcp/MCP.py](jeb-mcp/src/jeb_mcp/MCP.py)
- [jeb-mcp/src/jeb_mcp/server.py](jeb-mcp/src/jeb_mcp/server.py)

</details>



This page provides diagnostic procedures and solutions for common issues encountered when running the jebmcp system. It covers the complete error lifecycle from the JEB Pro plugin through the FastMCP server to the client tools (RooCode, Cline, Cursor).

For specific issue categories, see:
- [Connection Issues](#8.1) - Problems connecting FastMCP server to JEB plugin
- [Plugin Loading Errors](#8.2) - Issues starting the MCP.py plugin in JEB Pro
- [API Call Failures](#8.3) - Errors during decompilation, analysis, or refactoring operations

For initial setup instructions, see [Quick Start](#1.1).

---

## System Health Verification

The jebmcp system consists of two cooperating servers that must both be operational. Use this diagnostic flowchart to identify which component is failing:

**Diagnostic Flowchart: System Health Check**

```mermaid
flowchart TD
    Start["Start Troubleshooting"]
    
    CheckJEB{"Is JEB Pro<br/>application running?"}
    CheckPlugin{"Can you see<br/>'[MCP] Server started'<br/>in JEB logger?"}
    CheckPort{"Is port 16161<br/>listening?"}
    CheckFastMCP{"Can FastMCP<br/>server start?"}
    CheckClient{"Can client<br/>connect via stdio?"}
    CheckAPI{"Do API calls<br/>return results?"}
    
    FixJEB["Solution: Start JEB Pro<br/>application"]
    FixPlugin["Solution: Run MCP.py<br/>script in JEB<br/>File->Scripts->MCP"]
    FixPort["Solution: Kill process<br/>using port 16161<br/>or restart JEB"]
    FixFastMCP["Solution: Check Python ≥3.11<br/>Install uv and fastmcp<br/>See Installation"]
    FixClient["Solution: Check mcp.json<br/>command and args<br/>See Configuration"]
    FixAPI["Solution: Check error<br/>message details<br/>See API Call Failures"]
    
    Success["System Operational"]
    
    Start --> CheckJEB
    CheckJEB -->|No| FixJEB
    CheckJEB -->|Yes| CheckPlugin
    
    CheckPlugin -->|No| FixPlugin
    CheckPlugin -->|Yes| CheckPort
    
    CheckPort -->|No| FixPort
    CheckPort -->|Yes| CheckFastMCP
    
    CheckFastMCP -->|No| FixFastMCP
    CheckFastMCP -->|Yes| CheckClient
    
    CheckClient -->|No| FixClient
    CheckClient -->|Yes| CheckAPI
    
    CheckAPI -->|No| FixAPI
    CheckAPI -->|Yes| Success
    
    FixJEB --> CheckJEB
    FixPlugin --> CheckPlugin
    FixPort --> CheckPort
    FixFastMCP --> CheckFastMCP
    FixClient --> CheckClient
    FixAPI --> CheckAPI
```

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:296-320](), [jeb-mcp/src/jeb_mcp/server.py:58-69]()

---

## Quick Diagnostic Commands

Run these commands in sequence to identify the failing component:

| Step | Command | Expected Output | If Failed |
|------|---------|-----------------|-----------|
| 1. Check JEB Plugin | Look in JEB logger window | `[MCP] Server started at http://127.0.0.1:16161` | See [Plugin Loading Errors](#8.2) |
| 2. Check Port Binding | `netstat -an \| grep 16161` (Linux/Mac)<br/>`netstat -an \| findstr 16161` (Windows) | `127.0.0.1:16161` listening | Port conflict - restart JEB or kill conflicting process |
| 3. Check FastMCP Server | Run `uv --directory jeb-mcp/src/jeb_mcp run server.py` | Server starts without errors | See [Configuration](#5) for dependencies |
| 4. Test Connection | Use `check_connection` tool from client | `Successfully connected to JEB Pro` | See [Connection Issues](#8.1) |

---

## Error Propagation Architecture

Understanding how errors flow through the system helps diagnose their origin:

**Error Flow: From JEB to Client**

```mermaid
sequenceDiagram
    participant Client as "AI Client<br/>(RooCode/Cline)"
    participant FastMCP as "FastMCP Server<br/>server.py"
    participant HTTP as "HTTP Connection<br/>localhost:16161"
    participant Plugin as "MCP.py Plugin<br/>JSONRPCRequestHandler"
    participant JEB as "JEB Core APIs"
    
    Note over Client,JEB: Error Scenario Examples
    
    rect rgb(240, 240, 240)
        Note over Client,JEB: Case 1: JEB Plugin Not Running
        Client->>FastMCP: MCP tool call
        FastMCP->>HTTP: POST /mcp
        HTTP--xFastMCP: Connection refused
        FastMCP-->>Client: "Failed to connect to JEB Pro!"<br/>+ keyboard shortcut hint
    end
    
    rect rgb(240, 240, 240)
        Note over Client,JEB: Case 2: Method Not Found
        Client->>FastMCP: unknown_method()
        FastMCP->>Plugin: JSON-RPC request
        Plugin->>Plugin: RPCRegistry.dispatch()
        Plugin-->>FastMCP: error -32601<br/>"Method not found"
        FastMCP-->>Client: Exception with error details
    end
    
    rect rgb(240, 240, 240)
        Note over Client,JEB: Case 3: JEB API Error
        Client->>FastMCP: get_method_decompiled_code()
        FastMCP->>Plugin: JSON-RPC request
        Plugin->>JEB: getMethod(signature)
        JEB-->>Plugin: null (not found)
        Plugin-->>FastMCP: error -32603<br/>"Internal error" + traceback
        FastMCP-->>Client: Exception with full stacktrace
    end
```

Sources: [jeb-mcp/src/jeb_mcp/server.py:15-54](), [jeb-mcp/src/jeb_mcp/MCP.py:178-252]()

---

## Common Error Patterns

### Pattern 1: Connection Refused

**Symptom:**
```
Failed to connect to JEB Pro! Did you run Edit -> Scripts -> MCP (Ctrl+Alt+M) to start the server?
```

**Root Causes:**
1. MCP.py plugin not started in JEB Pro
2. JEB Pro application not running
3. Plugin crashed during initialization

**Solution Steps:**
1. Verify JEB Pro is running
2. Open `File -> Scripts -> Scripts selector...` in JEB Pro
3. Navigate to `jeb-mcp/src/jeb_mcp/MCP.py`
4. Click "Execute" and verify logger shows `[MCP] Server started at http://127.0.0.1:16161`

Sources: [jeb-mcp/src/jeb_mcp/server.py:58-69]()

---

### Pattern 2: Port Already in Use

**Symptom in JEB Logger:**
```
[MCP] Error: Port 16161 is already in use
```

**Root Causes:**
1. Previous JEB instance still running
2. Another application using port 16161
3. MCP.py script executed multiple times without termination

**Solution Steps:**
1. Close all JEB Pro instances
2. Kill processes on port 16161:
   - Linux/Mac: `lsof -ti:16161 | xargs kill -9`
   - Windows: `netstat -ano | findstr 16161` then `taskkill /PID <pid> /F`
3. Restart JEB Pro and run MCP.py once

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:308-315]()

---

### Pattern 3: File Not Found

**Symptom:**
```
JSON-RPC error -32603: Internal error
File not found: /path/to/app.apk
```

**Root Causes:**
1. Relative file paths instead of absolute paths
2. Path separators incorrect for OS (Windows vs Unix)
3. File moved or deleted after initial reference

**Solution:**
All file path parameters must be **absolute paths**. Convert relative paths:

```python
# Wrong - relative path
filepath = "app.apk"

# Correct - absolute path
import os
filepath = os.path.abspath("app.apk")
```

**Affected Methods:**
- `get_manifest(filepath)`
- `get_method_decompiled_code(filepath, method_signature)`
- `get_class_decompiled_code(filepath, class_signature)`
- All methods in [API Reference](#4)

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:368-369]()

---

### Pattern 4: Invalid Signature Format

**Symptom:**
```
[MCP] Class not found: MainActivity
```

**Root Cause:**
Method and class signatures must use Java internal format with `L` prefix and `;` suffix.

**Signature Format Reference:**

| Type | Incorrect | Correct |
|------|-----------|---------|
| Package | `com/abc/` | `Lcom/abc/` |
| Class | `com.abc.Foo` or `com/abc/Foo` | `Lcom/abc/Foo;` |
| Method | `com.abc.Foo.bar()` | `Lcom/abc/Foo;->bar()V` |
| Field | `com.abc.Foo.flag1` | `Lcom/abc/Foo;->flag1:Z` |

For detailed format rules, see [Signature Format Reference](#4.7).

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:526-533](), [jeb-mcp/src/jeb_mcp/MCP.py:562-569]()

---

### Pattern 5: Empty or Null Results

**Symptom:**
The API returns `"success"` string instead of expected data.

**Root Cause:**
JEB Core API returned `null`, which FastMCP converts to `"success"` for LLM compatibility.

**Example Scenarios:**
1. Class/method signature not found in APK
2. Non-APK file (JAR, DEX) passed to manifest methods
3. Decompiler unavailable for code unit

**Debugging:**
Check JEB logger for warnings like:
```
[MCP] Class not found: Lcom/example/Foo;
Cannot acquire decompiler for unit: ...
```

Sources: [jeb-mcp/src/jeb_mcp/server.py:47-50](), [jeb-mcp/src/jeb_mcp/MCP.py:545-547]()

---

## Error Code Reference

The JSON-RPC error codes returned by the plugin follow the JSON-RPC 2.0 specification:

| Code | Constant | Meaning | Common Causes |
|------|----------|---------|---------------|
| `-32700` | Parse Error | Invalid JSON in request body | Malformed client request |
| `-32600` | Invalid Request | JSON-RPC protocol violation | Missing `jsonrpc`, `method`, or `id` fields |
| `-32601` | Method Not Found | RPC method doesn't exist | Typo in method name, using old API version |
| `-32602` | Invalid Params | Wrong number/type of parameters | Missing required arguments, incorrect signature format |
| `-32603` | Internal Error | Server-side exception | JEB API failure, decompiler error, see `data` field for traceback |
| `-32098` | Custom: Invalid Endpoint | Wrong HTTP path | Must use `/mcp` endpoint (not other paths) |

**Error Response Structure:**
```json
{
  "jsonrpc": "2.0",
  "error": {
    "code": -32603,
    "message": "Internal error (please report a bug)",
    "data": "Traceback (most recent call last):\n  File ...\n..."
  },
  "id": 123
}
```

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:83-88](), [jeb-mcp/src/jeb_mcp/MCP.py:164-176]()

---

## Debug Mode: Manual JSON-RPC Testing

You can bypass the FastMCP server and test the JEB plugin directly using HTTP:

**Manual Connection Test:**

```bash
curl -X POST http://localhost:16161/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "ping",
    "params": [],
    "id": 1
  }'
```

**Expected Response:**
```json
{"jsonrpc": "2.0", "result": "pong", "id": 1}
```

**Test Decompilation:**
```bash
curl -X POST http://localhost:16161/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "get_class_decompiled_code",
    "params": ["/absolute/path/to/app.apk", "Lcom/example/MainActivity;"],
    "id": 2
  }'
```

This bypasses the FastMCP server and directly tests the JEB plugin's JSON-RPC implementation.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:178-252](), [jeb-mcp/src/jeb_mcp/server.py:15-54]()

---

## Timeout Issues

**Configuration:**
Default timeout in client configs is `1800` seconds (30 minutes).

```json
{
  "mcpServers": {
    "jeb": {
      "timeout": 1800
    }
  }
}
```

**Causes of Timeout:**
1. Large APK file (>100MB) taking long to load
2. Complex method decompilation (obfuscated code)
3. First-time artifact loading (slower than cached)

**Solutions:**
1. Increase timeout for large APKs: `"timeout": 3600`
2. Pre-load APK by calling `get_manifest()` first
3. Use simpler methods (e.g., `get_class_methods()`) before decompilation

Sources: [README.md:63](), [sample_cline_mcp_settings.json]()

---

## Artifact Cache Issues

The plugin maintains a FIFO cache of up to **10 APK artifacts** to prevent memory exhaustion.

**Cache Behavior Decision Tree:**

```mermaid
flowchart TD
    Request["API Call with filepath"]
    
    CheckCache{"Is APK already<br/>in cache?"}
    CheckSize{"Is cache size<br/>< 10?"}
    
    EvictOldest["Evict oldest artifact<br/>from queue<br/>destroyLiveArtifact()"]
    LoadNew["Load new APK<br/>processArtifact()"]
    ClearCache["Clear apk_cached_data<br/>dictionary"]
    UseExisting["Use existing<br/>artifact"]
    
    AddToQueue["Add to artifactQueue<br/>FIFO ordering"]
    
    Success["Return artifact"]
    
    Request --> CheckCache
    CheckCache -->|Yes| UseExisting
    CheckCache -->|No| CheckSize
    
    CheckSize -->|Yes| LoadNew
    CheckSize -->|No| EvictOldest
    
    EvictOldest --> LoadNew
    LoadNew --> ClearCache
    ClearCache --> AddToQueue
    AddToQueue --> Success
    
    UseExisting --> Success
```

**Implications:**
1. After 10 different APKs are loaded, the 11th will evict the first
2. Re-analyzing an evicted APK requires full reload (slow)
3. Cache is **per-session** - cleared when JEB restarts

**Logger Output:**
```
Unloading artifact: /path/to/old.apk because queue size limit exceeded
```

**Optimization:**
Analyze related classes/methods from the same APK consecutively to benefit from caching.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:333-403](), [jeb-mcp/src/jeb_mcp/MCP.py:355]()

---

## Python Version Conflicts

The system uses **two different Python environments**:

| Component | Python Version | Runtime |
|-----------|---------------|---------|
| FastMCP Server (`server.py`) | Python ≥3.11 | CPython via `uv` |
| JEB Plugin (`MCP.py`) | Python 2.7 | Jython inside JEB Pro |

**Common Issues:**

### Issue: Python 3.11+ Not Found

**Symptom:**
```
command not found: uv
```

**Solution:**
Install `uv` package manager: https://docs.astral.sh/uv/getting-started/installation/

### Issue: Jython Compatibility Errors

**Symptom:**
```
SyntaxError: invalid syntax in MCP.py
```

**Cause:**
Using Python 3 syntax in `MCP.py` (f-strings, type hints with `|`, `match/case`, etc.)

**Solution:**
`MCP.py` must remain Python 2.7 compatible. Use:
- `"string {0}".format(var)` instead of f-strings
- `isinstance(x, (A, B))` instead of union types
- Manual type checking instead of `typing` module

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:1-2](), [jeb-mcp/src/jeb_mcp/MCP.py:22-23](), [README.md:10-14]()

---

## Logging and Diagnostics

### JEB Plugin Logging

The plugin logs to JEB Pro's logger window (not stdout). Key log prefixes:

| Prefix | Meaning | Location |
|--------|---------|----------|
| `[MCP] Plugin loaded` | Plugin initialized | [MCP.py:820]() |
| `[MCP] Plugin running` | Server thread started | [MCP.py:826]() |
| `[MCP] Server started at http://...` | HTTP server listening | [MCP.py:302-305]() |
| `[MCP] Error: Port ... already in use` | Binding failed | [MCP.py:312]() |
| `[MCP] Class not found: ...` | Invalid signature | [MCP.py:550-551]() |
| `Unloading artifact: ... because queue size limit exceeded` | Cache eviction | [MCP.py:386-388]() |

### FastMCP Server Logging

The FastMCP server uses `log_level="ERROR"` to avoid spamming Cline with debug output.

To enable debug logging for troubleshooting:
```python
# In server.py, change line 10:
mcp = FastMCP("github.com/flankerhqd/jeb-pro-mcp", log_level="DEBUG")
```

This will show all JSON-RPC requests and responses in the client's console.

Sources: [jeb-mcp/src/jeb_mcp/server.py:9-10](), [jeb-mcp/src/jeb_mcp/MCP.py:254-256]()

---

## Advanced: Thread Safety

The JEB plugin uses a **daemon thread** for the HTTP server, which can cause subtle issues:

**Thread Architecture:**

```mermaid
flowchart LR
    JEB_Main["JEB Main Thread<br/>GUI Event Loop"]
    Server_Thread["Daemon Thread<br/>HTTPServer.serve_forever()"]
    Request_Handler["Request Handler Thread<br/>JSONRPCRequestHandler"]
    JEB_API["JEB Core APIs<br/>DecompilerHelper, etc"]
    
    JEB_Main -->|"MCP.run(ctx)"| Server_Thread
    Server_Thread -->|"spawns per request"| Request_Handler
    Request_Handler -->|"calls"| JEB_API
    
    JEB_Main -.->|"shares state"| JEB_API
    
    style Server_Thread fill:#f9f9f9
    style Request_Handler fill:#f9f9f9
```

**Thread Safety Issues:**

1. **JEB API Not Thread-Safe**: Some JEB APIs assume single-threaded access. This can cause rare race conditions.

2. **Artifact Queue Not Locked**: The `artifactQueue` list is accessed without synchronization.

**Symptoms:**
- Rare crashes with `ConcurrentModificationException`
- Inconsistent decompilation results
- Plugin hangs under heavy load

**Workaround:**
Execute API calls sequentially, not in parallel. Most AI clients do this naturally.

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:272-281](), [jeb-mcp/src/jeb_mcp/MCP.py:333-353]()

---

## When to Report a Bug

Report issues at https://github.com/flankerhqd/jebmcp/issues if:

1. **Error Code -32603** with message `"Internal error (please report a bug)"` appears
2. JEB plugin crashes with Java exception in logger
3. Decompiler produces incorrect results (not empty, but wrong)
4. Cache eviction causes JEB to freeze
5. Any error message explicitly says "please report a bug"

**Include in Bug Report:**
- JEB Pro version and OS
- Complete error message from `error.data` field
- APK file size and structure (if shareable)
- Steps to reproduce
- JEB logger output

Sources: [jeb-mcp/src/jeb_mcp/MCP.py:226-232]()

---

