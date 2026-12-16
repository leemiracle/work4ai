<!-- source: DeepWiki mcp.deepwiki.com · repo fosdickio/binary_ninja_mcp · page 6 Plugin Components · fetched 2026-11-16 -->

# Plugin Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/__init__.py](plugin/__init__.py)
- [plugin/api/endpoints.py](plugin/api/endpoints.py)
- [plugin/core/binary_operations.py](plugin/core/binary_operations.py)
- [plugin/server/http_server.py](plugin/server/http_server.py)

</details>



This document provides detailed documentation of the Binary Ninja plugin's internal structure and components. The plugin represents Tier 3 of the system architecture, managing the HTTP server, Binary Ninja API interactions, and UI integration. For information about the MCP bridge that translates MCP protocol calls to HTTP requests, see [MCP Bridge Reference](#4). For details on individual HTTP endpoints, see [HTTP API Reference](#5). For the overall system architecture, see [System Architecture](#1.2).

## Component Overview

The plugin consists of four primary components that work together to expose Binary Ninja's reverse engineering capabilities via HTTP:

```mermaid
graph TB
    subgraph "plugin/__init__.py"
        BinaryNinjaMCP["BinaryNinjaMCP<br/>Plugin Entry Point"]
        UINotifications["_MCPMaxUINotification<br/>UIContextNotification"]
        StatusIndicator["_status_button<br/>QPushButton"]
    end
    
    subgraph "plugin/server/http_server.py"
        MCPServer["MCPServer<br/>HTTP Server"]
        MCPRequestHandler["MCPRequestHandler<br/>Request Handler"]
    end
    
    subgraph "plugin/api/endpoints.py"
        BinaryNinjaEndpoints["BinaryNinjaEndpoints<br/>API Layer"]
    end
    
    subgraph "plugin/core/binary_operations.py"
        BinaryOperations["BinaryOperations<br/>Core Operations"]
    end
    
    subgraph "Binary Ninja Core"
        BNCore["BinaryView<br/>Functions<br/>Types"]
    end
    
    BinaryNinjaMCP --> MCPServer
    BinaryNinjaMCP --> StatusIndicator
    BinaryNinjaMCP --> UINotifications
    MCPServer --> BinaryOperations
    MCPRequestHandler --> BinaryNinjaEndpoints
    BinaryNinjaEndpoints --> BinaryOperations
    BinaryOperations --> BNCore
    UINotifications --> BinaryOperations
```

**Sources:** [plugin/__init__.py:1-718](), [plugin/server/http_server.py:1-1300](), [plugin/api/endpoints.py:1-739](), [plugin/core/binary_operations.py:1-1500]()

The plugin follows a layered architecture:

| Component | File | Primary Responsibility |
|-----------|------|----------------------|
| `BinaryNinjaMCP` | `plugin/__init__.py` | Plugin initialization, lifecycle management, UI integration |
| `MCPServer` | `plugin/server/http_server.py` | HTTP server hosting, threading, request routing |
| `MCPRequestHandler` | `plugin/server/http_server.py` | HTTP request parsing and response generation |
| `BinaryNinjaEndpoints` | `plugin/api/endpoints.py` | API layer with validation and error handling |
| `BinaryOperations` | `plugin/core/binary_operations.py` | Direct Binary Ninja API interactions and multi-binary tracking |

## BinaryNinjaMCP - Plugin Entry Point

The `BinaryNinjaMCP` class serves as the main plugin entry point, managing the server lifecycle and coordinating with Binary Ninja's plugin system.

### Initialization and Lifecycle

```mermaid
graph LR
    Load["Plugin Load"] --> Init["BinaryNinjaMCP.__init__"]
    Init --> CreateConfig["Config()"]
    Init --> CreateServer["MCPServer(config)"]
    CreateServer --> Ready["Plugin Ready"]
    
    UserStart["User/Auto Start"] --> StartServer["start_server(bv)"]
    StartServer --> SetBV["server.binary_ops.current_view = bv"]
    SetBV --> ServerStart["server.start()"]
    ServerStart --> UpdateUI["_set_status_indicator(True)"]
    
    UserStop["User Stop"] --> StopServer["stop_server(bv)"]
    StopServer --> ClearBV["server.binary_ops.current_view = None"]
    ClearBV --> ServerStop["server.stop()"]
    ServerStop --> UpdateUI2["_set_status_indicator(False)"]
```

