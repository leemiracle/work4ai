<!-- source: DeepWiki mcp.deepwiki.com · repo riscv-software-src/riscv-isa-sim · page 2 Core Processor Implementation · fetched 2026-11-19 -->

# Core Processor Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci-tests/execute-trigger-icache.S](ci-tests/execute-trigger-icache.S)
- [riscv/aplic.cc](riscv/aplic.cc)
- [riscv/csr_init.cc](riscv/csr_init.cc)
- [riscv/csrs.cc](riscv/csrs.cc)
- [riscv/csrs.h](riscv/csrs.h)
- [riscv/decode.h](riscv/decode.h)
- [riscv/execute.cc](riscv/execute.cc)
- [riscv/imsic.cc](riscv/imsic.cc)
- [riscv/imsic.h](riscv/imsic.h)
- [riscv/mmu.cc](riscv/mmu.cc)
- [riscv/mmu.h](riscv/mmu.h)
- [riscv/processor.cc](riscv/processor.cc)
- [riscv/processor.h](riscv/processor.h)
- [riscv/triggers.cc](riscv/triggers.cc)
- [riscv/triggers.h](riscv/triggers.h)

</details>



## Purpose and Scope

This document describes the `processor_t` class and associated subsystems that implement the functional model of a RISC-V hart (hardware thread) in Spike. The processor executes instructions, maintains architectural state, manages virtual memory, processes traps, and handles control and status registers (CSRs). As a parent page, this document provides a high-level architectural overview and links to detailed child pages for each subsystem.

