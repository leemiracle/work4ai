<!-- source: DeepWiki mcp.deepwiki.com · repo mahaloz/decomp2dbg · page 13 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp2dbg/__init__.py](decomp2dbg/__init__.py)
- [decompilers/d2d_ida/d2d_ida/plugin.py](decompilers/d2d_ida/d2d_ida/plugin.py)
- [decompilers/server_template.py](decompilers/server_template.py)

</details>



This document provides a comprehensive reference for all public APIs in the decomp2dbg system. It covers the interfaces exposed by both the debugger-side client components and the decompiler-side server components, along with utility functions used throughout the codebase.

This page serves as an entry point to the detailed API documentation. For specific API details, see:
- [Client API](#13.1) - Client-side classes and methods used in GDB
- [Server API](#13.2) - XML-RPC server interface implemented by all decompilers
- [Utility Functions](#13.3) - Helper functions for architecture detection, memory analysis, etc.

For architectural context on how these APIs fit into the overall system, see [Architecture Overview](#4).

## API Organization

The decomp2dbg API is divided into three main categories based on execution environment and purpose:

| API Category | Location | Primary Users | Communication Protocol |
|--------------|----------|---------------|----------------------|
| **Client API** | `decomp2dbg/clients/` | GDB, GEF, Pwndbg scripts | Internal Python calls |
| **Server API** | `decompilers/*/server.py` | IDA, Binja, Ghidra, angr | XML-RPC over TCP |
| **Utility API** | `decomp2dbg/clients/gdb_utils.py` | Client implementations | Internal Python calls |

### Client API

The client API consists of abstract base classes and concrete implementations for interfacing with debuggers. Key classes include:

- `DecompilerClient` - Abstract base class defining the core client interface
- `GDBClient` - Base implementation for vanilla GDB
- `GDBDecompilerClient` - Extended client with SymbolMapper and DecompilerPane
- `GEFClient` - GEF-specific client with context pane integration
- `PwndbgClient` - Pwndbg-specific client implementation

**Sources**: [decomp2dbg/__init__.py:4-5]()

### Server API

The server API defines a standardized XML-RPC interface that all decompiler plugins must implement. The interface includes 10 core methods for retrieving decompilation data, function metadata, variables, and controlling the decompiler GUI.

All server implementations extend the template defined in [decompilers/server_template.py:8-173]() and expose their methods via XML-RPC on port 3662 (default).

### Utility API

The utility API provides helper functions for:
- Architecture detection (`get_architecture`, `get_bits`)
- Memory analysis (`get_vmmap`, `get_remote_file`)
- Security feature detection (`checksec`)
- Remote debugging support (`is_remote`, `file_on_remote`)

## API Architecture

The following diagram illustrates the relationship between the main API components and their role in the client-server architecture:

```mermaid
graph TB
    subgraph "Client API - decomp2dbg.clients"
        DecompilerClient["DecompilerClient<br/>(Abstract Base)"]
        GDBClient["GDBClient<br/>(GDB Interface)"]
        GDBDecompilerClient["GDBDecompilerClient<br/>(Extended Features)"]
        GEFClient["GEFClient<br/>(GEF Integration)"]
        PwndbgClient["PwndbgClient<br/>(Pwndbg Integration)"]
        
        SymbolMapper["SymbolMapper<br/>(Native Symbol Injection)"]
        DecompilerPane["DecompilerPane<br/>(UI Display)"]
    end
    
    subgraph "Utility API - gdb_utils"
        Utils["gdb_utils module"]
        Utils --> Arch["get_architecture()"]
        Utils --> VM["get_vmmap()"]
        Utils --> Check["checksec()"]
        Utils --> Remote["is_remote()"]
    end
    
    subgraph "Server API - XML-RPC Interface"
        ServerTemplate["DecompilerServer<br/>(Template Interface)"]
        ServerTemplate --> Methods["10 Core Methods"]
        
        Methods --> M1["decompile(addr)"]
        Methods --> M2["function_data(addr)"]
        Methods --> M3["function_headers()"]
        Methods --> M4["global_vars()"]
        Methods --> M5["structs()"]
        Methods --> M6["breakpoints()"]
        Methods --> M7["binary_path()"]
        Methods --> M8["versions()"]
        Methods --> M9["focus_address(addr)"]
        Methods --> M10["ping()"]
    end
    
    subgraph "Implementations"
        IDAServer["IDADecompilerServer"]
        BNServer["BinjaDecompilerServer"]
        GhidraServer["D2DGhidraServerAPI"]
        AngrServer["AngrDecompilerServer"]
    end
    
    DecompilerClient --> GDBClient
    GDBClient --> GDBDecompilerClient
    GDBDecompilerClient --> GEFClient
    GDBDecompilerClient --> PwndbgClient
    
    GDBDecompilerClient --> SymbolMapper
    GDBDecompilerClient --> DecompilerPane
    GDBClient --> Utils
    
    GDBClient -.->|"XML-RPC Calls"| ServerTemplate
    
    ServerTemplate -.->|"implements"| IDAServer
    ServerTemplate -.->|"implements"| BNServer
    ServerTemplate -.->|"implements"| GhidraServer
    ServerTemplate -.->|"implements"| AngrServer
```

**Sources**: [decomp2dbg/__init__.py:4-5](), [decompilers/server_template.py:8-173]()

## Core API Concepts

### API Versioning

The system version is defined in [decomp2dbg/__init__.py:1]() and follows semantic versioning. The current version is accessible via:

```python
from decomp2dbg import __version__
```

Each decompiler server also reports its version information via the `versions()` method, which returns a dictionary containing:
- `name` - Decompiler name (e.g., "ida", "binja", "ghidra", "angr")
- `version` - Decompiler version
- `python` or `java` - Runtime version
- Additional decompiler-specific version fields

**Sources**: [decomp2dbg/__init__.py:1](), [decompilers/server_template.py:111-127]()

### Address Representation

All addresses in API calls are represented as integers, regardless of architecture:

- **Client → Server**: Addresses are sent as Python `int` types via XML-RPC
- **Server → Client**: Addresses are returned as dictionary keys (strings) for compatibility
- **String Keys**: When addresses are dictionary keys, they are stringified integers (e.g., `"3735928559"` for `0xdeadbeef`)

This convention ensures consistent behavior across 32-bit and 64-bit architectures and avoids XML-RPC integer overflow issues.

**Sources**: [decompilers/server_template.py:66-82]()

### Data Structure Conventions

#### Function Headers Format

```python
{
    "3735928559": {  # Address as string
        "name": "main",
        "size": 256
    }
}
```

#### Global Variables Format

```python
{
    "3735928559": {  # Address as string
        "name": "global_counter"
    }
}
```

#### Variable Data Format

```python
{
    "reg_vars": [
        {
            "name": "argc",
            "type": "int",
            "reg_name": "rdi"
        }
    ],
    "stack_vars": [
        {
            "name": "local_buf",
            "type": "char[256]",
            "from_sp": "16",    # Offset from stack pointer
            "from_frame": None  # Offset from frame pointer
        }
    ]
}
```

**Sources**: [decompilers/server_template.py:64-82](), [decompilers/server_template.py:33-62]()

## API Communication Patterns

The following sequence diagram illustrates a typical API interaction flow during a debugging session:

```mermaid
sequenceDiagram
    participant GDB as "GDB Session"
    participant Client as "GDBDecompilerClient"
    participant Utils as "gdb_utils"
    participant XMLRPC as "xmlrpc.client"
    participant Server as "DecompilerServer"
    
    Note over GDB,Server: Connection Phase
    
    GDB->>Client: "decompiler connect ida"
    Client->>Utils: "get_architecture()"
    Utils-->>Client: "x86-64"
    Client->>XMLRPC: "ServerProxy(host:port)"
    XMLRPC->>Server: "ping()"
    Server-->>XMLRPC: "True"
    XMLRPC-->>Client: "Connection successful"
    
    Note over GDB,Server: Symbol Synchronization Phase
    
    Client->>XMLRPC: "function_headers()"
    XMLRPC->>Server: "function_headers()"
    Server-->>XMLRPC: "{addr: {name, size}, ...}"
    XMLRPC-->>Client: "Function metadata"
    
    Client->>XMLRPC: "global_vars()"
    XMLRPC->>Server: "global_vars()"
    Server-->>XMLRPC: "{addr: {name}, ...}"
    XMLRPC-->>Client: "Global metadata"
    
    Client->>Client: "SymbolMapper.add_native_symbols()"
    Client->>GDB: "add-symbol-file commands"
    
    Note over GDB,Server: Runtime Decompilation Phase
    
    GDB->>Client: "Breakpoint hit at 0x401234"
    Client->>Utils: "get_vmmap()"
    Utils-->>Client: "Memory mappings"
    Client->>Client: "rebase_address(0x401234)"
    
    Client->>XMLRPC: "decompile(rebased_addr)"
    XMLRPC->>Server: "decompile(addr)"
    Server-->>XMLRPC: "{decompilation, curr_line, func_name}"
    XMLRPC-->>Client: "Decompiled code"
    
    Client->>XMLRPC: "function_data(rebased_addr)"
    XMLRPC->>Server: "function_data(addr)"
    Server-->>XMLRPC: "{stack_vars, reg_vars}"
    XMLRPC-->>Client: "Variable data"
    
    Client->>GDB: "Set convenience vars ($v0, $a1, ...)"
    Client->>Client: "DecompilerPane.render()"
    Client->>GDB: "Display decompilation"
```

**Sources**: [decompilers/server_template.py:17-173]()

## Threading and Synchronization

### Server-Side Threading

All decompiler servers run on a dedicated thread to avoid blocking the decompiler GUI. The XML-RPC server is started via [decompilers/server_template.py:145-172]() and handles requests in a loop:

```python
server = SimpleXMLRPCServer((host, port), ...)
while True:
    server.handle_request()
```

**IDA-Specific**: IDA requires special thread synchronization. All IDA API calls must be executed on the main thread using `idaapi.execute_sync()`. The IDA server implementation wraps all methods with this synchronization mechanism.

**Sources**: [decompilers/server_template.py:145-172](), [decompilers/d2d_ida/d2d_ida/plugin.py:143-149]()

### Client-Side Threading

The client runs in the GDB main thread and makes blocking XML-RPC calls. Network timeouts are handled at the XML-RPC transport layer.

## Error Handling Conventions

### Server Errors

When a server method encounters an error or cannot fulfill a request:

1. **Decompilation failures**: Return `None` for all fields in the response dictionary
2. **Invalid addresses**: Return empty or None-filled response structures
3. **Network errors**: Propagate exceptions to the XML-RPC layer
4. **Unimplemented features**: Return empty dictionaries or False

Example from [decompilers/server_template.py:17-31]():
```python
resp = {
    "decompilation": None,  # When decompilation fails
    "curr_line": None,
    "func_name": None
}
```

### Client Errors

Client implementations should:
- Check for `None` responses and handle gracefully
- Display user-friendly error messages in GDB
- Cache successful responses to minimize server requests
- Validate addresses before sending to server

## Server Method Categories

The server API methods can be categorized by their purpose:

| Category | Methods | Purpose | Frequency |
|----------|---------|---------|-----------|
| **Decompilation** | `decompile()`, `function_data()` | Retrieve decompilation and variable data | High (per breakpoint) |
| **Metadata** | `function_headers()`, `global_vars()`, `structs()` | Bulk symbol synchronization | Low (on connect) |
| **Control** | `focus_address()` | Bidirectional GUI control | Low (user-initiated) |
| **Information** | `binary_path()`, `versions()` | System information | Low (on connect) |
| **Health** | `ping()`, `breakpoints()` | Connection and status checks | Low (periodic) |

**Sources**: [decompilers/server_template.py:8-173]()

## Cache Management

Both client and server implementations use caching to improve performance:

### Server-Side Caching

Servers cache:
- Function headers (address → name, size)
- Global variables (address → name)
- Decompilation results (angr only)
- Type definitions (Ghidra has 8 distinct cache types)

Cache invalidation occurs via hooks that monitor decompiler database changes (e.g., IDA's `IDBHooks`, Binary Ninja's `DataNotification`).

**Example**: IDA cache update on rename from [decompilers/d2d_ida/d2d_ida/plugin.py:47-64]():
```python
def renamed(self, ea, new_name, local_name):
    ida_func = idaapi.get_func(ea)
    if ida_func and ida_func.start_ea == ea:
        decomp_server.cache["function_headers"][str(ea)]["name"] = new_name
```

### Client-Side Caching

The `SymbolMapper` caches generated ELF files and only regenerates when symbols change. The `DecompilerPane` caches the last displayed decompilation to avoid redundant refreshes.

**Sources**: [decompilers/d2d_ida/d2d_ida/plugin.py:47-64]()

## API Extension Points

### Adding Client Support for New Debuggers

To add support for a new debugger, extend `GDBClient` or `GDBDecompilerClient` and override:
- Connection handling methods
- UI display methods
- Debugger-specific utility functions

See [GEF Integration](#5.5) and [Pwndbg Integration](#5.6) for examples.

### Adding Server Support for New Decompilers

To add support for a new decompiler, implement the interface defined in [decompilers/server_template.py:8-173](). All 10 methods must be implemented, though some can return empty structures if unsupported. See [Adding a New Decompiler](#12.4) for details.

## XML-RPC Protocol Details

The system uses Python's `xmlrpc.server` and `xmlrpc.client` modules for communication:

- **Port**: 3662 (default, configurable)
- **Path**: `/RPC2` (standard XML-RPC path)
- **Features**: Introspection enabled, `allow_none=True` for nullable values
- **Logging**: Request logging disabled by default for performance

The RequestHandler configuration is defined in [decompilers/server_template.py:4-5]():
```python
class RequestHandler(SimpleXMLRPCRequestHandler):
    rpc_paths = ("/RPC2",)
```

**Sources**: [decompilers/server_template.py:1-6](), [decompilers/server_template.py:145-172]()

## Complete API Method Reference

The following table summarizes all public API methods across both client and server:

| Component | Method | Parameters | Returns | Description |
|-----------|--------|------------|---------|-------------|
| **Server** | `decompile` | `addr: int` | `dict` | Decompile function at address |
| **Server** | `function_data` | `addr: int` | `dict` | Get stack/register variables |
| **Server** | `function_headers` | - | `dict` | Get all function metadata |
| **Server** | `global_vars` | - | `dict` | Get all global variables |
| **Server** | `structs` | - | `dict` | Get structure definitions |
| **Server** | `breakpoints` | - | `dict` | Get breakpoint states |
| **Server** | `binary_path` | - | `str` | Get binary file path |
| **Server** | `versions` | - | `dict` | Get version information |
| **Server** | `focus_address` | `addr: int` | `bool` | Focus address in GUI |
| **Server** | `ping` | - | `bool` | Health check |
| **Client** | `connect` | `host, port` | `bool` | Establish connection |
| **Client** | `disconnect` | - | - | Close connection |
| **Client** | `decompile_context` | `addr` | - | Update decompilation display |
| **Utils** | `get_architecture` | - | `str` | Detect CPU architecture |
| **Utils** | `get_bits` | - | `int` | Get address width (32/64) |
| **Utils** | `get_vmmap` | - | `list` | Get memory mappings |
| **Utils** | `checksec` | - | `dict` | Analyze security features |
| **Utils** | `is_remote` | - | `bool` | Check if remote debugging |

For detailed parameter specifications and return value formats, see the individual subsections: [Client API](#13.1), [Server API](#13.2), and [Utility Functions](#13.3).

**Sources**: [decompilers/server_template.py:17-143](), [decomp2dbg/__init__.py:4-5]()

---