**Sources:** [plugin/__init__.py:11-74]()

The plugin creates a singleton instance at load time:
- **Line 76:** `plugin = BinaryNinjaMCP()` - Global plugin instance
- **Lines 12-14:** Constructor initializes `Config` and `MCPServer` objects
- **Lines 16-55:** `start_server(bv)` method checks for existing server, sets current BinaryView, starts HTTP server
- **Lines 57-73:** `stop_server(bv)` method sets `_mcp_user_stopped` flag, clears current view, stops server

### Menu Commands

The plugin registers two commands in Binary Ninja's plugin menu:

```python
# Lines 670-678
bn.PluginCommand.register(
    "MCP Server\\Start MCP Server",
    "Start the Binary Ninja MCP server",
    plugin.start_server,
)
bn.PluginCommand.register(
    "MCP Server\\Stop MCP Server",
    "Stop the Binary Ninja MCP server",
    plugin.stop_server,
)
```

**Sources:** [plugin/__init__.py:670-679]()

### Auto-Start Behavior

The plugin implements automatic server startup when a BinaryView is opened:

```mermaid
graph TD
    BVOpen["BinaryView Opened"] --> CheckStopped{"_mcp_user_stopped?"}
    CheckStopped -->|Yes| Skip["Skip Auto-Start"]
    CheckStopped -->|No| TryStart["_try_autostart_for_bv(bv)"]
    TryStart --> StartServer["plugin.start_server(bv)"]
    
    UserStop["User Stops Server"] --> SetFlag["_mcp_user_stopped = True"]
    UserStart["User Starts Server"] --> ClearFlag["_mcp_user_stopped = False"]
```

**Sources:** [plugin/__init__.py:83-92](), [plugin/__init__.py:8](), [plugin/__init__.py:44](), [plugin/__init__.py:65]()

- **Line 8:** Global `_mcp_user_stopped` flag prevents auto-start after manual stop
- **Lines 83-92:** `_try_autostart_for_bv(bv)` respects the flag before starting
- **Lines 618-651:** Immediate auto-start attempts if BinaryView already open at load time

## MCPServer - HTTP Server Implementation

The `MCPServer` class in [plugin/server/http_server.py]() implements a threaded HTTP server that listens on `localhost:9009` by default.

### Server Architecture

```mermaid
graph TB
    MCPServer["MCPServer<br/>Lines 1-80"]
    
    subgraph "Server Lifecycle"
        Start["start()"] --> CheckRunning{"server exists?"}
        CheckRunning -->|Yes| Return["Return"]
        CheckRunning -->|No| CreateServer["HTTPServer(host, port)"]
        CreateServer --> SetHandler["MCPRequestHandler.binary_ops = self.binary_ops"]
        SetHandler --> CreateThread["Thread(target=server.serve_forever)"]
        CreateThread --> StartDaemon["thread.daemon = True<br/>thread.start()"]
    end
    
    subgraph "Request Handling"
        Request["HTTP Request"] --> MCPRequestHandler["MCPRequestHandler"]
        MCPRequestHandler --> ParseRequest["Parse URL + Parameters"]
        ParseRequest --> RouteEndpoint["Route to Endpoint"]
        RouteEndpoint --> BinaryOps["Call binary_ops methods"]
        BinaryOps --> FormatResponse["Format JSON Response"]
    end
```

**Sources:** [plugin/server/http_server.py:1-80]()

### Threading Model

The server runs in a daemon thread to avoid blocking Binary Ninja's UI:

| Aspect | Implementation |
|--------|---------------|
| Thread Creation | `threading.Thread(target=self.server.serve_forever)` |
| Daemon Mode | `thread.daemon = True` - terminates when Binary Ninja exits |
| Server Lifecycle | `serve_forever()` runs until `shutdown()` called |
| Request Handling | Each request handled synchronously in handler thread |

