<!-- source: DeepWiki mcp.deepwiki.com · repo mahaloz/decomp2dbg · page 1 Home · fetched 2026-11-16 -->

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [decomp2dbg/__init__.py](decomp2dbg/__init__.py)
- [decompilers/d2d_binja/plugin.json](decompilers/d2d_binja/plugin.json)
- [decompilers/d2d_ida/d2d_ida/plugin.py](decompilers/d2d_ida/d2d_ida/plugin.py)

</details>



## Purpose and Scope

This wiki provides comprehensive technical documentation for **decomp2dbg**, a tool that bridges the gap between decompilers and debuggers through automated symbol synchronization. This page introduces the system's architecture, supported platforms, and core concepts.

For installation instructions, see [Installation](#2). For a quick walkthrough of using the system, see [Quick Start Guide](#3). For detailed technical information about specific components, refer to the relevant sections on client implementation ([GDB Client](#5)), server implementations ([IDA](#7), [Binary Ninja](#8), [Ghidra](#9), [angr](#10)), and the common server API ([Server Interface](#6)).

---

## What is decomp2dbg?

decomp2dbg is a client-server system that synchronizes decompilation context and symbols from a decompiler to a debugger in real-time. Reverse engineers typically context-switch between static analysis in a decompiler (where they recover function names, variable names, and types) and dynamic analysis in a debugger (where they examine runtime behavior). This context switching is inefficient because the debugger lacks the symbolic information recovered during static analysis.

decomp2dbg solves this problem by:

1. **Exposing decompiler data** through XML-RPC servers running inside the decompiler
2. **Injecting symbols** into the debugger's native symbol table (functions, globals, local variables)
3. **Displaying decompilation** synchronized with the current program counter during debugging
4. **Mapping variables** to GDB convenience variables for inspection

The result is a debugging experience where you can use decompiler-recovered names directly in debugger commands like `b sub_46340`, `p dword_267A2C`, or `x $v4`.

**Sources:** [README.md:1-10]()

---

## System Architecture

decomp2dbg implements a client-server architecture where the **decompiler acts as the server** and the **debugger acts as the client**. Communication occurs over XML-RPC on port 3662 (configurable).

### High-Level Component Diagram

```mermaid
graph TB
    subgraph Debugger["Debugger Environment"]
        GDB["GDB Process"]
        D2DScript["d2d.py<br/>Entry Script"]
        
        subgraph ClientCore["Client Core Components"]
            DC["DecompilerClient<br/>(Base Class)"]
            GC["GDBClient<br/>(GDB Interface)"]
            GDC["GDBDecompilerClient<br/>(Main Client)"]
            SM["SymbolMapper<br/>(Symbol Injection)"]
            DP["DecompilerPane<br/>(Display)"]
        end
        
        D2DScript --> GDC
        GDC --> GC
        GDC --> DC
        GDC --> SM
        GDC --> DP
        GC -.->|"GDB commands"| GDB
        SM -.->|"add-symbol-file"| GDB
    end
    
    Network["XML-RPC<br/>Port 3662"]
    
    subgraph Decompiler["Decompiler Environment"]
        subgraph Servers["Server Implementations"]
            IDAServer["IDADecompilerServer"]
            BNServer["BinjaDecompilerServer"]
            GhidraServer["D2DGhidraServerAPI"]
            AngrServer["AngrDecompilerServer"]
        end
        
        IDAPlugin["IDA Plugin UI<br/>(Ctrl-Shift-D)"]
        BNPlugin["Binja Plugin UI"]
        GhidraPlugin["D2DPlugin"]
        
        IDAPlugin --> IDAServer
        BNPlugin --> BNServer
        GhidraPlugin --> GhidraServer
    end
    
    GDC <-->|"decompile()<br/>function_headers()<br/>function_data()<br/>global_vars()"| Network
    Network <--> IDAServer
    Network <--> BNServer
    Network <--> GhidraServer
    Network <--> AngrServer
```

**Sources:** [decomp2dbg/__init__.py:4-7](), [README.md:1-18](), High-Level Diagram 1

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `DecompilerClient` | Base Class | Defines the abstract interface for all decompiler clients |
| `GDBClient` | Adapter | Provides GDB-specific utility functions and command execution |
| `GDBDecompilerClient` | Main Client | Orchestrates server communication, symbol mapping, and display |
| `SymbolMapper` | Utility | Generates temporary ELF files to inject symbols into GDB's native symbol table |
| `DecompilerPane` | Display | Renders decompilation context with line highlighting |
| `*DecompilerServer` | Server | Exposes decompiler functionality via XML-RPC (one per decompiler) |

The client-side components are all Python-based and run within the GDB process. Server-side components run within their respective decompiler processes (IDA, Binary Ninja, Ghidra, angr-management).

**Sources:** [decomp2dbg/__init__.py:1-8](), High-Level Diagram 1

---

## Supported Platforms

decomp2dbg supports multiple decompilers and debuggers with varying feature completeness:

### Decompilers

| Decompiler | Minimum Version | Implementation | Key Features |
|------------|----------------|----------------|--------------|
| IDA Pro | 7.0 | `IDADecompilerServer` | Hex-Rays integration, thread-safe via `execute_sync` |
| Binary Ninja | 2.4 | `BinjaDecompilerServer` | HLIL-based, reactive cache updates via `DataNotification` |
| Ghidra | 11.3.1 | `D2DGhidraServerAPI` | Extensive caching (8 types), Java-based, CI/CD build pipeline |
| angr-management | 9.0 | `AngrDecompilerServer` | angr project integration, decompilation caching |

### Debuggers

| Debugger | Client Implementation | Notes |
|----------|----------------------|-------|
| GDB (vanilla) | `GDBDecompilerClient` | Base implementation |
| GEF | `GEFClient` (extends `GDBDecompilerClient`) | Context pane integration |
| Pwndbg | `PwndbgClient` (extends `GDBDecompilerClient`) | Context display integration |

All debugger clients support the same core functionality: symbol synchronization, decompilation display, and variable mapping.

**Sources:** [README.md:20-32](), [decompilers/d2d_binja/plugin.json:6](), High-Level Diagram 6

---

## Core Concepts

### Symbol Synchronization

decomp2dbg retrieves symbols from the decompiler and makes them available in GDB through three mechanisms:

1. **Function Headers**: Bulk retrieval via `function_headers()` returns a dictionary mapping addresses to function names and sizes
2. **Global Variables**: Retrieved via `global_vars()` as address-to-name mappings
3. **Native Symbol Injection**: `SymbolMapper` generates temporary ELF files with symbol tables and loads them via GDB's `add-symbol-file` command

This enables native GDB commands like breakpoint setting (`b function_name`) and memory examination (`x global_var`) to work with decompiler symbols.

### Variable Mapping

Local variables (stack and register variables) are mapped to **GDB convenience variables** (e.g., `$v4`, `$a1`) on each breakpoint. The `function_data()` API retrieves variable information including:

- Stack offset and size
- Register allocation
- Variable names and types

These are updated dynamically as execution moves between functions.

### Communication Flow

```mermaid
sequenceDiagram
    participant User
    participant GDB
    participant GDBDecompilerClient
    participant XMLRPC["XML-RPC<br/>Network"]
    participant Server["*DecompilerServer"]
    
    Note over User,Server: Connection Phase
    User->>GDB: decompiler connect ida
    GDB->>GDBDecompilerClient: connect("ida", host, port)
    GDBDecompilerClient->>XMLRPC: ping()
    XMLRPC->>Server: RPC: ping()
    Server-->>XMLRPC: "pong"
    XMLRPC-->>GDBDecompilerClient: "pong"
    
    GDBDecompilerClient->>XMLRPC: function_headers()
    XMLRPC->>Server: RPC: function_headers()
    Server-->>XMLRPC: {addr: {name, size}, ...}
    XMLRPC-->>GDBDecompilerClient: function headers dict
    
    GDBDecompilerClient->>XMLRPC: global_vars()
    XMLRPC->>Server: RPC: global_vars()
    Server-->>XMLRPC: {addr: {name}, ...}
    XMLRPC-->>GDBDecompilerClient: globals dict
    
    GDBDecompilerClient->>SymbolMapper: add_native_symbols(symbols)
    SymbolMapper->>GDB: add-symbol-file /tmp/d2d/symbols.elf
    
    Note over User,Server: Runtime Phase
    User->>GDB: continue / break
    GDB->>GDBDecompilerClient: stop_event(pc)
    
    GDBDecompilerClient->>XMLRPC: decompile(pc)
    XMLRPC->>Server: RPC: decompile(pc)
    Server-->>XMLRPC: {decompilation, curr_line, func_name}
    XMLRPC-->>GDBDecompilerClient: decompilation result
    
    GDBDecompilerClient->>XMLRPC: function_data(pc)
    XMLRPC->>Server: RPC: function_data(pc)
    Server-->>XMLRPC: {stack_vars, reg_vars}
    XMLRPC-->>GDBDecompilerClient: variable data
    
    GDBDecompilerClient->>GDB: set convenience vars ($v4, $a1, ...)
    GDBDecompilerClient->>DecompilerPane: display(decompilation, line)
    DecompilerPane->>User: Show decompilation with highlight
```

**Sources:** High-Level Diagram 2, [README.md:71-141]()

---

## XML-RPC Server API

All decompiler servers implement a common XML-RPC interface defined by the template specification. The core methods are:

| Method | Parameters | Returns | Purpose |
|--------|------------|---------|---------|
| `ping()` | None | `"pong"` | Health check |
| `decompile(addr)` | Address (int) | `{decompilation, curr_line, func_name}` | Get decompiled code for function at address |
| `function_headers()` | None | `{addr: {name, size}}` | Bulk retrieve all function metadata |
| `function_data(addr)` | Address (int) | `{stack_vars, reg_vars}` | Get local variable information |
| `global_vars()` | None | `{addr: {name}}` | Bulk retrieve global variable names |
| `structs()` | None | `{name: definition}` | Get structure definitions (partial support) |
| `binary_path()` | None | String | Get path to binary being analyzed |
| `focus_address(addr)` | Address (int) | Boolean | Set decompiler UI focus to address |
| `versions()` | None | `{decompiler, plugin}` | Get version information |
| `breakpoints()` | None | `{}` (stub) | Get breakpoint information (not implemented) |

For detailed API documentation, see [Server API Methods](#6.1).

**Sources:** High-Level Diagram 3, [README.md:71-92]()

---

## Installation Overview

decomp2dbg installation involves three components:

1. **Python Package**: Installed via `pip install decomp2dbg` (provides client libraries and CLI)
2. **Decompiler Plugins**: Installed per-decompiler (provides server implementations)
3. **Debugger Integration**: GDB initialization script (`d2d.py`) sourced in `~/.gdbinit`

The recommended installation method is:

```bash
pip3 install decomp2dbg && decomp2dbg --install
```

This launches an interactive installer (`D2dInstaller`) that guides you through configuring each component. Manual installation is also supported for advanced users or non-WSL Windows environments.

For complete installation instructions, see [Installation](#2).

**Sources:** [README.md:33-69](), High-Level Diagram 4

---

## Usage Overview

A typical decomp2dbg workflow consists of:

1. **Start the decompiler server**: Open your binary in a decompiler and activate the server (typically via `Ctrl-Shift-D` in IDA or the plugin menu in other decompilers)
2. **Connect from GDB**: Run `decompiler connect <decompiler_name>` with optional `--host` and `--port` arguments
3. **Debug with symbols**: Use decompiler symbols in normal GDB commands (`b function_name`, `p global_var`, `x $local_var`)
4. **View decompilation**: On each breakpoint, see the decompiled function with the current line highlighted

Example session:

```gdb
(gdb) decompiler connect ida --host localhost --port 3662
[+] Connected to decompiler!
(gdb) b sub_46340
Breakpoint 1 at 0x46340
(gdb) run
...
(gdb) p dword_267A2C
$1 = 0x1234
(gdb) x $v4
0x7fffffffe100: 0x00007ffff7a0d000
```

For a step-by-step walkthrough, see [Quick Start Guide](#3).

**Sources:** [README.md:71-141](), High-Level Diagram 2

---

## Feature Matrix

The following table summarizes feature support across decompilers:

| Feature | IDA Pro | Binary Ninja | Ghidra | angr |
|---------|---------|--------------|--------|------|
| Decompilation Display | ✓ | ✓ | ✓ | ✓ |
| Function Name Sync | ✓ | ✓ | ✓ | ✓ |
| Global Variable Sync | ✓ | ✓ | ✓ | ✗ |
| Stack Variable Mapping | ✓ | ✓ | ✓ | ✓ |
| Register Variable Mapping | ✓ | ✓ | ✓ | ✓ |
| Structure Definitions | ✓ | ✗ | ✓ | ✗ |
| Type Information | ✓ | ✗ | ✓ | ✗ |
| GUI Focus Control | ✓ | ✓ | ✓ | ✓ |
| Cache Invalidation | ✓ (hooks) | ✓ (notifications) | ✓ (listeners) | ✗ |

All GDB variants (vanilla, GEF, Pwndbg) support the same client-side features: native symbol integration, decompilation display, and variable mapping.

**Sources:** [README.md:154-163](), High-Level Diagram 6

---

## Architecture Deep Dives

For detailed technical documentation on specific components:

- **Client Architecture**: See [GDB Client Implementation](#5) for details on `GDBDecompilerClient`, `SymbolMapper`, `DecompilerPane`, and debugger-specific variants
- **Server Implementations**: See [IDA Pro Integration](#7), [Binary Ninja Integration](#8), [Ghidra Integration](#9), and [angr Integration](#10) for decompiler-specific server details
- **Communication Protocol**: See [XML-RPC Communication](#4.2) for network protocol details and [Server Interface](#6) for API specifications
- **Symbol Synchronization**: See [Symbol Synchronization](#4.3) for the complete symbol injection mechanism
- **Advanced Topics**: See [Advanced Usage](#11) for remote debugging, shared library debugging, and variable mapping details

**Sources:** High-Level Diagrams 1-6

---

## Version Information

Current version: **3.12.2**

The version is defined in [decomp2dbg/__init__.py:1]() and should match across:
- Python package metadata
- Decompiler plugin metadata (e.g., [decompilers/d2d_binja/plugin.json:24]())
- Server version reporting via the `versions()` API

Version compatibility requirements:
- IDA Pro ≥ 7.0
- Binary Ninja ≥ 2.4 (minimum API version 1200)
- Ghidra ≥ 11.3.1
- angr-management ≥ 9.0
- GDB (any recent version)

**Sources:** [decomp2dbg/__init__.py:1](), [decompilers/d2d_binja/plugin.json:24-26](), [README.md:20-26]()

---

