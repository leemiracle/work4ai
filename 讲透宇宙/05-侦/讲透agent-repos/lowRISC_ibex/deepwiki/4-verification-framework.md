<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/ibex · page 4 Verification Framework · fetched 2026-11-19 -->

# Verification Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.svlint.toml](.svlint.toml)
- [doc/.gitignore](doc/.gitignore)
- [doc/01_overview/index.rst](doc/01_overview/index.rst)
- [doc/01_overview/verification_overview.rst](doc/01_overview/verification_overview.rst)
- [doc/03_reference/cosim.rst](doc/03_reference/cosim.rst)
- [doc/03_reference/debug.rst](doc/03_reference/debug.rst)
- [doc/03_reference/verification.rst](doc/03_reference/verification.rst)
- [doc/04_developer/concierge.rst](doc/04_developer/concierge.rst)
- [dv/cs_registers/lint/verilator_waiver.vlt](dv/cs_registers/lint/verilator_waiver.vlt)
- [dv/riscv_compliance/lint/verilator_waiver.vlt](dv/riscv_compliance/lint/verilator_waiver.vlt)
- [dv/uvm/icache/doc/ibex_icache_dv_plan.md](dv/uvm/icache/doc/ibex_icache_dv_plan.md)
- [dv/uvm/icache/doc/tb.svg](dv/uvm/icache/doc/tb.svg)
- [examples/simple_system/lint/verilator_waiver.vlt](examples/simple_system/lint/verilator_waiver.vlt)

</details>



This page provides a high-level overview of the verification strategy and infrastructure for the Ibex RISC-V core. The framework employs a UVM-based testbench, co-simulation with the Spike Instruction Set Simulator (ISS), and formal verification to ensure compliance with the RISC-V architecture and robustness against corner cases.

## Verification Strategy

Ibex is verified using a multi-pronged approach that combines dynamic simulation, formal methods, and functional coverage tracking. The primary goal is to achieve 100% coverage across all supported RISC-V instruction subsets (RV32IMCB), privileged specifications, and custom extensions.

The verification maturity is tracked via stages defined by the OpenTitan project, with the `opentitan` configuration having achieved **V2S** (Verification Substantially complete) [doc/03_reference/verification.rst:22-24]().

### Key Methodologies
*   **Constrained Random Testing:** Utilizing the `RISCV-DV` generator to create complex instruction streams [doc/03_reference/verification.rst:16-20]().
*   **Co-simulation:** Running Ibex RTL in lockstep with the Spike ISS to validate execution on every retired instruction [doc/03_reference/cosim.rst:9-12]().
*   **Formal Verification:** Proving architectural properties and verifying specific sub-modules like the CSR stack and Instruction Cache [dv/uvm/icache/doc/ibex_icache_dv_plan.md:9-10]().

## UVM Testbench Architecture

The core testbench (located in `dv/uvm/core_ibex`) is a SystemVerilog/UVM environment designed to stimulate the core and monitor its external interfaces.

### System-to-Code Mapping: Core Testbench
The following diagram bridges the high-level testbench components to their specific implementations in the codebase.

```mermaid
graph TB
    subgraph "UVM Environment [core_ibex_env]"
        direction TB
        IF_AGENT["Instruction Agent<br/>'ibex_mem_intf_agent'"]
        LSU_AGENT["LSU Agent<br/>'ibex_mem_intf_agent'"]
        IRQ_AGENT["IRQ Agent<br/>'irq_agent'"]
        MEM_MODEL["Memory Model<br/>'mem_model'"]
        COSIM_AGENT["Cosim Agent<br/>'ibex_cosim_agent'"]
    end

    DUT["Ibex Core<br/>'ibex_core'"]

    DUT -- "instr_req_o" --> IF_AGENT
    DUT -- "data_req_o" --> LSU_AGENT
    IRQ_AGENT -- "irq_i" --> DUT
    IF_AGENT -- "DPI/Data" --> MEM_MODEL
    LSU_AGENT -- "DPI/Data" --> MEM_MODEL
    DUT -- "RVFI" --> COSIM_AGENT

    style DUT stroke-width:4px
```
Sources: [doc/03_reference/verification.rst:30-70](), [dv/uvm/core_ibex/tb/core_ibex_tb_top.sv:7-384]()

