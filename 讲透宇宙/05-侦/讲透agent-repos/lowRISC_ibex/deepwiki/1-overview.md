<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/ibex · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [doc/01_overview/licensing.rst](doc/01_overview/licensing.rst)
- [doc/01_overview/targets.rst](doc/01_overview/targets.rst)
- [doc/02_user/configuration.rst](doc/02_user/configuration.rst)
- [doc/02_user/examples.rst](doc/02_user/examples.rst)
- [doc/02_user/getting_started.rst](doc/02_user/getting_started.rst)
- [doc/02_user/index.rst](doc/02_user/index.rst)
- [doc/02_user/integration.rst](doc/02_user/integration.rst)
- [doc/03_reference/instruction_decode_execute.rst](doc/03_reference/instruction_decode_execute.rst)
- [doc/index.rst](doc/index.rst)
- [dv/riscv_compliance/ibex_riscv_compliance.core](dv/riscv_compliance/ibex_riscv_compliance.core)
- [dv/riscv_compliance/rtl/ibex_riscv_compliance.sv](dv/riscv_compliance/rtl/ibex_riscv_compliance.sv)
- [dv/uvm/core_ibex/riscv_dv_extension/csr_description.yaml](dv/uvm/core_ibex/riscv_dv_extension/csr_description.yaml)
- [dv/uvm/core_ibex/tb/core_ibex_tb_top.sv](dv/uvm/core_ibex/tb/core_ibex_tb_top.sv)
- [dv/verilator/simple_system_cosim/ibex_simple_system_cosim.core](dv/verilator/simple_system_cosim/ibex_simple_system_cosim.core)
- [examples/simple_system/ibex_simple_system.core](examples/simple_system/ibex_simple_system.core)
- [examples/simple_system/rtl/ibex_simple_system.sv](examples/simple_system/rtl/ibex_simple_system.sv)
- [ibex_core.core](ibex_core.core)
- [ibex_top.core](ibex_top.core)
- [ibex_top_tracing.core](ibex_top_tracing.core)
- [rtl/ibex_lockstep.sv](rtl/ibex_lockstep.sv)
- [rtl/ibex_top.sv](rtl/ibex_top.sv)
- [rtl/ibex_top_tracing.sv](rtl/ibex_top_tracing.sv)

</details>



This document provides a comprehensive introduction to Ibex, a 32-bit RISC-V processor core. It covers the core architecture, key features, configuration options, and integration aspects, serving as a starting point for understanding the Ibex processor implementation.

Ibex is a production-quality open source 32-bit RISC-V CPU core written in SystemVerilog. The core is highly parametrizable and well-suited for embedded control applications. It has been extensively verified and has seen multiple tape-outs in real hardware. Ibex was originally developed at ETH Zurich as "Zero-riscy" and is now maintained by lowRISC.

Sources: [README.md:8-21](), [rtl/ibex_top.sv:12-15]()

## Core Architecture

Ibex implements a 32-bit RISC-V processor with a configurable pipeline that can be set up as either a 2-stage or 3-stage design.

### Pipeline Structure

```mermaid
flowchart LR
    subgraph "Instruction Fetch (IF)"
        PC["ibex_if_stage.sv"]
        ICACHE["ibex_icache.sv (Optional)"]
        PFETCH["ibex_prefetch_buffer.sv"]
    end
    
    subgraph "Instruction Decode & Execute (ID/EX)"
        DEC["ibex_decoder.sv"]
        CTRL["ibex_controller.sv"]
        RF["ibex_register_file_ff.sv"]
        ALU["ibex_alu.sv"]
        MULTDIV["ibex_multdiv_fast.sv"]
    end
    
    subgraph "Writeback (WB) - Optional"
        WBMUX["ibex_wb_stage.sv"]
    end
    
    PC --> ICACHE
    ICACHE --> PFETCH
    PFETCH --> DEC
    
    DEC --> CTRL
    DEC --> RF
    RF --> ALU
    RF --> MULTDIV
    
    ALU --> WBMUX
    MULTDIV --> WBMUX
    WBMUX --> RF
```

The basic pipeline consists of:
1. **Instruction Fetch (IF)** - Fetches instructions from memory via `ibex_if_stage`.
2. **Instruction Decode & Execute (ID/EX)** - Decodes instructions in `ibex_id_stage` and executes them in `ibex_ex_block`.
3. **Writeback (WB)** - Optional third stage implemented in `ibex_wb_stage` that improves performance for loads and stores by decoupling the register write.

Sources: [ibex_core.core:19-38](), [rtl/ibex_top.sv:29-31](), [README.md:29-35]()

### Key Components and Code Entities

