<!-- source: DeepWiki mcp.deepwiki.com · repo riscv-software-src/riscv-isa-sim · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [ci-tests/execute-trigger-icache.S](ci-tests/execute-trigger-icache.S)
- [fesvr/device.cc](fesvr/device.cc)
- [fesvr/device.h](fesvr/device.h)
- [fesvr/elf.h](fesvr/elf.h)
- [fesvr/elf2hex.cc](fesvr/elf2hex.cc)
- [fesvr/elfloader.cc](fesvr/elfloader.cc)
- [fesvr/elfloader.h](fesvr/elfloader.h)
- [fesvr/fesvr.ac](fesvr/fesvr.ac)
- [fesvr/htif.cc](fesvr/htif.cc)
- [fesvr/htif.h](fesvr/htif.h)
- [fesvr/htif_pthread.h](fesvr/htif_pthread.h)
- [fesvr/memif.cc](fesvr/memif.cc)
- [fesvr/memif.h](fesvr/memif.h)
- [fesvr/option_parser.h](fesvr/option_parser.h)
- [fesvr/rfb.cc](fesvr/rfb.cc)
- [fesvr/rfb.h](fesvr/rfb.h)
- [fesvr/syscall.cc](fesvr/syscall.cc)
- [fesvr/syscall.h](fesvr/syscall.h)
- [fesvr/tsi.h](fesvr/tsi.h)
- [riscv/aplic.cc](riscv/aplic.cc)
- [riscv/cfg.cc](riscv/cfg.cc)
- [riscv/cfg.h](riscv/cfg.h)
- [riscv/csr_init.cc](riscv/csr_init.cc)
- [riscv/csrs.cc](riscv/csrs.cc)
- [riscv/csrs.h](riscv/csrs.h)
- [riscv/debug_defines.h](riscv/debug_defines.h)
- [riscv/debug_module.cc](riscv/debug_module.cc)
- [riscv/debug_module.h](riscv/debug_module.h)
- [riscv/decode.h](riscv/decode.h)
- [riscv/execute.cc](riscv/execute.cc)
- [riscv/imsic.cc](riscv/imsic.cc)
- [riscv/imsic.h](riscv/imsic.h)
- [riscv/insns/auipc.h](riscv/insns/auipc.h)
- [riscv/interactive.cc](riscv/interactive.cc)
- [riscv/jtag_dtm.cc](riscv/jtag_dtm.cc)
- [riscv/jtag_dtm.h](riscv/jtag_dtm.h)
- [riscv/mmu.cc](riscv/mmu.cc)
- [riscv/mmu.h](riscv/mmu.h)
- [riscv/opcodes.h](riscv/opcodes.h)
- [riscv/processor.cc](riscv/processor.cc)
- [riscv/processor.h](riscv/processor.h)
- [riscv/remote_bitbang.cc](riscv/remote_bitbang.cc)
- [riscv/remote_bitbang.h](riscv/remote_bitbang.h)
- [riscv/rom.cc](riscv/rom.cc)
- [riscv/sim.cc](riscv/sim.cc)
- [riscv/sim.h](riscv/sim.h)
- [riscv/triggers.cc](riscv/triggers.cc)
- [riscv/triggers.h](riscv/triggers.h)
- [spike_main/spike-log-parser.cc](spike_main/spike-log-parser.cc)
- [spike_main/spike.cc](spike_main/spike.cc)

</details>



## Purpose and Scope

This page defines codebase-specific terms, abbreviations, and domain concepts used within the Spike RISC-V ISA simulator (`riscv-isa-sim`). It serves as a comprehensive technical reference for onboarding engineers to understand the mapping between RISC-V architectural specifications and their concrete C++ implementations in the source tree.

Sources: [riscv/processor.h:234-235]()

## Core Simulation Entities

### Hart (Hardware Thread)
In Spike, a RISC-V hart is represented by the `processor_t` class [riscv/processor.h:234-235](). Each instance manages its own architectural state, execution state machine, MMU, and vector/cryptographic units.

*   **Implementation**: `processor_t` defined in [riscv/processor.h:234-235]().
*   **State Management**: The architectural register file and control registers are encapsulated in `state_t` [riscv/processor.h:79-80]().
*   **Initialization**: Harts are instantiated during simulation setup within `sim_t` [riscv/sim.cc:107-112]().

Sources: [riscv/processor.h:79-235](), [riscv/sim.cc:107-112]()

### Simulation Orchestrator
The `sim_t` class manages the overall simulation environment, including multi-hart scheduling, memory maps, system buses, and host-target interfaces.

*   **Implementation**: Managed via `sim_t` [spike_main/spike.cc:4-5]() (and instantiated in [riscv/sim.cc:44-54]()).
*   **Main Loop**: Simulation execution progresses by coordinating cycles across harts [riscv/execute.cc:206-207]().

Sources: [riscv/sim.cc:44-54](), [riscv/execute.cc:206-207](), [spike_main/spike.cc:4-5]()

