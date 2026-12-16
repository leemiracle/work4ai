<!-- source: DeepWiki mcp.deepwiki.com · repo unicorn-engine/unicorn · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/dotnet/UnicornEngine/Const/Common.fs](bindings/dotnet/UnicornEngine/Const/Common.fs)
- [bindings/go/unicorn/unicorn_const.go](bindings/go/unicorn/unicorn_const.go)
- [bindings/java/src/main/java/unicorn/UnicornConst.java](bindings/java/src/main/java/unicorn/UnicornConst.java)
- [bindings/pascal/unicorn/UnicornConst.pas](bindings/pascal/unicorn/UnicornConst.pas)
- [bindings/python/unicorn/unicorn_const.py](bindings/python/unicorn/unicorn_const.py)
- [bindings/ruby/unicorn_gem/lib/unicorn_engine/unicorn_const.rb](bindings/ruby/unicorn_gem/lib/unicorn_engine/unicorn_const.rb)
- [bindings/zig/unicorn/sparc_const.zig](bindings/zig/unicorn/sparc_const.zig)
- [bindings/zig/unicorn/unicorn_const.zig](bindings/zig/unicorn/unicorn_const.zig)
- [include/uc_priv.h](include/uc_priv.h)
- [include/unicorn/unicorn.h](include/unicorn/unicorn.h)
- [msvc/config-host.h](msvc/config-host.h)
- [qemu/aarch64.h](qemu/aarch64.h)
- [qemu/accel/tcg/translate-all.c](qemu/accel/tcg/translate-all.c)
- [qemu/arm.h](qemu/arm.h)
- [qemu/configure](qemu/configure)
- [qemu/fpu/softfloat.c](qemu/fpu/softfloat.c)
- [qemu/include/exec/memory.h](qemu/include/exec/memory.h)
- [qemu/include/fpu/softfloat.h](qemu/include/fpu/softfloat.h)
- [qemu/include/tcg/tcg-apple-jit.h](qemu/include/tcg/tcg-apple-jit.h)
- [qemu/include/tcg/tcg.h](qemu/include/tcg/tcg.h)
- [qemu/m68k.h](qemu/m68k.h)
- [qemu/mips.h](qemu/mips.h)
- [qemu/mips64.h](qemu/mips64.h)
- [qemu/mips64el.h](qemu/mips64el.h)
- [qemu/mipsel.h](qemu/mipsel.h)
- [qemu/softmmu/cpus.c](qemu/softmmu/cpus.c)
- [qemu/sparc.h](qemu/sparc.h)
- [qemu/sparc64.h](qemu/sparc64.h)
- [qemu/target/arm/arm_ldst.h](qemu/target/arm/arm_ldst.h)
- [qemu/target/arm/cpu.h](qemu/target/arm/cpu.h)
- [qemu/target/arm/helper.c](qemu/target/arm/helper.c)
- [qemu/target/arm/unicorn_arm.c](qemu/target/arm/unicorn_arm.c)
- [qemu/tcg/optimize.c](qemu/tcg/optimize.c)
- [qemu/tcg/tcg.c](qemu/tcg/tcg.c)
- [qemu/unicorn_common.h](qemu/unicorn_common.h)
- [qemu/x86_64.h](qemu/x86_64.h)
- [samples/sample_all.sh](samples/sample_all.sh)
- [samples/sample_ctl.c](samples/sample_ctl.c)
- [samples/sample_mmu.c](samples/sample_mmu.c)
- [tests/unit/test_arm.c](tests/unit/test_arm.c)
- [tests/unit/test_ctl.c](tests/unit/test_ctl.c)
- [tests/unit/test_mem.c](tests/unit/test_mem.c)
- [tests/unit/test_x86.c](tests/unit/test_x86.c)
- [uc.c](uc.c)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Unicorn Engine. It serves as a technical reference for engineers to understand the mapping between abstract emulation concepts and their concrete implementations in the source code.

## Core Engine Terms

### uc_engine
The primary handle for a Unicorn emulator instance. It is an opaque pointer to a `struct uc_struct` which maintains the entire state of the emulation, including the virtual CPU, memory maps, hooks, and architecture-specific configurations.
*   **Definition**: [include/unicorn/unicorn.h:24-25]()
*   **Implementation**: `struct uc_struct` is defined in [include/uc_priv.h:243-392]()

### TCG (Tiny Code Generator)
The JIT (Just-In-Time) compilation backend inherited and modified from QEMU. It translates guest machine instructions (e.g., x86, ARM) into host machine instructions.
*   **Core Implementation**: [qemu/tcg/tcg.c:1-24]()
*   **Optimization Layer**: [qemu/tcg/optimize.c:1-20]()
*   **Buffer Management**: Controlled via `uc_ctl` with `UC_CTL_TCG_BUFFER_SIZE` [include/unicorn/unicorn.h:873-874]()

### Translation Block (TB)
A basic block of guest code translated by TCG as a single unit. TBs are cached to improve performance.
*   **Definition**: `struct TranslationBlock` [qemu/include/exec/exec-all.h]() (referenced in [include/uc_priv.h:51]())
*   **Lifecycle**: Managed in [qemu/accel/tcg/translate-all.c:1-32]()
*   **Invalidation**: Handled by `uc_invalidate_tb` [uc.c:94-100]()

