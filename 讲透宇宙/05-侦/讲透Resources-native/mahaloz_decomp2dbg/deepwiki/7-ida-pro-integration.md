<!-- source: DeepWiki mcp.deepwiki.com · repo mahaloz/decomp2dbg · page 7 IDA Pro Integration · fetched 2026-11-16 -->

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp2dbg/__init__.py](decomp2dbg/__init__.py)
- [decompilers/d2d_ida/d2d_ida/plugin.py](decompilers/d2d_ida/d2d_ida/plugin.py)
- [decompilers/d2d_ida/d2d_ida/server.py](decompilers/d2d_ida/d2d_ida/server.py)

</details>



This page provides a complete guide to the IDA Pro integration in decomp2dbg. It covers the server-side plugin architecture, thread synchronization mechanisms, caching strategies, and IDA-specific features. For details on the common server API interface that IDA implements, see [Decompiler Server Interface](#6). For information about connecting from the debugger side, see [Connecting from GDB](#3.2).

## Overview

The IDA Pro integration consists of two main components:

| Component | File | Purpose |
|-----------|------|---------|
| **IDA Plugin** | [decompilers/d2d_ida/d2d_ida/plugin.py]() | PyQt5 configuration dialog and IDB hooks for cache updates |
| **IDA Server** | [decompilers/d2d_ida/d2d_ida/server.py]() | XML-RPC server exposing Hex-Rays decompilation API |

The server runs in a background daemon thread within the IDA process, while the plugin provides the UI for configuration and maintains cache coherency through database hooks. IDA's threading constraints require special synchronization wrappers to ensure safe database access.

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:1-202](), [decompilers/d2d_ida/d2d_ida/server.py:1-385]()

---

## Component Architecture

```mermaid
graph TB
    subgraph "IDA Pro Process"
        subgraph "Plugin Layer"
            Plugin["Decomp2DBGPlugin<br/>(idaapi.plugin_t)"]
            Dialog["ConfigDialog<br/>(QDialog)"]
            Hooks["IDBHooks<br/>(ida_idp.IDB_Hooks)"]
        end
        
        subgraph "Server Layer"
            Server["IDADecompilerServer"]
            Cache["Cache Dictionary<br/>{function_headers, global_vars}"]
            XMLRPCServer["SimpleXMLRPCServer<br/>(Port 3662)"]
        end
        
        subgraph "IDA APIs"
            HexRays["ida_hexrays<br/>decompile()"]
            Funcs["ida_funcs<br/>get_func()"]
            Utils["idautils<br/>Functions(), XrefsTo()"]
            IDAAPI["idaapi<br/>execute_sync()"]
        end
        
        subgraph "Thread Sync"
            ReadSync["@execute_read<br/>(MFF_READ)"]
            WriteSync["@execute_write<br/>(MFF_WRITE)"]
            UISync["@execute_ui<br/>(MFF_FAST)"]
        end
    end
    
    subgraph "External Client"
        GDBClient["GDBDecompilerClient"]
    end
    
    Plugin -->|"activate (Ctrl-Shift-D)"| Dialog
    Dialog -->|"creates & starts"| Server
    Dialog -->|"hooks on success"| Hooks
    
    Server --> Cache
    Server --> XMLRPCServer
    Server -->|"wrapped by"| ReadSync
    Server -->|"wrapped by"| WriteSync
    
    ReadSync --> IDAAPI
    WriteSync --> IDAAPI
    UISync --> IDAAPI
    
    Server --> HexRays
    Server --> Funcs
    Server --> Utils
    
    Hooks -->|"renamed() callback"| Cache
    
    GDBClient <-->|"XML-RPC"| XMLRPCServer
```