For details on the UVM components and the `core_ibex_base_test` flow, see [UVM Testbench](#4.1).

## RISC-V DV Integration

Ibex leverages the Google `RISCV-DV` random instruction generator to produce compiled binaries. These binaries are loaded into the testbench's `mem_model` [doc/03_reference/verification.rst:60-70](). The orchestration is handled via a `testlist.yaml` file which defines the generator options and iterations for various instruction subsets [dv/uvm/core_ibex/riscv_dv_extension/testlist.yaml:1-10]().

For details on the assembly generation and simulation scripts, see [RISC-V DV Integration](#4.2).

## Co-simulation with Spike

The co-simulation system runs the Spike ISS in lockstep with Ibex. It uses the **RISC-V Formal Interface (RVFI)** to extract execution data (PC, register writes, memory addresses) from the RTL and passes it to Spike via DPI calls like `step()` [doc/03_reference/cosim.rst:87-91](). This ensures that any architectural mismatch is caught immediately at the instruction retirement boundary.

For details on the DPI interface and Spike configuration, see [Co-simulation with Spike](#4.3).

## Functional Coverage

Verification progress is measured using a detailed functional coverage model. This includes:
*   **Instruction Coverage:** Ensuring all ISA extensions (M, C, B) and their operand combinations are exercised.
*   **CSR Coverage:** Tracking access modes and bit-level toggles for all implemented CSRs.
*   **Interface Coverage:** Monitoring PMP, LSU, and interrupt pin activity via `core_ibex_fcov_if` and `core_ibex_pmp_fcov_if`.

For details on the coverage plan and implementation, see [Functional Coverage](#4.4).

## Instruction Cache Verification

The Ibex Instruction Cache (`ibex_icache`) has a standalone UVM testbench. Because the cache's primary purpose is performance (avoiding fetches), the testbench focuses on data integrity and ECC error injection rather than cycle-accurate performance modeling [dv/uvm/icache/doc/ibex_icache_dv_plan.md:25-30]().

### System-to-Code Mapping: ICache DV
```mermaid
graph LR
    subgraph "ICache Testbench [tb.sv]"
        CORE_DRV["Core Agent<br/>'ibex_icache_core_agent'"]
        MEM_SLV["Mem Agent<br/>'ibex_icache_mem_agent'"]
        ECC_INJ["ECC Agent<br/>'ibex_icache_ecc_agent'"]
        SCB["Scoreboard<br/>'ibex_icache_scoreboard'"]
    end

    ICACHE["DUT<br/>'ibex_icache'"]

    CORE_DRV -- "req_i" --> ICACHE
    ICACHE -- "instr_req_o" --> MEM_SLV
    ECC_INJ -- "XOR Mask" --> ICACHE
    CORE_DRV -.-> SCB
    MEM_SLV -.-> SCB
```
Sources: [dv/uvm/icache/doc/ibex_icache_dv_plan.md:39-80](), [rtl/ibex_icache.sv:1-50]()

For details on the ICache verification environment, see [Instruction Cache Verification](#4.5).

## Formal Verification

Formal verification is used where dynamic simulation is exhaustive or insufficient:
*   **Sail Reference Trace:** Proving end-to-end trace equivalence against the Sail RISC-V formal model.
*   **CSR Register Model:** Using formal tools to verify the auto-generated CSR logic against the specification.
*   **FPV for ICache:** Using Formal Property Verification (FPV) to verify the cache controller's state machine transitions and ECC logic.

For details on the formal tools and property files, see [Formal Verification](#4.6).

---

