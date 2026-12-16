<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/ibex · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/02_user/integration.rst](doc/02_user/integration.rst)
- [doc/index.rst](doc/index.rst)
- [dv/riscv_compliance/rtl/ibex_riscv_compliance.sv](dv/riscv_compliance/rtl/ibex_riscv_compliance.sv)
- [dv/uvm/core_ibex/tb/core_ibex_tb_top.sv](dv/uvm/core_ibex/tb/core_ibex_tb_top.sv)
- [examples/simple_system/rtl/ibex_simple_system.sv](examples/simple_system/rtl/ibex_simple_system.sv)
- [lint/verilator_waiver.vlt](lint/verilator_waiver.vlt)
- [rtl/ibex_alu.sv](rtl/ibex_alu.sv)
- [rtl/ibex_compressed_decoder.sv](rtl/ibex_compressed_decoder.sv)
- [rtl/ibex_controller.sv](rtl/ibex_controller.sv)
- [rtl/ibex_core.sv](rtl/ibex_core.sv)
- [rtl/ibex_cs_registers.sv](rtl/ibex_cs_registers.sv)
- [rtl/ibex_decoder.sv](rtl/ibex_decoder.sv)
- [rtl/ibex_ex_block.sv](rtl/ibex_ex_block.sv)
- [rtl/ibex_fetch_fifo.sv](rtl/ibex_fetch_fifo.sv)
- [rtl/ibex_id_stage.sv](rtl/ibex_id_stage.sv)
- [rtl/ibex_if_stage.sv](rtl/ibex_if_stage.sv)
- [rtl/ibex_load_store_unit.sv](rtl/ibex_load_store_unit.sv)
- [rtl/ibex_lockstep.sv](rtl/ibex_lockstep.sv)
- [rtl/ibex_multdiv_fast.sv](rtl/ibex_multdiv_fast.sv)
- [rtl/ibex_multdiv_slow.sv](rtl/ibex_multdiv_slow.sv)
- [rtl/ibex_pkg.sv](rtl/ibex_pkg.sv)
- [rtl/ibex_prefetch_buffer.sv](rtl/ibex_prefetch_buffer.sv)
- [rtl/ibex_top.sv](rtl/ibex_top.sv)
- [rtl/ibex_top_tracing.sv](rtl/ibex_top_tracing.sv)
- [rtl/ibex_tracer.sv](rtl/ibex_tracer.sv)
- [rtl/ibex_tracer_pkg.sv](rtl/ibex_tracer_pkg.sv)

</details>



