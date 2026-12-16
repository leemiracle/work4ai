<!-- source: DeepWiki mcp.deepwiki.com · repo mahaloz/decomp2dbg · page 8 Binary Ninja Integration · fetched 2026-11-16 -->

# Binary Ninja Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompilers/d2d_binja/d2d_binja.py](decompilers/d2d_binja/d2d_binja.py)
- [decompilers/d2d_binja/server.py](decompilers/d2d_binja/server.py)

</details>



## Purpose and Scope

This page provides a complete guide to the Binary Ninja integration in decomp2dbg. It covers the server implementation (`BinjaDecompilerServer`), the plugin UI (`BinjaPlugin`), and Binary Ninja-specific features such as HLIL decompilation, real-time cache synchronization via notification hooks, and address rebasing.

For general decompiler server interface specifications, see [Decompiler Server Interface](#6). For installation instructions, see [Installing Decompiler Plugins](#2.2). For details on the client-server communication protocol, see [XML-RPC Communication](#4.2).

---

## Architecture Overview

The Binary Ninja integration consists of two primary components: the server implementation that exposes decompilation APIs via XML-RPC, and the plugin UI that allows users to configure and start the server from within Binary Ninja.

### Component Architecture

```mermaid
graph TB
    subgraph "Binary Ninja Process"
        BV["BinaryView<br/>(bv)"]
        
        subgraph "Plugin Layer"
            BinjaPlugin["BinjaPlugin<br/>(d2d_binja.py:127-151)"]
            ConfigDialog["ConfigDialog<br/>(d2d_binja.py:38-121)"]
        end
        
        subgraph "Server Layer"
            Server["BinjaDecompilerServer<br/>(server.py:34-278)"]
            Cache["Cache Dictionary<br/>function_headers<br/>global_vars"]
            DataNotif["DataNotification<br/>(server.py:13-23)"]
        end
        
        subgraph "Binary Ninja APIs"
            HLIL["HLIL<br/>(func.hlil)"]
            StackLayout["Stack Layout<br/>(func.stack_layout)"]
            DataVars["Data Variables<br/>(bv.data_vars)"]
            Symbols["Symbols<br/>(bv.get_symbol_at)"]
        end
        
        XMLRPC["XML-RPC Server<br/>SimpleXMLRPCServer<br/>Port 3662"]
    end
    
    Network["Network<br/>TCP Connection"]
    GDBClient["GDB Client<br/>(debugger side)"]
    
    BinjaPlugin --> ConfigDialog
    ConfigDialog -->|"creates in thread"| Server
    
    Server --> Cache
    Server --> BV
    Server --> HLIL
    Server --> StackLayout
    Server --> DataVars
    Server --> Symbols
    
    BV -->|"registers"| DataNotif
    DataNotif -->|"updates"| Cache
    
    Server --> XMLRPC
    XMLRPC <--> Network
    Network <--> GDBClient
```

**Sources**: [decompilers/d2d_binja/server.py:34-278](), [decompilers/d2d_binja/d2d_binja.py:127-151]()

---

## Core Components

### BinjaDecompilerServer

The `BinjaDecompilerServer` class implements the standard decomp2dbg server API using Binary Ninja's Python API. It is initialized with a `BinaryView` object and optional host/port configuration.

| Component | Location | Responsibility |
|-----------|----------|----------------|
| `BinjaDecompilerServer` | [server.py:34-278]() | Main server class implementing XML-RPC API |
| `DataNotification` | [server.py:13-23]() | Hook for real-time cache synchronization |
| `ConfigDialog` | [d2d_binja.py:38-121]() | Qt-based configuration dialog |
| `BinjaPlugin` | [d2d_binja.py:127-151]() | Plugin initialization and menu registration |

**Initialization Sequence**:

```mermaid
sequenceDiagram
    participant User
    participant BinjaPlugin
    participant ConfigDialog
    participant Server as BinjaDecompilerServer
    participant Cache
    participant DataNotif as DataNotification
    participant BV as BinaryView
    
    User->>BinjaPlugin: Ctrl+Shift+D or Tools menu
    BinjaPlugin->>ConfigDialog: _launch_config()
    ConfigDialog->>User: Display host/port dialog
    User->>ConfigDialog: Enter host:port, click OK
    
    ConfigDialog->>Server: __init__(bv, host, port)
    Server->>Cache: Initialize cache dict
    Server->>Server: function_headers()
    Server->>Server: global_vars()
    Note over Server: Pre-populate cache
    
    Server->>DataNotif: __init__(bv, server)
    Server->>BV: register_notification(DataNotif)
    Note over DataNotif,BV: Hook registered for symbol updates
    
    ConfigDialog->>Server: start_xmlrpc_server() in thread
    Server->>Server: Register RPC functions
    Note over Server: Server enters request loop
```

**Sources**: [decompilers/d2d_binja/server.py:34-56](), [decompilers/d2d_binja/d2d_binja.py:92-118]()

---

## Server API Implementation

The Binary Ninja server implements all required XML-RPC methods defined in the server template. Below is a summary of the key methods:

### API Methods Table

| Method | Return Type | Description | Location |
|--------|-------------|-------------|----------|
| `decompile(addr)` | `dict` | Returns HLIL decompilation with current line | [server.py:70-99]() |
| `function_data(addr)` | `dict` | Returns stack and register variables | [server.py:101-146]() |
| `function_headers()` | `dict` | Returns all function addresses, names, sizes | [server.py:148-167]() |
| `global_vars()` | `dict` | Returns all global variable addresses and names | [server.py:169-185]() |
| `structs()` | `dict` | Returns structure definitions (stub) | [server.py:187-204]() |
| `breakpoints()` | `dict` | Returns breakpoints (stub) | [server.py:206-208]() |
| `binary_path()` | `str` | Returns filesystem path of binary | [server.py:210-214]() |
| `versions()` | `dict` | Returns decompiler version info | [server.py:216-228]() |
| `focus_address(addr)` | `bool` | Navigates GUI to address | [server.py:230-241]() |
| `ping()` | `bool` | Connection health check | [server.py:247-248]() |

**Sources**: [decompilers/d2d_binja/server.py:70-248]()

### Decompilation Method

The `decompile()` method is the core API that returns HLIL decompilation and identifies the current execution line:

```mermaid
graph TB
    Request["decompile(addr)"]
    Rebase["_rebase_addr(addr)"]
    GetFunc["bv.get_functions_containing(addr)"]
    CheckFunc{"Function exists?"}
    
    GetHLIL["func.hlil"]
    SplitLines["str(hlil).split()"]
    
    FindLine["func.get_low_level_il_at(addr).hlils"]
    CheckLines{"HLIL lines exist?"}
    CalcBest["min(lines, key=lambda l: abs(l.address - addr))"]
    UseLast["Use _last_line"]
    
    Response["Return dict:<br/>decompilation<br/>curr_line<br/>func_name"]
    
    Request --> Rebase
    Rebase --> GetFunc
    GetFunc --> CheckFunc
    CheckFunc -->|No| Response
    CheckFunc -->|Yes| GetHLIL
    GetHLIL --> SplitLines
    SplitLines --> FindLine
    FindLine --> CheckLines
    CheckLines -->|Yes| CalcBest
    CheckLines -->|No| UseLast
    CalcBest --> Response
    UseLast --> Response
```

**Key Implementation Details**:
- Uses `func.hlil` to get High-Level IL representation [server.py:82]()
- Finds closest HLIL line by comparing addresses [server.py:90-95]()
- Caches last line as fallback when exact match unavailable [server.py:98]()
- Returns line index via `instr_index` property [server.py:97]()

**Sources**: [decompilers/d2d_binja/server.py:70-99]()

---

## Caching and Notification System

Binary Ninja's server implements a two-tiered caching strategy: initial bulk caching during initialization, and real-time cache updates via notification hooks.

### Cache Structure

```mermaid
graph LR
    Cache["self.cache = dict"]
    FuncHeaders["function_headers<br/>{addr: {name, size}}"]
    GlobalVars["global_vars<br/>{addr: {name}}"]
    
    Cache --> FuncHeaders
    Cache --> GlobalVars
    
    Init["Server __init__"]
    Populate["Pre-populate on startup"]
    
    Init -->|"function_headers()"| FuncHeaders
    Init -->|"global_vars()"| GlobalVars
```

The cache is initialized as a dictionary with two keys [server.py:44-47]():
- `"function_headers"`: Maps rebased addresses to function metadata
- `"global_vars"`: Maps rebased addresses to global variable names

**Sources**: [decompilers/d2d_binja/server.py:44-51]()

### DataNotification Hook

The `DataNotification` class extends `BinaryDataNotification` to receive real-time updates when symbols change in Binary Ninja:

```mermaid
graph TB
    User["User renames symbol<br/>in Binary Ninja"]
    BV["BinaryView"]
    Hook["DataNotification.symbol_updated()"]
    CheckType{"Symbol type?"}
    
    UpdateFunc["Update cache['function_headers']<br/>[addr]['name']"]
    UpdateGlobal["Update cache['global_vars']<br/>[addr]['name']"]
    
    User --> BV
    BV -->|"notification"| Hook
    Hook --> CheckType
    CheckType -->|"FunctionSymbol"| UpdateFunc
    CheckType -->|"DataSymbol"| UpdateGlobal
```

**Implementation Details**:
- Registered during server initialization [server.py:54-55]()
- Receives `symbol_updated()` callback [server.py:19-23]()
- Distinguishes `FunctionSymbol` from `DataSymbol` [server.py:20-23]()
- Directly updates cache without invalidation [server.py:21, 23]()

This design ensures the GDB client always receives current symbol names without requiring cache invalidation or full regeneration.

**Sources**: [decompilers/d2d_binja/server.py:13-55]()

---

## Address Rebasing

Binary Ninja requires address translation for PIE binaries and shared libraries. The `_rebase_addr()` method handles bidirectional address conversion.

### Rebasing Logic

```mermaid
graph TB
    Input["_rebase_addr(addr, rebase_down)"]
    GetBase["base = bv.start"]
    CheckDirection{"rebase_down?"}
    
    SubtractBase["rebased_addr = addr - base"]
    CheckLow{"addr < base?"}
    AddBase["rebased_addr = addr + base"]
    NoChange["rebased_addr = addr"]
    
    Return["return rebased_addr"]
    
    Input --> GetBase
    GetBase --> CheckDirection
    CheckDirection -->|"True"| SubtractBase
    CheckDirection -->|"False"| CheckLow
    CheckLow -->|"Yes"| AddBase
    CheckLow -->|"No"| NoChange
    SubtractBase --> Return
    AddBase --> Return
    NoChange --> Return
```

**Usage Patterns**:
| Direction | Use Case | Code Location |
|-----------|----------|---------------|
| Up (default) | Convert GDB addr → Binja addr | [server.py:76, 111, 239]() |
| Down (`rebase_down=True`) | Convert Binja addr → GDB addr | [server.py:161, 180]() |

The method uses `bv.start` as the base address [server.py:58](), which represents Binary Ninja's image base for the binary.

**Sources**: [decompilers/d2d_binja/server.py:57-64]()

---

## Variable Extraction

The `function_data()` method extracts both stack and register variables from Binary Ninja's analysis.

### Stack Variables

Stack variables are extracted from `func.stack_layout` [server.py:120]():

```python
{
    "name": stack_var.name,
    "type": str(stack_var.type),
    "from_sp": None,
    "from_frame": str(-stack_var.storage)
}
```

**Key Points**:
- Binary Ninja provides offsets from frame pointer [server.py:122-123]()
- Offset values are negative, so they're flipped [server.py:128]()
- `from_sp` is not provided by Binary Ninja [server.py:127]()

### Register Variables

Register variables are filtered from `func.vars` [server.py:133-141]():

```python
{
    "name": var.name,
    "type": str(var.type),
    "reg_name": self.bv.arch.get_reg_name(var.storage)
}
```

Only variables with `RegisterVariableSourceType` and non-empty names are included [server.py:134-135]().

**Sources**: [decompilers/d2d_binja/server.py:101-146]()

---

## Plugin UI

The plugin provides a Qt-based configuration dialog for starting the server.

### Configuration Dialog

```mermaid
graph TB
    Menu["Tools/Plugins Menu<br/>'decomp2dbg'"]
    Shortcut["Ctrl+Shift+D"]
    
    Action["UIAction<br/>'decomp2dbg: Configure...'"]
    Handler["_launch_config()"]
    Dialog["ConfigDialog"]
    
    subgraph "Dialog Widgets"
        HostInput["QLineEdit<br/>default: 'localhost'"]
        PortInput["QLineEdit<br/>default: '3662'"]
        OKButton["OK Button"]
        CancelButton["Cancel Button"]
    end
    
    OKHandler["_on_ok_clicked()"]
    Validate["Validate host/port"]
    CreateServer["BinjaDecompilerServer(bv)"]
    StartThread["threading.Thread<br/>daemon=True"]
    
    Menu --> Action
    Shortcut --> Action
    Action --> Handler
    Handler --> Dialog
    
    Dialog --> HostInput
    Dialog --> PortInput
    Dialog --> OKButton
    Dialog --> CancelButton
    
    OKButton --> OKHandler
    OKHandler --> Validate
    Validate --> CreateServer
    CreateServer --> StartThread
```

**Implementation Details**:
- Dialog uses PySide2/PySide6 depending on availability [d2d_binja.py:13-21]()
- Default values: `localhost:3662` [d2d_binja.py:57, 66]()
- Server runs in daemon thread to avoid blocking GUI [d2d_binja.py:109-110]()
- Menu location adapts based on Binary Ninja version [d2d_binja.py:140]()

**Sources**: [decompilers/d2d_binja/d2d_binja.py:38-149]()

### Plugin Registration

The `BinjaPlugin` class handles plugin initialization [d2d_binja.py:127-151]():

1. Registers UIAction with keyboard shortcut [d2d_binja.py:135]()
2. Binds action to handler [d2d_binja.py:136-138]()
3. Adds menu item to appropriate location [d2d_binja.py:140-141]()

The plugin instance is created at module level, triggering automatic initialization when Binary Ninja loads the plugin [d2d_binja.py:151]().

**Sources**: [decompilers/d2d_binja/d2d_binja.py:127-151]()

---

## Binary Ninja-Specific Features

### HLIL Integration

Binary Ninja uses High-Level Intermediate Language (HLIL) for decompilation, accessed via `func.hlil` [server.py:82](). The HLIL provides:

- **Structured representation**: Instructions organized hierarchically
- **Line mapping**: Each HLIL instruction has an `instr_index` [server.py:97]()
- **Address correspondence**: HLIL instructions map to native addresses via `get_low_level_il_at()` [server.py:90]()

The server converts HLIL to string format using `str(func.hlil).split("\n")` [server.py:82]() for transmission to the GDB client.

### GUI Navigation

The `focus_address()` method enables bidirectional integration by allowing the debugger to control Binary Ninja's UI:

```python
def focus_address(self, addr: int) -> bool:
    addr = self._rebase_addr(addr)
    self.bv.navigate(self.bv.view, addr)
    return True
```

This allows the GDB client to request that Binary Ninja navigate to a specific address when execution stops [server.py:230-241]().

### Version Information

The `versions()` method returns Binary Ninja-specific version data [server.py:216-228]():

```python
{
    "name": "binaryninja",
    "version": binaryninja.core_version(),
    "python": sys.version
}
```

This enables version compatibility checks and debugging.

**Sources**: [decompilers/d2d_binja/server.py:82-241]()

---

## Installation and Usage

### Quick Start

1. **Install the plugin**: Use `decomp2dbg --install` or manually copy to Binary Ninja plugins directory
2. **Open binary** in Binary Ninja
3. **Launch server**: Press `Ctrl+Shift+D` or select `Tools/Plugins → decomp2dbg`
4. **Configure**: Enter host (`localhost`) and port (`3662`)
5. **Click OK**: Server starts in background thread
6. **Connect from GDB**: Run `decompiler connect binja` in GDB

For detailed installation instructions, see [Installing Decompiler Plugins](#2.2). For usage examples, see [Quick Start Guide](#3).

### Thread Safety

The Binary Ninja server implementation is thread-safe because:
- Server runs in dedicated daemon thread [d2d_binja.py:109-110]()
- All Binary Ninja API calls execute in server thread
- Cache updates from `DataNotification` are synchronized by Binary Ninja's notification system

Unlike IDA Pro (which requires `execute_sync` wrappers), Binary Ninja's Python API is designed for multi-threaded access.

**Sources**: [decompilers/d2d_binja/d2d_binja.py:109-110](), [decompilers/d2d_binja/server.py:13-23]()

---

## Limitations

The Binary Ninja integration has the following known limitations:

| Feature | Status | Notes |
|---------|--------|-------|
| Structure definitions | Stub implementation | `structs()` returns empty dict [server.py:187-204]() |
| Breakpoint synchronization | Stub implementation | `breakpoints()` returns empty dict [server.py:206-208]() |
| Stack pointer offsets | Not available | Binary Ninja only provides frame pointer offsets [server.py:127]() |

For comparison with other decompiler implementations, see [Feature Support Matrix](#1) in the architecture overview.

**Sources**: [decompilers/d2d_binja/server.py:187-208]()

---

