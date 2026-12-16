<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/rizin · page 4 Debug Subsystem · fetched 2026-11-16 -->

# Debug Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librz/bin/format/dmp/dmp64.c](librz/bin/format/dmp/dmp64.c)
- [librz/bin/format/dmp/dmp64.h](librz/bin/format/dmp/dmp64.h)
- [librz/bin/format/dmp/dmp_specs.h](librz/bin/format/dmp/dmp_specs.h)
- [librz/bin/format/mdmp/mdmp_windefs.h](librz/bin/format/mdmp/mdmp_windefs.h)
- [librz/bin/p/bin_dmp64.c](librz/bin/p/bin_dmp64.c)
- [librz/bp/bp.c](librz/bp/bp.c)
- [librz/bp/bp_plugin.c](librz/bp/bp_plugin.c)
- [librz/bp/bp_traptrace.c](librz/bp/bp_traptrace.c)
- [librz/bp/bp_watch.c](librz/bp/bp_watch.c)
- [librz/bp/serialize_bp.c](librz/bp/serialize_bp.c)
- [librz/core/cdebug.c](librz/core/cdebug.c)
- [librz/core/cmd/cmd_debug.c](librz/core/cmd/cmd_debug.c)
- [librz/core/cmd_descs/cmd_debug.yaml](librz/core/cmd_descs/cmd_debug.yaml)
- [librz/debug/debug.c](librz/debug/debug.c)
- [librz/debug/dreg.c](librz/debug/dreg.c)
- [librz/debug/p/common_winkd.c](librz/debug/p/common_winkd.c)
- [librz/debug/p/common_winkd.h](librz/debug/p/common_winkd.h)
- [librz/debug/p/debug_dmp.c](librz/debug/p/debug_dmp.c)
- [librz/debug/p/debug_winkd.c](librz/debug/p/debug_winkd.c)
- [librz/debug/p/native/bt/windows-x64.c](librz/debug/p/native/bt/windows-x64.c)
- [librz/debug/p/native/reg/windows-arm.h](librz/debug/p/native/reg/windows-arm.h)
- [librz/debug/serialize_debug.c](librz/debug/serialize_debug.c)
- [librz/debug/trace.c](librz/debug/trace.c)
- [librz/include/rz_bp.h](librz/include/rz_bp.h)
- [librz/include/rz_debug.h](librz/include/rz_debug.h)
- [librz/io/p/io_dmp.c](librz/io/p/io_dmp.c)
- [librz/io/p/io_winkd.c](librz/io/p/io_winkd.c)
- [subprojects/rzwinkd/kd.c](subprojects/rzwinkd/kd.c)
- [subprojects/rzwinkd/kd.h](subprojects/rzwinkd/kd.h)
- [subprojects/rzwinkd/profiles.h](subprojects/rzwinkd/profiles.h)
- [subprojects/rzwinkd/winkd.c](subprojects/rzwinkd/winkd.c)
- [subprojects/rzwinkd/winkd.h](subprojects/rzwinkd/winkd.h)
- [test/db/archos/linux-x64/dbg_bps](test/db/archos/linux-x64/dbg_bps)
- [test/db/archos/linux-x64/dbg_cmdbps](test/db/archos/linux-x64/dbg_cmdbps)
- [test/db/archos/linux-x64/dbg_seginfo](test/db/archos/linux-x64/dbg_seginfo)
- [test/notworking_db/darwin-x64/dbg](test/notworking_db/darwin-x64/dbg)
- [test/unit/test_serialize_debug.c](test/unit/test_serialize_debug.c)

</details>



The Debug Subsystem in Rizin provides a comprehensive framework for debugging native applications and analyzing core dumps. It offers platform-independent debugging capabilities through a plugin-based architecture, handling breakpoints, step execution, register access, memory mapping, and process/thread management.

## Architecture Overview

The debug subsystem is built around a central `RzDebug` structure that orchestrates various debugging components. It uses a plugin-based architecture to support different debugger backends while maintaining a consistent API.

