<!-- source: DeepWiki mcp.deepwiki.com · repo fosdickio/binary_ninja_mcp · page 3 Architecture Deep Dive · fetched 2026-11-16 -->

# Architecture Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bridge/binja_mcp_bridge.py](bridge/binja_mcp_bridge.py)
- [plugin/core/binary_operations.py](plugin/core/binary_operations.py)
- [plugin/server/http_server.py](plugin/server/http_server.py)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the Binary Ninja MCP system architecture, explaining how the three-tier design separates concerns and enables LLM clients to interact with Binary Ninja's reverse engineering capabilities. It covers the internal structure of each component, their interactions, and key design patterns including multi-binary management, threading models, and plugin lifecycle.

For detailed API specifications, see [HTTP API Reference](#5) and [MCP Bridge Reference](#4). For installation and setup details, see [Installation and Setup](#2).

---

## System Overview

The Binary Ninja MCP system implements a three-tier architecture that cleanly separates client protocol handling, HTTP transport, and Binary Ninja API interaction. This design allows multiple MCP clients to access a single Binary Ninja instance without requiring client-specific implementations.

```mermaid
graph TB
    subgraph Tier1["Tier 1: MCP Protocol Layer"]
        Bridge["binja_mcp_bridge.py<br/>FastMCP Server"]
        Tools["64 @mcp.tool() Functions<br/>decompile_function<br/>get_il<br/>list_strings<br/>etc."]
        Bridge --> Tools
    end
    
    subgraph Tier2["Tier 2: HTTP Server Layer"]
        MCPServer["MCPServer<br/>HTTPServer wrapper"]
        MCPRequestHandler["MCPRequestHandler<br/>BaseHTTPRequestHandler"]
        Endpoints["BinaryNinjaEndpoints<br/>API facade"]
        
        MCPServer --> MCPRequestHandler
        MCPRequestHandler --> Endpoints
    end
    
    subgraph Tier3["Tier 3: Binary Operations Layer"]
        BinaryOps["BinaryOperations<br/>Core analysis logic"]
        ViewMgmt["Multi-binary tracking<br/>_views_by_id<br/>_id_by_filename"]
        BN_API["Binary Ninja API<br/>binaryninja module"]
        
        BinaryOps --> ViewMgmt
        BinaryOps --> BN_API
    end
    
    subgraph Plugin["Binary Ninja Plugin"]
        PluginInit["BinaryNinjaMCP<br/>__init__.py"]
        UINotif["UIContextNotification<br/>View/file events"]
        StatusBtn["Status QPushButton<br/>Green/Red indicator"]
        
        PluginInit --> MCPServer
        PluginInit --> UINotif
        PluginInit --> StatusBtn
    end
    
    Tools -->|"HTTP GET/POST<br/>localhost:9009"| MCPRequestHandler
    Endpoints --> BinaryOps
    MCPServer -.->|"Set binary_ops"| MCPRequestHandler
    BN_API -->|"BinaryView<br/>Functions<br/>Types"| Plugin
    
    Client["MCP Client<br/>Cline/Claude/etc."] -->|"JSON-RPC<br/>stdin/stdout"| Bridge
```

**Sources:** [README.md:1-215](), [bridge/binja_mcp_bridge.py:1-810](), [plugin/server/http_server.py:1-2112](), [plugin/core/binary_operations.py:1-300]()

---

## Component Layers

### Tier 1: MCP Bridge Layer

The MCP bridge (`binja_mcp_bridge.py`) uses the FastMCP framework to expose 64 tools as MCP protocol endpoints. Each tool is decorated with `@mcp.tool()` and translates high-level operations into HTTP requests to the Binary Ninja plugin server.

**Key Components:**
- `FastMCP("binja-mcp")` - MCP server instance at [bridge/binja_mcp_bridge.py:17]()
- `safe_get()` / `get_json()` / `get_text()` - HTTP client helpers at [bridge/binja_mcp_bridge.py:30-117]()
- Tool functions like `decompile_function()`, `get_il()`, `list_binaries()` at [bridge/binja_mcp_bridge.py:138-800]()
- `binja_server_url = "http://localhost:9009"` - hardcoded endpoint at [bridge/binja_mcp_bridge.py:16]()

The bridge runs as a subprocess spawned by MCP clients, communicating via JSON-RPC over stdin/stdout. For detailed tool documentation, see [MCP Bridge Reference](#4).

**Sources:** [bridge/binja_mcp_bridge.py:1-810](), [README.md:20-26]()

### Tier 2: HTTP Server Layer

The HTTP server layer provides a REST-like API for binary analysis operations. It consists of two main classes in `http_server.py`:

**`MCPServer` Class** [plugin/server/http_server.py:2066-2112]()
- Wraps Python's `HTTPServer` with lifecycle management
- Initializes `BinaryOperations` instance at [plugin/server/http_server.py:2080]()
- Runs in daemon thread via `start()` method at [plugin/server/http_server.py:2082-2099]()
- Binds to `localhost:9009` by default

**`MCPRequestHandler` Class** [plugin/server/http_server.py:14-2064]()
- Extends `BaseHTTPRequestHandler` to route HTTP requests
- Accesses `BinaryOperations` via class variable `binary_ops` at [plugin/server/http_server.py:15]()
- Implements `do_GET()` at [plugin/server/http_server.py:223-1631]() for read operations
- Implements `do_POST()` at [plugin/server/http_server.py:1685-2063]() for write operations
- Routes to `BinaryNinjaEndpoints` for structured API calls at [plugin/server/http_server.py:21-27]()

Example endpoint routing:
```python
# From http_server.py:663-674
elif path == "/decompile":
    function_name = params.get("name") or params.get("functionName")
    if not function_name:
        self._send_json_response({"error": "Missing function name"}, 400)
        return
    self._handle_decompile(function_name)
```

For complete endpoint documentation, see [HTTP API Reference](#5).

**Sources:** [plugin/server/http_server.py:14-2112]()

### Tier 3: Binary Operations Layer

The `BinaryOperations` class encapsulates all direct interaction with the Binary Ninja API, managing analysis state and providing a clean interface for the HTTP layer.

**Core Responsibilities:**
- **Multi-binary tracking** via `_views_by_id` dict and `_id_by_filename` mapping at [plugin/core/binary_operations.py:16-21]()
- **Function analysis** including decompilation, IL retrieval, and disassembly at [plugin/core/binary_operations.py:670-1900]()
- **Type system operations** including type listing, searching, and cross-reference queries at [plugin/core/binary_operations.py:1173-1565]()
- **Data inspection** with size inference heuristics at [plugin/core/binary_operations.py:970-1172]()
- **Symbol management** for renaming functions and data variables at [plugin/core/binary_operations.py:559-809]()

**Multi-Binary Management:**

```mermaid
graph LR
    subgraph "BinaryOperations State"
        current["_current_view<br/>Optional[BinaryView]"]
        views["_views_by_id<br/>dict[str, weakref]"]
        filenames["_id_by_filename<br/>dict[str, str]"]
        next_id["_next_view_id<br/>int counter"]
    end
    
    subgraph "Public API"
        register["register_view(bv)<br/>returns view_id"]
        unregister["unregister_by_filename(fn)<br/>returns count"]
        list_bins["list_open_binaries()<br/>returns list[dict]"]
        select["select_view(ident)<br/>returns dict"]
    end
    
    register -->|"Assign ID"| next_id
    register -->|"Store weakref"| views
    register -->|"Map filename"| filenames
    select -->|"Update"| current
    
    prune["_prune_views()<br/>Remove dead weakrefs"]
    prune -.->|"Cleanup"| views
    prune -.->|"Rebuild"| filenames
```

The use of `weakref.ref()` at [plugin/core/binary_operations.py:18]() allows closed binaries to be automatically garbage collected without explicit cleanup.

For detailed operation documentation, see [Binary Operations Layer](#3.4).

**Sources:** [plugin/core/binary_operations.py:1-1900]()

---

## Plugin Architecture

The Binary Ninja plugin integrates the HTTP server with Binary Ninja's event system and UI, managing server lifecycle and tracking open binaries.

```mermaid
graph TB
    subgraph "Plugin Entry Point"
        PluginJSON["plugin.json<br/>Metadata"]
        InitPy["__init__.py<br/>BinaryNinjaMCP class"]
    end
    
    subgraph "Server Management"
        Config["Config<br/>host=localhost<br/>port=9009"]
        Server["MCPServer instance<br/>self.server"]
        BinOps["BinaryOperations<br/>server.binary_ops"]
    end
    
    subgraph "UI Integration"
        StatusBtn["QPushButton<br/>self.status_button"]
        StatusTimer["QTimer(500ms)<br/>Update indicator"]
        BVTimer["QTimer(1000ms)<br/>Discover new BVs"]
        UINotif["UIContextNotification<br/>File open/close events"]
    end
    
    subgraph "Plugin Commands"
        StartCmd["Start MCP Server<br/>PluginCommand"]
        StopCmd["Stop MCP Server<br/>PluginCommand"]
    end
    
    PluginJSON -->|"Loads"| InitPy
    InitPy -->|"Create"| Config
    InitPy -->|"Create"| Server
    InitPy -->|"Create"| StatusBtn
    InitPy -->|"Start"| StatusTimer
    InitPy -->|"Start"| BVTimer
    InitPy -->|"Register"| UINotif
    
    Server --> BinOps
    StartCmd -->|"Call"| Server
    StopCmd -->|"Call"| Server
    
    StatusTimer -.->|"Update"| StatusBtn
    BVTimer -.->|"Scan"| BinOps
    UINotif -.->|"register_view"| BinOps
```

**Key Integration Points:**

1. **Server Lifecycle** at [plugin/__init__.py:75-125]():
   - Auto-start on plugin load (configurable)
   - Manual start/stop via Plugin menu commands
   - Status persistence across Binary Ninja sessions

2. **Binary View Tracking** at [plugin/__init__.py:127-180]():
   - `UIContextNotification` callbacks monitor file operations
   - `OnAfterOpenFile()` registers new `BinaryView` instances
   - `OnBeforeCloseFile()` unregisters by filename
   - Timer-based discovery catches UI-opened files

3. **Visual Feedback** at [plugin/__init__.py:181-220]():
   - Status button shows 🟢 (running) or 🔴 (stopped)
   - Positioned at bottom-left of Binary Ninja UI
   - Click to toggle server state

**Sources:** [plugin/__init__.py:1-220]() (file not provided but referenced in diagrams)

---

## Request Processing Flow

A typical request flows through all three tiers, with each layer adding value through protocol translation, routing, or Binary Ninja API interaction.

```mermaid
sequenceDiagram
    participant Client as MCP Client<br/>(Cline)
    participant Bridge as binja_mcp_bridge.py<br/>decompile_function()
    participant HTTP as MCPRequestHandler<br/>do_GET()
    participant Endpoints as BinaryNinjaEndpoints<br/>decompile_function()
    participant BinOps as BinaryOperations<br/>decompile_function()
    participant BN as Binary Ninja API<br/>Function.hlil
    
    Client->>Bridge: Call tool: decompile_function("main")
    Note over Bridge: @mcp.tool() decorator
    Bridge->>Bridge: Construct URL:<br/>GET /decompile?name=main
    Bridge->>HTTP: HTTP GET to localhost:9009
    
    HTTP->>HTTP: Parse query params:<br/>{"name": "main"}
    HTTP->>HTTP: Check binary loaded
    HTTP->>Endpoints: self.endpoints.decompile_function("main")
    
    Note over Endpoints: Parameter validation
    Endpoints->>BinOps: get_function_by_name_or_address("main")
    BinOps->>BN: Search functions by name
    BN-->>BinOps: Function object
    
    BinOps->>BN: func.hlil.instructions
    BN-->>BinOps: HLIL instruction list
    BinOps->>BinOps: Format with addresses:<br/>"00401000  if (rax == 0)"
    BinOps-->>Endpoints: Formatted decompilation string
    
    Endpoints-->>HTTP: Return decompilation
    HTTP->>HTTP: _send_json_response():<br/>{"decompiled": "..."}
    HTTP-->>Bridge: HTTP 200 + JSON body
    
    Bridge->>Bridge: Parse response.json()
    Bridge-->>Client: Return decompilation string
```

**Processing Steps:**

1. **MCP Tool Invocation** [bridge/binja_mcp_bridge.py:304-316]()
   - Client sends JSON-RPC request via stdin
   - FastMCP routes to decorated tool function
   - Tool constructs HTTP request with query parameters

2. **HTTP Request Handling** [plugin/server/http_server.py:663-674]()
   - `do_GET()` parses path and query string
   - Checks if binary is loaded via `_check_binary_loaded()` at [plugin/server/http_server.py:216-221]()
   - Routes to appropriate endpoint handler

3. **API Layer Processing** (implied via `BinaryNinjaEndpoints`)
   - Validates parameters and handles errors
   - Delegates to `BinaryOperations` methods
   - Formats responses consistently

4. **Binary Operations Execution** [plugin/core/binary_operations.py:670-728]()
   - Resolves function by name or address using `get_function_by_name_or_address()` at [plugin/core/binary_operations.py:301-350]()
   - Accesses Binary Ninja API: `func.hlil.instructions`
   - Formats output with address prefixes per line

5. **Response Propagation**
   - JSON serialization at [plugin/server/http_server.py:47-69]()
   - HTTP response with `Content-Type: application/json`
   - Bridge returns to client as MCP tool result

For detailed request flow analysis, see [Request Flow](#3.5).

**Sources:** [bridge/binja_mcp_bridge.py:304-316](), [plugin/server/http_server.py:223-1631](), [plugin/core/binary_operations.py:670-728]()

---

## Threading and Lifecycle

The system uses a daemon thread model to keep the HTTP server responsive without blocking Binary Ninja's UI thread.

```mermaid
graph TB
    subgraph "Main Thread (Binary Ninja UI)"
        BN_UI["Binary Ninja UI<br/>Qt Event Loop"]
        Plugin["BinaryNinjaMCP<br/>Plugin instance"]
        UIEvents["UIContextNotification<br/>File open/close"]
        Timers["QTimer callbacks<br/>Status update<br/>BV discovery"]
    end
    
    subgraph "Daemon Thread"
        HTTPThread["Server Thread<br/>thread.daemon = True"]
        HTTPServer["HTTPServer.serve_forever()<br/>Accept connections"]
        RequestHandler["MCPRequestHandler<br/>Handle each request"]
    end
    
    subgraph "Client Processes"
        MCP1["MCP Client 1<br/>Cline"]
        MCP2["MCP Client 2<br/>Claude Desktop"]
        Bridge1["Bridge subprocess 1"]
        Bridge2["Bridge subprocess 2"]
    end
    
    BN_UI --> Plugin
    Plugin -->|"start()"| HTTPThread
    HTTPThread --> HTTPServer
    HTTPServer -->|"New connection"| RequestHandler
    
    Plugin --> UIEvents
    Plugin --> Timers
    UIEvents -.->|"register_view"| RequestHandler
    
    MCP1 --> Bridge1
    MCP2 --> Bridge2
    Bridge1 -->|"HTTP request"| HTTPServer
    Bridge2 -->|"HTTP request"| HTTPServer
    
    RequestHandler -.->|"Shared access"| BinaryOps["BinaryOperations<br/>current_view"]
```

**Threading Details:**

1. **Server Start** [plugin/server/http_server.py:2082-2099]()
   ```python
   self.thread = threading.Thread(target=self.server.serve_forever)
   self.thread.daemon = True
   self.thread.start()
   ```
   - Daemon threads exit when main thread exits
   - Prevents server from blocking Binary Ninja shutdown

2. **Request Handling** [plugin/server/http_server.py:14-2064]()
   - Each HTTP request runs in `serve_forever()` loop
   - `BaseHTTPRequestHandler` spawns no additional threads
   - Operations are serialized per request

3. **Shared State Access**
   - `BinaryOperations.current_view` accessed from daemon thread at [plugin/core/binary_operations.py:22-36]()
   - Binary Ninja API is thread-safe for read operations
   - Write operations (rename, comment) may require main thread

4. **UI Updates** (from main thread)
   - QTimer callbacks at 500ms (status) and 1000ms (BV discovery)
   - `UIContextNotification` fires on main thread
   - All Qt operations remain on main thread

**Sources:** [plugin/server/http_server.py:2082-2099](), [plugin/core/binary_operations.py:22-36]()

---

## Multi-Binary Management

The system supports analyzing multiple open binaries simultaneously, with automatic tracking and cleanup.

```mermaid
graph TB
    subgraph "Registration Flow"
        OpenFile["User opens binary in BN"]
        UICallback["UIContextNotification<br/>OnAfterOpenFile"]
        RegisterView["BinaryOperations.register_view(bv)"]
        AssignID["Assign view_id<br/>Increment _next_view_id"]
        StoreWeakref["Store weakref.ref(bv)<br/>in _views_by_id"]
        MapFilename["Map filename to id<br/>in _id_by_filename"]
    end
    
    subgraph "Selection Flow"
        ListBins["list_binaries() tool"]
        ClientSelects["Client calls select_binary(id)"]
        SelectView["BinaryOperations.select_view(ident)"]
        UpdateCurrent["Set _current_view = bv"]
    end
    
    subgraph "Cleanup Flow"
        CloseFile["User closes binary"]
        UICloseCallback["OnBeforeCloseFile"]
        Unregister["unregister_by_filename(fn)"]
        Prune["_prune_views()<br/>Remove dead weakrefs"]
        AutoGC["weakref() allows GC<br/>Closed views auto-pruned"]
    end
    
    OpenFile --> UICallback
    UICallback --> RegisterView
    RegisterView --> AssignID
    AssignID --> StoreWeakref
    StoreWeakref --> MapFilename
    
    ListBins --> ClientSelects
    ClientSelects --> SelectView
    SelectView --> UpdateCurrent
    
    CloseFile --> UICloseCallback
    UICloseCallback --> Unregister
    Unregister --> Prune
    Prune --> AutoGC
```

**Implementation Details:**

1. **View Registration** [plugin/core/binary_operations.py:112-146]()
   - Each `BinaryView` assigned unique string ID (incremental)
   - Stored as `weakref.ref(bv)` to allow garbage collection
   - Filename mapped to ID for lookup by path

2. **View Selection** [plugin/core/binary_operations.py:226-299]()
   ```python
   def select_view(self, ident: str) -> dict[str, str] | None:
       # Try: numeric ID, 1-based ordinal, filename, basename
       # Set self._current_view on success
   ```
   - Supports selection by ID, ordinal (from list), or filename
   - Updates `_current_view` for subsequent operations
   - Returns selection info on success

3. **Automatic Cleanup** [plugin/core/binary_operations.py:83-110]()
   - `_prune_views()` called before operations
   - Dead `weakref` entries automatically removed
   - Filename map rebuilt from alive views
   - `current_view` cleared if no longer alive

4. **Client Workflow**:
   ```
   1. Call list_binaries() → see all open files with IDs
   2. Call select_binary("2") → activate second binary
   3. Call decompile_function("main") → operates on selected binary
   4. Call select_binary("myfile.exe") → switch by filename
   ```

**Sources:** [plugin/core/binary_operations.py:83-299](), [bridge/binja_mcp_bridge.py:546-596]()

---

## Error Handling Strategy

The system implements consistent error handling across all three tiers:

**Bridge Layer:**
- All HTTP client helpers return structured errors at [bridge/binja_mcp_bridge.py:30-136]()
- `get_json()` returns `{"error": "..."}` dict on failure
- `safe_get()` returns list with error string
- Never throws exceptions to MCP clients

**HTTP Layer:**
- `_check_binary_loaded()` validates state before operations at [plugin/server/http_server.py:216-221]()
- `_send_json_response()` with appropriate status codes (400, 404, 500)
- Broken pipe exceptions caught and logged at [plugin/server/http_server.py:40-69]()
- All exceptions result in JSON error responses

**Operations Layer:**
- Binary Ninja API exceptions caught and logged
- `None` return values indicate operation failure
- Heuristic operations (size inference) fail gracefully

**Sources:** [bridge/binja_mcp_bridge.py:30-136](), [plugin/server/http_server.py:216-221](), [plugin/core/binary_operations.py:1104-1172]()

---