**Sources:** [plugin/server/http_server.py:45-65]()

### MCPRequestHandler

The `MCPRequestHandler` class (extends `BaseHTTPRequestHandler`) processes incoming HTTP requests:

```mermaid
graph LR
    Request["HTTP Request"] --> ParseMethod{"Method"}
    ParseMethod -->|GET| DoGET["do_GET()"]
    ParseMethod -->|POST| DoPOST["do_POST()"]
    ParseMethod -->|DELETE| DoDELETE["do_DELETE()"]
    
    DoGET --> ParseParams["_parse_query_params()"]
    DoPOST --> ParseBody["_parse_post_params()"]
    
    ParseParams --> CheckBinary{"Check Binary Loaded"}
    ParseBody --> CheckBinary
    
    CheckBinary -->|No| Error400["400 Error Response"]
    CheckBinary -->|Yes| RouteEndpoint["Route to Endpoint Handler"]
    
    RouteEndpoint --> CallBinaryOps["Call binary_ops methods"]
    CallBinaryOps --> FormatJSON["_send_json_response()"]
```

**Sources:** [plugin/server/http_server.py:14-1300]()

Key handler methods:
- **Lines 223-1200:** `do_GET()` - Handles GET requests with parameter parsing and endpoint routing
- **Lines 71-115:** `_parse_query_params()` / `_parse_post_params()` - Extract parameters from URL or body
- **Lines 216-221:** `_check_binary_loaded()` - Validates BinaryView exists before processing
- **Lines 47-69:** `_send_json_response()` - Formats and sends JSON responses with error handling

## BinaryNinjaEndpoints - API Layer

The `BinaryNinjaEndpoints` class provides a clean API abstraction over `BinaryOperations`, handling validation, error formatting, and response normalization.

### Endpoint Categories

```mermaid
graph TB
    BinaryNinjaEndpoints["BinaryNinjaEndpoints<br/>plugin/api/endpoints.py"]
    
    subgraph "Binary Management"
        ListBinaries["list_binaries()<br/>Lines 52-59"]
        SelectBinary["select_binary(ident)<br/>Lines 61-95"]
    end
    
    subgraph "Function Operations"
        GetFunctionInfo["get_function_info(identifier)<br/>Lines 97-103"]
        DecompileFunction["decompile_function(identifier)<br/>Lines 237-243"]
        GetAssembly["get_assembly_function(identifier)<br/>Lines 245-251"]
    end
    
    subgraph "Type System"
        DefineTypes["define_types(c_code)<br/>Lines 287-315"]
        DeclareCType["declare_c_type(c_declaration)<br/>Lines 617-659"]
        SetFunctionPrototype["set_function_prototype(address, prototype)<br/>Lines 525-615"]
    end
    
    subgraph "Symbol/Data"
        GetImports["get_imports(offset, limit)<br/>Lines 105-124"]
        GetExports["get_exports(offset, limit)<br/>Lines 126-150"]
        GetDefinedData["get_defined_data(offset, limit)<br/>Lines 168-203"]
    end
    
    BinaryNinjaEndpoints --> ListBinaries
    BinaryNinjaEndpoints --> SelectBinary
    BinaryNinjaEndpoints --> GetFunctionInfo
    BinaryNinjaEndpoints --> DecompileFunction
    BinaryNinjaEndpoints --> GetAssembly
    BinaryNinjaEndpoints --> DefineTypes
    BinaryNinjaEndpoints --> DeclareCType
    BinaryNinjaEndpoints --> SetFunctionPrototype
    BinaryNinjaEndpoints --> GetImports
    BinaryNinjaEndpoints --> GetExports
    BinaryNinjaEndpoints --> GetDefinedData
```

**Sources:** [plugin/api/endpoints.py:1-739]()

### Validation and Error Handling

The endpoints layer performs several validation tasks:

