<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/ps3recomp · page 3 Runtime Core · fetched 2026-11-16 -->

# Runtime Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/NID_SYSTEM.md](docs/NID_SYSTEM.md)
- [docs/PLATFORM_ABSTRACTION.md](docs/PLATFORM_ABSTRACTION.md)
- [docs/RUNTIME.md](docs/RUNTIME.md)
- [docs/SYSCALLS.md](docs/SYSCALLS.md)
- [include/ps3emu/error_codes.h](include/ps3emu/error_codes.h)
- [include/ps3emu/ps3types.h](include/ps3emu/ps3types.h)
- [runtime/ppu/ppu_context.h](runtime/ppu/ppu_context.h)

</details>



The `ps3recomp_runtime` static library forms the core execution environment for recompiled PS3 code. It provides the fundamental services necessary to run PowerPC (PPU) and Synergistic Processor Unit (SPU) code on a host system, including memory management, CPU context emulation, and a dispatch mechanism for PS3 kernel system calls. This page offers a high-level overview of these components and their interrelationships, with links to dedicated child pages for in-depth documentation.

The runtime library acts as the bridge between the recompiled guest code and the host operating system, translating PS3-specific behaviors and APIs into native host equivalents. This includes managing the guest's 4 GB virtual address space, maintaining the state of PPU and SPU registers, and handling system calls for threading, synchronization, memory, and I/O.

## Virtual Memory Manager

The Virtual Memory Manager (VMM) is responsible for providing the recompiled guest code with a contiguous 4 GB virtual address space, mirroring the PS3's 32-bit effective addressing. This space is reserved on the host system and mapped to host memory, allowing guest addresses to be translated to host pointers via a simple offset: `host_ptr = vm_base + guest_addr` [docs/RUNTIME.md:55-56](). The VMM handles the initial reservation of this large address range and commits physical memory pages on demand, as needed by the guest application. It also manages stack allocation for PPU threads and provides mechanisms for setting memory protection.