### MMU (Memory Management Unit)
The `mmu_t` class handles virtual-to-physical address translation, software TLB management, Physical Memory Protection (PMP) checks, and instruction caching.

*   **Implementation**: `mmu_t` defined in [riscv/mmu.h:101-102]().
*   **Translation & Cache**: Translates virtual addresses via page table walks and caches lookup results in software TLBs (`tlb_insn`, `tlb_load`, `tlb_store`) [riscv/mmu.cc:61-66]().

Sources: [riscv/mmu.h:101-102](), [riscv/mmu.cc:61-66]()

## Code Entity Mapping

The following diagram bridges the gap between high-level architectural terms and their precise C++ classes and structures in the codebase.

**Entity Association Diagram**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RISC-V Hart"]
        B["Physical Memory"]
        C["Address Translation"]
        D["Control Status Regs"]
        E["Peripheral Device"]
    end

    subgraph "CodeEntitySpace"
        A1["processor_t"]
        B1["mem_t"]
        C1["mmu_t"]
        D1["csr_t"]
        E1["abstract_device_t"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1

    A1 -->|owns| C1
    A1 -->|contains| D1
    B1 --|> E1
```
Sources: [riscv/processor.h:234-257](), [riscv/mmu.h:101-103](), [riscv/csrs.h:29-32]()

## Architectural Concepts

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CSR** | Control and Status Register. Implemented via an extensible class hierarchy supporting customized behaviors (read-only, counters, proxying). | [riscv/csrs.h:29-32]() |
| **HTIF** | Host-Target Interface. The communication channel enabling Spike to interact with the host environment (e.g., system call proxying). | [fesvr/htif.h:1-30]() |
| **PMP** | Physical Memory Protection. Hardware logic restricting memory access based on privilege mode and configurable address ranges. | [riscv/csrs.h:97-142]() |
| **Privilege Mode** | The current operating mode of the hart (Machine, Supervisor, User). Tracked in `state.prv`. | [riscv/processor.h:91-91]() |
| **Trap** | An exceptional transfer of control. Represented by the `trap_t` class hierarchy covering exceptions and interrupts. | [riscv/trap.h:1-25]() |
| **XLEN** | The width of an integer register in bits (32 or 64). | [riscv/processor.h:258-258]() |

Sources: [riscv/csrs.h:29-142](), [fesvr/htif.h:1-30](), [riscv/processor.h:91-258](), [riscv/trap.h:1-25]()

## Data Flow: Instruction Execution

Instruction execution proceeds through fetching from the MMU, decoding into an instruction descriptor, and executing against the hart state.

**Execution Flow Diagram**
```mermaid
sequenceDiagram
    participant P as processor_t
    participant M as mmu_t
    participant D as decode.h
    participant I as Instruction Function

    P->>P: step(n)
    loop n times
        P->>M: fetch_insn(pc)
        M-->>P: insn_t (bits)
        P->>P: opcode_map lookup
        P->>I: execute_insn_fast/logged
        I->>P: update state (XPR, CSRs)
        I-->>P: next_pc
        P->>P: state.pc = next_pc
    end
```
Sources: [riscv/execute.cc:161-240](), [riscv/mmu.h:111-121](), [riscv/processor.h:35-63]()

## Domain Jargon

### Commit Log
A debugging mechanism that records every register write and memory transaction performed by an instruction when enabled via `--log-commits`.
*   **Data Structures**: `commit_log_reg_t` and `commit_log_mem_t` [riscv/processor.h:73-76]().
*   **Logging Logic**: Implemented in `commit_log_print_insn` [riscv/execute.cc:62-151]().

Sources: [riscv/processor.h:73-76](), [riscv/execute.cc:62-151]()

### Slow Path vs. Fast Path
*   **Fast Path**: Optimized instruction execution path used when no debugging features, triggers, or logging are active [riscv/execute.cc:161-163]().
*   **Slow Path**: Execution path invoked when features like single-stepping, breakpoints, debugging mode, or interrupt checks are enabled [riscv/execute.cc:199-203]().

Sources: [riscv/execute.cc:161-203]()

### Trigger Module
Spike's implementation of hardware breakpoints and watchpoints adhering to the RISC-V Debug Specification.
*   **Class**: `triggers::module_t` (aliased as `TM` inside `processor_t`) [riscv/processor.h:43-46]().
*   **Matching**: `detect_memory_access_match` evaluates whether memory operations hit a configured trigger [riscv/triggers.cc:210-222]().

Sources: [riscv/processor.h:43-46](), [riscv/triggers.cc:210-222]()

### Virtualization (H-Extension)
Support for hypervisor mode and guest operating systems.
*   **State**: Tracked via `state.v` (virtualization mode bit) and `state.prv` [riscv/processor.h:91-95]().
*   **Virtualized CSRs**: The `virtualized_csr_t` class dynamically routes reads/writes between original and virtualized CSR copies [riscv/csrs.h:189-200]().

Sources: [riscv/processor.h:91-95](), [riscv/csrs.h:189-200]()