For details on specific subsystems, see:
- [Processor State and Lifecycle](#2.1) — Explain the `state_t` structure, processor initialization, reset behavior, and the overall lifecycle of a simulated hart
- [Instruction Execution Pipeline](#2.2) — Detail the instruction fetch-decode-execute cycle, including fast path vs slow path execution, instruction decoding, and the execution of individual instructions
- [Memory Management Unit (MMU)](#2.3) — Document the `mmu_t` class: virtual-to-physical address translation, TLB operation, page table walking, instruction caching, and PMP checks
- [Control and Status Registers (CSRs)](#2.4) — Explain the CSR system architecture: `csr_t` class hierarchy, specialized CSR implementations (`mstatus`, `mip`, `mie`, `satp`, PMP registers), and CSR access control
- [Trap and Exception Handling](#2.5) — Document the `trap_t` hierarchy, synchronous exceptions, asynchronous interrupts, trap delegation, and the trap handling flow including CSR updates
- [Debug Trigger System](#2.6) — Explain the `triggers::module_t` implementation for hardware breakpoints and watchpoints, including `mcontrol`, `icount`, and `etrigger` types
- [Privilege Levels and Virtualization](#2.7) — Document RISC-V privilege modes (M/S/U), virtualization support (H extension), privilege transitions via `mret`/`sret`/`dret`, and virtual memory fence operations
- [Interrupt Controllers and IMSIC](#2.8) — Document the Advanced Interrupt Architecture support inside the hart: `imsic_t` interrupt files, MSI delivery, and how they interact with CSRs and the APLIC device model

Sources: `[riscv/processor.h:234-428]()`, `[riscv/processor.cc:33-86]()`

## Class Architecture

The central simulation entity is `processor_t`, defined in `[riscv/processor.h:234](),` which inherits from `abstract_device_t` to support memory-mapped local interactions. It encapsulates architectural state (`state_t`), memory management (`mmu_t`), ISA parsing (`isa_parser_t`), vector execution units (`vectorUnit_t`), and debug triggers (`triggers::module_t`).

Title: processor_t Component Relationship Diagram
```mermaid
classDiagram
    class processor_t {
        +state_t state
        +mmu_t* mmu
        +isa_parser_t isa
        +cfg_t* cfg
        +simif_t* sim
        +vectorUnit_t VU
        +triggers__module_t TM
        +imsic_t_p imsic
        +step(n) void
        +reset() void
        +get_csr(int) reg_t
        +put_csr(int, reg_t) void
    }
    
    class state_t {
        +reg_t pc
        +regfile_t~reg_t, NXPR, true~ XPR
        +regfile_t~freg_t, NFPR, false~ FPR
        +csrmap unordered_map
        +reg_t prv
        +bool v
        +reset() void
    }
    
    class mmu_t {
        +load(addr) T
        +store(addr, val) void
        +translate(access_info, len) reg_t
        +flush_tlb() void
    }
    
    class isa_parser_t {
        +extension_enabled(ext) bool
        +get_max_xlen() unsigned
    }
    
    processor_t *-- state_t : "manages"
    processor_t *-- mmu_t : "manages"
    processor_t *-- isa_parser_t : "manages"
```
Sources: `[riscv/processor.h:79-231]()`, `[riscv/processor.h:234-260]()`

## Subsystem Overview

### Processor State and Lifecycle
The architectural state of a RISC-V hart is encapsulated in `state_t` (`[riscv/processor.h:79-231]()`). It contains integer registers (`XPR`), floating-point registers (`FPR`), program counter (`pc`), privilege levels (`prv`, `v`), and control/status registers stored in `csrmap`. Hart lifecycle operations—such as initialization, reset vectors (`DEFAULT_RSTVEC`), and register clearing—are coordinated via `state_t::reset` (`[riscv/processor.cc:105-133]()`) and `processor_t::reset` (`[riscv/processor.cc:155-178]()`).
For details, see [Processor State and Lifecycle](#2.1).

Sources: `[riscv/processor.h:79-231]()`, `[riscv/processor.cc:105-178]()`

### Instruction Execution Pipeline
The core simulation loop runs inside `processor_t::step(size_t n)` (`[riscv/execute.cc:206-340]()`). It distinguishes between a fast path (`execute_insn_fast`) for regular execution and a slow path (`execute_insn_logged`) when debugging, logging, or tracing are active (`[riscv/execute.cc:161-203]()`). Instructions are looked up using pre-decoded function pointers (`insn_func_t`) matching the instruction bit patterns.
For details, see [Instruction Execution Pipeline](#2.2).

Title: Instruction Execution Flow Diagram
```mermaid
graph TD
    STEP["processor_t::step(n)"`[riscv/execute.cc:206]()`] --> CHECK_SLOW["processor_t::slow_path()"`.slow_path()`[riscv/execute.cc:199]()`]
    CHECK_SLOW -->|Fast Path| FETCH_FAST["mmu_t::load_insn()"]
    CHECK_SLOW -->|Slow Path| FETCH_SLOW["mmu_t::fetch_slow_path()"`.fetch_slow_path()`[riscv/mmu.cc:125]()`]
    FETCH_FAST --> EXEC_FAST["execute_insn_fast()"[riscv/execute.cc:161]()]
    FETCH_SLOW --> EXEC_SLOW["execute_insn_logged()"[riscv/execute.cc:164]()]
    EXEC_FAST --> ADVANCE["Advance PC & Instret"]
    EXEC_SLOW --> ADVANCE
```
Sources: `[riscv/execute.cc:161-240]()`, `[riscv/mmu.cc:125-155]()`

### Memory Management Unit (MMU)
The `mmu_t` class (`[riscv/mmu.h:101-661]()`) manages virtual-to-physical address translation, translation lookaside buffers (TLBs), page table walking (`walk()`), physical memory protection (PMP) checks, and instruction caching (`flush_icache()`). It also integrates memory tracing and atomic memory operations (`amo()`).
For details, see [Memory Management Unit (MMU)](#2.3).

Sources: `[riscv/mmu.h:101-150]()`, `[riscv/mmu.cc:33-91]()`

### Control and Status Registers (CSRs)
The CSR architecture is structured around the abstract base class `csr_t` (`[riscv/csrs.h:30-78]()`), with derived classes like `basic_csr_t`, `virtualized_csr_t`, and specialized implementations for `mstatus`, `mip`, `mie`, `satp`, and PMP registers. Permissions are verified prior to access, raising illegal instruction or virtual instruction traps when appropriate (`[riscv/csrs.cc:34-51]()`).
For details, see [Control and Status Registers (CSRs)](#2.4).

Sources: `[riscv/csrs.h:30-200]()`, `[riscv/csrs.cc:26-51]()`

### Trap and Exception Handling
Traps—including synchronous exceptions and asynchronous interrupts—are managed via exception objects (`trap_t` hierarchy). When a trap occurs, privilege transitions, EPC updates (`mepc`/`sepc`), cause recording (`mcause`/`scause`), and vector redirection (`mtvec`/`stvec`) are executed.
For details, see [Trap and Exception Handling](#2.5).

Sources: `[riscv/processor.h:6-6]()`, `[riscv/processor.cc:1-100]()`

### Debug Trigger System
Hardware breakpoints, watchpoints, and instruction counting are driven by the `triggers::trigger_t` classes (`[riscv/triggers.h:76-151]()`). They process matching conditions for memory accesses (`detect_memory_access_match`), instruction count triggers (`detect_icount_fire`), and debug mode transitions.
For details, see [Debug Trigger System](#2.6).

Sources: `[riscv/triggers.h:76-151]()`, `[riscv/triggers.cc:20-106]()`

### Privilege Levels and Virtualization
Spike simulates Machine (`PRV_M`), Supervisor (`PRV_S`), and User (`PRV_U`) privilege modes, alongside virtualization extensions (H extension) providing Virtual Supervisor (VS) and Virtual User (VU) modes. Privilege level shifts and virtual memory fence operations are tracked in `state.prv` and `state.v`.
For details, see [Privilege Levels and Virtualization](#2.7).

Sources: `[riscv/processor.h:79-156]()`, `[riscv/processor.cc:111-115]()`

### Interrupt Controllers and IMSIC
Advanced Interrupt Architecture (AIA) support is implemented via `imsic_t` and `imsic_file_t` (`[riscv/imsic.h:41-76]()`). These components manage interrupt files, Message Signaled Interrupts (MSIs), pending bits (`eip`), enable bits (`eie`), and integration with processor CSRs and APLIC device models.
For details, see [Interrupt Controllers and IMSIC](#2.8).

Sources: `[riscv/imsic.h:41-76]()`, `[riscv/imsic.cc:1-100]()`

---