**Description:** The `Decomp2DBGPlugin` is registered with IDA as a plugin and activated via `Ctrl-Shift-D` or the menu. It opens a `ConfigDialog` that collects host and port configuration, then instantiates `IDADecompilerServer` and starts it in a daemon thread. The server exposes XML-RPC methods that are decorated with thread synchronization wrappers (`@execute_read`, `@execute_write`, `@execute_ui`) to ensure safe access to IDA's database via `idaapi.execute_sync()`. The `IDBHooks` class monitors database changes (specifically function/variable renames) and updates the cache to maintain coherency. The server relies on multiple IDA APIs: `ida_hexrays` for decompilation, `ida_funcs` for function metadata, and `idautils` for iteration.

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:176-201](), [decompilers/d2d_ida/d2d_ida/server.py:94-107](), [decompilers/d2d_ida/d2d_ida/server.py:41-88]()

---

## Thread Synchronization

IDA's architecture requires that all database read/write operations occur in the main application thread. The server runs in a daemon thread, so all IDA API calls must be synchronized using `idaapi.execute_sync()`.

### Synchronization Decorators

```mermaid
graph LR
    ServerMethod["Server Method<br/>(Background Thread)"]
    Decorator["@execute_read<br/>or @execute_write<br/>or @execute_ui"]
    SyncWrapper["execute_sync()<br/>Function Wrapper"]
    MainThread["Main Thread<br/>Execution"]
    IDADatabase["IDA Database<br/>Access"]
    
    ServerMethod -->|"decorated by"| Decorator
    Decorator -->|"wraps with"| SyncWrapper
    SyncWrapper -->|"checks thread"| IsMain{{"is_mainthread()?"}}
    IsMain -->|"yes"| DirectCall["Direct Call"]
    IsMain -->|"no"| QueueSync["idaapi.execute_sync()"]
    QueueSync --> MainThread
    DirectCall --> IDADatabase
    MainThread --> IDADatabase
```

**Description:** The synchronization mechanism checks if the current thread is the main thread using `is_mainthread()` [decompilers/d2d_ida/d2d_ida/server.py:41-45](). If already in the main thread, the function executes directly. Otherwise, it queues the operation via `idaapi.execute_sync()` with the appropriate flags: `MFF_READ` for read operations, `MFF_WRITE` for write operations, or `MFF_FAST` for UI updates [decompilers/d2d_ida/d2d_ida/server.py:78-87](). The wrapper uses a closure to capture return values from the synchronized execution [decompilers/d2d_ida/d2d_ida/server.py:48-75]().

| Decorator | Sync Type | Usage |
|-----------|-----------|-------|
| `@execute_read` | `MFF_READ` | Read-only database queries (decompilation, function data) |
| `@execute_write` | `MFF_WRITE` | Database modifications (not used in current implementation) |
| `@execute_ui` | `MFF_FAST` | UI operations (focus address) |

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:41-88]()

---

## Server Implementation

