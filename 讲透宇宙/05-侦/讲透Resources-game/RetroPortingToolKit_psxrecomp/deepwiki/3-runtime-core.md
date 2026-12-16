<!-- source: DeepWiki mcp.deepwiki.com · repo RetroPortingToolKit/psxrecomp · page 3 Runtime Core · fetched 2026-11-16 -->

# Runtime Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/RECURSION_BUG.md](docs/RECURSION_BUG.md)
- [recompiler/CMakeLists.txt](recompiler/CMakeLists.txt)
- [recompiler/include/code_generator.h](recompiler/include/code_generator.h)
- [recompiler/src/code_generator.cpp](recompiler/src/code_generator.cpp)
- [recompiler/src/config_loader.cpp](recompiler/src/config_loader.cpp)
- [recompiler/src/config_loader.h](recompiler/src/config_loader.h)
- [recompiler/src/main_psx.cpp](recompiler/src/main_psx.cpp)
- [runtime/CMakeLists.txt](runtime/CMakeLists.txt)
- [runtime/include/dirty_ram_interp.h](runtime/include/dirty_ram_interp.h)
- [runtime/include/gpu.h](runtime/include/gpu.h)
- [runtime/include/gpu_gl_renderer.h](runtime/include/gpu_gl_renderer.h)
- [runtime/include/interrupts.h](runtime/include/interrupts.h)
- [runtime/include/mod_plugins.h](runtime/include/mod_plugins.h)
- [runtime/include/sio.h](runtime/include/sio.h)
- [runtime/runtime.cmake](runtime/runtime.cmake)
- [runtime/src/crash_trace.c](runtime/src/crash_trace.c)
- [runtime/src/debug_server.c](runtime/src/debug_server.c)
- [runtime/src/dirty_ram_interp.c](runtime/src/dirty_ram_interp.c)
- [runtime/src/freeze_heartbeat.c](runtime/src/freeze_heartbeat.c)
- [runtime/src/gpu.c](runtime/src/gpu.c)
- [runtime/src/gpu_gl_renderer.c](runtime/src/gpu_gl_renderer.c)
- [runtime/src/interrupts.c](runtime/src/interrupts.c)
- [runtime/src/main.cpp](runtime/src/main.cpp)
- [runtime/src/memory.c](runtime/src/memory.c)
- [runtime/src/sio.c](runtime/src/sio.c)
- [runtime/src/traps.c](runtime/src/traps.c)

</details>



The `psxrecomp` native runtime is the core component responsible for emulating the PlayStation 1 hardware and executing the recompiled MIPS code. It handles everything from initial startup and memory management to scheduling, interrupt handling, and cycle-accurate timing. This page provides a high-level overview of these critical runtime functions, with links to child pages for in-depth technical details.

The runtime is primarily implemented in the `runtime/src/` directory [runtime/src/main.cpp:1-197](). Its entry point, `main.cpp`, loads the BIOS ROM, initializes the CPU state and display, and then transfers control to the recompiled BIOS [runtime/src/main.cpp:1-6]().

## Memory, MMIO and Dirty-RAM Interpretation

The runtime accurately models the PlayStation 1's memory map, including main RAM, scratchpad, BIOS ROM, and Memory-Mapped I/O (MMIO) regions. Physical address routing ensures that guest accesses are directed to the correct emulated hardware component [runtime/src/memory.c:1-9]().

A key feature is the "dirty-RAM interpreter," which handles code written to RAM at runtime. When the recompiled code attempts to execute instructions from a memory page that has been modified since boot, the runtime transparently switches to a small MIPS interpreter (`dirty_ram_interp.c`) for that basic block [runtime/src/dirty_ram_interp.c:1-10](). This ensures correctness for dynamically generated or modified code without requiring a full recompile at runtime. The interpreter also includes hooks for widescreen adjustments and draw distance clamping [runtime/src/dirty_ram_interp.c:34-40]().

