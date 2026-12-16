<!-- source: DeepWiki mcp.deepwiki.com · repo RPCS3/rpcs3 · extra page PPU Thread Emulation · fetched 2026-11-12 -->

# PPU Thread Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Utilities/Thread.cpp
- Utilities/Thread.h
- rpcs3/Emu/CPU/CPUDisAsm.h
- rpcs3/Emu/CPU/CPUThread.cpp
- rpcs3/Emu/CPU/CPUThread.h
- rpcs3/Emu/Cell/Modules/sys_ppu_thread_.cpp
- rpcs3/Emu/Cell/Modules/sys_spu_.cpp
- rpcs3/Emu/Cell/PPCDisAsm.h
- rpcs3/Emu/Cell/PPUAnalyser.cpp
- rpcs3/Emu/Cell/PPUAnalyser.h
- rpcs3/Emu/Cell/PPUDisAsm.cpp
- rpcs3/Emu/Cell/PPUDisAsm.h
- rpcs3/Emu/Cell/PPUInterpreter.h
- rpcs3/Emu/Cell/PPUModule.cpp
- rpcs3/Emu/Cell/PPUOpcodes.h
- rpcs3/Emu/Cell/PPUThread.cpp
- rpcs3/Emu/Cell/PPUThread.h
- rpcs3/Emu/Cell/RawSPUThread.cpp
- rpcs3/Emu/Cell/SPUAnalyser.cpp
- rpcs3/Emu/Cell/SPUAnalyser.h
- rpcs3/Emu/Cell/SPUDisAsm.cpp
- rpcs3/Emu/Cell/SPUDisAsm.h
- rpcs3/Emu/Cell/SPUOpcodes.h
- rpcs3/Emu/Cell/SPUThread.cpp
- rpcs3/Emu/Cell/SPUThread.h
- rpcs3/Emu/Cell/lv2/lv2.cpp
- rpcs3/Emu/Cell/lv2/sys_interrupt.cpp
- rpcs3/Emu/Cell/lv2/sys_ppu_thread.cpp
- rpcs3/Emu/Cell/lv2/sys_ppu_thread.h
- rpcs3/Emu/Cell/lv2/sys_spu.cpp
- rpcs3/Emu/Cell/lv2/sys_spu.h
- rpcs3/Emu/Cell/lv2/sys_sync.h
- rpcs3/rpcs3qt/kernel_explorer.cpp
- rpcs3/rpcs3qt/kernel_explorer.h

</details>



## Overview

PPU thread emulation implements the execution environment for PowerPC threads on the PlayStation 3. Each PPU thread represents an execution context with its own registers, stack, and program counter. The `ppu_thread` class ([rpcs3/Emu/Cell/PPUThread.h:10-129]()) serves as the core abstraction, encapsulating all PowerPC architectural state and providing mechanisms for both interpreted and JIT-compiled execution.

This page focuses specifically on thread-level execution mechanics, system call handling, and the low-level assembly stubs that facilitate context switching between the host and guest environments.

## ppu_thread Class Structure

The `ppu_thread` class inherits from `cpu_thread` ([rpcs3/Emu/CPU/CPUThread.h:51-150]()) and implements the complete PowerPC architectural state required for thread execution.

### Class Hierarchy

```mermaid
classDiagram
    class cpu_thread {
        +state: atomic_t~bs_t~cpu_flag~~
        +id: u32
        +block_hash: u64
        +operator()()
        +cpu_task()
    }
    
    class ppu_thread {
        +gpr: u64[32]
        +fpr: f64[32]
        +vr: v128[32]
        +cr: cr_bits
        +lr: u64
        +ctr: u64
        +vrsave: u32
        +cia: u32
        +joiner: atomic_t~ppu_join_status~
        +stack_addr: u32
        +stack_size: u32
        +prio: s32
        +hv_ctx: rpcs3::hypervisor_context_t
        +syscall_history: syscall_history_t
        +fast_call()
        +exec_task()
    }
    
    cpu_thread <|-- ppu_thread
```

### Key Data Members

The `ppu_thread` class maintains the following architectural state:

| Register Set | Members | Description |
|-------------|---------|-------------|
| General Purpose | `gpr[32]` | 64-bit general purpose registers (GPRs) |
| Floating Point | `fpr[32]` | 64-bit floating point registers (FPRs) |
| Vector | `vr[32]` | 128-bit vector registers (VRs) for AltiVec/VMX |
| Condition | `cr` | Condition register (CR) packed/unpacked via `cr_bits` ([rpcs3/Emu/Cell/PPUThread.cpp:156-168]()) |
| Link | `lr` | Link register for function return addresses |
| Count | `ctr` | Count register for loop control |
| Program Counter | `cia` | Current instruction address (CIA) |