```mermaid
graph TD
    subgraph "Debug Subsystem Architecture"
        RzDebug["RzDebug"] --> RzBreakpoint["RzBreakpoint"]
        RzDebug --> RzDebugPlugin["RzDebugPlugin Interface"]
        RzDebug --> RzReg["RzReg"]
        RzDebug --> RzDebugTrace["RzDebugTrace"]
        RzDebug --> RzDebugMaps["Debug Maps"]
        RzDebug --> RzDebugSession["Debug Session"]
        
        RzBreakpoint --> SwBreakpoints["Software Breakpoints"]
        RzBreakpoint --> HwBreakpoints["Hardware Breakpoints"]
        
        RzDebugPlugin --> NativePlugin["Native Debugger"]
        RzDebugPlugin --> GdbPlugin["GDB Protocol"]
        RzDebugPlugin --> WinKdPlugin["Windows Kernel Debugger"]
        RzDebugPlugin --> DmpPlugin["Memory Dump Analyzer"]
        RzDebugPlugin --> OtherPlugins["Other Backends..."]
        
        RzReg --> RegSync["Register Synchronization"]
        
        RzDebugTrace --> Tracepoints["Tracepoints"]
        RzDebugTrace --> CallTracing["Call Tracing"]
    end
```

Sources: [librz/include/rz_debug.h:240-321](). [librz/debug/debug.c:368-428]()

## Core Components

### RzDebug Structure

The `RzDebug` structure is the central component that holds the current state of the debugging session. It manages:

- The active debugging plugin
- Process and thread information
- Breakpoint management
- Register state
- Tracing functionality
- Memory maps
- Debug sessions

```mermaid
classDiagram
    class RzDebug {
        +char *arch
        +int bits
        +int pid
        +int tid
        +RzList *threads
        +RzBreakpoint *bp
        +RzDebugTrace *trace
        +RzReg *reg
        +RzDebugPlugin *cur
        +RzList *maps
        +RzDebugReason reason
        +RzDebugSession *session
        +bool attach(int pid)
        +bool detach(int pid)
        +bool select(int pid, int tid)
        +int step(int count)
        +int continue_until(ut64 addr)
        +bool reg_sync(int type, int write)
    }
```

Sources: [librz/include/rz_debug.h:240-321]()

### Debug Plugin System

Rizin uses a plugin system to support different debugging backends. Each plugin implements the `RzDebugPlugin` interface:

```mermaid
classDiagram
    class RzDebugPlugin {
        +const char *name
        +const char *license
        +const char *author
        +const char *version
        +ut32 bits
        +const char *arch
        +bool init(RzDebug *dbg, void **user)
        +bool attach(RzDebug *dbg, int pid)
        +bool detach(RzDebug *dbg, int pid)
        +bool step(RzDebug *dbg)
        +bool step_over(RzDebug *dbg)
        +int cont(RzDebug *dbg, int pid, int tid, int sig)
        +RzDebugReasonType wait(RzDebug *dbg, int pid)
        +RzList *threads(RzDebug *dbg, int pid)
        +RzList *pids(RzDebug *dbg, int pid)
        +RzList *map_get(RzDebug *dbg)
        +int reg_read(RzDebug *dbg, int type, ut8 *buf, int size)
        +int reg_write(RzDebug *dbg, int type, const ut8 *buf, int size)
    }
```

Rizin includes several debug plugins, including:

| Plugin Name | Description |
|-------------|-------------|
| native      | Native OS debugging (ptrace, Windows Debug API) |
| gdb         | GDB remote protocol |
| winkd       | Windows kernel debugging |
| dmp         | Windows memory dump analyzer |
| esil        | Emulation-based debugging (ESIL VM) |
| qnx         | QNX debugging |
| rap         | Remote Rizin debugging |
| bochs       | Bochs emulator debugging |

Sources: [librz/include/rz_debug.h:355-399](), [librz/debug/p/debug_winkd.c:433-454]()

### Breakpoint System

The breakpoint system is managed through the `RzBreakpoint` structure. It handles:

- Software breakpoints (code modification)
- Hardware breakpoints (debug registers)
- Conditional breakpoints
- Tracing breakpoints
- Breakpoint plugins for platform-specific implementations

