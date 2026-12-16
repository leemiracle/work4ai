<!-- source: DeepWiki mcp.deepwiki.com · repo bootleg/ret-sync · page 5 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ext_ghidra/dist/ghidra_9.2.3_PUBLIC_20210506_retsync.zip](ext_ghidra/dist/ghidra_9.2.3_PUBLIC_20210506_retsync.zip)
- [ext_ghidra/src/main/java/retsync/DebuggerDialects.java](ext_ghidra/src/main/java/retsync/DebuggerDialects.java)
- [ext_ida/retsync/__init__.py](ext_ida/retsync/__init__.py)
- [ext_ida/retsync/syncrays.py](ext_ida/retsync/syncrays.py)
- [img/pipeline.png](img/pipeline.png)

</details>



This document covers the specialized functionality and advanced capabilities of ret-sync that extend beyond basic synchronization between debuggers and disassemblers. These features enable sophisticated analysis workflows, cross-platform compatibility, and seamless integration with advanced tools.

For basic installation and setup procedures, see [Installation and Setup](#6). For fundamental synchronization concepts and system architecture, see [System Architecture](#2).

## Hex-Rays Decompiler Integration

The ret-sync system provides deep integration with IDA Pro's Hex-Rays decompiler through the `Syncrays` class, enabling real-time synchronization of execution state with pseudocode views. This advanced feature allows analysts to trace program execution directly within decompiled C-like code.

### Pseudocode Synchronization Architecture

```mermaid
graph TB
    subgraph "IDA Pro Integration"
        SyncPlugin["SyncPlugin.py"] --> Syncrays["Syncrays class"]
        Syncrays --> HexEventCb["HexEventCb class"]
    end
    
    subgraph "Hex-Rays API Layer"
        HexEventCb --> HexRays["ida_hexrays module"]
        HexRays --> VdUI["vdui_t (pseudocode UI)"]
        HexRays --> CFunc["cfunc_t (decompiled function)"]
    end
    
    subgraph "Pseudocode Management"
        CFunc --> EAMap["eamap (address mapping)"]
        CFunc --> PseudoCode["pseudocode lines"]
        VdUI --> ColorMgmt["line coloring system"]
    end
    
    subgraph "Event Handling"
        EventSystem["idaapi.hxe_func_printed"] --> HexEventCb
        LocationUpdate["cb_loc() callback"] --> Syncrays
    end
    
    LocationUpdate --> EAMap
    EAMap --> ColorMgmt
    ColorMgmt --> PseudoCode
```

Sources: [ext_ida/retsync/syncrays.py:1-124]()

### Implementation Details

The `Syncrays` class manages pseudocode synchronization through several key mechanisms:

**Version Compatibility**: The system performs runtime version checking to ensure compatibility with Hex-Rays decompiler versions 7.2 and above:

```mermaid
graph LR
    Init["__init__()"] --> VersionCheck["get_hexrays_version()"]
    VersionCheck --> SafeMode{"version >= 7.2?"}
    SafeMode -->|No| SafeModeTrue["safe_mode = True"]
    SafeMode -->|Yes| FullFeatures["full functionality"]
    SafeModeTrue --> LimitedOps["limited operations"]
```

**Address Mapping and Line Highlighting**: The core synchronization logic operates through the `cb_loc()` method, which translates execution addresses to pseudocode line positions and applies color highlighting:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `eamap` | Maps execution addresses to pseudocode items | `cfunc.get_eamap()` |
| `color_ins_vec()` | Applies color highlighting to specific lines | `cfunc.find_item_coords()` |
| `cfunc` | Represents decompiled function context | `ida_hexrays.open_pseudocode()` |

**Event-Driven Updates**: The system uses Hex-Rays callback mechanisms to maintain synchronization state:

```mermaid
sequenceDiagram
    participant Debugger as "Debugger"
    participant SyncPlugin as "SyncPlugin"
    participant Syncrays as "Syncrays"
    participant HexRays as "Hex-Rays API"
    
    Debugger->>SyncPlugin: execution location update
    SyncPlugin->>Syncrays: cb_loc(ea)
    Syncrays->>HexRays: open_pseudocode(ea)
    HexRays-->>Syncrays: cfunc, vdui_t
    Syncrays->>Syncrays: get_eamap(), find_item_coords()
    Syncrays->>HexRays: apply line coloring
    Note over Syncrays,HexRays: hxe_func_printed event triggers refresh
```

Sources: [ext_ida/retsync/syncrays.py:28-124]()

## Debugger Command Dialects

The ret-sync system implements a sophisticated command translation layer that enables consistent operation across multiple debugger platforms with different command syntaxes. The `DebuggerDialects` class provides standardized command mapping for five major debuggers.

### Dialect Translation Architecture

```mermaid
graph TB
    subgraph "Dialect System"
        DebuggerDialects["DebuggerDialects class"] --> WinDbgDialect["WINDBG_DIALECT"]
        DebuggerDialects --> GdbDialect["GDB_DIALECT"] 
        DebuggerDialects --> LldbDialect["LLDB_DIALECT"]
        DebuggerDialects --> OllyDialect["OLLYDBG_DIALECT"]
        DebuggerDialects --> X64DbgDialect["X64DBG_DIALECT"]
    end
    
    subgraph "Command Categories"
        StepInto["si (step into)"]
        StepOver["so (step over)"]
        Continue["go (continue)"]
        Breakpoint["bp (breakpoint)"]
        HardwareBreakpoint["hbp (hardware breakpoint)"]
        OneShotBreakpoint["bp1 (one-shot breakpoint)"]
    end
    
    subgraph "Platform Groups"
        WindowsBased["WINDOWS_BASED_DBG"] --> WinDbgDialect
        WindowsBased --> OllyDialect
        WindowsBased --> X64DbgDialect
        UnixBased["Unix-based"] --> GdbDialect
        UnixBased --> LldbDialect
    end
    
    WinDbgDialect --> StepInto
    GdbDialect --> StepInto
    LldbDialect --> StepInto
```

### Command Mapping Details

The dialect system maps abstract command concepts to debugger-specific syntax:

| Command Type | WinDbg | GDB | LLDB | x64dbg | OllyDbg |
|--------------|--------|-----|------|--------|---------|
| **prefix** | `!` | `` | `` | `!` | `` |
| **step into** | `t` | `si` | `si` | `sti` | `si` |
| **step over** | `p` | `ni` | `ni` | `sto` | `so` |
| **continue** | `g` | `continue` | `continue` | `go` | `go` |
| **breakpoint** | `bp ` | `b *` | `b *` | `bp ` | `bb ` |
| **hardware bp** | `ba e 1 ` | `hb *` | `xxx` | `bph ` | `xxx ` |

**Platform-Specific Extensions**: Some debuggers support additional command modifiers:

```mermaid
graph LR
    X64DbgDialect --> OneShotPost["oneshot_post: ,ss"]
    WinDbgDialect --> OneShotBP1["bp1: bp /1 "]
    WinDbgDialect --> HardwareBP1["hbp1: ba e 1 /1 "]
    GdbDialect --> TempBreakpoint["bp1: tb *"]
    GdbDialect --> TempHardware["hbp1: thb *"]
```

Sources: [ext_ghidra/src/main/java/retsync/DebuggerDialects.java:31-106]()

## Network Communication Protocol

The ret-sync system implements a JSON-based communication protocol that enables real-time synchronization between debuggers and disassemblers across network boundaries. The protocol supports multiple message types and handles both synchronous and asynchronous communication patterns.

### Message Type Architecture

```mermaid
graph TB
    subgraph "Message Categories"
        NoticeMsg["[notice] messages"]
        SyncMsg["[sync] messages"] 
        CommandMsg["[cmd] messages"]
    end
    
    subgraph "Notice Message Types"
        NoticeMsg --> NewDbg["new_dbg: debugger connection"]
        NoticeMsg --> Module["module: binary loading"]
        NoticeMsg --> ProcessExit["process exit notification"]
    end
    
    subgraph "Sync Message Types"
        SyncMsg --> LocationUpdate["loc: execution location"]
        SyncMsg --> BreakpointSet["bp: breakpoint operations"]
        SyncMsg --> CommentSync["cmt: comment synchronization"]
        SyncMsg --> StatusUpdate["status updates"]
    end
    
    subgraph "Protocol Flow"
        Debugger["Debugger Plugin"] --> Dispatcher["Dispatcher (port 9100)"]
        Dispatcher --> Broker["Broker Process"]
        Broker --> Disassembler["Disassembler Plugin"]
    end
    
    NewDbg --> Dispatcher
    LocationUpdate --> Dispatcher
    BreakpointSet --> Dispatcher
```

### Communication Flow Patterns

The protocol supports several communication patterns for different synchronization scenarios:

**Connection Establishment**:
```mermaid
sequenceDiagram
    participant D as "Debugger"
    participant Disp as "Dispatcher"
    participant B as "Broker"
    participant IDA as "IDA Plugin"
    
    D->>Disp: TCP connect :9100
    D->>Disp: [notice]{"type":"new_dbg","dialect":"gdb"}
    Disp->>B: spawn/connect broker
    B->>IDA: establish sync session
    Disp-->>D: connection confirmed
```

**Real-time Location Synchronization**:
```mermaid
sequenceDiagram
    participant D as "Debugger"
    participant Disp as "Dispatcher" 
    participant B as "Broker"
    participant IDA as "IDA Plugin"
    
    Note over D: breakpoint hit
    D->>Disp: [sync]{"type":"loc","base":"0x400000","offset":"0x1234"}
    Disp->>B: route message
    B->>IDA: parse_exec() → req_loc()
    IDA->>IDA: rebase() for ASLR
    IDA->>IDA: jumpto() + highlight
```

**Bidirectional Command Execution**:
```mermaid
sequenceDiagram
    participant IDA as "IDA Plugin"
    participant B as "Broker"
    participant Disp as "Dispatcher"
    participant D as "Debugger"
    
    Note over IDA: user sets breakpoint (F2)
    IDA->>B: [sync]{"type":"bp","addr":"0x401234"}
    B->>Disp: forward command
    Disp->>D: translate to debugger dialect
    D->>D: execute: bp 0x401234
    D-->>Disp: confirmation
```

Sources: Based on system architecture analysis and communication patterns observed in the codebase structure.

## Advanced Configuration Features

The ret-sync system provides sophisticated configuration capabilities through the `rsconfig` module, enabling fine-tuned control over synchronization behavior, address translation, and cross-platform deployment scenarios.

### Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Sources"
        GlobalConfig["~/.sync (global)"]
        ProjectConfig["project/.sync (local)"]
        EmbeddedDevice["[INIT] section"]
    end
    
    subgraph "Configuration Sections"
        Interface["[INTERFACE] - network settings"]
        Aliases["[ALIASES] - module mapping"] 
        General["[GENERAL] - logging/addressing"]
        Init["[INIT] - embedded context"]
    end
    
    subgraph "Address Translation"
        LocalBase["local_base (disassembler)"]
        RemoteBase["remote_base (debugger)"]
        RebaseLogic["offset = remote_addr - remote_base + local_base"]
    end
    
    GlobalConfig --> Interface
    ProjectConfig --> Aliases
    EmbeddedDevice --> Init
    
    Interface --> NetworkConfig["host:port configuration"]
    Aliases --> ModuleMapping["binary name → IDB mapping"]
    General --> AddressConfig["ASLR handling settings"]
    
    AddressConfig --> LocalBase
    AddressConfig --> RemoteBase
    AddressConfig --> RebaseLogic
```

### Multi-Instance Management

The system supports automatic switching between multiple analysis contexts through intelligent module recognition:

```mermaid
stateDiagram-v2
    [*] --> DispatcherActive
    
    state DispatcherActive {
        [*] --> NoDebugger
        NoDebugger --> DebuggerConnected : new_dbg message
        DebuggerConnected --> ModuleDetection : module notice
        
        state ModuleDetection {
            [*] --> CheckAliases
            CheckAliases --> MatchFound : alias match
            CheckAliases --> AutoDetect : no match
            MatchFound --> SwitchIDB
            AutoDetect --> SwitchIDB
            SwitchIDB --> [*]
        }
        
        ModuleDetection --> ActiveSync : IDB switched
        ActiveSync --> ModuleDetection : new module
        ActiveSync --> NoDebugger : debugger disconnect
    }
```

### ASLR and Address Translation

The configuration system handles Address Space Layout Randomization (ASLR) through sophisticated address rebasing logic:

| Configuration | Purpose | Example |
|---------------|---------|---------|
| `remote_base` | Debugger's module base address | `0x7f8a2c000000` |
| `local_base` | Disassembler's base address | `0x400000` |
| `rebase_offset` | Calculated translation offset | `remote_addr - remote_base + local_base` |

Sources: Based on configuration system patterns and address translation logic referenced throughout the codebase.

---

