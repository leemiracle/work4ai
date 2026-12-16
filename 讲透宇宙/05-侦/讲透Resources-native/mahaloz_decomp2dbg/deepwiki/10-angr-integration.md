<!-- source: DeepWiki mcp.deepwiki.com · repo mahaloz/decomp2dbg · page 10 angr Integration · fetched 2026-11-16 -->

# angr Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompilers/d2d_angr/server.py](decompilers/d2d_angr/server.py)

</details>



## Purpose and Scope

This document describes the integration of angr-management as a decompiler backend for decomp2dbg. It covers the `AngrDecompilerServer` implementation, integration with angr's analysis pipeline, and the features and limitations specific to angr.

For details on the common server interface that all decompilers implement, see [Decompiler Server Interface](#6). For information on configuring and starting the server, see [Starting the Decompiler Server](#3.1). For implementation details of other decompilers, see [IDA Pro Integration](#7), [Binary Ninja Integration](#8), or [Ghidra Integration](#9).

---

## Overview

The angr integration provides decompiler server functionality within angr-management, the GUI frontend for the angr binary analysis framework. Unlike other decompilers that require separate plugin installation, angr-management can load decomp2dbg plugins directly from its plugin directory.

The implementation is notable for its simplicity compared to other decompiler integrations, focusing on core functionality without extensive caching infrastructure. It leverages angr's existing analysis capabilities, including the CFG (Control Flow Graph) and the decompiler analysis that generates structured code representations.

### Architecture

```mermaid
graph TB
    subgraph "angr-management Process"
        Instance["angr-management<br/>Instance"]
        Workspace["Workspace"]
        Project["angr.Project"]
        KB["Knowledge Base<br/>(kb)"]
        
        subgraph "Server Layer"
            Server["AngrDecompilerServer"]
            XMLRPC["SimpleXMLRPCServer<br/>Port 3662"]
        end
        
        subgraph "angr Analysis Components"
            Loader["Loader<br/>(min_addr, binary path)"]
            CFG["CFG Analysis<br/>(function lookup)"]
            Decompiler["Decompiler Analysis<br/>(pseudocode generation)"]
            StructuredCode["structured_code<br/>(decompilation cache)"]
            VarManager["VariableManager<br/>(variable extraction)"]
        end
    end
    
    subgraph "Client"
        GDBClient["GDB Client"]
    end
    
    Server --> Instance
    Server --> Workspace
    Server --> Project
    Server --> KB
    
    Instance --> Project
    Instance --> KB
    
    Project --> Loader
    Project --> CFG
    Project --> Decompiler
    
    KB --> StructuredCode
    
    Decompiler --> StructuredCode
    Decompiler --> VarManager
    
    GDBClient <-->|"XML-RPC<br/>decompile()<br/>function_data()<br/>function_headers()"| XMLRPC
    XMLRPC --> Server
```

**Sources:** [decompilers/d2d_angr/server.py:14-220]()

### Component Roles

| Component | Class/Module | Purpose |
|-----------|-------------|---------|
| Server | `AngrDecompilerServer` | Main XML-RPC server implementation exposing decompiler APIs |
| Instance | angr-management instance | Provides access to workspace, project, and knowledge base |
| Project | `angr.Project` | Binary analysis project containing loader and analysis results |
| Knowledge Base | `kb.structured_code` | Cache of decompilation results indexed by (addr, flavor) |
| Variable Manager | `VariableManager` | Extracts and types variables from decompiled functions |

**Sources:** [decompilers/d2d_angr/server.py:14-20]()

---

## Server Implementation

The `AngrDecompilerServer` class implements the standard decomp2dbg server interface using Python's `SimpleXMLRPCServer`. The implementation is initialized with an angr-management instance and exposes the XML-RPC interface on the configured host and port.

### Initialization

```mermaid
graph LR
    Init["__init__()"]
    Instance["_instance<br/>(angr-management)"]
    Workspace["_workspace"]
    Host["host<br/>(default: localhost)"]
    Port["port<br/>(default: 3662)"]
    
    Init --> Instance
    Init --> Workspace
    Init --> Host
    Init --> Port
    
    Instance -.->|"provides"| Workspace
```

The server stores references to the angr-management instance and its workspace, which provide access to the project, knowledge base, and GUI control.

**Sources:** [decompilers/d2d_angr/server.py:15-19]()

### Address Rebasing

Unlike other decompilers, angr's loader may use a non-zero base address. The server handles this through the `rebase_addr()` method:

```mermaid
graph TB
    Input["Input Address<br/>(from debugger)"]
    BaseAddr["project.loader.min_addr"]
    Decision{"addr < base_addr?"}
    Add["rebased = addr + base_addr"]
    NoChange["rebased = addr"]
    Output["Rebased Address<br/>(for angr queries)"]
    
    Input --> Decision
    Decision -->|"Yes"| Add
    Decision -->|"No"| NoChange
    Add --> Output
    NoChange --> Output
    
    BaseAddr -.->|"used in"| Decision
```

When `down=True`, the method performs the inverse operation to convert angr addresses back to debugger addresses. This is used when returning function headers.

**Sources:** [decompilers/d2d_angr/server.py:25-34]()

### Decompilation Caching

The server checks angr's knowledge base for existing decompilation results before triggering a new analysis:

```mermaid
graph TB
    FuncAddr["Function Address"]
    CheckCache{"'pseudocode' in<br/>available_flavors?"}
    CheckDummy{"Cached result is<br/>DummyStructuredCodeGenerator?"}
    RunDecomp["Run Decompiler Analysis<br/>(flavor='pseudocode')"]
    ImportSource["Import Source Code<br/>(if available)"]
    GetCached["Retrieve from<br/>kb.structured_code"]
    Return["Return codegen"]
    
    FuncAddr --> CheckCache
    CheckCache -->|"No"| RunDecomp
    CheckCache -->|"Yes"| CheckDummy
    CheckDummy -->|"Yes"| RunDecomp
    CheckDummy -->|"No"| GetCached
    RunDecomp --> ImportSource
    ImportSource --> GetCached
    GetCached --> Return
```

This approach leverages angr's built-in caching mechanism rather than implementing a separate cache layer. The knowledge base stores structured code indexed by `(func.addr, 'pseudocode')`.

**Sources:** [decompilers/d2d_angr/server.py:36-62]()

---

## API Implementation

The server implements the standard XML-RPC interface defined by the decomp2dbg protocol. Below is the implementation status:

| Method | Implementation Status | Notes |
|--------|----------------------|-------|
| `decompile()` | ✓ Full | Returns decompilation with current line highlighted |
| `function_data()` | ✓ Full | Extracts stack variables from VariableManager |
| `function_headers()` | ✓ Full | Iterates kb.functions with address rebasing |
| `global_vars()` | ✗ Stub | Returns empty dict |
| `structs()` | ✗ Stub | Returns empty dict |
| `breakpoints()` | ✗ Stub | Returns empty dict |
| `binary_path()` | ✓ Full | Returns loader.main_object.binary |
| `versions()` | ✓ Full | Returns angr version and Python version |
| `focus_address()` | ✓ Full | Uses workspace.jump_to() |
| `ping()` | ✓ Full | Returns True |

### Decompilation Retrieval

The `decompile()` method performs several steps to provide context-aware decompilation:

```mermaid
sequenceDiagram
    participant Client
    participant Server
    participant CFG
    participant Decompiler
    participant AddrMap as "map_addr_to_pos"
    
    Client->>Server: decompile(addr)
    Server->>Server: rebase_addr(addr)
    Server->>CFG: get_any_node(addr, anyaddr=True)
    CFG-->>Server: node with function_address
    Server->>Decompiler: _decompile_function(func)
    Decompiler-->>Server: codegen (text + addr map)
    Server->>AddrMap: get_nearest_pos(addr)
    AddrMap-->>Server: position in text
    Server->>Server: Calculate line number<br/>from position
    Server-->>Client: {"decompilation": lines,<br/>"func_name": name,<br/>"curr_line": idx}
```

The method uses angr's CFG to locate the function containing the address, triggers decompilation if needed, and maps the address to a specific line in the decompiled output using `map_addr_to_pos`.

**Sources:** [decompilers/d2d_angr/server.py:68-103]()

### Variable Extraction

The `function_data()` method extracts variables through angr's VariableManager:

```mermaid
graph TB
    FuncAddr["Function Address"]
    GetFunc["Get Function from kb"]
    Decompile["Decompile Function"]
    VarMgr["cfunc.variable_manager"]
    UnifiedVars["_unified_variables"]
    CheckType{"isinstance<br/>SimStackVariable?"}
    Extract["Extract:<br/>- name<br/>- type (c_repr)<br/>- offset (from_frame)"]
    Append["Append to stack_vars"]
    Return["Return response dict"]
    
    FuncAddr --> GetFunc
    GetFunc --> Decompile
    Decompile --> VarMgr
    VarMgr --> UnifiedVars
    UnifiedVars --> CheckType
    CheckType -->|"Yes"| Extract
    CheckType -->|"No"| UnifiedVars
    Extract --> Append
    Append --> Return
```

Currently, only stack variables (`SimStackVariable`) are extracted. Register variables and arguments are not included in the response, though the structure supports them.

**Sources:** [decompilers/d2d_angr/server.py:105-130]()

---

## Feature Comparison

The angr integration supports a subset of features compared to more mature decompiler integrations:

### Supported Features

- **Decompilation Display**: Full pseudocode generation with line highlighting
- **Function Name Synchronization**: All functions from the knowledge base
- **Stack Variable Mapping**: Variables with type information and frame offsets
- **Register Variable Mapping**: Structure exists but not populated
- **GUI Focus Control**: Direct workspace navigation via `jump_to()`

### Unsupported Features

- **Global Variable Synchronization**: Empty implementation at [decompilers/d2d_angr/server.py:142-145]()
- **Structure Definitions**: Empty implementation at [decompilers/d2d_angr/server.py:147-150]()
- **Breakpoint Management**: Empty implementation at [decompilers/d2d_angr/server.py:152-155]()
- **Type Information**: Limited to variable types via `c_repr()`

### Comparison with Other Decompilers

```mermaid
graph LR
    subgraph "Full Support"
        IDA["IDA Pro"]
        Ghidra["Ghidra"]
    end
    
    subgraph "Partial Support"
        Binja["Binary Ninja"]
    end
    
    subgraph "Core Support"
        Angr["angr"]
    end
    
    Features["Feature Set"]
    
    Features -->|"Decompilation<br/>Functions<br/>Globals<br/>Variables<br/>Structs<br/>Types"| IDA
    Features -->|"Decompilation<br/>Functions<br/>Globals<br/>Variables<br/>Structs<br/>Types"| Ghidra
    Features -->|"Decompilation<br/>Functions<br/>Globals<br/>Variables"| Binja
    Features -->|"Decompilation<br/>Functions<br/>Variables"| Angr
```

The angr integration focuses on essential debugging features: viewing decompilation and accessing local variables. This aligns with angr's design philosophy of being a scriptable analysis framework rather than a full-featured reverse engineering IDE.

**Sources:** [decompilers/d2d_angr/server.py:68-184]()

---

## Usage Example

To use the angr decompiler server:

1. Load a binary in angr-management
2. Install the decomp2dbg plugin in the angr plugins directory
3. Start the server from the plugin interface
4. Connect from GDB using `decompiler connect angr`

The server runs in the same process as angr-management, so all analysis must complete before the binary can be debugged. This differs from IDA, Binary Ninja, and Ghidra where the decompiler can run alongside the debugger with a pre-analyzed database.

### Typical Workflow

```mermaid
sequenceDiagram
    participant User
    participant AngrMgmt as "angr-management"
    participant Plugin as "d2d Plugin"
    participant Server as "AngrDecompilerServer"
    participant GDB
    
    User->>AngrMgmt: Open binary
    AngrMgmt->>AngrMgmt: Run CFG analysis
    User->>Plugin: Start server
    Plugin->>Server: start_xmlrpc_server()
    Server->>Server: Register RPC methods
    Note over Server: Server listening on 3662
    
    User->>GDB: decompiler connect angr
    GDB->>Server: ping()
    Server-->>GDB: True
    GDB->>Server: function_headers()
    Server-->>GDB: {addr: {name, size}, ...}
    
    Note over User,GDB: Debugging session continues
    
    GDB->>Server: decompile(0x401234)
    Server->>Server: Lookup function in CFG
    Server->>Server: _decompile_function()
    Server-->>GDB: Decompilation with line number
```

**Sources:** [decompilers/d2d_angr/server.py:192-219]()

---

## Implementation Details

### XML-RPC Server Setup

The server uses Python's `SimpleXMLRPCServer` with a custom request handler:

```mermaid
graph TB
    Start["start_xmlrpc_server()"]
    CreateServer["SimpleXMLRPCServer<br/>(host, port)"]
    Handler["RequestHandler<br/>(rpc_paths='/RPC2')"]
    Introspection["register_introspection_functions()"]
    
    subgraph "Register Methods"
        M1["decompile"]
        M2["function_headers"]
        M3["function_data"]
        M4["global_vars"]
        M5["structs"]
        M6["breakpoints"]
        M7["binary_path"]
        M8["versions"]
        M9["focus_address"]
        M10["ping"]
    end
    
    Loop["while True:<br/>handle_request()"]
    
    Start --> CreateServer
    CreateServer --> Handler
    Handler --> Introspection
    Introspection --> M1
    M1 --> M2
    M2 --> M3
    M3 --> M4
    M4 --> M5
    M5 --> M6
    M6 --> M7
    M7 --> M8
    M8 --> M9
    M9 --> M10
    M10 --> Loop
```

The server runs synchronously, handling one request at a time. This is acceptable since angr-management is single-threaded and requests are typically fast.

**Sources:** [decompilers/d2d_angr/server.py:10-11](), [decompilers/d2d_angr/server.py:192-219]()

### Line Number Calculation

The decompilation line mapping uses text position finding:

1. Get position from `map_addr_to_pos.get_nearest_pos(addr)` 
2. Find line boundaries using string search for newlines
3. Extract the line text between boundaries
4. Match the line text in the split decompilation to get the index

This approach ensures the highlighted line corresponds exactly to the instruction address being debugged.

**Sources:** [decompilers/d2d_angr/server.py:85-98]()

---

## Limitations

### Analysis Requirements

Unlike other decompilers, angr requires a complete CFG analysis before the server can respond to requests. If the CFG is incomplete, `get_any_node()` may fail to locate functions. Users should ensure CFG analysis completes before starting the debugging session.

### Missing Register Variables

While the response structure includes `reg_vars`, the current implementation does not populate it. Only stack variables from `SimStackVariable` instances are extracted. Register-based arguments and variables are not included.

**Sources:** [decompilers/d2d_angr/server.py:111-113]()

### No Global Variables

The `global_vars()` method returns an empty dictionary. angr's knowledge base does not maintain a structured list of global variables in the same way as other decompilers, making this feature challenging to implement.

**Sources:** [decompilers/d2d_angr/server.py:142-145]()

### Synchronous Request Handling

The server processes requests synchronously, which could cause delays if decompilation is slow. However, angr's caching mechanism typically makes repeated requests fast.

**Sources:** [decompilers/d2d_angr/server.py:218-219]()

---

## Related Documentation

For more details on specific aspects of the angr integration:
- [angr Server Implementation](#10.1) - Detailed server architecture and method implementations
- [angr Features](#10.2) - Feature capabilities and integration with angr's analysis pipeline
- [Server API Methods](#6.1) - Complete XML-RPC interface specification
- [Variable Mapping Details](#11.3) - How variables are mapped to GDB convenience variables

**Sources:** [decompilers/d2d_angr/server.py:1-220]()

---