### Hook (uc_hook)
A mechanism to intercept and monitor emulation events (memory R/W, code execution, interrupts). Hooks are stored in linked lists within the `uc_engine` and triggered during the TCG execution loop.
*   **Data Structure**: `struct hook` [include/uc_priv.h:160-173]()
*   **Management**: Functions `hook_insert`, `hook_append`, and `hook_delete` [uc.c:76-112]()

---

## Memory Management Jargon

### SoftMMU
A software-implemented Memory Management Unit. Unicorn uses this to simulate complex memory behaviors (permissions, TLB, MMIO) without requiring hardware-level virtualization.
*   **TLB Flushing**: `uc_tcg_flush_tlb` [include/uc_priv.h:145-146]()
*   **Implementation**: Core logic resides in [qemu/accel/tcg/cputlb.c]() (referenced via `uc->uc_tcg_flush_tlb` in [include/uc_priv.h:145-146]())

### MMIO (Memory Mapped I/O)
Memory regions that, when accessed, trigger user-defined C callbacks instead of reading/writing to a raw buffer.
*   **Mapping API**: `uc_mmio_map` [uc.c:744-754]()
*   **Callback Structure**: `mmio_cbs` [include/uc_priv.h:54-60]()

### FlatView / AddressSpace
Internal QEMU structures used to represent the memory hierarchy. A `FlatView` is a "flattened" representation of all `MemoryRegion`s visible to the CPU.
*   **Internal References**: [include/uc_priv.h:117-119]()
*   **Memory Mapping**: `uc_mem_map` eventually updates these structures [uc.c:643-653]()

---

## Domain Concepts and Flow

### Natural Language to Code Entity Mapping

The following diagram bridges high-level emulation requests to the internal function pointers maintained in `uc_priv.h`.

**Emulation Control Flow**
```mermaid
graph TD
    "User Application" -- "uc_emu_start()" --> A["uc.c: uc_emu_start()"]
    A -- "Setup JIT State" --> B["uc.c: save_jit_state()"]
    B -- "Execute Loop" --> C["qemu/softmmu/cpus.c: tcg_cpu_exec()"]
    C -- "Lookup TB" --> D["qemu/accel/tcg/cpu-exec.c: tb_find()"]
    D -- "Not Found?" --> E["qemu/accel/tcg/translate-all.c: tb_gen_code()"]
    E -- "JIT Compile" --> F["qemu/tcg/tcg.c: tcg_gen_code()"]
    F -- "Run Native Code" --> G["Host CPU Execution"]
    G -- "Memory Access Hook?" --> H["uc.c: hook_mem_read/write"]
```
*Sources: [uc.c:40-48](), [uc.c:543-550](), [include/uc_priv.h:149-154]()*

**Memory Mapping Hierarchy**
```mermaid
graph LR
    subgraph "Public API Space"
        API["uc_mem_map()"]
    end

    subgraph "Internal Engine Space (uc_struct)"
        UC["uc_engine (uc_priv.h)"]
        UC_MAP["uc->uc_memory_map"]
    end

    subgraph "QEMU Backend Space"
        MR["MemoryRegion (memory.h)"]
        AS["AddressSpace"]
        FV["FlatView"]
    end

    API --> UC_MAP
    UC_MAP --> MR
    MR --> AS
    AS --> FV
```
*Sources: [uc.c:643-653](), [include/uc_priv.h:104-113](), [include/uc_priv.h:117-119]()*

---

## Technical Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **PC** | Program Counter | The register holding the address of the current instruction. | `uc_get_pc_t` [include/uc_priv.h:102]() |
| **TB** | Translation Block | A sequence of instructions translated by the JIT. | `struct TranslationBlock` [include/uc_priv.h:51]() |
| **TLB** | Translation Lookaside Buffer | A cache used to speed up virtual-to-physical address translation. | `uc_tcg_flush_tlb` [include/uc_priv.h:146]() |
| **MMIO** | Memory Mapped I/O | I/O operations performed via memory access. | `uc_memory_map_io_t` [include/uc_priv.h:124-130]() |
| **COW** | Copy On Write | Optimization where memory is shared until modified. | `uc_mem_cow_t` [include/uc_priv.h:89-91]() |
| **LEB128** | Little Endian Base 128 | Variable-length code compression used in TB metadata. | `encode_sleb128` [qemu/accel/tcg/translate-all.c:189-205]() |

---

## Internal Control Macros

### UC_INIT
A macro used to ensure the engine is initialized before performing operations. It handles JIT state protection for Apple Silicon (M1/M2).
*   **Definition**: [uc.c:247-251]()
*   **JIT Protection**: `save_jit_state` [uc.c:40-48]()

### UNICORN_EXPORT
A macro used to define the visibility of API functions for shared libraries (DLLs on Windows, SO on Linux).
*   **Definition**: [include/unicorn/unicorn.h:46-60]()

### UNICORN_ARCH_POSTFIX
Used during the build process to namespace QEMU symbols to avoid collisions between different architecture backends.
*   **Logic**: Handled in the build system and referenced in [qemu/unicorn_common.h]() (referenced in [uc.c:19-28]())

---
**Sources:**
*   [uc.c:1-251]()
*   [include/unicorn/unicorn.h:1-196]()
*   [include/uc_priv.h:1-173]()
*   [qemu/accel/tcg/translate-all.c:1-205]()
*   [qemu/tcg/tcg.c:1-156]()