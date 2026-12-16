<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2 · page 9 Debugging and Dynamic Analysis · fetched 2026-11-16 -->

# Debugging and Dynamic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/cons/line.c](libr/cons/line.c)
- [libr/cons/winutils.c](libr/cons/winutils.c)
- [libr/core/cmd_debug.inc.c](libr/core/cmd_debug.inc.c)
- [libr/core/visual_riu.inc.c](libr/core/visual_riu.inc.c)
- [libr/debug/debug.c](libr/debug/debug.c)
- [libr/debug/dmap.c](libr/debug/dmap.c)
- [libr/debug/dreg.c](libr/debug/dreg.c)
- [libr/debug/p/debug_native.c](libr/debug/p/debug_native.c)
- [libr/debug/p/native/linux/linux_coredump.h](libr/debug/p/native/linux/linux_coredump.h)
- [libr/debug/p/native/linux/linux_debug.c](libr/debug/p/native/linux/linux_debug.c)
- [libr/debug/p/native/linux/linux_debug.h](libr/debug/p/native/linux/linux_debug.h)
- [libr/debug/p/native/linux/reg/linux-loongarch64.h](libr/debug/p/native/linux/reg/linux-loongarch64.h)
- [libr/debug/plugin.c](libr/debug/plugin.c)
- [libr/debug/trace.c](libr/debug/trace.c)
- [libr/include/r_debug.h](libr/include/r_debug.h)
- [libr/util/str_strip.c](libr/util/str_strip.c)

</details>



The radare2 debugging subsystem provides a unified interface for dynamic analysis across diverse platforms and protocols. It abstracts the complexities of OS-specific process control, register access, and memory manipulation into a coherent API managed by the `RDebug` engine.

## Overview

The debugging architecture is centered around the `RDebug` structure, which orchestrates interaction between the user (via `RCore` commands) and various backends. The system supports native debugging (using OS primitives like `ptrace` or `mach`), remote debugging (GDB, WinKd, RAP), and hardware-assisted features.

### System Architecture

The following diagram illustrates the relationship between the core command layer and the underlying debug plugins.

**Debug Subsystem Orchestration**
```mermaid
graph TD
    subgraph "RCore (Command Layer)"
        A["cmd_debug.inc.c"] -- "d commands" --> B["RCore (r_core_debug_*)"]
    end

    subgraph "RDebug Engine (libr/debug)"
        B --> C["RDebug (r_debug_*)"]
        C --> D["RBreakpoint (r_bp_*)"]
        C --> E["RReg (r_reg_*)"]
        C --> F["RDebugSession"]
    end

    subgraph "Backends (RDebugPlugin)"
        C --> G["debug_native.c"]
        C --> H["debug_gdb.c"]
        C --> I["debug_winkd.c"]
        C --> J["debug_esil.c"]
    end

    G --> K["OS Primitives (ptrace/Mach/Win32)"]
    H --> L["GDB Remote Protocol"]
    I --> M["Windows Kernel Debugging"]
```
Sources: [libr/include/r_debug.h:283-304](), [libr/core/cmd_debug.inc.c:30-61](), [libr/debug/plugin.c:38-57]()

## Debug Engine (RDebug)

The `RDebug` engine is the central component of the dynamic analysis pipeline. It manages the lifecycle of a debug session, including attaching to processes, handling thread contexts, and coordinating with the register and breakpoint subsystems.

Key responsibilities include:
*   **Process/Thread Management**: Tracking PIDs and TIDs through `RDebugPid` structures.
*   **Execution Control**: Implementing `step`, `continue`, and `wait` operations that translate to plugin-specific calls.
*   **Memory Mapping**: Retrieving and displaying process memory maps via `r_debug_map_list`.
*   **Session Management**: Supporting checkpoints and history through `RDebugSession`.

For details, see [Debug Engine (RDebug)](#9.1).

Sources: [libr/include/r_debug.h:221-233](), [libr/debug/debug.c:11-18](), [libr/debug/dmap.c:87-101]()

## Breakpoints and Tracing

Radare2 handles both software and hardware breakpoints. Software breakpoints are managed by the `RBreakpoint` subsystem, which handles the "recoil" process—temporarily removing a breakpoint to step over the original instruction before re-inserting it.

**Breakpoint Hit Workflow**
```mermaid
sequenceDiagram
    participant P as Target Process
    participant D as RDebug (r_debug_bp_hit)
    participant B as RBreakpoint (r_bp_restore)
    participant R as RReg (PC adjustment)

    P->>D: SIGTRAP / Exception
    D->>B: r_bp_restore(dbg->bp, false) [Unset SW BPs]
    D->>R: r_reg_set_value(PC - bpsize)
    Note over D: Set recoil_mode = R_DBG_RECOIL_STEP
    D->>P: r_debug_step(1)
    P->>D: Step Complete
    D->>B: r_bp_restore(dbg->bp, true) [Re-enable SW BPs]
```
Sources: [libr/debug/debug.c:59-185](), [libr/debug/debug.c:210-252]()

The tracing subsystem (`RDebugTrace`) allows recording execution paths, instruction counts, and register changes during a session. It utilizes `RVecDebugTracepoint` for storing trace data.

Sources: [libr/debug/trace.c:9-29](), [libr/debug/trace.c:173-189](), [libr/include/r_debug.h:256-264]()

## Native Debugger Backends

The native debugger implementation (`debug_native.c`) acts as a wrapper for platform-specific APIs. It leverages different logic depending on the host operating system:
*   **Linux**: Uses `ptrace` for process control and `procfs` for memory map and status information. It handles syscall hooks via `PTRACE_SYSCALL`.
*   **macOS/iOS**: Uses the Mach microkernel interface (`task_for_pid`, `mach_vm_read`) and thread port manipulation via `xnu_debug.h` wrappers.
*   **Windows**: Uses the Win32 Debugging API (`DebugActiveProcess`, `WaitForDebugEvent`) via `windows_debug.h`.

For details, see [Native Debugger Backends](#9.2).

Sources: [libr/debug/p/debug_native.c:118-133](), [libr/debug/p/native/linux/linux_debug.c:90-103](), [libr/debug/p/native/linux/linux_debug.c:186-223]()

## Remote Debugging Protocols

Radare2 supports various remote debugging protocols through specialized plugins. This allows for cross-platform debugging and kernel-level analysis.

| Protocol | Plugin | Implementation Details |
| :--- | :--- | :--- |
| **GDB** | `debug_gdb` | Implements the GDB Remote Serial Protocol via `shlr/gdb`. |
| **WinKd** | `debug_winkd` | Implements the Windows Kernel Debugging protocol for NT kernels. |
| **QNX** | `debug_qnx` | Supports the QNX `pdebug` protocol. |
| **RAP** | `debug_rap` | Radare's own remote protocol for r2-to-r2 communication. |

For details, see [Remote Debugging Protocols](#9.3).

Sources: [libr/debug/plugin.c:38-57](), [libr/debug/p/debug_native.c:262-270]()

## Session and State Management

The `RDebugSession` structure facilitates "timeless" or reversible debugging concepts by managing checkpoints. Each `RDebugCheckpoint` stores the register arena state (`RRegArena`) and memory snapshots (`RDebugSnap`), allowing the user to revert the process state to a previous point in time.

Sources: [libr/include/r_debug.h:192-201](), [libr/include/r_debug.h:221-233](), [libr/debug/trace.c:123-144]()

---