The `IDADecompilerServer` class implements the standard XML-RPC API defined by the server template (see [Server API Methods](#6.1)). All public methods are exposed via the XML-RPC server.

### Core Server Methods

```mermaid
graph TB
    subgraph "Decompilation"
        decompile["decompile(addr)<br/>@execute_read"]
        decompile_steps["1. get_func(addr)<br/>2. ida_hexrays.decompile()<br/>3. find_closest_addr()<br/>4. find_item_coords()<br/>5. get_pseudocode()"]
        decompile --> decompile_steps
    end
    
    subgraph "Function Data"
        func_data["function_data(addr)<br/>@execute_read"]
        func_data_steps["1. get_func(addr)<br/>2. ida_hexrays.decompile()<br/>3. Extract lvars<br/>4. Classify stack/reg vars"]
        func_data --> func_data_steps
    end
    
    subgraph "Headers Cache"
        func_headers["function_headers()<br/>@execute_read"]
        func_headers_check{{"Cache Hit?"}}
        func_headers --> func_headers_check
        func_headers_check -->|"yes"| return_cache["Return Cached"]
        func_headers_check -->|"no"| compute["Iterate Functions()<br/>Filter FUNC_LIB<br/>Filter .plt/@"]
    end
    
    subgraph "Globals Cache"
        global_vars["global_vars()<br/>@execute_read"]
        global_vars_check{{"Cache Hit?"}}
        global_vars --> global_vars_check
        global_vars_check -->|"yes"| return_cache2["Return Cached"]
        global_vars_check -->|"no"| compute2["Scan .data/.bss<br/>Find XrefsTo()<br/>Get names"]
    end
```

**Description:** The server provides four main decompilation-related methods. The `decompile()` method retrieves a function's decompilation, locates the line corresponding to the given address, and returns the full pseudocode with the current line number [decompilers/d2d_ida/d2d_ida/server.py:121-165](). The `function_data()` method decompiles a function and extracts local variables, classifying them as stack variables (with offsets from RSP) or register variables [decompilers/d2d_ida/d2d_ida/server.py:167-220](). Both `function_headers()` and `global_vars()` use caching: they compute the data once on first call and return cached results thereafter [decompilers/d2d_ida/d2d_ida/server.py:222-281]().

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:121-281]()

### Address Rebasing

The server maintains a `_base_addr` field storing IDA's image base address. All incoming addresses are rebased up from the debugger's address space, and all outgoing addresses are rebased down for consistency.

```python
# From decompilers/d2d_ida/d2d_ida/server.py:108-118
def rebase_addr(self, addr, down=False):
    if self._base_addr is None:
        self._base_addr = idaapi.get_imagebase()
    
    rebased = addr
    if down:
        rebased -= self._base_addr
    elif addr < self._base_addr:
        rebased += self._base_addr
    
    return rebased
```

This method is called at the entry point of methods like `decompile()` and `function_data()` to rebase incoming addresses up [decompilers/d2d_ida/d2d_ida/server.py:123](), and when returning addresses in `function_headers()` and `global_vars()` to rebase them down [decompilers/d2d_ida/d2d_ida/server.py:243](), [decompilers/d2d_ida/d2d_ida/server.py:276]().

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:108-118]()

### Variable Extraction

The `function_data()` method extracts local variables from the Hex-Rays decompilation result:

| Variable Type | Detection | Data Extracted |
|---------------|-----------|----------------|
| **Stack Variables** | `var.is_stk_var()` | `name`, `type`, `from_sp` (offset from RSP) |
| **Register Variables** | `var.is_reg_var()` | `name`, `type`, `reg_name` (register name) |

The extraction iterates over `cfunc.lvars` (local variables) and checks each variable's storage location [decompilers/d2d_ida/d2d_ida/server.py:191-215](). Stack variables provide their offset from RSP via `var.location.stkoff()`, while register variables provide their register number which is converted to a register name using `idaapi.get_mreg_name()`.

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:167-220]()

---

## Plugin UI and Configuration

The plugin provides a PyQt5 configuration dialog for starting the server.

### Plugin Entry Point

```mermaid
graph LR
    IDAMenu["IDA Menu:<br/>'Decomp2DBG: configure'"]
    Hotkey["Hotkey:<br/>Ctrl-Shift-D"]
    Plugin["Decomp2DBGPlugin"]
    Init["init()<br/>Returns PLUGIN_KEEP"]
    Run["run(arg)"]
    Dialog["ConfigDialog"]
    
    IDAMenu -->|"triggers"| Plugin
    Hotkey -->|"triggers"| Plugin
    Plugin --> Init
    Plugin --> Run
    Run --> Dialog
```

**Description:** The `Decomp2DBGPlugin` class extends `idaapi.plugin_t` and is registered with IDA [decompilers/d2d_ida/d2d_ida/plugin.py:176-201](). It defines `wanted_name = "Decomp2DBG: configure"` for the menu entry and `wanted_hotkey = "Ctrl-Shift-D"` for keyboard activation. The `init()` method returns `PLUGIN_KEEP` to keep the plugin loaded, and `run()` opens the configuration dialog.

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:176-201]()

