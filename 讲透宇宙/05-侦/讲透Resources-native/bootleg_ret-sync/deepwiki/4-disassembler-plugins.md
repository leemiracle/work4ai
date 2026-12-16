<!-- source: DeepWiki mcp.deepwiki.com · repo bootleg/ret-sync · page 4 Disassembler Plugins · fetched 2026-11-16 -->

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

