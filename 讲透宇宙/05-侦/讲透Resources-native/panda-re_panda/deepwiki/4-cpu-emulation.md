<!-- source: DeepWiki mcp.deepwiki.com · repo panda-re/panda · page 4 CPU Emulation · fetched 2026-11-16 -->

# CPU Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpu-exec-common.c](cpu-exec-common.c)
- [cpu-exec.c](cpu-exec.c)
- [cpus.c](cpus.c)
- [cputlb.c](cputlb.c)
- [exec.c](exec.c)
- [hw/i386/kvmvapic.c](hw/i386/kvmvapic.c)
- [hw/net/vmware_utils.h](hw/net/vmware_utils.h)
- [include/exec/cpu-all.h](include/exec/cpu-all.h)
- [include/exec/cpu-common.h](include/exec/cpu-common.h)
- [include/exec/cpu-defs.h](include/exec/cpu-defs.h)
- [include/exec/cputlb.h](include/exec/cputlb.h)
- [include/exec/exec-all.h](include/exec/exec-all.h)
- [include/exec/memory-internal.h](include/exec/memory-internal.h)
- [include/exec/memory.h](include/exec/memory.h)
- [include/exec/ram_addr.h](include/exec/ram_addr.h)
- [include/exec/user/abitypes.h](include/exec/user/abitypes.h)
- [include/qemu/typedefs.h](include/qemu/typedefs.h)
- [include/qom/cpu.h](include/qom/cpu.h)
- [memory.c](memory.c)
- [qom/cpu.c](qom/cpu.c)
- [softmmu_template.h](softmmu_template.h)
- [tcg-runtime.c](tcg-runtime.c)
- [tcg/README](tcg/README)
- [tcg/aarch64/tcg-target.h](tcg/aarch64/tcg-target.h)
- [tcg/arm/tcg-target.h](tcg/arm/tcg-target.h)
- [tcg/i386/tcg-target.h](tcg/i386/tcg-target.h)
- [tcg/mips/tcg-target.h](tcg/mips/tcg-target.h)
- [tcg/optimize.c](tcg/optimize.c)
- [tcg/ppc/tcg-target.h](tcg/ppc/tcg-target.h)
- [tcg/s390/tcg-target.h](tcg/s390/tcg-target.h)
- [tcg/sparc/tcg-target.h](tcg/sparc/tcg-target.h)
- [tcg/tcg-op.c](tcg/tcg-op.c)
- [tcg/tcg-op.h](tcg/tcg-op.h)
- [tcg/tcg-opc.h](tcg/tcg-opc.h)
- [tcg/tcg-runtime.h](tcg/tcg-runtime.h)
- [tcg/tcg.c](tcg/tcg.c)
- [tcg/tcg.h](tcg/tcg.h)
- [tcg/tci/tcg-target.h](tcg/tci/tcg-target.h)
- [tci.c](tci.c)
- [translate-all.c](translate-all.c)
- [translate-all.h](translate-all.h)
- [user-exec.c](user-exec.c)

</details>



## Overview

This page documents the CPU emulation subsystem of PANDA/QEMU, which is responsible for executing guest CPU instructions on the host system. CPU emulation is the core of the entire virtualization/emulation system, translating guest code to run on the host architecture while maintaining architectural correctness and the proper CPU state.

The CPU emulation system supports multiple architectures (x86, ARM, MIPS, etc.) through architecture-specific implementations that build on a common framework. This document focuses on the common elements and mechanisms shared across architectures rather than architecture-specific details.

