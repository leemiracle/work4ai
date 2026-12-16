<!-- source: DeepWiki mcp.deepwiki.com · repo mahaloz/decomp2dbg · page 6 Decompiler Server Interface · fetched 2026-11-16 -->

# Decompiler Server Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompilers/server_template.py](decompilers/server_template.py)

</details>



## Purpose and Scope

This document describes the common XML-RPC API that all decompiler servers must implement. The `DecompilerServer` template class defines the contract that enables debugger clients to communicate with different decompilers through a unified interface. This standardized API allows the GDB client to work seamlessly with IDA Pro, Binary Ninja, Ghidra, and angr without requiring decompiler-specific client code.

For details on how the GDB client uses this interface, see [GDB Client Implementation](#5). For implementation guides for specific decompilers, see [IDA Pro Integration](#7), [Binary Ninja Integration](#8), [Ghidra Integration](#9), and [angr Integration](#10).

---

## Overview of the Interface

The decompiler server interface is defined as a template in [decompilers/server_template.py](). This file serves as both documentation and a reference implementation that all decompiler plugins must follow. The interface defines 10 core RPC methods that expose decompilation functionality, symbol information, and metadata to remote debugger clients.

```mermaid
graph TB
    Template["DecompilerServer<br/>(server_template.py)"]
    
    subgraph "Core API Methods"
        Decomp["decompile(addr)"]
        FuncData["function_data(addr)"]
        FuncHeaders["function_headers()"]
        Globals["global_vars()"]
        Structs["structs()"]
        Breakpoints["breakpoints()"]
        BinaryPath["binary_path()"]
        Versions["versions()"]
        Focus["focus_address(addr)"]
        Ping["ping()"]
    end
    
    subgraph "Server Implementations"
        IDA["IDADecompilerServer"]
        Binja["BinjaDecompilerServer"]
        Ghidra["D2DGhidraServerAPI"]
        Angr["AngrDecompilerServer"]
    end
    
    Template --> Decomp
    Template --> FuncData
    Template --> FuncHeaders
    Template --> Globals
    Template --> Structs
    Template --> Breakpoints
    Template --> BinaryPath
    Template --> Versions
    Template --> Focus
    Template --> Ping
    
    Template -.->|"implements"| IDA
    Template -.->|"implements"| Binja
    Template -.->|"implements"| Ghidra
    Template -.->|"implements"| Angr
```

**Sources:** [decompilers/server_template.py:1-173]()

---

## DecompilerServer Base Class

The `DecompilerServer` class provides the foundational structure for all decompiler server implementations. It defines the host and port configuration and contains stub implementations of all required API methods.

```mermaid
classDiagram
    class DecompilerServer {
        -host: str
        -port: int
        +__init__(host, port)
        +decompile(addr: int) dict
        +function_data(addr: int) dict
        +function_headers() dict
        +global_vars() dict
        +structs() dict
        +breakpoints() dict
        +binary_path() str
        +versions() dict
        +focus_address(addr: int) bool
        +ping() bool
        +start_xmlrpc_server(host, port) void
    }
    
    class IDADecompilerServer {
        +decompile(addr: int) dict
        +function_data(addr: int) dict
        +function_headers() dict
        +global_vars() dict
    }
    
    class BinjaDecompilerServer {
        +decompile(addr: int) dict
        +function_data(addr: int) dict
        +function_headers() dict
        +global_vars() dict
    }
    
    class D2DGhidraServerAPI {
        +decompile(addr: int) dict
        +function_data(addr: int) dict
        +function_headers() dict
        +global_vars() dict
        +structs() dict
    }
    
    class AngrDecompilerServer {
        +decompile(addr: int) dict
        +function_data(addr: int) dict
        +function_headers() dict
    }
    
    DecompilerServer <|-- IDADecompilerServer
    DecompilerServer <|-- BinjaDecompilerServer
    DecompilerServer <|-- D2DGhidraServerAPI
    DecompilerServer <|-- AngrDecompilerServer
```

The constructor accepts optional `host` and `port` parameters that can be overridden when starting the XML-RPC server [decompilers/server_template.py:9-11]().

**Sources:** [decompilers/server_template.py:8-11]()

---

## XML-RPC Server Setup

The decompiler server uses Python's `SimpleXMLRPCServer` to expose methods over the network. The `RequestHandler` class configures the RPC path, and the `start_xmlrpc_server` method initializes and runs the server.

```mermaid
graph LR
    Init["start_xmlrpc_server()<br/>called"]
    Create["SimpleXMLRPCServer<br/>created"]
    Register["Register all<br/>10 API methods"]
    Loop["server.handle_request()<br/>infinite loop"]
    
    Init --> Create
    Create --> Register
    Register --> Loop
    Loop --> Loop
```

The server setup process [decompilers/server_template.py:145-173]():

| Step | Action | Details |
|------|--------|---------|
| 1 | Create server | `SimpleXMLRPCServer((host, port), requestHandler=RequestHandler, logRequests=False, allow_none=True)` |
| 2 | Enable introspection | `server.register_introspection_functions()` allows clients to query available methods |
| 3 | Register methods | All 10 API methods are registered via `server.register_function()` |
| 4 | Start request loop | `server.handle_request()` processes one request at a time in an infinite loop |

The `RequestHandler` specifies the RPC path as `"/RPC2"` [decompilers/server_template.py:4-5](), which is the standard XML-RPC endpoint. The server is configured with `allow_none=True` to support Python `None` values in responses and `logRequests=False` to reduce noise.

**Sources:** [decompilers/server_template.py:1-6](), [decompilers/server_template.py:145-173]()

---

## API Method Categories

The 10 server methods fall into four functional categories:

```mermaid
graph TB
    subgraph "Decompilation Methods"
        D1["decompile(addr)"]
        D2["function_data(addr)"]
    end
    
    subgraph "Symbol Discovery"
        S1["function_headers()"]
        S2["global_vars()"]
        S3["structs()"]
    end
    
    subgraph "Metadata & Control"
        M1["binary_path()"]
        M2["versions()"]
        M3["focus_address(addr)"]
        M4["breakpoints()"]
    end
    
    subgraph "Health Check"
        H1["ping()"]
    end
```

### Decompilation Methods

These methods provide decompilation context for a specific address:

- **`decompile(addr: int)`** - Returns the decompiled source code for the function containing `addr`, along with the current line number and function name [decompilers/server_template.py:17-31]()
- **`function_data(addr: int)`** - Returns stack variables and register variables for the function at `addr` [decompilers/server_template.py:33-62]()

### Symbol Discovery Methods

These methods enable bulk symbol synchronization:

- **`function_headers()`** - Returns all known functions with their names, addresses, and sizes [decompilers/server_template.py:64-73]()
- **`global_vars()`** - Returns all global variables with their names and addresses [decompilers/server_template.py:75-82]()
- **`structs()`** - Returns structure definitions with member offsets and sizes [decompilers/server_template.py:84-95]()

### Metadata & Control Methods

These methods provide configuration and control capabilities:

- **`binary_path()`** - Returns the filesystem path of the binary being analyzed [decompilers/server_template.py:105-109]()
- **`versions()`** - Returns version information about the decompiler environment [decompilers/server_template.py:111-126]()
- **`focus_address(addr: int)`** - Instructs the decompiler GUI to navigate to the specified address [decompilers/server_template.py:128-136]()
- **`breakpoints()`** - Returns current breakpoint state (currently a stub returning empty dict) [decompilers/server_template.py:97-103]()

### Health Check

- **`ping()`** - Simple health check that always returns `True` [decompilers/server_template.py:142-143]()

Detailed documentation for each method's parameters and return values is provided in [Server API Methods](#6.1).

**Sources:** [decompilers/server_template.py:17-143]()

---

## Implementation Contract

Each decompiler server implementation must adhere to specific contracts for return data formats. The template defines the expected structure for each method's response.

### Method Signatures and Return Types

| Method | Parameters | Return Type | Required |
|--------|-----------|-------------|----------|
| `decompile` | `addr: int` | `dict[str, str\|int\|None]` | Yes |
| `function_data` | `addr: int` | `dict[str, list[dict]]` | Yes |
| `function_headers` | None | `dict[str, dict[str, str\|int]]` | Yes |
| `global_vars` | None | `dict[str, dict[str, str]]` | Yes |
| `structs` | None | `dict[str, dict]` | Optional |
| `breakpoints` | None | `dict[str, bool]` | Optional |
| `binary_path` | None | `str` | Yes |
| `versions` | None | `dict[str, str]` | Yes |
| `focus_address` | `addr: int` | `bool` | Optional |
| `ping` | None | `bool` | Yes |

### Dictionary Key Contracts

The response dictionaries use stringified integers as keys for addresses to ensure JSON serialization compatibility:

```mermaid
graph LR
    Address["Address<br/>0xdeadbeef"]
    Stringify["Convert to string<br/>'3735928559'"]
    DictKey["Use as dict key<br/>{'3735928559': {...}}"]
    
    Address --> Stringify
    Stringify --> DictKey
```

This convention is used by `function_headers()`, `global_vars()`, and `breakpoints()` [decompilers/server_template.py:67](), [decompilers/server_template.py:77](), [decompilers/server_template.py:99]().

### None Handling

Methods must support `None` values when data is unavailable. For example, `decompile()` should return all keys with `None` values if the address is not in a decompilable function [decompilers/server_template.py:20-23]().

**Sources:** [decompilers/server_template.py:17-137]()

---

## Server Lifecycle

The typical lifecycle of a decompiler server follows this pattern:

```mermaid
sequenceDiagram
    participant User
    participant Plugin as "Decompiler Plugin"
    participant Server as "DecompilerServer"
    participant XMLRPC as "SimpleXMLRPCServer"
    participant Client as "GDB Client"
    
    User->>Plugin: "Start server (host, port)"
    Plugin->>Server: "__init__(host, port)"
    Plugin->>Server: "start_xmlrpc_server()"
    Server->>XMLRPC: "SimpleXMLRPCServer((host, port))"
    Server->>XMLRPC: "register_function() × 10"
    
    loop "Server Running"
        XMLRPC->>XMLRPC: "handle_request()"
        Client->>XMLRPC: "XML-RPC method call"
        XMLRPC->>Server: "invoke registered method"
        Server-->>XMLRPC: "return result"
        XMLRPC-->>Client: "XML-RPC response"
    end
```

### Initialization Phase

1. User launches the decompiler plugin
2. Plugin instantiates the server class with configuration
3. Server's `start_xmlrpc_server()` is called with host/port

### Registration Phase

4. `SimpleXMLRPCServer` is created with the specified endpoint
5. Introspection functions are registered
6. All 10 API methods are registered as callable functions

### Operation Phase

7. Server enters infinite loop calling `handle_request()`
8. Each client request invokes the corresponding registered method
9. Method executes and returns data to client via XML-RPC

The `handle_request()` call is blocking and processes one request at a time [decompilers/server_template.py:172](). This simple single-threaded model works well for debugging scenarios where requests are infrequent.

**Sources:** [decompilers/server_template.py:145-173]()

---

## Server Configuration

Servers typically default to `localhost:3662` but can be configured:

```mermaid
graph TB
    DefaultHost["Default Host<br/>'localhost'"]
    DefaultPort["Default Port<br/>3662"]
    ConstructorArgs["Constructor<br/>host, port"]
    StartArgs["start_xmlrpc_server()<br/>host, port"]
    FinalConfig["Final Configuration"]
    
    DefaultHost --> FinalConfig
    DefaultPort --> FinalConfig
    ConstructorArgs --> FinalConfig
    StartArgs --> FinalConfig
```

The precedence order [decompilers/server_template.py:149-150]():
1. Arguments passed to `start_xmlrpc_server()` (highest priority)
2. Arguments passed to constructor
3. Default values ("localhost", 3662)

This flexibility allows users to:
- Run servers on different ports to avoid conflicts
- Bind to specific network interfaces for remote debugging
- Use default settings for typical local debugging scenarios

For remote debugging scenarios where the decompiler runs on a different machine than the debugger, see [Remote Debugging](#11.1).

**Sources:** [decompilers/server_template.py:9-11](), [decompilers/server_template.py:145-150]()

---

## Next Steps

- For detailed documentation of each API method's parameters and return structures, see [Server API Methods](#6.1)
- For the precise format of returned data structures, see [Data Structures](#6.2)
- For implementation examples in specific decompilers, see the integration guides: [IDA Pro](#7), [Binary Ninja](#8), [Ghidra](#9), [angr](#10)

---