| Validation Type | Implementation | Example |
|----------------|----------------|---------|
| Binary Loaded | Check `self.binary_ops.current_view is not None` | Lines 108, 128, 154 |
| Parameter Presence | Check required parameters exist | Lines 337-338, 506-507 |
| Function Existence | Validate function before operations | Lines 336-338, 505-508 |
| Type Parsing | Parse C type strings with fallbacks | Lines 556-601 |
| Error Formatting | Return structured error dicts | Lines 65-68, 314-315 |

**Sources:** [plugin/api/endpoints.py:105-739]()

### Multi-Binary Support

The endpoints provide user-friendly binary listing with normalized formatting:

```python
# Lines 25-50
def _format_binary_listing(self, raw: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Normalize binary listing entries with ordinal, view id, basename, and selectors."""
    formatted: List[Dict[str, Any]] = []
    for ordinal, item in enumerate(raw, start=1):
        filename = item.get("filename")
        view_id = str(item.get("id") or "")
        basename = os.path.basename(filename) if filename else None
        entry: Dict[str, Any] = {
            "id": str(ordinal),           # 1-based index
            "view_id": view_id,           # Internal tracking ID
            "filename": filename,         # Full path
            "basename": basename,         # Filename only
            "active": bool(item.get("active")),
        }
        # Build selectors list for user convenience
        selectors: List[str] = []
        for candidate in (entry["id"], view_id, filename, basename):
            if candidate and candidate not in selectors:
                selectors.append(candidate)
        entry["selectors"] = selectors
        formatted.append(entry)
    return formatted
```

**Sources:** [plugin/api/endpoints.py:25-50]()

## BinaryOperations - Core Operations Layer

The `BinaryOperations` class is the workhorse of the plugin, directly interacting with Binary Ninja's API to perform all analysis operations.

### Class Structure

```mermaid
graph TB
    BinaryOperations["BinaryOperations<br/>Lines 12-1500"]
    Config["BinaryNinjaConfig"]
    CurrentView["_current_view<br/>Optional[BinaryView]"]
    ViewsById["_views_by_id<br/>dict[str, weakref]"]
    IdByFilename["_id_by_filename<br/>dict[str, str]"]
    
    BinaryOperations --> Config
    BinaryOperations --> CurrentView
    BinaryOperations --> ViewsById
    BinaryOperations --> IdByFilename
    
    subgraph "Multi-Binary Management"
        Register["_register_view(bv)"]
        Prune["_prune_views()"]
        List["list_open_binaries()"]
        Select["select_view(ident)"]
    end
    
    subgraph "Function Analysis"
        GetFunc["get_function_by_name_or_address()"]
        Decompile["decompile_function()"]
        GetIL["get_function_il()"]
        GetAsm["get_assembly_function()"]
    end
    
    subgraph "Type System"
        ListTypes["list_local_types()"]
        SearchTypes["search_local_types()"]
        GetTypeInfo["get_user_defined_type()"]
    end
    
    subgraph "Data Operations"
        GetData["get_defined_data()"]
        InferSize["infer_data_size()"]
        GetStrings["get_strings()"]
    end
```

**Sources:** [plugin/core/binary_operations.py:12-1500]()

### Multi-Binary Tracking with Weak References

The plugin tracks multiple open binaries using weak references to allow automatic cleanup:

```python
# Lines 16-20
self._current_view: Optional[bn.BinaryView] = None
# Store weak references so closed views are auto-pruned
self._views_by_id: dict[str, weakref.ReferenceType] = {}
self._next_view_id: int = 1
self._id_by_filename: dict[str, str] = {}
```

**Key Methods:**

| Method | Purpose | Lines |
|--------|---------|-------|
| `_prune_views()` | Remove dead weakrefs, rebuild filename map | 83-110 |
| `_register_view(bv)` | Add BinaryView with deduplication by filename | 112-142 |
| `unregister_by_filename(filename)` | Remove views matching filename | 148-182 |
| `list_open_binaries()` | Return tracked binaries with active flags | 184-224 |
| `select_view(ident)` | Select active binary by ID/filename/ordinal | 226-299 |