```mermaid
graph TD
    subgraph "Breakpoint System"
        RzBreakpoint["RzBreakpoint"] --> BPs["Breakpoint List"]
        RzBreakpoint --> BpPlugins["BP Plugins"]
        RzBreakpoint --> BpIdx["BP Index"]
        
        BPs --> SwBp["Software BP"]
        BPs --> HwBp["Hardware BP"]
        BPs --> CondBp["Conditional BP"]
        
        BpPlugins --> x86Bp["x86 BP Plugin"]
        BpPlugins --> ArmBp["ARM BP Plugin"]
        
        SwBp --> OrigBytes["Original Bytes"]
        SwBp --> BpBytes["BP Instruction"]
        
        HwBp --> HwRegs["Hardware Debug Registers"]
    end
```

Sources: [librz/include/rz_bp.h:42-67](), [librz/bp/bp.c:279-360]()

### Register Management

Register management is handled through the `RzReg` component. The debug subsystem provides functions to:

- Synchronize registers between the target and Rizin
- Read and write register values
- Update register profiles based on the architecture

```c
RZ_API int rz_debug_reg_sync(RzDebug *dbg, int type, int write) {
    // Synchronizes registers between the target and Rizin
    // type: register type (GPR, FPU, etc.)
    // write: true to write to target, false to read from target
}

RZ_API ut64 rz_debug_reg_get(RzDebug *dbg, const char *name) {
    // Gets the value of a register by name
}

RZ_API int rz_debug_reg_set(RzDebug *dbg, const char *name, ut64 num) {
    // Sets the value of a register by name
}
```

Sources: [librz/debug/dreg.c:9-37]()

### Memory Maps

The debug subsystem provides functions to retrieve and manage memory maps from the target process:

```mermaid
graph TD
    subgraph "Memory Maps System"
        RzDebug["RzDebug"] --> Maps["RzList *maps"]
        Maps --> MapItems["RzDebugMap Items"]
        
        MapItems --> MapAddr["Map Address"]
        MapItems --> MapSize["Map Size"]
        MapItems --> MapPerms["Map Permissions"]
        MapItems --> MapName["Map Name/Path"]
        
        RzDebug --> MapSync["rz_debug_map_sync()"]
        RzDebug --> MapGet["rz_debug_map_get()"]
        RzDebug --> MapList["rz_debug_map_list()"]
        RzDebug --> ModulesList["rz_debug_modules_list()"]
    end
```

Sources: [librz/include/rz_debug.h:138-148](), [librz/debug/debug.c:1958-2032]()

## Debug Workflow

### Initialization and Attaching

The debugging process typically starts with initializing the debug subsystem and attaching to a target:

```c
// Initialize the debug subsystem
RzDebug *dbg = rz_debug_new();

// Select a debug plugin
rz_debug_use(dbg, "native");  // Use native debugger

// Attach to a process
rz_debug_attach(dbg, pid);

// Select process and thread
rz_debug_select(dbg, pid, tid);
```

Sources: [librz/debug/debug.c:368-397]()

### Breakpoint Handling

The debug subsystem has a sophisticated breakpoint handling system:

```mermaid
sequenceDiagram
    participant User
    participant Core
    participant Debug as RzDebug
    participant BP as RzBreakpoint
    participant Target

    User->>Core: Add Breakpoint Command (db)
    Core->>Debug: rz_debug_bp_add()
    Debug->>BP: rz_bp_add_sw() / rz_bp_add_hw()
    BP->>Target: Set Breakpoint
    Note over BP,Target: For SW BP: Replace instruction with trap
    Note over BP,Target: For HW BP: Set debug register

    User->>Core: Continue (dc)
    Core->>Debug: rz_debug_continue()
    Debug->>Target: Continue Execution
    Target-->>Debug: Hit Breakpoint
    Debug-->>Core: Return Reason (BREAKPOINT)
    Core-->>User: Show State
```

Sources: [librz/debug/debug.c:65-198](), [librz/bp/bp.c:279-360]()

### Step Execution

The debug subsystem supports various stepping mechanisms:

```mermaid
graph TD
    subgraph "Stepping Mechanisms"
        rz_debug_step["rz_debug_step()"] --> StepNormal["Step Single Instruction"]
        rz_debug_step_over["rz_debug_step_over()"] --> StepOver["Step Over Call Instructions"]
        rz_debug_continue_until["rz_debug_continue_until()"] --> StepUntil["Continue Until Address"]
        rz_debug_continue_until_nontraced["rz_debug_continue_until_nontraced()"] --> StepUntilNontraced["Continue Until Non-Traced Region"]
        rz_debug_continue_syscall["rz_debug_continue_syscall()"] --> StepUntilSyscall["Continue Until Syscall"]
    end
```

Sources: [librz/core/cdebug.c:57-80](), [librz/core/cdebug.c:202-214]()

## Platform-Specific Debugging

### Windows Kernel Debugging (winkd)

Rizin supports Windows kernel debugging through the `winkd` plugin that communicates with Windows using the KD (Kernel Debugger) protocol:

```mermaid
graph TD
    subgraph "Windows Kernel Debugging"
        WinKD["winkd plugin"] --> KDProto["KD Protocol"]
        KDProto --> Transport["Transport Layer (Serial/Pipe/Network)"]
        Transport --> WindowsTarget["Windows Target"]
        
        WinKD --> KDCtx["KdCtx Structure"]
        KDCtx --> WindCtx["WindCtx (Context)"]
        WindCtx --> ProcList["Process List"]
        WindCtx --> ThreadList["Thread List"]
        WindCtx --> MemMaps["Memory Maps"]
        WindCtx --> Modules["Loaded Modules"]
    end
```

Sources: [librz/debug/p/debug_winkd.c:15-455](), [subprojects/rzwinkd/winkd.c:1-988]()

### Memory Dump Analysis (dmp)

Rizin can analyze Windows memory dumps through the `dmp` plugin:

```mermaid
graph TD
    subgraph "Memory Dump Analysis"
        DmpPlugin["dmp plugin"] --> DmpCtx["DmpCtx Structure"]
        DmpCtx --> WindCtx["WindCtx (Context)"]
        DmpCtx --> DumpHeader["Dump Header"]
        DmpCtx --> TriageData["Triage Data"]
        DmpCtx --> MemoryData["Memory Data"]
        DmpCtx --> KernelData["Kernel Info"]
        
        DmpPlugin --> ModuleList["Module List"]
        DmpPlugin --> ProcessList["Process List"]
        DmpPlugin --> ThreadList["Thread List"]
    end
```

Sources: [librz/debug/p/debug_dmp.c:15-455](), [librz/bin/format/dmp/dmp64.c:1-50]()

## Command Interface

The debug subsystem exposes functionality through a comprehensive command set:

| Command | Description | Example |
|---------|-------------|---------|
| `db` | Manage breakpoints | `db 0x1234` |
| `dc` | Continue execution | `dc` |
| `ds` | Step execution | `ds` |
| `dso` | Step over | `dso` |
| `dt` | Manage traces | `dt` |
| `dm` | Show memory maps | `dm` |
| `drr` | Show registers | `drr` |
| `dp` | Show processes | `dp` |
| `dpt` | Show threads | `dpt` |
| `dx` | Send commands to debugger | `dx !io` |

```mermaid
graph TD
    subgraph "Debug Commands"
        DbCmd["db (Breakpoints)"] --> DbAdd["db (Add BP)"]
        DbCmd --> DbList["dbl (List BPs)"]
        DbCmd --> DbDel["db- (Delete BP)"]
        DbCmd --> DbEnable["dbe (Enable BP)"]
        
        DcCmd["dc (Continue)"] --> DcPlain["dc (Continue)"]
        DcCmd --> DcUntil["dcu (Continue Until)"]
        DcCmd --> DcSyscall["dcs (Continue Until Syscall)"]
        
        DsCmd["ds (Step)"] --> DsStep["ds (Step)"]
        DsCmd --> DsOver["dso (Step Over)"]
        DsCmd --> DsEsil["dse (Step ESIL)"]
        
        DmCmd["dm (Memory)"] --> DmList["dm (List Maps)"]
        DmCmd --> DmModules["dmm (List Modules)"]
        
        DrCmd["dr (Registers)"] --> DrShow["dr (Show Regs)"]
        DrCmd --> DrSet["dr name=value (Set Reg)"]
        DrCmd --> DrProfile["drp (Reg Profile)"]
        
        DpCmd["dp (Process)"] --> DpList["dp (List Processes)"]
        DpCmd --> DpSelect["dp pid (Select Process)"]
        DpCmd --> DpThread["dpt (List Threads)"]
    end
```

