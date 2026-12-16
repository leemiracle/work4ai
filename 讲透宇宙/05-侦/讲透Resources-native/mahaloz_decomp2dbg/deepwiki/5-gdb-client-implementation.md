<!-- source: DeepWiki mcp.deepwiki.com · repo mahaloz/decomp2dbg · page 5 GDB Client Implementation · fetched 2026-11-16 -->

# GDB Client Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp2dbg/__init__.py](decomp2dbg/__init__.py)
- [decomp2dbg/clients/gdb/gdb_client.py](decomp2dbg/clients/gdb/gdb_client.py)
- [decomp2dbg/clients/gdb/symbol_mapper.py](decomp2dbg/clients/gdb/symbol_mapper.py)
- [decompilers/d2d_ida/d2d_ida/plugin.py](decompilers/d2d_ida/d2d_ida/plugin.py)

</details>



This document provides an overview of the debugger-side client architecture that enables decomp2dbg to integrate with GDB and its variants (GEF, Pwndbg). It covers the core client classes, their responsibilities, and how they orchestrate symbol synchronization, decompilation display, and event handling.

For detailed information on specific components:
- Native symbol injection mechanism: see [Native Symbol Support](#5.2)
- Decompilation context rendering: see [Decompilation Display](#5.3)
- Low-level GDB utilities: see [GDB Utilities](#5.4)
- Enhanced debugger variants: see [GEF Integration](#5.5) and [Pwndbg Integration](#5.6)

For the server-side XML-RPC interface: see [Decompiler Server Interface](#6)

## Core Architecture

The GDB client implementation consists of three primary layers that work together to bridge GDB with remote decompiler servers:

1. **Client Layer** (`GDBDecompilerClient`) - Extends the base `DecompilerClient` to handle GDB-specific operations like address rebasing, symbol updates, and variable mapping
2. **Wrapper Layer** (`GDBClient`) - Manages client lifecycle, command interface registration, and event handling
3. **Support Components** - Specialized modules for symbol injection (`SymbolMapper`), UI display (`DecompilerPane`), and utilities

**Class Hierarchy and Responsibilities**

```mermaid
graph TB
    subgraph "decomp2dbg/clients/"
        DecompilerClient["DecompilerClient<br/>(client.py)<br/>Base XML-RPC client"]
    end
    
    subgraph "decomp2dbg/clients/gdb/"
        GDBDecompilerClient["GDBDecompilerClient<br/>(gdb_client.py:19-204)<br/>GDB-specific client logic"]
        GDBClient["GDBClient<br/>(gdb_client.py:323-366)<br/>Lifecycle manager"]
        DecompilerCommand["DecompilerCommand<br/>(gdb_client.py:210-321)<br/>Command interface"]
        
        SymbolMapper["SymbolMapper<br/>(symbol_mapper.py:10-261)<br/>Native symbol injection"]
        DecompilerPane["DecompilerPane<br/>(decompiler_pane.py)<br/>Context display"]
        Utils["GDB Utils<br/>(utils.py)<br/>Architecture detection"]
    end
    
    subgraph "GDB Runtime"
        GDBCore["gdb.Command<br/>gdb.events"]
    end
    
    DecompilerClient --> GDBDecompilerClient
    GDBClient --> GDBDecompilerClient
    GDBClient --> DecompilerCommand
    GDBClient --> DecompilerPane
    
    GDBDecompilerClient --> SymbolMapper
    GDBDecompilerClient --> Utils
    
    DecompilerCommand --> GDBCore
    DecompilerPane --> GDBCore
    
    GDBDecompilerClient -.->|"XML-RPC"| Network[Network<br/>Port 3662]
```

Sources: [decomp2dbg/__init__.py:4-5](), [decomp2dbg/clients/gdb/gdb_client.py:8-12](), [decomp2dbg/clients/gdb/gdb_client.py:19-24](), [decomp2dbg/clients/gdb/gdb_client.py:323-327]()

## GDBDecompilerClient

The `GDBDecompilerClient` class extends `DecompilerClient` to provide GDB-specific functionality. It acts as the primary interface between GDB and remote decompiler servers.

**Key Responsibilities:**

| Responsibility | Methods | Description |
|---------------|---------|-------------|
| Address Translation | `rebase_addr()` | Handles PIE binaries and manual base address overrides |
| Symbol Management | `update_symbols()`, `update_global_vars()`, `update_function_headers()` | Retrieves symbols from decompiler and injects into GDB |
| Variable Mapping | `update_function_data()` | Maps decompiler variables to GDB convenience variables |
| Lifecycle Hooks | `decompiler_connected()`, `decompiler_disconnected()` | Triggers GDBClient event handlers |

**Address Rebasing Logic**

```mermaid
graph LR
    Input["Input Address"]
    CheckPIE{"is_pie OR<br/>base_manually_set?"}
    CheckDirection{"Rebasing<br/>Direction"}
    Add["addr + text_base_addr"]
    Subtract["addr - text_base_addr"]
    Output["Output Address"]
    
    Input --> CheckPIE
    CheckPIE -->|Yes| CheckDirection
    CheckPIE -->|No| Output
    CheckDirection -->|"up=True"| Add
    CheckDirection -->|"up=False"| Subtract
    Add --> Output
    Subtract --> Output
```

The `rebase_addr()` method handles two scenarios:
- **PIE binaries**: Addresses in the decompiler are static, but GDB sees runtime addresses with ASLR offsets
- **Manual base override**: User specifies `--base-addr-start` for shared library debugging

Sources: [decomp2dbg/clients/gdb/gdb_client.py:27-47]()

**Symbol Synchronization Flow**

When `update_symbols()` is called (typically after connection), the following sequence occurs:

```mermaid
sequenceDiagram
    participant Client as GDBDecompilerClient
    participant Decompiler as Decompiler Server
    participant Mapper as SymbolMapper
    participant GDB as GDB Core
    
    Client->>Decompiler: function_headers()
    Decompiler-->>Client: {addr: {name, size}, ...}
    
    Client->>Decompiler: global_vars()
    Decompiler-->>Client: {addr: {name}, ...}
    
    Note over Client: Build syms_to_add list<br/>[(name, addr, type, size), ...]
    
    Client->>Mapper: add_native_symbols(syms_to_add)
    
    Note over Mapper: Generate temp ELF<br/>Add symbols via objcopy<br/>Patch symbol sizes
    
    Mapper->>GDB: add-symbol-file /tmp/...
    GDB-->>Client: Symbols loaded
```

Sources: [decomp2dbg/clients/gdb/gdb_client.py:55-87]()

**Variable Mapping Implementation**

The `update_function_data()` method maps decompiler variables to GDB convenience variables, enabling commands like `p $local_var`:

| Variable Type | Location Source | GDB Expression |
|--------------|-----------------|----------------|
| Register Variables | `reg_name` | `set $name = ((type) ($reg_name))` |
| Stack Variables (SP-relative) | `from_sp` | `set $name = (type*) ($sp + offset)` |
| Stack Variables (Frame-relative) | `from_frame` | `set $name = (type*) (frame_addr - offset)` |

The implementation attempts type-aware casts first, falling back to raw pointer values if type information is unavailable or invalid.

Sources: [decomp2dbg/clients/gdb/gdb_client.py:136-203]()

## GDBClient Wrapper

The `GDBClient` class serves as the top-level manager that coordinates all client components:

```mermaid
graph TB
    GDBClient["GDBClient<br/>(gdb_client.py:323-366)"]
    
    subgraph "Managed Components"
        DecClient["dec_client: GDBDecompilerClient"]
        CmdInterface["cmd_interface: DecompilerCommand"]
        DecPane["dec_pane: DecompilerPane"]
    end
    
    subgraph "State Variables"
        Name["name: str<br/>Decompiler identifier"]
        BaseManual["base_manually_set: bool"]
        BaseStart["base_addr_start: int"]
        BaseEnd["base_addr_end: int"]
    end
    
    GDBClient --> DecClient
    GDBClient --> CmdInterface
    GDBClient --> DecPane
    GDBClient --> Name
    GDBClient --> BaseManual
    GDBClient --> BaseStart
    GDBClient --> BaseEnd
    
    DecClient -.->|"Uses"| BaseStart
    DecClient -.->|"Uses"| BaseManual
```

Sources: [decomp2dbg/clients/gdb/gdb_client.py:323-333]()

**Event Handler Methods**

| Method | Trigger | Actions |
|--------|---------|---------|
| `on_decompiler_connected()` | Successful XML-RPC connection | 1. Find text segment base address<br/>2. Update symbols via `dec_client.update_symbols()`<br/>3. Register decompiler pane with `gdb.events.stop` |
| `on_decompiler_disconnected()` | User disconnection command | 1. Deregister decompiler pane<br/>2. Reset state variables |

Sources: [decomp2dbg/clients/gdb/gdb_client.py:355-366]()

## Command Interface

The `DecompilerCommand` class registers the `decompiler` command in GDB, providing a user-facing interface for managing connections:

**Command Syntax**

```bash
decompiler connect <name> [--host HOST] [--port PORT] [--base-addr-start ADDR] [--base-addr-end ADDR]
decompiler disconnect <name>
decompiler info [name]
```

**Argument Parser Structure**

```mermaid
graph TB
    Parser["argparse.ArgumentParser"]
    
    subgraph "Required Arguments"
        Command["command<br/>choices: connect, disconnect, info"]
        Name["decompiler_name<br/>Optional for info"]
    end
    
    subgraph "Optional Arguments"
        Host["--host<br/>default: localhost"]
        Port["--port<br/>default: 3662"]
        BaseStart["--base-addr-start<br/>Manual base override"]
        BaseEnd["--base-addr-end<br/>End of text segment"]
    end
    
    Parser --> Command
    Parser --> Name
    Parser --> Host
    Parser --> Port
    Parser --> BaseStart
    Parser --> BaseEnd
    
    BaseStart -.->|"Must be used together"| BaseEnd
```

Sources: [decomp2dbg/clients/gdb/gdb_client.py:238-269]()

**Connection Handler Logic**

The `_handle_connect()` method performs validation and state management:

1. **Validation**: Ensures `--base-addr-start` and `--base-addr-end` are used together and start < end
2. **State Update**: Sets manual base address flags if provided
3. **Connection**: Calls `dec_client.connect()` which triggers XML-RPC handshake
4. **Symbol Sync**: Automatically triggered via `on_decompiler_connected()` event handler

Sources: [decomp2dbg/clients/gdb/gdb_client.py:277-300]()

## Initialization and Lifecycle

**Startup Sequence**

When GDB sources the `d2d.py` script, the following initialization occurs:

```mermaid
sequenceDiagram
    participant GDB as GDB Interpreter
    participant Script as d2d.py
    participant Client as GDBClient
    participant Cmd as DecompilerCommand
    
    GDB->>Script: source d2d.py
    Script->>Client: GDBClient()
    
    Note over Client: Initialize components:<br/>- GDBDecompilerClient<br/>- DecompilerCommand<br/>- DecompilerPane
    
    Client->>Cmd: DecompilerCommand(dec_client, self)
    
    Note over Cmd: Register 'decompiler' command<br/>with gdb.Command
    
    Cmd-->>GDB: Command registered
    
    Note over GDB: User can now run:<br/>decompiler connect ida
```

Sources: [decomp2dbg/clients/gdb/gdb_client.py:323-327]()

**Connection Lifecycle States**

| State | Properties Set | Active Components |
|-------|---------------|-------------------|
| **Unconnected** | `name = None`<br/>`base_addr_start = None` | Only `DecompilerCommand` registered |
| **Connecting** | `name = <user-provided>`<br/>`base_addr_start = <detected or manual>` | XML-RPC client attempting handshake |
| **Connected** | All properties populated<br/>`dec_client.connected = True` | Symbol sync complete<br/>DecompilerPane active<br/>Stop event handler registered |
| **Disconnected** | Properties reset to `None` | Stop event handler deregistered<br/>Symbols remain in GDB |

## Integration Points

The GDB client integrates with multiple external systems:

**GDB API Integration**

```mermaid
graph TB
    subgraph "GDB Python API"
        Command["gdb.Command<br/>Command registration"]
        Events["gdb.events.stop<br/>Breakpoint handling"]
        Execute["gdb.execute()<br/>Command execution"]
        Lookup["gdb.lookup_type()<br/>Type queries"]
    end
    
    subgraph "decomp2dbg Client"
        DecompilerCommand
        DecompilerPane
        GDBDecompilerClient
        SymbolMapper
    end
    
    DecompilerCommand -->|"Inherits from"| Command
    DecompilerPane -->|"Connects to"| Events
    
    GDBDecompilerClient -->|"Calls"| Execute
    GDBDecompilerClient -->|"Calls"| Lookup
    SymbolMapper -->|"Calls"| Execute
```

Sources: [decomp2dbg/clients/gdb/gdb_client.py:1-12]()

**External Tool Dependencies**

The `SymbolMapper` requires system utilities for native symbol support:

| Tool | Purpose | Usage |
|------|---------|-------|
| `gcc` | Generate minimal ELF files | `gcc temp.c -o temp.debug` |
| `objcopy` | Add symbols to ELF | `objcopy --add-symbol "name=.text:0x1000,global,function" file` |
| `pyelftools` | Parse and modify ELF structures | Patch symbol sizes in `.symtab` section |

Sources: [decomp2dbg/clients/gdb/symbol_mapper.py:1-8](), [decomp2dbg/clients/gdb/symbol_mapper.py:117-126]()

## Key Implementation Details

**Thread Safety and Synchronization**

Unlike the IDA server which requires `execute_sync()` wrappers, the GDB client operates entirely in GDB's main thread. All command invocations, event handlers, and XML-RPC calls execute synchronously from the GDB interpreter thread.

**Caching Strategy**

The `GDBDecompilerClient` uses `@lru_cache()` decorators for expensive operations:
- `text_base_addr` property (line 28-30)
- `_ptr_size()` method (line 107-109)

Server-side caching is handled by decompiler servers; the client always fetches fresh data on request.

**Error Handling**

The client uses defensive programming patterns:
- Try-except blocks around type casting operations
- Fallback to raw pointers when type information is invalid
- Graceful degradation when native symbol support is unavailable

Sources: [decomp2dbg/clients/gdb/gdb_client.py:82-85](), [decomp2dbg/clients/gdb/gdb_client.py:147-157]()

## Component Summary

| Component | File | Primary Responsibility | Key Methods |
|-----------|------|----------------------|-------------|
| `GDBDecompilerClient` | `gdb_client.py:19-204` | XML-RPC client + GDB-specific logic | `update_symbols()`, `update_function_data()`, `rebase_addr()` |
| `GDBClient` | `gdb_client.py:323-366` | Lifecycle management | `on_decompiler_connected()`, `on_decompiler_disconnected()` |
| `DecompilerCommand` | `gdb_client.py:210-321` | User command interface | `invoke()`, `_handle_connect()`, `_handle_disconnect()` |
| `SymbolMapper` | `symbol_mapper.py:10-261` | Native symbol injection | `add_native_symbols()`, `check_native_symbol_support()` |
| `DecompilerPane` | `decompiler_pane.py` | Context display | `display_pane_and_title()` |

Sources: [decomp2dbg/clients/gdb/gdb_client.py](), [decomp2dbg/clients/gdb/symbol_mapper.py]()

---