Additionally, `ppu_thread` contains:
- `hv_ctx` ([rpcs3/Emu/Cell/PPUThread.h:115]()): Hypervisor context for the gateway mechanism, storing native stack pointers and registers.
- `joiner` ([rpcs3/Emu/Cell/PPUThread.h:42]()): Join state managed by `ppu_join_status` ([rpcs3/Emu/Cell/PPUThread.cpp:87-102]()).
- `syscall_history` ([rpcs3/Emu/Cell/PPUThread.h:76-86]()): Tracks recent system call history for debugging and logging ([rpcs3/Emu/Cell/PPUThread.cpp:141-150]()).

Sources: [rpcs3/Emu/Cell/PPUThread.h:10-129](), [rpcs3/Emu/CPU/CPUThread.h:51-150](), [rpcs3/Emu/Cell/PPUThread.cpp:87-168]()

## Thread Lifecycle

### Thread Creation and Management

PPU threads are managed via the LV2 kernel layer. The `_sys_ppu_thread_create` ([rpcs3/Emu/Cell/lv2/lv2.cpp:186]()) logic initializes the thread's execution state, allocating a stack and setting initial GPRs.

**Thread Creation Sequence**

```mermaid
sequenceDiagram
    participant Game as "PPU Game Code"
    participant Syscall as "_sys_ppu_thread_create"
    participant IDM as "idm (IdManager)"
    participant Thread as "ppu_thread"
    
    Game->>Syscall: "thread_id, entry, arg, prio, stacksize, name"
    Syscall->>IDM: "make<named_thread<ppu_thread>>(params)"
    IDM->>Thread: "Construct and Initialize registers"
    Thread->>Thread: "gpr[1]=stack_addr, gpr[3]=arg, cia=entry"
    IDM->>Syscall: "Return Thread ID"
    Syscall->>Game: "CELL_OK"
```

### Thread States and Joining

PPU threads transition through various states defined in `ppu_thread_status` ([rpcs3/Emu/Cell/PPUThread.cpp:104-123]()):
- `PPU_THREAD_STATUS_RUNNABLE`: Ready to execute.
- `PPU_THREAD_STATUS_ONPROC`: Currently executing on a host thread.
- `PPU_THREAD_STATUS_SLEEP`: Blocked on a synchronization primitive.
- `PPU_THREAD_STATUS_ZOMBIE`: Exited but not yet joined.

Thread joining is handled by `sys_ppu_thread_join` ([rpcs3/Emu/Cell/lv2/sys_ppu_thread.cpp:182-267]()), which uses `ppu_join_status` to synchronize between the caller and the exiting thread. If a thread exits via `_sys_ppu_thread_exit` ([rpcs3/Emu/Cell/lv2/sys_ppu_thread.cpp:80-162]()), it sets its state to `zombie` until the parent joins it or it is detached via `sys_ppu_thread_detach` ([rpcs3/Emu/Cell/lv2/sys_ppu_thread.cpp:269-310]()).

Sources: [rpcs3/Emu/Cell/lv2/sys_ppu_thread.cpp:80-310](), [rpcs3/Emu/Cell/PPUThread.cpp:104-123]()

## Execution Modes and Gateway

### The ppu_gateway Stub

The `ppu_gateway` ([rpcs3/Emu/Cell/PPUThread.cpp:183-408]()) is a critical assembly stub that transitions from the native C++ environment to the emulated PPU environment (using GHC calling conventions).

**Gateway Context Switch (x64)**
1. **Save Host State**: Pushes native registers (`rbp`, `rbx`, `r12-r15`) and saves the native `RSP` into `ppu_thread::hv_ctx` ([rpcs3/Emu/Cell/PPUThread.cpp:188-220]()).
2. **Load Guest State**: Loads PPU GPRs from the `ppu_thread` object into native registers allocated by the JIT (e.g., `r14`, `rsi`, `rdi` for `gpr[0-2]`) ([rpcs3/Emu/Cell/PPUThread.cpp:225-245]()).
3. **Dispatch**: Computes the target address from `vm::g_exec_addr` based on the current `cia` and jumps to the generated code ([rpcs3/Emu/Cell/PPUThread.cpp:275-283]()).