Sources: [librz/core/cmd/cmd_debug.c:1-150](), [librz/core/cmd_descs/cmd_debug.yaml:1-250]()

## Debug Reason Types

When debugging, the subsystem reports different reasons for why execution has stopped:

| Reason Type | Description |
|-------------|-------------|
| `NONE` | No specific reason |
| `SIGNAL` | Received a signal |
| `SEGFAULT` | Segmentation fault |
| `BREAKPOINT` | Hit a breakpoint |
| `TRACEPOINT` | Hit a tracepoint |
| `STEP` | Stepped instruction |
| `ABORT` | Process aborted |
| `NEW_LIB` | New library loaded |
| `NEW_TID` | New thread created |
| `NEW_PID` | New process created |
| `EXIT_PID` | Process exited |
| `EXIT_TID` | Thread exited |
| `TRAP` | Trap exception |

Sources: [librz/include/rz_debug.h:90-118]()

## API Usage Examples

### Basic Debugging Session

```c
// Initialize debug subsystem
RzDebug *dbg = rz_debug_new();
rz_debug_use(dbg, "native");  // Use native debugger

// Attach to process
rz_debug_attach(dbg, pid);

// Set breakpoint
rz_debug_bp_add(dbg, addr, 1, false, false, 0, NULL, 0);

// Continue execution
rz_debug_continue(dbg);

// When breakpoint is hit, read registers
rz_debug_reg_sync(dbg, RZ_REG_TYPE_GPR, false);
ut64 pc = rz_debug_reg_get(dbg, "PC");

// Step one instruction
rz_debug_step(dbg, 1);

// Detach and cleanup
rz_debug_detach(dbg, pid);
rz_debug_free(dbg);
```

Sources: [librz/debug/debug.c:451-468](), [librz/debug/debug.c:368-397]()

### Memory and Module Information

```c
// Get memory maps
RzList *maps = rz_debug_map_list(dbg, false);
RzListIter *iter;
RzDebugMap *map;
rz_list_foreach (maps, iter, map) {
    printf("0x%08"PFMT64x" - 0x%08"PFMT64x" %s\n", 
           map->addr, map->addr_end, map->name);
}

// Get loaded modules
RzList *modules = rz_debug_modules_list(dbg);
rz_list_foreach (modules, iter, map) {
    printf("Module: %s at 0x%08"PFMT64x"\n", map->name, map->addr);
}
```

Sources: [librz/debug/p/debug_winkd.c:358-384](), [librz/core/cmd/cmd_debug.c:596-630]()

## Debug Sessions and Snapshots

Rizin supports debug sessions for saving and restoring the state of a debugging session:

```mermaid
graph TD
    subgraph "Debug Session Management"
        Session["RzDebugSession"] --> Checkpoints["Checkpoints"]
        Session --> Memory["Memory Changes"]
        Session --> Registers["Register Changes"]
        
        Checkpoints --> RegisterArena["Register Arenas"]
        Checkpoints --> MemorySnaps["Memory Snapshots"]
        
        Commands --> SessionSave["Session Save"]
        Commands --> SessionRestore["Session Restore"]
        Commands --> SessionList["Session List"]
    end
```

Sources: [librz/include/rz_debug.h:191-200]()

## Limitations and Considerations

- Platform-specific features may not be available on all debug backends
- Hardware breakpoints are limited in number (typically 4 on x86)
- Some operations may require elevated privileges (e.g., kernel debugging)
- Performance can vary based on the selected debug backend
- Remote debugging may have higher latency

Sources: [librz/debug/debug.c:1832-1850]()

---

