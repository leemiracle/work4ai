<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/ps3recomp · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/CUSTOM_MODULES.md](docs/CUSTOM_MODULES.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/MODULE_STATUS.md](docs/MODULE_STATUS.md)
- [docs/NID_SYSTEM.md](docs/NID_SYSTEM.md)
- [docs/PLATFORM_ABSTRACTION.md](docs/PLATFORM_ABSTRACTION.md)
- [docs/RUNTIME.md](docs/RUNTIME.md)
- [docs/SYSCALLS.md](docs/SYSCALLS.md)
- [include/ps3emu/error_codes.h](include/ps3emu/error_codes.h)
- [include/ps3emu/ps3types.h](include/ps3emu/ps3types.h)
- [include/ps3emu/spu_fallback.h](include/ps3emu/spu_fallback.h)
- [libs/sync/cellSync2.c](libs/sync/cellSync2.c)
- [libs/video/rsx_commands.c](libs/video/rsx_commands.c)
- [libs/video/rsx_commands.h](libs/video/rsx_commands.h)
- [libs/video/rsx_d3d12_backend.c](libs/video/rsx_d3d12_backend.c)
- [libs/video/rsx_d3d12_backend.h](libs/video/rsx_d3d12_backend.h)
- [runtime/ppu/ppu_context.h](runtime/ppu/ppu_context.h)
- [runtime/spu/spu_context.h](runtime/spu/spu_context.h)
- [runtime/syscalls/lv2_register.c](runtime/syscalls/lv2_register.c)
- [runtime/syscalls/spu_fallback.c](runtime/syscalls/spu_fallback.c)
- [runtime/syscalls/sys_event.c](runtime/syscalls/sys_event.c)
- [runtime/syscalls/sys_event.h](runtime/syscalls/sys_event.h)
- [tools/ppu_disasm.py](tools/ppu_disasm.py)
- [tools/ppu_lifter.py](tools/ppu_lifter.py)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts used within the `ps3recomp` project. It aims to provide an onboarding engineer with a comprehensive understanding of the terminology, linking concepts to their implementation in the codebase.

## Core Concepts