### The ppu_escape Stub

`ppu_escape` ([rpcs3/Emu/Cell/PPUThread.cpp:410-431]()) provides a "longjmp" mechanism to exit the emulated execution loop immediately. It restores the native stack pointer saved during the gateway entry and returns control to the caller of `ppu_gateway`.

Sources: [rpcs3/Emu/Cell/PPUThread.cpp:183-431]()

## System Call Handling

System calls are triggered by the `sc` instruction, which redirects execution to `ppu_execute_syscall` ([rpcs3/Emu/Cell/PPUThread.cpp:178]()).

### Dispatch Mechanism

```mermaid
flowchart TD
    SC["sc instruction"] --> Dispatch["ppu_execute_syscall(ppu, code)"]
    Dispatch --> Table["g_ppu_syscall_table[code]"]
    Table --> Handler["Invoke HLE Handler"]
    Handler --> Result["Store result in gpr[3]"]
    Result --> History["Record in syscall_history"]
```

The `g_ppu_syscall_table` ([rpcs3/Emu/Cell/lv2/lv2.cpp:141-601]()) maps PPU syscall codes to native C++ functions.
- **Unimplemented Syscalls**: Handled by `null_func_` ([rpcs3/Emu/Cell/lv2/lv2.cpp:112-119]()), which logs a "TODO" message and returns `CELL_OK`.
- **Unused Syscalls**: Handled by `uns_func_` ([rpcs3/Emu/Cell/lv2/lv2.cpp:121-126]()), returning `CELL_ENOSYS`.

Sources: [rpcs3/Emu/Cell/lv2/lv2.cpp:112-601](), [rpcs3/Emu/Cell/PPUThread.cpp:178]()

## Memory Access and MMIO

PPU memory access is MMIO-aware. While standard memory is accessed via `vm::g_base_addr`, specific ranges (like SPU Local Store or registers) require special handling.

### SPU MMIO Access

PPU threads can access SPU resources via MMIO:
- **Raw SPU Base**: `0xE0000000` ([rpcs3/Emu/Cell/SPUThread.h:174]()).
- **Local Store Offset**: `0x00000000` ([rpcs3/Emu/Cell/SPUThread.h:176]()).
- **Problem State Offset**: `0x00040000` ([rpcs3/Emu/Cell/SPUThread.h:177]()).

The PPU can read/write SPU channels like `SPU_RdSigNotify1_offs` ([rpcs3/Emu/Cell/SPUThread.h:168]()) or control SPU execution via `SPU_RunCntl_offs` ([rpcs3/Emu/Cell/SPUThread.h:165]()).

### Atomic Operations

Atomic 128-bit stores are supported via `do_cell_atomic_128_store` ([rpcs3/Emu/Cell/PPUThread.cpp:181]()), which is essential for synchronization primitives like `sys_lwmutex` ([rpcs3/rpcs3qt/kernel_explorer.cpp:13]()).

Sources: [rpcs3/Emu/Cell/SPUThread.h:150-181](), [rpcs3/Emu/Cell/PPUThread.cpp:181](), [rpcs3/rpcs3qt/kernel_explorer.cpp:13-34]()

## PPU Analysis and Module Loading

Before execution, PPU modules (ELFs/PRXs) are analyzed to identify function boundaries and HLE export/import tables.

### PPU Analyser

The `PPUAnalyser` ([rpcs3/Emu/Cell/PPUAnalyser.cpp:1-114]()) scans code segments to detect function patterns (e.g., `STDU r1, r1, -0xc0` for stack frame setup) ([rpcs3/Emu/Cell/PPUAnalyser.cpp:165-175]()). It also validates modules against custom YAML configurations ([rpcs3/Emu/Cell/PPUAnalyser.cpp:45-114]()).

### Module Management

The `ppu_module_manager` ([rpcs3/Emu/Cell/PPUModule.cpp:42-154]()) maintains a registry of static HLE modules (like `cellAudio`, `cellFs`, `cellGcmSys`). It generates unique IDs for symbols using SHA-1 hashes ([rpcs3/Emu/Cell/PPUModule.cpp:55-72]()) to facilitate dynamic linking between PPU modules.

Sources: [rpcs3/Emu/Cell/PPUAnalyser.cpp:1-175](), [rpcs3/Emu/Cell/PPUModule.cpp:42-154]()

---

