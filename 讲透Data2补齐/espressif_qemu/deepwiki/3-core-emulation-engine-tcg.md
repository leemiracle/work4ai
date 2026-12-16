<!-- source: DeepWiki mcp.deepwiki.com · repo espressif/qemu · page 3 Core Emulation Engine (TCG) · fetched 2026-11-24 -->

# Core Emulation Engine (TCG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [accel/tcg/atomic_common.c.inc](accel/tcg/atomic_common.c.inc)
- [accel/tcg/atomic_template.h](accel/tcg/atomic_template.h)
- [accel/tcg/cpu-exec-common.c](accel/tcg/cpu-exec-common.c)
- [accel/tcg/cpu-exec.c](accel/tcg/cpu-exec.c)
- [accel/tcg/cputlb.c](accel/tcg/cputlb.c)
- [accel/tcg/internal-common.h](accel/tcg/internal-common.h)
- [accel/tcg/internal-target.h](accel/tcg/internal-target.h)
- [accel/tcg/ldst_common.c.inc](accel/tcg/ldst_common.c.inc)
- [accel/tcg/meson.build](accel/tcg/meson.build)
- [accel/tcg/monitor.c](accel/tcg/monitor.c)
- [accel/tcg/tb-maint.c](accel/tcg/tb-maint.c)
- [accel/tcg/tcg-all.c](accel/tcg/tcg-all.c)
- [accel/tcg/tcg-runtime.c](accel/tcg/tcg-runtime.c)
- [accel/tcg/translate-all.c](accel/tcg/translate-all.c)
- [accel/tcg/translator.c](accel/tcg/translator.c)
- [accel/tcg/user-exec.c](accel/tcg/user-exec.c)
- [hw/remote/iommu.c](hw/remote/iommu.c)
- [include/exec/cpu-all.h](include/exec/cpu-all.h)
- [include/exec/cpu-common.h](include/exec/cpu-common.h)
- [include/exec/cpu-defs.h](include/exec/cpu-defs.h)
- [include/exec/cpu_ldst.h](include/exec/cpu_ldst.h)
- [include/exec/cputlb.h](include/exec/cputlb.h)
- [include/exec/exec-all.h](include/exec/exec-all.h)
- [include/exec/memory-internal.h](include/exec/memory-internal.h)
- [include/exec/memory.h](include/exec/memory.h)
- [include/exec/ram_addr.h](include/exec/ram_addr.h)
- [include/exec/translate-all.h](include/exec/translate-all.h)
- [include/exec/translator.h](include/exec/translator.h)
- [include/hw/core/tcg-cpu-ops.h](include/hw/core/tcg-cpu-ops.h)
- [include/hw/remote/iommu.h](include/hw/remote/iommu.h)
- [include/qemu/mprotect.h](include/qemu/mprotect.h)
- [include/sysemu/dirtylimit.h](include/sysemu/dirtylimit.h)
- [include/tcg/tcg-ldst.h](include/tcg/tcg-ldst.h)
- [include/tcg/tcg-op-common.h](include/tcg/tcg-op-common.h)
- [include/tcg/tcg-op.h](include/tcg/tcg-op.h)
- [include/tcg/tcg-opc.h](include/tcg/tcg-opc.h)
- [include/tcg/tcg-temp-internal.h](include/tcg/tcg-temp-internal.h)
- [include/tcg/tcg.h](include/tcg/tcg.h)
- [tcg/optimize.c](tcg/optimize.c)
- [tcg/region.c](tcg/region.c)
- [tcg/tcg-internal.h](tcg/tcg-internal.h)
- [tcg/tcg-op-ldst.c](tcg/tcg-op-ldst.c)
- [tcg/tcg-op.c](tcg/tcg-op.c)
- [tcg/tcg.c](tcg/tcg.c)
- [tests/qtest/qmp-cmd-test.c](tests/qtest/qmp-cmd-test.c)

</details>



The Core Emulation Engine in QEMU is powered by the **Tiny Code Generator (TCG)**. TCG is a Just-In-Time (JIT) compiler that transforms guest instructions (e.g., Xtensa or RISC-V for Espressif SoCs) into an intermediate representation (IR), optimizes it, and finally generates native host machine code (e.g., x86_64 or AArch64) for execution. This mechanism allows QEMU to achieve high performance while remaining portable across different host architectures.

## Execution Loop and JIT Lifecycle

The execution of guest code is managed by a high-level loop that oscillates between looking up existing translations and generating new ones. The primary unit of translation is the `TranslationBlock` (TB), which typically represents a basic block of guest instructions ending in a jump or branch [include/exec/translation-block.h:37-100]().

### The Main Loop
The entry point for TCG execution is `cpu_exec`, which resides in `accel/tcg/cpu-exec.c`. This function handles:
1.  **Interrupt Checking**: Checking if asynchronous interrupts or exit requests are pending [accel/tcg/cpu-exec.c:147-170]().
2.  **TB Lookup**: Searching the `tb_jmp_cache` and the global hash table for a previously translated TB matching the current PC and CPU state [accel/tcg/cpu-exec.c:225-260]().
3.  **Translation**: If no TB is found, calling `tb_gen_code` to initiate the translation pipeline [accel/tcg/translate-all.c:280-350]().
4.  **Execution**: Jumping into the generated host code via `tcg_qemu_prologue` [tcg/tcg.c:66-68]().

### TCG Component Interaction
The following diagram illustrates how the core TCG components interact to transform guest instructions into executable host code.