### Configuration Dialog

The `ConfigDialog` class is a PyQt5 dialog that collects the host and port for the XML-RPC server:

```mermaid
graph TB
    Dialog["ConfigDialog"]
    Layout["QVBoxLayout"]
    Grid["QGridLayout"]
    
    HostLabel["QLabel: 'Host'"]
    HostEdit["QLineEdit<br/>Default: 'localhost'"]
    
    PortLabel["QLabel: 'Port'"]
    PortEdit["QLineEdit<br/>Default: '3662'"]
    
    ButtonLayout["QHBoxLayout"]
    OKButton["QPushButton: 'OK'"]
    CancelButton["QPushButton: 'Cancel'"]
    
    Dialog --> Layout
    Layout --> Grid
    Layout --> ButtonLayout
    
    Grid --> HostLabel
    Grid --> HostEdit
    Grid --> PortLabel
    Grid --> PortEdit
    
    ButtonLayout --> OKButton
    ButtonLayout --> CancelButton
    
    OKButton -->|"clicked"| Validate["Validate Input"]
    Validate --> CreateServer["IDADecompilerServer()"]
    CreateServer --> StartThread["threading.Thread<br/>(daemon=True)"]
    StartThread --> HookDB["change_hook.hook()"]
```

**Description:** The dialog layout is defined in `_init_widgets()` [decompilers/d2d_ida/d2d_ida/plugin.py:84-119](). When the user clicks OK, `_on_ok_clicked()` validates the input, creates an `IDADecompilerServer` instance, starts it in a daemon thread, and activates the IDB hooks [decompilers/d2d_ida/d2d_ida/plugin.py:125-155]().

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:71-158]()

---

## Caching Strategy

The server maintains a cache dictionary with two keys: `"function_headers"` and `"global_vars"` [decompilers/d2d_ida/d2d_ida/server.py:98-101](). Both are initialized to `None` and populated on first access.

### Cache Initialization

```mermaid
sequenceDiagram
    participant Constructor as "__init__()"
    participant FuncHeaders as "function_headers()"
    participant GlobalVars as "global_vars()"
    participant Cache as "self.cache"
    
    Constructor->>FuncHeaders: Initial call
    FuncHeaders->>Cache: Check cache["function_headers"]
    Cache-->>FuncHeaders: None (cache miss)
    FuncHeaders->>FuncHeaders: Iterate Functions()
    FuncHeaders->>Cache: Store result
    FuncHeaders-->>Constructor: Return headers
    
    Constructor->>GlobalVars: Initial call
    GlobalVars->>Cache: Check cache["global_vars"]
    Cache-->>GlobalVars: None (cache miss)
    GlobalVars->>GlobalVars: Scan .data/.bss segments
    GlobalVars->>Cache: Store result
    GlobalVars-->>Constructor: Return globals
```

**Description:** The constructor calls `function_headers()` and `global_vars()` once during initialization [decompilers/d2d_ida/d2d_ida/server.py:105-106](). Each method checks if the cache is populated; if not, it computes the data and stores it in the cache. Subsequent calls return the cached data immediately [decompilers/d2d_ida/d2d_ida/server.py:224-227](), [decompilers/d2d_ida/d2d_ida/server.py:253-256]().

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:94-107](), [decompilers/d2d_ida/d2d_ida/server.py:222-281]()

### Function Headers Cache

The `function_headers()` method builds a dictionary mapping rebased addresses to function metadata:

```python
# From decompilers/d2d_ida/d2d_ida/server.py:231-246
for f_addr in idautils.Functions():
    # Exclude library functions
    if not ((idc.get_func_flags(f_addr) & idc.FUNC_LIB) == idc.FUNC_LIB):
        func_name = ida_funcs.get_func_name(f_addr)
        # Skip .plt, .got, and imported functions
        if func_name.startswith(".") or "@" in func_name:
            continue
        
        func_size = ida_funcs.get_func(f_addr).size()
        resp[str(self.rebase_addr(f_addr, down=True))] = {
            "name": func_name,
            "size": func_size
        }
```

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:222-249]()

