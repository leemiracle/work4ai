<!-- source: DeepWiki mcp.deepwiki.com · repo bootleg/ret-sync · page 3 Debugger Plugins · fetched 2026-11-16 -->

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

