<!-- source: DeepWiki mcp.deepwiki.com · repo bootleg/ret-sync · page 2 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ext_ida/retsync/broker.py](ext_ida/retsync/broker.py)
- [ext_ida/retsync/dispatcher.py](ext_ida/retsync/dispatcher.py)

</details>



This document explains the overall system design of ret-sync, detailing how components interact to synchronize debugging sessions with disassembler tools. The architecture enables real-time bidirectional communication between debuggers (GDB, WinDbg, x64dbg, etc.) and disassemblers (IDA Pro, Ghidra, Binary Ninja) across network boundaries.

For specific plugin implementations, see [Debugger Plugins](#3) and [Disassembler Plugins](#4). For network protocol details, see [Network Communication Protocol](#5.3). For configuration specifics, see [Configuration System](#2.2).

## Core Communication Infrastructure

The ret-sync system uses a hub-and-spoke architecture centered around two main components: the `DispatcherSrv` class and the `BrokerSrv` class. The dispatcher acts as a central message router, while brokers handle per-disassembler-instance communication.

### Dispatcher-Broker Architecture

```mermaid
graph TB
    subgraph "Debugger Side"
        GDB["GDB Plugin<br/>ext_gdb/sync.py"]
        WinDbg["WinDbg Extension<br/>ext_windbg/sync.dll"]
        x64dbg["x64dbg Plugin<br/>ext_x64dbg/"]
        LLDB["LLDB Plugin<br/>ext_lldb/sync.py"]
    end
    
    subgraph "Communication Layer"
        Dispatcher["DispatcherSrv<br/>dispatcher.py<br/>Port 9100"]
    end
    
    subgraph "Disassembler Side"
        Broker1["BrokerSrv<br/>broker.py<br/>Random Port"]
        Broker2["BrokerSrv<br/>broker.py<br/>Random Port"]
        IDA1["IDA Instance 1<br/>SyncPlugin.py"]
        IDA2["IDA Instance 2<br/>SyncPlugin.py"]
        Ghidra["Ghidra Plugin<br/>ext_ghidra/"]
    end
    
    GDB -->|"TCP:9100"| Dispatcher
    WinDbg -->|"TCP:9100"| Dispatcher
    x64dbg -->|"TCP:9100"| Dispatcher
    LLDB -->|"TCP:9100"| Dispatcher
    
    Dispatcher <-->|"TCP:Random"| Broker1
    Dispatcher <-->|"TCP:Random"| Broker2
    
    Broker1 <--> IDA1
    Broker2 <--> IDA2
    Dispatcher <--> Ghidra
```

**Sources:** [ext_ida/retsync/dispatcher.py:70-98](), [ext_ida/retsync/broker.py:62-264]()

The `DispatcherSrv` class manages all connections and routes messages between debuggers and the appropriate disassembler instances. Each disassembler instance spawns its own `BrokerSrv` process that communicates with the central dispatcher.

### Message Flow and Protocol

```mermaid
sequenceDiagram
    participant D as "Debugger<br/>(GDB/WinDbg)"
    participant Disp as "DispatcherSrv<br/>dispatcher.py"
    participant B as "BrokerSrv<br/>broker.py"
    participant IDA as "IDA Plugin<br/>SyncPlugin.py"
    
    Note over D,IDA: Connection Establishment
    D->>Disp: "TCP connect to port 9100"
    D->>Disp: "[notice]{\"type\":\"new_dbg\",\"dialect\":\"gdb\"}"
    B->>Disp: "[notice]{\"type\":\"new_client\",\"port\":63107,\"idb\":\"target.exe\"}"
    Disp->>B: "send_beacon()"
    
    Note over D,IDA: Synchronization Messages
    D->>Disp: "[sync]{\"type\":\"loc\",\"base\":0x400000,\"offset\":0x1234}"
    Disp->>B: "forward() message"
    B->>IDA: "parse_exec() → req_loc()"
    IDA->>IDA: "rebase() + jumpto()"
    
    Note over D,IDA: Bidirectional Commands
    IDA->>B: "User presses F2 breakpoint"
    B->>Disp: "[sync]{\"type\":\"bp\",\"addr\":\"0x401234\"}"
    Disp->>D: "req_cmd() forward"
    D->>D: "Set breakpoint"
```

**Sources:** [ext_ida/retsync/dispatcher.py:189-212](), [ext_ida/retsync/broker.py:184-222]()

The system uses JSON-formatted messages with specific prefixes: `[notice]` for control messages and `[sync]` for synchronization data. The `parse_exec` method in both `DispatcherSrv` and `BrokerSrv` handles message parsing and routing.

## Address Translation and ASLR Handling

One of ret-sync's key features is automatic address translation between debugger and disassembler contexts to handle Address Space Layout Randomization (ASLR).

### Address Rebasing System

```mermaid
graph LR
    subgraph "Debugger Context"
        RemoteAddr["Remote Address<br/>0x7fff12341234"]
        RemoteBase["Module Base<br/>0x7fff12340000"]
    end
    
    subgraph "Address Translation"
        RebaseCalc["Rebase Calculation<br/>offset = remote_addr - remote_base + local_base"]
    end
    
    subgraph "Disassembler Context"
        LocalBase["IDB Base<br/>0x400000"]
        LocalAddr["Local Address<br/>0x401234"]
    end
    
    RemoteAddr --> RebaseCalc
    RemoteBase --> RebaseCalc
    LocalBase --> RebaseCalc
    RebaseCalc --> LocalAddr
```

**Sources:** [README.md:26](), Configuration system in [ext_ida/retsync/rsconfig.py]()

The address translation ensures that when a debugger breaks at a runtime address, the corresponding static analysis address is calculated and synchronized in the disassembler, regardless of ASLR randomization.

### Module Management and Auto-Switching

```mermaid
stateDiagram-v2
    [*] --> NoDebugger
    
    state "Dispatcher State Management" as DispState {
        NoDebugger --> ActiveDebugger : "req_new_dbg()"
        ActiveDebugger --> ModuleDetected : "req_module()"
        ModuleDetected --> IDBMatched : "name matching logic"
        ModuleDetected --> NoMatch : "no matching IDB"
        IDBMatched --> SyncEnabled : "switch_idb()"
        NoMatch --> SyncDisabled : "switch_idb(None)"
        SyncEnabled --> ModuleDetected : "new module"
        SyncDisabled --> ModuleDetected : "new module"
        ActiveDebugger --> NoDebugger : "req_dbg_quit()"
    }
```

**Sources:** [ext_ida/retsync/dispatcher.py:413-437](), [ext_ida/retsync/dispatcher.py:258-271]()

The `req_module` method in `DispatcherSrv` handles automatic switching between IDB instances based on the current module name from the debugger. The `switch_idb` method manages enabling/disabling the appropriate disassembler instance.

## Configuration System Architecture

The configuration system uses `.sync` files to customize behavior across different deployment scenarios.

### Configuration Hierarchy and Sections

| Configuration Section | Purpose | Key Settings |
|---------------------|---------|--------------|
| `[INTERFACE]` | Network settings | `host`, `port` |
| `[ALIASES]` | Module name mapping | `real_name=idb_name` |
| `[GENERAL]` | Behavior settings | `use_tmp_logging_file`, `use_raw_addr` |
| `[INIT]` | Embedded device context | `context` with PID and mappings |

**Sources:** [README.md:115-247]()

### Debugger Dialect System

```mermaid
graph TD
    subgraph "Dialect Configuration"
        Config[".sync Configuration<br/>rsconfig.py"]
        
        subgraph "Debugger Dialects"
            WinDbgDialect["WinDbg<br/>prefix='!'<br/>si='t'<br/>bp='bp '"]
            GDBDialect["GDB<br/>prefix=''<br/>si='si'<br/>bp='b *'"]
            LLDBDialect["LLDB<br/>prefix=''<br/>si='si'<br/>bp='b *'"]
            x64dbgDialect["x64dbg<br/>prefix='!'<br/>si='sti'<br/>bp='bp '"]
        end
    end
    
    Config --> WinDbgDialect
    Config --> GDBDialect  
    Config --> LLDBDialect
    Config --> x64dbgDialect
    
    subgraph "Command Translation"
        DispatcherDialect["dbg_dialect()<br/>dispatcher.py:354-361"]
    end
    
    WinDbgDialect --> DispatcherDialect
    GDBDialect --> DispatcherDialect
    LLDBDialect --> DispatcherDialect
    x64dbgDialect --> DispatcherDialect
```

**Sources:** [ext_ida/retsync/dispatcher.py:354-361](), [ext_ida/retsync/dispatcher.py:324-325]()

The `dbg_dialect` method informs disassembler plugins about the connected debugger type, enabling proper command syntax translation for breakpoints and stepping operations.

## Multi-Instance and Client Management

The system supports multiple simultaneous disassembler instances and provides both automatic and manual switching mechanisms.

### Client Registration and Management

```mermaid
graph TB
    subgraph "Client Management in DispatcherSrv"
        ClientList["idb_clients[]<br/>List of Client objects"]
        CurrentIDB["current_idb<br/>Active instance pointer"]
        CurrentDBG["current_dbg<br/>Debugger client"]
    end
    
    subgraph "Client Operations"
        NewClient["req_new_client()<br/>Register new IDB"]
        ClientQuit["client_quit()<br/>Remove client"]
        IDBList["req_idb_list()<br/>List all clients"]
        IDBSwitch["req_idb_n()<br/>Manual switching"]
    end
    
    subgraph "Auto-Switching Logic"
        ModuleReq["req_module()<br/>Module change detection"]
        SyncModeAuto["sync_mode_auto<br/>Boolean flag"]
        SwitchIDB["switch_idb()<br/>Enable/disable instances"]
    end
    
    NewClient --> ClientList
    ClientQuit --> ClientList
    IDBList --> ClientList
    IDBSwitch --> CurrentIDB
    ModuleReq --> SyncModeAuto
    SyncModeAuto --> SwitchIDB
    SwitchIDB --> CurrentIDB
```

**Sources:** [ext_ida/retsync/dispatcher.py:272-307](), [ext_ida/retsync/dispatcher.py:393-411](), [ext_ida/retsync/dispatcher.py:413-437]()

The `Client` class represents each connected disassembler instance, with the dispatcher maintaining a list of active clients and automatically switching between them based on the current debugger module or manual user selection.

---