### Global Variables Cache

The `global_vars()` method scans the `.data` and `.bss` segments for named addresses with cross-references:

```python
# From decompilers/d2d_ida/d2d_ida/server.py:259-278
known_segs = [".data", ".bss"]
for seg_name in known_segs:
    seg = idaapi.get_segm_by_name(seg_name)
    if not seg:
        continue
    
    for seg_ea in range(seg.start_ea, seg.end_ea):
        xrefs = idautils.XrefsTo(seg_ea)
        try:
            next(xrefs)  # Check if any xrefs exist
        except StopIteration:
            continue
        
        name = idaapi.get_name(seg_ea)
        if not name:
            continue
        
        resp[str(self.rebase_addr(seg_ea, down=True))] = {"name": name}
```

This approach filters out addresses without references, reducing noise in the symbol table.

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:251-281]()

---

## IDB Hooks and Cache Updates

The `IDBHooks` class monitors IDA database changes to keep the cache synchronized with user edits.

```mermaid
graph TB
    IDBHooks["IDBHooks<br/>(ida_idp.IDB_Hooks)"]
    renamed["renamed(ea, new_name, local_name)"]
    
    renamed --> TypeCheck{{"is_type_change_on_ea(ea)?"}}
    TypeCheck -->|"yes (struct/enum)"| Return1["return 0 (ignore)"]
    TypeCheck -->|"no"| FuncCheck{{"get_func(ea) exists?"}}
    
    FuncCheck -->|"yes, is func.start_ea"| UpdateFuncCache["cache['function_headers'][ea]['name'] = new_name"]
    FuncCheck -->|"no"| GlobalCheck["Try update cache['global_vars'][ea]['name']"]
    
    IDBHooks --> renamed
```

**Description:** The `renamed()` hook is called whenever a database item is renamed [decompilers/d2d_ida/d2d_ida/plugin.py:47-64](). It first checks if the rename is for a type (struct, enum) using `is_type_change_on_ea()` and ignores those [decompilers/d2d_ida/d2d_ida/plugin.py:39-45](). For function renames, it checks if the address is a function start address and updates the function_headers cache [decompilers/d2d_ida/d2d_ida/plugin.py:51-55](). For other renames, it attempts to update the global_vars cache, catching `KeyError` if the address isn't in the cache [decompilers/d2d_ida/d2d_ida/plugin.py:57-62]().

### Version Compatibility

The `is_new_type_system()` method detects IDA versions ≥ 8.4 which introduced a new type system [decompilers/d2d_ida/d2d_ida/plugin.py:34-37](). In the new type system, type changes don't trigger the `renamed()` hook with an EA, so the type change check returns `False` [decompilers/d2d_ida/d2d_ida/plugin.py:43-45]().

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:29-64]()

---

## Additional API Methods

The server implements several auxiliary methods required by the server template:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `structs()` | `dict` | Returns structure definitions with member types [decompilers/d2d_ida/d2d_ida/server.py:283-306]() |
| `breakpoints()` | `dict` | Returns empty dict (not implemented) [decompilers/d2d_ida/d2d_ida/server.py:308-310]() |
| `binary_path()` | `str` | Returns filesystem path via `ida_nalt.get_input_file_path()` [decompilers/d2d_ida/d2d_ida/server.py:312-317]() |
| `versions()` | `dict` | Returns IDA version, Python version, and Hex-Rays version [decompilers/d2d_ida/d2d_ida/server.py:319-334]() |
| `focus_address(addr)` | `bool` | Jumps to address in IDA GUI using `ida_kernwin.jumpto()` [decompilers/d2d_ida/d2d_ida/server.py:336-348]() |
| `ping()` | `bool` | Returns `True` for connection testing [decompilers/d2d_ida/d2d_ida/server.py:354-355]() |