**Sources:** [plugin/core/binary_operations.py:16-299]()

### Function Analysis Operations

The core function analysis methods with address-prefixed output:

```python
# Lines 670-728: decompile_function with address prefixes
def decompile_function(self, identifier: Union[str, int]) -> Optional[str]:
    func = self.get_function_by_name_or_address(identifier)
    if not func:
        return None
    
    # Get HLIL with address prefixes
    il = getattr(func, "hlil", None)
    if il and hasattr(il, "instructions"):
        lines: list[str] = []
        for ins in il.instructions:
            addr = getattr(ins, "address", None) or func.start
            addr_str = f"{int(addr):08x}"
            text = str(ins)
            lines.append(f"{addr_str}        {text}")
        return "\n".join(lines)
```

**Sources:** [plugin/core/binary_operations.py:670-793]()

### Data Size Inference Heuristics

When Binary Ninja doesn't provide type width, the plugin uses call-site heuristics:

```python
# Lines 1104-1164: infer_data_size
def infer_data_size(self, address: int) -> Optional[int]:
    # 1) Try BN-provided width
    dv = self._current_view.get_data_var_at(address)
    if dv and hasattr(dv, "type") and dv.type.width:
        return int(dv.type.width)
    
    # 2) HLIL heuristic: scan for memcmp/strncmp/memcpy/strncpy calls
    # Extract last numeric constant from calls referencing this address
    candidates: List[int] = []
    for func in self._current_view.functions:
        for ins in func.hlil.instructions:
            text = str(ins)
            if hex(address) in text and any(n in text for n in ("memcmp", "strncmp", "memcpy", "strncpy")):
                # Extract all numeric constants, use last as likely size
                nums = re.findall(r"0x[0-9a-fA-F]+|\b\d+\b", text)
                if nums:
                    candidates.append(int(nums[-1], 16 if nums[-1].startswith("0x") else 10))
    return max(candidates) if candidates else None
```

**Sources:** [plugin/core/binary_operations.py:1104-1164]()

## UI Integration

The plugin integrates deeply with Binary Ninja's UI to provide status indication, automatic BinaryView tracking, and responsive behavior.

### Status Indicator

A clickable status button in the Binary Ninja status bar:

```mermaid
graph TB
    StatusButton["QPushButton<br/>_status_button<br/>Lines 134-290"]
    Container["QWidget Container<br/>_status_container<br/>Lines 203-211"]
    
    StatusButton --> Text{"Server State"}
    Text -->|Running| Green["🟢 MCP: Running"]
    Text -->|Stopped| Red["🔴 MCP: Stopped"]
    
    Click["User Clicks Button"] --> CheckState{"Current State"}
    CheckState -->|Running| StopServer["plugin.stop_server()"]
    CheckState -->|Stopped| StartServer["plugin.start_server(bv)"]
    
    StartServer --> RequireBV{"BinaryView?"}
    RequireBV -->|No| ShowPopup["Show 'Open Binary First' popup"]
    RequireBV -->|Yes| DoStart["Start Server"]
```

**Sources:** [plugin/__init__.py:134-290]()

### UIContext Notifications

The plugin registers a `UIContextNotification` subclass to monitor Binary Ninja events:

```python
# Lines 529-608: _MCPMaxUINotification
class _MCPMaxUINotification(ui.UIContextNotification):
    def OnViewChange(self, *args):
        bv = self._get_active_bv()
        _ensure_status_indicator()
        _set_status_indicator(bool(plugin.server and plugin.server.server))
        if bv:
            plugin.server.binary_ops.register_view(bv)
            _try_autostart_for_bv(bv)
    
    def OnAfterOpenFile(self, *args):
        # Same behavior: track view and auto-start
        
    def OnBeforeCloseFile(self, *args):
        # Unregister closed files
        plugin.server.binary_ops.unregister_by_filename(filename)
    
    def OnContextOpen(self, *args):
        # Ensure status indicator exists when UI context opens
        _ensure_status_indicator()
```

