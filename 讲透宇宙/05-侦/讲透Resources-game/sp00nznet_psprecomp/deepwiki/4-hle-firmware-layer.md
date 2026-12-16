<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/psprecomp · page 4 HLE Firmware Layer · fetched 2026-11-16 -->

# HLE Firmware Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/psprecomp/hle.h](include/psprecomp/hle.h)
- [src/hle/hle.c](src/hle/hle.c)
- [src/hle/power.c](src/hle/power.c)
- [src/hle/sysmem.c](src/hle/sysmem.c)

</details>



## Purpose and Scope

The High-Level Emulation (HLE) firmware layer provides software implementations of PSP OS services, modules, and kernel primitives. Because a statically recompiled game runs directly on host CPU hardware, it does not interact with physical PSP hardware; instead, it relies on an import table of function stubs identified by **NIDs** (the first four bytes of the SHA-1 hash of the function name) `[include/psprecomp/hle.h:1-17]()`. 

The `src/hle` directory and `include/psprecomp/hle.h` define the dispatch structures, argument unpacking mechanisms, and subsystem registration APIs that back these firmware calls. For detailed information on specific subsystems, refer to the child pages linked below.

```mermaid
graph TD
    subgraph "Code Entity Space"
        HLE_H[include/psprecomp/hle.h] --> HLE_C[src/hle/hle.c]
        HLE_C --> SYSMEM[src/hle/sysmem.c]
        HLE_C --> POWER[src/hle/power.c]
        HLE_C --> DISPATCH[psp_hle_call]
        SYSMEM --> ALLOC[psp_sysmem_alloc]
        POWER --> POWREG[hle_PowerRegisterCallback]
    end

    subgraph "Natural Language Space"
        API["NID Registration"] --> HLE_C
        MEM["User Memory Allocator"] --> SYSMEM
        PWR["Power Callback Slots"] --> POWER
    end
```
Sources: `include/psprecomp/hle.h:1-169()`, `src/hle/hle.c:1-161()`, `src/hle/sysmem.c:1-56()`, `src/hle/power.c:96-101()`

---

## 4.1 HLE Dispatch and Calling Convention

The HLE dispatch mechanism maps incoming NIDs to native C handler functions via `psp_hle_register()` and executes them through `psp_hle_call()` `[include/psprecomp/hle.h:35-41]()`. Functions use the MIPS o32 calling convention adapted for HLE: arguments are fetched using `psp_arg(n)` (which handles register arguments in `$a0`-`$a3`, extended arguments in `$t0`-`$t3`, and stack spills), and return values are set using `psp_ret(v)` `[include/psprecomp/hle.h:15-106]()`.

This subsystem also tracks unimplemented NIDs, records zero-returning call history to aid debugging wild pointers, and maintains execution statistics `[include/psprecomp/hle.h:43-74()`, `src/hle/hle.c:131-161]()`.

For details, see [HLE Dispatch and Calling Convention](#4.1).

```mermaid
graph TD
    subgraph "Code Entity Space"
        CALL[psp_hle_call] --> FIND[Search g_entry Table]
        FIND -->|Found| EXEC[Invoke psp_hle_fn]
        FIND -->|Not Found| UNIMPL[Log Unimplemented NID]
        EXEC --> RET[psp_ret]
    end

    subgraph "Natural Language Space"
        GuestCall["Guest Import Stub"] --> CALL
        Diagnostics["Zero-Return History & Stats"] --> UNIMPL
    end
```
Sources: `include/psprecomp/hle.h:31-74()`, `src/hle/hle.c:23-161()`

---

## 4.2 Memory and Power Subsystems

Memory allocation is managed by `SysMemUserForUser`, offering placement policies (`PSP_SMEM_Low`, `PSP_SMEM_High`, `PSP_SMEM_Addr`, etc.) with 256-byte granularity blocks tied to unique UIDs `[src/hle/sysmem.c:1-128]()`. The power subsystem (`scePower`) manages callback registration slots for events such as battery status or power state transitions `[src/hle/power.c:1-101]()`.

For details, see [Memory and Power Subsystems](#4.2).

Sources: `src/hle/sysmem.c:1-194()`, `src/hle/power.c:1-102()`

---

## 4.3 Thread Manager and Scheduling

`ThreadManForUser` handles PSP multithreading primitives, including threads, semaphores, event flags, variable pool memory (VPLs), and callbacks. It implements a baton handover model and supports an optional real-threads execution mode `[include/psprecomp/hle.h]()`.

For details, see [Thread Manager and Scheduling](#4.3).

Sources: `include/psprecomp/hle.h:1-169()`

---

## 4.4 Interrupts and Misc Services

The interrupt manager (`intrman`) handles sub-interrupt handlers and tick dispatch. Miscellaneous services include control pad input (`sceCtrl`), standard I/O, utility modules, and process exit handling `[include/psprecomp/hle.h:162-169]()`.

For details, see [Interrupts and Misc Services](#4.4).

Sources: `include/psprecomp/hle.h:162-169()`

---

## 4.5 Graphics: GE, Display and Renderer

The graphics subsystem handles Graphics Engine (GE) display list decoding, hardware rasterization, texture management (including CLUT and DXT compression formats), framebuffer management, and host rendering backends `[include/psprecomp/hle.h:138-155]()`.

For details, see [Graphics: GE, Display and Renderer](#4.5).

Sources: `include/psprecomp/hle.h:138-155()`

---

## 4.6 Audio and File I/O

Audio services (`sceSasCore`) process ADPCM audio voices and mixing, while file I/O (`iofilemgr`) manages virtual file system rooting, file descriptors, and stream operations `[include/psprecomp/hle.h:156-167]()`.

For details, see [Audio and File I/O](#4.6).

Sources: `include/psprecomp/hle.h:156-167()`

---