### Static Recompilation
The process of translating a program written for one CPU architecture (e.g., PS3's PowerPC) into an equivalent program for another CPU architecture (e.g., x86-64) *ahead of time*, before execution. This differs from dynamic recompilation (JIT) used by emulators, which translates code at runtime. `ps3recomp` translates PS3 binaries into C/C++ source code, which is then compiled by a standard host compiler. [README.md:10-15]()

### PPU (PowerPC Processor Unit)
The main CPU of the PlayStation 3, a 64-bit PowerPC processor. It handles the operating system, game logic, and coordinates with the SPUs. `ps3recomp` includes tools to disassemble and lift PPU instructions into C code. [README.md:40-41]()

### SPU (Synergistic Processor Unit)
Specialized 128-bit SIMD vector processors within the Cell Broadband Engine. The PS3 has six usable SPUs, each with its own 256KB local store and explicit DMA engine. Handling SPUs is a significant challenge due to their proprietary ISA and unique memory model. `ps3recomp` provides an SPU lifter and a PPU-fallback mechanism for SPU workloads. [README.md:42-43]()

### HLE (High-Level Emulation)
The technique of replacing low-level, hardware-specific functions (like PS3 system calls or GPU commands) with equivalent, higher-level implementations on the host system. This avoids direct emulation of hardware and improves performance. `ps3recomp` extensively uses HLE for PS3 system modules (e.g., `cellAudio`, `cellPad`). [README.md:89-90]()

### NID (Name ID)
A 32-bit hash used by the PS3 for dynamic linking, replacing traditional symbol names. When a PS3 binary imports a function, it refers to it by its NID, not its string name. `ps3recomp` includes a NID system for resolving these IDs to host function pointers. [docs/FAQ.md:70-77](), [include/ps3emu/nid.h]()

### LV2 Kernel
The proprietary operating system layer of the PS3, providing system services through a set of ~300+ system calls. `ps3recomp` implements HLE for many LV2 syscalls to provide essential OS functionality to recompiled games. [README.md:44-45]()

### RSX (Reality Synthesizer)
The GPU of the PlayStation 3, an NV47-class NVIDIA GPU. Games interact with the RSX by writing commands to a command buffer via `cellGcmSys`. `ps3recomp` aims to translate these commands into host graphics API calls (e.g., D3D12, Vulkan). [README.md:91-92]()

## Tools and Pipeline

### `ppu_disasm.py`
A Python script that disassembles PowerPC 64-bit instructions from PS3 binaries. It decodes fixed-width, big-endian instructions, including integer, floating-point, VMX/AltiVec, and branch operations. It also includes logic for detecting function boundaries. [tools/ppu_disasm.py:1-11]()

### `ppu_lifter.py`
A Python script that translates (lifts) PowerPC 64-bit disassembly into C code. Each original PPU function is emitted as a C function taking a `ppu_context*` parameter, manipulating the context struct (GPRs, FPRs, CR, LR, CTR, etc.) and using memory helper functions. [tools/ppu_lifter.py:1-8]()

### `spu_lifter.py`
A Python script responsible for translating SPU assembly into C code. It handles the unique SPU ISA, local store memory model, and MFC DMA operations. [README.md:58]()

### `elf_parser.py`
A Python script that parses PS3 ELF, SELF, and PRX binaries. It extracts segments, import/export tables, and other metadata crucial for the recompilation process. [README.md:54]()

### `prx_analyzer.py`
Analyzes PRX (PS3 executable/library) binaries to understand their import/export dependencies and assess HLE coverage. [README.md:62]()

### `nid_database.py`
A tool for resolving and computing NIDs (Name IDs) from function names. [README.md:63]()

### `generate_stubs.py`
Automatically generates HLE stubs for PS3 system modules based on information from RPCS3's module system. [README.md:65]()

## Runtime Components

### `ppu_context`
A C struct defined in `runtime/ppu/ppu_context.h` that represents the entire PPU register file and execution state. This includes general-purpose registers (`gpr`), floating-point registers (`fpr`), VMX/AltiVec vector registers (`vr`), condition register (`cr`), link register (`lr`), count register (`ctr`), fixed-point exception register (`xer`), vector status/control register (`vscr`), FP status/control register (`fpscr`), program counter (`pc`), current instruction address (`cia`), and atomic reservation state. Lifted PPU code operates directly on this struct. [tools/ppu_lifter.py:51-66]()

```mermaid
graph TD
    subgraph "PPU Context (ppu_context)"
        direction LR
        GPRs["gpr[32] (uint64_t)"]
        FPRs["fpr[32] (double)"]
        VRs["vr[32] (ppu_vr)"]
        CR["cr (uint32_t)"]
        LR["lr (uint64_t)"]
        CTR["ctr (uint64_t)"]
        XER["xer (uint64_t)"]
        VSCR["vscr (uint32_t)"]
        FPSCR["fpscr (uint32_t)"]
        PC["pc (uint64_t)"]
        CIA["cia (uint64_t)"]
        ReserveAddr["reserve_addr (uint64_t)"]
        ReserveValue["reserve_value (uint32_t)"]
        ThreadID["thread_id (uint32_t)"]
    end

    subgraph "Memory Access Helpers"
        vm_read8["vm_read8(addr)"]
        vm_read16["vm_read16(addr)"]
        vm_read32["vm_read32(addr)"]
        vm_read64["vm_read64(addr)"]
        vm_write8["vm_write8(addr, val)"]
        vm_write16["vm_write16(addr, val)"]
        vm_write32["vm_write32(addr, val)"]
        vm_write64["vm_write64(addr, val)"]
    end

    subgraph "Syscall Handler"
        lv2_syscall["lv2_syscall(ctx)"]
    end

    LiftedCode["Lifted PPU C Code"] --> GPRs
    LiftedCode --> FPRs
    LiftedCode --> VRs
    LiftedCode --> CR
    LiftedCode --> LR
    LiftedCode --> CTR
    LiftedCode --> XER
    LiftedCode --> VSCR
    LiftedCode --> FPSCR
    LiftedCode --> PC
    LiftedCode --> CIA
    LiftedCode --> ReserveAddr
    LiftedCode --> ReserveValue
    LiftedCode --> ThreadID
    LiftedCode --> vm_read8
    LiftedCode --> vm_read16
    LiftedCode --> vm_read32
    LiftedCode --> vm_read64
    LiftedCode --> vm_write8
    LiftedCode --> vm_write16
    LiftedCode --> vm_write32
    LiftedCode --> vm_write64
    LiftedCode --> lv2_syscall
    lv2_syscall --> GPRs
    lv2_syscall --> ThreadID
```
**Diagram 1: PPU Execution Context and Interactions**
Sources: [tools/ppu_lifter.py:51-66](), [tools/ppu_lifter.py:72-79](), [tools/ppu_lifter.py:87-88]()

### `spu_context`
A C struct defined in `runtime/spu/spu_context.h` that holds the execution state for an SPU thread. This includes its 128 general-purpose registers (each 128-bit), a pointer to its 256KB local store, and state related to MFC channels and mailboxes. [README.md:73]()

### `vm_base`
A global `uint8_t*` pointer that points to the base address of the emulated 4GB PS3 virtual memory space on the host. All guest memory accesses are translated relative to `vm_base`. It is declared `extern` in the runtime and must be defined by the game project. [tools/ppu_lifter.py:132](), [docs/FAQ.md:98-101]()

### `lv2_syscall_table`
A dispatch table that maps PS3 LV2 syscall numbers to their corresponding HLE handler functions implemented in C. When recompiled PPU code executes a `sc` (syscall) instruction, the `lv2_syscall` function uses this table to call the appropriate host handler. [README.md:87](), [runtime/syscalls/lv2_register.c:13]()

### `ps3_indirect_call`
A function implemented by the game project that handles indirect calls (e.g., `bctrl`, `bctr`) in recompiled PPU code. It looks up the guest address in the `CTR` register via a hash table and calls the corresponding host function, also handling OPD (Out-of-line Procedure Descriptor) resolution. [tools/ppu_lifter.py:137-140]()

### `g_trampoline_fn`
A thread-local function pointer (`__declspec(thread) void (*g_trampoline_fn)(void*)`) used for handling cross-fragment branches in recompiled PPU code. When a branch targets a different "fragment" (a generated C function representing a portion of the original PPU function), this pointer is set, and the `DRAIN_TRAMPOLINE` macro ensures the target function is called iteratively. [tools/ppu_lifter.py:143-151]()

### `spu_ppu_fallback_fn`
A function pointer type (`typedef int32_t (*spu_ppu_fallback_fn)(uint32_t tid, uint32_t args_ea, uint32_t args_size, void* user);`) used to register PPU-side fallback handlers for SPU jobs. Since `ps3recomp` does not execute SPU code directly, this mechanism allows games to provide host-side implementations for critical SPU tasks (e.g., decompression, audio mixing) that produce results the PPU expects. [include/ps3emu/spu_fallback.h:57-58]()

### `sys_event_queue_info`
A struct (`sys_event_queue_info`) that represents an emulated PS3 event queue. It contains a circular buffer (`buffer`), capacity, head/tail pointers, and synchronization primitives (e.g., `CRITICAL_SECTION`/`pthread_mutex_t`, `CONDITION_VARIABLE`/`pthread_cond_t`) for thread-safe access. [runtime/syscalls/sys_event.h:48-70]()

### `sys_event_port_info`
A struct (`sys_event_port_info`) representing an emulated PS3 event port, which can be connected to an event queue to send events. [runtime/syscalls/sys_event.h:82-87]()

### `sys_event_flag_info`
A struct (`sys_event_flag_info`) representing an emulated PS3 event flag, used for 64-bit flag-based synchronization between threads. It includes a `pattern` field for the flag word and synchronization primitives. [runtime/syscalls/sys_event.h:101-116]()

## Graphics (RSX)

### `rsx_state`
A C struct (`rsx_state`) defined in `libs/video/rsx_commands.h` that tracks the current state of the RSX GPU. This includes surface configurations (render targets, depth buffer), viewport, scissor, blend, depth/stencil, cull, color mask, alpha test, texture units, vertex attributes, and shader programs. As NV47xx methods are processed, this state is updated. [libs/video/rsx_commands.h:176-200]()

### NV47xx Methods
Specific GPU commands (e.g., `NV4097_SET_SURFACE_FORMAT`, `NV4097_DRAW_ARRAYS`) that games write to the RSX command buffer. These methods control various aspects of the GPU pipeline. `ps3recomp` intercepts and processes these methods to update the `rsx_state` and dispatch to the host graphics backend. [libs/video/rsx_commands.h:40-144]()

```mermaid
graph TD
    GameCode["PS3 Game Code (PPU)"] --> cellGcmSys["cellGcmSys (HLE)"]
    cellGcmSys --> RSXCommandBuffer["RSX Command Buffer (Guest Memory)"]

    subgraph "RSX Command Processor (rsx_process_commands)"
        direction LR
        RSXCommandBuffer --> ParseHeader["Parse Command Header"]
        ParseHeader --> DispatchMethod["Dispatch to Method Handler"]
        DispatchMethod --> UpdateRSXState["Update rsx_state struct"]
        UpdateRSXState --> CallBackend["Call Host Graphics Backend (e.g., D3D12)"]
    end

    UpdateRSXState -- "rsx_state (libs/video/rsx_commands.h)" --> HostGraphicsBackend["Host Graphics Backend (e.g., rsx_d3d12_backend.c)"]
    HostGraphicsBackend --> HostGPU["Host GPU (D3D12, Vulkan)"]

    classDef structStyle fill:#f9f,stroke:#333,stroke-width:2px;
    class rsx_state structStyle;
```
**Diagram 2: RSX Command Processing Pipeline**
Sources: [libs/video/rsx_commands.h:14-19](), [libs/video/rsx_commands.h:176-200](), [libs/video/rsx_commands.c:95-154](), [libs/video/rsx_d3d12_backend.c]()

### `rsx_backend`
An interface (`rsx_backend` struct) that defines functions for a host graphics API (e.g., D3D12, Vulkan) to implement. The RSX command processor (`rsx_commands.c`) calls these functions to perform actual rendering operations on the host GPU. [libs/video/rsx_commands.c:25-30]()

### `D3D12State`
A struct (`D3D12State`) in `libs/video/rsx_d3d12_backend.c` that encapsulates all internal state for the D3D12 rendering backend. This includes the D3D12 device, command queue, swap chain, descriptor heaps, render targets, command allocators, pipeline states, and synchronization objects. [libs/video/rsx_d3d12_backend.c:61-120]()

## Other Terms

### `CELL_OK`
A common return value (typically 0) from PS3 system calls, indicating successful execution. HLE stubs often return `CELL_OK` for unimplemented or non-critical functions. [include/ps3emu/error_codes.h](), [docs/FAQ.md:126]()

### `_bigobj`
A compiler flag (specific to MSVC) required when compiling very large C/C++ source files that exceed the default limit of 65,536 sections. This is often necessary for generated C code from the PPU lifter. [docs/FAQ.md:103-106]()

### `extern "C"`
A C++ linkage specification used to ensure that C++ code can correctly link with C functions. It prevents name mangling, which is crucial for `ps3recomp`'s public API headers when included in C++ game projects. [docs/FAQ.md:111-115]()

Sources: [tools/ppu_lifter.py:1-8](), [tools/ppu_lifter.py:51-66](), [tools/ppu_lifter.py:72-79](), [tools/ppu_lifter.py:87-88](), [tools/ppu_lifter.py:132](), [tools/ppu_lifter.py:137-140](), [tools/ppu_lifter.py:143-151](), [README.md:10-15](), [README.md:40-45](), [README.md:54](), [README.md:58](), [README.md:62-63](), [README.md:65](), [README.md:73](), [README.md:87](), [README.md:89-92](), [include/ps3emu/error_codes.h](), [include/ps3emu/nid.h](), [include/ps3emu/spu_fallback.h:57-58](), [libs/video/rsx_commands.h:14-19](), [libs/video/rsx_commands.h:40-144](), [libs/video/rsx_commands.h:176-200](), [libs/video/rsx_commands.c:25-30](), [libs/video/rsx_commands.c:95-154](), [libs/video/rsx_d3d12_backend.c](), [libs/video/rsx_d3d12_backend.c:61-120](), [runtime/syscalls/lv2_register.c:13](), [runtime/syscalls/sys_event.h:48-70](), [runtime/syscalls/sys_event.h:82-87](), [runtime/syscalls/sys_event.h:101-116](), [docs/FAQ.md:70-77](), [docs/FAQ.md:98-101](), [docs/FAQ.md:103-106](), [docs/FAQ.md:111-115](), [docs/FAQ.md:126]()