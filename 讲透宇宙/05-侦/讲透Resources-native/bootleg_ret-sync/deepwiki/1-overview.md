<!-- source: DeepWiki mcp.deepwiki.com · repo bootleg/ret-sync · page 1 Overview · fetched 2026-11-16 -->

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

