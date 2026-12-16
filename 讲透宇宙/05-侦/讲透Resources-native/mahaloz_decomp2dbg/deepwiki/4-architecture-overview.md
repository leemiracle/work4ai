<!-- source: DeepWiki mcp.deepwiki.com · repo mahaloz/decomp2dbg · page 4 Architecture Overview · fetched 2026-11-16 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [decomp2dbg/__init__.py](decomp2dbg/__init__.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)
- [decompilers/d2d_ida/d2d_ida/plugin.py](decompilers/d2d_ida/d2d_ida/plugin.py)
- [decompilers/server_template.py](decompilers/server_template.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of decomp2dbg's system architecture, explaining the fundamental client-server design, communication mechanisms, and data flow patterns that enable real-time synchronization between debuggers and decompilers. 

For detailed information about specific aspects of the architecture, see:
- Client-side implementation details: [GDB Client Implementation](#5)
- Server-side implementation for specific decompilers: [IDA Pro Integration](#7), [Binary Ninja Integration](#8), [Ghidra Integration](#9), [angr Integration](#10)
- Installation and deployment mechanics: [Installation](#2)

**Sources:** [README.md:1-164](), [decomp2dbg/__init__.py:1-8]()

---

## System Overview

decomp2dbg implements a network-based client-server architecture where decompilers act as servers and debuggers act as clients. This design allows the debugger to query decompilation data, function metadata, and symbol information from the decompiler in real-time during debugging sessions.

```mermaid
graph TB
    subgraph DebuggerSide["Debugger Environment (Client)"]
        GDB["GDB Process"]
        D2DScript["d2d.py Script"]
        ClientCore["GDBDecompilerClient"]
        SymMapper["SymbolMapper"]
        DecPane["DecompilerPane"]
        
        GDB --> D2DScript
        D2DScript --> ClientCore
        ClientCore --> SymMapper
        ClientCore --> DecPane
    end
    
    subgraph Network["Network Layer"]
        XMLRPC["XML-RPC Protocol<br/>Port 3662<br/>xmlrpc.client"]
    end
    
    subgraph DecompilerSide["Decompiler Environment (Server)"]
        IDAServer["IDADecompilerServer"]
        BNServer["BinjaDecompilerServer"]
        GhidraAPI["D2DGhidraServerAPI"]
        AngrServer["AngrDecompilerServer"]
        
        Template["DecompilerServer<br/>server_template.py"]
        
        Template -.->|"implements"| IDAServer
        Template -.->|"implements"| BNServer
        Template -.->|"implements"| GhidraAPI
        Template -.->|"implements"| AngrServer
    end
    
    ClientCore <-->|"RPC calls"| XMLRPC
    XMLRPC <--> IDAServer
    XMLRPC <--> BNServer
    XMLRPC <--> GhidraAPI
    XMLRPC <--> AngrServer
```

The system consists of three logical layers:

| Layer | Location | Primary Components | Responsibility |
|-------|----------|-------------------|----------------|
| **Client** | Debugger process | `GDBDecompilerClient`, `SymbolMapper`, `DecompilerPane` | Request decompilation data, integrate symbols, display context |
| **Network** | TCP/IP | XML-RPC protocol on port 3662 | Serialize/deserialize RPC calls between processes |
| **Server** | Decompiler process | `IDADecompilerServer`, `BinjaDecompilerServer`, `D2DGhidraServerAPI`, `AngrDecompilerServer` | Provide decompilation data and symbol information |

**Sources:** [README.md:1-11](), [decomp2dbg/__init__.py:4-7](), [decompilers/server_template.py:1-173]()

---

## Core Components

### Client-Side Architecture

```mermaid
graph TB
    subgraph ClientPackage["decomp2dbg.clients"]
        DecompilerClient["DecompilerClient<br/>base class"]
        GDBClient["GDBClient<br/>base GDB functionality"]
        GDBDecompilerClient["GDBDecompilerClient<br/>main client"]
        GEFClient["GEFClient<br/>GEF integration"]
        PwndbgClient["PwndbgClient<br/>Pwndbg integration"]
        
        DecompilerClient --> GDBClient
        GDBClient --> GDBDecompilerClient
        GDBClient --> GEFClient
        GDBClient --> PwndbgClient
    end
    
    subgraph SupportComponents["Support Components"]
        SymbolMapper["SymbolMapper<br/>symbol_mapper.py<br/>Native GDB symbol injection"]
        DecPane["DecompilerPane<br/>decompiler_pane.py<br/>UI display"]
        GDBUtils["gdb_utils.py<br/>checksec, vmmap, arch detection"]
    end
    
    GDBDecompilerClient --> SymbolMapper
    GDBDecompilerClient --> DecPane
    GDBDecompilerClient --> GDBUtils
    GEFClient --> DecPane
    PwndbgClient --> DecPane
```

The client-side implements a class hierarchy where `DecompilerClient` defines the base interface for communicating with decompilers. `GDBClient` extends this with GDB-specific functionality, while `GDBDecompilerClient` is the primary implementation that most users interact with. Variants `GEFClient` and `PwndbgClient` provide integration with popular GDB enhancements.

| Class | Module | Key Responsibilities |
|-------|--------|---------------------|
| `DecompilerClient` | `decomp2dbg.clients.client` | Define RPC method interfaces (`decompile`, `function_headers`, `global_vars`, etc.) |
| `GDBClient` | `decomp2dbg.clients.gdb_client` | GDB command registration, architecture detection, address rebasing |
| `GDBDecompilerClient` | `decomp2dbg.clients.gdb_client` | Connection management, symbol synchronization, breakpoint hooks |
| `SymbolMapper` | `decomp2dbg.clients.symbol_mapper` | Generate temporary ELF files, inject symbols via `add-symbol-file` |
| `DecompilerPane` | `decomp2dbg.clients.decompiler_pane` | Format and display decompilation with line highlighting |

**Sources:** [decomp2dbg/__init__.py:4-7](), [README.md:27-32]()

### Server-Side Architecture

```mermaid
graph TB
    subgraph ServerTemplate["Server Interface Contract"]
        Template["DecompilerServer<br/>server_template.py"]
        
        API1["decompile(addr)"]
        API2["function_data(addr)"]
        API3["function_headers()"]
        API4["global_vars()"]
        API5["structs()"]
        API6["breakpoints()"]
        API7["binary_path()"]
        API8["versions()"]
        API9["focus_address(addr)"]
        API10["ping()"]
        
        Template --> API1
        Template --> API2
        Template --> API3
        Template --> API4
        Template --> API5
        Template --> API6
        Template --> API7
        Template --> API8
        Template --> API9
        Template --> API10
    end
    
    subgraph Implementations["Decompiler Implementations"]
        IDA["IDADecompilerServer<br/>d2d_ida/server.py<br/>Hex-Rays integration"]
        Binja["BinjaDecompilerServer<br/>d2d_binja/server.py<br/>HLIL integration"]
        Ghidra["D2DGhidraServerAPI<br/>D2DGhidraServerAPI.java<br/>Java-based"]
        Angr["AngrDecompilerServer<br/>d2d_angr/server.py<br/>angr Project integration"]
    end
    
    Template -.->|"implements"| IDA
    Template -.->|"implements"| Binja
    Template -.->|"implements"| Ghidra
    Template -.->|"implements"| Angr
```

All decompiler servers implement a common interface defined in [decompilers/server_template.py:8-173](). This ensures consistent client behavior regardless of the backend decompiler. The template specifies 10 core RPC methods that each implementation must provide:

| Method | Returns | Purpose |
|--------|---------|---------|
| `decompile(addr)` | `{decompilation, curr_line, func_name}` | Get decompiled code for function at address |
| `function_data(addr)` | `{reg_vars, stack_vars}` | Extract local variables for function |
| `function_headers()` | `{addr: {name, size}}` | List all functions in binary |
| `global_vars()` | `{addr: {name}}` | List all global variables |
| `structs()` | `{name: {size, members}}` | Get structure definitions |
| `breakpoints()` | `{addr: bool}` | Query breakpoint status |
| `binary_path()` | `string` | Get filesystem path of binary |
| `versions()` | `{name, version, python}` | Get version information |
| `focus_address(addr)` | `boolean` | Focus address in decompiler GUI |
| `ping()` | `boolean` | Health check endpoint |

**Sources:** [decompilers/server_template.py:8-173](), [README.md:21-26]()

---

## Communication Flow

The following sequence diagram illustrates the complete lifecycle of a typical debugging session, from initial connection through symbol synchronization to runtime decompilation display:

```mermaid
sequenceDiagram
    participant User
    participant GDB
    participant GDBDecompilerClient
    participant XMLRPCClient["xmlrpc.client"]
    participant DecompServer["Decompiler Server"]
    participant SymbolMapper
    
    User->>GDB: decompiler connect ida
    GDB->>GDBDecompilerClient: _connect_decompiler()
    GDBDecompilerClient->>XMLRPCClient: ServerProxy(host:port)
    XMLRPCClient->>DecompServer: ping()
    DecompServer-->>XMLRPCClient: True
    XMLRPCClient-->>GDBDecompilerClient: Connection established
    
    Note over GDBDecompilerClient,DecompServer: Bulk Symbol Retrieval
    
    GDBDecompilerClient->>XMLRPCClient: function_headers()
    XMLRPCClient->>DecompServer: RPC request
    DecompServer-->>XMLRPCClient: {addr: {name, size}}
    XMLRPCClient-->>GDBDecompilerClient: Function metadata
    
    GDBDecompilerClient->>XMLRPCClient: global_vars()
    XMLRPCClient->>DecompServer: RPC request
    DecompServer-->>XMLRPCClient: {addr: {name}}
    XMLRPCClient-->>GDBDecompilerClient: Global variable metadata
    
    GDBDecompilerClient->>SymbolMapper: add_native_symbols()
    SymbolMapper->>SymbolMapper: Generate temp ELF with symbols
    SymbolMapper->>GDB: add-symbol-file command
    GDB-->>User: Symbols loaded
    
    Note over User,DecompServer: Runtime Decompilation
    
    User->>GDB: continue (breakpoint hit)
    GDB->>GDBDecompilerClient: stop_handler()
    GDBDecompilerClient->>XMLRPCClient: decompile(pc)
    XMLRPCClient->>DecompServer: RPC request
    DecompServer-->>XMLRPCClient: {decompilation, curr_line}
    
    GDBDecompilerClient->>XMLRPCClient: function_data(pc)
    XMLRPCClient->>DecompServer: RPC request
    DecompServer-->>XMLRPCClient: {stack_vars, reg_vars}
    
    GDBDecompilerClient->>GDB: Set convenience variables
    GDBDecompilerClient->>GDB: Display decompilation pane
    GDB-->>User: Decompilation with highlighted line
```

### Connection Establishment

When the user executes `decompiler connect <decompiler_name>` in GDB, the client:

1. Creates an `xmlrpc.client.ServerProxy` instance pointing to the configured host and port (default: localhost:3662)
2. Calls `ping()` to verify the server is responsive
3. Initiates bulk symbol retrieval via `function_headers()` and `global_vars()` RPC calls
4. Passes retrieved symbols to `SymbolMapper` for native GDB integration

**Sources:** [README.md:81-98](), [decompilers/server_template.py:142-144]()

### Symbol Synchronization

Symbol synchronization occurs in two phases:

**Initial Sync (Connection Time):**
- `function_headers()` retrieves all function names, addresses, and sizes
- `global_vars()` retrieves all global variable names and addresses
- `SymbolMapper` generates a temporary ELF file containing these symbols
- GDB loads symbols via `add-symbol-file` command

**Runtime Updates:**
- On each stop event (breakpoint, single-step), the client calls `decompile(pc)` to get current function decompilation
- `function_data(pc)` retrieves local variables (stack and register variables) for the current function
- Variables are mapped to GDB convenience variables (`$v1`, `$a1`, etc.)

**Sources:** [README.md:108-141](), [decompilers/server_template.py:64-82]()

---

## Data Structures

### Function Headers Response

```python
{
    "3735928559": {  # Address as string (0xdeadbeef)
        "name": "sub_46340",
        "size": 1024
    },
    # ... more functions
}
```

Function headers provide the minimal metadata needed for symbol table creation. Addresses are represented as decimal strings to avoid XML-RPC integer overflow issues.

**Sources:** [decompilers/server_template.py:64-73]()

### Decompilation Response

```python
{
    "decompilation": "int __cdecl main(int argc, char **argv) {\n  ...\n}",
    "curr_line": 5,  # 0-indexed line number of current PC
    "func_name": "main"
}
```

The decompilation response includes the complete decompiled function text, the line corresponding to the current program counter, and the function name. If the address is not in a function, all fields may be `None`.

**Sources:** [decompilers/server_template.py:17-31]()

### Function Data Response

```python
{
    "reg_vars": [
        {
            "name": "arg1",
            "type": "int",
            "reg_name": "rdi"
        }
    ],
    "stack_vars": [
        {
            "name": "local_10",
            "type": "char*",
            "from_sp": "16",    # Offset from stack pointer
            "from_frame": None  # OR offset from frame pointer
        }
    ]
}
```

Function data provides variable location information. Stack variables include either `from_sp` (offset from stack pointer) or `from_frame` (offset from frame base pointer), both as positive decimal strings. Register variables specify the register name.

**Sources:** [decompilers/server_template.py:33-62]()

### Global Variables Response

```python
{
    "3735928559": {  # Address as string
        "name": "dword_267A2C"
    }
}
```

Global variables are simpler than functions, providing only name-to-address mappings.

**Sources:** [decompilers/server_template.py:75-82]()

---

## Design Principles

### Protocol Agnosticism

The system uses XML-RPC as a simple, language-agnostic RPC protocol. This choice enables:
- Decompilers written in different languages (Python for IDA/Binja/angr, Java for Ghidra)
- Potential for future debugger client implementations in other languages
- Easy remote debugging over network connections

The protocol operates on standard TCP port 3662 by default, configurable via command-line arguments.

**Sources:** [README.md:86-90](), [decompilers/server_template.py:1]()

### Caching Strategy

Servers implement caching to minimize repeated decompilation overhead:
- Function headers and global variables are cached on first retrieval
- Decompilation results may be cached per-address
- Cache invalidation occurs on binary modifications (e.g., function renaming)

For details on specific caching implementations, see:
- [IDA Pro Integration](#7.1)
- [Binary Ninja Integration](#8.1)
- [Ghidra Integration](#9.1)

**Sources:** [decompilers/d2d_ida/d2d_ida/plugin.py:29-65]()

### Address Space Handling

The architecture accommodates both static and position-independent binaries. For PIE binaries and shared libraries, the client supports manual base address specification via `--base-addr-start` and `--base-addr-end` flags. This enables:
- Debugging shared libraries loaded at runtime
- Multiple decompilation contexts within a single debugging session
- Correct symbol resolution despite address space layout randomization (ASLR)

For detailed information, see [Address Rebasing](#4.4).

**Sources:** [README.md:143-152]()

### Plugin Architecture

Each decompiler integration consists of:
- **Server component**: Implements the `DecompilerServer` interface
- **Plugin UI**: Provides configuration dialog for starting the server
- **Installation script**: Automated deployment via `decomp2dbg --install`

The plugin system supports both automated installation via the central installer and manual installation by copying files to decompiler plugin directories.

**Sources:** [README.md:33-69](), [decompilers/d2d_ida/d2d_ida/plugin.py:176-202](), [decompilers/d2d_binja/plugin.json:1-28]()

---

## Thread Safety Considerations

Different decompiler APIs have different thread safety requirements:

| Decompiler | Thread Model | Implementation |
|------------|--------------|----------------|
| IDA Pro | Single-threaded API | Uses `idaapi.execute_sync()` wrapper for all database access |
| Binary Ninja | Thread-safe | Direct API calls, notification hooks for cache updates |
| Ghidra | Program API thread requirements | Java-based server with synchronized cache access |
| angr | Thread-safe | Direct access to angr Project |

The XML-RPC server runs in a daemon thread within the decompiler process, handling requests sequentially. This design ensures that only one RPC method executes at a time, simplifying synchronization requirements.

**Sources:** [decompilers/server_template.py:145-172](), [decompilers/d2d_ida/d2d_ida/plugin.py:143-148]()

---

