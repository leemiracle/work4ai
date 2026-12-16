# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

**ret-sync** (Reverse-Engineering Tools SYNChronization) is a framework that enables real-time synchronization between debuggers and disassemblers during reverse engineering workflows. The system bridges the gap between dynamic analysis tools (debuggers) and static analysis tools (disassemblers) by maintaining synchronized views of program execution state and analysis context.

This document provides a comprehensive overview of the ret-sync architecture, covering the core synchronization framework, plugin ecosystem, and communication infrastructure. For detailed information about specific debugger integrations, see [Debugger Plugins](#3). For disassembler-specific features, see [Disassembler Plugins](#4). Advanced functionality such as Hex-Rays integration is covered in [Advanced Features](#5).

## System Architecture Overview

ret-sync implements a hub-and-spoke architecture where debugger plugins communicate through a centralized dispatcher to reach disassembler plugins. The system automatically handles address space layout randomization (ASLR) by performing real-time address translation between debugger and disassembler contexts.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Dynamic Analysis Tools"
        GDB["GDB Plugin<br/>ext_gdb/sync.py"]
        WinDbg["WinDbg Extension<br/>ext_windbg/sync.dll"]
        x64dbg["x64dbg Plugin<br/>ext_x64dbg/x64dbg_sync"]
        LLDB["LLDB Plugin<br/>ext_lldb/sync.py"]
        OllyDbg["OllyDbg Plugin<br/>ext_olly2/"]
    end
    
    subgraph "Communication Layer"
        Dispatcher["Dispatcher Process<br/>retsync/dispatcher.py"]
        Broker["Broker Process<br/>retsync/broker.py"]
    end
    
    subgraph "Static Analysis Tools"
        IDA["IDA Pro Plugin<br/>ext_ida/SyncPlugin.py"]
        Ghidra["Ghidra Plugin<br/>ext_ghidra/"]
        BinaryNinja["Binary Ninja Plugin<br/>ext_bn/retsync/"]
    end
    
    subgraph "Configuration & Support"
        Config["Configuration System<br/>retsync/rsconfig.py"]
        Syncrays["Hex-Rays Integration<br/>retsync/syncrays.py"]
    end
    
    GDB --> Dispatcher
    WinDbg --> Dispatcher
    x64dbg --> Dispatcher
    LLDB --> Dispatcher
    OllyDbg --> Dispatcher
    
    Dispatcher <--> Broker
    Broker <--> IDA
    Broker <--> Ghidra
    Broker <--> BinaryNinja
    
    Config -.-> GDB
    Config -.-> WinDbg
    Config -.-> x64dbg
    Config -.-> IDA
    Config -.-> Ghidra
    Config -.-> BinaryNinja
    
    Syncrays -.-> IDA
```

**Sources:** [README.md:73-94](), [README.md:75-88]()

## Core Components

### Communication Infrastructure

The system uses a two-tier communication architecture consisting of a central **dispatcher** and per-IDB **broker** processes. The dispatcher (`retsync/dispatcher.py`) acts as the central hub that routes messages between debugger plugins and the appropriate disassembler instances. Each active IDB/project spawns a dedicated broker process (`retsync/broker.py`) that handles communication with its specific disassembler instance.

### Plugin Ecosystem

ret-sync supports multiple debugger and disassembler platforms through a plugin-based architecture:

**Debugger Plugins:**
- GDB: `ext_gdb/sync.py` - Python-based plugin with custom commands
- WinDbg: `ext_windbg/sync.dll` - Native Windows extension  
- x64dbg: `ext_x64dbg/x64dbg_sync` - Plugin SDK-based extension
- LLDB: `ext_lldb/sync.py` - Python command integration
- OllyDbg: `ext_olly2/` - Native plugin for OllyDbg v2

**Disassembler Plugins:**
- IDA Pro: `ext_ida/SyncPlugin.py` - Full-featured plugin with UI integration
- Ghidra: `ext_ghidra/` - Java-based plugin with GUI components
- Binary Ninja: `ext_bn/retsync/` - Python API integration

**Sources:** [README.md:75-88]()

## Communication Protocol and Message Flow

The system uses JSON-based messaging over TCP sockets with a default port of 9100. Messages are categorized into `[notice]` and `[sync]` types, with automatic routing based on module names and address contexts.

### Real-Time Synchronization Flow

```mermaid
sequenceDiagram
    participant Debugger as "Debugger<br/>(sync.py|sync.dll)"
    participant Dispatcher as "Dispatcher<br/>(dispatcher.py)"
    participant Broker as "Broker<br/>(broker.py)"
    participant Disassembler as "Disassembler<br/>(SyncPlugin.py)"
    
    Note over Debugger,Disassembler: Connection Establishment
    Debugger->>Dispatcher: "TCP connect to port 9100"
    Debugger->>Dispatcher: "[notice] new_dbg with dialect info"
    Dispatcher->>Broker: "Spawn/connect to matching broker"
    Broker->>Disassembler: "Initialize sync session"
    
    Note over Debugger,Disassembler: Location Synchronization  
    Debugger->>Dispatcher: "[sync] loc with base/offset"
    Dispatcher->>Broker: "Route location update"
    Broker->>Disassembler: "parse_exec() -> req_loc()"
    Disassembler->>Disassembler: "rebase() for ASLR compensation"
    Disassembler->>Disassembler: "jumpto() + set_item_color()"
    
    Note over Debugger,Disassembler: Bidirectional Commands
    Disassembler->>Broker: "User action (F2 breakpoint)"
    Broker->>Dispatcher: "[sync] bp command with address"
    Dispatcher->>Debugger: "Route breakpoint to debugger"
    Debugger->>Debugger: "Execute platform-specific bp command"
```

**Sources:** [README.md:25-30](), [README.md:521-547]()

## Address Translation and ASLR Handling

A critical feature of ret-sync is automatic address translation between debugger and disassembler address spaces. The system handles Address Space Layout Randomization (ASLR) by maintaining module base address mappings and performing real-time address rebasing.

### Address Rebasing Algorithm

The system uses the formula: `rebased_addr = remote_addr - remote_base + local_base`

Where:
- `remote_addr`: Address from debugger context
- `remote_base`: Module base address in debugger  
- `local_base`: Module base address in disassembler

This allows seamless synchronization even when the same binary is loaded at different base addresses in the debugger versus the disassembler.

**Sources:** [README.md:25-26](), [README.md:233-246]()

## Configuration System

ret-sync uses INI-format configuration files (`.sync`) for customization. The system checks for configuration files in multiple locations with the following precedence:

1. Local project directory (IDB/Ghidra project directory)
2. User home directory (`~/.sync`)

### Configuration Sections

| Section | Purpose | Key Settings |
|---------|---------|-------------|
| `[INTERFACE]` | Network configuration | `host`, `port` for remote debugging |
| `[ALIASES]` | Module name mapping | Map IDB names to debugger module names |
| `[GENERAL]` | Behavioral settings | `use_tmp_logging_file`, `use_raw_addr` |
| `[INIT]` | Embedded device support | Custom PID and memory mappings |

**Sources:** [README.md:115-247]()

## Plugin Integration Model

Each plugin follows a consistent integration pattern while adapting to the host application's API:

### Debugger Plugin Pattern

```mermaid
graph LR
    subgraph "Debugger Plugin Structure"
        HostAPI["Host Debugger API"]
        Commands["Custom Commands<br/>(sync, cmt, bp, etc.)"]
        Events["Event Handlers<br/>(stop, continue, exit)"]
        Network["Network Communication<br/>(TCP to dispatcher)"]
        Dialect["Command Dialect<br/>(platform-specific syntax)"]
    end
    
    HostAPI --> Commands
    HostAPI --> Events  
    Commands --> Network
    Events --> Network
    Dialect --> Commands
    
    subgraph "Examples"
        GDB_Cmds["GDB: 'sync', 'cmt', 'bx'"]
        WinDbg_Cmds["WinDbg: '!sync', '!cmt', '!bp'"]
        x64dbg_Cmds["x64dbg: '!sync', '!cmt', '!jmpto'"]
    end
```

### Disassembler Plugin Pattern

```mermaid
graph LR
    subgraph "Disassembler Plugin Structure"
        HostAPI["Host Disassembler API"]
        UI["User Interface<br/>(forms, dialogs, status)"]
        Broker["Broker Communication<br/>(per-IDB process)"]
        RequestHandler["Request Handling<br/>(parse_exec, req_*)"]
        AddressRebase["Address Translation<br/>(rebase functions)"]
    end
    
    HostAPI --> UI
    HostAPI --> RequestHandler
    Broker --> RequestHandler
    RequestHandler --> AddressRebase
    AddressRebase --> HostAPI
    
    subgraph "IDA Specifics"
        SyncForm["SyncForm_t UI"]
        Hotkeys["Hotkey System (F2, F3)"]
        Hexrays["syncrays.py integration"]
    end
```

**Sources:** [README.md:521-572](), [README.md:590-617]()

## Key Features and Capabilities

- **Real-time synchronization**: Graph and decompilation views stay synchronized with debugger execution state
- **ASLR transparency**: Addresses are automatically rebased to handle randomized layouts  
- **Multi-instance support**: Multiple IDBs/projects can be synchronized simultaneously
- **Cross-platform**: Debugger and disassembler can run on different hosts/VMs
- **Bidirectional control**: Set breakpoints, navigate, and control execution from either tool
- **Data passing**: Comments, labels, and command output flow between tools
- **Module auto-switching**: Automatically switch between IDBs based on current debugger module

**Sources:** [README.md:23-31](), [README.md:9-21]()

---

# Page: System Architecture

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

# Page: Communication Infrastructure

# Communication Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ext_ida/retsync/broker.py](ext_ida/retsync/broker.py)
- [ext_ida/retsync/dispatcher.py](ext_ida/retsync/dispatcher.py)

</details>



This document details the broker-dispatcher architecture that forms the communication backbone of ret-sync. This infrastructure handles message routing, connection management, and protocol translation between debugger plugins and disassembler plugins. For network protocol details, see [Network Communication Protocol](#5.3). For configuration of communication settings, see [Configuration System](#2.2).

## Architecture Overview

The ret-sync communication infrastructure uses a two-tier hub-and-spoke architecture consisting of a central **Dispatcher** and multiple **Brokers**:

- **Dispatcher**: Central hub that accepts connections from debuggers and coordinates communication with multiple disassembler instances
- **Broker**: Per-IDB process that manages communication between the dispatcher and individual disassembler instances

```mermaid
graph TB
    subgraph "Debugger Layer"
        GDB["GDB Plugin"]
        WinDbg["WinDbg Extension"] 
        x64dbg["x64dbg Plugin"]
        LLDB["LLDB Plugin"]
    end
    
    subgraph "Communication Infrastructure"
        Dispatcher["DispatcherSrv<br/>dispatcher.py<br/>Port 9100"]
    end
    
    subgraph "Broker Layer"
        Broker1["BrokerSrv<br/>broker.py<br/>Dynamic Port"]
        Broker2["BrokerSrv<br/>broker.py<br/>Dynamic Port"]
        Broker3["BrokerSrv<br/>broker.py<br/>Dynamic Port"]
    end
    
    subgraph "Disassembler Layer"
        IDA1["IDA Instance 1<br/>binary1.idb"]
        IDA2["IDA Instance 2<br/>binary2.idb"]
        Ghidra1["Ghidra Instance<br/>project1"]
    end
    
    GDB --> Dispatcher
    WinDbg --> Dispatcher
    x64dbg --> Dispatcher
    LLDB --> Dispatcher
    
    Dispatcher <--> Broker1
    Dispatcher <--> Broker2
    Dispatcher <--> Broker3
    
    Broker1 <--> IDA1
    Broker2 <--> IDA2
    Broker3 <--> Ghidra1
```

**Sources:** [ext_ida/retsync/dispatcher.py:1-493](), [ext_ida/retsync/broker.py:1-300]()

## Dispatcher Architecture

The `DispatcherSrv` class serves as the central communication hub, managing connections from both debuggers and brokers.

### Core Components

| Component | Class/Method | Purpose |
|-----------|--------------|---------|
| Server Socket Management | `bind_sock()`, `bind()` | Creates listening sockets on configured host/port |
| Connection Handling | `accept()`, `handle()`, `loop()` | Manages incoming connections and message processing |
| Client Management | `sock_to_client()`, `client_quit()` | Tracks debugger and broker connections |
| Message Routing | `forward()`, `broadcast()`, `forward_all()` | Routes messages between debuggers and brokers |
| IDB Switching | `switch_idb()`, `req_module()` | Automatically switches active IDB based on debugged module |

### Request Handler Architecture

```mermaid
graph LR
    IncomingMsg["Incoming Message"] --> ParseExec["parse_exec()"]
    ParseExec --> NoticeCheck{"`Message Type?`"}
    NoticeCheck -->|"[notice]"| NoticeHandler["Notice Handler"]
    NoticeCheck -->|"[sync]"| SyncForward["forward()"]
    
    NoticeHandler --> ReqHandlers["req_handlers{}"]
    ReqHandlers --> NewClient["req_new_client()"]
    ReqHandlers --> NewDbg["req_new_dbg()"]
    ReqHandlers --> Module["req_module()"]
    ReqHandlers --> IdbList["req_idb_list()"]
    ReqHandlers --> Kill["req_kill()"]
```

**Sources:** [ext_ida/retsync/dispatcher.py:189-213](), [ext_ida/retsync/dispatcher.py:85-97]()

### Connection Management

The dispatcher maintains separate connection pools for different client types:

```python
# From dispatcher.py core state
self.idb_clients = []           # List of broker connections
self.dbg_client = None         # Single debugger connection
self.current_idb = None        # Currently active IDB broker
self.current_module = None     # Current debugged module name
```

**Sources:** [ext_ida/retsync/dispatcher.py:72-82]()

## Broker Architecture

Each disassembler instance spawns a `BrokerSrv` process that acts as an intermediary between the dispatcher and the disassembler plugin.

### Broker Lifecycle

```mermaid
sequenceDiagram
    participant IDA as "IDA Plugin"
    participant Broker as "BrokerSrv"
    participant Dispatcher as "DispatcherSrv"
    
    Note over IDA,Dispatcher: Broker Initialization
    IDA->>Broker: "Spawn broker process"
    Broker->>Broker: "bind() to dynamic port"
    Broker->>Dispatcher: "notify() connection attempt"
    alt Dispatcher not running
        Broker->>Broker: "run_dispatcher()"
        Note right of Broker: "Spawns dispatcher if needed"
    end
    Broker->>Dispatcher: "Connect to port 9100"
    Broker->>Dispatcher: "[notice]{\"type\":\"new_client\"}"
    Dispatcher->>Broker: "[notice]{\"type\":\"dispatcher\",\"subtype\":\"beacon\"}"
    
    Note over IDA,Dispatcher: Runtime Communication
    Dispatcher->>Broker: "[sync] messages from debugger"
    Broker->>IDA: "Forward to plugin"
    IDA->>Broker: "[sync] commands to debugger"
    Broker->>Dispatcher: "[notice]{\"type\":\"cmd\"}"
```

**Sources:** [ext_ida/retsync/broker.py:87-134](), [ext_ida/retsync/broker.py:250-264]()

### Request Processing

The broker implements a message parsing pipeline similar to the dispatcher:

| Method | Purpose |
|--------|---------|
| `feed()` | Buffers incoming data and splits into complete messages |
| `recvall()` | Receives data from sockets with error handling |
| `parse_exec()` | Routes messages based on type (`[notice]` vs `[sync]`) |
| `normalize()` | Cleans message format for JSON parsing |

**Sources:** [ext_ida/retsync/broker.py:52-59](), [ext_ida/retsync/broker.py:184-221]()

## Message Flow Architecture

### Debugger to Disassembler Flow

```mermaid
sequenceDiagram
    participant Debugger as "Debugger Plugin"
    participant Dispatcher as "DispatcherSrv"
    participant Broker as "BrokerSrv" 
    participant IDA as "IDA Plugin"
    
    Debugger->>Dispatcher: "[sync]{\"type\":\"loc\",\"base\":0x400000,\"offset\":0x1234}"
    Dispatcher->>Dispatcher: "forward(msg)"
    Note right of Dispatcher: "Routes to current_idb"
    Dispatcher->>Broker: "Forward sync message"
    Broker->>Broker: "parse_exec() → puts()"
    Broker->>IDA: "Message via stdout"
    IDA->>IDA: "Process location update"
```

### Disassembler to Debugger Flow

```mermaid
sequenceDiagram
    participant IDA as "IDA Plugin"
    participant Broker as "BrokerSrv"
    participant Dispatcher as "DispatcherSrv"
    participant Debugger as "Debugger Plugin"
    
    IDA->>Broker: "Breakpoint command"
    Broker->>Broker: "req_cmd() handler"
    Broker->>Dispatcher: "[notice]{\"type\":\"cmd\",\"cmd\":\"bp 0x401234\"}"
    Dispatcher->>Dispatcher: "req_cmd() handler" 
    Dispatcher->>Debugger: "bp 0x401234"
    Debugger->>Debugger: "Set breakpoint"
```

**Sources:** [ext_ida/retsync/dispatcher.py:238-248](), [ext_ida/retsync/broker.py:166-168](), [ext_ida/retsync/dispatcher.py:457-459]()

## Automatic IDB Switching

The dispatcher implements intelligent IDB switching based on the currently debugged module:

### Module-Based Switching Logic

```python
# From req_module() handler
def req_module(self, s, hash):
    modpath = hash['path']
    self.current_module = modname = altpath.basename(modpath)
    matching = [idbc for idbc in self.idb_clients if (idbc.name.lower() == modname.lower())]
    
    if len(matching) == 1:
        self.switch_idb(matching[0])  # Activate matching IDB
    else:
        # No match or ambiguous - disable current IDB
        if self.current_idb and self.current_idb.enabled:
            self.switch_idb(None)
```

### IDB State Management

```mermaid
stateDiagram-v2
    [*] --> NoActiveIDB
    NoActiveIDB --> ActiveIDB: "switch_idb(new_idb)"
    ActiveIDB --> ActiveIDB: "switch_idb(different_idb)"
    ActiveIDB --> NoActiveIDB: "switch_idb(None)"
    ActiveIDB --> [*]: "client_quit()"
    
    state ActiveIDB {
        [*] --> Enabled
        Enabled --> Disabled: "disable_idb message"
        Disabled --> Enabled: "enable_idb message"
    }
```

**Sources:** [ext_ida/retsync/dispatcher.py:414-437](), [ext_ida/retsync/dispatcher.py:259-271]()

## Error Handling and Recovery

### Connection Error Handling

Both dispatcher and broker implement robust error handling for network failures:

| Component | Error Type | Recovery Action |
|-----------|------------|-----------------|
| Dispatcher | Debugger disconnect | `dbg_quit()` - clean debugger state |
| Dispatcher | Broker disconnect | `client_quit()` - remove from client list |
| Broker | Dispatcher disconnect | `err_log()` and exit |
| Broker | Socket error | Retry connection with backoff |

### Dispatcher Auto-Start

The broker automatically spawns the dispatcher if it's not running:

```python
def run_dispatcher(self):
    script_path = os.path.join(os.path.realpath(os.path.dirname(__file__)), 'dispatcher.py')
    cmdline = "\"%s\" -u \"%s\"" % (PYTHON_PATH, script_path)
    # ... spawn subprocess
```

**Sources:** [ext_ida/retsync/broker.py:87-107](), [ext_ida/retsync/dispatcher.py:177-186](), [ext_ida/retsync/broker.py:239-248]()

## Configuration Integration

The communication infrastructure integrates with the ret-sync configuration system for network settings:

- **Host/Port Configuration**: Loaded from `.sync` configuration file via `rsconfig.load_configuration()`
- **Connection Timeouts**: Configurable retry attempts and timeouts
- **Logging**: Centralized logging through `rsconfig.init_logging()`

**Sources:** [ext_ida/retsync/broker.py:289-296](), [ext_ida/retsync/dispatcher.py:485-492]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ext_bn/retsync/retsync/__init__.py](ext_bn/retsync/retsync/__init__.py)
- [ext_bn/retsync/retsync/rsconfig.py](ext_bn/retsync/retsync/rsconfig.py)
- [ext_ida/retsync/rsconfig.py](ext_ida/retsync/rsconfig.py)

</details>



The Configuration System provides centralized settings management for ret-sync, handling network parameters, debugger command translation, logging preferences, and cross-platform compatibility. It enables users to customize ret-sync behavior through configuration files and provides default values for all essential settings.

For information about the network communication protocol details, see [Network Communication Protocol](#5.3). For debugger-specific command handling, see [Debugger Command Dialects](#5.2).

## Overview

The configuration system operates through two primary mechanisms:

1. **Configuration File Loading**: Reads user settings from `.sync` files in standard locations
2. **Default Value Provision**: Supplies built-in defaults when configuration files are absent

The system is implemented across multiple plugins with shared configuration schemas, ensuring consistent behavior across IDA Pro, Binary Ninja, and other supported tools.

## Configuration File Structure

### File Location Resolution

The `load_configuration()` function searches for `.sync` configuration files in the following order:

```mermaid
flowchart TD
    Start["load_configuration() called"] --> CheckIDB["Check IDB_PATH environment variable"]
    CheckIDB --> IDBExists{"'.sync' file exists in IDB_PATH?"}
    IDBExists -->|Yes| LoadIDB["Load configuration from IDB_PATH/.sync"]
    IDBExists -->|No| CheckUser["Check USERPROFILE environment variable"]
    CheckUser --> UserExists{"'.sync' file exists in USERPROFILE?"}
    UserExists -->|Yes| LoadUser["Load configuration from USERPROFILE/.sync"]
    UserExists -->|No| CheckHome["Check HOME environment variable"]
    CheckHome --> HomeExists{"'.sync' file exists in HOME?"}
    HomeExists -->|Yes| LoadHome["Load configuration from HOME/.sync"]
    HomeExists -->|No| UseDefaults["Use built-in default values"]
    LoadIDB --> ParseINI["Parse INI format configuration"]
    LoadUser --> ParseINI
    LoadHome --> ParseINI
    ParseINI --> ReturnConfig["Return user_conf namedtuple"]
    UseDefaults --> ReturnConfig
```

**Sources:** [ext_ida/retsync/rsconfig.py:248-273](), [ext_bn/retsync/retsync/rsconfig.py:163-187]()

### Configuration Sections

The configuration file uses INI format with the following sections:

| Section | Purpose | Example Keys |
|---------|---------|--------------|
| `[INTERFACE]` | Network connectivity settings | `host`, `port` |
| `[ALIASES]` | Module name mapping for auto-switching | Executable names mapped to IDB names |
| `[GENERAL]` | Global behavior settings | Logging and addressing preferences |
| `[INIT]` | Embedded device initialization | Device-specific startup commands |

### Configuration Loading Implementation

```mermaid
classDiagram
    class load_configuration {
        +load_configuration(name=None) user_conf
        -search_paths: List[str]
        -config_parser: SafeConfigParser
    }
    
    class user_conf {
        +host: str
        +port: int
        +alias: str
        +path: str
    }
    
    class SafeConfigParser {
        +read(filepath)
        +has_section(section)
        +get(section, key)
        +getint(section, key)
        +has_option(section, key)
    }
    
    load_configuration --> user_conf : "returns"
    load_configuration --> SafeConfigParser : "uses"
```

**Sources:** [ext_ida/retsync/rsconfig.py:248-273](), [ext_bn/retsync/retsync/rsconfig.py:163-187]()

## Network Configuration

### Default Network Settings

The system defines standard network parameters for broker-dispatcher communication:

| Setting | IDA Plugin Value | Binary Ninja Plugin Value | Purpose |
|---------|------------------|---------------------------|---------|
| `HOST` | `'127.0.0.1'` | `'localhost'` | Default dispatcher host |
| `PORT` | `9100` | `9100` | Default dispatcher port |
| `CONNECT_BROKER_MAX_ATTEMPT` | `4` | N/A | Broker connection retry limit |
| `RUN_DISPATCHER_MAX_ATTEMPT` | `4` | N/A | Dispatcher startup retry limit |

**Sources:** [ext_ida/retsync/rsconfig.py:47-50](), [ext_bn/retsync/retsync/rsconfig.py:44-45]()

### Network Configuration Override

Users can override network settings through the `[INTERFACE]` section:

```ini
[INTERFACE]
host = 192.168.1.100
port = 9200
```

The configuration loader applies these overrides in the `load_configuration()` function [ext_ida/retsync/rsconfig.py:261-263]().

## Debugger Command Dialects

### Dialect Translation System

The `DBG_DIALECTS` dictionary provides command translation across different debugger platforms:

```mermaid
graph LR
    subgraph "Command Translation"
        Generic["Generic Command"] --> WinDbg["WinDbg Syntax"]
        Generic --> GDB["GDB Syntax"]
        Generic --> LLDB["LLDB Syntax"]
        Generic --> x64dbg["x64dbg Syntax"]
        Generic --> OllyDbg["OllyDbg Syntax"]
    end
    
    subgraph "Command Types"
        SI["Step Into (si)"]
        SO["Step Over (so)"]
        GO["Continue (go)"]
        BP["Breakpoint (bp)"]
        HBP["Hardware Breakpoint (hbp)"]
    end
    
    SI --> Generic
    SO --> Generic
    GO --> Generic
    BP --> Generic
    HBP --> Generic
```

**Sources:** [ext_ida/retsync/rsconfig.py:91-141](), [ext_bn/retsync/retsync/rsconfig.py:68-117]()

### Dialect Configuration Structure

Each debugger dialect contains the following command mappings:

| Command Type | Purpose | Example Values |
|--------------|---------|----------------|
| `prefix` | Command prefix | `'!'` (WinDbg, x64dbg), `''` (GDB, LLDB) |
| `si` | Step into instruction | `'t'` (WinDbg), `'si'` (GDB), `'sti'` (x64dbg) |
| `so` | Step over instruction | `'p'` (WinDbg), `'ni'` (GDB), `'sto'` (x64dbg) |
| `go` | Continue execution | `'g'` (WinDbg), `'continue'` (GDB), `'go'` (x64dbg) |
| `bp` | Set breakpoint | `'bp '` (WinDbg), `'b *'` (GDB), `'bp '` (x64dbg) |
| `hbp` | Hardware breakpoint | `'ba e 1 '` (WinDbg), `'hb *'` (GDB), `'bph '` (x64dbg) |

**Sources:** [ext_ida/retsync/rsconfig.py:92-141](), [ext_bn/retsync/retsync/rsconfig.py:69-117]()

## Platform-Specific Configuration

### Python Interpreter Detection

The `get_python_interpreter()` function handles cross-platform Python executable discovery:

```mermaid
flowchart TD
    Start["get_python_interpreter() called"] --> HasSpawn{"spawn_module available?"}
    HasSpawn -->|Yes| SearchPATH["Search PATH using distutils.spawn"]
    SearchPATH --> FoundInPATH{"Python found in PATH?"}
    FoundInPATH -->|Yes| CheckUWP["Check if UWP installation"]
    CheckUWP -->|No| ReturnPATH["Return PATH interpreter"]
    CheckUWP -->|Yes| LogWarning["Log UWP warning"]
    HasSpawn -->|No| CheckPlatform["Check sys.platform"]
    FoundInPATH -->|No| CheckPlatform
    LogWarning --> CheckPlatform
    CheckPlatform --> IsWindows{"Windows platform?"}
    CheckPlatform --> IsLinuxMac{"Linux/Mac platform?"}
    IsWindows -->|Yes| SearchWinPaths["Search PY_WIN_DEFAULTS + PY_WIN_LOCAL_DEFAULTS"]
    IsLinuxMac -->|Yes| SearchUnixPaths["Search PY_LINUX_DEFAULTS"]
    SearchWinPaths --> FoundDefault{"Interpreter found?"}
    SearchUnixPaths --> FoundDefault
    FoundDefault -->|Yes| ReturnDefault["Return default path interpreter"]
    FoundDefault -->|No| RaiseError["Raise RuntimeError"]
    ReturnPATH --> End["Return interpreter path"]
    ReturnDefault --> End
    RaiseError --> End
```

**Sources:** [ext_ida/retsync/rsconfig.py:201-245]()

### Platform-Specific Paths

The system defines platform-specific Python installation paths:

| Platform | Path Set | Example Paths |
|----------|----------|---------------|
| Windows (Global) | `PY_WIN_DEFAULTS` | `C:\Python27`, `C:\Program Files\Python39` |
| Windows (Local) | `PY_WIN_LOCAL_DEFAULTS` | `%LOCALAPPDATA%\Programs\Python\Python39` |
| Linux/Mac | `PY_LINUX_DEFAULTS` | `/usr/bin` |

**Sources:** [ext_ida/retsync/rsconfig.py:182-198]()

## Logging Configuration

### Logging System Architecture

```mermaid
classDiagram
    class init_logging {
        +init_logging(src) Logger
        -name: str
        -logger: Logger
        -rot_handler: RotatingFileHandler
    }
    
    class Logger {
        +addHandler(handler)
        +debug(message)
        +info(message)
        +error(message)
    }
    
    class RotatingFileHandler {
        +setFormatter(formatter)
        +setLevel(level)
        -maxBytes: int
        -backupCount: int
    }
    
    class rs_log {
        +rs_log(message, level)
        +rs_debug(message)
        -LOG_LEVEL: int
        -LOG_PREFIX: str
    }
    
    init_logging --> Logger : "creates"
    init_logging --> RotatingFileHandler : "creates when LOG_TO_FILE_ENABLE"
    Logger --> RotatingFileHandler : "uses"
```

**Sources:** [ext_ida/retsync/rsconfig.py:144-161](), [ext_bn/retsync/retsync/rsconfig.py:120-137]()

### Logging Configuration Parameters

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `LOG_LEVEL` | `logging.INFO` | Global console log level |
| `LOG_PREFIX` | `'sync'` | Plugin identification prefix |
| `LOG_TO_FILE_ENABLE` | `False` | Enable file-based logging |
| `LOG_FMT_STRING` | `'%(asctime)-12s [%(levelname)s] %(message)s'` | Log message format |
| `DEBUG_JSON` | `False` | Enable JSON message debugging |

**Sources:** [ext_ida/retsync/rsconfig.py:75-89](), [ext_bn/retsync/retsync/rsconfig.py:53-66]()

## Color and UI Configuration

### Color Definition System

The IDA Pro plugin includes comprehensive color definitions for various UI highlighting purposes:

| Color Category | Constant | Hex Value | Usage |
|----------------|----------|-----------|-------|
| Current Line | `COL_CURLINE` | `0x23ffff` | Active instruction highlighting |
| Trace | `COL_CBTRACE` | `0x33ff00` | Code branch tracing |
| Hex-Rays Current | `COL_CURLINE_HEX` | `0x23ffff` | Decompiler current line |
| Hex-Rays Previous | `COL_PREVLINE_HEX` | `0xccffff` | Decompiler previous line |

**Sources:** [ext_ida/retsync/rsconfig.py:52-70]()

### Binary Ninja Color Configuration

Binary Ninja uses its native highlighting system through the `HighlightColor` class:

```python
CB_TRACE_COLOR = HighlightColor(HighlightStandardColor.GreenHighlightColor, alpha=192)
```

**Sources:** [ext_bn/retsync/retsync/rsconfig.py:47]()

## Encoding and Data Handling

### Character Encoding Configuration

The system standardizes character encoding across all components:

| Setting | Value | Purpose |
|---------|-------|---------|
| `RS_ENCODING` | `'utf-8'` | Standard encoding for all data transmission |

The encoding system provides utility functions:
- `rs_encode(buffer_str)`: Convert string to bytes
- `rs_decode(buffer_bytes)`: Convert bytes to string

**Sources:** [ext_ida/retsync/rsconfig.py:73-179](), [ext_bn/retsync/retsync/rsconfig.py:49-155]()

## Database Storage Configuration

### IDA Pro NetNode Storage

The IDA Pro plugin uses NetNode storage for persistent configuration:

| Constant | Value | Purpose |
|----------|-------|---------|
| `NETNODE_STORE` | `"$ SYNC_STORE"` | NetNode name for data storage |
| `NETNODE_INDEX` | `0xFFC0DEFF` | NetNode index identifier |

**Sources:** [ext_ida/retsync/rsconfig.py:42-44]()

---

# Page: Address Translation and ASLR Handling

# Address Translation and ASLR Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ext_ghidra/dist/ghidra_10.1.2_PUBLIC_20220213_retsync.zip](ext_ghidra/dist/ghidra_10.1.2_PUBLIC_20220213_retsync.zip)
- [ext_ghidra/src/main/java/retsync/RetSyncPlugin.java](ext_ghidra/src/main/java/retsync/RetSyncPlugin.java)
- [ext_ida/SyncPlugin.py](ext_ida/SyncPlugin.py)

</details>



This document covers ret-sync's address translation mechanisms that enable synchronization between debuggers and disassemblers despite Address Space Layout Randomization (ASLR). It explains how the system translates addresses between the debugger's runtime environment and the disassembler's static analysis environment.

For information about the overall communication infrastructure, see [2.1](#2.1). For configuration options that affect address handling, see [2.2](#2.2).

## Core Address Translation Concepts

ret-sync operates in environments where the same executable appears at different base addresses in the debugger versus the disassembler. The system maintains two key address contexts:

- **Local addresses**: Static addresses used by disassemblers (IDA Pro, Ghidra, Binary Ninja)
- **Remote addresses**: Runtime addresses used by debuggers (GDB, WinDbg, x64dbg, LLDB)

The address translation system automatically converts between these contexts to maintain synchronization.

```mermaid
graph TB
    subgraph "Static Analysis Environment"
        LocalBase["Local Base<br/>0x00400000"]
        LocalAddr["Local Address<br/>0x00401234"]
    end
    
    subgraph "Dynamic Analysis Environment"
        RemoteBase["Remote Base<br/>0x7FFE0000"]
        RemoteAddr["Remote Address<br/>0x7FFE1234"]
    end
    
    subgraph "Translation Engine"
        Rebase["rebase() / rebaseLocal()"]
        RebaseRemote["rebaseRemote()"]
    end
    
    RemoteAddr --> Rebase
    Rebase --> LocalAddr
    LocalAddr --> RebaseRemote
    RebaseRemote --> RemoteAddr
    
    LocalBase -.-> Rebase
    RemoteBase -.-> Rebase
```

Sources: [ext_ida/SyncPlugin.py:138-170](), [ext_ghidra/src/main/java/retsync/RetSyncPlugin.java:361-420]()

## Address Translation Implementation

### IDA Pro Implementation

The IDA Pro plugin implements address translation through the `RequestHandler` class with three core methods:

```mermaid
flowchart TD
    subgraph "RequestHandler Address Methods"
        rebase["rebase(base, offset)"]
        rebase_local["rebase_local(offset)"]
        rebase_remote["rebase_remote(offset)"]
        is_safe["is_safe(offset)"]
    end
    
    subgraph "Address State"
        base["self.base<br/>(Local image base)"]
        base_remote["self.base_remote<br/>(Remote image base)"]
    end
    
    subgraph "Safety Validation"
        segm_check["idc.get_segm_start()<br/>segment validation"]
    end
    
    rebase --> rebase_local
    rebase --> is_safe
    rebase_local --> base
    rebase_local --> base_remote
    rebase_remote --> base
    rebase_remote --> base_remote
    is_safe --> segm_check
```

The `rebase()` method serves as the primary entry point, updating the remote base address and delegating to `rebase_local()` for the actual translation. Address safety is validated through `is_safe()` to ensure the translated address falls within valid memory segments.

Sources: [ext_ida/SyncPlugin.py:138-170]()

### Ghidra Implementation

Ghidra implements similar functionality with additional support for raw address mode:

```mermaid
flowchart TD
    subgraph "RetSyncPlugin Address Methods"
        rebase_main["rebase(base, offset)"]
        rebaseLocal["rebaseLocal(Address)"]
        rebaseRemote["rebaseRemote(Address)"]
        raw_check["bUseRawAddr check"]
    end
    
    subgraph "Address Objects"
        imageBaseLocal["imageBaseLocal"]
        imageBaseRemote["imageBaseRemote"]
        AddressSpace["AddressSpace validation"]
    end
    
    rebase_main --> rebaseLocal
    rebaseLocal --> raw_check
    raw_check -->|false| imageBaseLocal
    raw_check -->|false| imageBaseRemote
    raw_check -->|true| ReturnDirect["Return address directly"]
    rebaseLocal --> AddressSpace
    rebaseRemote --> raw_check
```

The Ghidra implementation includes `bUseRawAddr` configuration to bypass address translation when working with raw addresses, and performs `AddressSpace` validation to ensure translated addresses remain within loaded memory space.

Sources: [ext_ghidra/src/main/java/retsync/RetSyncPlugin.java:361-420]()

## ASLR Handling Strategy

### Base Address Tracking

ret-sync handles ASLR by maintaining separate base addresses for local and remote contexts:

| Component | Local Base Source | Remote Base Source |
|-----------|-------------------|-------------------|
| IDA Pro | `idaapi.get_imagebase()` | Updated via `req_rbase()` or `rebase()` |
| Ghidra | `program.getImageBase()` | Updated via `setRemoteBase()` |
| Binary Ninja | Similar pattern | Similar pattern |

### Dynamic Base Updates

The system updates remote base addresses through multiple mechanisms:

```mermaid
sequenceDiagram
    participant D as "Debugger"
    participant Broker as "Broker"
    participant Handler as "RequestHandler"
    participant Disasm as "Disassembler"
    
    Note over D,Disasm: Base Address Discovery
    D->>Broker: [sync]{"type":"loc","base":0x7FFE0000,"offset":0x7FFE1234}
    Broker->>Handler: Location update with base
    Handler->>Handler: rebase(base, offset)
    Handler->>Handler: Update self.base_remote
    Handler->>Disasm: Jump to translated address
    
    Note over D,Disasm: Explicit Base Setting
    D->>Broker: [sync]{"type":"rbase","rbase":0x7FFE0000}
    Broker->>Handler: req_rbase(hash)
    Handler->>Handler: self.base_remote = rbase
```

Sources: [ext_ida/SyncPlugin.py:218-221](), [ext_ida/SyncPlugin.py:202-217]()

## Address Safety and Validation

### IDA Pro Safety Checks

The IDA Pro implementation includes comprehensive safety validation:

```mermaid
flowchart TD
    offset_input["Input: offset"]
    
    subgraph "Safety Validation Chain"
        base_check["base > offset check"]
        is_safe_call["is_safe(offset)"]
        segm_start["idc.get_segm_start(offset)"]
        badaddr_check["Compare with BADADDR"]
    end
    
    subgraph "Error Handling"
        unsafe_log["rs_log('unsafe addr')"]
        return_none["return None"]
    end
    
    offset_input --> base_check
    base_check -->|fail| unsafe_log
    base_check -->|pass| is_safe_call
    is_safe_call --> segm_start
    segm_start --> badaddr_check
    badaddr_check -->|BADADDR| unsafe_log
    badaddr_check -->|valid| continue["Continue processing"]
    unsafe_log --> return_none
```

The safety system prevents crashes by rejecting addresses that fall outside valid memory segments or represent invalid memory regions.

Sources: [ext_ida/SyncPlugin.py:134-156]()

### Ghidra Safety Checks

Ghidra implements safety through address space validation:

```mermaid
flowchart TD
    address_input["Input: Address"]
    
    subgraph "Ghidra Safety Chain"
        overflow_check["AddressOverflowException catch"]
        address_space["dest.getAddressSpace()"]
        loaded_memory["isLoadedMemorySpace()"]
    end
    
    subgraph "Error Responses"
        overflow_log["Log wrap error"]
        space_log["Log unsafe rebase"]
        return_null["return null"]
    end
    
    address_input --> overflow_check
    overflow_check -->|exception| overflow_log
    overflow_check -->|success| address_space
    address_space --> loaded_memory
    loaded_memory -->|false| space_log
    loaded_memory -->|true| valid_address["Return valid address"]
    overflow_log --> return_null
    space_log --> return_null
```

Sources: [ext_ghidra/src/main/java/retsync/RetSyncPlugin.java:379-391]()

## Configuration Options

### Raw Address Mode

Ghidra supports bypassing address translation entirely through the `bUseRawAddr` configuration:

| Setting | Effect | Use Case |
|---------|--------|----------|
| `bUseRawAddr = false` | Full address translation | Standard ASLR environments |
| `bUseRawAddr = true` | No address translation | Embedded systems, firmware analysis |

This setting is configured in the `.sync` configuration file under the `[GENERAL]` section.

Sources: [ext_ghidra/src/main/java/retsync/RetSyncPlugin.java:296-301](), [ext_ghidra/src/main/java/retsync/RetSyncPlugin.java:373-374]()

## Platform-Specific Considerations

### Debugger Dialect Handling

Different debuggers report addresses in platform-specific formats, but the address translation layer abstracts these differences:

```mermaid
graph LR
    subgraph "Debugger Outputs"
        GDB_Addr["GDB: 0x7ffff7a0d000"]
        WinDbg_Addr["WinDbg: 00007ffff7a0d000"]
        x64dbg_Addr["x64dbg: 7FFFF7A0D000"]
    end
    
    subgraph "Normalization Layer"
        Parse["Address parsing"]
        Validate["Format validation"]
    end
    
    subgraph "Translation Core"
        Rebase["rebase() methods"]
    end
    
    subgraph "Disassembler Targets"
        IDA_Addr["IDA: 0x00401000"]
        Ghidra_Addr["Ghidra: 00401000"]
        BN_Addr["Binary Ninja: 0x401000"]
    end
    
    GDB_Addr --> Parse
    WinDbg_Addr --> Parse
    x64dbg_Addr --> Parse
    Parse --> Validate
    Validate --> Rebase
    Rebase --> IDA_Addr
    Rebase --> Ghidra_Addr
    Rebase --> BN_Addr
```

The system handles platform differences in address representation while maintaining consistent internal address translation logic.

Sources: [ext_ida/SyncPlugin.py:511-520](), Configuration system handles debugger dialects

---

# Page: Debugger Plugins

# Debugger Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ext_gdb/sync.py](ext_gdb/sync.py)

</details>



This document covers the debugger-side plugins that integrate with various debuggers to provide real-time synchronization with static analysis tools. These plugins capture dynamic execution context and forward it through the ret-sync communication infrastructure.

For information about disassembler-side integration, see [Disassembler Plugins](#4). For details about the underlying communication protocol, see [Network Communication Protocol](#5.3).

## Architecture Overview

Debugger plugins serve as the dynamic analysis endpoints in the ret-sync architecture. They hook into debugger events, extract execution context, and communicate with disassemblers through a centralized dispatcher system.

### Plugin Integration Architecture

```mermaid
graph TB
    subgraph "Debugger Environments"
        GDB["GDB Process"]
        WinDbg["WinDbg Process"] 
        x64dbg["x64dbg Process"]
        LLDB["LLDB Process"]
        OllyDbg["OllyDbg Process"]
    end
    
    subgraph "Plugin Layer"
        GDB_Plugin["sync.py<br/>GdbCommand classes"]
        WinDbg_Plugin["sync.dll<br/>WinDbg Extension"]
        x64dbg_Plugin["x64dbg_sync.dll<br/>x64dbg Plugin"]
        LLDB_Plugin["sync.py<br/>LLDB Commands"]
        Olly_Plugin["OllyDbg Plugin"]
    end
    
    subgraph "Core Components"
        Tunnel["Tunnel Class<br/>Socket Communication"]
        EventHandlers["Event Handlers<br/>stop_handler, cont_handler"]
        CommandProcessor["Command Processor<br/>WrappedCommand classes"]
        DbgHelp["DbgHelp Class<br/>get_maps, get_pc"]
    end
    
    subgraph "Communication Infrastructure"
        Socket["TCP Socket<br/>Port 9100"]
        Dispatcher["Dispatcher Process<br/>Message Router"]
    end
    
    GDB --> GDB_Plugin
    WinDbg --> WinDbg_Plugin
    x64dbg --> x64dbg_Plugin
    LLDB --> LLDB_Plugin
    OllyDbg --> Olly_Plugin
    
    GDB_Plugin --> Tunnel
    WinDbg_Plugin --> Socket
    x64dbg_Plugin --> Socket
    LLDB_Plugin --> Tunnel
    Olly_Plugin --> Socket
    
    GDB_Plugin --> EventHandlers
    GDB_Plugin --> CommandProcessor
    GDB_Plugin --> DbgHelp
    
    Tunnel --> Socket
    Socket --> Dispatcher
```

Sources: [README.md:75-95](), [ext_gdb/sync.py:226-292](), [ext_gdb/sync.py:387-409]()

### Common Plugin Patterns

All debugger plugins follow a consistent architectural pattern with these core components:

```mermaid
graph LR
    subgraph "Plugin Core Pattern"
        Init["Plugin Initialization<br/>load_configuration()"]
        EventHook["Event Hooking<br/>stop/cont/exit handlers"]
        CmdReg["Command Registration<br/>Custom debugger commands"]
        CommTunnel["Communication Tunnel<br/>TCP socket to dispatcher"]
    end
    
    subgraph "Runtime Cycle"
        DebugEvent["Debug Event<br/>Breakpoint, Step, etc"]
        ContextCapture["Context Capture<br/>PC, memory maps, modules"]
        MessageSend["Message Construction<br/>JSON protocol"]
        NetworkSend["Network Transmission<br/>TCP to dispatcher"]
    end
    
    Init --> EventHook
    Init --> CmdReg
    Init --> CommTunnel
    
    EventHook --> DebugEvent
    DebugEvent --> ContextCapture
    ContextCapture --> MessageSend
    MessageSend --> NetworkSend
    NetworkSend --> CommTunnel
```

Sources: [ext_gdb/sync.py:387-409](), [ext_gdb/sync.py:1034-1067](), [ext_gdb/sync.py:465-481]()

## Supported Debugger Integrations

### Plugin Capabilities Matrix

| Debugger | Plugin Type | Binary Name | Key Features | Platform Support |
|----------|-------------|-------------|--------------|-------------------|
| GDB | Python Script | `sync.py` | Full command set, beautiful backtrace, memory patching | Linux, macOS, Windows |
| WinDbg | Native Extension | `sync.dll` | Kernel debugging, synthetic modules, DML output | Windows |
| x64dbg | Native Plugin | `x64dbg_sync.dll` | User-mode debugging, command translation | Windows |
| LLDB | Python Script | `sync.py` | Basic synchronization, event handling | macOS, Linux |
| OllyDbg | Native Plugin | Various DLLs | Legacy support, basic sync | Windows |

Sources: [README.md:75-95](), [README.md:495-517]()

### Command Dialect Translation

Each debugger has its own command syntax, which ret-sync normalizes through dialect-specific translation:

```mermaid
graph TD
    subgraph "Universal Commands"
        Sync["sync - Start synchronization"]
        Syncoff["syncoff - Stop synchronization"] 
        Cmt["cmt - Add comment"]
        Bp["Set breakpoint"]
        Step["Single step"]
    end
    
    subgraph "GDB Dialect"
        GDB_Sync["sync"]
        GDB_Cmt["cmt"]
        GDB_Bp["b *address"]
        GDB_Step["si"]
    end
    
    subgraph "WinDbg Dialect"
        WinDbg_Sync["!sync"]
        WinDbg_Cmt["!cmt"]
        WinDbg_Bp["bp address"]
        WinDbg_Step["t"]
    end
    
    subgraph "x64dbg Dialect"
        x64_Sync["!sync"]
        x64_Cmt["!cmt"]
        x64_Bp["bp address"]
        x64_Step["sti"]
    end
    
    Sync --> GDB_Sync
    Sync --> WinDbg_Sync
    Sync --> x64_Sync
    
    Cmt --> GDB_Cmt
    Cmt --> WinDbg_Cmt
    Cmt --> x64_Cmt
    
    Bp --> GDB_Bp
    Bp --> WinDbg_Bp
    Bp --> x64_Bp
    
    Step --> GDB_Step
    Step --> WinDbg_Step
    Step --> x64_Step
```

Sources: [README.md:526-571](), [README.md:684-990]()

## Core Plugin Architecture (GDB Example)

The GDB plugin demonstrates the complete plugin architecture pattern used across all debugger integrations:

### Class Hierarchy and Responsibilities

```mermaid
graph TB
    subgraph "Main Plugin Classes"
        Sync["Sync<br/>gdb.Command<br/>Main controller"]
        WrappedCommand["WrappedCommand<br/>Base class with error handling"]
        DbgHelp["DbgHelp<br/>Static utility methods"]
        Tunnel["Tunnel<br/>Socket communication"]
        Poller["Poller<br/>threading.Thread<br/>Async message polling"]
    end
    
    subgraph "Command Classes"
        Syncoff["Syncoff<br/>WrappedCommand"]
        Cmt["Cmt<br/>WrappedCommand"] 
        Rln["Rln<br/>WrappedCommand"]
        Bbt["Bbt<br/>WrappedCommand"]
        Translate["Translate<br/>WrappedCommand"]
    end
    
    subgraph "Utility Functions"
        GetMaps["get_maps()<br/>Parse /proc/pid/maps"]
        GetPc["get_pc()<br/>Extract program counter"]
        GdbExecute["gdb_execute()<br/>Command execution wrapper"]
    end
    
    Sync --> WrappedCommand
    WrappedCommand --> Syncoff
    WrappedCommand --> Cmt
    WrappedCommand --> Rln
    WrappedCommand --> Bbt
    WrappedCommand --> Translate
    
    Sync --> Tunnel
    Sync --> Poller
    Sync --> DbgHelp
    
    DbgHelp --> GetMaps
    DbgHelp --> GetPc
    DbgHelp --> GdbExecute
```

Sources: [ext_gdb/sync.py:84-224](), [ext_gdb/sync.py:368-385](), [ext_gdb/sync.py:387-542]()

### Event Handling Flow

```mermaid
sequenceDiagram
    participant GDB as "GDB Process"
    participant Plugin as "sync.py Plugin"
    participant Tunnel as "Tunnel Socket"
    participant Dispatcher as "Dispatcher"
    
    Note over GDB,Dispatcher: Plugin Initialization
    GDB->>Plugin: Load sync.py
    Plugin->>Plugin: load_configuration()
    Plugin->>GDB: Register event handlers
    Plugin->>GDB: Register commands
    
    Note over GDB,Dispatcher: Synchronization Start
    GDB->>Plugin: User runs 'sync' command
    Plugin->>Tunnel: Create socket connection
    Tunnel->>Dispatcher: TCP connect to port 9100
    Plugin->>Dispatcher: Send new_dbg notice
    Plugin->>Plugin: Start Poller thread
    
    Note over GDB,Dispatcher: Runtime Synchronization
    GDB->>Plugin: stop_handler() on breakpoint
    Plugin->>Plugin: get_pc(), get_maps()
    Plugin->>Plugin: locate() - find module info
    Plugin->>Dispatcher: Send [sync] location message
    
    Note over GDB,Dispatcher: Command Execution
    GDB->>Plugin: User runs 'cmt "comment"'
    Plugin->>Plugin: Validate sync state
    Plugin->>Dispatcher: Send [sync] comment message
```

Sources: [ext_gdb/sync.py:401-404](), [ext_gdb/sync.py:487-498](), [ext_gdb/sync.py:519-541]()

## Communication Protocol Integration

### Message Types and Structure

Debugger plugins generate JSON messages in standardized formats:

| Message Type | Purpose | Example Payload |
|--------------|---------|-----------------|
| `[notice]` | Control messages | `{"type":"new_dbg","dialect":"gdb"}` |
| `[sync]` | Synchronization data | `{"type":"loc","base":0x400000,"offset":0x1234}` |
| Command responses | Data replies | Symbol names, memory dumps, etc. |

### Address Translation and Module Management

```mermaid
graph LR
    subgraph "Runtime Context"
        PC["Program Counter<br/>get_pc()"]
        Maps["Memory Maps<br/>get_maps()"]
        ModInfo["Module Info<br/>get_mod_by_addr()"]
    end
    
    subgraph "Address Translation"
        LocalAddr["Local Address<br/>Debugger space"]
        RemoteAddr["Remote Address<br/>Disassembler space"]
        Rebase["Address Rebasing<br/>ASLR compensation"]
    end
    
    subgraph "Message Construction"
        LocMsg["Location Message<br/>[sync] type:loc"]
        ModMsg["Module Message<br/>[notice] type:module"]
        BaseMsg["Base Message<br/>[sync] type:rbase"]
    end
    
    PC --> ModInfo
    Maps --> ModInfo
    ModInfo --> LocalAddr
    LocalAddr --> Rebase
    Rebase --> RemoteAddr
    
    LocalAddr --> LocMsg
    ModInfo --> ModMsg
    RemoteAddr --> BaseMsg
```

Sources: [ext_gdb/sync.py:160-199](), [ext_gdb/sync.py:428-464](), [ext_gdb/sync.py:215-224]()

## Configuration and Initialization

### Configuration Loading Process

Debugger plugins follow a consistent configuration loading pattern:

1. **Search Locations**: Check multiple paths for `.sync` configuration files
2. **Section Parsing**: Parse `[INTERFACE]`, `[GENERAL]`, and `[INIT]` sections
3. **Context Initialization**: Set up debugging context for embedded/special scenarios
4. **Network Configuration**: Configure host/port for dispatcher communication

The `load_configuration()` function in GDB demonstrates this pattern:

Sources: [ext_gdb/sync.py:1034-1067](), [ext_gdb/sync.py:54-61]()

### Plugin Command Registration

Each plugin registers its command set with the host debugger:

```python
rs_commands = [Syncoff, Syncmodauto, Idblist, Idbn, Idb, Modlist, Cmt,
               Rcmt, Fcmt, Bc, Translate, Cmd, Rln, Bbt, Bx, Cc, Patch, Help]
```

Sources: [ext_gdb/sync.py:1075-1076]()

## Platform-Specific Considerations

### Windows Debuggers (WinDbg, x64dbg)
- Native DLL extensions with C/C++ implementation
- Kernel debugging support in WinDbg
- DML (Debugger Markup Language) enhanced output
- Synthetic module mapping for dynamic code

### Unix-like Debuggers (GDB, LLDB)  
- Python script-based implementation
- `/proc/pid/maps` parsing for memory layout
- Support for embedded/bare-metal debugging contexts
- Qt Creator integration considerations

### Legacy Debuggers (OllyDbg)
- Limited feature set due to API constraints
- Basic synchronization and commenting only
- Windows-only support

Sources: [README.md:377-517](), [README.md:196-228]()

---

# Page: GDB Plugin

# GDB Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ext_gdb/sync.py](ext_gdb/sync.py)

</details>



This document covers the GDB plugin implementation for ret-sync, which enables synchronization between GDB debugger sessions and static analysis tools like IDA Pro, Ghidra, and Binary Ninja. The plugin provides a comprehensive command interface and real-time communication infrastructure to bridge dynamic and static analysis workflows.

For information about other debugger integrations, see [Debugger Plugins](#3). For details about the communication protocol, see [Network Communication Protocol](#5.3).

## Architecture Overview

The GDB plugin operates as a Python extension that integrates with GDB's command system and event framework. It establishes TCP connections to the ret-sync dispatcher and maintains bidirectional communication for location synchronization, comment sharing, and command execution.

### Core System Components

```mermaid
graph TB
    subgraph "GDB Python Extension"
        Sync["Sync Class<br/>(Main Controller)"]
        Tunnel["Tunnel Class<br/>(TCP Communication)"]
        Poller["Poller Thread<br/>(Message Polling)"]
        DbgHelp["DbgHelp Class<br/>(GDB Operations)"]
    end
    
    subgraph "Command System"
        WrappedCommand["WrappedCommand<br/>(Base Class)"]
        Cmt["Cmt Command"]
        Bc["Bc Command"]
        Rln["Rln Command"]
        Cc["Cc Command"]
        Others["16+ Other Commands"]
    end
    
    subgraph "External Systems"
        GDB_Core["GDB Core"]
        Dispatcher["ret-sync Dispatcher"]
        Config["Configuration Files"]
    end
    
    Sync --> Tunnel
    Sync --> Poller
    Sync --> DbgHelp
    WrappedCommand --> Cmt
    WrappedCommand --> Bc
    WrappedCommand --> Rln
    WrappedCommand --> Cc
    WrappedCommand --> Others
    
    Sync --> GDB_Core
    Tunnel --> Dispatcher
    Sync --> Config
    
    GDB_Core --> Sync
    Poller --> Tunnel
```

**Sources:** [ext_gdb/sync.py:387-409](), [ext_gdb/sync.py:226-292](), [ext_gdb/sync.py:312-366](), [ext_gdb/sync.py:84-224]()

## Core Classes

### Sync Class

The `Sync` class serves as the main controller, extending `gdb.Command` and managing the plugin's lifecycle. It handles connection establishment, state management, and event coordination.

| Property | Type | Purpose |
|----------|------|---------|
| `cfg` | `user_conf` | Configuration settings |
| `tunnel` | `Tunnel` | TCP connection to dispatcher |
| `poller` | `Poller` | Background message polling thread |
| `base` | `int` | Current module base address |
| `offset` | `int` | Current program counter offset |
| `maps` | `list` | Process memory mappings |
| `auto` | `bool` | Automatic module switching flag |

Key methods include `locate()` for address synchronization, `mod_info()` for module resolution, and event handlers for GDB lifecycle events.

**Sources:** [ext_gdb/sync.py:387-542]()

### Tunnel Class

The `Tunnel` class manages TCP communication with the ret-sync dispatcher using JSON message formatting.

```mermaid
sequenceDiagram
    participant S as "Sync Controller"
    participant T as "Tunnel"
    participant D as "Dispatcher"
    
    S->>T: "__init__(host, port)"
    T->>D: "TCP connect"
    D-->>T: "connection established"
    T-->>S: "self.sync = True"
    
    S->>T: "send(json_message)"
    T->>D: "socket.send(encoded_msg)"
    
    T->>D: "poll() - non-blocking recv"
    D-->>T: "response_data"
    T-->>S: "decoded_message"
```

**Sources:** [ext_gdb/sync.py:226-292]()

### DbgHelp Class

The `DbgHelp` class provides static helper methods for GDB operations, process introspection, and memory mapping analysis.

| Method | Purpose |
|--------|---------|
| `gdb_execute()` | Execute GDB commands with output capture |
| `get_maps()` | Parse process memory mappings |
| `get_mod_by_addr()` | Find module containing given address |
| `get_mod_by_name()` | Find module by name |
| `get_pc()` | Get current program counter value |

**Sources:** [ext_gdb/sync.py:84-224]()

## Command System Architecture

The plugin implements a comprehensive command system using inheritance from `WrappedCommand`, which provides error handling and state validation.

### Command Hierarchy

```mermaid
graph TD
    GDB_Command["gdb.Command<br/>(GDB Native)"]
    WrappedCommand["WrappedCommand<br/>(Base Class)"]
    
    subgraph "Synchronization Commands"
        Sync_Cmd["sync<br/>(Connection)"]
        Syncoff["syncoff<br/>(Disconnect)"]
        Syncmodauto["syncmodauto<br/>(Auto Mode)"]
    end
    
    subgraph "Module Management"
        Idblist["idblist<br/>(List IDBs)"]
        Idbn["idbn<br/>(Switch IDB)"]
        Idb["idb<br/>(Set Module)"]
        Modlist["modlist<br/>(List Modules)"]
    end
    
    subgraph "Analysis Commands"
        Cmt["cmt<br/>(Add Comment)"]
        Rcmt["rcmt<br/>(Reset Comment)"]
        Fcmt["fcmt<br/>(Function Comment)"]
        Bc["bc<br/>(Color Control)"]
        Rln["rln<br/>(Resolve Symbol)"]
        Bbt["bbt<br/>(Better Backtrace)"]
        Cc["cc<br/>(Continue to Cursor)"]
    end
    
    subgraph "Data Commands"
        Bx["bx<br/>(Examine Symbol)"]
        Patch["patch<br/>(Memory Patch)"]
        Cmd["cmd<br/>(Execute & Comment)"]
        Translate["translate<br/>(Address Rebase)"]
    end
    
    GDB_Command --> WrappedCommand
    GDB_Command --> Sync_Cmd
    
    WrappedCommand --> Syncoff
    WrappedCommand --> Syncmodauto
    WrappedCommand --> Idblist
    WrappedCommand --> Idbn
    WrappedCommand --> Idb
    WrappedCommand --> Modlist
    WrappedCommand --> Cmt
    WrappedCommand --> Rcmt
    WrappedCommand --> Fcmt
    WrappedCommand --> Bc
    WrappedCommand --> Rln
    WrappedCommand --> Bbt
    WrappedCommand --> Cc
    WrappedCommand --> Bx
    WrappedCommand --> Patch
    WrappedCommand --> Cmd
    WrappedCommand --> Translate
```

**Sources:** [ext_gdb/sync.py:368-385](), [ext_gdb/sync.py:543-1032]()

### Key Commands

#### Location Synchronization Commands

- `sync [host]` - Establish connection to dispatcher
- `syncoff` - Terminate synchronization session  
- `cc` - Continue execution to current cursor position in disassembler

#### Comment and Annotation Commands

- `cmt <text>` - Add comment at current location
- `rcmt <text>` - Reset comment at current location
- `fcmt <text>` - Add function comment
- `cmd <command>` - Execute GDB command and add output as comment

#### Module and Symbol Commands

- `idb <module>` - Switch active analysis to specified module
- `rln <address>` - Resolve address to symbol name
- `bx <format> <symbol>` - Examine memory at symbol location

**Sources:** [ext_gdb/sync.py:692-1000]()

## Message Protocol Integration

The plugin communicates using JSON messages with specific type identifiers:

| Message Type | Direction | Purpose |
|--------------|-----------|---------|
| `[notice]` | Bidirectional | System notifications and status |
| `[sync]` | Bidirectional | Synchronization data exchange |

### Message Flow Example

```mermaid
sequenceDiagram
    participant G as "GDB sync.py"
    participant D as "Dispatcher"
    participant I as "IDA Plugin"
    
    Note over G,I: Connection Establishment
    G->>D: "[notice]{\"type\":\"new_dbg\",\"dialect\":\"gdb\"}"
    D->>I: "Route new debugger connection"
    
    Note over G,I: Location Synchronization  
    G->>D: "[sync]{\"type\":\"loc\",\"base\":4194304,\"offset\":4198196}"
    D->>I: "Forward location update"
    I->>I: "jumpto() + highlight"
    
    Note over G,I: Bidirectional Commands
    I->>D: "[sync]{\"type\":\"bp\",\"addr\":\"0x401234\"}"
    D->>G: "b *0x401234"
    G->>G: "gdb.execute() breakpoint"
```

**Sources:** [ext_gdb/sync.py:533](), [ext_gdb/sync.py:458](), [ext_gdb/sync.py:282]()

## Configuration System

The plugin loads configuration from `.sync` files in predefined locations, supporting multiple sections:

| Section | Keys | Purpose |
|---------|------|---------|
| `[INTERFACE]` | `host`, `port` | Network connection settings |
| `[GENERAL]` | `use_tmp_logging_file` | Logging behavior control |
| `[INIT]` | `context` | Embedded device context data |

**Sources:** [ext_gdb/sync.py:1034-1067](), [ext_gdb/sync.py:55-57]()

## Event Handling System

The plugin integrates with GDB's event system to provide automatic synchronization:

### Event Handlers

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connected: "sync command"
    
    state Connected {
        [*] --> Running
        Running --> Stopped: "stop_handler()"
        Stopped --> Running: "cont_handler()"
        
        state Stopped {
            [*] --> LocationSync
            LocationSync --> PollEnable: "locate()"
            PollEnable --> [*]
        }
        
        state Running {
            [*] --> PollDisable
            PollDisable --> [*]
        }
    }
    
    Connected --> Disconnected: "exit_handler()"
    Connected --> Disconnected: "syncoff command"
```

Event handler implementations:
- `stop_handler()` - Triggers location synchronization and enables polling
- `cont_handler()` - Disables polling during execution
- `exit_handler()` - Cleanup and connection termination
- `newobj_handler()` - Forces memory mapping refresh

**Sources:** [ext_gdb/sync.py:401-404](), [ext_gdb/sync.py:483-503]()

## Background Polling System

The `Poller` class runs in a dedicated thread to handle incoming messages without blocking GDB operations:

### Threading Architecture

```mermaid
graph LR
    subgraph "Main GDB Thread"
        GDB_Core["GDB Core"]
        Sync_Commands["Command Handlers"]
        Event_Handlers["Event Handlers"]
    end
    
    subgraph "Background Thread"
        Poller_Thread["Poller.run()"]
        Poll_Method["poll() Method"]
        Message_Queue["Message Processing"]
    end
    
    subgraph "Communication"
        TCP_Socket["TCP Socket"]
        Post_Event["gdb.post_event()"]
    end
    
    GDB_Core --> Event_Handlers
    Event_Handlers --> Poller_Thread
    Poller_Thread --> Poll_Method
    Poll_Method --> TCP_Socket
    Poll_Method --> Post_Event
    Post_Event --> Sync_Commands
```

The poller ensures thread safety by using `gdb.post_event()` to execute commands in the main GDB thread context.

**Sources:** [ext_gdb/sync.py:312-366](), [ext_gdb/sync.py:294-309]()

---

# Page: WinDbg Extension

# WinDbg Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ext_windbg/sync/sync/sync.cpp](ext_windbg/sync/sync/sync.cpp)
- [ext_windbg/sync/sync/sync.def](ext_windbg/sync/sync/sync.def)
- [ext_windbg/sync/sync/sync.vcxproj](ext_windbg/sync/sync/sync.vcxproj)
- [ext_windbg/sync/sync/tunnel.cpp](ext_windbg/sync/sync/tunnel.cpp)
- [ext_windbg/sync/sync/tunnel.h](ext_windbg/sync/sync/tunnel.h)

</details>



The WinDbg Extension is a Windows debugger plugin that enables real-time synchronization between WinDbg debugging sessions and disassembler tools like IDA Pro, Ghidra, and Binary Ninja. This extension implements the debugger-side communication protocol and provides a comprehensive command interface for controlling synchronization behavior.

For information about the communication protocol details, see [Network Communication Protocol](#5.3). For debugger command translation across platforms, see [Debugger Command Dialects](#5.2).

## Architecture Overview

The WinDbg extension is implemented as a native Windows DLL that integrates with WinDbg's extension framework. It manages bi-directional communication with the ret-sync dispatcher and handles debugger state changes.

### Core Component Structure

```mermaid
graph TB
    subgraph "WinDbg Extension (sync.dll)"
        ExtInit["DebugExtensionInitialize()"]
        ExtNotify["DebugExtensionNotify()"]
        ExtUninit["DebugExtensionUninitialize()"]
        
        subgraph "Command Interface"
            SyncCmd["sync()"]
            SyncOff["syncoff()"]
            CmtCmd["cmt(), rcmt(), fcmt()"]
            IdbCmd["idb(), idbn(), idblist()"]
            ModCmd["modlist(), modmap()"]
            JmpCmd["jmpto()"]
        end
        
        subgraph "State Management"
            UpdateState["UpdateState()"]
            EventFilter["EventFilterCb()"]
            PollTimer["PollTimerCb()"]
        end
        
        subgraph "Network Layer"
            TunnelCreate["TunnelCreate()"]
            TunnelSend["TunnelSend()"]
            TunnelReceive["TunnelReceive()"]
        end
        
        subgraph "WinDbg Interfaces"
            ExtClient["g_ExtClient (IDebugClient4)"]
            ExtControl["g_ExtControl (IDebugControl)"]
            ExtSymbols["g_ExtSymbols (IDebugSymbols3)"]
            ExtRegisters["g_ExtRegisters (IDebugRegisters)"]
        end
    end
    
    ExtInit --> ExtClient
    ExtInit --> ExtControl
    ExtInit --> ExtSymbols
    ExtInit --> ExtRegisters
    
    SyncCmd --> TunnelCreate
    UpdateState --> TunnelSend
    ExtNotify --> EventFilter
    ExtNotify --> UpdateState
    EventFilter --> PollTimer
    PollTimer --> TunnelReceive
    
    TunnelSend --> Dispatcher["ret-sync Dispatcher"]
    TunnelReceive --> Dispatcher
```

Sources: [ext_windbg/sync/sync/sync.cpp:73-124](), [ext_windbg/sync/sync/sync.def:22-52](), [ext_windbg/sync/sync/tunnel.cpp:162-304]()

## Extension Lifecycle

The WinDbg extension follows the standard Windows debugger extension lifecycle with three main entry points:

### Initialization Process

```mermaid
sequenceDiagram
    participant WinDbg as "WinDbg Engine"
    participant Ext as "sync.dll"
    participant Config as "Configuration System"
    participant Timer as "Poll Timer"
    
    WinDbg->>Ext: DebugExtensionInitialize()
    Ext->>Ext: ExtQuery() - Get debug interfaces
    Ext->>Config: LoadConfigurationFile()
    Config-->>Ext: Host/Port settings
    Ext->>Timer: Initialize polling infrastructure
    Ext-->>WinDbg: Extension ready
    
    Note over WinDbg,Timer: Extension loaded, waiting for sync command
    
    WinDbg->>Ext: DebugExtensionNotify(SESSION_ACCESSIBLE)
    Ext->>Ext: EventFilterCb() - Check if event should be processed
    Ext->>Ext: UpdateState() - Send current location
    Ext->>Timer: CreatePollTimer() - Start command polling
```

The initialization sequence establishes the core debugging interfaces and loads configuration from the `.sync` file in the user's home directory.

Sources: [ext_windbg/sync/sync/sync.cpp:488-532](), [ext_windbg/sync/sync/sync.cpp:128-181](), [ext_windbg/sync/sync/sync.cpp:535-589]()

## Command System

The extension exports a comprehensive set of commands through the `sync.def` file. Each command implements specific synchronization functionality:

| Command Group | Commands | Purpose |
|---------------|----------|---------|
| Connection | `sync`, `syncoff` | Establish/terminate connection to dispatcher |
| Annotation | `cmt`, `rcmt`, `fcmt`, `lbl` | Add comments and labels |
| Navigation | `jmpto` | Jump to specified address |
| Module Management | `idb`, `idbn`, `idblist`, `modlist` | Switch between analysis databases |
| Visualization | `bc` | Control background colors |
| Execution | `cmd`, `bpcmds` | Execute commands and manage breakpoints |

### Core Synchronization Commands

The primary `sync` command establishes connection to the dispatcher and initializes the synchronization session:

```mermaid
flowchart TD
    SyncStart["sync [host]"] --> CheckSynced{"Already synchronized?"}
    CheckSynced -->|Yes| UpdateOnly["UpdateState() only"]
    CheckSynced -->|No| ParseHost["Parse host argument"]
    ParseHost --> TunnelCreate["TunnelCreate(host, port)"]
    TunnelCreate -->|Success| GetIdentity["Identity() - Get debugger info"]
    TunnelCreate -->|Fail| SyncFailed["Connection failed"]
    GetIdentity --> SendNotice["Send [notice] new_dbg message"]
    SendNotice --> EnableSync["g_Synchronized = TRUE"]
    EnableSync --> UpdateState["UpdateState() - Send location"]
    UpdateState --> StartPolling["CreatePollTimer()"]
```

Sources: [ext_windbg/sync/sync/sync.cpp:614-677](), [ext_windbg/sync/sync/sync.cpp:681-701]()

## Network Communication

The extension uses a custom TCP-based protocol implemented in the tunnel module. Communication is JSON-based with message types prefixed by `[sync]` or `[notice]`:

### Message Flow Architecture

```mermaid
sequenceDiagram
    participant WinDbg as "WinDbg Extension"
    participant Socket as "TCP Socket"
    participant Dispatcher as "ret-sync Dispatcher"
    
    Note over WinDbg,Dispatcher: Connection Establishment
    WinDbg->>Socket: TunnelCreate("127.0.0.1", "9100")
    Socket->>Dispatcher: TCP connection
    WinDbg->>Dispatcher: [notice]{"type":"new_dbg","dialect":"windbg"}
    
    Note over WinDbg,Dispatcher: Real-time Synchronization
    WinDbg->>Dispatcher: [sync]{"type":"loc","base":base,"offset":offset}
    Dispatcher-->>WinDbg: Commands (via polling)
    
    Note over WinDbg,Dispatcher: Command Polling
    WinDbg->>WinDbg: PollTimerCb() every 100ms
    WinDbg->>Dispatcher: TunnelPoll() - non-blocking receive
    Dispatcher-->>WinDbg: Debugger commands
    WinDbg->>WinDbg: Execute received commands
```

The polling mechanism uses a timer callback (`PollTimerCb`) that fires every `TIMER_PERIOD` (100ms) to check for incoming commands from the dispatcher.

Sources: [ext_windbg/sync/sync/tunnel.cpp:174-304](), [ext_windbg/sync/sync/sync.cpp:387-416](), [ext_windbg/sync/sync/sync.cpp:311-348]()

## Event Handling and State Updates

The extension monitors WinDbg debug events through the `DebugExtensionNotify` callback and maintains synchronization with the disassembler:

### State Update Process

```mermaid
flowchart TD
    DebugEvent["Debug Event Occurs"] --> NotifyCallback["DebugExtensionNotify()"]
    NotifyCallback --> EventFilter["EventFilterCb()"]
    EventFilter --> CheckIgnore{"Should ignore event?"}
    CheckIgnore -->|Yes| EndProcess["Skip synchronization"]
    CheckIgnore -->|No| UpdateState["UpdateState()"]
    
    UpdateState --> GetOffset["GetInstructionOffset(&g_Offset)"]
    GetOffset --> GetModule["GetModuleByOffset(g_Offset, &g_Base)"]
    GetModule --> CheckNewModule{"g_Base != PrevBase?"}
    CheckNewModule -->|Yes| SendModule["Send module notice"]
    CheckNewModule -->|No| SendLocation["Send location only"]
    SendModule --> SendLocation
    SendLocation --> TunnelSend["TunnelSend([sync] message)"]
```

The `UpdateState()` function is central to maintaining synchronization. It queries the current instruction pointer, resolves the containing module, and sends location updates to the dispatcher.

Sources: [ext_windbg/sync/sync/sync.cpp:184-252](), [ext_windbg/sync/sync/sync.cpp:419-484]()

## Configuration System

The extension supports configuration through a `.sync` file located in the user's profile directory:

### Configuration File Structure

| Section | Key | Default | Purpose |
|---------|-----|---------|---------|
| `[INTERFACE]` | `host` | `127.0.0.1` | Dispatcher hostname |
| `[INTERFACE]` | `port` | `9100` | Dispatcher port |

The `LoadConfigurationFile()` function reads these settings during initialization, allowing users to customize the connection parameters without recompiling the extension.

Sources: [ext_windbg/sync/sync/sync.cpp:128-181](), [ext_windbg/sync/sync/sync.cpp:527-529]()

## Module and Database Management

The extension provides sophisticated module management capabilities that enable switching between different analysis databases:

### IDB Management Commands

```mermaid
flowchart LR
    subgraph "Module Discovery"
        ModList["!modlist"] --> ForEach["!for_each_module command"]
        ForEach --> ParseOutput["Parse module information"]
    end
    
    subgraph "Database Selection"
        IdbList["!idblist"] --> SendNotice["Send idb_list notice"]
        SendNotice --> ReceiveList["Receive available databases"]
        ReceiveList --> DisplayDML["Display DML links"]
    end
    
    subgraph "Database Switch"
        IdbN["!idbn <num>"] --> GetImgName["Extract image name"]
        GetImgName --> FindModule["GetModuleByImageName()"]
        FindModule --> SendRbase["Send rbase message"]
        
        Idb["!idb <module>"] --> GetModByName["GetModuleByModuleName2()"]
        GetModByName --> SendModNotice["Send module notice"]
        SendModNotice --> SendRbase
    end
```

The module management system allows users to switch the active analysis database based on the currently loaded modules in the debugger, enabling multi-binary analysis workflows.

Sources: [ext_windbg/sync/sync/sync.cpp:1124-1201](), [ext_windbg/sync/sync/sync.cpp:1204-1292](), [ext_windbg/sync/sync/sync.cpp:1296-1364](), [ext_windbg/sync/sync/sync.cpp:1369-1413]()

---

# Page: x64dbg Plugin

# x64dbg Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ext_x64dbg/x64dbg_sync/core.cpp](ext_x64dbg/x64dbg_sync/core.cpp)
- [ext_x64dbg/x64dbg_sync/core.h](ext_x64dbg/x64dbg_sync/core.h)
- [ext_x64dbg/x64dbg_sync/sync.cpp](ext_x64dbg/x64dbg_sync/sync.cpp)
- [ext_x64dbg/x64dbg_sync/sync.h](ext_x64dbg/x64dbg_sync/sync.h)
- [ext_x64dbg/x64dbg_sync/tunnel.cpp](ext_x64dbg/x64dbg_sync/tunnel.cpp)
- [ext_x64dbg/x64dbg_sync/tunnel.h](ext_x64dbg/x64dbg_sync/tunnel.h)

</details>



The x64dbg plugin is a native Windows DLL that integrates ret-sync functionality into the x64dbg debugger. It enables real-time synchronization between x64dbg and supported disassemblers (IDA Pro, Ghidra, Binary Ninja) by establishing TCP communication channels and handling debug events. For information about the overall communication infrastructure, see [Communication Infrastructure](#2.1). For details about other debugger plugins, see [Debugger Plugins](#3).

## Architecture Overview

The x64dbg plugin consists of three main architectural layers that work together to provide seamless integration with the x64dbg debugger:

```mermaid
graph TB
    subgraph "x64dbg Debugger Host"
        x64dbg["x64dbg.exe"]
        PluginSDK["x64dbg Plugin SDK"]
    end
    
    subgraph "SyncPlugin DLL Components"
        PluginMain["sync.cpp<br/>DLL Entry Point"]
        CoreModule["core.cpp<br/>Command & Event Handler"]
        TunnelModule["tunnel.cpp<br/>Network Communication"]
        
        PluginMain --> CoreModule
        CoreModule --> TunnelModule
    end
    
    subgraph "External Communication"
        ConfigFile[".sync Config File"]
        TCPSocket["TCP Socket (port 9100)"]
        Dispatcher["ret-sync Dispatcher"]
    end
    
    x64dbg --> PluginSDK
    PluginSDK --> PluginMain
    CoreModule --> ConfigFile
    TunnelModule --> TCPSocket
    TCPSocket --> Dispatcher
    
    subgraph "Plugin Commands"
        SyncCmd["!sync"]
        CmtCmd["!cmt"]
        IdbCmd["!idb"]
        TranslateCmd["!translate"]
    end
    
    CoreModule --> SyncCmd
    CoreModule --> CmtCmd
    CoreModule --> IdbCmd
    CoreModule --> TranslateCmd
```

**Sources:** [ext_x64dbg/x64dbg_sync/sync.cpp:37-63](), [ext_x64dbg/x64dbg_sync/core.cpp:1006-1091](), [ext_x64dbg/x64dbg_sync/tunnel.cpp:152-245]()

## Plugin Lifecycle and Integration

The plugin follows the standard x64dbg plugin lifecycle with three main phases managed by the plugin SDK:

| Phase | Function | Responsibility |
|-------|----------|----------------|
| Initialization | `pluginit()` | Register plugin metadata and initialize core components |
| Setup | `plugsetup()` | Configure menu entries and UI integration |
| Shutdown | `plugstop()` | Clean up resources and unregister commands |

```mermaid
sequenceDiagram
    participant x64dbg as "x64dbg Process"
    participant SDK as "Plugin SDK"
    participant Plugin as "SyncPlugin DLL"
    participant Core as "coreInit/coreStop"
    
    x64dbg->>SDK: Load plugin DLL
    SDK->>Plugin: pluginit(PLUG_INITSTRUCT*)
    Plugin->>Core: coreInit(initStruct)
    Core->>Core: Register commands (!sync, !cmt, etc.)
    Core->>Core: Initialize polling events
    Core->>Core: Load configuration file
    
    SDK->>Plugin: plugsetup(PLUG_SETUPSTRUCT*)
    Plugin->>Core: coreSetup()
    Core->>Core: Add menu entries
    
    Note over x64dbg,Core: Plugin is now active
    
    x64dbg->>SDK: Unload plugin
    SDK->>Plugin: plugstop()
    Plugin->>Core: coreStop()
    Core->>Core: Unregister commands
    Core->>Core: Clean up timers and sockets
```

**Sources:** [ext_x64dbg/x64dbg_sync/sync.cpp:37-58](), [ext_x64dbg/x64dbg_sync/core.cpp:1006-1091]()

## Command System

The plugin registers multiple commands with x64dbg using the `_plugin_registercommand()` API. Each command has a corresponding callback function and implementation:

| Command | Callback Function | Implementation Function | Purpose |
|---------|-------------------|------------------------|---------|
| `!sync` | `cbSyncCommand` | `sync()` | Establish connection to dispatcher |
| `!syncoff` | `cbSyncoffCommand` | `syncoff()` | Disconnect from dispatcher |
| `!cmt` | `cbCmtCommand` | `cmt()` | Add comment at current instruction |
| `!rcmt` | `cbRcmtCommand` | `rcmt()` | Remove comment at current instruction |
| `!idblist` | `cbIdblistCommand` | `idblist()` | List available IDB instances |
| `!idb` | `cbIdbCommand` | `idb()` | Switch to specific module/IDB |
| `!translate` | `cbTranslateCommand` | `translate()` | Translate addresses for disassembler |

```mermaid
graph LR
    subgraph "Command Registration"
        RegCmd["_plugin_registercommand()"]
        CmdTable["Command Table"]
    end
    
    subgraph "Command Callbacks"
        cbSyncCommand["cbSyncCommand"]
        cbCmtCommand["cbCmtCommand"]
        cbIdbCommand["cbIdbCommand"]
    end
    
    subgraph "Implementation Functions"
        sync_func["sync(PSTR Args)"]
        cmt_func["cmt(PSTR Args)"]
        idb_func["idb(PSTR Args)"]
    end
    
    subgraph "Core Operations"
        TunnelCreate["TunnelCreate()"]
        TunnelSend["TunnelSend()"]
        UpdateState["UpdateState()"]
    end
    
    RegCmd --> CmdTable
    CmdTable --> cbSyncCommand
    CmdTable --> cbCmtCommand
    CmdTable --> cbIdbCommand
    
    cbSyncCommand --> sync_func
    cbCmtCommand --> cmt_func
    cbIdbCommand --> idb_func
    
    sync_func --> TunnelCreate
    cmt_func --> TunnelSend
    idb_func --> UpdateState
```

**Sources:** [ext_x64dbg/x64dbg_sync/core.cpp:1013-1041](), [ext_x64dbg/x64dbg_sync/core.cpp:388-432](), [ext_x64dbg/x64dbg_sync/core.cpp:658-701]()

## Debug Event Handling

The plugin implements several callback functions to handle x64dbg debug events. These callbacks are automatically invoked by the x64dbg plugin framework:

```mermaid
stateDiagram-v2
    [*] --> Initialized
    
    Initialized --> Debugging : CBINITDEBUG
    Debugging --> Paused : CBPAUSEDEBUG
    Debugging --> Stopped : CBSTOPDEBUG
    
    Paused --> Debugging : CBRESUMEDEBUG
    Paused --> UpdateState : UpdateState()
    Paused --> CreatePollTimer : CreatePollTimer()
    
    UpdateState --> GetInstructionOffset
    UpdateState --> TunnelSend_location
    
    Debugging --> ReleasePollTimer : ReleasePollTimer()
    
    Stopped --> syncoff : syncoff()
    Stopped --> [*]
    
    state "Debug Event Callbacks" as DebugCallbacks {
        CBINITDEBUG --> log_start_debugging
        CBPAUSEDEBUG --> sync_state_update
        CBRESUMEDEBUG --> stop_polling
        CBSTOPDEBUG --> cleanup_sync
    }
```

The key debug event handlers perform these operations:

- **`CBPAUSEDEBUG`**: Calls `UpdateState()` and `CreatePollTimer()` to synchronize current location and start polling for commands
- **`CBRESUMEDEBUG`**: Calls `ReleasePollTimer()` to stop command polling while debugger is running  
- **`CBSTOPDEBUG`**: Calls `syncoff()` to clean up connections when debugging session ends

**Sources:** [ext_x64dbg/x64dbg_sync/core.cpp:931-979](), [ext_x64dbg/x64dbg_sync/core.cpp:132-190](), [ext_x64dbg/x64dbg_sync/core.cpp:312-324]()

## Network Communication Layer

The tunnel module handles all TCP socket communication with the ret-sync dispatcher using Windows Sockets API:

```mermaid
graph TB
    subgraph "Connection Management"
        TunnelCreate["TunnelCreate(host, port)"]
        TunnelIsUp["TunnelIsUp()"]
        TunnelClose["TunnelClose()"]
    end
    
    subgraph "Data Exchange"
        TunnelSend["TunnelSend(format, ...)"]
        TunnelReceive["TunnelReceive()"]
        TunnelPoll["TunnelPoll()"]
    end
    
    subgraph "Windows Socket API"
        WSAStartup["WSAStartup()"]
        socket_create["socket()"]
        connect_call["connect()"]
        send_call["send()"]
        recv_call["recv()"]
    end
    
    subgraph "Global State"
        g_Sock["SOCKET g_Sock"]
        g_Synchronized["BOOL g_Synchronized"]
        SendBuffer["CHAR SendBuffer[MAX_SEND]"]
        RecvBuffer["CHAR RecvBuffer[MAX_SEND]"]
    end
    
    TunnelCreate --> WSAStartup
    TunnelCreate --> socket_create
    TunnelCreate --> connect_call
    TunnelCreate --> g_Synchronized
    
    TunnelSend --> send_call
    TunnelSend --> SendBuffer
    
    TunnelReceive --> recv_call
    TunnelReceive --> RecvBuffer
    
    TunnelIsUp --> g_Sock
    TunnelIsUp --> g_Synchronized
```

The communication protocol uses JSON messages with specific message types:

- **`[notice]`** messages: Metadata and status updates (e.g., `{"type":"new_dbg","dialect":"x64_dbg"}`)
- **`[sync]`** messages: Synchronization data (e.g., `{"type":"loc","base":123456,"offset":789}`)

**Sources:** [ext_x64dbg/x64dbg_sync/tunnel.cpp:152-245](), [ext_x64dbg/x64dbg_sync/tunnel.cpp:364-400](), [ext_x64dbg/x64dbg_sync/tunnel.cpp:306-361]()

## Timer-Based Polling System

The plugin uses Windows Timer Queue APIs to implement a polling mechanism for incoming commands from the dispatcher:

```mermaid
graph LR
    subgraph "Timer Management"
        CreatePollTimer["CreatePollTimer()"]
        ReleasePollTimer["ReleasePollTimer()"]
        g_hPollTimer["HANDLE g_hPollTimer"]
    end
    
    subgraph "Timer Callback"
        PollTimerCb["PollTimerCb()"]
        PollCmd["PollCmd()"]
        TunnelPoll["TunnelPoll()"]
    end
    
    subgraph "Command Processing"
        DbgCmdExec["DbgCmdExec(command)"]
        ParseCommands["Parse received commands"]
    end
    
    subgraph "Critical Section"
        g_CritSectPollRelease["CRITICAL_SECTION"]
        EnterCriticalSection["EnterCriticalSection()"]
        LeaveCriticalSection["LeaveCriticalSection()"]
    end
    
    CreatePollTimer --> g_hPollTimer
    g_hPollTimer --> PollTimerCb
    PollTimerCb --> PollCmd
    PollCmd --> TunnelPoll
    TunnelPoll --> ParseCommands
    ParseCommands --> DbgCmdExec
    
    ReleasePollTimer --> EnterCriticalSection
    ReleasePollTimer --> LeaveCriticalSection
    ReleasePollTimer --> g_CritSectPollRelease
```

The polling system operates with these parameters:
- **Timer Period**: 100ms (defined as `TIMER_PERIOD`)
- **Thread Safety**: Uses `CRITICAL_SECTION g_CritSectPollRelease` for thread-safe timer cleanup
- **Non-blocking**: Uses `FIONBIO` socket mode during polling to prevent blocking

**Sources:** [ext_x64dbg/x64dbg_sync/core.cpp:312-324](), [ext_x64dbg/x64dbg_sync/core.cpp:277-308](), [ext_x64dbg/x64dbg_sync/core.cpp:195-235]()

## Configuration System

The plugin loads configuration from a `.sync` file located in the user profile directory. The configuration uses Windows INI file format with the following structure:

| Section | Key | Default Value | Purpose |
|---------|-----|---------------|---------|
| `[INTERFACE]` | `host` | `127.0.0.1` | Dispatcher host address |
| `[INTERFACE]` | `port` | `9100` | Dispatcher port number |

```mermaid
graph TB
    subgraph "Configuration Loading"
        LoadConfigurationFile["LoadConfigurationFile()"]
        GetEnvironmentVariable["GetEnvironmentVariable(\"userprofile\")"]
        CONF_FILE["CONF_FILE \"\\.sync\""]
    end
    
    subgraph "INI File Processing"
        CreateFile["CreateFile()"]
        GetPrivateProfileString["GetPrivateProfileString()"]
        INTERFACE_SECTION["[INTERFACE] section"]
    end
    
    subgraph "Global Configuration"
        g_DefaultHost["g_DefaultHost"]
        g_DefaultPort["g_DefaultPort"]
    end
    
    LoadConfigurationFile --> GetEnvironmentVariable
    LoadConfigurationFile --> CONF_FILE
    LoadConfigurationFile --> CreateFile
    LoadConfigurationFile --> GetPrivateProfileString
    
    GetPrivateProfileString --> INTERFACE_SECTION
    INTERFACE_SECTION --> g_DefaultHost
    INTERFACE_SECTION --> g_DefaultPort
```

The configuration loading process:
1. Constructs path: `%USERPROFILE%\.sync`
2. Attempts to open the file using `CreateFile()`
3. Uses `GetPrivateProfileString()` to read `host` and `port` values
4. Falls back to defaults (`127.0.0.1:9100`) if file doesn't exist or values are missing

**Sources:** [ext_x64dbg/x64dbg_sync/core.cpp:55-109](), [ext_x64dbg/x64dbg_sync/core.h:29](), [ext_x64dbg/x64dbg_sync/core.cpp:30-32]()

---

# Page: LLDB Plugin

# LLDB Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ext_lldb/sync.py](ext_lldb/sync.py)
- [ext_olly2/Ollydbg.lib](ext_olly2/Ollydbg.lib)
- [ext_olly2/plugin.h](ext_olly2/plugin.h)

</details>



This document covers the LLDB debugger plugin implementation for ret-sync, which enables real-time synchronization between LLDB and disassemblers like IDA Pro, Binary Ninja, and Ghidra. The plugin monitors LLDB debugging sessions and automatically synchronizes the current execution location with the corresponding position in the disassembler.

For information about other debugger plugins, see [GDB Plugin](#3.1), [WinDbg Extension](#3.2), and [x64dbg Plugin](#3.3). For details about the communication infrastructure, see [Communication Infrastructure](#2.1).

## Overview

The LLDB plugin serves as a bridge between the LLDB debugger and ret-sync's dispatcher system. It automatically detects process state changes (breakpoints, single steps, exits) and communicates the current execution context to connected disassemblers. The plugin also receives commands from disassemblers to control the debugging session.

## Architecture

The LLDB plugin follows ret-sync's standard debugger plugin architecture with several key components working together to provide seamless synchronization.

### Core Components

```mermaid
graph TB
    subgraph "LLDB Plugin Architecture"
        Sync["Sync<br/>Main controller"]
        Tunnel["Tunnel<br/>Network communication"]
        Poller["Poller<br/>Message polling thread"]
        EventHandler["EventHandlerThread<br/>Process state monitoring"]
        Commands["@lldb.command<br/>User commands"]
    end
    
    subgraph "LLDB Runtime"
        LLDBDebugger["lldb.debugger"]
        LLDBProcess["Process"]
        LLDBThread["Thread"]
        LLDBFrame["Frame"]
    end
    
    subgraph "Network Layer"
        Dispatcher["Dispatcher<br/>localhost:9100"]
    end
    
    Sync --> Tunnel
    Sync --> Poller
    Sync --> EventHandler
    Commands --> Sync
    
    Sync --> LLDBDebugger
    EventHandler --> LLDBProcess
    Sync --> LLDBThread
    Sync --> LLDBFrame
    
    Tunnel --> Dispatcher
    Poller --> Dispatcher
```

Sources: [ext_lldb/sync.py:239-404]()

### Class Relationships

```mermaid
classDiagram
    class Sync {
        -_tunnel: Tunnel
        -poller: Poller
        -_pcache: dict
        -_dbg: lldb.debugger
        +initialize(host)
        +cmd(clas, typ, **kwargs)
        +_locate(process)
        +_handleNewState(process)
        +exec(command)
    }
    
    class Tunnel {
        -sock: socket
        -sync: bool
        +send(msg)
        +poll()
        +is_up()
        +close()
    }
    
    class Poller {
        -evt_enabled: Event
        -evt_stop: Event
        -sc: Sync
        +run()
        +poll()
        +enable()
        +disable()
    }
    
    class EventHandlerThread {
        -sync: Sync
        -process: Process
        -listener: SBListener
        +run()
    }
    
    Sync --> Tunnel : manages
    Sync --> Poller : creates
    Sync --> EventHandlerThread : spawns per process
    Poller --> Sync : calls exec()
    EventHandlerThread --> Sync : calls _handleNewState()
```

Sources: [ext_lldb/sync.py:153-404]()

## Core Classes

### Sync Class

The `Sync` class is the main controller that coordinates all plugin activities. It manages the connection to the dispatcher, handles LLDB process monitoring, and processes commands from both the user and the disassembler.

**Key Responsibilities:**
- Connection management via `initialize()` and `reset()` methods
- Process state monitoring through `_handleNewState()` 
- Location synchronization via `_locate()` method
- Command execution through `exec()` method
- Per-process cache management in `_pcache` dictionary

Sources: [ext_lldb/sync.py:239-404]()

### Tunnel Class

The `Tunnel` class handles all network communication with the ret-sync dispatcher. It maintains a TCP socket connection and provides methods for sending commands and polling for responses.

**Communication Protocol:**
- Connects to `HOST:PORT` (default localhost:9100)
- Sends JSON messages prefixed with `[notice]` or `[sync]`
- Polls for incoming commands using non-blocking socket operations
- Automatically handles connection failures and cleanup

Sources: [ext_lldb/sync.py:153-215]()

### Poller Class

The `Poller` class runs in a dedicated thread to continuously poll for incoming messages from the dispatcher. It uses threading events to control its execution state and automatically stops when the LLDB interpreter exits.

**Threading Model:**
- Inherits from `threading.Thread`
- Uses `evt_enabled` and `evt_stop` events for control
- Monitors interpreter health via `interpreter_alive()`
- Calls `Sync.exec()` to process received commands

Sources: [ext_lldb/sync.py:95-150]()

### EventHandlerThread Class

The `EventHandlerThread` monitors LLDB process state changes using the LLDB event system. It creates an `SBListener` to receive process state change notifications and translates them into sync events.

**Event Handling:**
- Listens for `eBroadcastBitStateChanged` events
- Processes state transitions (stopped, running, exited)
- Calls `Sync._handleNewState()` for each state change
- Automatically terminates when process dies

Sources: [ext_lldb/sync.py:217-237]()

## Command Interface

The plugin provides several commands that users can execute within LLDB to control synchronization behavior.

### Available Commands

```mermaid
graph LR
    subgraph "User Commands"
        sync_cmd["sync <host>"]
        syncoff_cmd["syncoff"]
        cmt_cmd["cmt <text>"]
        fcmt_cmd["fcmt <text>"]
        rcmt_cmd["rcmt"]
        bc_cmd["bc <on|off|oneshot>"]
        cmd_cmd["cmd <command>"]
        synchelp_cmd["synchelp"]
    end
    
    subgraph "Command Handlers"
        sync_func["sync()"]
        syncoff_func["syncoff()"]
        addcmt_func["addcmt()"]
        bc_func["bc()"]
        cmd_func["cmd()"]
        synchelp_func["synchelp()"]
    end
    
    sync_cmd --> sync_func
    syncoff_cmd --> syncoff_func
    cmt_cmd --> addcmt_func
    fcmt_cmd --> addcmt_func
    rcmt_cmd --> addcmt_func
    bc_cmd --> bc_func
    cmd_cmd --> cmd_func
    synchelp_cmd --> synchelp_func
```

Sources: [ext_lldb/sync.py:444-546]()

### Command Implementations

| Command | Function | Purpose |
|---------|----------|---------|
| `sync` | `sync()` | Initialize synchronization with host |
| `syncoff` | `syncoff()` | Disable synchronization |
| `cmt` | `addcmt("cmt", ...)` | Add comment at current location |
| `fcmt` | `addcmt("fcmt", ...)` | Add function comment |
| `rcmt` | `addcmt("rcmt", ...)` | Reset comment at current location |
| `bc` | `bc()` | Control path coloring in disassembler |
| `cmd` | `cmd()` | Execute command and add output as comment |
| `synchelp` | `synchelp()` | Display help information |

Sources: [ext_lldb/sync.py:444-546]()

## Communication Protocol

The LLDB plugin communicates with the dispatcher using a JSON-based protocol over TCP sockets.

### Message Flow

```mermaid
sequenceDiagram
    participant LLDB as "LLDB Plugin"
    participant Tunnel as "Tunnel"
    participant Dispatcher as "Dispatcher"
    participant Disasm as "Disassembler"
    
    Note over LLDB,Disasm: Connection Establishment
    LLDB->>Tunnel: initialize(host)
    Tunnel->>Dispatcher: TCP connect :9100
    LLDB->>Dispatcher: [notice]{"type":"new_dbg","dialect":"lldb"}
    
    Note over LLDB,Disasm: Process State Monitoring
    LLDB->>LLDB: EventHandlerThread monitors process
    LLDB->>LLDB: Process hits breakpoint (eStateStopped)
    LLDB->>LLDB: _locate() calculates address
    LLDB->>Dispatcher: [sync]{"type":"loc","base":base,"offset":offset}
    Dispatcher->>Disasm: Route location update
    
    Note over LLDB,Disasm: Command Processing
    Disasm->>Dispatcher: User sets breakpoint
    Dispatcher->>Tunnel: Command message
    Tunnel->>LLDB: poll() receives command
    LLDB->>LLDB: exec(command) via CommandInterpreter
```

Sources: [ext_lldb/sync.py:153-215](), [ext_lldb/sync.py:364-385]()

### Message Types

The plugin sends two types of messages to the dispatcher:

**Notice Messages (`CMD_NOTICE`):**
- `new_dbg`: Announces new debugger connection
- `module`: Reports module load with file path
- `bc`: Controls breakpoint coloring
- `dbg_quit`: Announces debugger disconnection

**Sync Messages (`CMD_SYNC`):**
- `loc`: Current execution location (base + offset)
- `cmt`/`fcmt`/`rcmt`: Comment operations
- `cmd`: Command execution with base64-encoded output

Sources: [ext_lldb/sync.py:65-68](), [ext_lldb/sync.py:364-375]()

## Location Tracking

The plugin automatically tracks the current execution location by monitoring LLDB process states and calculating memory addresses.

### Address Calculation

```mermaid
graph TD
    A["Process State Change"] --> B["_handleNewState()"]
    B --> C["_locate()"]
    C --> D["Get current frame"]
    D --> E["frame.pc (program counter)"]
    C --> F["Get module base"]
    F --> G["Find first mapped section"]
    G --> H["sect.addr.GetLoadAddress()"]
    
    E --> I["Calculate offset"]
    H --> I
    I --> J["Send location update"]
    J --> K["cmd(CMD_SYNC, 'loc', base=base, offset=offset)"]
```

The `_locate()` method performs address calculation by:
1. Getting the current thread's selected frame
2. Reading the program counter (`frame.pc`)
3. Finding the module's base address from the first mapped section
4. Sending the location as base + offset to the dispatcher

Sources: [ext_lldb/sync.py:271-301]()

## Configuration

The plugin supports configuration through `.sync` files, similar to other ret-sync plugins.

### Configuration Loading

The `loadConfig()` function searches for configuration files in:
1. Same directory as the plugin file
2. User's home directory (`$HOME/.sync`)

Configuration parameters:
- `HOST`: Dispatcher hostname (default: localhost)
- `PORT`: Dispatcher port (default: 9100)

Sources: [ext_lldb/sync.py:419-434]()

## Installation and Usage

The plugin is loaded automatically when LLDB starts if placed in the appropriate location. The `__lldb_init_module()` function handles initialization:

1. Loads configuration from `.sync` files
2. Creates a `Sync` instance
3. Registers the instance in the LLDB session

To use the plugin:
```
(lldb) sync                    # Connect to default host
(lldb) sync 192.168.1.100     # Connect to remote host
(lldb) cmt "My comment"       # Add comment
(lldb) syncoff                # Disconnect
```

Sources: [ext_lldb/sync.py:436-440]()

---

# Page: OllyDbg Plugin

# OllyDbg Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ext_olly2/Sync.vcxproj](ext_olly2/Sync.vcxproj)
- [ext_olly2/SyncPlugin.sln](ext_olly2/SyncPlugin.sln)
- [ext_olly2/sync.c](ext_olly2/sync.c)

</details>



This document covers the OllyDbg 2 plugin implementation for ret-sync, which enables synchronization between OllyDbg and disassemblers like IDA Pro. The plugin provides real-time debugging state synchronization, breakpoint management, and comment/label sharing capabilities.

For information about other debugger plugins, see [Debugger Plugins](#3). For details about the communication infrastructure, see [Communication Infrastructure](#2.1).

## Architecture Overview

The OllyDbg plugin is implemented as a Windows DLL that integrates with OllyDbg 2's plugin architecture. It establishes TCP connections to the ret-sync dispatcher and provides bidirectional synchronization of debugging state.

```mermaid
graph TB
    subgraph OllyDbg2["OllyDbg 2 Process"]
        Plugin["sync.c Plugin DLL"]
        OllyCore["OllyDbg Core"]
        MenuSys["Menu System"]
        EventSys["Event System"]
        
        Plugin --> OllyCore
        MenuSys --> Plugin
        EventSys --> Plugin
    end
    
    subgraph "Network Layer"
        TunnelFuncs["tunnel.c Functions"]
        Socket["TCP Socket"]
        
        TunnelFuncs --> Socket
    end
    
    subgraph "ret-sync Infrastructure"
        Dispatcher["Dispatcher"]
        Broker["Broker"]
        
        Socket --> Dispatcher
        Dispatcher --> Broker
    end
    
    Plugin --> TunnelFuncs
    
    subgraph "Plugin Components"
        SyncFunc["sync() function"]
        UpdateState["UpdateState() function"] 
        PollCmd["PollCmd() function"]
        MenuHandlers["Menu Handlers"]
        
        Plugin --> SyncFunc
        Plugin --> UpdateState
        Plugin --> PollCmd
        Plugin --> MenuHandlers
    end
```

Sources: [ext_olly2/sync.c:1-1047]()

## Plugin Lifecycle and Initialization

The OllyDbg plugin follows the standard OllyDbg 2 plugin interface with specific lifecycle functions that manage synchronization state.

```mermaid
sequenceDiagram
    participant OllyDbg as "OllyDbg 2"
    participant Plugin as "sync.c Plugin"
    participant Config as "LoadConfigurationFile()"
    participant Tunnel as "tunnel.c"
    participant Timer as "Poll Timer"
    
    OllyDbg->>Plugin: "ODBG2_Pluginquery()"
    Plugin-->>OllyDbg: "Plugin info + version"
    
    OllyDbg->>Plugin: "ODBG2_Plugininit()"
    Plugin->>Config: "Load .sync config"
    Plugin->>Plugin: "InitializeCriticalSection()"
    Plugin->>Plugin: "CreateEvent() for polling"
    
    Note over Plugin: User triggers sync
    Plugin->>Plugin: "sync() function"
    Plugin->>Tunnel: "TunnelCreate(host, port)"
    Plugin->>Tunnel: "TunnelSend() new_dbg message"
    Plugin->>Timer: "CreatePollTimer()"
    
    loop Every 100ms
        Timer->>Plugin: "PollTimerCb()"
        Plugin->>Plugin: "PollCmd()"
        Plugin->>Tunnel: "TunnelPoll() for commands"
    end
    
    OllyDbg->>Plugin: "ODBG2_Plugindestroy()"
    Plugin->>Timer: "ReleasePollTimer()"
    Plugin->>Tunnel: "TunnelClose()"
```

Sources: [ext_olly2/sync.c:931-951](), [ext_olly2/sync.c:980-995](), [ext_olly2/sync.c:502-564]()

## Communication Protocol Implementation

The plugin implements the ret-sync JSON-based communication protocol with specific message types for OllyDbg integration.

### Message Types Sent

| Message Type | Function | Purpose |
|--------------|----------|---------|
| `[notice]{"type":"new_dbg"}` | `sync()` | Announce debugger connection |
| `[notice]{"type":"module"}` | `UpdateState()` | Module path notification |
| `[sync]{"type":"loc"}` | `UpdateState()` | Location synchronization |
| `[sync]{"type":"cmt"}` | `MCommentAndLabel()` | Comment synchronization |
| `[sync]{"type":"lbl"}` | `MCommentAndLabel()` | Label synchronization |

### Commands Received

```mermaid
graph LR
    subgraph "PollCmd() Processing"
        Poll["PollCmd()"]
        TunnelPoll["TunnelPoll()"]
        
        Poll --> TunnelPoll
    end
    
    subgraph "Command Handlers"
        SI["si command → VK_F7"]
        SO["so command → VK_F8"] 
        GO["go command → VK_F9"]
        BP["bp command → SetBreakpoint()"]
        
        TunnelPoll --> SI
        TunnelPoll --> SO
        TunnelPoll --> GO
        TunnelPoll --> BP
    end
    
    subgraph "OllyDbg Integration"
        MonkeyInput["MonkeyInput() function"]
        PostMessage["PostMessage(hwollymain)"]
        SetInt3["Setint3breakpoint()"]
        
        SI --> MonkeyInput
        SO --> MonkeyInput
        GO --> MonkeyInput
        MonkeyInput --> PostMessage
        BP --> SetInt3
    end
```

Sources: [ext_olly2/sync.c:269-320](), [ext_olly2/sync.c:117-148](), [ext_olly2/sync.c:151-200]()

## User Interface and Menu System

The plugin provides menu integration in multiple OllyDbg windows with keyboard shortcuts for common operations.

### Menu Structure

```mermaid
graph TB
    subgraph "Main Menu (PWM_MAIN)"
        EnableSync["Enable sync (Ctrl+S)"]
        DisableSync["Disable sync (Ctrl+U)"]
        About["About"]
        
        EnableSync --> Menablesync["Menablesync()"]
        DisableSync --> Mdisablesync["Mdisablesync()"]
        About --> Mabout["Mabout()"]
    end
    
    subgraph "Disasm Menu (PWM_DISASM)"
        SyncComment["[Sync] Comment (Ctrl+;)"]
        SyncLabel["[Sync] Label (Ctrl+:)"]
        
        SyncComment --> MCommentAndLabel1["MCommentAndLabel(NM_COMMENT)"]
        SyncLabel --> MCommentAndLabel2["MCommentAndLabel(NM_LABEL)"]
    end
    
    subgraph "Dump Menu (PWM_DUMP)"
        DumpLabel["[Sync] Label (Ctrl+:)"]
        
        DumpLabel --> MCommentAndLabel3["MCommentAndLabel(NM_LABEL)"]
    end
```

Sources: [ext_olly2/sync.c:839-850](), [ext_olly2/sync.c:857-873](), [ext_olly2/sync.c:878-887](), [ext_olly2/sync.c:889-897]()

### Comment and Label Synchronization

The `MCommentAndLabel()` function handles bidirectional synchronization of comments and labels between OllyDbg and disassemblers.

| Parameter | Value | Action |
|-----------|-------|--------|
| `index` | `NM_COMMENT` | Synchronize comment at current address |
| `index` | `NM_LABEL` | Synchronize label at current address |

Sources: [ext_olly2/sync.c:667-832]()

## Configuration System

The plugin supports configuration through the standard ret-sync `.sync` configuration file located in the user's profile directory.

```mermaid
graph TB
    subgraph "Configuration Loading"
        LoadFunc["LoadConfigurationFile()"]
        EnvVar["GetEnvironmentVariableA('userprofile')"]
        ConfFile["~/.sync file"]
        
        LoadFunc --> EnvVar
        EnvVar --> ConfFile
    end
    
    subgraph "Configuration Sections"
        Interface["[INTERFACE]"]
        Host["host = 127.0.0.1"]
        Port["port = 9100"]
        
        ConfFile --> Interface
        Interface --> Host
        Interface --> Port
    end
    
    subgraph "Global Variables"
        DefaultHost["g_DefaultHost"]
        DefaultPort["g_DefaultPort"]
        ExtConfFile["g_ExtConfFile"]
        
        Host --> DefaultHost
        Port --> DefaultPort
        ConfFile --> ExtConfFile
    end
```

Sources: [ext_olly2/sync.c:70-114](), [ext_olly2/sync.c:47-50]()

## State Management and Event Handling

The plugin maintains debugging state and responds to OllyDbg events through the notification system.

### State Variables

```mermaid
graph TB
    subgraph "Global State"
        Offset["g_Offset (current EIP)"]
        Base["g_Base (module base)"]
        Synchronized["g_Synchronized (sync status)"]
        SyncAuto["g_SyncAuto (auto sync mode)"]
    end
    
    subgraph "Event Handlers"
        PluginNotify["ODBG2_Pluginnotify()"]
        StatusHandler["PN_STATUS handler"]
        RunHandler["PN_RUN handler"]
        EndProcHandler["PN_ENDPROC handler"]
    end
    
    subgraph "State Updates"
        UpdateStateFunc["UpdateState()"]
        FindModule["Findmodule(g_Offset)"]
        TunnelSend["TunnelSend() location"]
        
        StatusHandler --> UpdateStateFunc
        UpdateStateFunc --> FindModule
        FindModule --> TunnelSend
    end
    
    PluginNotify --> StatusHandler
    PluginNotify --> RunHandler
    PluginNotify --> EndProcHandler
```

Sources: [ext_olly2/sync.c:57-62](), [ext_olly2/sync.c:998-1046](), [ext_olly2/sync.c:451-490]()

## Timer-Based Command Polling

The plugin implements a Windows timer queue for polling incoming commands from the dispatcher.

```mermaid
graph TB
    subgraph "Timer Management"
        CreateTimer["CreatePollTimer()"]
        TimerCb["PollTimerCb()"]
        ReleaseTimer["ReleasePollTimer()"]
        
        CreateTimer --> TimerCb
        TimerCb --> ReleaseTimer
    end
    
    subgraph "Synchronization"
        CritSection["g_CritSectPollRelease"]
        CompleteEvent["g_hPollCompleteEvent"]
        TimerHandle["g_hPollTimer"]
        
        ReleaseTimer --> CritSection
        ReleaseTimer --> CompleteEvent
        CreateTimer --> TimerHandle
    end
    
    subgraph "Command Processing"
        PollCmdFunc["PollCmd()"]
        TunnelPollFunc["TunnelPoll()"]
        CommandParse["Command parsing loop"]
        
        TimerCb --> PollCmdFunc
        PollCmdFunc --> TunnelPollFunc
        TunnelPollFunc --> CommandParse
    end
```

Sources: [ext_olly2/sync.c:371-379](), [ext_olly2/sync.c:354-367](), [ext_olly2/sync.c:323-351](), [ext_olly2/sync.c:64-67]()

## Build Configuration

The plugin is built as a 32-bit Windows DLL using Visual Studio with specific configuration requirements for OllyDbg 2 compatibility.

### Key Build Settings

| Setting | Value | Purpose |
|---------|--------|---------|
| `ConfigurationType` | `DynamicLibrary` | Plugin DLL output |
| `CharacterSet` | `Unicode` | Wide character support |
| `StructMemberAlignment` | `1Byte` | OllyDbg compatibility |
| `CompileAs` | `CompileAsC` | C language compilation |
| Target Libraries | `ollydbg.lib`, `user32.lib`, `ws2_32.lib` | OllyDbg + networking |

Sources: [ext_olly2/Sync.vcxproj:20-94](), [ext_olly2/sync.c:32-33]()

---

# Page: Disassembler Plugins

# Disassembler Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ext_ida/SyncPlugin.py](ext_ida/SyncPlugin.py)

</details>



This document covers the disassembler-side plugins of ret-sync, which integrate with static analysis tools to receive synchronization data from debuggers. These plugins handle address rebasing, UI updates, comment management, and bidirectional command forwarding between the disassembler and connected debuggers.

For information about debugger plugins, see [Debugger Plugins](#3). For details on the communication infrastructure that connects debuggers and disassemblers, see [Communication Infrastructure](#2.1).

## Supported Disassemblers

ret-sync provides plugins for three major disassemblers, each with different levels of functionality and integration depth:

| Disassembler | Plugin Path | Implementation Language | Features |
|--------------|-------------|------------------------|----------|
| IDA Pro | `ext_ida/SyncPlugin.py` | Python | Full feature set, GUI, Hex-Rays integration |
| Ghidra | `ext_ghidra/` | Java | Core synchronization, GUI panel |
| Binary Ninja | `ext_bn/retsync/` | Python | Basic synchronization, experimental |

**Sources:** [README.md:84-88](), [README.md:250-375]()

## Plugin Architecture Overview

All disassembler plugins follow a common architectural pattern where they spawn or connect to a broker process that handles communication with the central dispatcher:

```mermaid
graph TB
    subgraph "Disassembler Process"
        Plugin["Plugin<br/>(SyncPlugin.py, etc.)"]
        UI["User Interface<br/>(SyncForm_t, etc.)"]
        RequestHandler["RequestHandler<br/>(parse_exec, req_*)"]
        AddressManager["Address Rebasing<br/>(rebase, rebase_local)"]
    end
    
    subgraph "Broker Process"
        Broker["broker.py<br/>(Per-IDB Instance)"]
    end
    
    subgraph "Communication Layer"
        Dispatcher["dispatcher.py<br/>(Central Hub)"]
    end
    
    Plugin --> Broker
    UI --> RequestHandler
    RequestHandler --> AddressManager
    Broker <--> Dispatcher
    Dispatcher <--> "Debugger Plugins"
    
    RequestHandler --> "Disassembler API<br/>(IDA/Ghidra/BN)"
```

**Architecture Components:**
- **Plugin**: Main entry point and lifecycle management
- **UI**: User interface for configuration and status
- **RequestHandler**: Processes incoming synchronization requests
- **Broker**: Separate process handling network communication
- **Address Manager**: Handles ASLR-aware address translation

**Sources:** [ext_ida/SyncPlugin.py:814-1259](), [README.md:273-284]()

## Request Processing Flow

The disassembler plugins implement a standardized request handling system that processes JSON messages from debuggers:

```mermaid
sequenceDiagram
    participant D as "Debugger"
    participant Disp as "dispatcher.py"
    participant B as "broker.py"
    participant RH as "RequestHandler"
    participant API as "Disassembler API"
    
    D->>Disp: "[sync]{\"type\":\"loc\",\"offset\":0x1234,\"base\":0x400000}"
    Disp->>B: Route to matching IDB
    B->>RH: "parse_exec(req)"
    RH->>RH: "json.loads(req_)"
    RH->>RH: "rebase(base, offset)"
    
    alt Request Type: loc
        RH->>API: "idaapi.jumpto(ea)"
        RH->>API: "idaapi.set_item_color(ea, COL_CURLINE)"
    else Request Type: cmt
        RH->>RH: "addr_switch(offset, msg)"
        RH->>API: "idaapi.append_cmt(ea, str(msg))"
    else Request Type: bp
        RH->>B: "notice_broker('cmd', bp_command)"
        B->>Disp: Forward to debugger
    end
    
    RH->>API: "idaapi.refresh_idaview_anyway()"
```

**Request Types:** `loc`, `cmd`, `cmt`, `rcmt`, `fcmt`, `raddr`, `lbl`, `bc`, `bps_get`, `bps_set`, `modcheck`, `dialect`

**Sources:** [ext_ida/SyncPlugin.py:572-618](), [ext_ida/SyncPlugin.py:788-807]()

## IDA Pro Plugin Implementation

The IDA Pro plugin (`SyncPlugin.py`) provides the most comprehensive integration with full GUI, hotkey management, and Hex-Rays decompiler synchronization.

### Core Classes

```mermaid
classDiagram
    class SyncForm_t {
        +cb_sync: QCheckBox
        +cb_hexrays: QCheckBox
        +broker: Broker
        +init_broker()
        +init_hotkeys()
        +cb_change_state()
    }
    
    class RequestHandler {
        +base: int
        +base_remote: int
        +req_handlers: dict
        +parse_exec(req)
        +rebase(base, offset)
        +req_loc(hash)
        +req_cmt(hash)
        +bp_notice()
    }
    
    class Broker {
        +worker: RequestHandler
        +cb_broker_on_out()
        +start(cmdline)
    }
    
    class GraphManager {
        +prev_node
        +center()
    }
    
    class Syncrays {
        +enabled: bool
        +cb_loc(ea)
        +enable()
        +disable()
    }
    
    SyncForm_t --> Broker
    Broker --> RequestHandler
    RequestHandler --> GraphManager
    RequestHandler --> Syncrays
```

**Key Components:**
- **`SyncForm_t`**: Main UI form with sync controls and broker management
- **`RequestHandler`**: Processes all incoming synchronization requests
- **`Broker`**: QProcess wrapper managing the broker subprocess
- **`GraphManager`**: Handles graph view centering and navigation
- **`Syncrays`**: Hex-Rays decompiler integration

**Sources:** [ext_ida/SyncPlugin.py:952-1226](), [ext_ida/SyncPlugin.py:80-809](), [ext_ida/SyncPlugin.py:883-896]()

### Address Rebasing System

The IDA plugin implements sophisticated address rebasing to handle ASLR and different module bases between debugger and disassembler:

```mermaid
graph LR
    subgraph "Address Translation"
        RemoteAddr["Remote Address<br/>(Debugger)"]
        RemoteBase["base_remote<br/>(Runtime Base)"]
        LocalBase["base<br/>(IDA Image Base)"]
        LocalAddr["Local Address<br/>(IDA)"]
    end
    
    RemoteAddr --> Calc["offset = remote_addr - remote_base + local_base"]
    RemoteBase --> Calc
    LocalBase --> Calc
    Calc --> LocalAddr
    
    subgraph "Safety Checks"
        LocalAddr --> SafetyCheck["is_safe(offset)"]
        SafetyCheck --> ValidSegment["idc.get_segm_start(offset)"]
    end
```

**Key Methods:**
- **`rebase(base, offset)`**: Main rebasing function with safety checks
- **`rebase_local(offset)`**: Convert remote address to local address space
- **`rebase_remote(offset)`**: Convert local address to remote address space
- **`is_safe(offset)`**: Validates address is within valid segment

**Sources:** [ext_ida/SyncPlugin.py:135-170](), [ext_ida/SyncPlugin.py:158-163](), [ext_ida/SyncPlugin.py:165-170]()

### Hotkey Management

The IDA plugin provides extensive hotkey integration with conflict resolution for existing IDA shortcuts:

| Hotkey | Function | IDA Action Conflict |
|--------|----------|-------------------|
| `F2` | `bp_notice()` | BreakpointToggle |
| `F3` | `bp_oneshot_notice()` | - |
| `F10` | `so_notice()` | - |
| `F11` | `si_notice()` | FullScreen |
| `Ctrl-F2` | `hbp_notice()` | - |
| `Alt-F2` | `translate_notice()` | ManualInstruction |
| `Alt-F5` | `go_notice()` | - |

**Implementation Details:**
- **`CmdHook`**: UI_Hooks subclass for handling action conflicts
- **`init_hotkeys()`**: Registers hotkeys with conflict resolution
- **`uninit_hotkeys()`**: Cleanly removes hotkeys and restores original actions

**Sources:** [ext_ida/SyncPlugin.py:1007-1064](), [ext_ida/SyncPlugin.py:918-947]()

## Ghidra Plugin Implementation

The Ghidra plugin provides core synchronization functionality with a GUI panel integrated into the CodeBrowser.

### Architecture

```mermaid
graph TB
    subgraph "Ghidra CodeBrowser"
        Plugin["RetSyncPlugin<br/>(Java)"]
        Panel["Status Panel<br/>(GUI Component)"]
        Manager["Program Manager<br/>(Multi-file support)"]
    end
    
    subgraph "Configuration"
        Config[".sync Configuration<br/>(Home directory)"]
        RawAddr["use_raw_addr option<br/>(Bypass rebasing)"]
    end
    
    Plugin --> Panel
    Plugin --> Manager
    Config --> Plugin
    RawAddr --> Plugin
    
    Plugin <--> "broker.py"
```

**Key Features:**
- Multi-file support within single CodeBrowser
- Optional raw address mode (`use_raw_addr=true`)
- Gradle-based build system
- Version-specific builds per Ghidra release

**Sources:** [README.md:305-348](), [README.md:240-245]()

### Installation and Configuration

The Ghidra plugin uses a zip-based distribution model with version-specific builds:

**Build Process:**
1. Install Gradle build system
2. Run `gradle -PGHIDRA_INSTALL_DIR=$GHIDRA_DIR`
3. Install via Ghidra Extension Manager

**Runtime Configuration:**
- Global shortcuts: `Alt-S`, `Alt-Shift-S`, `Alt-R`, `Alt-Shift-R`
- Hotkeys similar to IDA plugin (F2, F10, F11, etc.)
- Configuration file: `~/.sync` or project directory

**Sources:** [README.md:314-323](), [README.md:632-654]()

## Binary Ninja Plugin Implementation

The Binary Ninja plugin provides experimental synchronization support with basic functionality:

### Features and Limitations

```mermaid
graph LR
    subgraph "Binary Ninja Plugin"
        Core["retsync module<br/>(ext_bn/retsync/)"]
        Commands["Console Commands<br/>(Manual installation)"]
        Shortcuts["Global Shortcuts<br/>(Alt-S, Alt-Shift-S)"]
    end
    
    subgraph "Requirements"
        Version["Binary Ninja 2.2+"]
        Python["Python 3 Only"]
        MIT["MIT License<br/>(Different from GPL)"]
    end
    
    Core --> Commands
    Core --> Shortcuts
    Version --> Core
    Python --> Core
```

**Status:** Experimental - backup analysis databases before use

**Installation:** Manual copy to `%APPDATA%\Binary Ninja\plugins`

**Available Commands:**
- Basic synchronization enable/disable
- Hotkey bindings for breakpoints and stepping
- Console output: `[sync] commands added`

**Sources:** [README.md:350-376](), [README.md:656-679]()

## Request Handler System

All disassembler plugins implement a common request handling pattern with JSON message parsing and address validation:

### Request Processing Pipeline

```mermaid
flowchart TD
    Input["Raw Request<br/>[sync]{...}"]
    Parse["normalize() + json.loads()"]
    Validate["Address Validation<br/>(is_safe, rebase)"]
    Route["Route to Handler<br/>(req_handlers dict)"]
    Execute["Execute Request<br/>(req_loc, req_cmt, etc.)"]
    Refresh["UI Refresh<br/>(refresh_idaview_anyway)"]
    
    Input --> Parse
    Parse --> Validate
    Validate --> Route
    Route --> Execute
    Execute --> Refresh
    
    Parse -.-> Cache["Cache Incomplete JSON<br/>(prev_req)"]
    Validate -.-> Drop["Drop Unsafe Addresses"]
```

**Error Handling:**
- Incomplete JSON messages cached in `prev_req`
- Address safety validation via `is_safe(offset)`
- Request type validation against `req_handlers` dictionary
- Graceful degradation when IDB not active

**Sources:** [ext_ida/SyncPlugin.py:572-618](), [ext_ida/SyncPlugin.py:620-624](), [ext_ida/SyncPlugin.py:134-136]()

## Common Plugin Patterns

### Configuration Management

All plugins support local and global configuration files with consistent structure:

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        Project["Project .sync<br/>(IDB/Project dir)"]
        Global["Global .sync<br/>(Home directory)"]
        Default["Default Values<br/>(rsconfig.py)"]
    end
    
    subgraph "Configuration Sections"
        Interface["[INTERFACE]<br/>host, port"]
        Aliases["[ALIASES]<br/>module name mapping"]
        General["[GENERAL]<br/>use_raw_addr, logging"]
        Init["[INIT]<br/>embedded device context"]
    end
    
    Project --> Interface
    Global --> Interface
    Default --> Interface
    
    Project -.-> "Overrides Global"
    Global -.-> "Overrides Default"
```

**Priority Order:** Project → Global → Default

**Sources:** [README.md:115-247]()

### Broker Process Management

Each disassembler plugin manages a separate broker process for network communication:

**Broker Lifecycle:**
1. Plugin spawns `broker.py` with IDB name parameter
2. Broker connects to dispatcher on port 9100
3. Broker reports back with assigned port for plugin connection
4. Plugin connects to broker's assigned port
5. Bidirectional message forwarding established

**Process Management:**
- **IDA**: `QProcess` wrapper with signal handling
- **Ghidra**: Native Java process management
- **Binary Ninja**: Python subprocess management

**Sources:** [ext_ida/SyncPlugin.py:983-1005](), [ext_ida/SyncPlugin.py:814-845]()

---

# Page: IDA Pro Plugin

# IDA Pro Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ext_ida/SyncPlugin.py](ext_ida/SyncPlugin.py)
- [ext_ida/retsync/__init__.py](ext_ida/retsync/__init__.py)
- [ext_ida/retsync/syncrays.py](ext_ida/retsync/syncrays.py)
- [img/pipeline.png](img/pipeline.png)

</details>



## Purpose and Scope

The IDA Pro plugin provides real-time synchronization between IDA Pro's static analysis environment and dynamic debuggers. It serves as the disassembler-side component of the ret-sync framework, enabling bidirectional communication for location tracking, breakpoint management, comment synchronization, and decompiler integration.

This document covers the plugin's architecture, UI components, request handling system, and integration mechanisms. For information about the communication protocol, see [Network Communication Protocol](#5.3). For hex-rays decompiler integration details, see [Hex-Rays Decompiler Integration](#5.1).

## Plugin Architecture Overview

The IDA Pro plugin follows a multi-component architecture with clear separation between UI, communication, and request handling responsibilities.

```mermaid
graph TB
    subgraph "IDA Pro Integration"
        RetSyncPlugin["RetSyncPlugin<br/>Plugin Entry Point"]
        SyncForm_t["SyncForm_t<br/>Main UI Form"]
        RequestHandler["RequestHandler<br/>Request Processor"]
    end
    
    subgraph "Communication Layer"
        Broker["Broker<br/>Qt Process Manager"]
        BrokerSocket["broker_sock<br/>TCP Socket"]
    end
    
    subgraph "Specialized Components"
        GraphManager["GraphManager<br/>View Centering"]
        Syncrays["Syncrays<br/>HexRays Integration"]
        CmdHook["CmdHook<br/>Hotkey Management"]
    end
    
    subgraph "External Processes"
        BrokerPy["broker.py<br/>Python Process"]
        Dispatcher["Dispatcher<br/>Central Hub"]
    end
    
    RetSyncPlugin --> SyncForm_t
    SyncForm_t --> Broker
    SyncForm_t --> CmdHook
    Broker --> RequestHandler
    Broker --> BrokerPy
    RequestHandler --> GraphManager
    RequestHandler --> Syncrays
    RequestHandler --> BrokerSocket
    BrokerSocket --> BrokerPy
    BrokerPy --> Dispatcher
```

Sources: [ext_ida/SyncPlugin.py:1231-1259](), [ext_ida/SyncPlugin.py:952-1226](), [ext_ida/SyncPlugin.py:80-810](), [ext_ida/SyncPlugin.py:814-845]()

## Core Components

### RetSyncPlugin Class

The `RetSyncPlugin` class serves as the main plugin interface with IDA Pro, implementing the standard plugin_t interface.

| Property | Value | Purpose |
|----------|-------|---------|
| `flags` | `PLUGIN_PROC` | Process-specific plugin |
| `wanted_name` | 'ret-sync' | Plugin display name |
| `wanted_hotkey` | 'Alt-Shift-S' | Default activation hotkey |

Key methods:
- `init()`: Returns `PLUGIN_KEEP` to maintain plugin in memory
- `run()`: Creates and displays the `SyncForm_t` interface
- `term()`: Plugin cleanup (currently empty)

Sources: [ext_ida/SyncPlugin.py:1231-1256]()

### SyncForm_t UI Component

The `SyncForm_t` class extends `PluginForm` to provide the main synchronization interface with checkboxes, input fields, and control buttons.

```mermaid
graph LR
    subgraph "UI Controls"
        cb_sync["cb_sync<br/>Main Sync Toggle"]
        cb_hexrays["cb_hexrays<br/>HexRays Toggle"]
        input["input<br/>Module Name Field"]
        btn["btn<br/>Restart Button"]
    end
    
    subgraph "Event Handlers"
        cb_change_state["cb_change_state()<br/>Sync State Handler"]
        cb_hexrays_sync_state["cb_hexrays_sync_state()<br/>HexRays State Handler"]
        cb_btn_restart["cb_btn_restart()<br/>Restart Handler"]
    end
    
    subgraph "Hotkey System"
        init_hotkeys["init_hotkeys()<br/>Register Shortcuts"]
        uninit_hotkeys["uninit_hotkeys()<br/>Unregister Shortcuts"]
        cmd_hooks["cmd_hooks<br/>CmdHook Instance"]
    end
    
    cb_sync --> cb_change_state
    cb_hexrays --> cb_hexrays_sync_state
    btn --> cb_btn_restart
    init_hotkeys --> cmd_hooks
    uninit_hotkeys --> cmd_hooks
```

The form manages several critical functions:
- **Module Name Handling**: Discovers IDB name through `handle_name_aliasing()` using configuration files
- **Broker Lifecycle**: Controls broker process startup, restart, and shutdown
- **Hotkey Registration**: Manages debugger command shortcuts (F2, F10, F11, etc.)

Sources: [ext_ida/SyncPlugin.py:952-1226](), [ext_ida/SyncPlugin.py:1007-1044](), [ext_ida/SyncPlugin.py:1112-1127]()

## Request Handling System

The `RequestHandler` class processes incoming synchronization requests from debuggers, implementing a comprehensive request dispatch system.

### Request Types and Handlers

| Request Type | Handler Method | Purpose |
|--------------|----------------|---------|
| `loc` | `req_loc()` | Update disassembly view location |
| `cmt` | `req_cmt()` | Add comment at address |
| `rcmt` | `req_rcmt()` | Reset comment at address |
| `fcmt` | `req_fcmt()` | Add function comment |
| `lbl` | `req_lbl()` | Add label at address |
| `bc` | `req_bc()` | Color/highlight instructions |
| `rln` | `req_rln()` | Resolve address to symbol |
| `rrln` | `req_rrln()` | Resolve symbol to address |
| `patch` | `req_patch()` | Patch memory values |
| `cursor` | `req_cursor()` | Get current cursor position |
| `broker` | `req_broker()` | Handle broker notifications |
| `dialect` | `req_set_dbg_dialect()` | Set debugger command dialect |

### Address Translation System

The plugin implements sophisticated address translation to handle ASLR (Address Space Layout Randomization):

```mermaid
graph TB
    subgraph "Address Translation Flow"
        remote_addr["Remote Address<br/>(from debugger)"]
        base_remote["base_remote<br/>(debugger base)"]
        base_local["base<br/>(IDA base)"]
        local_addr["Local Address<br/>(IDA address)"]
    end
    
    subgraph "Translation Methods"
        rebase["rebase()<br/>Remote to Local"]
        rebase_local["rebase_local()<br/>Apply Local Base"]
        rebase_remote["rebase_remote()<br/>Apply Remote Base"]
        is_safe["is_safe()<br/>Validate Address"]
    end
    
    remote_addr --> rebase
    base_remote --> rebase
    base_local --> rebase
    rebase --> rebase_local
    rebase_local --> is_safe
    is_safe --> local_addr
    
    local_addr --> rebase_remote
    rebase_remote --> remote_addr
```

Key translation logic:
- `offset = (remote_addr - base_remote) + base_local`
- Safety validation ensures addresses fall within valid segments
- Bidirectional translation supports both incoming and outgoing requests

Sources: [ext_ida/SyncPlugin.py:138-170](), [ext_ida/SyncPlugin.py:134-136]()

## Communication Architecture

### Broker Process Management

The plugin spawns and manages a separate Python broker process for communication with the dispatcher.

```mermaid
sequenceDiagram
    participant UI as "SyncForm_t"
    participant Broker as "Broker (Qt Process)"
    participant BrokerPy as "broker.py Process"
    participant Handler as "RequestHandler"
    
    UI->>Broker: init_broker()
    Broker->>BrokerPy: start(cmdline)
    BrokerPy-->>Broker: started signal
    Broker->>UI: cb_broker_started()
    
    Note over BrokerPy: Connects to dispatcher
    
    BrokerPy->>Broker: stdout data
    Broker->>Handler: parse_exec(request)
    Handler->>Handler: Process request type
    Handler-->>BrokerPy: Response via socket
    
    UI->>Broker: smooth_kill()
    Broker->>Handler: kill_notice()
    Handler->>BrokerPy: Kill command
    BrokerPy-->>Broker: finished signal
```

The broker command line construction:
```
cmdline = "\"<PYTHON_PATH>\" -u \"<BROKER_PATH>\" --idb \"<module_name>\""
```

**Socket Communication**: The plugin maintains a TCP socket connection (`broker_sock`) to the broker process for sending notices and commands.

Sources: [ext_ida/SyncPlugin.py:983-1005](), [ext_ida/SyncPlugin.py:814-845](), [ext_ida/SyncPlugin.py:749-762]()

## Hotkey Integration System

The plugin implements a sophisticated hotkey system supporting both modern and legacy IDA Pro versions.

### Hotkey Mappings

| Key Combination | Function | Conflict Resolution |
|----------------|----------|-------------------|
| F2 | `bp_notice()` | Hooks 'BreakpointToggle' |
| F3 | `bp_oneshot_notice()` | None |
| F10 | `so_notice()` | None |
| F11 | `si_notice()` | Hooks 'FullScreen' |
| Ctrl-F1 | `export_bp_notice()` | Hooks 'ExternalHelp' |
| Ctrl-F2 | `hbp_notice()` | None |
| Ctrl-F3 | `hbp_oneshot_notice()` | None |
| Alt-F2 | `translate_notice()` | Hooks 'ManualInstruction' |
| Alt-F5 | `go_notice()` | None |
| Ctrl-Alt-F5 | `run_notice()` | None |

### CmdHook Implementation

The `CmdHook` class extends `ida_kernwin.UI_Hooks` to provide version-adaptive hotkey management:

```mermaid
graph TB
    subgraph "Version Detection"
        minver74sp1["minver74sp1()<br/>Check IDA >= 7.4 SP1"]
        bugfixed["bugfixed<br/>Preprocess Action Support"]
    end
    
    subgraph "Hotkey Management"
        add_hook["add_hook()<br/>Register Action Hook"]
        del_hook["del_hook()<br/>Unregister Hook"]
        preprocess_action["preprocess_action()<br/>Intercept Actions"]
    end
    
    subgraph "Registration Strategy"
        modern["Modern: Hook existing actions"]
        legacy["Legacy: Mute + register new"]
    end
    
    minver74sp1 --> bugfixed
    bugfixed --> modern
    bugfixed --> legacy
    modern --> add_hook
    legacy --> add_hook
    add_hook --> preprocess_action
```

Sources: [ext_ida/SyncPlugin.py:918-947](), [ext_ida/SyncPlugin.py:1007-1064]()

## Specialized Integration Components

### GraphManager

The `GraphManager` class handles automatic centering of graph views when location updates occur.

```python
class GraphManager():
    def center(self):
        curnode = ida_graph.viewer_get_curnode(self.graph_viewer)
        if not (self.prev_node == curnode):
            ida_graph.viewer_center_on(self.graph_viewer, curnode)
            self.prev_node = curnode
```

Sources: [ext_ida/SyncPlugin.py:883-896]()

### Syncrays Integration

The `Syncrays` class provides hex-rays decompiler synchronization through the separate syncrays.py module:

- **Location Callbacks**: `cb_loc()` updates pseudocode highlighting
- **Event Handling**: Registers hex-rays event callbacks
- **Version Compatibility**: Supports hex-rays versions >= 7.2

Sources: [ext_ida/retsync/syncrays.py:49-124](), [ext_ida/SyncPlugin.py:38]()

### Module Name Aliasing

The plugin supports configuration-based module name aliasing through the `.sync` configuration system:

```mermaid
graph LR
    subgraph "Name Resolution"
        default["get_root_filename()<br/>Default IDB Name"]
        config["load_configuration()<br/>Config File"]
        alias["conf.alias<br/>Override Name"]
        final["Final Module Name"]
    end
    
    subgraph "Validation"
        pdb_check["pdb_name_warning()<br/>PDB Name Validation"]
        rsds["read_rsds_pdb()<br/>Debug Directory"]
    end
    
    default --> config
    config --> alias
    alias --> final
    final --> pdb_check
    pdb_check --> rsds
```

Sources: [ext_ida/SyncPlugin.py:1112-1127](), [ext_ida/SyncPlugin.py:1098-1108]()

## Debugger Command Integration

The plugin supports multiple debugger dialects through the `dbg_dialect` system, enabling cross-platform command translation:

### Command Generation Examples

**Breakpoint Commands**:
```python
cmd = "%s0x%x" % (self.dbg_dialect['bp1' if oneshot else 'bp'], offset)
```

**Translation Commands**:
```python
cmd = self.dbg_dialect['prefix'] + "translate 0x%x 0x%x %s" % (self.base, ea, mod)
```

**Debugger-Specific Dialects**: The system adapts commands based on the connected debugger (GDB, WinDbg, x64dbg, LLDB) through the dialect system defined in `rsconfig.DBG_DIALECTS`.

Sources: [ext_ida/SyncPlugin.py:634-648](), [ext_ida/SyncPlugin.py:714-723](), [ext_ida/SyncPlugin.py:510-519]()

---

# Page: Ghidra Plugin

# Ghidra Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ext_ghidra/dist/ghidra_10.1.2_PUBLIC_20220213_retsync.zip](ext_ghidra/dist/ghidra_10.1.2_PUBLIC_20220213_retsync.zip)
- [ext_ghidra/src/main/java/retsync/RequestHandler.java](ext_ghidra/src/main/java/retsync/RequestHandler.java)
- [ext_ghidra/src/main/java/retsync/RetSyncComponent.java](ext_ghidra/src/main/java/retsync/RetSyncComponent.java)
- [ext_ghidra/src/main/java/retsync/RetSyncPlugin.java](ext_ghidra/src/main/java/retsync/RetSyncPlugin.java)

</details>



The Ghidra Plugin provides real-time synchronization between Ghidra's static analysis environment and external debuggers. This plugin acts as a server that receives commands from debugger clients, translates addresses between debugging and analysis contexts, and updates Ghidra's interface to reflect the current execution state.

For information about the communication protocol used between debuggers and disassemblers, see [Network Communication Protocol](#5.3). For details about other disassembler integrations, see [IDA Pro Plugin](#4.1) and [Binary Ninja Plugin](#4.3).

## Architecture Overview

The Ghidra plugin consists of three main components working together to provide seamless debugger synchronization:

**Plugin Architecture**
```mermaid
classDiagram
    class RetSyncPlugin {
        +RetSyncComponent uiComponent
        +ListenerBackground server
        +RequestHandler reqHandler
        +Program program
        +Address imageBaseLocal
        +Address imageBaseRemote
        +init()
        +serverStart()
        +serverStop()
        +rebase(base, offset)
        +gotoLoc(base, offset)
        +addCmt(base, offset, msg)
    }
    
    class RetSyncComponent {
        +DockingAction action_enable
        +DockingAction action_disable
        +NavigatableContextAction action_bp
        +NavigatableContextAction action_step
        +setConnected(dialect)
        +resetStatus()
        +createActions()
    }
    
    class RequestHandler {
        +NoticeHandler noticeHandler
        +SyncHandler syncHandler
        +ClientHandler curClient
        +parse(client, request)
        +lock()
        +unlock()
    }
    
    class NoticeHandler {
        +parse(notice)
        +getNormalizedFileName(pathString)
    }
    
    class SyncHandler {
        +parse(sync)
        +parseWindbgInput(pdbInfo)
    }
    
    class ListenerBackground {
        +bind()
        +stop()
        +run()
    }
    
    RetSyncPlugin --> RetSyncComponent : manages UI
    RetSyncPlugin --> RequestHandler : processes requests
    RetSyncPlugin --> ListenerBackground : network server
    RequestHandler --> NoticeHandler : handles notices
    RequestHandler --> SyncHandler : handles sync commands
```

Sources: [ext_ghidra/src/main/java/retsync/RetSyncPlugin.java:85-591](), [ext_ghidra/src/main/java/retsync/RetSyncComponent.java:54-352](), [ext_ghidra/src/main/java/retsync/RequestHandler.java:43-525]()

## Plugin Initialization and Lifecycle

The `RetSyncPlugin` extends Ghidra's `ProgramPlugin` class and integrates with Ghidra's plugin system through several lifecycle methods:

**Plugin Lifecycle Flow**
```mermaid
sequenceDiagram
    participant G as "Ghidra Tool"
    participant P as "RetSyncPlugin"
    participant C as "RetSyncComponent"
    participant S as "ListenerBackground"
    
    G->>P: init()
    P->>P: loadConfiguration()
    P->>C: new RetSyncComponent()
    C->>C: createActions()
    
    Note over G,S: User starts sync server
    C->>P: serverStart()
    P->>S: new ListenerBackground()
    P->>S: bind() and start()
    
    Note over G,S: Program events
    G->>P: programActivated()
    P->>P: update imageBaseLocal/Remote
    
    G->>P: programClosed()
    P->>P: cleanup state
    P->>S: stop() if last program
```

The plugin initialization process loads configuration from `.sync` files and sets up the necessary services:

- `ConsoleService` for logging output
- `GoToService` for navigation
- `ProgramManager` for program management  
- `CodeViewerService` for UI interaction
- `LocalColorizerService` for code highlighting

Sources: [ext_ghidra/src/main/java/retsync/RetSyncPlugin.java:128-145](), [ext_ghidra/src/main/java/retsync/RetSyncPlugin.java:147-199]()

## Configuration System

The plugin supports flexible configuration through `.sync` files located in the user's home directory or Ghidra project directory. The configuration system handles multiple sections:

| Section | Purpose | Key Settings |
|---------|---------|--------------|
| `[INTERFACE]` | Network settings | `host`, `port` (default: localhost:9100) |
| `[GENERAL]` | Address handling | `use_raw_addr` (bypass rebasing) |
| `[ALIASES]` | Module name mapping | Maps debugger module names to program names |
| `[GHIDRA]` | Ghidra-specific options | `enhanced_highlight` for improved visualization |

**Configuration Loading Process**
```mermaid
flowchart TD
    A["loadConfiguration()"] --> B["Search project directory"]
    B --> C["Search user home"]
    C --> D["parseIni()"]
    D --> E["Parse [INTERFACE] section"]
    D --> F["Parse [GENERAL] section"]  
    D --> G["Parse [ALIASES] section"]
    D --> H["Parse [GHIDRA] section"]
    E --> I["Set SYNC_HOST, SYNC_PORT"]
    F --> J["Set bUseRawAddr"]
    G --> K["Build aliases HashMap"]
    H --> L["Set bUseEnhancedHighlight"]
```

Sources: [ext_ghidra/src/main/java/retsync/RetSyncPlugin.java:252-342]()

## Address Translation and Rebasing

One of the plugin's core functions is translating addresses between the debugger's runtime context and Ghidra's analysis context to handle ASLR (Address Space Layout Randomization):

**Address Translation Methods**
```mermaid
flowchart LR
    A["Remote Address<br/>(Debugger)"] --> B["rebaseLocal()"]
    B --> C["Local Address<br/>(Ghidra)"]
    
    D["Local Address<br/>(Ghidra)"] --> E["rebaseRemote()"]
    E --> F["Remote Address<br/>(Debugger)"]
    
    G["Base + Offset"] --> H["rebase()"]
    H --> I["Updates imageBaseRemote<br/>Returns local address"]
```

The rebasing logic accounts for different image base addresses:

```
dest = imageBaseLocal + (remote_addr - imageBaseRemote)
```

When `bUseRawAddr` is enabled, the plugin bypasses rebasing and uses addresses directly, which is useful for embedded systems or cases where ASLR is not a factor.

Sources: [ext_ghidra/src/main/java/retsync/RetSyncPlugin.java:363-420]()

## Request Processing System

The `RequestHandler` processes two types of JSON messages from debugger clients:

**Request Processing Flow**
```mermaid
flowchart TD
    A["JSON Request"] --> B["RequestType.extract()"]
    B --> C{Request Type?}
    C -->|"[notice]"| D["NoticeHandler.parse()"]
    C -->|"[sync]"| E["SyncHandler.parse()"]
    
    D --> F["new_dbg: Set dialect"]
    D --> G["module: Switch program"]
    D --> H["dbg_quit: Cleanup"]
    D --> I["bc: Color tracing"]
    
    E --> J["loc: Navigate to address"]
    E --> K["cmt: Add comment"]
    E --> L["rln: Resolve symbol"]
    E --> M["bp: Set breakpoint"]
```

### Notice Handler Operations

| Notice Type | Purpose | Key Actions |
|-------------|---------|-------------|
| `new_dbg` | Debugger connection | Set dialect, enable UI, start highlighting |
| `module` | Program switching | Auto-switch programs, update remote bases |
| `dbg_quit` | Debugger disconnect | Cleanup state, disable sync |
| `sync_mode` | Auto-switch control | Enable/disable automatic program switching |
| `bc` | Color tracing | Control execution path highlighting |

### Sync Handler Operations  

| Sync Type | Purpose | Implementation |
|-----------|---------|----------------|
| `loc` | Location update | `gotoLoc()` with address rebasing |
| `cmt` | Add comment | `addCmt()` with `AppendCommentCmd` |
| `rln` | Resolve symbol | `getSymAt()` with symbol table lookup |
| `rrln` | Reverse resolve | `getSymAddr()` with address translation |
| `modcheck` | Verify program | Compare MD5 or PDB signatures |

Sources: [ext_ghidra/src/main/java/retsync/RequestHandler.java:85-118](), [ext_ghidra/src/main/java/retsync/RequestHandler.java:136-339](), [ext_ghidra/src/main/java/retsync/RequestHandler.java:353-505]()

## User Interface and Actions

The `RetSyncComponent` provides a docked UI panel and registers numerous actions for debugger control:

**UI Action Categories**
```mermaid
mindmap
  root((RetSync Actions))
    Server Control
      action_enable
        Alt+S
        Start listener
      action_disable
        Shift+Alt+S
        Stop listener
      action_refresh
        Alt+R
        Restart listener
    Execution Control
      action_step
        F10
        Single step
      action_trace  
        F11
        Single trace
      action_go
        F5
        Continue execution
      action_run
        Alt+F5
        Run from start
    Breakpoints
      action_bp
        F2
        Set breakpoint
      action_hbp
        Ctrl+F2
        Hardware breakpoint
      action_bp1
        Alt+F3
        One-shot breakpoint
    Utilities
      action_translate
        Alt+F2
        Address translation
      action_reload_conf
        Shift+Alt+R
        Reload configuration
```

The UI displays connection status through color-coded labels:
- **Black**: Idle (no server running)
- **Blue**: Enabled (server listening) 
- **Green**: Running (debugger connected)

Sources: [ext_ghidra/src/main/java/retsync/RetSyncComponent.java:182-306](), [ext_ghidra/src/main/java/retsync/RetSyncComponent.java:308-346]()

## Communication with Debuggers

The plugin operates as a TCP server that accepts connections from debugger clients. The `ListenerBackground` class handles the network communication:

**Communication Architecture**
```mermaid
sequenceDiagram
    participant D as "Debugger Client"
    participant L as "ListenerBackground"
    participant R as "RequestHandler"
    participant P as "RetSyncPlugin"
    
    D->>L: TCP connection (port 9100)
    L->>R: new ClientHandler
    D->>L: [notice]{"type":"new_dbg","dialect":"gdb"}
    L->>R: parse(client, request)
    R->>P: Update UI, set dialect
    
    loop Real-time sync
        D->>L: [sync]{"type":"loc","base":0x400000,"offset":0x1234}
        L->>R: parse(client, request)
        R->>P: gotoLoc(base, offset)
        P->>P: rebase address and navigate
    end
    
    P->>L: User action (breakpoint)
    L->>D: Send debugger command
```

The plugin supports multiple debugger dialects through the `DebuggerDialects` system, which provides appropriate command syntax for different debuggers (GDB, WinDbg, x64dbg, LLDB).

Sources: [ext_ghidra/src/main/java/retsync/RetSyncPlugin.java:210-241](), [ext_ghidra/src/main/java/retsync/RequestHandler.java:142-157]()

---

# Page: Binary Ninja Plugin

# Binary Ninja Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ext_bn/retsync/README.md](ext_bn/retsync/README.md)
- [ext_bn/retsync/__init__.py](ext_bn/retsync/__init__.py)
- [ext_bn/retsync/plugin.json](ext_bn/retsync/plugin.json)
- [ext_bn/retsync/retsync/rswidget.py](ext_bn/retsync/retsync/rswidget.py)
- [ext_bn/retsync/sync.py](ext_bn/retsync/sync.py)

</details>



The Binary Ninja plugin provides synchronization capabilities between Binary Ninja and various debuggers (GDB, WinDbg, x64dbg, LLDB, OllyDbg) through ret-sync's communication infrastructure. This plugin enables real-time location tracking, comment synchronization, and bidirectional command execution between the disassembler and debugger environments.

For information about the overall system architecture and communication protocols, see [System Architecture](#2). For details about specific debugger integrations, see [Debugger Plugins](#3).

## Plugin Architecture

The Binary Ninja plugin implements a TCP server-based architecture that accepts connections from debugger clients and provides bidirectional synchronization capabilities.

```mermaid
graph TB
    subgraph "Binary Ninja Plugin Components"
        SyncPlugin["SyncPlugin<br/>(UIContextNotification)"]
        RequestHandler["RequestHandler<br/>(Message Router)"]
        SyncHandler["SyncHandler<br/>(Sync Commands)"]
        NoticeHandler["NoticeHandler<br/>(Notice Commands)"]
        ProgramManager["ProgramManager<br/>(Multi-tab Support)"]
        SyncDockWidget["SyncDockWidget<br/>(UI Status Panel)"]
    end
    
    subgraph "Network Layer"
        ClientListenerTask["ClientListenerTask<br/>(TCP Server Thread)"]
        ClientListener["ClientListener<br/>(asyncore.dispatcher)"]
        ClientHandler["ClientHandler<br/>(Per-connection Handler)"]
    end
    
    subgraph "Binary Ninja Integration"
        UIContextNotification["UIContextNotification<br/>(Tab Events)"]
        ViewFrame["ViewFrame<br/>(Navigation)"]
        BinaryView["BinaryView<br/>(Analysis Data)"]
        UIActionHandler["UIActionHandler<br/>(Hotkeys)"]
    end
    
    SyncPlugin --> RequestHandler
    SyncPlugin --> ProgramManager
    SyncPlugin --> SyncDockWidget
    SyncPlugin --> ClientListenerTask
    
    RequestHandler --> SyncHandler
    RequestHandler --> NoticeHandler
    
    ClientListenerTask --> ClientListener
    ClientListener --> ClientHandler
    ClientHandler --> RequestHandler
    
    SyncPlugin -.-> UIContextNotification
    SyncPlugin -.-> ViewFrame
    SyncPlugin -.-> BinaryView
    SyncPlugin -.-> UIActionHandler
```

Sources: [ext_bn/retsync/sync.py:453-791](), [ext_bn/retsync/__init__.py:39-67](), [ext_bn/retsync/retsync/rswidget.py:53-124]()

## Message Processing System

The plugin processes two types of messages from debuggers: sync requests for real-time operations and notice messages for state management.

```mermaid
sequenceDiagram
    participant Debugger as "Debugger Client"
    participant ClientHandler as "ClientHandler"
    participant RequestHandler as "RequestHandler"
    participant SyncHandler as "SyncHandler"
    participant NoticeHandler as "NoticeHandler"
    participant SyncPlugin as "SyncPlugin"
    participant BinaryNinja as "Binary Ninja UI"
    
    Note over Debugger,BinaryNinja: Connection Establishment
    Debugger->>ClientHandler: TCP Connection
    ClientHandler->>RequestHandler: Initialize handlers
    
    Note over Debugger,BinaryNinja: Location Synchronization
    Debugger->>ClientHandler: "[sync]{\"type\":\"loc\",\"base\":0x400000,\"offset\":0x1234}"
    ClientHandler->>RequestHandler: parse(client, request)
    RequestHandler->>SyncHandler: req_loc(sync)
    SyncHandler->>SyncPlugin: goto(base, offset)
    SyncPlugin->>SyncPlugin: rebase(base, offset)
    SyncPlugin->>BinaryNinja: navigate(view, goto_addr)
    
    Note over Debugger,BinaryNinja: Debugger State Changes
    Debugger->>ClientHandler: "[notice]{\"type\":\"new_dbg\",\"dialect\":\"gdb\"}"
    ClientHandler->>RequestHandler: parse(client, request)
    RequestHandler->>NoticeHandler: req_new_dbg(notice)
    NoticeHandler->>SyncPlugin: bootstrap(dialect)
    
    Note over Debugger,BinaryNinja: Comment Synchronization
    Debugger->>ClientHandler: "[sync]{\"type\":\"cmt\",\"offset\":0x1234,\"msg\":\"comment\"}"
    ClientHandler->>RequestHandler: parse(client, request)
    RequestHandler->>SyncHandler: req_cmt(sync)
    SyncHandler->>SyncPlugin: add_cmt(base, offset, cmt)
    SyncPlugin->>BinaryNinja: set_comment_at(cmt_addr, cmt)
```

Sources: [ext_bn/retsync/sync.py:245-279](), [ext_bn/retsync/sync.py:58-130](), [ext_bn/retsync/sync.py:132-221]()

## Core Classes and Responsibilities

### SyncPlugin Class

The `SyncPlugin` class serves as the main controller, extending `UIContextNotification` to receive Binary Ninja events and coordinate all plugin functionality.

| Method | Purpose |
|--------|---------|
| `OnAfterOpenFile` | Track new file tabs in `ProgramManager` |
| `OnBeforeCloseFile` | Clean up closed file references |
| `OnViewChange` | Update current context and restore remote base addresses |
| `bootstrap` | Initialize debugger dialect and enable hotkeys |
| `goto` | Navigate to debugger location with address rebasing |
| `rebase` | Translate addresses between debugger and disassembler contexts |

Sources: [ext_bn/retsync/sync.py:453-791]()

### Request Processing Classes

The plugin implements a three-tier request processing system:

| Class | Responsibility | Key Methods |
|-------|---------------|-------------|
| `RequestHandler` | Parse JSON messages and route to appropriate handlers | `parse`, `safe_parse` |
| `SyncHandler` | Handle synchronization commands (location, comments, cursor) | `req_loc`, `req_cmt`, `req_cursor` |
| `NoticeHandler` | Handle state notifications (debugger connect/disconnect, module changes) | `req_new_dbg`, `req_module`, `req_sync_mode` |

Sources: [ext_bn/retsync/sync.py:245-279](), [ext_bn/retsync/sync.py:58-130](), [ext_bn/retsync/sync.py:132-221]()

### Network Communication Layer

```mermaid
graph LR
    subgraph "Threading Model"
        MainThread["Main Thread<br/>(Binary Ninja UI)"]
        ListenerThread["ClientListenerTask<br/>(TCP Server Thread)"]
        AsyncoreLoop["asyncore.loop()<br/>(Event Loop)"]
    end
    
    subgraph "Connection Handling"
        ClientListener["ClientListener<br/>(Accept Connections)"]
        ClientHandler["ClientHandler<br/>(Per-Client Handler)"]
        RequestHandler["RequestHandler<br/>(Thread-Safe Parsing)"]
    end
    
    ListenerThread --> AsyncoreLoop
    AsyncoreLoop --> ClientListener
    ClientListener --> ClientHandler
    ClientHandler --> RequestHandler
    RequestHandler --> MainThread
    
    MainThread -.-> RequestHandler
```

The network layer uses Python's `asyncore` module for asynchronous I/O handling within a dedicated thread. Thread safety is ensured through the `client_lock` mechanism in `RequestHandler`.

Sources: [ext_bn/retsync/sync.py:334-375](), [ext_bn/retsync/sync.py:309-332](), [ext_bn/retsync/sync.py:281-307]()

## Address Translation and Multi-Program Support

### Address Rebasing System

The plugin handles ASLR (Address Space Layout Randomization) through a rebasing mechanism that translates addresses between debugger and disassembler contexts:

| Method | Formula | Purpose |
|--------|---------|---------|
| `rebase_local` | `offset = (remote_offset - remote_base) + local_base` | Convert debugger address to Binary Ninja address |
| `rebase_remote` | `offset = (local_offset - local_base) + remote_base` | Convert Binary Ninja address to debugger address |
| `is_safe` | `binary_view.is_valid_offset(offset)` | Validate address is within valid segments |

Sources: [ext_bn/retsync/sync.py:601-634]()

### Program Management

The `ProgramManager` class maintains state for multiple open programs and handles tab switching:

```mermaid
graph TB
    subgraph "Program State Management"
        ProgramManager["ProgramManager"]
        Program["Program<br/>(dataclass)"]
        OrderedDict["OrderedDict<br/>(opened programs)"]
    end
    
    subgraph "Program Properties"
        Path["path: Path"]
        Base["base: int"]
        RefCount["refcount: int"]
    end
    
    ProgramManager --> OrderedDict
    OrderedDict --> Program
    Program --> Path
    Program --> Base
    Program --> RefCount
    
    subgraph "Operations"
        Add["add(file)"]
        Remove["remove(file)"]
        GetBase["get_base(pgm)"]
        SetBase["set_base(pgm, base)"]
        ListDyn["list_dyn()"]
    end
    
    ProgramManager --> Add
    ProgramManager --> Remove
    ProgramManager --> GetBase
    ProgramManager --> SetBase
    ProgramManager --> ListDyn
```

Sources: [ext_bn/retsync/sync.py:377-451]()

## User Interface Integration

### Dock Widget

The `SyncDockWidget` provides a status panel showing connection state and active program information:

| Status | Color | Meaning |
|--------|-------|---------|
| `idle` | Default | No debugger connection |
| `listening` | Blue | TCP server active, waiting for connections |
| `connected` | Green | Active debugger session |

Sources: [ext_bn/retsync/retsync/rswidget.py:53-124]()

### Hotkey System

The plugin registers hotkeys for common debugger operations:

| Hotkey | Command | Function |
|--------|---------|----------|
| `Alt+S` | `SyncEnable` | Start TCP server |
| `Alt+Shift+S` | `SyncDisable` | Stop TCP server |
| `F2` | `SyncBp` | Set breakpoint at cursor |
| `F10` | `SyncStepOver` | Step over in debugger |
| `F11` | `SyncStepInto` | Step into in debugger |
| `Alt+F2` | `SyncTranslate` | Get debugger address for cursor location |

Sources: [ext_bn/retsync/__init__.py:43-62]()

## Command Translation System

The plugin translates Binary Ninja commands to debugger-specific syntax using dialect configurations loaded from `rsconfig.DBG_DIALECTS`:

```mermaid
graph LR
    subgraph "Command Flow"
        UIAction["User Action<br/>(F2, F10, etc.)"]
        PluginCommand["Plugin Command<br/>(cmd_bp, cmd_si, etc.)"]
        DialectLookup["Dialect Lookup<br/>(self.dbg_dialect)"]
        CommandSend["send_cmd(cmd, args)"]
        DebuggerExecution["Debugger Execution"]
    end
    
    UIAction --> PluginCommand
    PluginCommand --> DialectLookup
    DialectLookup --> CommandSend
    CommandSend --> DebuggerExecution
    
    subgraph "Address Translation"
        CursorLocation["getCurrentOffset()"]
        RebaseRemote["rebase_remote(ui_addr)"]
        RemoteAddress["Remote Address"]
    end
    
    PluginCommand --> CursorLocation
    CursorLocation --> RebaseRemote
    RebaseRemote --> RemoteAddress
    RemoteAddress --> CommandSend
```

Sources: [ext_bn/retsync/sync.py:695-770]()

## Configuration and Initialization

The plugin loads configuration through the shared `rsconfig` module and initializes its components in a specific sequence:

1. Plugin registration via `UIContextNotification`
2. Dock widget creation and placement
3. Hotkey registration through `UIActionHandler`
4. TCP server startup on user activation

Sources: [ext_bn/retsync/__init__.py:65-67](), [ext_bn/retsync/sync.py:481-485]()

---

# Page: Advanced Features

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

# Page: Hex-Rays Decompiler Integration

# Hex-Rays Decompiler Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ext_ida/retsync/__init__.py](ext_ida/retsync/__init__.py)
- [ext_ida/retsync/syncrays.py](ext_ida/retsync/syncrays.py)
- [img/pipeline.png](img/pipeline.png)

</details>



## Purpose and Scope

This document explains ret-sync's integration with IDA Pro's Hex-Rays decompiler, which enables real-time synchronization between debugger execution and pseudocode views. The integration automatically highlights the currently executing line in the decompiler's pseudocode output, providing visual correlation between low-level debugging and high-level code representation.

For general IDA Pro plugin architecture, see [IDA Pro Plugin](#4.1). For address translation mechanisms, see [Address Translation and ASLR Handling](#2.3).

## Architecture Overview

The Hex-Rays integration operates as a specialized component within the IDA Pro plugin, managing pseudocode window synchronization through event callbacks and address mapping.

```mermaid
graph TB
    subgraph "IDA Pro Plugin"
        SyncPlugin["SyncPlugin.py"]
        Broker["Broker Process"]
    end
    
    subgraph "Hex-Rays Integration"
        Syncrays["Syncrays"]
        HexEventCb["HexEventCb"]
    end
    
    subgraph "IDA Pro APIs"
        HexraysAPI["ida_hexrays API"]
        IdaAPI["idaapi"]
    end
    
    subgraph "Debugger Communication"
        Dispatcher["Dispatcher"]
        DebuggerPlugin["Debugger Plugin"]
    end
    
    DebuggerPlugin --> Dispatcher
    Dispatcher --> Broker
    Broker --> SyncPlugin
    SyncPlugin --> Syncrays
    Syncrays --> HexEventCb
    Syncrays --> HexraysAPI
    Syncrays --> IdaAPI
    HexEventCb --> Syncrays
```

**Architecture Diagram: Hex-Rays Integration in ret-sync**

Sources: [ext_ida/retsync/syncrays.py:1-124]()

## Core Components

### Syncrays Class

The `Syncrays` class serves as the primary interface for pseudocode synchronization, managing decompiler state and visual highlighting.

| Attribute | Type | Purpose |
|-----------|------|---------|
| `enabled` | bool | Tracks callback installation status |
| `prev_ea` | int | Previously highlighted address |
| `discarded_ea` | int | Address to clear highlighting from |
| `last_func` | int | Last processed function start address |
| `vdui_t` | object | Hex-Rays UI interface |
| `cfunc` | object | Current decompiled function |
| `eamap` | dict | Address-to-pseudocode mapping |
| `safe_mode` | bool | Compatibility mode for older versions |

```mermaid
classDiagram
    class Syncrays {
        -enabled: bool
        -prev_ea: int
        -discarded_ea: int
        -last_func: int
        -vdui_t: object
        -cfunc: object
        -eamap: dict
        -safe_mode: bool
        -event_cb: function
        +__init__()
        +enable()
        +disable()
        +color_ins_vec(ea, col)
        +cb_loc(ea)
    }
    
    class HexEventCb {
        -syncrays: Syncrays
        +__init__(syncrays)
        +event_cb(event, *args)
    }
    
    Syncrays --> HexEventCb : creates
    HexEventCb --> Syncrays : references
```

**Class Diagram: Core Hex-Rays Integration Classes**

Sources: [ext_ida/retsync/syncrays.py:49-124]()

### HexEventCb Class

The `HexEventCb` class implements the callback interface for Hex-Rays events, specifically handling pseudocode refresh notifications.

```mermaid
sequenceDiagram
    participant HexRays as "Hex-Rays Decompiler"
    participant HexEventCb as "HexEventCb.event_cb"
    participant Syncrays as "Syncrays"
    
    HexRays->>HexEventCb: "hxe_func_printed event"
    HexEventCb->>HexEventCb: "Check event type"
    HexEventCb->>Syncrays: "Compare cfunc.entry_ea with last_func"
    alt "Same function as last sync"
        HexEventCb->>Syncrays: "Set last_func = None (force refresh)"
    end
```

**Sequence Diagram: Hex-Rays Event Handling**

Sources: [ext_ida/retsync/syncrays.py:28-46]()

## Synchronization Workflow

The synchronization process follows a specific workflow when the debugger hits a breakpoint or executes an instruction:

```mermaid
flowchart TD
    A["cb_loc(ea) called"] --> B{"safe_mode check"}
    B -->|"safe_mode = True"| C["Return (no sync)"]
    B -->|"safe_mode = False"| D["idaapi.get_func(ea)"]
    D --> E{"Function found?"}
    E -->|"No"| F["Return"]
    E -->|"Yes"| G{"last_func != func.start_ea?"}
    G -->|"Yes"| H["ida_hexrays.open_pseudocode(ea, 0)"]
    G -->|"No"| M["Get existing cfunc"]
    H --> I["Get cfunc and eamap"]
    I --> J["Update last_func"]
    J --> K["Get pseudocode lines"]
    M --> K
    K --> L["color_ins_vec for each address"]
    L --> N["Update prev_ea and discarded_ea"]
```

**Flowchart: Pseudocode Synchronization Process**

Sources: [ext_ida/retsync/syncrays.py:93-124]()

### Address-to-Pseudocode Mapping

The integration uses Hex-Rays' `eamap` to correlate assembly addresses with pseudocode line positions:

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `cfunc.get_eamap()` | Extract address mapping | Dictionary of EA → instruction objects |
| `cfunc.find_item_coords(ins)` | Get pseudocode coordinates | Tuple (x, y) position |
| `cfunc.get_pseudocode()` | Access pseudocode lines | List of pseudocode line objects |

Sources: [ext_ida/retsync/syncrays.py:112-116]()

## Version Compatibility and Safe Mode

The integration implements version checking to ensure compatibility with Hex-Rays decompiler versions:

```mermaid
graph LR
    A["init_hexrays_plugin()"] --> B{"Plugin available?"}
    B -->|"No"| C["Print 'hexrays not available'"]
    B -->|"Yes"| D["get_hexrays_version()"]
    D --> E["Parse version (major.minor.revision.build)"]
    E --> F{"Version >= 7.2?"}
    F -->|"No"| G["safe_mode = True"]
    F -->|"Yes"| H["safe_mode = False"]
    G --> I["Limited functionality"]
    H --> J["Full synchronization"]
```

**Flowchart: Version Compatibility Logic**

The `find_item_coords()` function requires Hex-Rays version 7.2 or higher. When running on older versions, the integration enters safe mode and disables pseudocode synchronization.

Sources: [ext_ida/retsync/syncrays.py:62-71](), [ext_ida/retsync/syncrays.py:96-98]()

## Visual Highlighting System

The integration provides visual feedback through color-coded line highlighting:

| Color Constant | Purpose | Applied To |
|----------------|---------|------------|
| `rsconfig.COL_CURLINE_HEX` | Current execution line | Active debugger position |
| `rsconfig.COL_PREVLINE_HEX` | Previous execution line | Last debugger position |
| `rsconfig.COL_BLANK_HEX` | Clear highlighting | Discarded positions |

The `color_ins_vec()` function applies background colors to pseudocode lines by:
1. Looking up the address in `eamap` to find corresponding instructions
2. Using `find_item_coords()` to get line coordinates
3. Setting the `bgcolor` property of the pseudocode line object

Sources: [ext_ida/retsync/syncrays.py:82-91](), [ext_ida/retsync/syncrays.py:117-119]()

## Integration Points

The Hex-Rays integration connects to the broader ret-sync system through several key interfaces:

```mermaid
graph TB
    subgraph "ret-sync Core"
        SyncPlugin["SyncPlugin"]
        RequestHandler["RequestHandler"] 
    end
    
    subgraph "Syncrays Integration"
        Syncrays["Syncrays instance"]
        enable["enable()"]
        disable["disable()"]
        cb_loc["cb_loc()"]
    end
    
    subgraph "Hex-Rays API"
        install_callback["install_hexrays_callback()"]
        remove_callback["remove_hexrays_callback()"]
        open_pseudocode["open_pseudocode()"]
    end
    
    SyncPlugin --> enable
    SyncPlugin --> disable
    RequestHandler --> cb_loc
    enable --> install_callback
    disable --> remove_callback
    cb_loc --> open_pseudocode
```

**Integration Diagram: Syncrays Connection Points**

The integration is activated when the main IDA Pro plugin initializes and deactivated during plugin shutdown. Location updates from the debugger trigger the `cb_loc()` callback to maintain synchronization.

Sources: [ext_ida/retsync/syncrays.py:73-79](), [ext_ida/retsync/syncrays.py:93-124]()

---

# Page: Debugger Command Dialects

# Debugger Command Dialects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ext_ghidra/dist/ghidra_9.2.3_PUBLIC_20210506_retsync.zip](ext_ghidra/dist/ghidra_9.2.3_PUBLIC_20210506_retsync.zip)
- [ext_ghidra/src/main/java/retsync/DebuggerDialects.java](ext_ghidra/src/main/java/retsync/DebuggerDialects.java)
- [ext_ida/retsync/rsconfig.py](ext_ida/retsync/rsconfig.py)

</details>



This document explains how ret-sync translates commands across different debugger platforms and handles syntax variations between debuggers. The dialect system enables unified command operations while abstracting the underlying debugger-specific syntax differences.

For information about the broader communication protocol between debuggers and disassemblers, see [Network Communication Protocol](#5.3). For details about address translation between debugger and disassembler contexts, see [Address Translation and ASLR Handling](#2.3).

## Purpose and Scope

The debugger command dialect system solves the fundamental problem that different debuggers use completely different command syntax for identical operations. For example, setting a breakpoint requires `bp` in WinDbg, `b *` in GDB, and `bp` in x64dbg. The dialect system provides a unified abstraction layer that allows disassembler plugins to send standardized commands that are automatically translated to the appropriate debugger-specific syntax.

## Dialect System Architecture

The dialect system uses a dictionary-based mapping approach where each supported debugger has a defined set of command translations. The system operates at the disassembler plugin level, translating abstract command intentions into concrete debugger commands before transmission.

```mermaid
graph TB
    subgraph "Disassembler Plugin Layer"
        UserAction["User Action<br/>(F2 for breakpoint)"]
        AbstractCmd["Abstract Command<br/>('bp', address)"]
        DialectEngine["Dialect Translation Engine"]
    end
    
    subgraph "Dialect Definitions"
        WinDbgDict["DBG_DIALECTS['windbg']<br/>{'bp': 'bp '}"]
        GdbDict["DBG_DIALECTS['gdb']<br/>{'bp': 'b *'}"]
        X64DbgDict["DBG_DIALECTS['x64_dbg']<br/>{'bp': 'bp '}"]
        LldbDict["DBG_DIALECTS['lldb']<br/>{'bp': 'b *'}"]
        OllyDict["DBG_DIALECTS['ollydbg2']<br/>{'bp': 'bb '}"]
    end
    
    subgraph "Concrete Commands"
        WinDbgCmd["WinDbg Command<br/>'bp 0x401000'"]
        GdbCmd["GDB Command<br/>'b *0x401000'"]
        X64DbgCmd["x64dbg Command<br/>'bp 0x401000'"]
    end
    
    UserAction --> AbstractCmd
    AbstractCmd --> DialectEngine
    
    DialectEngine --> WinDbgDict
    DialectEngine --> GdbDict
    DialectEngine --> X64DbgDict
    DialectEngine --> LldbDict
    DialectEngine --> OllyDict
    
    WinDbgDict --> WinDbgCmd
    GdbDict --> GdbCmd  
    X64DbgDict --> X64DbgCmd
```

**Dialect Translation Flow**
The system translates user actions into debugger-specific commands through a multi-step process where abstract command intentions are mapped to concrete syntax using the appropriate dialect dictionary.

Sources: [ext_ida/retsync/rsconfig.py:92-141](), [ext_ghidra/src/main/java/retsync/DebuggerDialects.java:31-103]()

## Supported Debugger Dialects

The ret-sync system supports five primary debugger dialects, each with distinct command syntax patterns and operational characteristics.

| Debugger | Prefix | Step Into | Step Over | Continue | Breakpoint | Hardware BP | One-shot BP |
|----------|--------|-----------|-----------|----------|------------|-------------|-------------|
| **WinDbg** | `!` | `t` | `p` | `g` | `bp ` | `ba e 1 ` | `bp /1 ` |
| **GDB** | `` | `si` | `ni` | `continue` | `b *` | `hb *` | `tb *` |
| **LLDB** | `` | `si` | `ni` | `continue` | `b *` | `xxx` | `tb *` |
| **x64dbg** | `!` | `sti` | `sto` | `go` | `bp ` | `bph ` | `bp ` |
| **OllyDbg2** | `` | `si` | `so` | `go` | `bb ` | `xxx ` | `xxx ` |

### Windows-Based Debuggers

Windows-based debuggers (WinDbg, x64dbg, OllyDbg2) typically use command prefixes and have specific syntax patterns for hardware breakpoints and execution control.

```mermaid
graph LR
    subgraph "Windows Debugger Characteristics"
        WinDbg["WinDbg<br/>prefix='!'<br/>hardware_bp='ba e 1'"]
        X64Dbg["x64dbg<br/>prefix='!'<br/>hardware_bp='bph'<br/>oneshot_post=',ss'"]
        Olly["OllyDbg2<br/>prefix=''<br/>limited_hw_support"]
    end
    
    subgraph "Command Categories"
        StepCmds["Step Commands<br/>t/p (WinDbg)<br/>sti/sto (x64dbg)"]
        BpCmds["Breakpoint Commands<br/>bp (WinDbg/x64dbg)<br/>bb (OllyDbg2)"]
        ExecCmds["Execution Commands<br/>g (WinDbg)<br/>go (x64dbg/OllyDbg2)"]
    end
    
    WinDbg --> StepCmds
    X64Dbg --> StepCmds
    Olly --> StepCmds
    
    WinDbg --> BpCmds
    X64Dbg --> BpCmds
    Olly --> BpCmds
```

**Windows Debugger Command Patterns**
Windows-based debuggers share common patterns but have unique syntax variations for specialized operations like hardware breakpoints and one-shot execution.

### Unix-Based Debuggers

Unix-based debuggers (GDB, LLDB) follow more consistent command patterns with full word commands and asterisk-prefixed addresses for breakpoints.

```mermaid
graph LR
    subgraph "Unix Debugger Characteristics"
        Gdb["GDB<br/>prefix=''<br/>full_word_cmds<br/>asterisk_addresses"]
        Lldb["LLDB<br/>prefix=''<br/>similar_to_gdb<br/>limited_hw_support"]
    end
    
    subgraph "Shared Patterns"
        UnixStep["Step Commands<br/>si (step into)<br/>ni (next instruction)"]
        UnixBp["Breakpoint Syntax<br/>'b *address'<br/>'tb *address' (temporary)"]
        UnixExec["Execution Control<br/>'continue'<br/>'run'"]
    end
    
    Gdb --> UnixStep
    Lldb --> UnixStep
    
    Gdb --> UnixBp
    Lldb --> UnixBp
    
    Gdb --> UnixExec
    Lldb --> UnixExec
```

**Unix Debugger Command Consistency**
Unix-based debuggers maintain more consistent command syntax with GDB serving as the primary reference implementation for command patterns.

Sources: [ext_ida/retsync/rsconfig.py:92-141](), [ext_ghidra/src/main/java/retsync/DebuggerDialects.java:33-103](), [ext_ghidra/src/main/java/retsync/DebuggerDialects.java:105]()

## Command Translation Process

The dialect system performs command translation through a lookup mechanism that maps abstract command types to debugger-specific syntax. The translation process involves command type identification, dialect selection, and syntax formatting.

```mermaid
sequenceDiagram
    participant User as "User Interface"
    participant Plugin as "Disassembler Plugin"
    participant Dialect as "Dialect Engine"
    participant Debugger as "Target Debugger"
    
    User->>Plugin: "Press F2 at address 0x401000"
    Plugin->>Plugin: "Identify command type: 'bp'"
    Plugin->>Dialect: "translate('bp', 'gdb', '0x401000')"
    
    Note over Dialect: Lookup DBG_DIALECTS['gdb']
    Dialect->>Dialect: "dialects['gdb']['bp'] = 'b *'"
    Dialect->>Dialect: "format: 'b *' + '0x401000'"
    
    Dialect->>Plugin: "Return: 'b *0x401000'"
    Plugin->>Debugger: "Send translated command"
    Debugger->>Debugger: "Execute: b *0x401000"
    Debugger->>Plugin: "Confirm breakpoint set"
```

**Command Translation Sequence**
The translation process involves identifying the abstract command type, selecting the appropriate dialect, and formatting the final debugger-specific command string.

### Special Cases and Extensions

Some debuggers require additional command formatting or post-processing for specific operations:

- **x64dbg one-shot operations**: Commands can include a `oneshot_post` suffix (`,ss`) for single-step execution after breakpoint hit
- **Hardware breakpoint limitations**: LLDB and OllyDbg2 have limited hardware breakpoint support indicated by `xxx` placeholders
- **Address formatting**: Unix debuggers require asterisk prefixes (`*`) for memory addresses in breakpoint commands

Sources: [ext_ida/retsync/rsconfig.py:140](), [ext_ghidra/src/main/java/retsync/DebuggerDialects.java:93]()

## Implementation Details 

The dialect system is implemented consistently across different disassembler plugins using language-appropriate data structures while maintaining identical command mappings.

### Python Implementation

The Python implementation in the IDA Pro plugin uses a nested dictionary structure defined in the `rsconfig.py` configuration module:

```mermaid
graph TB
    subgraph "Python Dialect Structure"
        DBG_DIALECTS["DBG_DIALECTS<br/>(dict)"]
        DebuggerKey["debugger_name<br/>(str key)"]
        CommandDict["command_mapping<br/>(dict value)"]
        CommandKey["command_type<br/>(str key)"]
        CommandValue["command_syntax<br/>(str value)"]
    end
    
    DBG_DIALECTS --> DebuggerKey
    DebuggerKey --> CommandDict
    CommandDict --> CommandKey
    CommandDict --> CommandValue
    
    subgraph "Example Lookup"
        ExampleAccess["DBG_DIALECTS['gdb']['bp']<br/>returns 'b *'"]
    end
    
    CommandValue --> ExampleAccess
```

**Python Dialect Data Structure**
The Python implementation uses a two-level dictionary where debugger names map to command dictionaries containing type-to-syntax mappings.

### Java Implementation

The Java implementation in the Ghidra plugin uses static `HashMap` objects with identical command mappings:

```mermaid
graph TB
    subgraph "Java Dialect Structure"
        DIALECTS["DIALECTS<br/>(HashMap<String, HashMap>)"]
        DebuggerMap["GDB_DIALECT<br/>WINDBG_DIALECT<br/>etc. (HashMap<String, String>)"]
        EntryPairs["Map.ofEntries()<br/>entry(key, value) pairs"]
    end
    
    subgraph "Platform Classification"
        WindowsBased["WINDOWS_BASED_DBG<br/>List<String>"]
        DebuggerList["['windbg', 'ollydbg2', 'x64_dbg']"]
    end
    
    DIALECTS --> DebuggerMap
    DebuggerMap --> EntryPairs
    WindowsBased --> DebuggerList
```

**Java Dialect Implementation**
The Java version uses type-safe HashMap collections with static initialization and includes platform classification for Windows-based debuggers.

### Cross-Language Consistency

Both implementations maintain identical command mappings to ensure consistent behavior across different disassembler platforms:

| Language | File Location | Key Data Structure | Access Pattern |
|----------|---------------|-------------------|----------------|
| **Python** | `ext_ida/retsync/rsconfig.py` | `DBG_DIALECTS` dict | `DBG_DIALECTS[debugger][command]` |
| **Java** | `ext_ghidra/...DebuggerDialects.java` | `DIALECTS` HashMap | `DIALECTS.get(debugger).get(command)` |

Sources: [ext_ida/retsync/rsconfig.py:92-141](), [ext_ghidra/src/main/java/retsync/DebuggerDialects.java:96-103]()

---

# Page: Network Communication Protocol

# Network Communication Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ext_ghidra/src/main/java/retsync/ClientHandler.java](ext_ghidra/src/main/java/retsync/ClientHandler.java)
- [ext_ida/retsync/broker.py](ext_ida/retsync/broker.py)
- [ext_ida/retsync/dispatcher.py](ext_ida/retsync/dispatcher.py)

</details>



This document describes the JSON-based TCP communication protocol used by ret-sync to synchronize debuggers and disassemblers in real-time. The protocol enables bidirectional message exchange between debugging tools and static analysis tools through a centralized dispatcher architecture.

For information about debugger command translation, see [Debugger Command Dialects](#5.2). For details on address translation and ASLR handling, see [Address Translation and ASLR Handling](#2.3).

## Protocol Overview

The ret-sync network protocol operates over TCP sockets using a hub-and-spoke architecture. The `DispatcherSrv` acts as the central hub, while `BrokerSrv` instances serve as intermediaries between the dispatcher and individual disassembler instances.

**Network Architecture**
```mermaid
graph TB
    subgraph "Debugger Clients"
        GDB["GDB Plugin"]
        WinDbg["WinDbg Extension"] 
        x64dbg["x64dbg Plugin"]
        LLDB["LLDB Plugin"]
    end
    
    subgraph "Communication Hub"
        Dispatcher["DispatcherSrv<br/>:9100 (default)"]
    end
    
    subgraph "Disassembler Side"
        Broker1["BrokerSrv<br/>:random_port_1"]
        Broker2["BrokerSrv<br/>:random_port_2"]
        IDA1["IDA Instance 1"]
        IDA2["IDA Instance 2"]
    end
    
    GDB -->|"TCP Connection"| Dispatcher
    WinDbg -->|"TCP Connection"| Dispatcher
    x64dbg -->|"TCP Connection"| Dispatcher  
    LLDB -->|"TCP Connection"| Dispatcher
    
    Dispatcher <-->|"TCP Connection"| Broker1
    Dispatcher <-->|"TCP Connection"| Broker2
    
    Broker1 <-->|"Subprocess Communication"| IDA1
    Broker2 <-->|"Subprocess Communication"| IDA2
```

Sources: [ext_ida/retsync/dispatcher.py:70-97](), [ext_ida/retsync/broker.py:62-264]()

## Message Format and Types

All messages follow a tagged JSON format with two primary message types: `[notice]` for control messages and `[sync]` for synchronization data.

### Message Structure

**Control Messages (`[notice]`)**
```
[notice]{"type":"<message_type>","<key>":"<value>",...}
```

**Synchronization Messages (`[sync]`)**  
```
[sync]{"type":"<sync_type>","<key>":"<value>",...}
```

**Message Type Categories**
```mermaid
graph TD
    Messages["Protocol Messages"]
    
    Messages --> Notice["[notice] Messages<br/>Control & Coordination"]
    Messages --> Sync["[sync] Messages<br/>Data Synchronization"]
    
    Notice --> NewClient["new_client<br/>Client Registration"]
    Notice --> NewDbg["new_dbg<br/>Debugger Connection"]
    Notice --> Module["module<br/>Module Context Switch"]
    Notice --> Kill["kill<br/>Shutdown Command"]
    
    Sync --> Loc["loc<br/>Location Update"]
    Sync --> Bp["bp<br/>Breakpoint Command"]  
    Sync --> Cmt["cmt<br/>Comment Sync"]
    Sync --> Bc["bc<br/>Breakpoint Clear"]
```

Sources: [ext_ida/retsync/dispatcher.py:191-212](), [ext_ida/retsync/broker.py:184-203]()

### Key Message Types

| Message Type | Category | Purpose | Example |
|--------------|----------|---------|---------|
| `new_client` | `[notice]` | Register new disassembler client | `{"type":"new_client","port":12345,"idb":"target.exe"}` |
| `new_dbg` | `[notice]` | Register new debugger client | `{"type":"new_dbg","dialect":"gdb","msg":"gdb connected"}` |
| `module` | `[notice]` | Module context change | `{"type":"module","path":"/bin/target"}` |
| `loc` | `[sync]` | Location synchronization | `{"type":"loc","base":"0x400000","offset":"0x1234"}` |
| `bp` | `[sync]` | Breakpoint operation | `{"type":"bp","addr":"0x401234"}` |

Sources: [ext_ida/retsync/dispatcher.py:85-96](), [ext_ida/retsync/broker.py:258-263]()

## Connection Management

### Client Registration Process

**Client Connection Sequence**
```mermaid
sequenceDiagram
    participant B as "BrokerSrv"
    participant D as "DispatcherSrv" 
    participant IDA as "IDA Plugin"
    
    Note over B,IDA: Broker Startup
    B->>B: "bind() random port"
    B->>D: "TCP connect :9100"
    B->>D: "[notice]{\"type\":\"new_client\",\"port\":12345,\"idb\":\"target.exe\"}"
    
    Note over B,IDA: Dispatcher Response
    D->>B: "TCP connect :12345"
    D->>B: "[notice]{\"type\":\"dispatcher\",\"subtype\":\"beacon\"}"
    B->>IDA: "announce connection established"
    
    Note over B,IDA: Debugger Connection
    Note right of D: Debugger connects
    D->>B: "[sync]{\"type\":\"dialect\",\"dialect\":\"gdb\"}"
    B->>IDA: "forward dialect info"
```

Sources: [ext_ida/retsync/broker.py:109-133](), [ext_ida/retsync/dispatcher.py:273-307]()

### Socket Management

The `Client` class handles buffered communication and message parsing:

```python
# From broker.py and dispatcher.py
class Client():
    def __init__(self, s):
        self.sock = s
        self.buffer = ''
    
    def feed(self, data):
        # Line-based message parsing
        if self.buffer.endswith("\n"):
            batch = [req.strip() for req in self.buffer.split('\n') if req != '']
```

Sources: [ext_ida/retsync/broker.py:46-59](), [ext_ida/retsync/dispatcher.py:44-67]()

## Message Routing and Dispatch

### Request Handler Architecture

**Dispatcher Request Routing**
```mermaid
graph TD
    DispatcherSrv["DispatcherSrv"]
    
    DispatcherSrv --> ParseExec["parse_exec()"]
    ParseExec --> CheckTag{"Message Tag?"}
    
    CheckTag -->|"[notice]"| NoticeHandler["Notice Handler"]
    CheckTag -->|"[sync]"| SyncHandler["Forward to IDB"]
    
    NoticeHandler --> ReqHandlers["req_handlers Dict"]
    ReqHandlers --> NewClient["req_new_client()"]
    ReqHandlers --> NewDbg["req_new_dbg()"] 
    ReqHandlers --> Module["req_module()"]
    ReqHandlers --> Kill["req_kill()"]
    
    SyncHandler --> Forward["forward()"]
    Forward --> CurrentIdb["current_idb.client_sock"]
```

Sources: [ext_ida/retsync/dispatcher.py:189-212](), [ext_ida/retsync/dispatcher.py:85-96]()

### Auto-Switching Logic

The dispatcher implements automatic IDB switching based on module names:

```python
# From dispatcher.py:413-436
def req_module(self, s, hash):
    modpath = hash['path']
    self.current_module = modname = altpath.basename(modpath)
    matching = [idbc for idbc in self.idb_clients if (idbc.name.lower() == modname.lower())]
    
    if len(matching) == 1:
        self.switch_idb(matching[0])  # Auto-switch to matching IDB
```

Sources: [ext_ida/retsync/dispatcher.py:413-436](), [ext_ida/retsync/dispatcher.py:258-271]()

## Protocol Implementation Details

### JSON Message Parsing

Both `BrokerSrv` and `DispatcherSrv` implement similar JSON parsing logic:

**Message Normalization Process**
```mermaid
graph LR
    RawMessage["Raw TCP Data"]
    RawMessage --> StripTag["Strip Message Tag<br/>[notice] or [sync]"]
    StripTag --> Normalize["normalize()<br/>Escape backslashes"]
    Normalize --> JsonParse["json.loads()"]
    JsonParse --> Handler["Route to Handler"]
    
    JsonParse -->|"ValueError"| ErrorLog["Log Parse Error"]
```

Sources: [ext_ida/retsync/dispatcher.py:214-218](), [ext_ida/retsync/broker.py:205-209]()

### Command Translation

The Ghidra `ClientHandler` demonstrates dialect-aware command translation:

```java
// From ClientHandler.java:87-112
public void sendCmd(String cmd, String args, boolean oneshot) {
    if (dialect.containsKey(cmd)) {
        cmd_op = dialect.get(cmd);
        if (!args.isEmpty())
            cmd_op = String.format("%s %s", cmd_op, args);
        out.println(cmd_op);
    }
}
```

Sources: [ext_ghidra/src/main/java/retsync/ClientHandler.java:87-112]()

## Error Handling and Connection Recovery

### Socket Error Management

The protocol includes robust error handling for connection failures:

**Error Recovery Flow**
```mermaid
graph TD
    SocketError["Socket Error Detected"]
    SocketError --> ClientType{"Client Type?"}
    
    ClientType -->|"Debugger"| DbgError["Broadcast 'debugger closed'<br/>Call dbg_quit()"]
    ClientType -->|"IDB Client"| IdbError["Call client_quit()<br/>Remove from client list"]
    
    DbgError --> CleanState["Clean debugger state<br/>current_dbg = None"]
    IdbError --> CheckClients{"Any clients left?"}
    
    CheckClients -->|"No"| Shutdown["sys.exit()"]
    CheckClients -->|"Yes"| Continue["Continue operation"]
```

Sources: [ext_ida/retsync/dispatcher.py:177-184](), [ext_ida/retsync/dispatcher.py:369-375]()

### Broker Error Reporting

The `BrokerSrv.err_log()` method provides centralized error handling:

```python
# From broker.py:239-248
def err_log(self, msg):
    rs_log.exception(msg, exc_info=True)
    try:
        self.announcement(msg)           # Inform IDB
        self.notice_dispatcher('kill')   # Inform dispatcher
    except Exception as e:
        pass
    finally:
        sys.exit()
```

Sources: [ext_ida/retsync/broker.py:239-248]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ext_ida/retsync/rsconfig.py](ext_ida/retsync/rsconfig.py)

</details>



This document provides comprehensive installation and setup instructions for all ret-sync components across supported platforms. It covers the installation of debugger plugins, disassembler plugins, configuration management, and verification procedures.

For information about using ret-sync after installation, see [User Guide](#7). For details about the communication protocols and internal architecture, see [System Architecture](#2).

## Prerequisites and Architecture Overview

ret-sync requires specific prerequisites depending on the components being installed. The system follows a modular architecture where debugger plugins communicate through a central dispatcher to disassembler plugins.

### Core Requirements

| Component Type | Python Requirement | Additional Dependencies |
|---|---|---|
| IDA Pro Plugin | Python 2.7+ or Python 3.x | IDA Pro 7.x+ |
| GDB Plugin | Python 2.7+ or Python 3.x | GNU GDB |
| Ghidra Plugin | Java | Gradle (for building) |
| Binary Ninja Plugin | Python 3.x only | Binary Ninja 2.2+ |
| WinDbg Extension | None (native C++) | Visual Studio 2017+ (for building) |

### Installation Architecture

```mermaid
graph TB
    subgraph "Installation Process"
        Prerequisites["Prerequisites Check<br/>Python/Java/Build Tools"]
        ConfigFile[".sync Configuration File<br/>rsconfig.py constants"]
        
        subgraph "Debugger Plugins"
            GDB_Install["ext_gdb/sync.py<br/>Copy to GDB directory"]
            WinDbg_Build["ext_windbg/sync.dll<br/>Build or download binary"]
            x64dbg_Build["ext_x64dbg/x64dbg_sync<br/>Build or download binary"]
            LLDB_Install["ext_lldb/sync.py<br/>Load via command script"]
            Olly_Build["ext_olly1, ext_olly2<br/>Build or download binary"]
        end
        
        subgraph "Disassembler Plugins"
            IDA_Install["ext_ida/SyncPlugin.py<br/>retsync/ folder to plugins"]
            Ghidra_Install["ext_ghidra/dist/*.zip<br/>Install via Extensions"]
            BN_Install["ext_bn/retsync/<br/>Copy to plugins folder"]
        end
        
        subgraph "Core Components"
            Broker["retsync/broker.py<br/>Spawned by disassembler"]
            Dispatcher["retsync/dispatcher.py<br/>Central communication hub"]
            RSConfig["retsync/rsconfig.py<br/>Configuration management"]
        end
    end
    
    Prerequisites --> ConfigFile
    ConfigFile --> GDB_Install
    ConfigFile --> WinDbg_Build
    ConfigFile --> x64dbg_Build
    ConfigFile --> LLDB_Install
    ConfigFile --> Olly_Build
    ConfigFile --> IDA_Install
    ConfigFile --> Ghidra_Install
    ConfigFile --> BN_Install
    
    IDA_Install --> Broker
    Ghidra_Install --> Broker
    BN_Install --> Broker
    Broker --> Dispatcher
    RSConfig --> Broker
    RSConfig --> Dispatcher
```

Sources: [README.md:96-1126](), [ext_ida/retsync/rsconfig.py:1-274]()

## Configuration System

ret-sync uses a hierarchical configuration system based on `.sync` files that can be placed globally or locally per project.

### Configuration File Locations and Priority

```mermaid
graph TD
    subgraph "Configuration Priority (Highest to Lowest)"
        LocalIDA["Project-specific .sync<br/>IDB directory"]
        LocalGhidra["Project-specific .sync<br/>Ghidra project.rep directory"]
        GlobalHome["Global .sync<br/>User home directory"]
        DefaultConfig["Default Values<br/>rsconfig.py constants"]
    end
    
    subgraph "Configuration Sections"
        Interface["[INTERFACE]<br/>host, port settings"]
        Aliases["[ALIASES]<br/>module name mapping"]
        General["[GENERAL]<br/>logging, addressing options"]
        Init["[INIT]<br/>embedded device context"]
    end
    
    subgraph "Core Configuration Constants"
        HostDefault["HOST = '127.0.0.1'<br/>rsconfig.py:47"]
        PortDefault["PORT = 9100<br/>rsconfig.py:48"]
        LogLevel["LOG_LEVEL = logging.INFO<br/>rsconfig.py:80"]
        DialectDict["DBG_DIALECTS dict<br/>rsconfig.py:92-141"]
    end
    
    LocalIDA --> Interface
    LocalGhidra --> Interface
    GlobalHome --> Interface
    DefaultConfig --> Interface
    
    Interface --> HostDefault
    Aliases --> HostDefault
    General --> LogLevel
    Init --> DialectDict
```

### Configuration File Structure

The configuration file follows INI format with specific sections:

```ini
[INTERFACE]
host=192.168.1.100
port=9234

[ALIASES]
ntoskrnl_vuln.exe=ntkrnlmp.exe
target_renamed.exe=original.exe

[GENERAL]
use_tmp_logging_file=false
use_raw_addr=true

[INIT]
context = {
    "pid": 200,
    "mappings": [ [0x400000, 0x7A81158, 0x7681158, "firmware.bin"] ]
}
```

Sources: [README.md:115-247](), [ext_ida/retsync/rsconfig.py:247-274]()

## Component Installation

### Disassembler Plugin Installation

#### IDA Pro Plugin Installation

The IDA Pro plugin consists of the main plugin file and supporting modules that must be copied to IDA's plugins directory.

**Installation Steps:**

1. **Locate IDA plugins directory:**
   - Windows: `C:\Program Files\IDA Pro 7.x\plugins` or `%APPDATA%\Hex-Rays\IDA Pro\plugins`
   - Linux/macOS: `~/.idapro/plugins`

2. **Copy plugin files:**
   - Copy `SyncPlugin.py` from `ext_ida/` to plugins directory
   - Copy entire `retsync/` folder from `ext_ida/` to plugins directory

3. **Verify Python interpreter detection:**
   The plugin automatically detects Python interpreters using the search logic in `get_python_interpreter()`.

| Platform | Search Locations |
|---|---|
| Windows | `PY_WIN_DEFAULTS`, `PY_WIN_LOCAL_DEFAULTS` paths |
| Linux/macOS | `/usr/bin/python` |

**Plugin Activation:**
- In IDA: `Alt-Shift-S` or `Edit` → `Plugins` → `ret-sync`
- Expected output: `[sync] plugin loaded`, `[sync] broker started`

Sources: [README.md:248-301](), [ext_ida/retsync/rsconfig.py:201-246]()

#### Ghidra Plugin Installation

Ghidra plugin installation requires either using pre-built archives or building from source.

**Pre-built Installation:**
1. Open Ghidra Project Manager
2. Navigate to `File` → `Install Extensions...`
3. Click `+` and select `ext_ghidra/dist/ghidra_*_retsync.zip`
4. Restart Ghidra
5. In CodeBrowser, configure plugin when prompted
6. Enable `RetSyncPlugin` in configuration

**Build from Source:**
```bash
cd ext_ghidra
gradle -PGHIDRA_INSTALL_DIR=$GHIDRA_DIR
```

**Plugin Activation:**
- Enable: `Alt-S`
- Disable: `Alt-Shift-S`
- Restart: `Alt-R`

Sources: [README.md:302-348]()

#### Binary Ninja Plugin Installation

Binary Ninja requires manual plugin installation as it's not yet available through the Plugin Manager.

**Installation Steps:**
1. Copy contents of `ext_bn/` folder to Binary Ninja plugins directory:
   - Windows: `%APPDATA%\Binary Ninja\plugins`
   - Linux/macOS: Binary Ninja plugins folder
2. Restart Binary Ninja
3. Verify installation: `[sync] commands added` in console

**Requirements:**
- Binary Ninja 2.2+
- Python 3 (Python 2 not supported)

Sources: [README.md:349-376]()

### Debugger Plugin Installation

#### WinDbg Extension Installation

WinDbg extension can be installed using pre-built binaries or compiled from source.

**Build Process:**
1. Use Visual Studio 2017 solution in `ext_windbg/`
2. Build target: `x64\release\sync.dll`

**Installation Locations:**

| WinDbg Version | Installation Path |
|---|---|
| WinDbg Classic | `C:\Program Files (x86)\Windows Kits\10\Debuggers\x64\winext\sync.dll` |
| WinDbg Preview | `C:\Users\user\AppData\Local\Microsoft\WindowsApps\sync.dll` |

**Loading Extension:**
```
0:000> .load sync
[sync.dll] DebugExtensionInitialize, ExtensionApis loaded
0:000> !sync
[sync] sync success, sock 0x5a8
```

Sources: [README.md:377-473]()

#### GDB Plugin Installation

GDB plugin installation involves copying the Python script and loading it in GDB.

**Installation Steps:**
1. Copy `ext_gdb/sync.py` to desired directory
2. Load in GDB session:
```
gdb> source sync.py
[sync] configuration file loaded 192.168.52.1:9100
[sync] commands added
```

**Auto-load Configuration:**
Add to `~/.gdbinit` for automatic loading:
```
source /path/to/sync.py
```

Sources: [README.md:474-483]()

#### x64dbg Plugin Installation

x64dbg plugin requires building or using pre-built binaries with specific naming conventions.

**Build Requirements:**
- Visual Studio solution in `ext_x64dbg/`
- x64dbg plugin SDK (copy to `ext_x64dbg/x64dbg_sync/pluginsdk/`)

**Installation:**
1. Build plugin: `x64dbg_sync.dp32` (32-bit) or `x64dbg_sync.dp64` (64-bit)
2. Copy to x64dbg plugins directory
3. Load with `!sync` command

Sources: [README.md:509-518]()

### Binary Release System

ret-sync provides pre-built binaries through Azure DevOps pipeline for Windows-based debugger extensions.

**Available Pre-built Components:**
- WinDbg extension (`sync.dll`)
- OllyDbg plugins
- x64dbg plugins
- Ghidra plugin archive

**Access Method:**
1. Navigate to Azure DevOps pipeline
2. Select latest successful build
3. Download from "Related" section artifacts

Sources: [README.md:102-113]()

## Installation Verification

### Verification Procedures

#### IDA Pro Plugin Verification

```mermaid
graph LR
    Start["Start IDA Pro"] --> LoadIDB["Open IDB file"]
    LoadIDB --> RunPlugin["Alt-Shift-S or Plugins menu"]
    RunPlugin --> CheckOutput["Check output window"]
    CheckOutput --> Success["[sync] plugin loaded<br/>[sync] broker started<br/>[sync] << broker << connected"]
    CheckOutput --> Failure["Error messages"]
    Failure --> Troubleshoot["Check rsconfig.py<br/>LOG_LEVEL = logging.DEBUG<br/>LOG_TO_FILE_ENABLE = True"]
    Success --> Ready["Ready for debugger connection"]
```

#### Debugger Plugin Verification

| Debugger | Load Command | Success Indicator |
|---|---|---|
| GDB | `source sync.py` | `[sync] commands added` |
| WinDbg | `.load sync` then `!sync` | `[sync] sync success, sock 0x...` |
| x64dbg | `!sync` | Connection established message |
| LLDB | `command script import sync` | No error messages |

### Connection Testing

**End-to-End Test Procedure:**
1. Start disassembler plugin (IDA/Ghidra/Binary Ninja)
2. Verify broker and dispatcher are running
3. Connect debugger plugin
4. Check for connection confirmation in both tools
5. Test basic synchronization (step in debugger, verify disassembler updates)

Sources: [README.md:267-285](), [README.md:415-436]()

## Troubleshooting Common Issues

### Configuration Issues

**Python Interpreter Not Found (IDA):**
- Error: `plugin initialization failed: Python interpreter not found`
- Solution: Verify Python installation in paths defined in `rsconfig.py` or modify `PYTHON_PATHS`
- Check: UWP Python installations are explicitly filtered out

**Extension Load Failures (WinDbg):**
- Error: `Win32 error 0n2 "The system cannot find the file specified"`
- Solution: Verify `sync.dll` is in correct WinDbg extension path
- Error: `Win32 error 0n193 "%1 is not a valid Win32 application"`
- Solution: Verify architecture match (x86 vs x64), rename x86 version to `sync32.dll`

### Network Connection Issues

**Port Conflicts:**
- Default port 9100 may conflict with Logitech Updater
- Solution: Use `.sync` configuration file to specify different port:
```ini
[INTERFACE]
host=127.0.0.1
port=9234
```

**Remote Debugging Setup:**
- Configure matching host/port in `.sync` files on both machines
- Ensure firewall allows connections on specified port
- Use real IP addresses, not `0.0.0.0`

### Debugging Configuration

**Enable Debug Logging (IDA):**
Modify `rsconfig.py`:
```python
LOG_LEVEL = logging.DEBUG
LOG_TO_FILE_ENABLE = True
```

Log files are created in `%TMP%` directory with pattern `retsync.%s.err`

Sources: [README.md:286-301](), [README.md:444-473](), [README.md:1089-1099](), [ext_ida/retsync/rsconfig.py:75-90]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ext_gdb/sync.py](ext_gdb/sync.py)
- [ext_ida/SyncPlugin.py](ext_ida/SyncPlugin.py)

</details>



This guide provides practical instructions for using ret-sync to synchronize debugging sessions with disassemblers. It covers common workflows, command reference, and troubleshooting for all supported debuggers and disassemblers.

For installation instructions, see [Installation and Setup](#6). For system architecture details, see [System Architecture](#2). For extending ret-sync functionality, see [Development and Extension](#8).

## Quick Start Workflow

The typical ret-sync workflow involves three main steps: starting the disassembler plugin, connecting the debugger, and using synchronized commands during analysis.

```mermaid
sequenceDiagram
    participant U as "User"
    participant IDA as "IDA Pro Plugin<br/>(SyncPlugin.py)"
    participant Broker as "Broker Process<br/>(broker.py)"
    participant Disp as "Dispatcher<br/>(dispatcher.py)"
    participant GDB as "GDB Plugin<br/>(sync.py)"

    U->>IDA: "Alt-Shift-S (Start plugin)"
    IDA->>Broker: "spawn broker process"
    Broker->>Disp: "connect to dispatcher"
    Note over IDA,Disp: "Synchronization infrastructure ready"
    
    U->>GDB: "source sync.py"
    U->>GDB: "sync [host]"
    GDB->>Disp: "[notice] new_dbg connection"
    Disp->>Broker: "route debugger connection"
    Broker->>IDA: "enable sync session"
    
    Note over U,GDB: "Active synchronization session"
    U->>GDB: "continue execution"
    GDB->>Disp: "[sync] location update"
    Disp->>Broker: "route location"
    Broker->>IDA: "update cursor position"
```

**Basic Startup Sequence:**

1. **Start Disassembler Plugin**: Launch your disassembler (IDA Pro/Ghidra/Binary Ninja) and enable the ret-sync plugin
2. **Connect Debugger**: Load the ret-sync extension in your debugger and execute the sync command
3. **Begin Analysis**: The tools will automatically synchronize as you step through code

Sources: [README.md:519-1037](), [ext_ida/SyncPlugin.py:1246-1256](), [ext_gdb/sync.py:519-541]()

## Common Workflows

### Dynamic Analysis with Static Context

This workflow demonstrates using a debugger to drive execution while leveraging the disassembler's static analysis capabilities.

```mermaid
flowchart TD
    A["Load binary in IDA<br/>(SyncPlugin.py)"] --> B["Start ret-sync plugin<br/>(Alt-Shift-S)"]
    B --> C["Attach debugger to process<br/>(GDB/WinDbg/x64dbg)"]
    C --> D["Execute sync command<br/>(sync/!sync)"]
    D --> E["Set breakpoints from IDA<br/>(F2 hotkey)"]
    E --> F["Continue execution<br/>(go/g/c)"]
    F --> G["Hit breakpoint<br/>(auto-sync location)"]
    G --> H["Examine context in debugger<br/>(registers, memory)"]
    H --> I["Add analysis in IDA<br/>(comments, labels)"]
    I --> J{"More analysis<br/>needed?"}
    J -->|Yes| E
    J -->|No| K["Save analysis<br/>(IDB/GPR file)"]
```

**Key Commands for This Workflow:**
- `F2` in disassembler: Set breakpoint at cursor
- `cmd <debugger_command>`: Execute debugger command and add output as comment
- `cmt <text>`: Add comment at current location
- `lbl <name>`: Add label at current location

Sources: [README.md:574-617](), [ext_ida/SyncPlugin.py:634-673]()

### Multi-Module Analysis

When analyzing complex programs with multiple modules, ret-sync can automatically switch between different analysis databases.

```mermaid
graph TD
    A["Process with multiple modules<br/>(main.exe, lib1.dll, lib2.dll)"] --> B["Load multiple IDBs<br/>(one per module)"]
    B --> C["Enable auto-switching<br/>(syncmodauto on)"]
    C --> D["Debugger execution<br/>crosses module boundaries"]
    D --> E["Dispatcher matches module<br/>(get_mod_by_addr)"]
    E --> F["Auto-switch to correct IDB<br/>(idb switching logic)"]
    F --> G["Continue analysis<br/>in appropriate context"]
    
    H["Manual IDB selection"] --> I["idblist command<br/>(list available IDBs)"]
    I --> J["idbn <n> command<br/>(select specific IDB)"]
    J --> G
```

**Multi-Module Commands:**
- `idblist`: List all connected IDB clients
- `idbn <n>`: Switch to the nth IDB client  
- `syncmodauto <on|off>`: Enable/disable automatic IDB switching
- `modlist`: List loaded modules (WinDbg/GDB)

Sources: [README.md:542-547](), [ext_gdb/sync.py:573-650]()

## Command Reference by Tool

### Universal Commands

These commands work across all supported debuggers with the same syntax (prefix varies by debugger):

| Command | GDB | WinDbg | x64dbg | Description |
|---------|-----|--------|--------|-------------|
| `sync` | `sync` | `!sync` | `!sync` | Start synchronization |
| `syncoff` | `syncoff` | `!syncoff` | `!syncoff` | Stop synchronization |
| `cmt <text>` | `cmt <text>` | `!cmt <text>` | `!cmt <text>` | Add comment at current location |
| `cmd <command>` | `cmd <command>` | `!cmd <command>` | N/A | Execute command and add output as comment |
| `bc <on\|off>` | `bc <on\|off>` | `!bc <on\|off>` | N/A | Enable/disable instruction coloring |

Sources: [README.md:521-572]()

### GDB-Specific Commands

GDB provides the most comprehensive command set through the `Sync` class and its command handlers.

```mermaid
classDiagram
    class Sync {
        +tunnel: Tunnel
        +base: int
        +offset: int
        +invoke(arg, from_tty)
        +locate()
        +mod_info(addr)
    }
    
    class WrappedCommand {
        +sync: Sync
        +offline: bool
        +invoke(arg, from_tty)
        +_invoke(arg, from_tty)*
    }
    
    class Bbt {
        +_invoke(arg, from_tty)
        -sync.symtable: dict
    }
    
    class Cc {
        +_invoke(arg, from_tty)
    }
    
    class Patch {
        +_invoke(arg, from_tty)
    }
    
    Sync --> WrappedCommand : creates
    WrappedCommand <|-- Bbt
    WrappedCommand <|-- Cc  
    WrappedCommand <|-- Patch
```

**GDB Advanced Commands:**
- `bbt`: Beautiful backtrace with IDA symbol resolution
- `patch <addr> <count> <size>`: Patch memory values to IDA
- `bx /i <symbol>`: Examine memory using IDA symbols
- `cc`: Continue to current cursor position in IDA
- `rln <address>`: Resolve address to symbol name

Sources: [ext_gdb/sync.py:819-1001]()

### IDA Pro Integration

The IDA plugin provides both UI elements and hotkey bindings for seamless integration.

```mermaid
graph LR
    A["SyncForm_t<br/>(UI Component)"] --> B["RequestHandler<br/>(Message Processing)"]
    B --> C["Broker Process<br/>(broker.py)"]
    
    D["Hotkey System<br/>(init_hotkeys)"] --> E["F2: bp_notice<br/>F3: bp_oneshot_notice<br/>F10: so_notice<br/>F11: si_notice"]
    E --> B
    
    F["Hex-Rays Integration<br/>(Syncrays)"] --> G["Decompiler Sync<br/>(cb_loc)"]
    G --> B
```

**IDA Hotkeys:**
- `F2`: Set breakpoint at cursor
- `F3`: Set one-shot breakpoint at cursor  
- `F10`: Single step in debugger
- `F11`: Single trace in debugger
- `Ctrl-F2`: Set hardware breakpoint
- `Alt-F2`: Translate address to debugger context
- `Ctrl-H`: Toggle Hex-Rays synchronization

Sources: [ext_ida/SyncPlugin.py:1007-1044](), [ext_ida/SyncPlugin.py:634-747]()

### Address Translation System

A critical feature for handling ASLR and module rebasing:

```mermaid
flowchart TD
    A["Debugger Address<br/>(runtime address)"] --> B["rebase_remote()<br/>(RequestHandler)"]
    B --> C["Calculate Offset<br/>(addr - base_remote + base_local)"]
    C --> D["IDA Address<br/>(static analysis address)"]
    
    E["IDA Address<br/>(cursor position)"] --> F["rebase_local()<br/>(RequestHandler)"]
    F --> G["Calculate Remote<br/>(addr - base_local + base_remote)"]
    G --> H["Debugger Address<br/>(for breakpoints)"]
    
    I["Module Detection<br/>(get_mod_by_addr)"] --> J["Base Address Update<br/>(base_remote)"]
    J --> B
    J --> F
```

**Address Translation Functions:**
- `rebase()`: Convert debugger address to IDA address
- `rebase_local()`: Convert to local (IDA) address space  
- `rebase_remote()`: Convert to remote (debugger) address space
- `translate <base> <addr> <mod>`: Manual address translation

Sources: [ext_ida/SyncPlugin.py:138-170](), [README.md:713-724]()

## Troubleshooting Common Issues

### Connection Problems

**Symptom**: Debugger reports "sync failed" or connection timeout

**Diagnosis Steps**:
1. Check if disassembler plugin is running: Look for "broker started" message
2. Verify network connectivity: Use `netstat` to check port 9100 is listening
3. Check firewall settings: Ensure port 9100 is accessible

**Configuration File Solution**:
```ini
[INTERFACE]
host=127.0.0.1
port=9234
```

Sources: [README.md:140-177]()

### Module Matching Issues  

**Symptom**: Synchronization works but wrong module is selected

**Diagnosis**: Use `idblist` command to see available modules and `modlist` to see debugger modules

**Solutions**:
- Use aliases in `.sync` configuration file:
```ini
[ALIASES]
target_renamed.exe=original_name.exe
```
- Manual IDB selection: `idbn <number>` or `idb <module_name>`

Sources: [README.md:179-196](), [ext_gdb/sync.py:573-680]()

### Symbol Resolution Problems

**Symptom**: Commands like `bbt` or `rln` return empty results

**Common Causes**:
1. IDA analysis not complete: Wait for auto-analysis to finish
2. Stripped binaries: Limited symbol information available  
3. Address space mismatch: Check base address alignment

**Debug Commands**:
- `modcheck`: Verify module/IDB matching using MD5 or PDB GUID
- `translate`: Manual address verification
- Enable debug logging in `rsconfig.py`

Sources: [README.md:481-508](), [ext_ida/SyncPlugin.py:286-301]()

### Performance Issues

**Symptom**: Slow synchronization or UI freezing

**Optimization Steps**:
1. Disable path coloring: `bc off`  
2. Reduce automatic synchronization: `syncmodauto off`
3. Use manual IDB switching instead of auto-switching
4. Check for breakpoint command flooding in WinDbg

**Configuration Tuning**:
```ini
[GENERAL]
use_tmp_logging_file=false
```

Sources: [README.md:181-210](), [README.md:1072-1078]()

This user guide provides the essential workflows and troubleshooting steps needed to effectively use ret-sync for reverse engineering tasks. The command reference serves as a quick lookup for the most commonly used functionality across all supported tools.

---

# Page: Development and Extension

# Development and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ext_ghidra/LICENCE](ext_ghidra/LICENCE)
- [ext_ghidra/src/main/java/retsync/ListenerBackground.java](ext_ghidra/src/main/java/retsync/ListenerBackground.java)
- [ext_ghidra/src/main/java/retsync/RequestHandler.java](ext_ghidra/src/main/java/retsync/RequestHandler.java)
- [ext_ida/retsync/broker.py](ext_ida/retsync/broker.py)
- [ext_ida/retsync/dispatcher.py](ext_ida/retsync/dispatcher.py)

</details>



This document provides comprehensive guidance for developers who want to extend ret-sync or contribute to its codebase. It covers the plugin architecture, communication protocols, and patterns for adding support for new debuggers and disassemblers.

For information about using ret-sync as an end user, see [User Guide](#7). For installation procedures, see [Installation and Setup](#6). For details about the communication protocol specification, see [Network Communication Protocol](#5.3).

## Plugin Architecture Overview

The ret-sync system follows a modular plugin architecture where each supported tool implements a standardized interface for message handling and communication. All plugins share common patterns for request processing, error handling, and protocol implementation.

### Core Communication Components

```mermaid
graph TB
    subgraph "Dispatcher Layer"
        DispatcherSrv["DispatcherSrv<br/>(dispatcher.py:70)"]
        req_handlers["req_handlers dict<br/>(dispatcher.py:85-97)"]
        Client["Client class<br/>(dispatcher.py:44)"]
    end
    
    subgraph "Broker Layer"
        BrokerSrv["BrokerSrv<br/>(broker.py:62)"]
        broker_handlers["req_handlers dict<br/>(broker.py:258-263)"]
        BrokerClient["Client class<br/>(broker.py:46)"]
    end
    
    subgraph "Plugin Request Processing"
        RequestHandler["RequestHandler<br/>(RequestHandler.java:43)"] 
        NoticeHandler["NoticeHandler<br/>(RequestHandler.java:120)"]
        SyncHandler["SyncHandler<br/>(RequestHandler.java:342)"]
    end
    
    DispatcherSrv --> req_handlers
    req_handlers --> Client
    BrokerSrv --> broker_handlers  
    broker_handlers --> BrokerClient
    RequestHandler --> NoticeHandler
    RequestHandler --> SyncHandler
```

**Plugin Communication Architecture**

The architecture implements a three-tier message processing system where each layer has specific responsibilities for routing, transformation, and handling of synchronization messages.

Sources: [ext_ida/retsync/dispatcher.py:70-97](), [ext_ida/retsync/broker.py:62](), [ext_ida/retsync/broker.py:258-263](), [ext_ghidra/src/main/java/retsync/RequestHandler.java:43]()

### Request Handler Pattern

All plugins implement a consistent request handler pattern that processes JSON messages through type-specific handlers. This pattern ensures uniform message processing across different programming languages and platforms.

```mermaid
graph LR
    RawMessage["Raw Network Message"] --> extract["RequestType.extract()<br/>(RequestHandler.java:54)"]
    extract --> normalize["RequestType.normalize()<br/>(RequestHandler.java:66)"]
    normalize --> parse["JSON Parse<br/>(RequestHandler.java:100)"]
    parse --> route{{"Message Type"}}
    route -->|"[notice]"| NoticeHandler["NoticeHandler.parse()<br/>(RequestHandler.java:136)"]
    route -->|"[sync]"| SyncHandler["SyncHandler.parse()<br/>(RequestHandler.java:353)"]
    route -->|"unknown"| error["Log Error<br/>(RequestHandler.java:94)"]
```

**Message Processing Pipeline**

This diagram shows the standardized message processing flow that all plugins must implement, from raw network data to typed request handlers.

Sources: [ext_ghidra/src/main/java/retsync/RequestHandler.java:54-118]()

## Adding New Debugger Support

To add support for a new debugger, you need to implement the debugger-side communication protocol and command translation layer. The debugger plugin communicates with the dispatcher using JSON messages over TCP sockets.

### Debugger Plugin Requirements

A debugger plugin must implement these core capabilities:

| Component | Function | Implementation Example |
|-----------|----------|----------------------|
| Connection Management | Establish TCP connection to dispatcher port | [ext_ida/retsync/broker.py:113-133]() |
| Command Interface | Register debugger-specific commands | Plugin-specific (varies by debugger API) |
| Event Handling | Respond to breakpoint/step events | Plugin-specific (varies by debugger API) |
| Message Protocol | Send/receive JSON messages | [ext_ida/retsync/dispatcher.py:199-218]() |
| Dialect Registration | Announce debugger type and capabilities | [ext_ghidra/src/main/java/retsync/RequestHandler.java:141-157]() |

### Debugger Integration Architecture

```mermaid
graph TB
    subgraph "New Debugger Plugin"
        DebuggerCore["Debugger Core API"]
        PluginInterface["Plugin Interface Layer"]
        CommandLayer["Command Translation<br/>(dialect-specific)"]
        NetworkClient["TCP Client<br/>(port 9100)"]
    end
    
    subgraph "ret-sync Infrastructure" 
        dispatcher["DispatcherSrv<br/>(dispatcher.py:70)"]
        req_new_dbg["req_new_dbg()<br/>(dispatcher.py:328)"]
        current_dialect["current_dialect<br/>(dispatcher.py:79)"]
    end
    
    DebuggerCore --> PluginInterface
    PluginInterface --> CommandLayer
    CommandLayer --> NetworkClient
    NetworkClient -->|"[notice] new_dbg"| dispatcher
    dispatcher --> req_new_dbg
    req_new_dbg --> current_dialect
```

**Debugger Plugin Integration Pattern**

This shows the required components for integrating a new debugger with the ret-sync infrastructure, highlighting the abstraction layers needed.

Sources: [ext_ida/retsync/dispatcher.py:328-351](), [ext_ida/retsync/dispatcher.py:79]()

### Required Message Types

Your debugger plugin must send these message types to the dispatcher:

1. **Connection Notice**: `[notice]{"type":"new_dbg","msg":"debugger_name","dialect":"debugger_dialect"}`
2. **Location Updates**: `[sync]{"type":"loc","base":base_address,"offset":offset_address}`
3. **Module Changes**: `[notice]{"type":"module","path":"module_path"}`
4. **Disconnection**: `[notice]{"type":"dbg_quit","msg":"disconnect_reason"}`

Sources: [ext_ida/retsync/dispatcher.py:328](), [ext_ghidra/src/main/java/retsync/RequestHandler.java:141](), [ext_ghidra/src/main/java/retsync/RequestHandler.java:178]()

## Adding New Disassembler Support

Disassembler plugins implement the broker-side communication pattern, handling incoming messages from the dispatcher and translating them into disassembler-specific actions.

### Disassembler Plugin Architecture

```mermaid
graph TB
    subgraph "New Disassembler Plugin"
        PluginMain["Main Plugin Class"]
        BrokerProcess["Broker Process<br/>(subprocess)"]
        RequestProcessor["Request Processor"]
        UIIntegration["UI Integration Layer"]
        AddressManager["Address Translation<br/>(ASLR handling)"]
    end
    
    subgraph "ret-sync Broker Pattern"
        BrokerSrv_impl["BrokerSrv<br/>(broker.py:62)"]
        parse_exec["parse_exec()<br/>(broker.py:184)"]
        req_handlers_impl["req_handlers<br/>(broker.py:258)"]
    end
    
    PluginMain --> BrokerProcess
    BrokerProcess --> BrokerSrv_impl
    BrokerSrv_impl --> parse_exec
    parse_exec --> req_handlers_impl
    req_handlers_impl --> RequestProcessor
    RequestProcessor --> UIIntegration
    RequestProcessor --> AddressManager
```

**Disassembler Plugin Components**

This diagram shows the standard components required for implementing a new disassembler plugin, following the established broker pattern.

Sources: [ext_ida/retsync/broker.py:62](), [ext_ida/retsync/broker.py:184-203](), [ext_ida/retsync/broker.py:258-263]()

### Core Implementation Requirements

| Requirement | Purpose | Reference Implementation |
|-------------|---------|-------------------------|
| Broker subprocess | Isolate network communication from UI thread | [ext_ida/retsync/broker.py:87-107]() |
| Address rebasing | Handle ASLR and module base differences | Plugin-specific implementation needed |
| Location jumping | Navigate to addresses in disassembler UI | Plugin-specific implementation needed |
| Comment integration | Add/remove comments from debugger | Plugin-specific implementation needed |
| Breakpoint handling | Set breakpoints from disassembler UI | Plugin-specific implementation needed |

### Message Handler Implementation

Your disassembler plugin needs to implement handlers for these sync message types:

```mermaid
graph LR
    SyncMessage["[sync] Message"] --> type_check{{"Message Type"}}
    type_check -->|"loc"| location_handler["Location Handler<br/>Navigate to address"]
    type_check -->|"cmt"| comment_handler["Comment Handler<br/>Add comment at address"] 
    type_check -->|"cmd"| command_handler["Command Handler<br/>Execute command output"]
    type_check -->|"rbase"| rebase_handler["Rebase Handler<br/>Update address mapping"]
    type_check -->|"lbl"| label_handler["Label Handler<br/>Add label at address"]
    
    location_handler --> ui_update["Update Disassembler UI"]
    comment_handler --> ui_update
    command_handler --> ui_update
    rebase_handler --> addr_mgmt["Address Management"]
    label_handler --> ui_update
```

**Sync Message Processing Flow**

This shows the required message types and corresponding handler implementations needed for a complete disassembler plugin.

Sources: [ext_ghidra/src/main/java/retsync/RequestHandler.java:360-454]()

## Protocol Implementation Details

### JSON Message Structure

All ret-sync communication uses JSON messages with specific formatting requirements:

- **Message Tags**: `[notice]` for control messages, `[sync]` for synchronization data
- **Message Format**: Tag followed immediately by JSON object, terminated with newline
- **Encoding**: UTF-8 with proper escaping for special characters

### Message Normalization

The `normalize()` function is critical for proper message processing:

```python
def normalize(self, req, taglen):
    req = req[taglen:]
    req = req.replace("\\", "\\\\")  
    req = req.replace("\n", "")
    return req
```

Sources: [ext_ida/retsync/dispatcher.py:214-218](), [ext_ida/retsync/broker.py:205-209]()

### Error Handling Pattern

All plugins should implement consistent error handling using the context manager pattern:

```python
@contextmanager
def error_reporting(stage, info=None):
    try:
        yield
    except Exception as e:
        server.err_log(' error - '.join(filter(None, (stage, info))))
```

Sources: [ext_ida/retsync/broker.py:266-272](), [ext_ida/retsync/dispatcher.py:474-479]()

## Testing and Debugging

### Development Environment Setup

1. Set the `PYTHON_PATH` environment variable for broker subprocess execution
2. Enable debug logging using the `rsconfig` logging facility  
3. Use the configuration system for development-specific settings
4. Test with multiple debugger/disassembler combinations

### Debugging Tools

- **Message Tracing**: Monitor JSON message flow using network capture tools
- **Broker Logging**: Use the logging facility in [ext_ida/retsync/broker.py:276]()
- **Dispatcher Announcements**: Monitor dispatcher messages via the `announcement()` method
- **Client Connection Testing**: Verify TCP connection establishment and maintenance

### Testing Patterns

Create test scenarios that cover:
- Plugin initialization and connection establishment  
- Message parsing and handler dispatch
- Address translation accuracy
- Multi-client synchronization
- Error recovery and cleanup

Sources: [ext_ida/retsync/broker.py:276](), [ext_ida/retsync/dispatcher.py:221-231](), [ext_ghidra/src/main/java/retsync/ListenerBackground.java:31-91]()