<!-- source: DeepWiki mcp.deepwiki.com · repo bootleg/ret-sync · page 7 User Guide · fetched 2026-11-16 -->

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