For detailed information on memory organization, dirty page tracking, and the MIPS interpreter, see [Memory, MMIO and Dirty-RAM Interpretation](#3.1).

Sources:
* [runtime/src/main.cpp:1-197]()
* [runtime/src/memory.c:1-9]()
* [runtime/src/dirty_ram_interp.c:1-4244]()

## Interrupts, Traps, Threads and Scheduling

The runtime provides a deterministic scheduler (`psx_scheduler.h`) that accurately models the PS1's CPU and peripheral timing. It handles interrupts, traps, and syscalls, ensuring that the guest operating system and applications behave as they would on real hardware [runtime/src/main.cpp:14-14]().

Interrupts are managed by `interrupts.c`, which models the `CAUSE.IP2` register and other interrupt sources [runtime/src/interrupts.c:1-1](). Traps, such as system calls, are handled by `traps.c`, which includes mechanisms like `RFE` (Return From Exception) for proper exception handling [runtime/src/traps.c:1-1](). The scheduler also incorporates a "freeze heartbeat" and "starvation rings" to detect and prevent guest code from monopolizing CPU cycles [runtime/src/main.cpp:29-29]().

For a comprehensive look at interrupt handling, scheduling algorithms, and thread management, see [Interrupts, Traps, Threads and Scheduling](#3.2).

Sources:
* [runtime/src/main.cpp:14-14]()
* [runtime/src/main.cpp:29-29]()
* [runtime/src/interrupts.c:1-1]()
* [runtime/src/traps.c:1-1]()

## Timing and Cycle Accuracy

Cycle accuracy is a paramount goal of `psxrecomp`. The runtime employs a `psx_cycles` scheduler and instruction cost tables (`psx_instr_cost.h`) to precisely account for CPU cycles consumed by each instruction [runtime/src/main.cpp:28-28](). This granular cycle accounting is crucial for faithful emulation of timing-sensitive PS1 games and for accurate synchronization between different emulated hardware components.

The recompiler can be configured to charge cycles per instruction (`PSX_CODEGEN_CYCLE_PER_INSN`) to ensure precise timing even within basic blocks, which is essential for accurate modeling of GTE and other peripheral stalls [recompiler/src/code_generator.cpp:36-47]().

For an in-depth discussion of cycle accounting, timing events, and accuracy validation, see [Timing and Cycle Accuracy](#3.3).

Sources:
* [runtime/src/main.cpp:28-28]()
* [recompiler/src/code_generator.cpp:36-47]()

## Savestates, Rewind and Tracing

The runtime includes robust features for savestates, rewind functionality, and various tracing mechanisms for debugging and analysis. The `savestate.c` module manages the saving and loading of the entire emulator state [runtime/src/main.cpp:31-31](). The "rewind ring" (`psx_rewind.h`) allows users to step back in time, providing a powerful debugging and gameplay feature [runtime/src/main.cpp:32-32]().

Tracing capabilities include `fntrace` for function call tracing [runtime/src/main.cpp:19-19](), `parity_trace` for comparing execution paths between different emulator configurations [runtime/src/main.cpp:15-15](), and `crash_trace` for generating detailed reports on emulator crashes [runtime/src/main.cpp:94-94](). These tools are invaluable for ensuring the correctness and stability of the recompiled code.

For detailed information on savestates, rewind, and the various tracing facilities, see [Savestates, Rewind and Tracing](#3.4).

Sources:
* [runtime/src/main.cpp:15-15]()
* [runtime/src/main.cpp:19-19]()
* [runtime/src/main.cpp:31-31]()
* [runtime/src/main.cpp:32-32]()
* [runtime/src/main.cpp:94-94]()

### Runtime Initialization Flow

The following diagram illustrates the high-level initialization sequence of the `psxrecomp` runtime.

```mermaid
graph TD
    A[main.cpp::main()] --> B{Load BIOS ROM};
    B --> C{Initialize CPU State};
    C --> D{Initialize SDL Display};
    D --> E{Call Recompiled Reset Vector};
    E --> F[BIOS Drives Execution];
    F --> G{SDL Presents VRAM at VBlank};
    G --> H[Game Execution];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#ace,stroke:#333,stroke-width:2px;
    style C fill:#ace,stroke:#333,stroke-width:2px;
    style D fill:#ace,stroke:#333,stroke-width:2px;
    style E fill:#ace,stroke:#333,stroke-width:2px;
    style F fill:#ace,stroke:#333,stroke-width:2px;
    style G fill:#ace,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
```
Sources:
* [runtime/src/main.cpp:1-6]()

### Core Runtime Components

This diagram shows the relationships between some of the core runtime components.

```mermaid
graph TD
    subgraph "Runtime Core"
        A[main.cpp] --> B[psx_scheduler.h];
        A --> C[psx_cycles.h];
        A --> D[interrupts.h];
        A --> E[memory.c];
        A --> F[savestate.h];
        A --> G[psx_rewind.h];
        A --> H[fntrace.h];
        A --> I[parity_trace.h];
        A --> J[crash_trace.h];
        E --> K[dirty_ram_interp.c];
        D --> L[traps.c];
        C --> M[psx_instr_cost.h];
    end

    subgraph "Recompiler"
        N[code_generator.h] --> M;
    end

    K --> N;

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#ace,stroke:#333,stroke-width:2px;
    style C fill:#ace,stroke:#333,stroke-width:2px;
    style D fill:#ace,stroke:#333,stroke-width:2px;
    style E fill:#ace,stroke:#333,stroke-width:2px;
    style F fill:#ace,stroke:#333,stroke-width:2px;
    style G fill:#ace,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
    style I fill:#ace,stroke:#333,stroke-width:2px;
    style J fill:#ace,stroke:#333,stroke-width:2px;
    style K fill:#ace,stroke:#333,stroke-width:2px;
    style L fill:#ace,stroke:#333,stroke-width:2px;
    style M fill:#ace,stroke:#333,stroke-width:2px;
    style N fill:#ace,stroke:#333,stroke-width:2px;
```
Sources:
* [runtime/src/main.cpp:1-197]()
* [runtime/src/psx_scheduler.h:1-1]()
* [runtime/src/psx_cycles.h:1-1]()
* [runtime/include/interrupts.h:1-1]()
* [runtime/src/memory.c:1-2569]()
* [runtime/src/savestate.h:1-1]()
* [runtime/src/psx_rewind.h:1-1]()
* [runtime/src/fntrace.h:1-1]()
* [runtime/src/parity_trace.h:1-1]()
* [runtime/src/crash_trace.h:1-1]()
* [runtime/src/dirty_ram_interp.c:1-4244]()
* [runtime/src/traps.c:1-1]()
* [runtime/src/psx_instr_cost.h:1-1]()
* [recompiler/include/code_generator.h:1-1]()

---