```mermaid
flowchart TD
    subgraph "ibex_top.sv"
        u_ibex_core["ibex_core.sv"]
        
        subgraph "Core Logic"
            IF["ibex_if_stage.sv"]
            ID["ibex_id_stage.sv"]
            EX["ibex_ex_block.sv"]
            WB["ibex_wb_stage.sv"]
            CTRL["ibex_controller.sv"]
            CSR["ibex_cs_registers.sv"]
            LSU["ibex_load_store_unit.sv"]
            PMP["ibex_pmp.sv"]
        end
        
        subgraph "Pluggable Storage"
            RF["ibex_register_file_ff.sv / _latch.sv / _fpga.sv"]
            IC["ibex_icache.sv"]
        end
    end
    
    u_ibex_core --> IF
    u_ibex_core --> ID
    u_ibex_core --> EX
    u_ibex_core --> WB
    u_ibex_core --> CTRL
    u_ibex_core --> CSR
    u_ibex_core --> LSU
    u_ibex_core --> PMP
    u_ibex_core --> RF
    u_ibex_core --> IC
```

Ibex consists of several modular components defined in the `ibex_core.core` file. For detailed subsystem coverage, see [Core Architecture](#2).

Sources: [ibex_core.core:9-38](), [ibex_top.core:23-27]()

## ISA Support

Ibex supports the following RISC-V extensions, configurable via RTL parameters in `ibex_top.sv`:

| Extension | Parameter | Description |
|-----------|-----------|-------------|
| **RV32I/E** | `RV32E` | Base integer set (I) or embedded set (E) with 16 registers [rtl/ibex_top.sv:24](). |
| **M** | `RV32M` | Integer Multiplication and Division (Fast/Slow/None) [rtl/ibex_top.sv:25](). |
| **C** | `RV32ZC` | Compressed instructions (Zca, Zcb, Zcmp) [rtl/ibex_top.sv:27](). |
| **B** | `RV32B` | Bit Manipulation (None/Balanced/Full) [rtl/ibex_top.sv:26](). |

Sources: [rtl/ibex_top.sv:24-27](), [README.md:11-13]()

## Configuration and Integration

Ibex is highly configurable through Verilog parameters. Users can choose between different register file implementations: `RegFileFF`, `RegFileLatch`, or `RegFileFPGA`.

For details on setting up the environment and running simulations, see [Getting Started](#1.1). For guidelines on embedding Ibex into an SoC or targeting specific hardware, see [Synthesis Targets and Integration](#1.2).

### Named Configurations
The project provides predefined configurations in `ibex_configs.yaml`, such as:
- **small**: Minimal area, RV32IMC, 2-stage pipeline.
- **maxperf**: High performance, RV32IMCB, 3-stage pipeline, 1-cycle multiplier.
- **opentitan**: Security-hardened configuration.

Sources: [README.md:29-35](), [ibex_top.core:76-81](), [doc/02_user/integration.rst:13-15]()

## Memory and Debug Interfaces

Ibex uses a simple request/grant protocol for memory.
- **Instruction Interface**: `instr_req_o`, `instr_gnt_i`, `instr_addr_o`, `instr_rdata_i`.
- **Data Interface**: `data_req_o`, `data_gnt_i`, `data_we_o`, `data_addr_o`, `data_wdata_o`.
- **Debug**: Supports RISC-V Debug spec via `debug_req_i` and a halt-based execution model.

Sources: [rtl/ibex_top.sv:75-95](), [rtl/ibex_top.sv:111-115]()

## Security Features (SecureIbex)

When `SecureIbex` is enabled [rtl/ibex_top.sv:36](), the core activates several hardening features:
- **Lockstep Execution**: A shadow core is instantiated via `ibex_lockstep.sv` to detect transient faults.
- **Scrambling**: The instruction cache can scramble data using `scramble_key_i` [rtl/ibex_top.sv:105-109]().
- **Dummy Instructions**: Insertion of fake instructions to thwart power analysis.
- **Integrity**: ECC protection for memory (`MemECC`) and the register file.

Sources: [rtl/ibex_top.sv:36-43](), [rtl/ibex_lockstep.sv:6-9](), [rtl/ibex_top.sv:105-109]()

## Verification and Compliance

Ibex is verified using a UVM-based environment [dv/uvm/core_ibex/tb/core_ibex_tb_top.sv]() and is regularly tested against the RISC-V compliance suite using the `ibex_riscv_compliance` wrapper.

Sources: [dv/uvm/core_ibex/tb/core_ibex_tb_top.sv:9-35](), [dv/riscv_compliance/rtl/ibex_riscv_compliance.sv:13-16]()

---