This document describes the architectural organization of the Ibex RISC-V processor core, detailing its pipeline structure, internal components, and how instructions flow through the system. For information about configuration options and parameters, see [Configuration Options](#3), and for verification details, see [Verification Framework](#4).

## Core Overview

Ibex is a 32-bit RISC-V processor core with a 2-stage or 3-stage pipeline (depending on configuration). It implements the RV32I base integer instruction set with optional extensions for compressed instructions (RV32C/RV32ZC), integer multiplication and division (RV32M), and bit manipulation (RV32B).

### Pipeline Structure

```mermaid
flowchart TD
    subgraph IF["Instruction Fetch Stage (ibex_if_stage.sv)"]
        PC["Program Counter\n(pc_if_o)"] --> |"fetch"| IFetch["Fetch Logic"]
        IFetch --> IBuffer["Instruction Buffer\n(ibex_prefetch_buffer.sv)"]
    end
    
    subgraph ID["Instruction Decode Stage (ibex_id_stage.sv)"]
        IBuffer --> Decoder["Decoder\n(ibex_decoder.sv)"]
        Decoder --> Controller["Main Controller\n(ibex_controller.sv)"]
        RegFile["Register File\n(ibex_register_file_*)"] <--> |"read/write"| ID_Logic["ID Logic"]
    end
    
    subgraph EX["Execute Stage (ibex_ex_block.sv)"]
        ALU["ALU\n(ibex_alu.sv)"]
        MD["Multiplier/Divider\n(ibex_multdiv_*)"]
        LSU["Load Store Unit\n(ibex_load_store_unit.sv)"]
    end
    
    subgraph WB["Write Back Stage (ibex_wb_stage.sv)"]
        WB_Logic["Write Back Logic"]
    end
    
    CSR["CSR Unit\n(ibex_cs_registers.sv)"] <--> ID_Logic
    
    IF --> |"instr_valid_id_o"| ID
    ID --> |"ex_valid_i"| EX
    EX --> |"ready_wb_i"| WB
    WB --> |"rf_we_wb_o"| RegFile
    
    classDef stage fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class IF,ID,EX,WB stage;
```

Sources: [rtl/ibex_core.sv:420-755](), [rtl/ibex_if_stage.sv:16-126](), [rtl/ibex_id_stage.sv:20-170](), [rtl/ibex_ex_block.sv:16-100](), [rtl/ibex_top.sv:15-60]()

## Pipeline Stages in Detail

### Instruction Fetch (IF) Stage
The IF stage handles instruction retrieval. It manages the PC, generates memory requests via `instr_req_o`, and includes an optional instruction cache (`ibex_icache.sv`) and prefetch buffer. For details, see [Pipeline Design](#2.1) and [Instruction Cache](#2.3).
Sources: [rtl/ibex_if_stage.sv:182-217](), [rtl/ibex_prefetch_buffer.sv:10-50]()

### Instruction Decode (ID) Stage
The ID stage contains the `ibex_decoder.sv`, which generates control signals for the ALU, Multiplier, and LSU. It also hosts the Register File interface. For details, see [Pipeline Design](#2.1) and [Register File Implementations](#2.2).
Sources: [rtl/ibex_id_stage.sv:434-513](), [rtl/ibex_decoder.sv:207-719]()

### Execute (EX) Stage
The EX stage performs computations using the ALU (`ibex_alu.sv`) and handles multicycle operations like multiplication/division (`ibex_multdiv_fast.sv` or `ibex_multdiv_slow.sv`). It also calculates addresses for the Load Store Unit.
Sources: [rtl/ibex_ex_block.sv:16-100](), [rtl/ibex_load_store_unit.sv:15-80]()

### Write Back (WB) Stage (Optional)
Enabled via the `WritebackStage` parameter, this stage decouples the instruction execution from the register file write, improving timing for load instructions.
Sources: [rtl/ibex_core.sv:30-30](), [rtl/ibex_id_stage.sv:26-26]()

## Control Flow and CSRs

The `ibex_controller.sv` module acts as the central FSM, handling pipeline flushes, stalls, and transitions between operational modes (Reset, Debug, Sleep, IRQ).
Sources: [rtl/ibex_controller.sv:116-155]()

### Control and Status Registers (CSRs)
Ibex implements a standard set of RISC-V CSRs in `ibex_cs_registers.sv`, including support for Performance Counters (`MHPMCounterNum`), PMP configuration, and custom security settings. For details, see [Control and Status Registers](#2.4).
Sources: [rtl/ibex_cs_registers.sv:12-129](), [rtl/ibex_pkg.sv:208-221]()

## Security and Protection

### Physical Memory Protection (PMP)
The PMP unit (`ibex_pmp.sv`) enforces access policies (Read/Write/Execute) across configurable memory regions. For details, see [Physical Memory Protection](#2.5).
Sources: [rtl/ibex_core.sv:17-22](), [rtl/ibex_cs_registers.sv:72-75]()

### Hardening Features
Ibex supports several security features including lockstep execution (`ibex_lockstep.sv`), dummy instruction insertion, and ECC for the register file and caches. For details, see [Security Features](#2.7).
Sources: [rtl/ibex_lockstep.sv:11-122](), [rtl/ibex_top.sv:36-40]()

## Register File
The register file implementation is selected via the `RegFile` parameter. Options include flip-flop based (`RegFileFF`), latch based (`RegFileLatch`), or FPGA-optimized (`RegFileFPGA`). For details, see [Register File Implementations](#2.2).
Sources: [rtl/ibex_top.sv:28-28](), [rtl/ibex_pkg.sv:35-40]()

## Exception and Interrupt Handling
Ibex supports vectored interrupts, non-maskable interrupts (NMI), and standard RISC-V debug mode. The controller coordinates with the CSR unit to handle trap entry and exit (`mret`, `dret`). For details, see [Exceptions, Interrupts, and Debug](#2.6).
Sources: [rtl/ibex_controller.sv:74-81](), [rtl/ibex_cs_registers.sv:60-71]()

## Core Interfaces

```mermaid
flowchart LR
    subgraph "Ibex Core Entity (ibex_top.sv)"
        Core["ibex_top"]
    end
    
    Core <--> |"instr_req_o\ninstr_addr_o\ninstr_rdata_i"| InstrMem["Instruction Memory\nInterface"]
    Core <--> |"data_req_o\ndata_addr_o\ndata_wdata_o\ndata_rdata_i"| DataMem["Data Memory\nInterface"]
    Core --> |"irq_nm_i\nirq_external_i"| IRQ["Interrupt\nInputs"]
    Core <--> |"debug_req_i"| Debug["Debug\nInterface"]
    Core --> |"alert_major_o\nalert_minor_o"| Security["Alert\nOutputs"]
```

Sources: [rtl/ibex_top.sv:75-115](), [rtl/ibex_core.sv:55-169]()

For details on integrating Ibex into a system, see [Synthesis Targets and Integration](#1.2).

---