For information about memory management and address space handling, see [Memory Management](#2.3). For details on device emulation and how it interacts with CPUs, see [Machine Models](#6).

## CPU State and Classes

At the heart of CPU emulation is the representation of CPU state. QEMU/PANDA uses an object-oriented approach with two primary structures:

- `CPUState`: Runtime state of a CPU instance
- `CPUClass`: Functions and metadata that define CPU behavior

```mermaid
classDiagram
    class Object {
        +ObjectClass *class
    }
    
    class DeviceClass {
        +realize()
        +unrealize()
    }
    
    class CPUClass {
        +reset()
        +do_interrupt()
        +set_pc()
        +synchronize_from_tb()
        +debug_excp_handler()
        +tcg_ops
    }
    
    class Device {
        +realized
    }
    
    class CPUState {
        +CPUArchState *env_ptr
        +int cpu_index
        +uint32_t interrupt_request
        +bool halted
        +TranslationBlock *current_tb
        +AddressSpace *as
        +void *tcg_as_listener
        +CPUAddressSpace *cpu_ases
    }
    
    class ArchCPU {
        +CPUArchState arch_state
        +architecture-specific registers
    }
    
    Object <|-- Device
    Device <|-- CPUState
    CPUState <|-- ArchCPU
    DeviceClass <|-- CPUClass
    CPUClass <|-- ArchCPUClass
```

Sources: [include/qom/cpu.h:140-206](include/qom/cpu.h:140-206), [include/qom/cpu.h:52-63](include/qom/cpu.h:52-63)

### Key State Components

Every CPU contains:

1. **Architecture-specific state** (`env_ptr`): Points to architecture-specific register state
2. **Address spaces**: Memory spaces (instruction/data) accessible to the CPU
3. **Execution state**: Information about the current execution (current TB, interrupt status)
4. **Synchronization primitives**: For handling multi-threading and halting

Additional information is stored in various lists:

- `struct CPUTailQ cpus`: Global list of all CPUs
- `__thread CPUState *current_cpu`: Current executing CPU in the current thread

Sources: [exec.c:115-118](exec.c:115-118)

## CPU Lifecycle

### Initialization and Realization

CPU instantiation follows this process:

1. Memory allocation and type initialization (via QOM)
2. Common initialization via `cpu_exec_initfn()`
3. Architecture-specific initialization
4. CPU "realization" via `cpu_exec_realizefn()`
5. Registration in global CPU list

```c
void cpu_exec_initfn(CPUState *cpu)
{
    cpu->as = NULL;
    cpu->num_ases = 0;
    /* Set up memory regions */
    /* Initialize JIT-related properties */
}

void cpu_exec_realizefn(CPUState *cpu, Error **errp)
{
    cpu_list_add(cpu);  // Add to global CPU list
    /* Register CPU state for migration */
}
```

Sources: [exec.c:715-767](exec.c:715-767)

### CPU Address Space Setup

Each CPU may have multiple address spaces (e.g., separate instruction and data spaces on some architectures):

```c
void cpu_address_space_init(CPUState *cpu, AddressSpace *as, int asidx)
{
    /* Associate the address space with the CPU */
    if (asidx == 0) {
        cpu->as = as;  // Convenience pointer for the first address space
    }
    
    /* Set up listeners for memory events */
    newas->tcg_as_listener.commit = tcg_commit;
    memory_listener_register(&newas->tcg_as_listener, as);
}
```

Sources: [exec.c:673-712](exec.c:673-712)

## Execution Pipeline

The heart of CPU emulation is the execution loop. The main entry point is `cpu_exec()` in [cpu-exec.c](cpu-exec.c), which handles the execution of guest code.

```mermaid
flowchart TD
    subgraph "Main Execution Loop"
        cpu_exec["cpu_exec()"] --> check_halt["Check if halted"]
        check_halt --> handle_interrupt["Check for interrupts"]
        handle_interrupt --> find_tb["Find Translation Block (TB)"]
        find_tb -->|"TB found in cache"| execute_tb["Execute TB"]
        find_tb -->|"TB not found"| translate["Translate guest code"]
        translate --> execute_tb
        execute_tb --> handle_exception["Handle exceptions"]
        handle_exception --> check_done["More to execute?"]
        check_done -->|"No"| exit_loop["Return from cpu_exec"]
        check_done -->|"Yes"| handle_interrupt
    end
```

Sources: [cpu-exec.c:762-877](cpu-exec.c:762-877)

### Translation Block Management

A Translation Block (TB) represents a block of guest code translated to host code:

```c
struct TranslationBlock {
    target_ulong pc;        /* Starting guest PC */
    target_ulong cs_base;   /* Code segment base (x86) */
    uint32_t flags;         /* CPU state flags */
    uint16_t size;          /* Size of the block in bytes */
    uint16_t icount;        /* Number of instructions */
    uint32_t cflags;        /* Compilation flags */
    
    /* JIT related fields */
    void *tc_ptr;           /* Pointer to translated code */
    uint8_t *tc_search;     /* Search data */
    struct TranslationBlock *jmp_next[2]; /* Next TBs in execution chain */
};
```

The TB lifecycle includes:
1. **Creation**: When guest code needs to be executed
2. **Caching**: In hash tables for future reuse
3. **Execution**: Direct execution of translated code
4. **Invalidation**: When code is modified

Sources: [translate-all.c:298-371](translate-all.c:298-371), [cpu-exec.c:392-466](cpu-exec.c:392-466)

### Executing a Translation Block

The execution of a TB is handled by `cpu_tb_exec()` which:
1. Prepares the CPU state
2. Executes the translated host code
3. Processes the execution result
4. Updates the CPU state

```c
static inline tcg_target_ulong cpu_tb_exec(CPUState *cpu, TranslationBlock *itb)
{
    CPUArchState *env = cpu->env_ptr;
    uintptr_t ret;
    
    /* Signal that we're about to execute this block */
    panda_callbacks_before_block_exec(cpu, itb);
    
    /* Execute the translated code */
    ret = tcg_qemu_tb_exec(env, itb->tc_ptr);
    
    /* Signal the block has completed execution */
    panda_callbacks_after_block_exec(cpu, itb, (uint8_t)(ret & TB_EXIT_MASK));
    
    return ret;
}
```

Sources: [cpu-exec.c:158-252](cpu-exec.c:158-252)

### Exception and Interrupt Handling

The CPU emulation system handles various exceptions and interrupts:

1. **Hardware interrupts**: External events (timers, I/O)
2. **Exceptions**: Generated by the guest code (faults, traps)
3. **Internal exceptions**: Used for TB chaining and control flow

```mermaid
flowchart TD
    interrupt["Interrupt Request"] --> cpu_state["Set in CPUState:
    cpu->interrupt_request |= type"]
    cpu_state --> check["Checked in cpu_handle_interrupt()"]
    check --> |"Interrupt present"| handle["Call architecture-specific
    cc->cpu_exec_interrupt()"]
    handle --> exit["Exit current TB execution"]
```

Sources: [cpu-exec.c:573-665](cpu-exec.c:573-665)

## Code Translation Process

QEMU/PANDA uses a Just-In-Time (JIT) compilation approach through the Tiny Code Generator (TCG) to translate guest instructions to host instructions.

```mermaid
flowchart LR
    guest["Guest Code"] --> front["Front-end Translation
    (Architecture-specific)"]
    front --> tcg_ir["TCG Intermediate
    Representation"]
    tcg_ir --> optimize["TCG Optimization"]
    optimize --> backend["Back-end Translation
    (Host-specific)"]
    backend --> host["Host Code"]
```

Sources: [tcg/tcg.c:255-427](tcg/tcg.c:255-427), [translate-all.c:426-593](translate-all.c:426-593)

### TCG Intermediate Representation

TCG uses a simple register-based intermediate representation:

```c
/* TCG operation types */
typedef enum TCGOpcode {
    INDEX_op_mov_i32,
    INDEX_op_add_i32,
    INDEX_op_sub_i32,
    INDEX_op_mul_i32,
    /* ... and many more operations ... */
    INDEX_op_qemu_ld_i32,  /* Memory load */
    INDEX_op_qemu_st_i32,  /* Memory store */
} TCGOpcode;
```

Operations are combined into a sequence that represents the behavior of the guest code. This intermediate representation abstracts away the differences between guest and host architectures.

Sources: [tcg/tcg-opc.h](tcg/tcg-opc.h), [tcg/tcg-op.h](tcg/tcg-op.h)

### Host Code Generation

The final step is generating host machine code for the translated block:

1. The TCG IR is processed by the target-specific backend
2. Register allocation maps virtual registers to physical registers
3. Host instructions are emitted according to the IR
4. The resulting code block is made executable

Sources: [tcg/tcg.c:428-608](tcg/tcg.c:428-608)

## Memory Access

CPU emulation includes emulating memory access operations. QEMU/PANDA uses a sophisticated memory access model to handle:

1. Virtual-to-physical address translation 
2. Memory-mapped I/O
3. Memory access permissions
4. Access size and alignment

```mermaid
flowchart TD
    load_store["CPU Load/Store Instruction"] --> tlb["TLB Lookup"]
    tlb --> |"TLB Hit for RAM"| ram_access["Direct RAM Access"]
    tlb --> |"TLB Hit for MMIO"| mmio_slow["MMIO Handler Call"]
    tlb --> |"TLB Miss"| page_walk["Page Table Walk"]
    page_walk --> tlb_fill["TLB Fill"]
    tlb_fill --> tlb
    
    ram_access --> finish["Complete Operation"]
    mmio_slow --> device["Device Emulation"]
    device --> finish
```

Sources: [cputlb.c](cputlb.c), [softmmu_template.h](softmmu_template.h)

### TLB (Translation Lookaside Buffer)

The TLB caches virtual-to-physical address translations to speed up memory access:

- Each CPU has its own TLB
- Entries can be invalidated individually or in bulk
- Guest page tables are consulted on TLB misses

```c
/* Key TLB operations */
void tlb_flush(CPUState *cpu);                   /* Flush entire TLB */
void tlb_flush_page(CPUState *cpu, target_ulong addr); /* Flush a single page */
```

Sources: [include/exec/exec-all.h:110-229](include/exec/exec-all.h:110-229)

## PANDA Extensions

PANDA extends QEMU's CPU emulation with extensive instrumentation capabilities through its callback system.

```mermaid
flowchart TD
    subgraph "TB Lifecycle"
        find_tb["Find TB"] --> |"not found"| tb_translate["TB Translation"]
        tb_translate --> tb_execute["TB Execution"]
        find_tb --> |"found"| tb_execute
    end
    
    subgraph "PANDA Callbacks"
        before_translate["before_block_translate()"]
        after_translate["after_block_translate()"]
        before_execute["before_block_exec()"]
        after_execute["after_block_exec()"]
    end
    
    find_tb -.-> before_translate
    before_translate -.-> tb_translate
    tb_translate -.-> after_translate
    after_translate -.-> before_execute
    before_execute -.-> tb_execute
    tb_execute -.-> after_execute
```

These callbacks allow PANDA plugins to:
1. Modify code during translation
2. Monitor and instrument execution
3. Track memory accesses
4. Analyze CPU state changes

Sources: [cpu-exec.c:425-428](cpu-exec.c:425-428), [cpu-exec.c:187-223](cpu-exec.c:187-223)

## Summary

CPU emulation in QEMU/PANDA provides a foundation for system emulation through:

1. **Architecture Abstraction**: Supporting multiple guest/host architectures
2. **Dynamic Translation**: Converting guest instructions to host instructions on-the-fly
3. **Precise State Management**: Maintaining and manipulating CPU state
4. **Extensibility**: Enabling analysis and instrumentation through PANDA callbacks

This system balances performance and correctness, allowing for both efficient virtualization and detailed analysis of guest systems.

---