### Structure Extraction

The `structs()` method iterates over all structures using `idaapi.get_struc_qty()` and `idaapi.get_struc_by_idx()`, extracting member names, types, and sizes:

```python
# From decompilers/d2d_ida/d2d_ida/server.py:286-303
for i in range(idaapi.get_struc_qty()):
    struct_id = idaapi.get_struc_by_idx(i)
    struct = idaapi.get_struc(struct_id)
    
    for member in struct.members:
        tif = idaapi.tinfo_t()
        if idaapi.get_member_tinfo(tif, member):
            member_info["type"] = tif.__str__()
        member_info["size"] = tif.get_size()
```

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:283-355]()

---

## XML-RPC Server Lifecycle

The server uses Python's `SimpleXMLRPCServer` with a custom request handler:

```mermaid
sequenceDiagram
    participant Dialog as "ConfigDialog"
    participant Thread as "Daemon Thread"
    participant Server as "IDADecompilerServer"
    participant XMLRPC as "SimpleXMLRPCServer"
    participant Client as "GDB Client"
    
    Dialog->>Server: __init__()
    Dialog->>Thread: threading.Thread(target=start_xmlrpc_server)
    Thread->>Server: start_xmlrpc_server(host, port)
    Server->>XMLRPC: SimpleXMLRPCServer((host, port))
    Server->>XMLRPC: register_function(decompile)
    Server->>XMLRPC: register_function(function_headers)
    Server->>XMLRPC: register_function(function_data)
    Server->>XMLRPC: register_function(global_vars)
    Server->>XMLRPC: register_function(structs)
    Server->>XMLRPC: register_function(breakpoints)
    Server->>XMLRPC: register_function(binary_path)
    Server->>XMLRPC: register_function(versions)
    Server->>XMLRPC: register_function(focus_address)
    Server->>XMLRPC: register_function(ping)
    
    loop Forever
        XMLRPC->>XMLRPC: handle_request()
        Client->>XMLRPC: RPC call
        XMLRPC->>Server: Method call
        Server-->>XMLRPC: Response
        XMLRPC-->>Client: XML-RPC response
    end
```

**Description:** The `start_xmlrpc_server()` method creates a `SimpleXMLRPCServer` with a custom `RequestHandler` [decompilers/d2d_ida/d2d_ida/server.py:29-30](), [decompilers/d2d_ida/d2d_ida/server.py:365-370](). It registers all 10 server methods and enters an infinite loop calling `handle_request()` [decompilers/d2d_ida/d2d_ida/server.py:371-384](). The server is configured with `logRequests=False` for cleaner output and `allow_none=True` to permit `None` values in responses.

**Sources:** [decompilers/d2d_ida/d2d_ida/server.py:357-384]()

---

## Requirements and Compatibility

| Requirement | Minimum Version | Notes |
|-------------|-----------------|-------|
| **IDA Pro** | 7.0 | Tested through 8.4+ |
| **Hex-Rays Decompiler** | Required | Decompilation will fail without Hex-Rays plugin |
| **Python** | 3.x | IDA 7.4+ uses Python 3 |
| **PyQt5** | Bundled with IDA | Used for configuration dialog |

The server automatically detects IDA and Hex-Rays versions via `idaapi.get_kernel_version()` and `idaapi.get_hexrays_version()` [decompilers/d2d_ida/d2d_ida/server.py:328-332](). Version-specific behavior is implemented in `IDBHooks.is_new_type_system()` for compatibility with IDA 8.4's type system changes [decompilers/d2d_ida/d2d_ida/plugin.py:34-37]().

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:18](), [decompilers/d2d_ida/d2d_ida/plugin.py:34-37](), [decompilers/d2d_ida/d2d_ida/server.py:319-334]()

---