**Sources:** [plugin/__init__.py:529-608]()

### BinaryView Monitor Timer

A `QTimer` that periodically discovers and tracks all open BinaryViews:

```mermaid
graph TB
    Timer["QTimer<br/>_bv_monitor_timer<br/>Interval: 1000ms"]
    
    Timer --> Tick["_tick()"]
    Tick --> Prune["ops.list_open_binaries()"]
    Prune --> Discover["_discover_all_open_bvs()"]
    
    Discover --> AllContexts["UIContext.allContexts()"]
    AllContexts --> Frames["For each ViewFrame"]
    Frames --> GetBV["getCurrentBinaryView()"]
    GetBV --> Register["ops.register_view(bv)"]
    
    Tick --> CheckCurrent{"ops.current_view exists?"}
    CheckCurrent -->|No| AdoptActive["Adopt UI-active BV"]
    CheckCurrent -->|Yes| Keep["Keep current selection"]
```

**Sources:** [plugin/__init__.py:363-522]()

The monitor runs continuously while Binary Ninja is open:
- **Lines 377-456:** `_discover_all_open_bvs(ops)` - Heuristically finds all open BinaryViews from UI contexts
- **Lines 459-504:** `_tick()` - Prunes closed views, discovers new ones, maintains current selection
- **Lines 506-520:** Timer setup with 1-second interval running on UI thread

### Component Integration Flow

```mermaid
sequenceDiagram
    participant User
    participant BN as Binary Ninja
    participant Plugin as BinaryNinjaMCP
    participant UI as UINotifications
    participant Server as MCPServer
    participant Ops as BinaryOperations
    
    User->>BN: Open Binary
    BN->>UI: OnAfterOpenFile(bv)
    UI->>Ops: register_view(bv)
    UI->>Plugin: _try_autostart_for_bv(bv)
    Plugin->>Server: start()
    Server->>Server: Create HTTPServer thread
    Plugin->>UI: _set_status_indicator(True)
    
    Note over Server: Server running in daemon thread
    
    User->>BN: Switch View
    BN->>UI: OnViewChange(bv)
    UI->>Ops: register_view(bv)
    
    Note over UI: Monitor timer ticks every 1s
    UI->>Ops: list_open_binaries()
    UI->>UI: _discover_all_open_bvs()
    UI->>Ops: register_view(discovered_bv)
    
    User->>Plugin: Click Status Button
    Plugin->>Server: stop()
    Plugin->>UI: _set_status_indicator(False)
```

**Sources:** [plugin/__init__.py:1-718](), [plugin/server/http_server.py:1-80](), [plugin/core/binary_operations.py:12-299]()

## Component Interaction Summary

The plugin components form a cohesive system with clear separation of concerns:

| Component | Depends On | Provides To | Key Responsibility |
|-----------|-----------|-------------|-------------------|
| `BinaryNinjaMCP` | `MCPServer`, `Config` | Binary Ninja | Lifecycle management, menu integration |
| `MCPServer` | `BinaryOperations`, `HTTPServer` | `MCPRequestHandler` | HTTP server hosting, threading |
| `MCPRequestHandler` | `BinaryNinjaEndpoints` | HTTP clients | Request parsing, routing, response formatting |
| `BinaryNinjaEndpoints` | `BinaryOperations` | `MCPRequestHandler` | API validation, error handling |
| `BinaryOperations` | Binary Ninja API, `Config` | `BinaryNinjaEndpoints` | Direct BN operations, multi-binary tracking |
| `UINotifications` | `BinaryNinjaMCP`, UI API | Binary Ninja | Event monitoring, auto-start, view tracking |

The components communicate through direct method calls in a layered architecture, with `BinaryOperations` at the core providing all Binary Ninja API access. The HTTP server runs in a separate daemon thread, while UI integration runs on the main thread via `execute_on_main_thread()` calls.

**Sources:** [plugin/__init__.py:1-718](), [plugin/server/http_server.py:1-1300](), [plugin/api/endpoints.py:1-739](), [plugin/core/binary_operations.py:1-1500]()

---