For details, see [Virtual Memory Manager](#3.1).

Sources:
- docs/RUNTIME.md

## PPU Execution Context

The PPU Execution Context defines the architectural state of a PowerPC Processing Unit thread. This includes all general-purpose registers (GPRs), floating-point registers (FPRs), and VMX/AltiVec vector registers (VRs), along with special-purpose registers like the Condition Register (CR), Link Register (LR), Count Register (CTR), Fixed-Point Exception Register (XER), Floating-Point Status and Control Register (FPSCR), Vector Status and Control Register (VSCR), and the Current Instruction Address (CIA) [runtime/ppu/ppu_context.h:40-76](). The `ppu_context` structure encapsulates this state, enabling the recompiled code to operate on a consistent and complete representation of the PPU's registers. Helper functions are provided for manipulating these registers, such as `ppu_cr_set_s64` for setting condition register fields based on comparison results [runtime/ppu/ppu_context.h:116-124]().

For details, see [PPU Execution Context](#3.2).

Sources:
- runtime/ppu/ppu_context.h

## SPU Execution Context and Runtime Glue

The SPU Execution Context models the state of a Synergistic Processor Unit. Each SPU has its own set of 128 x 128-bit general-purpose registers and a 256 KB local store [docs/RUNTIME.md:26-27](). The runtime provides mechanisms for managing these contexts, handling SPU-specific operations like MFC DMA transfers, and facilitating communication between the PPU and SPUs via channels and mailboxes. A key aspect is the SPU function registry, which allows recompiled SPU functions to be called from the PPU.

For details, see [SPU Execution Context and Runtime Glue](#3.3).

Sources:
- docs/RUNTIME.md

## LV2 Syscall Dispatch and Thread Management

The LV2 Syscall Dispatch system is responsible for intercepting PS3 kernel system calls (`sc` instruction) made by the recompiled PPU code and translating them into equivalent host operating system calls. When the recompiler encounters an `sc` instruction, it emits a call to `lv2_syscall(ctx)` [docs/SYSCALLS.md:65-72](). This function uses a dispatch table (`g_lv2_syscalls.handlers`) to invoke the appropriate host-side handler based on the syscall number [docs/SYSCALLS.md:69-70]().

The syscall handlers, implemented in `runtime/syscalls/sys_*.c` files, manage various PS3 kernel services, including:
- **PPU Thread Management**: `sys_ppu_thread_create`, `sys_ppu_thread_exit`, `sys_ppu_thread_join`, etc., which map directly to host OS threading primitives like `CreateThread` (Windows) or `pthread_create` (POSIX) [docs/SYSCALLS.md:93-162]().
- **Synchronization Primitives**: Mutexes (`sys_mutex`), condition variables (`sys_cond`), semaphores (`sys_semaphore`), and read-write locks (`sys_rwlock`) are implemented using host OS equivalents such as `CRITICAL_SECTION`/`pthread_mutex_t` [docs/SYSCALLS.md:166-208]().
- **Memory Management**: `sys_memory` calls interact with the Virtual Memory Manager to allocate and manage guest memory.
- **Filesystem Operations**: `sys_fs` calls translate PS3 filesystem requests into host file I/O operations.
- **Event Management**: `sys_event` handles event queues, ports, and flags for inter-thread communication.

The platform abstraction layer uses `#ifdef _WIN32` directives to select between Windows-specific (e.g., Win32 API) and POSIX-specific (e.g., pthreads, mmap) implementations for these syscalls [docs/PLATFORM_ABSTRACTION.md:29-42]().

### Syscall Dispatch Flow
```mermaid
graph TD
    A[Recompiled PPU Code] --> B{sc instruction};
    B --> C[lv2_syscall(ppu_context* ctx)];
    C --> D{Lookup handler in g_lv2_syscalls.handlers};
    D --> E[Call specific syscall_handler(ppu_context* ctx)];
    E --> F{Extract args from ctx->gpr[3-10]};
    F --> G{Host OS API Call};
    G --> H[Return value to ctx->gpr[3]];
    H --> C;
```
Sources:
- docs/SYSCALLS.md
- docs/PLATFORM_ABSTRACTION.md

### Syscall Implementation Mapping
```mermaid
graph TD
    subgraph "PS3 LV2 Syscalls"
        sys_ppu_thread_create["sys_ppu_thread_create (41)"]
        sys_mutex_create["sys_mutex_create (100)"]
        sys_cond_wait["sys_cond_wait (107)"]
        sys_memory_allocate["sys_memory_allocate (200)"]
        sys_fs_open["sys_fs_open (300)"]
    end

    subgraph "ps3recomp Runtime"
        lv2_syscall_table_h["lv2_syscall_table.h"]
        sys_ppu_thread_c["sys_ppu_thread.c"]
        sys_mutex_c["sys_mutex.c"]
        sys_cond_c["sys_cond.c"]
        sys_memory_c["sys_memory.c"]
        sys_fs_c["sys_fs.c"]
    end

    subgraph "Host OS APIs"
        WindowsAPI["Windows (Win32 API)"]
        PosixAPI["POSIX (pthread, mmap)"]
    end

    sys_ppu_thread_create --> sys_ppu_thread_c;
    sys_mutex_create --> sys_mutex_c;
    sys_cond_wait --> sys_cond_c;
    sys_memory_allocate --> sys_memory_c;
    sys_fs_open --> sys_fs_c;

    sys_ppu_thread_c --> WindowsAPI;
    sys_ppu_thread_c --> PosixAPI;
    sys_mutex_c --> WindowsAPI;
    sys_mutex_c --> PosixAPI;
    sys_cond_c --> WindowsAPI;
    sys_cond_c --> PosixAPI;
    sys_memory_c --> WindowsAPI;
    sys_memory_c --> PosixAPI;
    sys_fs_c --> WindowsAPI;
    sys_fs_c --> PosixAPI;

    lv2_syscall_table_h -- "Dispatches to" --> sys_ppu_thread_c;
    lv2_syscall_table_h -- "Dispatches to" --> sys_mutex_c;
    lv2_syscall_table_h -- "Dispatches to" --> sys_cond_c;
    lv2_syscall_table_h -- "Dispatches to" --> sys_memory_c;
    lv2_syscall_table_h -- "Dispatches to" --> sys_fs_c;
```
Sources:
- docs/SYSCALLS.md
- docs/PLATFORM_ABSTRACTION.md

For details, see [LV2 Syscall Dispatch and Thread Management](#3.4).

Sources:
- docs/SYSCALLS.md
- docs/PLATFORM_ABSTRACTION.md

## SPU Fallback Mechanism

The SPU fallback mechanism provides a way to execute SPU workloads on the PPU (host CPU) when native SPU execution is not feasible or desired. This involves defining a `spu_ppu_fallback_fn` type and registering fallback functions using `spu_register_ppu_fallback`. When an SPU workload is initiated, the system can look up and execute a corresponding PPU-side implementation. This system integrates with the SPU group state machine, managing the lifecycle of SPU groups from initialization to running and stopping, and often involves spawning host threads to handle the fallback execution.

For details, see [SPU Fallback Mechanism](#3.5).

## SPU Runtime Tests

The SPU runtime includes a comprehensive suite of unit tests designed to validate the correctness of recompiled SPU instruction semantics. These tests are generated by Python scripts (`gen_test_*.py`), compiled with specific test harnesses (`test_*_main.c`), and then executed. The output of the recompiler for these tests is often pre-generated (`out_*/spu_recomp.c`) to ensure consistency. The `run_tests.sh` script orchestrates the execution of these tests, providing a critical validation step for the SPU runtime.

For details, see [SPU Runtime Tests](#3.6).

---