**TCG Execution Flow**
```mermaid
graph TD
    subgraph "Guest Space"
        G_PC["Guest PC (vaddr)"]
    end

    subgraph "Core Execution Loop (cpu-exec.c)"
        LOOP["cpu_exec() Loop"]
        LOOKUP["tb_lookup()"]
        GEN["tb_gen_code()"]
    end

    subgraph "TCG Engine (tcg.c)"
        TRANS["Translator Front-end"]
        OPT["TCG Optimizer"]
        BACKEND["Host Code Generator"]
    end

    subgraph "Code Cache"
        TB["TranslationBlock (TB)"]
        H_CODE["Host Native Code"]
    end

    G_PC --> LOOP
    LOOP --> LOOKUP
    LOOKUP -- "Cache Miss" --> GEN
    LOOKUP -- "Cache Hit" --> TB
    GEN --> TRANS
    TRANS --> OPT
    OPT --> BACKEND
    BACKEND --> TB
    TB --> H_CODE
    H_CODE --> LOOP
```
Sources: [accel/tcg/cpu-exec.c:225-280](), [accel/tcg/translate-all.c:280-350](), [tcg/tcg.c:1-133]()

## Translation Pipeline

The translation pipeline is responsible for converting guest ISA opcodes into host-executable binary. This process is split into several stages to decouple the guest architecture from the host architecture.

1.  **Front-end (Disassembly)**: Target-specific code (e.g., `target/xtensa/translate.c`) uses the `translator_loop` to fetch guest bytes and emit TCG Intermediate Representation (IR) ops [accel/tcg/translator.c:75-140]().
2.  **Intermediate Representation (TCG Ops)**: The IR consists of `TCGOp` structures representing simple operations like additions, loads, and stores [include/tcg/tcg.h:205-215]().
3.  **Optimization**: The `tcg_optimize` pass performs constant folding, sign/zero mask tracking (`z_mask`, `s_mask`), and redundancy elimination [tcg/optimize.c:48-71]().
4.  **Back-end (Code Generation)**: Host-specific backends (e.g., `tcg/i386/tcg-target.c.inc`) convert the optimized IR into native host instructions [tcg/tcg.c:131-144]().

For a deep dive into the IR and backend logic, see **[TCG Translation Pipeline (#3.1)]**.

## Memory Subsystem and SoftMMU

Because the guest's memory layout and MMU behavior differ from the host's, TCG uses a **Software MMU (SoftMMU)** to intercept guest memory accesses.

*   **CPUTLB**: A per-CPU fast-path cache that maps guest virtual addresses to host addresses or IO handlers [accel/tcg/cputlb.c:92-148]().
*   **MemoryRegion**: A hierarchical tree representing the guest's physical memory map, including RAM, ROM, and MMIO peripherals [include/exec/memory.h:37-109]().
*   **AddressSpace**: High-level views of memory (e.g., `address_space_memory`) used to route transactions [include/exec/memory.h:123-130]().

When a memory access misses the TLB, TCG triggers a "slow-path" helper that performs a guest page table walk and updates the TLB [accel/tcg/cputlb.c:157-200]().

For details on physical memory management and the TLB, see **[SoftMMU and Memory Subsystem (#3.2)]**.

## CPU Target Implementations

QEMU supports multiple CPU architectures by implementing target-specific front-ends. For Espressif SoCs, two primary targets are utilized:

### Xtensa (ESP32 / ESP32-S3)
The Xtensa target handles the LX6 and LX7 cores. It includes support for Tensilica Instruction Extensions (TIE), which are used in the ESP32-S3 for accelerated operations. The core state is defined in `CPUXtensaState` [target/xtensa/cpu.h]().
For details, see **[Xtensa CPU Target (#3.3)]**.

### RISC-V (ESP32-C3)
The RISC-V target supports the RV32IMC core of the ESP32-C3. It leverages a `decodetree` based decoder and manages state via `CPURISCVState` [target/riscv/cpu.h]().
For details, see **[RISC-V CPU Target (#3.4)]**.

## Data Structures and Mapping
The following table maps conceptual engine components to their primary C implementations.

| Component | Code Entity | File Path |
| :--- | :--- | :--- |
| **JIT Context** | `TCGContext` | [include/tcg/tcg.h:614]() |
| **Translation Unit** | `TranslationBlock` | [include/exec/translation-block.h:37]() |
| **Intermediate Op** | `TCGOp` | [include/tcg/tcg.h:205]() |
| **Virtual CPU State** | `CPUState` | [include/hw/core/cpu.h:235]() |
| **TLB Entry** | `CPUTLBEntry` | [include/exec/tlb-common.h:28]() |
| **Memory Map Node** | `MemoryRegion` | [include/exec/memory.h:37]() |

**Bridge: System Logic to Code Entities**
```mermaid
classDiagram
    class CPUState {
        +CPUJumpCache tb_jmp_cache
        +CPUTLB neg_tlb
        +tcg_cflags
    }
    class TranslationBlock {
        +vaddr pc
        +uint32_t flags
        +tcg_insn_unit* tc_ptr
    }
    class TCGContext {
        +TCGOp* ops
        +TCGTemp* temps
        +uint8_t* code_gen_ptr
    }
    class TCGOp {
        +TCGOpcode opc
        +TCGArg args[]
    }

    CPUState "1" --> "1" TCGContext : drives
    TCGContext "1" --> "*" TCGOp : generates
    TCGContext "1" --> "*" TranslationBlock : produces
    CPUState "1" --> "*" TranslationBlock : caches
```
Sources: [include/hw/core/cpu.h:235-300](), [include/tcg/tcg.h:614-700](), [include/exec/translation-block.h:37-100](), [include/tcg/tcg.h:205-220]()

---

