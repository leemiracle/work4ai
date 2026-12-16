<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/psprecomp · page 3 Runtime Library · fetched 2026-11-16 -->

# Runtime Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/psprecomp/recomp_rt.h](include/psprecomp/recomp_rt.h)
- [src/cpu.c](src/cpu.c)
- [src/traps.c](src/traps.c)

</details>



The runtime library (`src/` and `include/psprecomp/`) provides the execution environment for recompiled PSP Allegrex binaries. While the static recompiler translates MIPS instructions into C blocks, the runtime supplies the supporting hardware state, memory subsystem, dispatch mechanism, vector unit (VFPU) operations, and OS integration layers. 

```mermaid
graph TD
    subgraph "Generated Code"
        C["Translation Units (*_funcs.c)"]
    end
    subgraph "Runtime Library (src/)"
        CPU["CPU State & Helpers\ncpu.c / recomp_rt.h"]
        MEM["Memory Model\nmem.h"]
        DISP["Dispatch Table\ndispatch.h"]
        VFPU["VFPU Runtime\nvfpu.h"]
        MOD["Module & Window\nmodule.c"]
    end
    C -->|Reads/Writes| CPU
    C -->|Loads/Stores| MEM
    C -->|Basic Block Jumps| DISP
    C -->|Vector Ops| VFPU
    MOD -->|Initializes| CPU
    MOD -->|Loads| C

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: `include/psprecomp/recomp_rt.h:1-169`, `src/cpu.c:1-22`, `src/traps.c:1-66`

---

## 3.1 CPU State and Semantic Helpers

The CPU state represents the Allegrex register file, including 32 general-purpose registers, the `HI`/`LO` multiplier-quotient registers, and execution context flags [src/cpu.c:7-14](). Semantic helpers (`include/psprecomp/recomp_rt.h`) implement complex MIPS instructions that cannot be expressed as a single inline C operator, such as trapping arithmetic, division edge cases, unaligned memory accesses, and bitfield extractions (`psp_clz`, `psp_ext`, `psp_ins`) [include/psprecomp/recomp_rt.h:1-169](). 

Trap handlers (`src/traps.c`) intercept unhandled syscalls (`psp_syscall`) and unimplemented instructions (`psp_unimplemented`), providing frequency-capped logging to diagnose bring-up progress without flooding output streams [src/traps.c:38-54]().

For details, see [CPU State and Semantic Helpers](#3.1).

Sources: `include/psprecomp/recomp_rt.h:1-169`, `src/cpu.c:1-22`, `src/traps.c:1-66`

---

## 3.2 Memory Model

The memory subsystem maps the PSP's 32-bit virtual address space to host memory, handling segment translation for scratchpad RAM, video RAM (VRAM), and main application RAM. It manages cache-mirror collapse, ensuring that accesses to mirrored memory aliases correctly resolve to the underlying physical buffers, and provides debugging watches and auditing hooks for memory safety.

For details, see [Memory Model](#3.2).

Sources: `include/psprecomp/recomp_rt.h:1-18`

---

## 3.3 Dispatch and Tracing

Because recompiled translation units cannot easily perform direct indirect jumps across separate C compilation units without symbol resolution overhead, control flow relies on `psp_dispatch`. This hash-table-based dispatcher resolves guest PC addresses to host function pointers, managing execution budgets, cache-miss handlers, and shadow stack instrumentation to ensure proper call-return balance.

For details, see [Dispatch and Tracing](#3.3).

Sources: `include/psprecomp/recomp_rt.h:1-169`

---

## 3.4 VFPU Runtime

The vector floating-point unit (VFPU) runtime implements the PSP's specialized 32x32 vector register file, matrix multiplication primitives, vector prefixes, and data-type conversions. It encapsulates vector instructions that require complex state tracking across transformation matrices and transfer instructions.

For details, see [VFPU Runtime](#3.4).

Sources: `include/psprecomp/recomp_rt.h:20-20`

---

## 3.5 Module Loading, Constructors and Window

Module management (`src/module.c`) handles the initialization of recompiled PRX modules, execution of static constructors (`ctors`), and setup of the host window context and input event polling. It bridges the guest application environment with the host window system.

For details, see [Module Loading, Constructors and Window](#3.5).

Sources: `src/cpu.c:16-22`, `src/traps.c:60-65`

---

