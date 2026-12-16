# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [ci/install-build-deps.sh](ci/install-build-deps.sh)
- [ci/run-cosim-test.sh](ci/run-cosim-test.sh)
- [doc/01_overview/licensing.rst](doc/01_overview/licensing.rst)
- [doc/01_overview/targets.rst](doc/01_overview/targets.rst)
- [doc/02_user/configuration.rst](doc/02_user/configuration.rst)
- [doc/02_user/examples.rst](doc/02_user/examples.rst)
- [doc/02_user/getting_started.rst](doc/02_user/getting_started.rst)
- [doc/02_user/index.rst](doc/02_user/index.rst)
- [doc/02_user/system_requirements.rst](doc/02_user/system_requirements.rst)
- [doc/03_reference/instruction_decode_execute.rst](doc/03_reference/instruction_decode_execute.rst)
- [doc/_static/theme_overrides.css](doc/_static/theme_overrides.css)
- [doc/conf.py](doc/conf.py)
- [dv/riscv_compliance/ibex_riscv_compliance.core](dv/riscv_compliance/ibex_riscv_compliance.core)
- [dv/uvm/core_ibex/riscv_dv_extension/csr_description.yaml](dv/uvm/core_ibex/riscv_dv_extension/csr_description.yaml)
- [dv/uvm/core_ibex/scripts/directed_test_schema.py](dv/uvm/core_ibex/scripts/directed_test_schema.py)
- [dv/uvm/core_ibex/scripts/objdump.sh](dv/uvm/core_ibex/scripts/objdump.sh)
- [dv/uvm/core_ibex/scripts/prettify.sh](dv/uvm/core_ibex/scripts/prettify.sh)
- [dv/verilator/simple_system_cosim/ibex_simple_system_cosim.core](dv/verilator/simple_system_cosim/ibex_simple_system_cosim.core)
- [examples/simple_system/ibex_simple_system.core](examples/simple_system/ibex_simple_system.core)
- [examples/simple_system/spike-simple-system.sh](examples/simple_system/spike-simple-system.sh)
- [ibex_core.core](ibex_core.core)
- [ibex_top.core](ibex_top.core)
- [ibex_top_tracing.core](ibex_top_tracing.core)
- [python-requirements.txt](python-requirements.txt)
- [syn/lec_sv2v.sh](syn/lec_sv2v.sh)
- [syn/python/build_translated_names.py](syn/python/build_translated_names.py)
- [syn/python/get_kge.py](syn/python/get_kge.py)
- [syn/python/translate_timing_csv.py](syn/python/translate_timing_csv.py)
- [syn/syn_setup.example.sh](syn/syn_setup.example.sh)
- [syn/translate_timing_rpts.sh](syn/translate_timing_rpts.sh)
- [util/check_tool_requirements.py](util/check_tool_requirements.py)

</details>



This page provides a technical guide for setting up the Ibex RISC-V development environment, building the core using the FuseSoC build system, and running initial simulations using the provided "Simple System" example.

## Environment Setup

Ibex requires several system-level dependencies and a RISC-V toolchain to compile software and run simulations. The project provides a reference installation script for Ubuntu-based systems [ci/install-build-deps.sh:31-93]().

### Core Dependencies
*   **Python 3**: Used for build orchestration and configuration management [ci/install-build-deps.sh:42-47]().
*   **FuseSoC**: The package manager and build abstraction tool used by Ibex [python-requirements.txt:5-5]().
*   **Verilator**: The primary open-source simulator used for linting and functional simulation [ci/install-build-deps.sh:68-72]().
*   **RISC-V Toolchain**: A `rv32` toolchain is required for compiling software examples [ci/install-build-deps.sh:101-107]().

### Build System Infrastructure
Ibex uses FuseSoC to manage IP dependencies and tool flows. Each component is defined in a `.core` file (CAPI2 format).

| Component | Core File | Role |
| :--- | :--- | :--- |
| **Ibex Core** | `ibex_core.core` | Defines the CPU pipeline and internal logic [ibex_core.core:5-6](). |
| **Ibex Top** | `ibex_top.core` | Wraps the core with register file selections and security features [ibex_top.core:5-27](). |
| **Simple System** | `ibex_simple_system.core` | A simulation-targeted SoC for running binaries [examples/simple_system/ibex_simple_system.core:5-6](). |

**Sources:** [ci/install-build-deps.sh:1-108](), [python-requirements.txt:1-30](), [ibex_core.core:1-40](), [ibex_top.core:1-28]()

## Building and Simulating Ibex

The fastest way to get started is by using the `ibex_simple_system`. This target integrates the Ibex core with a basic memory-mapped environment and a Verilator-based C++ testbench [examples/simple_system/ibex_simple_system.core:174-198]().

### Build Flow Diagram
The following diagram illustrates how FuseSoC processes the RTL and C++ sources to produce a simulation executable.

**Title: FuseSoC to Verilator Build Flow**
```mermaid
graph TD
    subgraph "Source Space"
        RTL["rtl/ibex_core.sv"]
        TOP["rtl/ibex_top.sv"]
        SIM_CC["ibex_simple_system_main.cc"]
        CORE_FILE["ibex_simple_system.core"]
    end

    subgraph "FuseSoC Logic"
        CORE_FILE -->|targets: sim| FS_TARGET["lowrisc:ibex:ibex_simple_system"]
        FS_TARGET -->|depend| DEP_CORE["lowrisc:ibex:ibex_simple_system_core"]
    end

    subgraph "Code Entities"
        DEP_CORE --> V_GEN["Verilator Generation"]
        SIM_CC --> V_GEN
        V_GEN --> BIN["Vibex_simple_system (Executable)"]
    end

    BIN -->|--meminit| RAM["Instruction RAM"]
```
**Sources:** [examples/simple_system/ibex_simple_system.core:135-198](), [ibex_top.core:8-28](), [ibex_core.core:8-39]()

### Running a Simulation
To run a simulation, you must provide a compiled RISC-V ELF or VMEM file to initialize the system memory.

1.  **Build the Simulator**:
    ```bash
    fusesoc --cores-root=. run --target=sim --setup --build lowrisc:ibex:ibex_simple_system
    ```
2.  **Execute a Binary**:
    The simulation executable accepts the `--meminit` parameter to load software [ci/run-cosim-test.sh:27-27]().
    ```bash
    ./build/lowrisc_ibex_ibex_simple_system_0/sim-verilator/Vibex_simple_system --meminit=ram,path/to/software.elf
    ```

**Sources:** [examples/simple_system/ibex_simple_system.core:174-198](), [ci/run-cosim-test.sh:26-31]()

## Configuration Management

Ibex is highly parameterized, allowing users to trade off area for performance or security features. These are passed via FuseSoC parameters which map to SystemVerilog parameters in `ibex_core.sv` [ibex_core.core:49-170]().

### Key Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `RV32M` | `str` | Multiplier implementation (`ibex_pkg::RV32MFast` or `Slow`) [ibex_core.core:69-73](). |
| `RegFile` | `str` | Register file type: `RegFileFF`, `RegFileFPGA`, or `RegFileLatch` [ibex_core.core:87-91](). |
| `ICache` | `int` | Enables the instruction cache (0/1) [ibex_core.core:93-97](). |
| `PMPEnable` | `int` | Enables Physical Memory Protection [ibex_core.core:141-145](). |
| `SecureIbex` | `int` | Enables security hardening (experimental) [ibex_core.core:129-133](). |

### Mapping Parameters to Code
The diagram below shows how a high-level FuseSoC configuration is propagated down to the RTL modules.

**Title: Parameter Propagation Path**
```mermaid
graph LR
    subgraph "FuseSoC (ibex_top.core)"
        P1["parameter: RV32M"]
        P2["parameter: RegFile"]
    end

    subgraph "RTL Entity: ibex_top"
        T_TOP["rtl/ibex_top.sv"]
        T_TOP -->|instantiates| T_CORE["rtl/ibex_core.sv"]
        T_TOP -->|selects| RF["ibex_register_file_*.sv"]
    end

    subgraph "RTL Entity: ibex_core"
        T_CORE -->|param: RV32M| MULT["rtl/ibex_multdiv_*.sv"]
    end

    P1 --> T_TOP
    P2 --> T_TOP
```
**Sources:** [ibex_top.core:53-159](), [ibex_core.core:64-170](), [ibex_top.core:22-27]()

## Directory Layout

A brief overview of the repository structure to help new users navigate the codebase:

*   `rtl/`: Contains the SystemVerilog source code for the Ibex core [ibex_core.core:18-38]().
*   `examples/`: Contains the `simple_system` and other integration examples [examples/simple_system/ibex_simple_system.core:5-6]().
*   `dv/`: Design Verification folder, including compliance tests and UVM testbenches [dv/riscv_compliance/ibex_riscv_compliance.core:5-6]().
*   `vendor/`: Third-party dependencies managed via `util/vendor.py`.
*   `doc/`: Technical documentation and Sphinx configuration [doc/conf.py:5-12]().

**Sources:** [ibex_core.core:8-40](), [examples/simple_system/ibex_simple_system.core:1-14](), [dv/riscv_compliance/ibex_riscv_compliance.core:1-15]()

---

# Page: Synthesis Targets and Integration

# Synthesis Targets and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/02_user/integration.rst](doc/02_user/integration.rst)
- [doc/index.rst](doc/index.rst)
- [dv/riscv_compliance/rtl/ibex_riscv_compliance.sv](dv/riscv_compliance/rtl/ibex_riscv_compliance.sv)
- [dv/uvm/core_ibex/tb/core_ibex_tb_top.sv](dv/uvm/core_ibex/tb/core_ibex_tb_top.sv)
- [examples/simple_system/rtl/ibex_simple_system.sv](examples/simple_system/rtl/ibex_simple_system.sv)
- [rtl/ibex_lockstep.sv](rtl/ibex_lockstep.sv)
- [rtl/ibex_top.sv](rtl/ibex_top.sv)
- [rtl/ibex_top_tracing.sv](rtl/ibex_top_tracing.sv)
- [syn/README.md](syn/README.md)
- [syn/python/flow_utils.py](syn/python/flow_utils.py)
- [syn/rtl/latch_map.v](syn/rtl/latch_map.v)
- [syn/rtl/prim_clock_gating.v](syn/rtl/prim_clock_gating.v)
- [syn/syn_yosys.sh](syn/syn_yosys.sh)
- [syn/tcl/lr_synth_flow_var_setup.tcl](syn/tcl/lr_synth_flow_var_setup.tcl)
- [syn/tcl/sta_utils.tcl](syn/tcl/sta_utils.tcl)
- [syn/tcl/yosys_run_synth.tcl](syn/tcl/yosys_run_synth.tcl)

</details>



This page describes the ASIC and FPGA synthesis targets for the Ibex RISC-V core, guidelines for integrating the core into a larger System-on-Chip (SoC), and the detailed interface of the `ibex_top` module.

## Integration Overview

The Ibex core is designed as a standalone, highly-parameterizable component. The primary entry point for integration is the `ibex_top` module [rtl/ibex_top.sv:15-60](). The core logic is intentionally separated from technology-specific components like RAMs and register files to facilitate diverse synthesis targets and security features such as lockstep execution [doc/02_user/integration.rst:6-8]().

### Core Instantiation and Data Flow
The diagram below illustrates the high-level data flow between the Ibex core and the surrounding SoC environment.

**Ibex Integration Data Flow**
```mermaid
graph LR
    subgraph "SoC_Environment"
        MEM_BUS["System Bus / Interconnect"]
        IRQ_CTRL["Interrupt Controller"]
        DEBUG_MOD["Debug Module (JTAG/DTM)"]
    end

    subgraph "ibex_top [rtl/ibex_top.sv]"
        CORE["ibex_core"]
        REGFILE["Register File [ibex_register_file_ff.sv]"]
        ICACHE["Instruction Cache [ibex_icache.sv]"]
    end

    MEM_BUS <-->|"Instruction Interface [instr_*]"| ICACHE
    MEM_BUS <-->|"Data Interface [data_*]"| CORE
    IRQ_CTRL -->|"Interrupts [irq_*]"| CORE
    DEBUG_MOD -->|"Debug Req [debug_req_i]"| CORE
    CORE -->|"Crash Dump [crash_dump_o]"| DEBUG_MOD
```
**Sources:** [rtl/ibex_top.sv:75-115](), [doc/02_user/integration.rst:6-15]()

---

## Synthesis Targets

Ibex supports a variety of synthesis targets, ranging from experimental open-source ASIC flows to commercial FPGA deployments.

### ASIC Synthesis (Yosys/OpenSTA)
Ibex includes an experimental synthesis flow using **Yosys** for logic synthesis and **OpenSTA** for static timing analysis [syn/README.md:7-8]().
- **Toolchain Requirements:** Python 3.5+, `sv2v`, Yosys, and OpenSTA [syn/README.md:27-33]().
- **Flow Process:** Because Yosys does not support the full SystemVerilog set used in Ibex, the `sv2v` tool is used to convert RTL to Verilog before processing [syn/README.md:21-23]().
- **Primitives:** The flow maps generic primitives (e.g., `prim_buf`, `prim_flop`) to technology-specific cells defined in a provided Liberty (.lib) file [syn/syn_yosys.sh:35-44](), [syn/tcl/yosys_run_synth.tcl:52-53]().

### FPGA Synthesis
For FPGA targets, the `RegFile` parameter should be set to `ibex_pkg::RegFileFPGA` [doc/02_user/integration.rst:13-15](). This implementation is optimized for the lookup table (LUT) and block RAM (BRAM) structures found in FPGAs, ensuring efficient resource utilization.

### Register File Implementations
The choice of register file is critical for the synthesis target [doc/02_user/integration.rst:10-15]():
| Implementation | Parameter Value | Target Use Case |
| :--- | :--- | :--- |
| **Flip-Flop** | `RegFileFF` | Standard ASIC flow (default) |
| **Latch-based** | `RegFileLatch` | Area-optimized ASIC flow |
| **FPGA** | `RegFileFPGA` | FPGA (Xilinx, Intel, etc.) |

**Sources:** [doc/02_user/integration.rst:10-15](), [rtl/ibex_top.sv:28](), [syn/syn_yosys.sh:99-102]()

---

## The ibex_top Interface

The `ibex_top` module provides the physical signaling required to connect the core to memory and peripherals.

### Memory Interfaces
Ibex uses two independent interfaces for instructions and data, following a Harvard architecture. Both interfaces use a simple request/grant protocol [rtl/ibex_top.sv:75-95]().

| Signal | Direction | Description |
| :--- | :--- | :--- |
| `instr_req_o` | Output | Request for a new instruction fetch. |
| `instr_gnt_i` | Input | Memory system acknowledges the request. |
| `instr_addr_o`| Output | 32-bit address for the instruction fetch. |
| `instr_rdata_i`| Input | 32-bit instruction data returned from memory. |
| `data_req_o`  | Output | Request for a data memory access (Load/Store). |
| `data_we_o`   | Output | Write enable (1 for Store, 0 for Load). |
| `data_be_o`   | Output | Byte enable for sub-word accesses. |

### System Signals
- **Clock and Reset:** `clk_i` and `rst_ni` (active-low) [rtl/ibex_top.sv:62-63]().
- **Configuration:** `hart_id_i` (Hardware Thread ID) and `boot_addr_i` (Initial PC after reset) [rtl/ibex_top.sv:72-73]().
- **Interrupts:** Supports `irq_software_i`, `irq_timer_i`, `irq_external_i`, and 15 fast interrupts `irq_fast_i` [rtl/ibex_top.sv:98-101]().

**Interface Entity Mapping**
```mermaid
graph TD
    subgraph "Interface_Signals [rtl/ibex_top.sv]"
        subgraph "Memory_IO"
            INSTR["Instruction Bus: instr_*"]
            DATA["Data Bus: data_*"]
        end
        subgraph "Control_IO"
            IRQ["Interrupts: irq_*"]
            DBG["Debug: debug_req_i"]
            SEC["Scrambling: scramble_*"]
        end
    end

    subgraph "Internal_Logic"
        L_CORE["ibex_core [rtl/ibex_core.sv]"]
        L_LS["ibex_lockstep [rtl/ibex_lockstep.sv]"]
    end

    INSTR <--> L_CORE
    DATA <--> L_CORE
    IRQ --> L_CORE
    DBG --> L_CORE
    SEC <--> L_CORE
    L_CORE --- L_LS
```
**Sources:** [rtl/ibex_top.sv:60-115](), [rtl/ibex_lockstep.sv:11-54]()

---

## Integration Guidelines

### Primitives and Vendor Logic
Ibex relies on several primitive modules located outside the core RTL. These must be provided or mapped during integration [doc/02_user/integration.rst:31-34]():
- **`prim_clock_gating`**: Required for power management [doc/02_user/integration.rst:43]().
- **`prim_ram_1p`**: Required if the Instruction Cache (`ICache`) is enabled [doc/02_user/integration.rst:50-51]().
- **`prim_secded_inv_39_32`**: Required for integrity checking when `SecureIbex` is enabled [doc/02_user/integration.rst:56-57]().

### Secure Configuration and Lockstep
When `SecureIbex` is set to `1`, the core can be integrated in a lockstep configuration [rtl/ibex_top.sv:36-37](). The `ibex_lockstep` module instantiates a "shadow" copy of the core logic, which runs with a `LockstepOffset` delay to protect against transient faults [rtl/ibex_lockstep.sv:5-9]().
- **Shadow Outputs:** The top-level provides shadow signals (e.g., `data_req_shadow_o`) to allow the SoC to verify bus integrity [rtl/ibex_lockstep.sv:113-121]().

### Identification CSRs
Implementers should configure the `CsrMvendorId` and `CsrMimpId` parameters [rtl/ibex_top.sv:54-59](). By default, Ibex identifies with an Architecture ID (`marchid`) of 22 [doc/02_user/integration.rst:24-25]().

**Sources:** [doc/02_user/integration.rst:17-29](), [doc/02_user/integration.rst:40-62](), [rtl/ibex_lockstep.sv:5-12]()

---

# Page: Core Architecture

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

# Page: Pipeline Design

# Pipeline Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/index.rst](doc/index.rst)
- [dv/uvm/icache/dv/fcov/ibex_icache_fcov.core](dv/uvm/icache/dv/fcov/ibex_icache_fcov.core)
- [dv/uvm/icache/dv/fcov/ibex_icache_fcov_bind.sv](dv/uvm/icache/dv/fcov/ibex_icache_fcov_bind.sv)
- [dv/uvm/icache/dv/fcov/ibex_icache_fcov_if.sv](dv/uvm/icache/dv/fcov/ibex_icache_fcov_if.sv)
- [lint/verilator_waiver.vlt](lint/verilator_waiver.vlt)
- [rtl/ibex_alu.sv](rtl/ibex_alu.sv)
- [rtl/ibex_compressed_decoder.sv](rtl/ibex_compressed_decoder.sv)
- [rtl/ibex_controller.sv](rtl/ibex_controller.sv)
- [rtl/ibex_core.f](rtl/ibex_core.f)
- [rtl/ibex_core.sv](rtl/ibex_core.sv)
- [rtl/ibex_counter.sv](rtl/ibex_counter.sv)
- [rtl/ibex_cs_registers.sv](rtl/ibex_cs_registers.sv)
- [rtl/ibex_decoder.sv](rtl/ibex_decoder.sv)
- [rtl/ibex_ex_block.sv](rtl/ibex_ex_block.sv)
- [rtl/ibex_fetch_fifo.sv](rtl/ibex_fetch_fifo.sv)
- [rtl/ibex_id_stage.sv](rtl/ibex_id_stage.sv)
- [rtl/ibex_if_stage.sv](rtl/ibex_if_stage.sv)
- [rtl/ibex_load_store_unit.sv](rtl/ibex_load_store_unit.sv)
- [rtl/ibex_multdiv_fast.sv](rtl/ibex_multdiv_fast.sv)
- [rtl/ibex_multdiv_slow.sv](rtl/ibex_multdiv_slow.sv)
- [rtl/ibex_pkg.sv](rtl/ibex_pkg.sv)
- [rtl/ibex_prefetch_buffer.sv](rtl/ibex_prefetch_buffer.sv)
- [rtl/ibex_tracer.sv](rtl/ibex_tracer.sv)
- [rtl/ibex_tracer_pkg.sv](rtl/ibex_tracer_pkg.sv)
- [rtl/ibex_wb_stage.sv](rtl/ibex_wb_stage.sv)
- [util/Makefile](util/Makefile)

</details>



This document describes the pipeline architecture of the Ibex RISC-V processor core. It covers the pipeline stages, their functions, control and data flow between stages, and the configurable options that affect pipeline behavior. For information about specific functional blocks like the register file implementations, see [Register File Implementations](#2.2), or for the instruction cache, see [Instruction Cache](#2.3).

## Overview of Pipeline Architecture

Ibex features a configurable pipeline architecture that can operate in either a 2-stage or 3-stage configuration, depending on the `WritebackStage` parameter. This flexibility allows the core to be optimized for different performance and area requirements.

```mermaid
flowchart LR
    subgraph "2-stage Pipeline (WritebackStage=0)"
        [ibex_if_stage] -- "instr_valid_id_o" --> [ibex_id_stage]
        [ibex_id_stage] -- "result_ex_o" --> [ibex_id_stage]
    end
```

```mermaid
flowchart LR
    subgraph "3-stage Pipeline (WritebackStage=1)"
        [ibex_if_stage] -- "instr_valid_id_o" --> [ibex_id_stage]
        [ibex_id_stage] -- "wb_exception_o" --> [ibex_wb_stage]
        [ibex_wb_stage] -- "rf_wdata_wb_o" --> [ibex_id_stage]
    end
```

Sources: [rtl/ibex_core.sv:29-30](), [rtl/ibex_core.sv:814-819]().

## Pipeline Stages in Detail

### Instruction Fetch (IF) Stage

The Instruction Fetch stage, implemented in `ibex_if_stage.sv`, is responsible for retrieving instructions from memory and delivering them to the ID stage. It manages the program counter (PC), handles instruction misalignment, and can optionally include branch prediction and instruction cache capabilities.

```mermaid
flowchart TB
    subgraph IF_Stage["ibex_if_stage"]
        direction TB
        pc_mux["pc_mux_i (PC Selector)"] --> prefetch["ibex_prefetch_buffer"]
        prefetch --> fifo["ibex_fetch_fifo"]
        fifo --> comp_decode["ibex_compressed_decoder"]
        
        subgraph Optional["Optional Components"]
            direction TB
            icache["ibex_icache"]
            bp["ibex_branch_predict"]
        end
        
        icache -.-> prefetch
        bp -.-> pc_mux
    end
    
    pc_mux --> |"pc_if_o"| ID["ibex_id_stage"]
    comp_decode --> |"instr_rdata_id_o"| ID
```

Key signals from IF to ID stage:
- `instr_valid_id_o` - Instruction in IF/ID register is valid [rtl/ibex_if_stage.sv:64-64]().
- `instr_rdata_id_o` - Instruction data [rtl/ibex_if_stage.sv:66-66]().
- `pc_id_o` - Program counter value for the instruction [rtl/ibex_if_stage.sv:87-87]().

Sources: [rtl/ibex_if_stage.sv:16-126](), [rtl/ibex_core.sv:417-513]().

### Instruction Decode/Execute (ID/EX) Stage

The ID/EX stage, implemented in `ibex_id_stage.sv`, handles instruction decoding via `ibex_decoder.sv`, register file access, and instruction execution. It contains the main `ibex_controller`, `ibex_alu`, and units for multiplication/division (`ibex_multdiv_fast` or `ibex_multdiv_slow`) and load/store operations (`ibex_load_store_unit`).

```mermaid
flowchart TB
    subgraph ID_EX_Stage["ibex_id_stage"]
        direction TB
        decoder["ibex_decoder"] --> controller["ibex_controller"]
        
        decoder --> |"alu_operator_o"| alu["ibex_alu"]
        decoder --> |"rf_ren_a/b_o"| rf["Register File Interface"]
        decoder --> |"mult_en_o"| multdiv["ibex_multdiv_fast/slow"]
        decoder --> |"data_req_o"| lsu["ibex_load_store_unit"]
        
        controller --> |"stall_id_i"| rf
        controller --> |"pc_set_o"| IF["ibex_if_stage"]
    end
    
    IF --> |"instr_rdata_i"| decoder
    rf --> |"rf_rdata_a/b_i"| alu
    alu --> |"result_ex_o"| WB["ibex_wb_stage"]
    multdiv --> |"multdiv_result_o"| WB
    lsu --> |"data_addr_o"| MEM["Data Bus"]
```

Key components:
- **ibex_decoder**: Combinatorial module converting instruction bits to control signals [rtl/ibex_decoder.sv:16-99]().
- **ibex_controller**: The central FSM managing pipeline flow, interrupts, and exceptions [rtl/ibex_controller.sv:13-113]().
- **ibex_alu**: Performs core arithmetic and logic [rtl/ibex_id_stage.sv:71-73]().
- **ibex_load_store_unit (LSU)**: Manages data memory transactions, including misaligned accesses [rtl/ibex_load_store_unit.sv:17-71]().

Sources: [rtl/ibex_id_stage.sv:20-193](), [rtl/ibex_decoder.sv:128-140](), [rtl/ibex_controller.sv:116-150]().

### Writeback (WB) Stage

When configured with `WritebackStage=1`, the Writeback stage (`ibex_wb_stage.sv`) separates execution and register writeback. This stage holds results from the execution unit and memory operations until they can be committed to the register file.

```mermaid
flowchart LR
    subgraph WB_Stage["ibex_wb_stage"]
        direction TB
        wb_mux["rf_wdata_wb_o Selector"]
        wb_regs["rf_wdata_wb_q"]
    end
    
    ID_EX["ibex_id_stage"] --> |"result_ex_i"| wb_regs
    LSU["ibex_load_store_unit"] --> |"lsu_rdata_i"| wb_regs
    wb_regs --> wb_mux
    wb_mux --> |"rf_wdata_wb_o"| RF["Register File"]
```

Key functions:
- Buffers results from `result_ex_i` and `lsu_rdata_i` [rtl/ibex_id_stage.sv:154-155]().
- Manages writeback to the register file via `rf_wdata_wb_o` [rtl/ibex_core.sv:90-90]().
- Provides data for forwarding to the ID stage to resolve RAW hazards [rtl/ibex_id_stage.sv:169-170]().

Sources: [rtl/ibex_core.sv:814-858](), [rtl/ibex_id_stage.sv:420-430]().

## Pipeline Control and Hazard Management

### Control Flow

The `ibex_controller` FSM manages the overall pipeline operation, handling stalls, flushes, interrupts, and debug events. The state machine transitions between states like `RESET`, `FIRST_FETCH`, `DECODE`, and `FLUSH` [rtl/ibex_pkg.sv:283-294]().

```mermaid
stateDiagram-v2
    [*] --> RESET
    RESET --> BOOT_SET
    BOOT_SET --> FIRST_FETCH
    FIRST_FETCH --> DECODE: instr_valid_i
    DECODE --> DECODE: Normal Run
    DECODE --> FLUSH: Exception/MRET/DRET
    FLUSH --> DECODE
    DECODE --> IRQ_TAKEN: irq_pending_i
    IRQ_TAKEN --> DECODE
    DECODE --> SLEEP: WFI
    SLEEP --> FIRST_FETCH: Wakeup
```

Sources: [rtl/ibex_controller.sv:116-143](), [rtl/ibex_controller.sv:452-730]().

### Data Hazards and Forwarding

Ibex implements forwarding to mitigate data hazards. When `WritebackStage` is enabled, results from the WB stage can be forwarded to the ID stage if a register match is detected via `rf_rd_a_wb_match_o` and `rf_rd_b_wb_match_o` [rtl/ibex_id_stage.sv:169-170]().

Sources: [rtl/ibex_id_stage.sv:260-263](), [rtl/ibex_id_stage.sv:685-690]().

### Control Hazards

Branch and jump instructions cause control hazards. Ibex handles these by flushing the pipeline and updating the PC via `pc_set_o` [rtl/ibex_controller.sv:52-52](). If `BranchPredictor` is enabled, the core uses `ibex_branch_predict` to minimize penalties [rtl/ibex_if_stage.sv:30-30]().

Sources: [rtl/ibex_if_stage.sv:201-205](), [rtl/ibex_controller.sv:68-73]().

## Configuration Options Affecting Pipeline Behavior

| Parameter | Description | Effect on Pipeline |
|-----------|-------------|-------------------|
| `WritebackStage` | Enable separate writeback stage | Toggles between 2-stage and 3-stage pipeline [rtl/ibex_core.sv:30-30](). |
| `BranchTargetALU` | Dedicated branch target ALU | Calculates branch targets in parallel with the main ALU [rtl/ibex_core.sv:29-29](). |
| `ICache` | Enable instruction cache | Adds `ibex_icache` to the IF stage [rtl/ibex_core.sv:31-31](). |
| `RV32M` | Multiply/divide type | Selects between `ibex_multdiv_fast` or `ibex_multdiv_slow` [rtl/ibex_core.sv:26-26](). |
| `BranchPredictor` | Enable branch prediction | Adds static or dynamic branch prediction logic [rtl/ibex_core.sv:36-36](). |

Sources: [rtl/ibex_core.sv:16-56](), [rtl/ibex_if_stage.sv:16-32]().

## Exception and Interrupt Handling

When an exception or interrupt occurs, the `ibex_controller` triggers a `FLUSH` [rtl/ibex_pkg.sv:290-290](). The `ibex_cs_registers` module saves the current PC to `mepc` or `depc` and updates `mcause` [rtl/ibex_cs_registers.sv:103-110]().

Sources: [rtl/ibex_controller.sv:185-215](), [rtl/ibex_cs_registers.sv:566-773]().

## Performance Monitoring

The core provides performance monitoring via signals like `instr_ret_i` (instruction retired) and `iside_wait_i` (instruction-side wait) which are fed into `ibex_cs_registers` for hardware performance counters [rtl/ibex_cs_registers.sv:116-128]().

Sources: [rtl/ibex_cs_registers.sv:115-128](), [rtl/ibex_id_stage.sv:184-191]().

---

# Page: Register File Implementations

# Register File Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/03_reference/exception_interrupts.rst](doc/03_reference/exception_interrupts.rst)
- [doc/03_reference/icache.rst](doc/03_reference/icache.rst)
- [doc/03_reference/instruction_fetch.rst](doc/03_reference/instruction_fetch.rst)
- [doc/03_reference/performance_counters.rst](doc/03_reference/performance_counters.rst)
- [doc/03_reference/register_file.rst](doc/03_reference/register_file.rst)
- [doc/03_reference/security.rst](doc/03_reference/security.rst)
- [dv/uvm/core_ibex/ibex_dv.f](dv/uvm/core_ibex/ibex_dv.f)
- [rtl/ibex_register_file_ff.sv](rtl/ibex_register_file_ff.sv)
- [rtl/ibex_register_file_fpga.sv](rtl/ibex_register_file_fpga.sv)
- [rtl/ibex_register_file_latch.sv](rtl/ibex_register_file_latch.sv)

</details>



This page documents the different register file implementations available in the Ibex RISC-V core. The register file contains the CPU's general-purpose registers (GPRs) which are directly accessible to instructions. Ibex provides three distinct register file implementations, each optimized for different target technologies and use cases.

## Overview

Ibex offers three register file implementations, selected via the `RegFile` parameter defined in `ibex_pkg.sv` [rtl/ibex_pkg.sv]().

1.  **Flip-Flop Based (FF)**: Uses standard flip-flops to store register values.
2.  **FPGA-Optimized**: Designed to efficiently map to FPGA memory primitives (e.g., RAM32M).
3.  **Latch-Based**: Uses level-sensitive latches for reduced area in ASIC implementations.

All implementations support both RV32I (32 registers) and RV32E (16 registers) ISA variants [doc/03_reference/register_file.rst:7-8]() and maintain the RISC-V requirement that register `x0` is hardwired to zero [rtl/ibex_register_file_ff.sv:9]().

### Implementation Selection Logic

The following diagram shows how the `RegFile` parameter maps to specific RTL entities.

```mermaid
flowchart TD
    subgraph "Selection Logic in ibex_top.sv"
        Param["RegFile Parameter"]
        
        Param -- "ibex_pkg::RegFileFF" --> FF_Inst["Module: ibex_register_file_ff"]
        Param -- "ibex_pkg::RegFileFPGA" --> FPGA_Inst["Module: ibex_register_file_fpga"]
        Param -- "ibex_pkg::RegFileLatch" --> Latch_Inst["Module: ibex_register_file_latch"]
    end
    
    FF_Inst --> FF_File["File: rtl/ibex_register_file_ff.sv"]
    FPGA_Inst --> FPGA_File["File: rtl/ibex_register_file_fpga.sv"]
    Latch_Inst --> Latch_File["File: rtl/ibex_register_file_latch.sv"]
```

Sources: [rtl/ibex_top.sv:1-85](), [doc/03_reference/register_file.rst:13-15](), [rtl/ibex_register_file_ff.sv:13-18](), [rtl/ibex_register_file_fpga.sv:14-19](), [rtl/ibex_register_file_latch.sv:14-19]()

## Register File Interface

All implementations share a common interface for integration into the Ibex pipeline. The register file provides two asynchronous read ports and one synchronous write port [doc/03_reference/register_file.rst:10-11]().

```mermaid
graph TB
    subgraph "Core Pipeline"
        ID["ibex_id_stage.sv"]
        WB["ibex_wb_stage.sv"]
    end
    
    subgraph "Register File Entity"
        direction TB
        R1["Read Port A"]
        R2["Read Port B"]
        W1["Write Port A"]
    end
    
    ID -- "raddr_a_i / raddr_b_i" --> R1
    ID -- "raddr_a_i / raddr_b_i" --> R2
    R1 -- "rdata_a_o" --> ID
    R2 -- "rdata_b_o" --> ID
    
    WB -- "waddr_a_i / wdata_a_i / we_a_i" --> W1
```

Key signals across all implementations:
*   **Read Ports**: `raddr_a_i`, `rdata_a_o`, `raddr_b_i`, `rdata_b_o` [rtl/ibex_register_file_ff.sv:28-33]().
*   **Write Port**: `waddr_a_i`, `wdata_a_i`, `we_a_i` [rtl/ibex_register_file_ff.sv:37-39]().
*   **Security/Testing**: `test_en_i`, `dummy_instr_id_i`, `dummy_instr_wb_i` [rtl/ibex_register_file_ff.sv:23-25]().

Sources: [rtl/ibex_register_file_ff.sv:13-40](), [rtl/ibex_id_stage.sv:1-70](), [rtl/ibex_wb_stage.sv:1-69]()

## Implementation Details

### Flip-Flop Based Register File (`ibex_register_file_ff.sv`)
This implementation uses positive-edge-triggered flip-flops. It is the default choice and is highly recommended for **Verilator** simulations [doc/03_reference/register_file.rst:19-24]().

*   **Logic**: Uses a `genvar` loop to create `NUM_WORDS-1` flip-flops [rtl/ibex_register_file_ff.sv:58-70]().
*   **Register 0**: Hard-wired to `WordZeroVal` (usually 0) unless `DummyInstructions` is enabled [rtl/ibex_register_file_ff.sv:93-99]().

Sources: [rtl/ibex_register_file_ff.sv:6-12](), [rtl/ibex_register_file_ff.sv:58-70]()

### FPGA-Optimized Register File (`ibex_register_file_fpga.sv`)
Designed to infer RAM primitives like Xilinx **RAM32M**. It uses a synchronous write and asynchronous read pattern [rtl/ibex_register_file_fpga.sv:11-13]().

*   **Memory Array**: Defined as `logic [DataWidth-1:0] mem[NUM_WORDS]` [rtl/ibex_register_file_fpga.sv:43]().
*   **Write Logic**: Uses a standard `always @(posedge clk_i)` block to ensure RAM inference [rtl/ibex_register_file_fpga.sv:59-63]().
*   **Read Logic**: Uses continuous assignments with a check for address zero [rtl/ibex_register_file_fpga.sv:48-49]().

Sources: [rtl/ibex_register_file_fpga.sv:43-63](), [doc/03_reference/register_file.rst:26-36]()

### Latch-Based Register File (`ibex_register_file_latch.sv`)
Optimized for ASIC area efficiency. It uses level-sensitive latches and requires a technology-specific clock gating cell [doc/03_reference/register_file.rst:41-43]().

*   **Clock Gating**: Uses `prim_clock_gating` to generate `clk_int` for the whole file and `mem_clocks[x]` for individual registers [rtl/ibex_register_file_latch.sv:71-76](), [rtl/ibex_register_file_latch.sv:106-113]().
*   **Data Sampling**: Input data is first sampled into a flip-flop `wdata_a_q` before being written to latches [rtl/ibex_register_file_latch.sv:80-88]().
*   **Verilator**: This implementation is explicitly **not supported** in Verilator [rtl/ibex_register_file_latch.sv:161-166]().

Sources: [rtl/ibex_register_file_latch.sv:10-13](), [rtl/ibex_register_file_latch.sv:71-124]()

## Security Features

### Dummy Instruction Support
When `DummyInstructions` is enabled, register `x0` is no longer a simple constant. It behaves like a real register during dummy instructions to prevent attackers from identifying dummy operations via `x0` usage [rtl/ibex_register_file_ff.sv:72-91]().

*   **FF Implementation**: Uses `rf_r0_q` to store dummy data [rtl/ibex_register_file_ff.sv:77]().
*   **Latch Implementation**: Uses `mem_r0` and a dedicated `r0_clock` [rtl/ibex_register_file_latch.sv:132-152]().

Sources: [rtl/ibex_register_file_ff.sv:72-91](), [rtl/ibex_register_file_latch.sv:126-153](), [doc/03_reference/security.rst:41-47]()

### Register File ECC and Glitch Detection
When `SecureIbex` is enabled, additional security measures are active:
*   **ECC**: All reads are checked against ECC bits. Mismatches trigger an internal major alert [doc/03_reference/security.rst:81-86]().
*   **Write Enable Glitch**: The write enable signal is checked to be one-hot [doc/03_reference/security.rst:88-93]().
*   **Read Address Glitch**: Read addresses are converted to one-hot and checked for glitches [doc/03_reference/security.rst:95-102]().

Sources: [doc/03_reference/security.rst:81-102]()

## Trade-offs Summary

| Implementation | Primary Target | Area | Verilator Support | Inference |
| :--- | :--- | :--- | :--- | :--- |
| **FF** | Simulation / Generic | High | Yes | N/A |
| **FPGA** | FPGAs (Xilinx) | Low (LUTRAM) | Yes | RAM32M |
| **Latch** | ASIC | Lowest | No | N/A |

Sources: [doc/03_reference/register_file.rst:13-53]()

---

# Page: Instruction Cache

# Instruction Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/03_reference/exception_interrupts.rst](doc/03_reference/exception_interrupts.rst)
- [doc/03_reference/icache.rst](doc/03_reference/icache.rst)
- [doc/03_reference/instruction_fetch.rst](doc/03_reference/instruction_fetch.rst)
- [doc/03_reference/performance_counters.rst](doc/03_reference/performance_counters.rst)
- [doc/03_reference/register_file.rst](doc/03_reference/register_file.rst)
- [doc/03_reference/security.rst](doc/03_reference/security.rst)
- [dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_agent_cov.sv](dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_agent_cov.sv)
- [dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_bus_item.sv](dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_bus_item.sv)
- [dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_driver.sv](dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_driver.sv)
- [dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_if.sv](dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_if.sv)
- [dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_monitor.sv](dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_monitor.sv)
- [dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_protocol_checker.sv](dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_protocol_checker.sv)
- [dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_req_item.sv](dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_req_item.sv)
- [dv/uvm/icache/dv/tb/tb.sv](dv/uvm/icache/dv/tb/tb.sv)
- [ibex_icache.core](ibex_icache.core)
- [rtl/ibex_icache.sv](rtl/ibex_icache.sv)

</details>



This document explains the Instruction Cache (I$) module in Ibex, detailing its architecture, operation, ECC support, scrambling, and verification. The I$ is designed to improve CPU performance in systems with high instruction memory latency by caching frequently used instructions.

## Overview

The Instruction Cache integrates into the CPU by replacing the prefetch buffer, interfacing directly between the instruction memory bus and the Instruction Fetch (IF) stage. It provides a more efficient mechanism for fetching instructions, especially in systems where memory access has high latency.

The cache provides the following key features:
- Configurable cache size, line size, and number of ways.
- Optional ECC protection for cache memories (SECDED).
- Memory scrambling for security-critical applications.
- Branch-specific caching option (`BranchCache`).
- Cache invalidation support via `FENCE.I`.
- Speculative prefetching with multiple fill buffers.

The I$ operates with a ready/valid interface to the core, fetching instructions either from its internal memory or from the external instruction memory when needed.

Sources: [rtl/ibex_icache.sv:5-9](), [doc/03_reference/icache.rst:8-11](), [doc/03_reference/instruction_fetch.rst:24-28]()

## Architecture

The `ibex_icache` module is the top-level entity for the instruction cache. It manages the flow of instructions from the external memory interface to the IF stage of the Ibex core.

### System Data Flow

The following diagram maps the high-level data flow to specific code entities within `ibex_icache.sv`.

**Instruction Cache Architecture and Code Entities**
```mermaid
flowchart TD
    subgraph "ibex_icache.sv"
        subgraph "Core Interface"
            REQ["req_i"]
            BRANCH["branch_i / addr_i"]
            READY["ready_i"]
            VALID["valid_o / rdata_o"]
        end

        subgraph "Pipeline Logic"
            IC0["IC0 Stage Logic\n(lookup_addr_ic0)"]
            IC1["IC1 Stage Logic\n(tag_match_ic1)"]
        end

        subgraph "Fill Buffers"
            FB["Fill Buffers\n(NUM_FB=4)"]
            FB_CTRL["fill_older_q / fill_busy_q"]
        end

        subgraph "Memory Interface"
            INSTR_REQ["instr_req_o / instr_addr_o"]
            INSTR_RVALID["instr_rvalid_i / instr_rdata_i"]
        end

        BRANCH --> IC0
        REQ --> IC0
        IC0 --> IC1
        IC1 -- "Miss" --> FB
        FB --> INSTR_REQ
        INSTR_RVALID --> FB
        FB --> VALID
        IC1 -- "Hit" --> VALID
        READY --> VALID
    end
```
Sources: [rtl/ibex_icache.sv:27-68](), [rtl/ibex_icache.sv:71-140]()

### Cache Pipeline Stages

The cache implementation uses a two-stage pipeline to perform lookups and handle hits/misses:

1.  **IC0 (Request Stage)**:
    - Performs arbitration between lookup requests and cache allocation (fills).
    - Lookup requests (`lookup_req_ic0`) have priority over fill requests (`fill_req_ic0`) to minimize core stalls.
    - Generates addresses for Tag and Data RAMs (`ic_tag_addr_o`, `ic_data_addr_o`).
    - Sources: [rtl/ibex_icache.sv:79-100]()

2.  **IC1 (Hit/Response Stage)**:
    - Receives data from Tag and Data RAMs (`ic_tag_rdata_i`, `ic_data_rdata_i`).
    - Performs tag comparison (`tag_match_ic1`) to determine if a hit occurred (`tag_hit_ic1`).
    - Selects the correct data from the hitting way (`hit_data_ic1`).
    - Identifies victim ways for replacement using a round-robin scheme (`round_robin_way_q`).
    - Sources: [rtl/ibex_icache.sv:101-117]()

### Fill Buffers

Fill buffers manage outstanding memory requests and track data returned from the bus. Ibex defaults to 4 fill buffers (`NUM_FB`).

- **Allocation**: When a miss occurs in IC1, a fill buffer is allocated (`fill_alloc`).
- **Age Tracking**: The cache uses a matrix (`fill_older_q`) to track the relative age of requests, ensuring the oldest request is prioritized for data delivery to the core.
- **State Management**: Buffers track whether they are waiting for external bus data (`fill_ext_req`), receiving data (`fill_rvd_cnt_q`), or waiting to write into the RAMs (`fill_ram_req`).
- Sources: [rtl/ibex_icache.sv:118-146](), [rtl/ibex_icache.sv:553-580]()

## Configuration Parameters

The `ibex_icache` module supports several parameters to tune area, performance, and security.

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `ICacheECC` | `1'b0` | Enables SECDED ECC protection for Tag and Data RAMs. |
| `BranchCache` | `1'b0` | If set, only branch targets and the subsequent two lines are cached. This prevents "polluting" the cache with linear code that is easily prefetched. |
| `ResetAll` | `1'b0` | Determines if all internal registers are reset (1) or only essential control registers (0). |
| `BusSizeECC` | `BUS_SIZE` | Width of the data bus including ECC bits. |
| `TagSizeECC` | `IC_TAG_SIZE` | Width of the tag including ECC bits. |

Sources: [rtl/ibex_icache.sv:14-20](), [doc/03_reference/icache.rst:38-62]()

## Security Features

### ECC Support
When `ICacheECC` is enabled, Ibex adds SECDED (Single Error Correction, Double Error Detection) bits to the Tag and Data RAMs.
- **Detection**: Errors are detected in the IC1 stage (`ecc_err_ic1`).
- **Response**: If an ECC error is detected, the cache signals a minor alert (`ecc_error_o`). The specific cache line is invalidated, and the core must fetch the instruction again from main memory.
- Sources: [rtl/ibex_icache.sv:67-68](), [doc/03_reference/security.rst:104-109]()

### Scrambling
For security-hardened configurations, the instruction cache supports memory scrambling to protect against physical attacks.
- **Mechanism**: RAM primitives are replaced with `prim_ram_1p_scr`, which encrypts data and tags using an ephemeral key.
- **Key Management**: The cache requests a new scrambling key via `ic_scr_key_req_o`. A new key is typically requested during a `FENCE.I` operation, which also triggers a full cache invalidation.
- Sources: [rtl/ibex_icache.sv:60-61](), [doc/03_reference/icache.rst:96-113]()

## Operational Behavior

### Cache Invalidation
Invalidation is triggered by the `icache_inval_i` signal (usually from a `FENCE.I` instruction).
- The cache enters a busy state (`busy_o` high).
- It iterates through all indices to clear valid bits in the Tag RAM.
- While invalidating, the cache operates in "pass-through" mode—fetching instructions from memory but not storing them.
- Sources: [rtl/ibex_icache.sv:65-66](), [doc/03_reference/icache.rst:26-28]()

### Branch Handling
When the core takes a branch (`branch_i` is high), the cache:
1. Resets its internal address counter to `addr_i`.
2. Flushes any speculative fetches in the pipeline that no longer match the new PC.
3. Prioritizes the new branch target fetch to minimize the branch penalty.
- Sources: [rtl/ibex_icache.sv:30-31](), [doc/03_reference/icache.rst:15-18]()

## Verification

The instruction cache is verified using a dedicated UVM testbench and formal methods.

### UVM Testbench Architecture
The standalone testbench (`dv/uvm/icache`) verifies the cache in isolation from the rest of the Ibex core.

**Instruction Cache UVM Environment**
```mermaid
flowchart LR
    subgraph "ibex_icache_env"
        CORE_AGENT["ibex_icache_core_agent"]
        MEM_AGENT["ibex_icache_mem_agent"]
        SCB["ibex_icache_scoreboard"]
    end

    subgraph "DUT"
        IC["ibex_icache"]
    end

    CORE_AGENT -- "ibex_icache_core_if" --> IC
    IC -- "instr_req_o / instr_addr_o" --> MEM_AGENT
    IC -- "ic_tag_req_o / ic_data_req_o" --> RAM_MODELS["prim_ram_1p_scr (Models)"]
    
    CORE_AGENT -- "Monitor Items" --> SCB
    MEM_AGENT -- "Monitor Items" --> SCB
```
Sources: [dv/uvm/icache/dv/tb/tb.sv:21-42](), [dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_driver.sv:5-15]()

- **Core Agent**: Simulates the Ibex IF stage. It uses `ibex_icache_core_driver.sv` to drive `req_i`, `branch_i`, and `ready_i`.
- **Memory Agent**: Simulates the instruction memory/interconnect. It responds to `instr_req_o` with randomized delays and data.
- **Scoreboard**: Compares the data received by the core agent against a reference model of the cache and memory.
- Sources: [dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_monitor.sv:38-77](), [dv/uvm/icache/dv/ibex_icache_core_protocol_checker.sv:35-50]()

### Protocol Checking
The `ibex_icache_core_protocol_checker.sv` interface contains SystemVerilog Assertions (SVA) to ensure the core-to-cache interface adheres to the protocol:
- `NoReadyWithoutReq`: Core must not assert `ready_i` if `req_i` is low.
- `BranchAddrAligned`: Branch addresses must be 16-bit aligned.
- `ValidUntilReady`: Once `valid_o` is asserted, it must remain high until `ready_i` or `branch_i` is asserted.
- Sources: [dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_protocol_checker.sv:40-95]()

---

# Page: Control and Status Registers

# Control and Status Registers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check_tool_requirements.core](check_tool_requirements.core)
- [doc/01_overview/compliance.rst](doc/01_overview/compliance.rst)
- [doc/03_reference/cs_registers.rst](doc/03_reference/cs_registers.rst)
- [doc/03_reference/pipeline_details.rst](doc/03_reference/pipeline_details.rst)
- [doc/03_reference/pmp.rst](doc/03_reference/pmp.rst)
- [dv/cs_registers/tb/tb_cs_registers.sv](dv/cs_registers/tb/tb_cs_registers.sv)
- [dv/cs_registers/tb_cs_registers.core](dv/cs_registers/tb_cs_registers.core)
- [dv/formal/README.md](dv/formal/README.md)
- [dv/formal/build_all.ys](dv/formal/build_all.ys)
- [dv/formal/ibex_formal.core](dv/formal/ibex_formal.core)
- [dv/formal/pyproject.toml](dv/formal/pyproject.toml)
- [dv/formal/uv.lock](dv/formal/uv.lock)
- [dv/formal/verify.tcl](dv/formal/verify.tcl)
- [dv/verilator/simple_system_cosim/ibex_cosim_setup_check.core](dv/verilator/simple_system_cosim/ibex_cosim_setup_check.core)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [lint/verilator_waiver.vlt](lint/verilator_waiver.vlt)
- [nix/lowrisc_sail.nix](nix/lowrisc_sail.nix)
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
- [rtl/ibex_multdiv_fast.sv](rtl/ibex_multdiv_fast.sv)
- [rtl/ibex_multdiv_slow.sv](rtl/ibex_multdiv_slow.sv)
- [rtl/ibex_pkg.sv](rtl/ibex_pkg.sv)
- [rtl/ibex_prefetch_buffer.sv](rtl/ibex_prefetch_buffer.sv)
- [rtl/ibex_tracer.sv](rtl/ibex_tracer.sv)
- [rtl/ibex_tracer_pkg.sv](rtl/ibex_tracer_pkg.sv)

</details>



Control and Status Registers (CSRs) are special-purpose registers in the Ibex RISC-V processor that manage CPU state, control behavior, and provide status information. This page documents the CSR implementation in Ibex, covering supported registers, access mechanisms, and integration with the CPU pipeline. For information about physical memory protection configuration through CSRs, see [Physical Memory Protection](2.5).

## CSR Overview and Architecture

Ibex implements CSRs as defined in the RISC-V Privileged Architecture Specification. The core module for CSR handling is `ibex_cs_registers`, which provides a unified interface for accessing all CSRs and handles permission checking and operations according to the RISC-V specification.

### CSR Module Structure

The following diagram shows how the CSR module integrates with the rest of the Ibex processor:

```mermaid
graph TD
    ID["ibex_id_stage"] -->|"csr_access_o, csr_op_o, csr_addr_o"| CSR["ibex_cs_registers"]
    CSR -->|"csr_rdata_o, illegal_csr_insn_o"| ID
    
    CSR -->|"priv_mode_id_o, priv_mode_lsu_o"| CORE["ibex_core"]
    CSR -->|"csr_pmp_cfg_o, csr_pmp_addr_o"| PMP["ibex_pmp"]
    CSR -->|"csr_mtvec_o, csr_mepc_o"| IF["ibex_if_stage"]
    
    CTRL["ibex_controller"] -->|"csr_save_cause_o"| CSR
    CORE_IN["Top Level Inputs"] -->|"irq_software_i, irq_timer_i, irq_external_i, irq_fast_i"| CSR
    
    CTRL -->|"debug_mode_o"| CSR
    CSR -->|"debug_single_step_o"| CTRL
```

Sources: [rtl/ibex_cs_registers.sv:12-129](), [rtl/ibex_core.sv:596-633](), [rtl/ibex_id_stage.sv:96-111]()

### Internal Structure of the CSR Module

The CSR module contains several logical components for decoding addresses and managing register state:

```mermaid
graph TD
    ADDR["csr_addr_i"] --> DEC["Address Decoder"]
    OP["csr_op_i"] --> CTRL_LOGIC["CSR Operation Logic"]
    
    DEC --> PRIV_CHK["Privilege & Write Check"]
    PRIV_CHK -->|"illegal_csr_insn_o"| ID_STAGE["ibex_id_stage"]
    
    CTRL_LOGIC -->|"csr_wdata_int"| REGS["Register File State"]
    REGS -->|"csr_rdata_int"| MUX["Read Data Mux"]
    MUX -->|"csr_rdata_o"| ID_STAGE
    
    subgraph "CSR State Entities"
        MSTATUS["mstatus_q"]
        MTVEC["mtvec_q"]
        MEPC["mepc_q"]
        MCAUSE["mcause_q"]
        PMPREGS["pmp_addr_q / pmp_cfg_q"]
        PERF["mhpmcounter_q"]
    end
    
    REGS --- MSTATUS
    REGS --- MTVEC
    REGS --- MEPC
    REGS --- MCAUSE
    REGS --- PMPREGS
    REGS --- PERF
```

Sources: [rtl/ibex_cs_registers.sv:566-901](), [rtl/ibex_cs_registers.sv:132-565]()

## Supported CSR Categories

Ibex implements a comprehensive set of CSRs according to the RISC-V specification, plus some custom extensions for security and CPU control.

### Machine-Mode CSRs

| CSR Name   | Address | Description                     |
|------------|---------|---------------------------------|
| mvendorid  | 0xF11   | Vendor ID (Param: `CsrMvendorId`) |
| marchid    | 0xF12   | Architecture ID                 |
| mimpid     | 0xF13   | Implementation ID (Param: `CsrMimpId`) |
| mhartid    | 0xF14   | Hardware thread ID              |
| mstatus    | 0x300   | Machine status register         |
| misa       | 0x301   | ISA and extensions              |
| mie        | 0x304   | Machine interrupt enable        |
| mtvec      | 0x305   | Machine trap vector             |
| mscratch   | 0x340   | Scratch register                |
| mepc       | 0x341   | Exception program counter       |
| mcause     | 0x342   | Exception cause                 |
| mtval      | 0x343   | Trap value                      |
| mip        | 0x344   | Interrupt pending               |

Sources: [rtl/ibex_cs_registers.sv:338-406](), [rtl/ibex_cs_registers.sv:153-168]()

### Debug CSRs

These registers are accessible only when the core is in debug mode or through the debug interface.

| CSR Name   | Address | Description                     |
|------------|---------|---------------------------------|
| dcsr       | 0x7B0   | Debug control and status        |
| dpc        | 0x7B1   | Debug program counter           |
| dscratch0  | 0x7B2   | Debug scratch register 0        |
| dscratch1  | 0x7B3   | Debug scratch register 1        |

Sources: [rtl/ibex_cs_registers.sv:453-468]()

### Performance Monitoring CSRs

Ibex supports up to 29 programmable performance counters (`mhpmcounter3` - `mhpmcounter31`) in addition to `mcycle` and `minstret`.

| CSR Name     | Address   | Description                   |
|--------------|-----------|-------------------------------|
| mcountinhibit | 0x320    | Counter inhibit control       |
| mcycle       | 0xB00     | Machine cycle counter         |
| minstret     | 0xB02     | Instructions retired counter  |
| mhpmcounterX | 0xB03-0xB1F | Performance counters        |
| mhpmeventX   | 0x323-0x33F | Event selectors             |

Sources: [rtl/ibex_cs_registers.sv:471-507](), [rtl/ibex_cs_registers.sv:1016-1050]()

### PMP CSRs

Physical Memory Protection is configured via these registers.

| CSR Name     | Address   | Description                   |
|--------------|-----------|-------------------------------|
| pmpcfg0-3    | 0x3A0-0x3A3 | PMP configuration           |
| pmpaddr0-15  | 0x3B0-0x3BF | PMP address                 |
| mseccfg      | 0x747     | Machine security config     |

Sources: [rtl/ibex_cs_registers.sv:408-436]()

### Custom CSRs

Ibex includes custom CSRs for security features and core-specific control.

| CSR Name     | Address   | Description                   |
|--------------|-----------|-------------------------------|
| cpuctrlsts   | 0x7C0     | CPU control (timing, dummy inst) |
| secureseed   | 0x7C1     | Seed for dummy instruction LFSR |

Sources: [rtl/ibex_cs_registers.sv:539-549](), [rtl/ibex_cs_registers.sv:1143-1165]()

## CSR Access Mechanisms

The `ibex_decoder` identifies CSR instructions and signals the `ibex_id_stage` to perform an access.

```mermaid
sequenceDiagram
    participant ID as ibex_id_stage
    participant DEC as ibex_decoder
    participant CSR as ibex_cs_registers
    
    DEC->>ID: csr_access_o = 1
    DEC->>ID: csr_op_o (READ/WRITE/SET/CLEAR)
    ID->>CSR: csr_access_i = 1
    ID->>CSR: csr_addr_i, csr_wdata_i
    CSR-->>ID: illegal_csr_insn_o
    CSR->>ID: csr_rdata_o
```

Sources: [rtl/ibex_decoder.sv:84-87](), [rtl/ibex_id_stage.sv:96-111](), [rtl/ibex_cs_registers.sv:53-58]()

## Key CSR Functionality

### Exception and Interrupt Handling

The `ibex_controller` orchestrates the saving and restoring of state during traps.

1.  **Trap Entry**: The controller asserts `csr_save_cause_o`. The CSR module updates `mcause`, `mepc` (from `pc_id_i` or `pc_if_i`), and `mstatus.mpie`.
2.  **Trap Vector**: The CSR module provides `csr_mtvec_o` to the `ibex_if_stage` to redirect the PC.
3.  **Trap Return**: On `MRET`, the controller asserts `csr_restore_mret_id_o`. The CSR module restores `mstatus.mie` from `mpie`.

Sources: [rtl/ibex_controller.sv:445-491](), [rtl/ibex_cs_registers.sv:718-772]()

### Performance Counter Events

The performance counters in `ibex_cs_registers` increment based on signals from the pipeline:
*   `instr_ret_i`: Increments `minstret`.
*   `iside_wait_i`: Increments counters tracking instruction fetch stalls.
*   `jump_i` / `branch_i`: Increments control flow counters.
*   `lsu_req_i`: Increments memory access counters.

Sources: [rtl/ibex_cs_registers.sv:116-128](), [rtl/ibex_cs_registers.sv:903-1014]()

### Security Extensions

The `cpuctrlsts` register (0x7C0) controls several SecureIbex features:
*   **Data Independent Timing**: When `data_ind_timing_o` is set, certain instructions (like multiplies/divides) execute in fixed time to prevent side-channel leakage.
*   **Dummy Instructions**: Controlled via `dummy_instr_en_o`, this enables the insertion of fake instructions to obfuscate execution patterns.

Sources: [rtl/ibex_cs_registers.sv:93-97](), [rtl/ibex_cs_registers.sv:1143-1165]()

## Integration with Ibex Pipeline

The CSR module is strictly combinatorial for reads, while writes are synchronized to the clock.

```mermaid
graph LR
    subgraph "ID Stage"
        RF[Register File]
        ALU[ALU]
    end
    
    CSR_MOD[ibex_cs_registers]
    
    CSR_MOD -->|"csr_rdata_o"| RF
    ALU -->|"adder_result_ex_i"| CSR_MOD
    CSR_MOD -->|"csr_mtvec_o"| IF_STAGE[ibex_if_stage]
    CSR_MOD -->|"csr_mepc_o"| IF_STAGE
```

Sources: [rtl/ibex_core.sv:596-633](), [rtl/ibex_id_stage.sv:155-156]()

### Writeback and Stalls
CSR instructions that modify state often require a pipeline flush to ensure subsequent instructions see the updated configuration (e.g., changing PMP rules or enabling the ICache). This is handled by the `csr_pipe_flush_i` signal in the `ibex_controller`.

Sources: [rtl/ibex_controller.sv:30-31](), [rtl/ibex_cs_registers.sv:103-106]()

---

# Page: Physical Memory Protection

# Physical Memory Protection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/01_overview/compliance.rst](doc/01_overview/compliance.rst)
- [doc/03_reference/coverage_plan.rst](doc/03_reference/coverage_plan.rst)
- [doc/03_reference/cs_registers.rst](doc/03_reference/cs_registers.rst)
- [doc/03_reference/pipeline_details.rst](doc/03_reference/pipeline_details.rst)
- [doc/03_reference/pmp.rst](doc/03_reference/pmp.rst)
- [doc/03_reference/verification_stages.rst](doc/03_reference/verification_stages.rst)
- [dv/uvm/core_ibex/fcov/core_ibex_csr_categories.svh](dv/uvm/core_ibex/fcov/core_ibex_csr_categories.svh)
- [dv/uvm/core_ibex/fcov/core_ibex_fcov_bind.sv](dv/uvm/core_ibex/fcov/core_ibex_fcov_bind.sv)
- [dv/uvm/core_ibex/fcov/core_ibex_fcov_if.sv](dv/uvm/core_ibex/fcov/core_ibex_fcov_if.sv)
- [dv/uvm/core_ibex/fcov/core_ibex_pmp_fcov_if.sv](dv/uvm/core_ibex/fcov/core_ibex_pmp_fcov_if.sv)
- [rtl/ibex_pmp.sv](rtl/ibex_pmp.sv)

</details>



## Introduction

The Physical Memory Protection (PMP) unit in Ibex implements region-based memory access checking in accordance with the RISC-V Privileged Specification, version 1.12. It also supports the **Smepmp** (PMP Enhancements for memory access and execution prevention on Machine mode) version 1.0 extension. PMP allows defining protected memory regions with specific permissions (Read, Write, Execute) and prevents unauthorized access based on the current privilege level and access type.

Sources: [doc/03_reference/pmp.rst:1-6](), [rtl/ibex_pmp.sv:1-17]()

## PMP Architecture

The PMP unit validates all instruction fetches and data accesses. It interfaces directly with the Control and Status Registers (CSRs) for configuration and provides error signals to the Instruction Fetch (IF) stage and Load-Store Unit (LSU).

### PMP Integration and Data Flow

Addresses from the instruction fetch unit and LSU are passed to the `ibex_pmp` module. While LSU requests are gated by PMP checks to prevent side-effects on MMIO devices, instruction fetch requests are not gated; instead, the error is registered and consumed by the core when the data would have been executed.

```mermaid
graph TD
    subgraph "Core Pipeline Space"
        IF["ibex_if_stage.sv"]
        LSU["ibex_load_store_unit.sv"]
        CSR["ibex_cs_registers.sv"]
    end

    subgraph "PMP Logic Space"
        PMP_MOD["ibex_pmp.sv"]
        CFG_ARRAY["csr_pmp_cfg_i [PMPNumRegions]"]
        ADDR_ARRAY["csr_pmp_addr_i [PMPNumRegions]"]
    end

    CSR -- "pmp_cfg_t" --> CFG_ARRAY
    CSR -- "pmp_addr" --> ADDR_ARRAY
    
    IF -- "pmp_req_addr_i [PMP_I]" --> PMP_MOD
    LSU -- "pmp_req_addr_i [PMP_D]" --> PMP_MOD
    
    PMP_MOD -- "pmp_req_err_o [PMP_I]" --> IF
    PMP_MOD -- "pmp_req_err_o [PMP_D]" --> LSU
    
    subgraph "Internal Functions"
        PMP_MOD --> PERM_WRAP["perm_check_wrapper"]
        PERM_WRAP --> MML_CHK["mml_perm_check"]
        PERM_WRAP --> ORIG_CHK["orig_perm_check"]
    end
```

Sources: [rtl/ibex_pmp.sv:18-31](), [doc/03_reference/pmp.rst:21-33](), [dv/uvm/core_ibex/fcov/core_ibex_pmp_fcov_if.sv:77-83]()

### PMP Channels

Ibex utilizes three internal access checking channels defined in `ibex_pkg.sv`:
*   **PMP_I**: Primary instruction fetch.
*   **PMP_I2**: Secondary instruction fetch (used for misaligned instructions or boundary crosses).
*   **PMP_D**: Data access (Load/Store).

Sources: [dv/uvm/core_ibex/fcov/core_ibex_pmp_fcov_if.sv:32-32](), [dv/uvm/core_ibex/fcov/core_ibex_pmp_fcov_if.sv:81-83](), [rtl/ibex_pmp.sv:14-14]()

## Configuration Options

PMP behavior is governed by several RTL parameters and CSR settings.

### RTL Parameters

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `PMPEnable` | 0 | Enables PMP instantiation. If 0, PMP registers read as zero. |
| `PMPNumRegions` | 4 | Number of implemented regions (1 to 16). |
| `PMPGranularity` | 0 | Minimum matching granularity: $2^{G+2}$ bytes. |

Sources: [doc/03_reference/pmp.rst:9-17](), [rtl/ibex_pmp.sv:7-16]()

### Address Matching Modes

The PMP unit supports the standard RISC-V address matching modes:
1.  **OFF**: Null region (disabled).
2.  **TOR** (Top of Range): Matches addresses between `pmpaddr[i-1]` and `pmpaddr[i]`.
3.  **NA4** (Naturally Aligned 4-byte): Matches a single 4-byte region. Only available if `PMPGranularity` is 0.
4.  **NAPOT** (Naturally Aligned Power-of-Two): Matches a power-of-two sized region (8 bytes or larger).

Sources: [doc/03_reference/pmp.rst:34-38](), [rtl/ibex_pmp.sv:10-12]()

## Privilege Modes and ePMP (Smepmp)

Ibex supports Machine (M) and User (U) privilege levels. The Smepmp extension enhances PMP by allowing more granular control over M-mode accesses via the `mseccfg` CSR.

### Smepmp (ePMP) Implementation
When `mseccfg.MML` (Machine Mode Lockdown) is set, the permission bits in `pmpcfg` are reinterpreted. Ibex implements this logic in the `mml_perm_check` function.

```mermaid
flowchart TD
    subgraph "ibex_pmp.sv :: perm_check_wrapper"
        START["Input: csr_pmp_mseccfg.mml"]
        MML_TRUE{"mml == 1?"}
        
        MML_TRUE -- "Yes" --> MML_FUNC["mml_perm_check()"]
        MML_TRUE -- "No" --> ORIG_FUNC["orig_perm_check()"]
        
        MML_FUNC --> RES["Result: Access Granted/Denied"]
        ORIG_FUNC --> RES
    end
    
    subgraph "mml_perm_check Logic"
        direction TB
        CASE1["R=0, W=1: Shared Regions"]
        CASE2["R=1, W=1, X=1, L=1: Shared Read-Only"]
        CASE3["Default: Basic Permission + Lock check"]
    end
```

Sources: [rtl/ibex_pmp.sv:59-97](), [rtl/ibex_pmp.sv:113-125](), [doc/03_reference/pmp.rst:42-53]()

### Debug Mode
In Debug Mode, PMP allows all accesses to the Debug Module address space, defined by `DmBaseAddr` and `DmAddrMask`. This bypass ensures the debugger can always function.

Sources: [doc/03_reference/pmp.rst:62-67](), [rtl/ibex_pmp.sv:23-23]()

## Interaction with LSU and Instruction Fetch

The PMP unit is a critical component for ensuring precise exceptions.

*   **Load-Store Unit (LSU)**: The LSU passes the access privilege (`priv_mode_lsu`) which may be modified by `mstatus.mprv`. If a PMP error occurs, the LSU registers the error to be handled as a Load/Store Access Fault.
*   **Instruction Fetch (IF)**: Instructions are checked when moving from IF to ID/EX. If a fetch crosses a PMP region boundary, the `PMP_I2` channel is used to validate the second part of the fetch.

### Boundary Crossings
Ibex specifically tracks boundary crossings where an instruction fetch or data access spans two different PMP regions. This is monitored for verification purposes in the functional coverage interface.

Sources: [dv/uvm/core_ibex/fcov/core_ibex_pmp_fcov_if.sv:142-145](), [dv/uvm/core_ibex/fcov/core_ibex_fcov_if.sv:108-113](), [doc/03_reference/coverage_plan.rst:106-118]()

## Functional Coverage

PMP verification is tracked via `core_ibex_pmp_fcov_if.sv`. It covers:
*   **Access Attempts**: Combinations of privilege modes (M, U), access types (R, W, X), and PMP region matches.
*   **Region Configurations**: All combinations of `pmpcfg` bits (L, A, X, W, R) across different `mseccfg` states.
*   **Boundary Crosses**: Instruction and data fetches that span multiple PMP regions.

Sources: [dv/uvm/core_ibex/fcov/core_ibex_pmp_fcov_if.sv:154-180](), [doc/03_reference/coverage_plan.rst:21-26]()

---

# Page: Exceptions, Interrupts, and Debug

# Exceptions, Interrupts, and Debug

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/03_reference/exception_interrupts.rst](doc/03_reference/exception_interrupts.rst)
- [doc/03_reference/icache.rst](doc/03_reference/icache.rst)
- [doc/03_reference/instruction_fetch.rst](doc/03_reference/instruction_fetch.rst)
- [doc/03_reference/performance_counters.rst](doc/03_reference/performance_counters.rst)
- [doc/03_reference/register_file.rst](doc/03_reference/register_file.rst)
- [doc/03_reference/security.rst](doc/03_reference/security.rst)
- [doc/index.rst](doc/index.rst)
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
- [rtl/ibex_multdiv_fast.sv](rtl/ibex_multdiv_fast.sv)
- [rtl/ibex_multdiv_slow.sv](rtl/ibex_multdiv_slow.sv)
- [rtl/ibex_pkg.sv](rtl/ibex_pkg.sv)
- [rtl/ibex_prefetch_buffer.sv](rtl/ibex_prefetch_buffer.sv)
- [rtl/ibex_tracer.sv](rtl/ibex_tracer.sv)
- [rtl/ibex_tracer_pkg.sv](rtl/ibex_tracer_pkg.sv)

</details>



This page documents the mechanisms Ibex uses to handle synchronous exceptions, asynchronous interrupts, and external debug requests. It covers the transition between privilege modes (M-mode and U-mode), the vectored interrupt controller, and the hardware debug interface.

## Overview

Ibex implements the RISC-V Privileged Specification, supporting Machine Mode (M-mode) and optionally User Mode (U-mode). The core manages control flow changes through a centralized controller that interfaces with the Control and Status Registers (CSRs) to save processor state and fetch instructions from trap handlers.

### Privilege Modes
Ibex supports up to two privilege levels:
*   **Machine Mode (M-mode):** The highest privilege level, required for all RISC-V implementations.
*   **User Mode (U-mode):** An optional lower privilege level for restricted application execution.

The current privilege mode is tracked in `ibex_cs_registers` and exported to the pipeline to enforce access policies [rtl/ibex_cs_registers.sv:43-44]().

## Exception and Interrupt Handling

Trap handling in Ibex is orchestrated by the `ibex_controller`, which manages the transition from standard instruction execution to trap service routines.

### Data Flow for Traps
When a trap (exception or interrupt) occurs, the controller:
1.  Flushes the pipeline [rtl/ibex_controller.sv:105]().
2.  Signals the CSR block to save the current PC into `mepc` and the cause into `mcause` [rtl/ibex_controller.sv:93-98]().
3.  Directs the Instruction Fetch (IF) stage to jump to the address defined in `mtvec` [rtl/ibex_controller.sv:53-58]().

### Interrupt Interface
Ibex supports standard RISC-V interrupts and custom "fast" interrupts:
*   **Standard IRQs:** Software (`irq_software_i`), Timer (`irq_timer_i`), and External (`irq_external_i`) [rtl/ibex_core.sv:109-111]().
*   **Fast IRQs:** 15 local interrupts (`irq_fast_i`) for low-latency handling [rtl/ibex_core.sv:112]().
*   **Non-Maskable Interrupt (NMI):** A high-priority `irq_nm_i` that bypasses standard masking [rtl/ibex_core.sv:113]().

### Vectored Mode
If `mtvec.MODE` is set to Vectored, asynchronous interrupts cause the core to jump to `mtvec.BASE + 4 * cause`. Synchronous exceptions always jump to `mtvec.BASE` [rtl/ibex_if_stage.sv:98-100]().

### Trap Management Logic
The following diagram illustrates the connection between the core inputs, the CSR file, and the controller.

**Trap Control and Data Flow**
```mermaid
graph TD
    subgraph "Core_Inputs"
        [irq_external_i]
        [irq_fast_i]
        [irq_nm_i]
    end

    subgraph "ibex_cs_registers.sv"
        CSR_MIE["mstatus.mie"]
        CSR_MIP["mip/mie registers"]
        CSR_MTVEC["mtvec (Trap Vector)"]
        CSR_MEPC["mepc (Return PC)"]
    end

    subgraph "ibex_controller.sv"
        CTRL_FSM["ctrl_fsm_cs (FSM)"]
        IRQ_DET["Interrupt Detection Logic"]
    end

    [irq_external_i] --> CSR_MIP
    [irq_fast_i] --> CSR_MIP
    CSR_MIP --> IRQ_DET
    CSR_MIE --> IRQ_DET
    
    IRQ_DET --> CTRL_FSM
    [irq_nm_i] --> CTRL_FSM
    
    CTRL_FSM -- "pc_set_o" --> IF_STAGE["ibex_if_stage.sv"]
    CSR_MTVEC -- "csr_mtvec_o" --> IF_STAGE
    IF_STAGE -- "pc_id_i" --> CSR_MEPC
```
**Sources:** [rtl/ibex_core.sv:109-113](), [rtl/ibex_controller.sv:75-81](), [rtl/ibex_cs_registers.sv:61-71]().

## Debug Interface

Ibex implements the RISC-V Debug Specification (v0.13), allowing external debuggers to halt the core, inspect state, and step through code.

### Debug Modes and Signals
The core enters **Debug Mode** via:
*   External request (`debug_req_i`) [rtl/ibex_core.sv:117]().
*   `EBREAK` instruction execution (if enabled in `dcsr`) [rtl/ibex_controller.sv:29]().
*   Hardware trigger match [rtl/ibex_controller.sv:91]().
*   Single-step completion [rtl/ibex_controller.sv:88]().

When in Debug Mode, the core fetches instructions from the Debug Module (DM) at the address specified by the `DmHaltAddr` parameter [rtl/ibex_core.sv:50]().

### Hardware Breakpoints
If `DbgTriggerEn` is set, Ibex includes hardware trigger units [rtl/ibex_core.sv:37](). These units compare the current PC or load/store addresses against values in the `tdata` CSRs. A match can trigger a debug trap or a performance counter increment [rtl/ibex_cs_registers.sv:86]().

### Debug Entry/Exit Sequence
1.  **Entry:** Controller flushes the pipeline, saves the current PC to `dpc`, updates `dcsr.cause`, and sets `pc_mux_o` to `PC_EXC` with `exc_pc_mux_o` set to `EXC_PC_DBD` [rtl/ibex_controller.sv:83-87]().
2.  **Execution:** The core executes instructions from the DM.
3.  **Exit:** Execution of `DRET` causes the controller to restore the PC from `dpc` and return to the previous privilege mode [rtl/ibex_controller.sv:27]().

**Debug Subsystem Integration**
```mermaid
graph LR
    subgraph "External"
        JTAG["JTAG/DTM"]
        DM["Debug Module"]
    end

    subgraph "ibex_core.sv"
        direction TB
        subgraph "ibex_controller.sv"
            DB_FSM["Debug State Logic"]
            HALT_REQ["debug_req_i"]
        end
        
        subgraph "ibex_cs_registers.sv"
            DPC["csr_depc_o (DPC)"]
            DCSR["dcsr (Debug Control)"]
            TRIG["Trigger Module"]
        end
    end

    JTAG --> DM
    DM -- "debug_req_i" --> HALT_REQ
    HALT_REQ --> DB_FSM
    DB_FSM -- "debug_mode_o" --> DCSR
    TRIG -- "trigger_match_i" --> DB_FSM
    DM -- "instr_rdata_i" --> IF["ibex_if_stage.sv"]
```
**Sources:** [rtl/ibex_core.sv:48-51](), [rtl/ibex_controller.sv:83-91](), [rtl/ibex_cs_registers.sv:78-86]().

## Technical Summary Table

| Feature | Implementation Detail | Source |
| :--- | :--- | :--- |
| **Trap Vector Base** | `mtvec` CSR | [rtl/ibex_cs_registers.sv:48]() |
| **Return Address** | `mepc` (Exceptions) / `dpc` (Debug) | [rtl/ibex_cs_registers.sv:69, 82]() |
| **NMI Support** | Immediate transition to `nmi_mode_o` | [rtl/ibex_controller.sv:80]() |
| **Fast Interrupts** | 15 lines, `irq_fast_i[14:0]` | [rtl/ibex_core.sv:112]() |
| **Hardware Triggers** | Parameterized via `DbgHwBreakNum` | [rtl/ibex_core.sv:38]() |
| **Single Stepping** | Managed by `debug_single_step_i` signal | [rtl/ibex_controller.sv:88]() |

## Double Fault Detection
Ibex includes a mechanism to detect "double faults"—exceptions that occur while the core is already attempting to handle a previous exception. This is signaled via the `double_fault_seen_o` output [rtl/ibex_core.sv:121](). This signal is triggered if a synchronous exception occurs during the `IRQ_TAKEN` or `FLUSH` states of the controller FSM [rtl/ibex_controller.sv:114-116]().

**Sources:** [rtl/ibex_core.sv:116-122](), [rtl/ibex_controller.sv:1-113](), [rtl/ibex_cs_registers.sv:1-129](), [rtl/ibex_if_stage.sv:93-118]().

---

# Page: Security Features

# Security Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/02_user/integration.rst](doc/02_user/integration.rst)
- [doc/03_reference/exception_interrupts.rst](doc/03_reference/exception_interrupts.rst)
- [doc/03_reference/icache.rst](doc/03_reference/icache.rst)
- [doc/03_reference/instruction_fetch.rst](doc/03_reference/instruction_fetch.rst)
- [doc/03_reference/performance_counters.rst](doc/03_reference/performance_counters.rst)
- [doc/03_reference/register_file.rst](doc/03_reference/register_file.rst)
- [doc/03_reference/security.rst](doc/03_reference/security.rst)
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



The Ibex core provides a suite of security hardening features under the **SecureIbex** configuration. These features are designed to protect against side-channel attacks (like Differential Power Analysis) and physical attacks (such as fault injection).

## Core Security Architecture

The security features are primarily controlled by the `SecureIbex` parameter in `ibex_top.sv` [rtl/ibex_top.sv:36-36](). When enabled, it activates several sub-components including lockstep execution, bus integrity checking, and enhanced randomization.

### SecureIbex Data Flow and Connectivity
The following diagram illustrates how security-critical signals and parameters propagate from the top-level module down to the core execution units.

**SecureIbex Entity Mapping**
```mermaid
graph TD
    subgraph "ibex_top.sv"
        TOP_SEC["SecureIbex Parameter"]
        LS_OFF["LockstepOffset Parameter"]
        TOP_SEC --> U_LOCKSTEP["ibex_lockstep (u_ibex_lockstep)"]
        LS_OFF --> U_LOCKSTEP
    end

    subgraph "ibex_core.sv"
        CORE_SEC["SecureIbex Parameter"]
        DUMMY_EN["DummyInstructions Parameter"]
        REG_ECC["RegFileECC Parameter"]
    end

    subgraph "ibex_cs_registers.sv"
        DIT_O["data_ind_timing_o"]
        DUMMY_O["dummy_instr_en_o"]
    end

    U_LOCKSTEP --> CORE_SEC
    CORE_SEC --> DIT_O
    DUMMY_EN --> DUMMY_O
    
    DIT_O --> ID_STAGE["ibex_id_stage"]
    DUMMY_O --> IF_STAGE["ibex_if_stage"]

    Sources: ["rtl/ibex_top.sv:15-60", "rtl/ibex_core.sv:16-56", "rtl/ibex_cs_registers.sv:92-98"]
```

---

## Lockstep Execution

Lockstep execution provides a redundant copy of the core logic to detect hardware faults or malicious tampering.

*   **Implementation**: The `ibex_lockstep` module instantiates a "shadow" copy of the core logic [rtl/ibex_lockstep.sv:11-122]().
*   **Temporal Separation**: The shadow core runs delayed by `LockstepOffset` cycles (typically 1 or 2) to prevent a single transient fault from affecting both cores identically [rtl/ibex_lockstep.sv:7-8]().
*   **Comparison**: All major outputs (Instruction/Data bus requests, register file writes) are compared between the main and shadow cores [rtl/ibex_lockstep.sv:114-121](). Any mismatch triggers a major alert.

**Lockstep Comparison Logic**
```mermaid
sequenceDiagram
    participant MainCore as "ibex_core (Main)"
    participant Delay as "Delay Buffer (LockstepOffset)"
    participant ShadowCore as "ibex_core (Shadow)"
    participant Checker as "Lockstep Comparator"

    MainCore->>Delay: Outputs (instr_req, data_addr, etc.)
    MainCore->>Checker: Current Outputs
    Delay->>Checker: Delayed Main Outputs
    ShadowCore->>Checker: Shadow Outputs
    Note over Checker: Compare Delayed Main vs Shadow
    Checker-->>Checker: mismatch ? alert_major_internal_o = 1
    
    Sources: ["rtl/ibex_lockstep.sv:5-122", "rtl/ibex_top.sv:199-220"]
```

---

## Data-Independent Timing (DIT)

To prevent timing side-channels, Ibex can be configured to ensure that instruction execution time does not depend on the data values being processed.

*   **Control**: This is enabled via the `cpuctrl.data_ind_timing` bit in the custom CSRs [rtl/ibex_cs_registers.sv:93-93]().
*   **Behavior**: When active, the `data_ind_timing_i` signal is sent to the ID stage [rtl/ibex_id_stage.sv:110-110]().
*   **Impacted Instructions**: Primarily affects variable-latency instructions like divisions or multiplications in certain configurations, forcing them to take a constant (worst-case) number of cycles [rtl/ibex_pkg.sv:41-46]().

---

## Dummy Instruction Insertion

Dummy instruction insertion masks the core's power signature by interspersing real execution with fake, non-functional instructions.

*   **Mechanism**: The `ibex_if_stage` contains logic to inject dummy instructions into the pipeline [rtl/ibex_if_stage.sv:85-85]().
*   **Configuration**: Controlled by CSR fields `dummy_instr_en_o`, `dummy_instr_mask_o`, and `dummy_instr_seed_o` [rtl/ibex_cs_registers.sv:94-97]().
*   **Pipeline Handling**: Dummy instructions are marked throughout the pipeline so they do not modify the architectural state (register file or memory) [rtl/ibex_core.sv:84-85]().

---

## Integrity and ECC

Ibex implements several layers of error correction and integrity checking to protect data at rest and in transit.

### Register File ECC
If `RegFileECC` is enabled [rtl/ibex_core.sv:44-44](), the register file is protected by SECDED (Single Error Correction, Double Error Detection) code.
*   **Width**: The standard 32-bit data is expanded to include ECC bits (e.g., 39 bits total) [rtl/ibex_lockstep.sv:42-42]().
*   **Checks**: Integrity is checked on every register read [rtl/ibex_core.sv:91-92]().

### Bus Integrity Checking
Ibex supports end-to-end integrity for instruction and data memories.
*   **Bus Integrity**: The `MemECC` parameter [rtl/ibex_core.sv:46-46]() enables extra bits on the memory interfaces for integrity tags.
*   **Interface**: In `ibex_top.sv`, these are exposed as `instr_rdata_intg_i` and `data_rdata_intg_i` [rtl/ibex_top.sv:81-94]().
*   **Fault Handling**: Mismatches in integrity tags on the bus result in `alert_major_bus_o` being asserted [rtl/ibex_top.sv:172-172]().

---

## Alert Outputs

The core signals security violations through dedicated alert ports on `ibex_top.sv`:

| Alert Port | Description | Source Examples |
| :--- | :--- | :--- |
| `alert_minor_o` | Recoverable or non-critical errors. | ICache ECC errors [rtl/ibex_top.sv:170-170](). |
| `alert_major_internal_o` | Critical internal mismatch. | Lockstep comparison failure [rtl/ibex_top.sv:171-171](). |
| `alert_major_bus_o` | Critical bus integrity failure. | Data/Instruction bus integrity mismatch [rtl/ibex_top.sv:172-172](). |

Sources:
- `rtl/ibex_top.sv:170-172`
- `rtl/ibex_lockstep.sv:106-108`
- `rtl/ibex_core.sv:42-47`
- `rtl/ibex_cs_registers.sv:92-99`
- `rtl/ibex_id_stage.sv:110-110`
- `rtl/ibex_if_stage.sv:101-104`

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/setup-cosim.sh](ci/setup-cosim.sh)
- [ci/vars.env](ci/vars.env)
- [doc/02_user/integration.rst](doc/02_user/integration.rst)
- [dv/riscv_compliance/ibex_riscv_compliance.core](dv/riscv_compliance/ibex_riscv_compliance.core)
- [dv/riscv_compliance/rtl/ibex_riscv_compliance.sv](dv/riscv_compliance/rtl/ibex_riscv_compliance.sv)
- [dv/uvm/core_ibex/tb/core_ibex_tb_top.sv](dv/uvm/core_ibex/tb/core_ibex_tb_top.sv)
- [dv/verilator/simple_system_cosim/ibex_simple_system_cosim.core](dv/verilator/simple_system_cosim/ibex_simple_system_cosim.core)
- [examples/simple_system/ibex_simple_system.core](examples/simple_system/ibex_simple_system.core)
- [examples/simple_system/rtl/ibex_simple_system.sv](examples/simple_system/rtl/ibex_simple_system.sv)
- [ibex_configs.yaml](ibex_configs.yaml)
- [ibex_core.core](ibex_core.core)
- [ibex_top.core](ibex_top.core)
- [ibex_top_tracing.core](ibex_top_tracing.core)
- [rtl/ibex_lockstep.sv](rtl/ibex_lockstep.sv)
- [rtl/ibex_top.sv](rtl/ibex_top.sv)
- [rtl/ibex_top_tracing.sv](rtl/ibex_top_tracing.sv)

</details>



This page provides an overview of the various configuration options available for the Ibex RISC-V core. These options allow users to customize Ibex's functionality, performance, area, power consumption, and security features to meet different application requirements.

For details on individual RTL parameters, see [RTL Parameters](#3.1). For details on predefined configurations, see [Named Configurations](#3.2).

## Overview of Configuration System

Ibex provides extensive configurability through its parameter system, allowing the core to be optimized for different use cases ranging from minimal area embedded controllers to more feature-rich, security-hardened implementations.

### Configuration Architecture

The following diagram illustrates how configuration flows from high-level definitions down to the RTL implementation.

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        Config["ibex_configs.yaml<br/>Named Configurations"]
        IbexPkg["ibex_pkg.sv<br/>Parameter Enums/Types"]
        TopParams["ibex_top.sv<br/>Module Parameters"]
    end

    subgraph "Configuration Tools"
        ConfigTool["ibex_config.py<br/>Config Management Tool"]
    end

    subgraph "Configuration Outputs"
        Fusesoc["FuseSoC .core Files"]
        Direct["Direct RTL Parameters"]
    end

    Config --> ConfigTool
    IbexPkg --> TopParams
    ConfigTool --> Fusesoc
    ConfigTool --> Direct
    TopParams --> RTL["ibex_core.sv<br/>RTL Implementation"]
    
    style RTL stroke-width:2px
```

Sources: [ibex_configs.yaml:1-5](), [rtl/ibex_top.sv:15-60](), [ibex_core.core:49-170](), [ibex_top.core:38-159]()

### Configuration Flow

Users typically interact with the configuration system by selecting a named profile or overriding specific parameters during the build process.

```mermaid
flowchart LR
    subgraph "User Flow"
        direction TB
        A["Select Profile<br/>(ibex_configs.yaml)"] --> B["Customize Parameters<br/>(vlogparam / vlogdefine)"]
        B --> C["Run FuseSoC<br/>(fusesoc run ...)"]
        C --> D["Synthesis / Simulation"]
    end

    subgraph "Predefined Profiles"
        direction TB
        small["small"]
        opentitan["opentitan"]
        maxperf["maxperf"]
    end

    A -.-> Profiles["Named Configurations"]
    Profiles --- small
    Profiles --- opentitan
    Profiles --- maxperf
```

Sources: [ibex_configs.yaml:19-104](), [ibex_top.core:160-199](), [doc/02_user/integration.rst:68-74]()

## Core Parameters

Ibex parameters are categorized into groups that affect different aspects of the core. The table below summarizes the key parameters available in the top-level `ibex_top` module. For a full technical deep-dive, see [RTL Parameters](#3.1).

| Parameter Category | Key Parameters | Purpose |
|-------------------|----------------|---------|
| **ISA Configuration** | `RV32E`, `RV32M`, `RV32B`, `RV32ZC` | Control the RISC-V ISA features implemented [rtl/ibex_top.sv:24-27]() |
| **Pipeline Features** | `BranchTargetALU`, `WritebackStage` | Control pipeline optimizations for performance [rtl/ibex_top.sv:29-30]() |
| **Register File** | `RegFile` | Select implementation (FF, Latch, FPGA) [rtl/ibex_top.sv:28]() |
| **Memory Systems** | `ICache`, `ICacheECC`, `ICacheScramble` | Enable/configure instruction cache [rtl/ibex_top.sv:31-32, 40]() |
| **Security Features** | `SecureIbex`, `PMPEnable`, `LockstepOffset` | Enable hardening and memory protection [rtl/ibex_top.sv:16, 36-37]() |
| **Debug** | `DbgTriggerEn`, `DmBaseAddr` | Configure debug capabilities [rtl/ibex_top.sv:34, 44]() |
| **Performance** | `MHPMCounterNum`, `MHPMCounterWidth` | Configure hardware performance monitors [rtl/ibex_top.sv:19-20]() |

Sources: [rtl/ibex_top.sv:15-60](), [ibex_core.core:64-170]()

### ISA and Pipeline Customization

The core can be configured for various RISC-V extensions. For example, the `RV32M` parameter accepts values from the `ibex_pkg::rv32m_e` enum, such as `RV32MSingleCycle` or `RV32MFast` [rtl/ibex_top.sv:25](). Performance can be further tuned by enabling the `WritebackStage` to create a 3-stage pipeline or the `BranchTargetALU` to reduce branch penalties [ibex_core.core:105-116]().

### Security and Protection

Security is a primary focus of Ibex. The `SecureIbex` parameter acts as a master switch for several hardening features, including data-independent timing and dummy instruction insertion [rtl/ibex_top.sv:36-38](). Memory protection is handled via the `PMPEnable` parameter, which allows defining up to 16 regions via `PMPNumRegions` [rtl/ibex_top.sv:16-18]().

For details on security implementation, see [Security Features](#2.7).

## Predefined Configurations

Ibex provides several named configurations in `ibex_configs.yaml` to simplify the selection of parameters for common use cases. For a detailed list of all profiles, see [Named Configurations](#3.2).

### Supported Configurations

These configurations are the focus of verification and development:

*   **small**: Optimized for minimum area with a 2-stage pipeline and `RV32MFast` multiplier [ibex_configs.yaml:19-37]().
*   **opentitan**: The security-hardened configuration used in the OpenTitan project, featuring ICache, ECC, scrambling, and a 3-stage pipeline [ibex_configs.yaml:40-58]().
*   **maxperf**: Performance-optimized with a 3-stage pipeline and single-cycle multiplier [ibex_configs.yaml:64-82]().

### Experimental Configurations

*   **experimental-branch-predictor**: Enables the `BranchPredictor` parameter for testing static branch prediction logic [ibex_configs.yaml:183-200]().

Sources: [ibex_configs.yaml:1-200]()

## Configuration in Example Systems

The configuration system is used extensively in the provided example designs to tailor the core for specific simulation or FPGA targets.

*   **Simple System**: The `ibex_simple_system` module exposes these parameters to the top level, allowing users to pass them via FuseSoC during simulation [examples/simple_system/rtl/ibex_simple_system.sv:46-64]().
*   **Compliance**: The `ibex_riscv_compliance` wrapper uses parameters to ensure the core matches the requirements of the RISC-V formal and compliance suites [dv/riscv_compliance/rtl/ibex_riscv_compliance.sv:18-36]().

Sources: [examples/simple_system/rtl/ibex_simple_system.sv:199-230](), [dv/riscv_compliance/rtl/ibex_riscv_compliance.sv:142-166]()

---

# Page: RTL Parameters

# RTL Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/02_user/integration.rst](doc/02_user/integration.rst)
- [dv/riscv_compliance/ibex_riscv_compliance.core](dv/riscv_compliance/ibex_riscv_compliance.core)
- [dv/riscv_compliance/rtl/ibex_riscv_compliance.sv](dv/riscv_compliance/rtl/ibex_riscv_compliance.sv)
- [dv/uvm/core_ibex/tb/core_ibex_tb_top.sv](dv/uvm/core_ibex/tb/core_ibex_tb_top.sv)
- [dv/verilator/simple_system_cosim/ibex_simple_system_cosim.core](dv/verilator/simple_system_cosim/ibex_simple_system_cosim.core)
- [examples/simple_system/ibex_simple_system.core](examples/simple_system/ibex_simple_system.core)
- [examples/simple_system/rtl/ibex_simple_system.sv](examples/simple_system/rtl/ibex_simple_system.sv)
- [ibex_core.core](ibex_core.core)
- [ibex_top.core](ibex_top.core)
- [ibex_top_tracing.core](ibex_top_tracing.core)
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



This document describes the RTL parameters used to configure the Ibex RISC-V core. These parameters allow implementers to tailor the core's characteristics to meet specific requirements for area, performance, security, and feature support.

## Parameter Overview

Ibex provides a wide range of configurable parameters defined in the top-level modules `ibex_top` and `ibex_core`. These parameters are passed down through the hierarchy to sub-components like the fetch stage, decode stage, and CSR file.

```mermaid
flowchart TD
    subgraph "Parameter Categories"
        ISA["ISA Extensions
        - RV32E
        - RV32M
        - RV32B
        - RV32ZC"]
        
        Pipeline["Pipeline Features
        - BranchTargetALU
        - WritebackStage
        - BranchPredictor"]
        
        Memory["Memory Features
        - ICache/ICacheECC
        - PMP Configuration
        - MemECC"]
        
        Security["Security Features
        - SecureIbex
        - DummyInstructions
        - RegFileECC"]
        
        Debug["Debug Features
        - DbgTriggerEn
        - DbgHwBreakNum"]
        
        RegFile["Register File
        - RegFile type
        - RegFileDataWidth"]
        
        Counters["Performance Counters
        - MHPMCounterNum
        - MHPMCounterWidth"]
    end
    
    ParamConfig["RTL Parameters"] --> ISA
    ParamConfig --> Pipeline
    ParamConfig --> Memory
    ParamConfig --> Security
    ParamConfig --> Debug
    ParamConfig --> RegFile
    ParamConfig --> Counters
```

Sources: [rtl/ibex_core.sv:17-55](), [rtl/ibex_top.sv:16-59](), [ibex_core.core:49-170]()

## Core Parameter Hierarchy

The following diagram illustrates how parameters defined at the top level propagate to specific RTL modules.

```mermaid
graph TD
    subgraph "Top Level: ibex_top.sv"
        TOP["ibex_top"]
    end

    subgraph "Core Logic: ibex_core.sv"
        CORE["ibex_core"]
    end

    subgraph "Sub-Modules"
        IF["ibex_if_stage.sv
        (ICache, BranchPredictor)"]
        ID["ibex_id_stage.sv
        (RV32M, RV32B, RV32E)"]
        CSR["ibex_cs_registers.sv
        (PMPEnable, MHPMCounterNum)"]
        LSU["ibex_load_store_unit.sv
        (MemECC)"]
        LS["ibex_lockstep.sv
        (LockstepOffset)"]
    end

    TOP -- "Propagates Parameters" --> CORE
    TOP -- "Instantiates if SecureIbex=1" --> LS
    CORE --> IF
    CORE --> ID
    CORE --> CSR
    CORE --> LSU
```

Sources: [rtl/ibex_top.sv:421-550](), [rtl/ibex_core.sv:420-720](), [rtl/ibex_lockstep.sv:11-54]()

## ISA Extensions

Ibex supports various RISC-V ISA extensions. The implementation style (e.g., area vs. performance) is often controlled via enums defined in `ibex_pkg.sv`.

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `RV32E` | Enables the embedded subset (16 registers) | `1'b0` | `1'b0`, `1'b1` |
| `RV32M` | Integer Multiply/Divide support | `RV32MFast` | `RV32MNone`, `RV32MSlow`, `RV32MFast`, `RV32MSingleCycle` |
| `RV32B` | Bit manipulation extension support | `RV32BNone` | `RV32BNone`, `RV32BBalanced`, `RV32BOTEarlGrey`, `RV32BFull` |
| `RV32ZC` | Compressed instruction subset support | `RV32ZcaZcbZcmp`| `RV32Zca`, `RV32ZcaZcb`, `RV32ZcaZcmp`, `RV32ZcaZcbZcmp` |

The `RV32M` parameter determines whether the core uses `ibex_multdiv_fast.sv` or `ibex_multdiv_slow.sv`. `RV32B` affects the `ibex_alu.sv` complexity and the `ibex_decoder.sv` logic.

Sources: [rtl/ibex_pkg.sv:41-60](), [rtl/ibex_core.sv:25-28](), [rtl/ibex_decoder.sv:17-20](), [ibex_core.core:64-86]()

## Pipeline and Performance Features

These parameters modify the microarchitecture of the pipeline stages.

| Parameter | Description | Default | 
|-----------|-------------|---------|
| `BranchTargetALU` | Dedicated ALU for branch targets in ID stage | `1'b0` |
| `WritebackStage` | Enables a third pipeline stage (WB) | `1'b0` |
| `BranchPredictor` | Enables static branch prediction | `1'b0` |

`BranchTargetALU` allows branches to be resolved faster by calculating targets in `ibex_id_stage.sv` rather than waiting for the main ALU in EX. `WritebackStage` enables `ibex_wb_stage.sv`, which decouples load/store responses from the execution pipeline.

Sources: [rtl/ibex_core.sv:29-36](), [rtl/ibex_id_stage.sv:25-27](), [rtl/ibex_controller.sv:14-15](), [ibex_core.core:105-122]()

## Memory and Protection

### Instruction Cache
The instruction cache is configured via several parameters passed to `ibex_if_stage.sv` and subsequently to the `ibex_icache` module.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `ICache` | Enables the instruction cache | `1'b0` |
| `ICacheECC` | Enables ECC protection for cache RAMs | `1'b0` |
| `ICacheScramble` | Enables scrambling of cache data | `1'b0` |

### Physical Memory Protection (PMP)
PMP parameters configure the `ibex_pmp.sv` module logic and the associated CSRs in `ibex_cs_registers.sv`.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `PMPEnable` | Master enable for PMP logic | `1'b0` |
| `PMPGranularity` | Power-of-two granularity (0 = 4 bytes) | `0` |
| `PMPNumRegions` | Number of implemented PMP regions | `4` |

Sources: [rtl/ibex_core.sv:17-22](), [rtl/ibex_if_stage.sv:20-25](), [rtl/ibex_cs_registers.sv:21-26](), [ibex_core.core:141-158]()

## Security Features

The `SecureIbex` parameter is a high-level toggle that enables several hardening features.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `SecureIbex` | Master switch for security hardening | `1'b0` |
| `DummyInstructions` | Randomly inserts dummy instructions | `1'b0` |
| `RegFileECC` | Adds ECC bits to the register file | `1'b0` |
| `LockstepOffset` | Cycle delay for the shadow core | `1` |

When `SecureIbex` is enabled in `ibex_top.sv`, it typically triggers the instantiation of `ibex_lockstep.sv`, which maintains a redundant copy of the core logic to detect transient faults or tampering.

Sources: [rtl/ibex_top.sv:36-42](), [rtl/ibex_core.sv:42-47](), [rtl/ibex_lockstep.sv:12-45](), [ibex_core.core:129-140]()

## Register File and Debug

### Register File
The `RegFile` parameter selects the hardware implementation of the general-purpose registers.

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `RegFile` | Implementation style | `RegFileFF` | `RegFileFF`, `RegFileFPGA`, `RegFileLatch` |
| `RegFileDataWidth` | Data width (extended if ECC enabled) | `32` | 32 or 39 (with ECC) |

### Debug
Configures the RISC-V Debug specification support, including the number of hardware breakpoints managed by `ibex_cs_registers.sv`.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `DbgTriggerEn` | Enables debug triggers/breakpoints | `1'b0` |
| `DbgHwBreakNum` | Number of hardware breakpoint registers | `1` |
| `DmBaseAddr` | Debug Module base address | `32'h1A110000` |

Sources: [rtl/ibex_pkg.sv:35-39](), [rtl/ibex_top.sv:28-35](), [rtl/ibex_core.sv:37-38](), [rtl/ibex_cs_registers.sv:13-14]()

## Performance Counters

The number and width of Hardware Performance Monitor (HPM) counters are configurable. These are implemented within `ibex_cs_registers.sv`.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `MHPMCounterNum` | Number of event counters | `0` (Max 29) |
| `MHPMCounterWidth` | Bit width of counters | `40` |

Sources: [rtl/ibex_core.sv:23-24](), [rtl/ibex_cs_registers.sv:19-20](), [ibex_core.core:159-170]()

## Additional Identification Parameters

These parameters allow implementers to set the values returned by identification CSRs.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `CsrMvendorId` | Value for `mvendorid` CSR | `32'b0` |
| `CsrMimpId` | Value for `mimpid` CSR | `32'b0` |

Sources: [rtl/ibex_core.sv:53-55](), [rtl/ibex_top.sv:54-59](), [rtl/ibex_cs_registers.sv:31-33]()

---

# Page: Named Configurations

# Named Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/setup-cosim.sh](ci/setup-cosim.sh)
- [ci/vars.env](ci/vars.env)
- [dv/uvm/core_ibex/Makefile](dv/uvm/core_ibex/Makefile)
- [dv/uvm/core_ibex/riscv_dv_extension/ml_testlist.yaml](dv/uvm/core_ibex/riscv_dv_extension/ml_testlist.yaml)
- [dv/uvm/core_ibex/scripts/__init__.py](dv/uvm/core_ibex/scripts/__init__.py)
- [dv/uvm/core_ibex/scripts/ibex_cmd.py](dv/uvm/core_ibex/scripts/ibex_cmd.py)
- [dv/uvm/core_ibex/scripts/scripts_lib.py](dv/uvm/core_ibex/scripts/scripts_lib.py)
- [dv/uvm/core_ibex/vcs.tcl](dv/uvm/core_ibex/vcs.tcl)
- [dv/uvm/core_ibex/yaml/rtl_simulation.yaml](dv/uvm/core_ibex/yaml/rtl_simulation.yaml)
- [ibex_configs.yaml](ibex_configs.yaml)
- [util/ibex_config.py](util/ibex_config.py)

</details>



Named configurations in Ibex provide predefined parameter sets for the RISC-V core, allowing users to easily select common configurations without specifying individual parameters. These configurations enable different trade-offs between performance, area, features, and verification status.

## Configuration System Overview

Ibex manages complexity through a system of named configurations defined in `ibex_configs.yaml` which are processed by the `ibex_config.py` utility. The `Config` class in this utility validates fields against a set of `known_fields` to ensure consistency across the RTL and configuration files.

### Configuration Data Flow

The following diagram illustrates how the `ibex_config.py` script bridges the gap between the YAML definition and the RTL parameters used by the simulators and synthesis tools.

**Configuration Tooling Bridge**
```mermaid
flowchart TD
    subgraph "Natural Language / YAML Space"
        YAML["ibex_configs.yaml<br/>(Named Config Definitions)"]
    end

    subgraph "Python Logic Space (util/ibex_config.py)"
        ConfigClass["class Config"]
        KnownFields["Config.known_fields<br/>(Validation List)"]
        FusesocOpts["class FusesocOpts<br/>(Generates --Param=Val)"]
        SimOpts["class SimOpts<br/>(Generates +Define/Param)"]
    end

    subgraph "Code Entity Space (RTL & DV)"
        Top["ibex_top.sv<br/>(Module Parameters)"]
        DV["dv/uvm/core_ibex<br/>(Simulation Environment)"]
    end

    YAML -->|Parsed by| ConfigClass
    ConfigClass -->|Validated by| KnownFields
    ConfigClass --> FusesocOpts
    ConfigClass --> SimOpts
    FusesocOpts -->|Provides args to| Top
    SimOpts -->|Provides plusargs to| DV
```
Sources: [util/ibex_config.py:21-42](), [util/ibex_config.py:124-136](), [util/ibex_config.py:159-205](), [ibex_configs.yaml:1-7]()

## Configuration Categories

Ibex configurations are categorized based on their development and verification status in `ibex_configs.yaml`.

```mermaid
flowchart LR
    subgraph "Ibex Named Configurations"
        direction TB
        subgraph "Supported"
            small["small"]
            opentitan["opentitan"]
            maxperf["maxperf"]
            maxperf_pmp_bm["maxperf-pmp-bmbalanced"]
        end

        subgraph "Other"
            maxperf_pmp["maxperf-pmp"]
            maxperf_pmp_bmfull["maxperf-pmp-bmfull"]
            icache["maxperf-pmp-bmfull-icache"]
        end

        subgraph "Experimental"
            branch_pred["experimental-branch-predictor"]
        end
    end
```
Sources: [ibex_configs.yaml:19-104](), [ibex_configs.yaml:106-175](), [ibex_configs.yaml:177-200]()

## Supported Configurations

These configurations are the primary focus of verification regressions.

| Configuration | Pipeline | Multiplier | Security | Key Features |
|:---|:---|:---|:---|:---|
| **small** | 2-stage | 3-cycle (Fast) | None | Minimal area, RV32Zca [ibex_configs.yaml:19-37]() |
| **opentitan** | 3-stage | 1-cycle | Full | ICache, Scrambling, 16 PMP regions [ibex_configs.yaml:40-58]() |
| **maxperf** | 3-stage | 1-cycle | None | Max throughput, no PMP/ICache [ibex_configs.yaml:64-82]() |
| **maxperf-pmp-bmbalanced** | 3-stage | 1-cycle | None | PMP + Balanced Bitmanip [ibex_configs.yaml:85-103]() |

Sources: [ibex_configs.yaml:19-103]()

## Configuration Details

### Small Configuration
The "small" configuration is designed for area-constrained applications. It uses a 2-stage pipeline by disabling `WritebackStage` and `BranchTargetALU`. It implements the `RV32Zca` extension for code density and utilizes the `ibex_pkg::RV32MFast` multiplier.
Sources: [ibex_configs.yaml:19-37]()

### OpenTitan Configuration
This is the most feature-complete configuration, used in the OpenTitan secure SoC. It enables `SecureIbex`, `ICacheScramble`, and `ICacheECC`. It uses the `RV32BOTEarlGrey` bit-manipulation subset and provides 16 PMP regions.
Sources: [ibex_configs.yaml:40-58]()

### MaxPerf Configuration
Optimized for raw performance without the area overhead of security features. It enables the `WritebackStage` and `BranchTargetALU` to minimize stalls and uses `ibex_pkg::RV32MSingleCycle` for high-throughput math.
Sources: [ibex_configs.yaml:64-82]()

### Experimental: Branch Predictor
The `experimental-branch-predictor` configuration enables the `BranchPredictor` parameter. As noted in the configuration file, this feature is not yet fully verified and is intended for evaluation only.
Sources: [ibex_configs.yaml:183-200]()

## Using the Configuration Tool

The `util/ibex_config.py` script is the central entry point for managing these configurations. It is used by the DV environment to filter tests and set simulator flags.

**DV Configuration Logic**
```mermaid
flowchart TD
    subgraph "Verification Scripts (dv/uvm/core_ibex/scripts/)"
        IBCMD["ibex_cmd.py"]
        Filter["filter_tests_by_config()"]
    end

    subgraph "Configuration Utility"
        ConfigPy["util/ibex_config.py"]
    end

    subgraph "Simulation Execution"
        Make["Makefile<br/>(IBEX_CONFIG=opentitan)"]
        VCS["VCS/Questa/XLM"]
    end

    Make -->|Calls| IBCMD
    IBCMD -->|Invokes| ConfigPy
    IBCMD -->|Calls| Filter
    Filter -->|Checks| testlist.yaml
    ConfigPy -->|Generates| VCS
```
Sources: [dv/uvm/core_ibex/scripts/ibex_cmd.py:33-54](), [dv/uvm/core_ibex/scripts/ibex_cmd.py:126-189](), [dv/uvm/core_ibex/Makefile:50-53]()

### Common Commands
1.  **Generate FuseSoC flags**:
    `./util/ibex_config.py opentitan fusesoc_opts`
    Sources: [util/ibex_config.py:124-136]()

2.  **Query specific parameters**:
    `./util/ibex_config.py small query_fields RV32M RegFile`
    Sources: [util/ibex_config.py:138-157]()

3.  **Integration in DV**:
    The DV `Makefile` defaults to `IBEX_CONFIG := opentitan`. This variable is passed to `metadata.py` and eventually used by `ibex_cmd.py` to fetch ISA strings and simulator-specific compile options.
    Sources: [dv/uvm/core_ibex/Makefile:50](), [dv/uvm/core_ibex/scripts/ibex_cmd.py:81-83]()

---

# Page: Verification Framework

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

# Page: UVM Testbench

# UVM Testbench

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_agent.sv](dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_agent.sv)
- [dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_agent_pkg.sv](dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_agent_pkg.sv)
- [dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf.sv](dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf.sv)
- [dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_agent_pkg.sv](dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_agent_pkg.sv)
- [dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_monitor.sv](dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_monitor.sv)
- [dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_pkg.sv](dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_pkg.sv)
- [dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_request_driver.sv](dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_request_driver.sv)
- [dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_response_agent.sv](dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_response_agent.sv)
- [dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_response_agent_cfg.sv](dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_response_agent_cfg.sv)
- [dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_response_driver.sv](dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_response_driver.sv)
- [dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_response_seq_lib.sv](dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_response_seq_lib.sv)
- [dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_response_sequencer.sv](dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_response_sequencer.sv)
- [dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_seq_item.sv](dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_seq_item.sv)
- [dv/uvm/core_ibex/common/irq_agent/irq_agent_pkg.sv](dv/uvm/core_ibex/common/irq_agent/irq_agent_pkg.sv)
- [dv/uvm/core_ibex/common/irq_agent/irq_monitor.sv](dv/uvm/core_ibex/common/irq_agent/irq_monitor.sv)
- [dv/uvm/core_ibex/common/irq_agent/irq_request_driver.sv](dv/uvm/core_ibex/common/irq_agent/irq_request_driver.sv)
- [dv/uvm/core_ibex/env/core_ibex_csr_if.sv](dv/uvm/core_ibex/env/core_ibex_csr_if.sv)
- [dv/uvm/core_ibex/env/core_ibex_dut_probe_if.sv](dv/uvm/core_ibex/env/core_ibex_dut_probe_if.sv)
- [dv/uvm/core_ibex/env/core_ibex_env.sv](dv/uvm/core_ibex/env/core_ibex_env.sv)
- [dv/uvm/core_ibex/env/core_ibex_env_cfg.sv](dv/uvm/core_ibex/env/core_ibex_env_cfg.sv)
- [dv/uvm/core_ibex/env/core_ibex_env_pkg.sv](dv/uvm/core_ibex/env/core_ibex_env_pkg.sv)
- [dv/uvm/core_ibex/env/core_ibex_instr_monitor_if.sv](dv/uvm/core_ibex/env/core_ibex_instr_monitor_if.sv)
- [dv/uvm/core_ibex/env/core_ibex_scoreboard.sv](dv/uvm/core_ibex/env/core_ibex_scoreboard.sv)
- [dv/uvm/core_ibex/env/core_ibex_vseqr.sv](dv/uvm/core_ibex/env/core_ibex_vseqr.sv)
- [dv/uvm/core_ibex/riscv_dv_extension/ibex_asm_program_gen.sv](dv/uvm/core_ibex/riscv_dv_extension/ibex_asm_program_gen.sv)
- [dv/uvm/core_ibex/riscv_dv_extension/ibex_debug_triggers_overrides.sv](dv/uvm/core_ibex/riscv_dv_extension/ibex_debug_triggers_overrides.sv)
- [dv/uvm/core_ibex/riscv_dv_extension/ibex_directed_instr_lib.sv](dv/uvm/core_ibex/riscv_dv_extension/ibex_directed_instr_lib.sv)
- [dv/uvm/core_ibex/riscv_dv_extension/riscv_core_setting.tpl.sv](dv/uvm/core_ibex/riscv_dv_extension/riscv_core_setting.tpl.sv)
- [dv/uvm/core_ibex/riscv_dv_extension/testlist.yaml](dv/uvm/core_ibex/riscv_dv_extension/testlist.yaml)
- [dv/uvm/core_ibex/riscv_dv_extension/user_extension.svh](dv/uvm/core_ibex/riscv_dv_extension/user_extension.svh)
- [dv/uvm/core_ibex/tests/core_ibex_base_test.sv](dv/uvm/core_ibex/tests/core_ibex_base_test.sv)
- [dv/uvm/core_ibex/tests/core_ibex_new_seq_lib.sv](dv/uvm/core_ibex/tests/core_ibex_new_seq_lib.sv)
- [dv/uvm/core_ibex/tests/core_ibex_seq_lib.sv](dv/uvm/core_ibex/tests/core_ibex_seq_lib.sv)
- [dv/uvm/core_ibex/tests/core_ibex_test_lib.sv](dv/uvm/core_ibex/tests/core_ibex_test_lib.sv)
- [dv/uvm/core_ibex/tests/core_ibex_test_pkg.sv](dv/uvm/core_ibex/tests/core_ibex_test_pkg.sv)
- [dv/uvm/core_ibex/tests/core_ibex_vseq.sv](dv/uvm/core_ibex/tests/core_ibex_vseq.sv)

</details>



This page explains the UVM-based testbench architecture and components used for verifying the Ibex RISC-V core. The environment provides a robust framework for stimulus generation, protocol checking, and functional verification through co-simulation.

## Testbench Architecture

The Ibex UVM testbench is a modular environment that encapsulates the DUT (Device Under Test) and connects it to various UVM agents. It utilizes a virtual sequencer to coordinate complex stimulus scenarios across multiple interfaces.

### Component Hierarchy and Data Flow

The following diagram maps the high-level verification components to their respective SystemVerilog classes and shows the flow of instruction and data transactions.

```mermaid
graph TD
    subgraph "UVM Test Layer"
        TEST["core_ibex_base_test"]
        VSEQ["core_ibex_vseq"]
    end

    subgraph "UVM Environment [core_ibex_env]"
        ENV_CFG["core_ibex_env_cfg"]
        SCBD["core_ibex_scoreboard"]
        
        subgraph "Agents"
            IMEM_A["ibex_mem_intf_response_agent (Instr)"]
            DMEM_A["ibex_mem_intf_response_agent (Data)"]
            IRQ_A["irq_agent"]
            COSIM_A["ibex_cosim_agent"]
        end
    end

    subgraph "DUT & Interfaces"
        DUT["ibex_top / ibex_core"]
        DUT_PROBE["core_ibex_dut_probe_if"]
        IMEM_IF["ibex_mem_intf (Instr)"]
        DMEM_IF["ibex_mem_intf (Data)"]
    end

    TEST --> VSEQ
    VSEQ --> IMEM_A
    VSEQ --> DMEM_A
    VSEQ --> IRQ_A
    
    IMEM_A <--> IMEM_IF
    DMEM_A <--> DMEM_IF
    IRQ_A --> DUT
    
    IMEM_IF <--> DUT
    DMEM_IF <--> DUT
    DUT_PROBE -.-> DUT
    
    DUT --> COSIM_A
    COSIM_A --> SCBD
    SCBD -.-> ENV_CFG
```

**Sources:**
- [dv/uvm/core_ibex/tests/core_ibex_base_test.sv:7-19]()
- [dv/uvm/core_ibex/env/core_ibex_env.sv:15-60]()
- [dv/uvm/core_ibex/tests/core_ibex_vseq.sv:9-25]()

---

## Key Components

### 1. core_ibex_base_test
The `core_ibex_base_test` is the primary base class for all Ibex tests. It handles the environment setup, configuration retrieval from the `uvm_config_db`, and test phase management.

*   **ISA Configuration:** It dynamically constructs the RISC-V ISA string (e.g., `rv32imc`) based on RTL parameters like `RV32E`, `RV32M`, and `RV32B` [dv/uvm/core_ibex/tests/core_ibex_base_test.sv:52-85]().
*   **Binary Loading:** Retrieves test binary paths via plusargs (`+bin`, `+bin_main`) to initialize the memory model [dv/uvm/core_ibex/tests/core_ibex_base_test.sv:98-119]().
*   **Timeout Management:** Implements a watchdog timer using `timeout_in_cycles` to prevent infinite simulations [dv/uvm/core_ibex/tests/core_ibex_base_test.sv:23-24]().

**Sources:**
- [dv/uvm/core_ibex/tests/core_ibex_base_test.sv:7-135]()

### 2. Environment and Scoreboard
The `core_ibex_env` aggregates all agents and the `core_ibex_scoreboard`. The scoreboard is responsible for end-to-end verification, typically by comparing DUT retired instructions against the co-simulation model.

*   **Double Fault Detection:** The environment configuration `core_ibex_env_cfg` includes knobs to detect back-to-back exceptions that might indicate a core lockup [dv/uvm/core_ibex/env/core_ibex_env_cfg.sv:24-30]().
*   **Integrity Error Injection:** The environment can be configured to inject memory integrity errors via `enable_mem_intg_err` [dv/uvm/core_ibex/env/core_ibex_env_cfg.sv:10]().

**Sources:**
- [dv/uvm/core_ibex/env/core_ibex_env.sv:15-60]()
- [dv/uvm/core_ibex/env/core_ibex_env_cfg.sv:5-40]()

### 3. Memory Interface Agents
Ibex uses two instances of the `ibex_mem_intf_response_agent`: one for the Instruction side and one for the Data side.

*   **Response Generation:** The `ibex_mem_intf_response_seq` pulls requests from the sequencer and generates randomized `rvalid` delays and data responses [dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_response_seq_lib.sv:104-125]().
*   **Integrity Support:** It automatically calculates and appends SECDED integrity bits using `prim_secded_inv_39_32_enc` [dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_response_seq_lib.sv:152]().
*   **Spurious Responses:** The data-side agent can be configured to generate "spurious" responses (responses without a matching request) to stress the core's bus integrity logic [dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_response_seq_lib.sv:56-88]().

**Sources:**
- [dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_response_seq_lib.sv:9-166]()
- [dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_response_driver.sv:113-162]()

### 4. IRQ Agent and Debug Sequences
The IRQ agent stimulates the core's interrupt pins. 

*   **irq_new_seq:** Randomizes the type of interrupt (NMI, External, Timer, Software) and the duration for which the interrupt signal remains asserted [dv/uvm/core_ibex/tests/core_ibex_new_seq_lib.sv:122-172]().
*   **debug_new_seq:** Drives the `debug_req` signal to force the core into Debug Mode, simulating external debugger interaction [dv/uvm/core_ibex/tests/core_ibex_new_seq_lib.sv:176-202]().

**Sources:**
- [dv/uvm/core_ibex/tests/core_ibex_new_seq_lib.sv:122-202]()
- [dv/uvm/core_ibex/tests/core_ibex_vseq.sv:73-113]()

### 5. DUT Probe Interface
The `core_ibex_dut_probe_if` provides a way for the UVM environment to "peek" into the RTL without using absolute hierarchical paths in the test classes.

*   **Signal Probing:** It uses macros like `DV_CREATE_SIGNAL_PROBE_FUNCTION` to create accessor functions for internal signals like register file enables (`rf_ren_a/b`) and alert outputs [dv/uvm/core_ibex/env/core_ibex_dut_probe_if.sv:97-108]().
*   **State Tracking:** It tracks internal FSM states, such as `ctrl_fsm_cs`, to help the testbench understand when the core has taken an interrupt [dv/uvm/core_ibex/env/core_ibex_dut_probe_if.sv:51-57]().

**Sources:**
- [dv/uvm/core_ibex/env/core_ibex_dut_probe_if.sv:9-110]()

---

## Data Flow: Instruction Fetch to Retirement

The following sequence diagram illustrates how a single instruction flows through the testbench components.

```mermaid
sequenceDiagram
    participant DUT as Ibex Core (RTL)
    participant IMEM as ibex_mem_intf_response_driver
    participant MEM as mem_model
    participant COSIM as ibex_cosim_agent (Spike)
    participant SCBD as core_ibex_scoreboard

    DUT->>IMEM: Request (addr)
    IMEM->>MEM: Read Memory
    MEM-->>IMEM: Data
    IMEM-->>DUT: Response (rvalid, rdata, rintg)
    
    Note over DUT: Execute Instruction
    
    DUT->>COSIM: RVFI Trace (Retired Instr)
    COSIM->>COSIM: Step Spike ISS
    COSIM->>SCBD: Comparison Packet
    SCBD->>SCBD: Check GPR/PC/CSR Mismatch
```

**Sources:**
- [dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_response_seq_lib.sv:139-141]()
- [dv/uvm/core_ibex/common/ibex_mem_intf_agent/ibex_mem_intf_response_driver.sv:138-146]()
- [dv/uvm/core_ibex/tests/core_ibex_base_test.sv:139-147]()

---

## Integrity Testing Scenarios

The testbench includes specialized tests that use the `dut_vif` and `uvm_hdl_force` to verify security and reliability features.

| Test Class | Targeted Component | Mechanism |
| :--- | :--- | :--- |
| `core_ibex_pc_intg_test` | Program Counter | Glitches a bit in `if_stage_i.pc_if_o` and checks for `alert_major_internal_o` [dv/uvm/core_ibex/tests/core_ibex_test_lib.sv:14-87](). |
| `core_ibex_rf_intg_test` | Register File | Corrupts `rf_rdata_a/b` during a read and verifies that the core triggers a major alert [dv/uvm/core_ibex/tests/core_ibex_test_lib.sv:92-196](). |

**Sources:**
- [dv/uvm/core_ibex/tests/core_ibex_test_lib.sv:14-196]()

---

# Page: RISC-V DV Integration

# RISC-V DV Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dv/uvm/core_ibex/Makefile](dv/uvm/core_ibex/Makefile)
- [dv/uvm/core_ibex/directed_tests/custom_macros.h](dv/uvm/core_ibex/directed_tests/custom_macros.h)
- [dv/uvm/core_ibex/directed_tests/directed_testlist.yaml](dv/uvm/core_ibex/directed_tests/directed_testlist.yaml)
- [dv/uvm/core_ibex/directed_tests/empty/empty.S](dv/uvm/core_ibex/directed_tests/empty/empty.S)
- [dv/uvm/core_ibex/directed_tests/gen_testlist.py](dv/uvm/core_ibex/directed_tests/gen_testlist.py)
- [dv/uvm/core_ibex/directed_tests/pmp_mseccfg_test/pmp_mseccfg_test.S](dv/uvm/core_ibex/directed_tests/pmp_mseccfg_test/pmp_mseccfg_test.S)
- [dv/uvm/core_ibex/directed_tests/u_mode_exec_test/u_mode_exec_test.S](dv/uvm/core_ibex/directed_tests/u_mode_exec_test/u_mode_exec_test.S)
- [dv/uvm/core_ibex/riscv_dv_extension/ddm_link.ld](dv/uvm/core_ibex/riscv_dv_extension/ddm_link.ld)
- [dv/uvm/core_ibex/riscv_dv_extension/ml_testlist.yaml](dv/uvm/core_ibex/riscv_dv_extension/ml_testlist.yaml)
- [dv/uvm/core_ibex/scripts/__init__.py](dv/uvm/core_ibex/scripts/__init__.py)
- [dv/uvm/core_ibex/scripts/build_instr_gen.py](dv/uvm/core_ibex/scripts/build_instr_gen.py)
- [dv/uvm/core_ibex/scripts/check_logs.py](dv/uvm/core_ibex/scripts/check_logs.py)
- [dv/uvm/core_ibex/scripts/collect_results.py](dv/uvm/core_ibex/scripts/collect_results.py)
- [dv/uvm/core_ibex/scripts/compile_tb.py](dv/uvm/core_ibex/scripts/compile_tb.py)
- [dv/uvm/core_ibex/scripts/compile_test.py](dv/uvm/core_ibex/scripts/compile_test.py)
- [dv/uvm/core_ibex/scripts/get_fcov.py](dv/uvm/core_ibex/scripts/get_fcov.py)
- [dv/uvm/core_ibex/scripts/ibex_cmd.py](dv/uvm/core_ibex/scripts/ibex_cmd.py)
- [dv/uvm/core_ibex/scripts/merge_cov.py](dv/uvm/core_ibex/scripts/merge_cov.py)
- [dv/uvm/core_ibex/scripts/metadata.py](dv/uvm/core_ibex/scripts/metadata.py)
- [dv/uvm/core_ibex/scripts/riscvdv_interface.py](dv/uvm/core_ibex/scripts/riscvdv_interface.py)
- [dv/uvm/core_ibex/scripts/run_instr_gen.py](dv/uvm/core_ibex/scripts/run_instr_gen.py)
- [dv/uvm/core_ibex/scripts/run_rtl.py](dv/uvm/core_ibex/scripts/run_rtl.py)
- [dv/uvm/core_ibex/scripts/scripts_lib.py](dv/uvm/core_ibex/scripts/scripts_lib.py)
- [dv/uvm/core_ibex/scripts/test_entry.py](dv/uvm/core_ibex/scripts/test_entry.py)
- [dv/uvm/core_ibex/scripts/test_run_result.py](dv/uvm/core_ibex/scripts/test_run_result.py)
- [dv/uvm/core_ibex/vcs.tcl](dv/uvm/core_ibex/vcs.tcl)
- [dv/uvm/core_ibex/yaml/rtl_simulation.yaml](dv/uvm/core_ibex/yaml/rtl_simulation.yaml)
- [util/ibex_config.py](util/ibex_config.py)
- [vendor/google_riscv-dv.lock.hjson](vendor/google_riscv-dv.lock.hjson)
- [vendor/google_riscv-dv/README.md](vendor/google_riscv-dv/README.md)
- [vendor/google_riscv-dv/run.py](vendor/google_riscv-dv/run.py)
- [vendor/google_riscv-dv/scripts/lib.py](vendor/google_riscv-dv/scripts/lib.py)
- [vendor/google_riscv-dv/scripts/spike_log_to_trace_csv.py](vendor/google_riscv-dv/scripts/spike_log_to_trace_csv.py)
- [vendor/google_riscv-dv/scripts/whisper_log_trace_csv.py](vendor/google_riscv-dv/scripts/whisper_log_trace_csv.py)
- [vendor/google_riscv-dv/src/riscv_asm_program_gen.sv](vendor/google_riscv-dv/src/riscv_asm_program_gen.sv)
- [vendor/google_riscv-dv/src/riscv_directed_instr_lib.sv](vendor/google_riscv-dv/src/riscv_directed_instr_lib.sv)
- [vendor/google_riscv-dv/src/riscv_instr_gen_config.sv](vendor/google_riscv-dv/src/riscv_instr_gen_config.sv)
- [vendor/google_riscv-dv/src/riscv_instr_pkg.sv](vendor/google_riscv-dv/src/riscv_instr_pkg.sv)
- [vendor/google_riscv-dv/src/riscv_instr_sequence.sv](vendor/google_riscv-dv/src/riscv_instr_sequence.sv)
- [vendor/google_riscv-dv/src/riscv_instr_stream.sv](vendor/google_riscv-dv/src/riscv_instr_stream.sv)
- [vendor/google_riscv-dv/src/riscv_load_store_instr_lib.sv](vendor/google_riscv-dv/src/riscv_load_store_instr_lib.sv)
- [vendor/google_riscv-dv/src/riscv_pmp_cfg.sv](vendor/google_riscv-dv/src/riscv_pmp_cfg.sv)
- [vendor/google_riscv-dv/test/riscv_instr_base_test.sv](vendor/google_riscv-dv/test/riscv_instr_base_test.sv)
- [vendor/google_riscv-dv/yaml/iss.yaml](vendor/google_riscv-dv/yaml/iss.yaml)
- [vendor/google_riscv-dv/yaml/simulator.yaml](vendor/google_riscv-dv/yaml/simulator.yaml)

</details>



This document details the integration of the RISC-V DV (Design Verification) random instruction generator with the Ibex RISC-V core verification environment. RISC-V DV is a SystemVerilog/UVM-based open-source instruction generator framework that helps verify RISC-V processor implementations through random instruction sequence generation.

The Ibex integration leverages simulation orchestration scripts and custom extensions to bridge the gap between the general-purpose RISC-V DV framework and Ibex-specific RTL requirements.

## Architecture and Orchestration

The verification flow is orchestrated by a set of Python scripts and a top-level `Makefile` that manage metadata, compilation, and execution. The process begins with metadata creation, followed by the generation of random assembly programs, compilation into ELF binaries, and finally, RTL simulation with co-simulation against an ISS (Instruction Set Simulator).

### Orchestration Flow Diagram

The following diagram bridges the "Natural Language Space" of the verification flow to the "Code Entity Space" by showing the specific scripts and classes involved.

```mermaid
flowchart TD
    subgraph "Orchestration & Metadata"
        Makefile["Makefile"]
        MetadataPy["scripts/metadata.py"]
        LockedMetadata["RegressionMetadata / LockedMetadata"]
    end
    
    subgraph "Instruction Generation"
        RunInstrGen["scripts/run_instr_gen.py"]
        AsmGen["riscv_asm_program_gen.sv"]
        IbexAsmGen["ibex_asm_program_gen.sv"]
        GenConfig["riscv_instr_gen_config.sv"]
    end
    
    subgraph "Compilation & Simulation"
        CompileTB["scripts/compile_tb.py"]
        RunRTL["scripts/run_rtl.py"]
        SimYAML["yaml/rtl_simulation.yaml"]
        RVInterface["scripts/riscvdv_interface.py"]
    end

    Makefile -->|"invokes"| MetadataPy
    MetadataPy -->|"creates"| LockedMetadata
    LockedMetadata -->|"consumed by"| RunInstrGen
    RunInstrGen -->|"configures"| GenConfig
    IbexAsmGen --"extends"--> AsmGen
    LockedMetadata -->|"consumed by"| CompileTB
    CompileTB -->|"uses"| RVInterface
    RVInterface -->|"reads"| SimYAML
    LockedMetadata -->|"consumed by"| RunRTL
    RunRTL -->|"executes"| SimYAML
```

Sources:
- [dv/uvm/core_ibex/Makefile:69-80]()
- [dv/uvm/core_ibex/scripts/metadata.py:1-50]()
- [dv/uvm/core_ibex/scripts/run_rtl.py:24-32]()
- [dv/uvm/core_ibex/scripts/compile_tb.py:71-85]()
- [vendor/google_riscv-dv/src/riscv_asm_program_gen.sv:26-53]()

## Test Configuration and testlist.yaml

Tests are defined in `testlist.yaml`, which specifies test configurations, generator options, and RTL test classes. The Ibex environment uses two primary testlists:
1. **RISC-V DV Testlist**: Located at `riscv_dv_extension/testlist.yaml` [dv/uvm/core_ibex/Makefile:39]().
2. **Directed Testlist**: Located at `directed_tests/directed_testlist.yaml` [dv/uvm/core_ibex/Makefile:40]().

The simulation orchestration scripts use `riscvdv_interface.py` to parse these YAML files and substitute parameters like `<seed>`, `<binary>`, and `<rtl_test>` into tool-specific commands defined in `yaml/rtl_simulation.yaml` [dv/uvm/core_ibex/scripts/run_rtl.py:81-89]().

### Command Substitution Logic

The `scripts_lib.py` file provides utility functions like `subst_opt` and `subst_dict` to perform string replacements in the simulator command templates [dv/uvm/core_ibex/scripts/scripts_lib.py:123-147]().

| Variable | Source | Description |
|:---|:---|:---|
| `<seed>` | `RegressionMetadata` | Random seed for simulation [dv/uvm/core_ibex/Makefile:27]() |
| `<binary>` | `TestRunResult` | Path to the compiled ELF/VMEM [dv/uvm/core_ibex/scripts/run_rtl.py:65]() |
| `<rtl_test>` | `testlist.yaml` | The UVM test name (e.g., `core_ibex_base_test`) [dv/uvm/core_ibex/scripts/run_rtl.py:39]() |
| `<sim_opts>` | `ibex_cmd.py` | RTL parameters and runtime plusargs [dv/uvm/core_ibex/scripts/run_rtl.py:73-77]() |

Sources:
- [dv/uvm/core_ibex/scripts/run_rtl.py:60-78]()
- [dv/uvm/core_ibex/scripts/scripts_lib.py:123-147]()
- [dv/uvm/core_ibex/yaml/rtl_simulation.yaml:63-76]()

## Instruction Generation (RISC-V DV)

The core of the random generation is the `riscv_asm_program_gen` class [vendor/google_riscv-dv/src/riscv_asm_program_gen.sv:26](). It orchestrates the creation of various program sections:

1. **Init Section**: Handled by `gen_init_section` [vendor/google_riscv-dv/src/riscv_asm_program_gen.sv:84]().
2. **Main Program**: Generated via `riscv_instr_sequence` [vendor/google_riscv-dv/src/riscv_asm_program_gen.sv:104-115]().
3. **Trap Handlers**: Includes handlers for ECALL, instruction faults, and load/store faults [vendor/google_riscv-dv/src/riscv_asm_program_gen.sv:88-96]().

### Customizing Generation for Ibex

Ibex-specific features (like PMP support or custom CSRs) are configured via `riscv_instr_gen_config` [vendor/google_riscv-dv/src/riscv_instr_gen_config.sv:21](). This class includes knobs for:
- **PMP Configuration**: `riscv_pmp_cfg pmp_cfg` [vendor/google_riscv-dv/src/riscv_instr_gen_config.sv:112]().
- **Privilege Modes**: `init_privileged_mode` [vendor/google_riscv-dv/src/riscv_instr_gen_config.sv:56]().
- **Instruction Constraints**: Disabling specific instructions like `no_ebreak` or `no_wfi` [vendor/google_riscv-dv/src/riscv_instr_gen_config.sv:163-168]().

### PMP Integration

Physical Memory Protection (PMP) is a critical part of Ibex verification. The `riscv_pmp_cfg` class defines the number of regions, granularity, and address modes [vendor/google_riscv-dv/src/riscv_pmp_cfg.sv:17-23](). Constraints ensure that generated PMP regions are legal (e.g., `addr_legal_tor_c`) or specifically test corner cases like overlapping regions [vendor/google_riscv-dv/src/riscv_pmp_cfg.sv:155-167]().

Sources:
- [vendor/google_riscv-dv/src/riscv_asm_program_gen.sv:64-149]()
- [vendor/google_riscv-dv/src/riscv_instr_gen_config.sv:21-170]()
- [vendor/google_riscv-dv/src/riscv_pmp_cfg.sv:17-186]()

## Simulation Execution and Tooling

The integration supports multiple simulators (VCS, Questa, Xcelium, DSim, Riviera) via `yaml/rtl_simulation.yaml`.

### Tool Command Structure

Each tool entry in the YAML defines `compile` and `sim` blocks. For example, the VCS simulation command includes co-simulation DPI paths and UVM verbosity settings:

```yaml
# From yaml/rtl_simulation.yaml
- tool: vcs
  sim:
    cmd:
      - >-
        env SIM_DIR=<test_dir>
          <tb_dir>/vcs_simv
            +ntb_random_seed=<seed>
            +UVM_TESTNAME=<rtl_test>
            +bin=<binary>
            +ibex_tracer_file_base=<rtl_trace>
            -l <rtl_sim_log>
```

### Build System (util/ibex_config.py)

The `util/ibex_config.py` script is used to translate Ibex's named configurations (like `opentitan` or `small`) into tool-specific flags. The `SimOpts` class handles the conversion of config fields into simulator defines [util/ibex_config.py:159-205]().

- **Fusesoc Options**: `FusesocOpts.output` iterates through `known_fields` to generate `--parameter=value` strings [util/ibex_config.py:130-136]().
- **Simulator Options**: `SimOpts.output` generates `-G` or `+define+` flags depending on the simulator's hierarchy separator [util/ibex_config.py:185-205]().

Sources:
- [dv/uvm/core_ibex/yaml/rtl_simulation.yaml:20-86]()
- [util/ibex_config.py:21-42]()
- [util/ibex_config.py:159-205]()

## Key Files and Components Summary

| Code Entity | File Path | Role |
|:---|:---|:---|
| `riscv_asm_program_gen` | `vendor/google_riscv-dv/src/riscv_asm_program_gen.sv` | Base class for assembly program generation. |
| `riscv_instr_gen_config` | `vendor/google_riscv-dv/src/riscv_instr_gen_config.sv` | Configuration class for the random generator. |
| `riscv_pmp_cfg` | `vendor/google_riscv-dv/src/riscv_pmp_cfg.sv` | Defines random PMP regions and constraints. |
| `run_rtl.py` | `dv/uvm/core_ibex/scripts/run_rtl.py` | Orchestrates the RTL simulation phase. |
| `compile_tb.py` | `dv/uvm/core_ibex/scripts/compile_tb.py` | Orchestrates the TB compilation phase, including ISS linking. |
| `rtl_simulation.yaml` | `dv/uvm/core_ibex/yaml/rtl_simulation.yaml` | Template for tool-specific execution commands. |
| `ibex_config.py` | `util/ibex_config.py` | Utility to map Ibex YAML configs to RTL parameters. |

Sources:
- [vendor/google_riscv-dv/src/riscv_asm_program_gen.sv]()
- [dv/uvm/core_ibex/scripts/run_rtl.py]()
- [dv/uvm/core_ibex/scripts/compile_tb.py]()
- [util/ibex_config.py]()

---

# Page: Co-simulation with Spike

# Co-simulation with Spike

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dv/cosim/cosim.h](dv/cosim/cosim.h)
- [dv/cosim/cosim_dpi.cc](dv/cosim/cosim_dpi.cc)
- [dv/cosim/cosim_dpi.h](dv/cosim/cosim_dpi.h)
- [dv/cosim/cosim_dpi.svh](dv/cosim/cosim_dpi.svh)
- [dv/cosim/spike_cosim.cc](dv/cosim/spike_cosim.cc)
- [dv/cosim/spike_cosim.h](dv/cosim/spike_cosim.h)
- [dv/uvm/core_ibex/common/date.c](dv/uvm/core_ibex/common/date.c)
- [dv/uvm/core_ibex/common/date_dpi.svh](dv/uvm/core_ibex/common/date_dpi.svh)
- [dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_cfg.sv](dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_cfg.sv)
- [dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_scoreboard.sv](dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_scoreboard.sv)
- [dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_rvfi_monitor.sv](dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_rvfi_monitor.sv)
- [dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_rvfi_seq_item.sv](dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_rvfi_seq_item.sv)
- [dv/uvm/core_ibex/common/ibex_cosim_agent/spike_cosim_dpi.cc](dv/uvm/core_ibex/common/ibex_cosim_agent/spike_cosim_dpi.cc)
- [dv/uvm/core_ibex/common/ibex_cosim_agent/spike_cosim_dpi.svh](dv/uvm/core_ibex/common/ibex_cosim_agent/spike_cosim_dpi.svh)
- [dv/uvm/core_ibex/env/core_ibex_rvfi_if.sv](dv/uvm/core_ibex/env/core_ibex_rvfi_if.sv)
- [dv/uvm/core_ibex/riscv_dv_extension/ibex_log_to_trace_csv.py](dv/uvm/core_ibex/riscv_dv_extension/ibex_log_to_trace_csv.py)
- [dv/verilator/simple_system_cosim/ibex_simple_system_cosim_checker.sv](dv/verilator/simple_system_cosim/ibex_simple_system_cosim_checker.sv)
- [dv/verilator/simple_system_cosim/ibex_simple_system_cosim_checker_bind.sv](dv/verilator/simple_system_cosim/ibex_simple_system_cosim_checker_bind.sv)
- [dv/verilator/simple_system_cosim/simple_system_cosim.cc](dv/verilator/simple_system_cosim/simple_system_cosim.cc)

</details>



This page describes the co-simulation methodology used in Ibex verification, which leverages the Spike RISC-V Instruction Set Simulator (ISS) as a reference model. The co-simulation system runs Spike in lockstep with the Ibex RTL implementation, verifying that both execute instructions identically and produce the same results for register writes, memory accesses, and traps.

## Co-simulation Architecture

The co-simulation system consists of several components that span the boundary between the RTL simulation and the Spike reference model:

Title: Co-simulation Data Flow
```mermaid
graph TD
    subgraph "RTL_Simulation_Environment" [RTL Simulation Environment]
        RTL["ibex_top (RTL Core)"]
        RVFI["core_ibex_rvfi_if"]
        Scoreboard["ibex_cosim_scoreboard"]
        DPI["cosim_dpi Interface"]
    end

    subgraph "Co-simulation_Environment" [Co-simulation Environment]
        SpikeCosim["SpikeCosim (C++ Class)"]
        Spike["Spike ISS (processor_t)"]
        Bus["bus_t (Memory Model)"]
    end

    RTL -->|"Retired Instr"| RVFI
    RVFI -->|"ibex_rvfi_seq_item"| Scoreboard
    Scoreboard -->|"riscv_cosim_step()"| DPI
    DPI -->|"step()"| SpikeCosim
    SpikeCosim -->|"processor->step(1)"| Spike
    Spike <-->|"mmio_load/store"| SpikeCosim
    SpikeCosim <-->|"load/store"| Bus
    SpikeCosim --"Error Strings"--> Scoreboard
```

Sources:
- [dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_scoreboard.sv:8-20]()
- [dv/cosim/spike_cosim.h:23-40]()
- [dv/cosim/cosim.h:44-164]()

### Key Components

1.  **Ibex RTL Core**: The RTL implementation being verified.
2.  **RVFI Interface**: The RISC-V Formal Interface (`core_ibex_rvfi_if.sv`) provides information about retired instructions, register writes, and traps.
3.  **Cosim Scoreboard**: The `ibex_cosim_scoreboard` collects RVFI data and drives co-simulation via DPI calls.
4.  **DPI Interface**: Bridges SystemVerilog and C++ environments using functions defined in `cosim_dpi.h`.
5.  **SpikeCosim Class**: Inherits from `simif_t` and `Cosim`, implementing the core co-simulation logic and interfacing with Spike's `processor_t`. [dv/cosim/spike_cosim.h:23-23]()
6.  **Spike ISS**: Reference model for RISC-V instruction execution.

## Interface and Implementation

The co-simulation system defines a generic `Cosim` interface in C++ that allows for different ISS implementations. Currently, Spike is the primary supported model via the `SpikeCosim` class.

### Code Entity Mapping

Title: SystemVerilog to C++ DPI Mapping
```mermaid
classDiagram
    class ibex_cosim_scoreboard {
        +chandle cosim_handle
        +run_cosim_rvfi()
        +run_cosim_dmem()
    }
    class cosim_dpi {
        <<DPI-C>>
        +riscv_cosim_step()
        +riscv_cosim_set_mip()
        +riscv_cosim_notify_dside_access()
    }
    class Cosim {
        <<interface>>
        +step()
        +set_mip()
        +notify_dside_access()
    }
    class SpikeCosim {
        -processor_t processor
        -bus_t bus
        +step()
        +mmio_load()
    }

    ibex_cosim_scoreboard ..> cosim_dpi : calls
    cosim_dpi ..> Cosim : invokes
    Cosim <|-- SpikeCosim : implements
    SpikeCosim --> "1" Spike_processor_t : controls
```

Sources:
- [dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_scoreboard.sv:165-166]()
- [dv/cosim/cosim_dpi.cc:13-22]()
- [dv/cosim/spike_cosim.h:23-36]()

### DPI Interface

The co-simulation system uses DPI (Direct Programming Interface) to connect SystemVerilog and C++:

| DPI Function | C++ Implementation | Description |
|--------------|--------------------|-------------|
| `riscv_cosim_step` | `Cosim::step` | Execute one instruction in Spike and compare results with RTL. [dv/cosim/cosim_dpi.cc:13-22]() |
| `riscv_cosim_set_mip` | `Cosim::set_mip` | Set interrupt pending bits for Spike. [dv/cosim/cosim_dpi.cc:24-29]() |
| `riscv_cosim_notify_dside_access` | `Cosim::notify_dside_access` | Inform co-sim of RTL data memory access for checking. [dv/cosim/cosim_dpi.cc:68-87]() |
| `riscv_cosim_set_iside_error` | `Cosim::set_iside_error` | Signal instruction fetch error to co-sim. [dv/cosim/cosim_dpi.cc:89-93]() |
| `riscv_cosim_set_mcycle` | `Cosim::set_mcycle` | Synchronize the `mcycle` CSR value. [dv/cosim/cosim_dpi.cc:48-53]() |

Sources:
- [dv/cosim/cosim_dpi.svh:13-33]()
- [dv/cosim/cosim_dpi.cc:1-129]()

## Co-simulation Workflow

### Instruction Execution Checking

The core operation centers around the `step()` function. When the RTL retires an instruction, the `ibex_cosim_scoreboard` receives an `ibex_rvfi_seq_item` and calls `riscv_cosim_step`.

1.  **State Sync**: Before stepping, the scoreboard synchronizes external signals like NMI, IRQs (via `set_mip`), and debug requests. [dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_scoreboard.sv:149-153]()
2.  **Spike Step**: `SpikeCosim::step` calls `processor->step(1)`. [dv/cosim/spike_cosim.cc:172-173]()
3.  **Comparison**: Spike's internal state (PC, register writes) is compared against the values provided from RVFI. [dv/cosim/spike_cosim.cc:180-317]()
4.  **Trap Verification**: If the RTL indicates a trap (`rvfi_instr.trap`), the co-simulator verifies that Spike also entered a trap state. [dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_scoreboard.sv:165-166]()

Sources:
- [dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_scoreboard.sv:116-176]()
- [dv/cosim/spike_cosim.cc:172-317]()

### Memory Access Checking

Memory accesses are verified by intercepting Spike's memory operations.

*   **RTL Notification**: When the RTL performs a D-side access, the scoreboard calls `riscv_cosim_notify_dside_access`, which stores the access info in `pending_dside_accesses`. [dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_scoreboard.sv:184-186]()
*   **Spike Interception**: Spike's memory accesses are routed through `SpikeCosim::mmio_load` and `mmio_store`. [dv/cosim/spike_cosim.cc:84-120]()
*   **Verification**: `check_mem_access` compares the Spike access (address, data, length) against the next item in the `pending_dside_accesses` queue. [dv/cosim/spike_cosim.cc:106-117]()

Sources:
- [dv/cosim/spike_cosim.cc:84-120]()
- [dv/cosim/spike_cosim.h:59-71]()
- [dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_scoreboard.sv:178-188]()

## Implementation Details

### Instruction-side Error Handling

Ibex handles instruction fetch errors asynchronously. The scoreboard tracks these via `imem_port` or `ifetch_port` and maintains an `iside_error_queue`. When an instruction that suffered a fetch error reaches the RVFI stage, the scoreboard notifies Spike using `riscv_cosim_set_iside_error`. [dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_scoreboard.sv:132-145]()

### Misaligned Accesses

Ibex may split a misaligned 32-bit load/store into two 16-bit or 8-bit bus transactions. The `DSideAccessInfo` struct includes flags like `misaligned_first` and `misaligned_second` to allow the co-simulator to correctly reconstruct and verify these split transactions against Spike's internal memory model. [dv/cosim/cosim.h:12-42]()

### Performance Counters

Ibex performance counters (MHPMCOUNTERs) are verified by performing "pseudo-backdoor" writes to Spike's CSRs. The scoreboard extracts counter values from RVFI and updates Spike's state before the instruction step. [dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_scoreboard.sv:156-161]()

## Integration in Different Systems

### UVM Testbench
The `ibex_cosim_scoreboard` is part of the `ibex_cosim_agent`. It is initialized using `spike_cosim_init` with parameters like `isa_string`, `pmp_num_regions`, and `dm_start_addr`. [dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_scoreboard.sv:77-79]()

### Simple System (Verilator)
In the Verilator-based `simple_system_cosim`, the `ibex_simple_system_cosim_checker` module binds to the core and uses DPI to instantiate the co-simulator via `create_cosim`. It monitors the `rvfi_valid` signal to trigger instruction steps. [dv/verilator/simple_system_cosim/ibex_simple_system_cosim_checker.sv:30-76]()

Sources:
- [dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_scoreboard.sv:67-84]()
- [dv/verilator/simple_system_cosim/ibex_simple_system_cosim_checker.sv:5-77]()
- [dv/verilator/simple_system_cosim/simple_system_cosim.cc:13-58]()

---

# Page: Functional Coverage

# Functional Coverage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.svlint.toml](.svlint.toml)
- [doc/01_overview/index.rst](doc/01_overview/index.rst)
- [doc/01_overview/verification_overview.rst](doc/01_overview/verification_overview.rst)
- [doc/03_reference/cosim.rst](doc/03_reference/cosim.rst)
- [doc/03_reference/coverage_plan.rst](doc/03_reference/coverage_plan.rst)
- [doc/03_reference/debug.rst](doc/03_reference/debug.rst)
- [doc/03_reference/verification.rst](doc/03_reference/verification.rst)
- [doc/03_reference/verification_stages.rst](doc/03_reference/verification_stages.rst)
- [doc/04_developer/concierge.rst](doc/04_developer/concierge.rst)
- [dv/cs_registers/lint/verilator_waiver.vlt](dv/cs_registers/lint/verilator_waiver.vlt)
- [dv/riscv_compliance/lint/verilator_waiver.vlt](dv/riscv_compliance/lint/verilator_waiver.vlt)
- [dv/uvm/core_ibex/fcov/core_ibex_csr_categories.svh](dv/uvm/core_ibex/fcov/core_ibex_csr_categories.svh)
- [dv/uvm/core_ibex/fcov/core_ibex_fcov_bind.sv](dv/uvm/core_ibex/fcov/core_ibex_fcov_bind.sv)
- [dv/uvm/core_ibex/fcov/core_ibex_fcov_if.sv](dv/uvm/core_ibex/fcov/core_ibex_fcov_if.sv)
- [dv/uvm/core_ibex/fcov/core_ibex_pmp_fcov_if.sv](dv/uvm/core_ibex/fcov/core_ibex_pmp_fcov_if.sv)
- [dv/uvm/icache/doc/ibex_icache_dv_plan.md](dv/uvm/icache/doc/ibex_icache_dv_plan.md)
- [dv/uvm/icache/doc/tb.svg](dv/uvm/icache/doc/tb.svg)
- [examples/simple_system/lint/verilator_waiver.vlt](examples/simple_system/lint/verilator_waiver.vlt)
- [rtl/ibex_pmp.sv](rtl/ibex_pmp.sv)

</details>



This page describes the functional coverage model for Ibex, detailing the implementation via `core_ibex_fcov_if` and `core_ibex_pmp_fcov_if`, the categorization of instructions and CSRs, and how these align with the overall verification plan.

## Overview

Ibex functional coverage is divided into two primary domains:
*   **Architectural Coverage**: Concerned with RISC-V instruction execution and architectural features (e.g., PMP). This is largely handled by the RISCV-DV log-matching flow [doc/03_reference/coverage_plan.rst:11-16]().
*   **Microarchitectural Coverage**: Probes the Ibex RTL directly to ensure corner cases, stalls, and pipeline interactions are exercised [doc/03_reference/coverage_plan.rst:18-19]().

## Implementation Architecture

The coverage model is implemented using SystemVerilog interfaces bound to the core. This "non-intrusive" approach allows the monitors to access internal RTL signals without modifying the design files.

```mermaid
graph TD
    subgraph "Verification Environment"
        UVM_TB["UVM Testbench"]
        FCOV_BIND["core_ibex_fcov_bind"]
    end

    subgraph "Coverage Interfaces"
        MAIN_IF["core_ibex_fcov_if"]
        PMP_IF["core_ibex_pmp_fcov_if"]
    end

    subgraph "Ibex Core (DUT)"
        CORE["ibex_core"]
        ID_STAGE["ibex_id_stage"]
        CS_REGS["ibex_cs_registers"]
        PMP_MOD["ibex_pmp"]
    end

    FCOV_BIND -- "binds to" --> CORE
    MAIN_IF -- "monitors" --> ID_STAGE
    MAIN_IF -- "monitors" --> CS_REGS
    PMP_IF -- "monitors" --> PMP_MOD
    UVM_TB -- "enables via plusarg" --> MAIN_IF
```
Sources: [dv/uvm/core_ibex/fcov/core_ibex_fcov_bind.sv:5-17](), [dv/uvm/core_ibex/fcov/core_ibex_fcov_if.sv:8-32](), [dv/uvm/core_ibex/fcov/core_ibex_pmp_fcov_if.sv:7-31]().

## Main Coverage Interface (`core_ibex_fcov_if`)

The `core_ibex_fcov_if` interface performs real-time instruction decoding in the ID/EX stage to classify instructions into functional categories for cross-coverage [dv/uvm/core_ibex/fcov/core_ibex_fcov_if.sv:73-157]().

### Instruction Categorization
Instructions are grouped into `instr_category_e` types. This grouping allows the verification to ensure that each *class* of logic (ALU, Mult, Div, Load/Store) interacts correctly with pipeline events like stalls or interrupts [doc/03_reference/coverage_plan.rst:36-76]().

| Category | Mapping Logic (Example) | Source |
| :--- | :--- | :--- |
| `InstrCategoryALU` | `OPCODE_LUI`, `OPCODE_AUIPC`, `OPCODE_OP_IMM` | [dv/uvm/core_ibex/fcov/core_ibex_fcov_if.sv:82-95]() |
| `InstrCategoryMul` | `OPCODE_OP` with `M-extension` funct7 | [dv/uvm/core_ibex/fcov/core_ibex_fcov_if.sv:100]() |
| `InstrCategoryJump` | `OPCODE_JAL`, `OPCODE_JALR` | [dv/uvm/core_ibex/fcov/core_ibex_fcov_if.sv:84-85]() |
| `InstrCategoryIllegal` | `illegal_insn_dec` or `illegal_csr_insn_i` | [dv/uvm/core_ibex/fcov/core_ibex_fcov_if.sv:139-145]() |

### Stall and Hazard Coverage
The microarchitectural model tracks different stall types in the ID stage:
*   **Instr**: Multi-cycle instruction stalls (e.g., Div, Branch) [doc/03_reference/coverage_plan.rst:84-91]().
*   **LdHz**: Load-use hazards where the ID stage depends on a pending load in writeback [doc/03_reference/coverage_plan.rst:92-103]().
*   **Mem**: Memory stalls where the core waits for a prior request to complete for precise exception handling [doc/03_reference/coverage_plan.rst:104-105]().

## PMP Coverage Interface (`core_ibex_pmp_fcov_if`)

PMP coverage focuses on the complex permission matrix introduced by the Smepmp extension and standard PMP [dv/uvm/core_ibex/fcov/core_ibex_pmp_fcov_if.sv:37-73]().

### PMP Permission Matrix
The `pmp_priv_bits_e` enum captures combinations of `L` (Lock), `X` (Execute), `W` (Write), `R` (Read), and the `MML` (Machine Mode Lockdown) bit from `mseccfg` [dv/uvm/core_ibex/fcov/core_ibex_pmp_fcov_if.sv:40-73]().

```mermaid
flowchart TD
    subgraph "PMP Access Check"
        ADDR["pmp_req_addr_i"]
        PRIV["priv_mode_i"]
        TYPE["pmp_req_type_i"]
    end

    subgraph "Coverage Points"
        MATCH["cp_region_match: Which region hit?"]
        PERM["cp_region_priv_bits: L,X,W,R + MML"]
        ERR["cp_pmp_req_err: Was access denied?"]
    end

    subgraph "Cross Coverage"
        X1["Match x Perm x Error"]
        X2["PrivMode x Type x Error"]
    end

    ADDR --> MATCH
    PERM --> X1
    MATCH --> X1
    PRIV --> X2
    TYPE --> X2
    ERR --> X1
    ERR --> X2
```
Sources: [dv/uvm/core_ibex/fcov/core_ibex_pmp_fcov_if.sv:158-178](), [rtl/ibex_pmp.sv:49-57]().

## CSR Coverage Categories

CSR coverage is partitioned to ensure that both standard and custom Ibex registers are exercised across different privilege levels.

*   **Read/Write Access**: Covered by `cp_csr_read_only` and `cp_csr_write` [dv/uvm/core_ibex/fcov/core_ibex_fcov_if.sv:553-559]().
*   **Privilege Violations**: Cross-coverage between CSR addresses and the current `priv_mode_id` ensures that unauthorized accesses correctly trigger illegal instruction exceptions [doc/03_reference/coverage_plan.rst:290-305]().
*   **WARL (Write Any Read Legal)**: Specific bins ensure that writing unsupported values to fields results in a legal state [doc/03_reference/coverage_plan.rst:300-305]().

## Verification Stages and Goals

Functional coverage is used to track progress through the OpenTitan-style verification stages. Ibex (specifically the `opentitan` config) targets **V2S** (Verification Substantially Complete), requiring >90% functional coverage [doc/03_reference/verification.rst:22-26]().

| Stage | Goal | Status |
| :--- | :--- | :--- |
| **V1** | Smoke tests and basic coverage model added | Done [doc/03_reference/verification_stages.rst:47-48]() |
| **V2** | Full coverage plan implemented and mostly hit | Complete [doc/03_reference/verification_stages.rst:68-70]() |
| **V2S** | Regression pass rate >90% and coverage >90% | Achieved [doc/01_overview/verification_overview.rst:17-18]() |

Sources: [doc/03_reference/verification_stages.rst:1-10](), [doc/01_overview/verification_overview.rst:9-23]().

---

# Page: Instruction Cache Verification

# Instruction Cache Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dv/uvm/icache/data/ibex_icache_testplan.hjson](dv/uvm/icache/data/ibex_icache_testplan.hjson)
- [dv/uvm/icache/dv/env/ibex_icache_env.core](dv/uvm/icache/dv/env/ibex_icache_env.core)
- [dv/uvm/icache/dv/env/ibex_icache_env.sv](dv/uvm/icache/dv/env/ibex_icache_env.sv)
- [dv/uvm/icache/dv/env/ibex_icache_env_cfg.sv](dv/uvm/icache/dv/env/ibex_icache_env_cfg.sv)
- [dv/uvm/icache/dv/env/ibex_icache_env_pkg.sv](dv/uvm/icache/dv/env/ibex_icache_env_pkg.sv)
- [dv/uvm/icache/dv/env/ibex_icache_ram_if.sv](dv/uvm/icache/dv/env/ibex_icache_ram_if.sv)
- [dv/uvm/icache/dv/env/ibex_icache_scoreboard.sv](dv/uvm/icache/dv/env/ibex_icache_scoreboard.sv)
- [dv/uvm/icache/dv/env/seq_lib/ibex_icache_back_line_vseq.sv](dv/uvm/icache/dv/env/seq_lib/ibex_icache_back_line_vseq.sv)
- [dv/uvm/icache/dv/env/seq_lib/ibex_icache_base_vseq.sv](dv/uvm/icache/dv/env/seq_lib/ibex_icache_base_vseq.sv)
- [dv/uvm/icache/dv/env/seq_lib/ibex_icache_combo_vseq.sv](dv/uvm/icache/dv/env/seq_lib/ibex_icache_combo_vseq.sv)
- [dv/uvm/icache/dv/env/seq_lib/ibex_icache_ecc_vseq.sv](dv/uvm/icache/dv/env/seq_lib/ibex_icache_ecc_vseq.sv)
- [dv/uvm/icache/dv/env/seq_lib/ibex_icache_many_errors_vseq.sv](dv/uvm/icache/dv/env/seq_lib/ibex_icache_many_errors_vseq.sv)
- [dv/uvm/icache/dv/env/seq_lib/ibex_icache_passthru_vseq.sv](dv/uvm/icache/dv/env/seq_lib/ibex_icache_passthru_vseq.sv)
- [dv/uvm/icache/dv/env/seq_lib/ibex_icache_vseq_list.sv](dv/uvm/icache/dv/env/seq_lib/ibex_icache_vseq_list.sv)
- [dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_agent_cov.sv](dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_agent_cov.sv)
- [dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_bus_item.sv](dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_bus_item.sv)
- [dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_driver.sv](dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_driver.sv)
- [dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_if.sv](dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_if.sv)
- [dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_monitor.sv](dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_monitor.sv)
- [dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_protocol_checker.sv](dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_protocol_checker.sv)
- [dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_req_item.sv](dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_req_item.sv)
- [dv/uvm/icache/dv/ibex_icache_core_agent/seq_lib/ibex_icache_core_back_line_seq.sv](dv/uvm/icache/dv/ibex_icache_core_agent/seq_lib/ibex_icache_core_back_line_seq.sv)
- [dv/uvm/icache/dv/ibex_icache_core_agent/seq_lib/ibex_icache_core_base_seq.sv](dv/uvm/icache/dv/ibex_icache_core_agent/seq_lib/ibex_icache_core_base_seq.sv)
- [dv/uvm/icache/dv/ibex_icache_mem_agent/README.md](dv/uvm/icache/dv/ibex_icache_mem_agent/README.md)
- [dv/uvm/icache/dv/ibex_icache_mem_agent/ibex_icache_mem_agent_cfg.sv](dv/uvm/icache/dv/ibex_icache_mem_agent/ibex_icache_mem_agent_cfg.sv)
- [dv/uvm/icache/dv/ibex_icache_mem_agent/ibex_icache_mem_agent_cov.sv](dv/uvm/icache/dv/ibex_icache_mem_agent/ibex_icache_mem_agent_cov.sv)
- [dv/uvm/icache/dv/ibex_icache_mem_agent/ibex_icache_mem_agent_pkg.sv](dv/uvm/icache/dv/ibex_icache_mem_agent/ibex_icache_mem_agent_pkg.sv)
- [dv/uvm/icache/dv/ibex_icache_mem_agent/ibex_icache_mem_bus_item.sv](dv/uvm/icache/dv/ibex_icache_mem_agent/ibex_icache_mem_bus_item.sv)
- [dv/uvm/icache/dv/ibex_icache_mem_agent/ibex_icache_mem_driver.sv](dv/uvm/icache/dv/ibex_icache_mem_agent/ibex_icache_mem_driver.sv)
- [dv/uvm/icache/dv/ibex_icache_mem_agent/ibex_icache_mem_model.sv](dv/uvm/icache/dv/ibex_icache_mem_agent/ibex_icache_mem_model.sv)
- [dv/uvm/icache/dv/ibex_icache_mem_agent/ibex_icache_mem_monitor.sv](dv/uvm/icache/dv/ibex_icache_mem_agent/ibex_icache_mem_monitor.sv)
- [dv/uvm/icache/dv/ibex_icache_mem_agent/ibex_icache_mem_req_item.sv](dv/uvm/icache/dv/ibex_icache_mem_agent/ibex_icache_mem_req_item.sv)
- [dv/uvm/icache/dv/ibex_icache_mem_agent/ibex_icache_mem_resp_item.sv](dv/uvm/icache/dv/ibex_icache_mem_agent/ibex_icache_mem_resp_item.sv)
- [dv/uvm/icache/dv/ibex_icache_mem_agent/ibex_icache_mem_sequencer.sv](dv/uvm/icache/dv/ibex_icache_mem_agent/ibex_icache_mem_sequencer.sv)
- [dv/uvm/icache/dv/ibex_icache_mem_agent/seq_lib/ibex_icache_mem_resp_seq.sv](dv/uvm/icache/dv/ibex_icache_mem_agent/seq_lib/ibex_icache_mem_resp_seq.sv)
- [dv/uvm/icache/dv/ibex_icache_sim_cfg.hjson](dv/uvm/icache/dv/ibex_icache_sim_cfg.hjson)
- [dv/uvm/icache/dv/tb/tb.sv](dv/uvm/icache/dv/tb/tb.sv)
- [dv/uvm/icache/dv/tests/ibex_icache_test.core](dv/uvm/icache/dv/tests/ibex_icache_test.core)
- [dv/uvm/icache/dv/tests/ibex_icache_test_pkg.sv](dv/uvm/icache/dv/tests/ibex_icache_test_pkg.sv)
- [rtl/ibex_icache.sv](rtl/ibex_icache.sv)

</details>



The Ibex instruction cache (`ibex_icache`) is verified using a standalone UVM testbench. This environment isolates the cache from the rest of the Ibex core to perform rigorous testing of caching logic, fill buffer management, ECC error handling, and memory scrambling.

### Testbench Architecture

The testbench environment consists of two primary agents: the **Core Agent**, which simulates the Ibex fetch stage, and the **Memory Agent**, which simulates the instruction memory or interconnect. A specialized **RAM Interface** is used to monitor and inject errors into the internal cache RAMs.

#### Block Diagram: UVM Environment
The following diagram shows the relationship between the UVM components and the `ibex_icache` RTL.

```mermaid
graph TD
    subgraph "UVM Environment [ibex_icache_env]"
        [ibex_icache_scoreboard] -- "Monitor Core/Mem" --> [Scoreboard]
        [ibex_icache_virtual_sequencer] --> [Core_Sequencer]
        [ibex_icache_virtual_sequencer] --> [Mem_Sequencer]
    end

    subgraph "Agents"
        [Core_Agent]
        [Mem_Agent]
    end

    subgraph "DUT [ibex_icache]"
        [Fill_Buffers]
        [ICache_Logic]
    end

    [Core_Agent] <== "ibex_icache_core_if" ==> [ICache_Logic]
    [Mem_Agent] <== "ibex_icache_mem_if" ==> [ICache_Logic]
    [RAM_If] <== "ECC/Scramble" ==> [ICache_Logic]

    [Scoreboard] -. "Analysis Ports" .-> [Core_Agent]
    [Scoreboard] -. "Analysis Ports" .-> [Mem_Agent]
```
**Sources:** [dv/uvm/icache/dv/env/ibex_icache_env.sv:5-50](), [dv/uvm/icache/dv/tb/tb.sv:50-98]()

### Key Components

#### Core Agent
The Core Agent simulates the Ibex core's instruction fetch interface. It generates branch requests and sequential fetches while toggling the `enable` and `invalidate` signals.
*   **Driver:** The `ibex_icache_core_driver` manages the `req_i`, `branch_i`, and `ready_i` signals [dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_driver.sv:5-187]().
*   **Monitor:** The `ibex_icache_core_monitor` captures fetch transactions, branches, and cache status changes (busy/enable) for the scoreboard [dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_monitor.sv:5-150]().
*   **Sequences:** `ibex_icache_core_base_seq` provides knobs to constrain branch targets and toggle cache settings [dv/uvm/icache/dv/ibex_icache_core_agent/seq_lib/ibex_icache_core_base_seq.sv:5-155]().

#### Memory Agent
The Memory Agent simulates the external instruction memory.
*   **Memory Model:** `ibex_icache_mem_model` maintains a stateful representation of memory data, which can change based on "seeds" to simulate dynamic memory content [dv/uvm/icache/dv/ibex_icache_mem_agent/ibex_icache_mem_model.sv:1-50]().
*   **Response Sequence:** `ibex_icache_mem_resp_seq` handles incoming requests from the cache, providing data and simulating memory errors based on the current seed [dv/uvm/icache/dv/ibex_icache_mem_agent/seq_lib/ibex_icache_mem_resp_seq.sv:7-118]().

#### Scoreboard
The `ibex_icache_scoreboard` performs end-to-end verification. It tracks whether the cache is enabled and predicts the expected instruction data.
*   **Seed Tracking:** It uses a `seed_fifo` to synchronize memory content changes between the driver and the scoreboard [dv/uvm/icache/dv/env/ibex_icache_scoreboard.sv:16-18]().
*   **Performance Tracking:** It measures the "read amplification" (memory reads vs. instruction fetches) to verify that caching is actually reducing bus traffic [dv/uvm/icache/dv/env/ibex_icache_scoreboard.sv:63-107]().

**Sources:** [dv/uvm/icache/dv/env/ibex_icache_scoreboard.sv:5-140](), [dv/uvm/icache/dv/ibex_icache_mem_agent/ibex_icache_mem_monitor.sv:5-86]()

### Data Flow and Verification Logic

The verification logic relies on the concept of "memory seeds." Since the instruction cache is a read-only structure, the testbench changes the underlying memory data by updating a seed. If the cache is working correctly, it should continue to return the *old* data for cached addresses until an invalidation occurs.

#### Sequence-to-Interface Mapping
This diagram maps UVM sequence items to the physical RTL ports of `ibex_icache.sv`.

```mermaid
graph LR
    subgraph "UVM Sequence Space"
        [Core_Req_Item]
        [Mem_Resp_Item]
    end

    subgraph "ibex_icache RTL Ports"
        [req_i]
        [branch_i]
        [addr_i]
        [instr_rdata_i]
        [instr_rvalid_i]
    end

    [Core_Req_Item] -- "trans_type == Branch" --> [branch_i]
    [Core_Req_Item] -- "branch_addr" --> [addr_i]
    [Core_Req_Item] -- "req" --> [req_i]
    [Mem_Resp_Item] -- "rdata" --> [instr_rdata_i]
    [Mem_Resp_Item] -- "is_grant" --> [instr_rvalid_i]
```
**Sources:** [dv/uvm/icache/dv/ibex_icache_core_agent/ibex_icache_core_driver.sv:39-43](), [dv/uvm/icache/dv/ibex_icache_mem_agent/seq_lib/ibex_icache_mem_resp_seq.sv:92-116](), [rtl/ibex_icache.sv:27-47]()

### ECC and Scrambling Verification

The testbench includes specific infrastructure for verifying security and reliability features:
1.  **ECC Error Injection:** The `ibex_icache_ram_if` and `ibex_icache_ecc_vseq` are used to inject bit-flips into the tag or data RAMs [dv/uvm/icache/dv/env/seq_lib/ibex_icache_ecc_vseq.sv:5-30](). The scoreboard verifies that the cache detects the `ecc_error_o` and treats the hit as a miss (refetching from memory) [rtl/ibex_icache.sv:67-68]().
2.  **Scrambling:** The testbench instantiates `prim_ram_1p_scr` for the cache RAMs, simulating the scrambling logic used in production. It verifies that the `ic_scr_key_req_o` signal is asserted upon cache invalidation to request new scrambling keys [dv/uvm/icache/dv/tb/tb.sv:132-190]().

### Test Plan Summary

| Test Name | Description | Sequence Class |
| :--- | :--- | :--- |
| `smoke` | Basic fetch, branch, and enable/disable cycles. | `ibex_icache_base_vseq` |
| `passthru` | Verifies no caching occurs when `icache_enable_i` is low. | `ibex_icache_passthru_vseq` |
| `caching` | Checks hit rates for tight loops to ensure data is cached. | `ibex_icache_caching_vseq` |
| `invalidation` | Stresses the `icache_inval_i` signal during active fetches. | `ibex_icache_invalidation_vseq` |
| `back_line` | Tests filling a cache line starting from the middle/end. | `ibex_icache_back_line_vseq` |
| `ecc` | Injects ECC errors into RAMs and checks recovery. | `ibex_icache_ecc_vseq` |

**Sources:** [dv/uvm/icache/data/ibex_icache_testplan.hjson:7-143](), [dv/uvm/icache/dv/ibex_icache_sim_cfg.hjson:61-113]()

---

# Page: Formal Verification

# Formal Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [check_tool_requirements.core](check_tool_requirements.core)
- [dv/cs_registers/tb/tb_cs_registers.sv](dv/cs_registers/tb/tb_cs_registers.sv)
- [dv/cs_registers/tb_cs_registers.core](dv/cs_registers/tb_cs_registers.core)
- [dv/formal/.gitignore](dv/formal/.gitignore)
- [dv/formal/Makefile](dv/formal/Makefile)
- [dv/formal/README.md](dv/formal/README.md)
- [dv/formal/build_all.ys](dv/formal/build_all.ys)
- [dv/formal/check/encodings.sv](dv/formal/check/encodings.sv)
- [dv/formal/check/peek/alt_lsu.sv](dv/formal/check/peek/alt_lsu.sv)
- [dv/formal/check/peek/compare_helper.sv](dv/formal/check/peek/compare_helper.sv)
- [dv/formal/check/peek/follower.sv](dv/formal/check/peek/follower.sv)
- [dv/formal/check/peek/mem.sv](dv/formal/check/peek/mem.sv)
- [dv/formal/check/protocol/mem.sv](dv/formal/check/protocol/mem.sv)
- [dv/formal/check/spec_instance.sv](dv/formal/check/spec_instance.sv)
- [dv/formal/check/top.sv](dv/formal/check/top.sv)
- [dv/formal/ibex_formal.core](dv/formal/ibex_formal.core)
- [dv/formal/pyproject.toml](dv/formal/pyproject.toml)
- [dv/formal/sail-sources.mk](dv/formal/sail-sources.mk)
- [dv/formal/spec/spec_api.sv](dv/formal/spec/spec_api.sv)
- [dv/formal/spec/stub.sv](dv/formal/spec/stub.sv)
- [dv/formal/thm/btype.proof](dv/formal/thm/btype.proof)
- [dv/formal/thm/ibex.proof](dv/formal/thm/ibex.proof)
- [dv/formal/thm/mem.proof](dv/formal/thm/mem.proof)
- [dv/formal/thm/riscv.proof](dv/formal/thm/riscv.proof)
- [dv/formal/uv.lock](dv/formal/uv.lock)
- [dv/formal/verify.tcl](dv/formal/verify.tcl)
- [dv/verilator/simple_system_cosim/ibex_cosim_setup_check.core](dv/verilator/simple_system_cosim/ibex_cosim_setup_check.core)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [formal/icache/README.md](formal/icache/README.md)
- [formal/icache/formal_tb.sv](formal/icache/formal_tb.sv)
- [formal/icache/formal_tb_frag.svh](formal/icache/formal_tb_frag.svh)
- [formal/icache/ibex_icache_fpv.core](formal/icache/ibex_icache_fpv.core)
- [nix/lowrisc_sail.nix](nix/lowrisc_sail.nix)
- [util/ibex_util_sv2v.core](util/ibex_util_sv2v.core)
- [util/sv2v_in_place.py](util/sv2v_in_place.py)

</details>



Ibex employs formal verification (FV) to ensure the architectural correctness and security of the core. The verification strategy is split into three primary areas: end-to-end trace equivalence against a formal specification (Sail), unit-level verification of the CSR (Control and Status Register) model, and Formal Property Verification (FPV) for the instruction cache.

## 1. End-to-End Trace Equivalence (Sail)

The primary formal effort for Ibex is an end-to-end proof of trace equivalence against the [Sail RISC-V model](https://github.com/riscv/sail-riscv). This approach ensures that for any sequence of instructions, the memory operations and architectural state transitions produced by Ibex match those of the formal RISC-V specification [dv/formal/README.md:94-98]().

### Implementation Architecture

The flow uses a tool called `psgen` to compile properties into SystemVerilog and the Sail compiler to generate a SystemVerilog reference model from the formal specification [dv/formal/Makefile:51-59]().

**Data Flow and Hierarchy:**
1.  **Reference Model:** The Sail RISC-V model is translated to SystemVerilog (`ibexspec.sv`) [dv/formal/Makefile:51-53]().
2.  **Top-Level Wrapper:** The `top` module in `dv/formal/check/top.sv` instantiates both the Ibex core (`ibex_top`) and the Sail specification [dv/formal/check/top.sv:8-14]().
3.  **Peek/Monitor Infrastructure:** Internal signals from Ibex (pipeline stages, LSU, CSRs) are bound to the verification logic using macros [dv/formal/check/top.sv:21-36]().
4.  **Property Generation:** Properties defined in `.proof` files (e.g., `ibex.proof`, `riscv.proof`) are processed by `psgen` into a TCL run script and SV assertions [dv/formal/Makefile:57-59]().

### Code-to-Entity Mapping: End-to-End Proof

The following diagram illustrates how the formal testbench bridges the gap between the RTL implementation and the Sail formal specification.

**Trace Equivalence Infrastructure**
```mermaid
graph TD
    subgraph "Verification Space (dv/formal)"
        TOP["top.sv (Module: top)"]
        PSGEN["psgen-jg.sv (Assertions)"]
        SPEC["ibexspec.sv (Sail Model)"]
    end

    subgraph "Code Entity Space (RTL)"
        IBEX["ibex_top_i (ibex_top.sv)"]
        CR["u_ibex_core (ibex_core.sv)"]
        CSR["cs_registers_i (ibex_cs_registers.sv)"]
        LSU["load_store_unit_i (ibex_load_store_unit.sv)"]
    end

    TOP -- "instantiates" --> IBEX
    TOP -- "compares against" --> SPEC
    TOP -- "includes" --> PSGEN

    PSGEN -- "Peeks into `CR`" --> CR
    PSGEN -- "Peeks into `CSR`" --> CSR
    PSGEN -- "Peeks into `LSU`" --> LSU

    style IBEX stroke-dasharray: 5 5
```
Sources: [dv/formal/check/top.sv:8-36](), [dv/formal/Makefile:51-64]().

### Key Proof Targets
*   **Wrap:** Proves that on each specification invocation, the new inputs are consistent with previous outputs [dv/formal/README.md:105-106]().
*   **Live:** Proves liveness—that the core will always eventually progress to a state where it can be compared against the spec [dv/formal/README.md:107-108]().
*   **Load/Store:** Ensures memory requests made to the bus are correct given the current architectural state [dv/formal/README.md:108-110]().
*   **Top:** A case-split proof asserting that every individual instruction retires correctly according to the ISA [dv/formal/README.md:115-117]().

Sources: [dv/formal/README.md:101-117](), [dv/formal/thm/riscv.proof:138-175]().

---

## 2. CSR Register Model Verification

Ibex uses a dedicated formal-friendly testbench to verify the behavior of the Control and Status Registers (CSRs). This environment uses a C++ reference model linked via DPI to verify register access, side effects, and reset values.

### Implementation
The testbench `tb_cs_registers` instantiates the `ibex_cs_registers` module and drives it using a DPI-based driver [dv/cs_registers/tb/tb_cs_registers.sv:65-86]().

**Key Components:**
*   **`reg_dpi`**: Handles driving and monitoring CSR transactions (`csr_access_i`, `csr_addr_i`, `csr_op_i`) [dv/cs_registers/tb/tb_cs_registers.sv:120-135]().
*   **`env_dpi`**: Manages the overall simulation state and compares RTL outputs (`csr_rdata_o`) against the C++ model [dv/cs_registers/tb/tb_cs_registers.sv:98-108]().
*   **Model**: A C++ implementation of the RISC-V CSR state machine [dv/cs_registers/tb_cs_registers.core:27-30]().

**CSR Verification Data Flow**
```mermaid
graph LR
    subgraph "C++ Space (DPI)"
        MODEL["register_model.cc"]
        DRV_CPP["register_driver.cc"]
    end

    subgraph "SV Space"
        TB["tb_cs_registers.sv"]
        DPI_IF["reg_dpi.sv"]
        DUT["ibex_cs_registers.sv"]
    end

    DRV_CPP -- "Calculates Next State" --> MODEL
    DRV_CPP -- "DPI Call" --> DPI_IF
    DPI_IF -- "Drive Signals" --> TB
    TB -- "csr_wdata_i / csr_op_i" --> DUT
    DUT -- "csr_rdata_o" --> TB
    TB -- "Monitor Call" --> DPI_IF
    DPI_IF -- "Validate" --> MODEL
```
Sources: [dv/cs_registers/tb/tb_cs_registers.sv:120-149](), [dv/cs_registers/tb_cs_registers.core:15-31]().

---

## 3. Instruction Cache FPV

The instruction cache (`ibex_icache`) is verified using Formal Property Verification (FPV) assertions bound directly into the DUT. This targets the complex state machines governing prefetching, cache hits/misses, and ECC error handling.

### Implementation Details
The formal testbench `formal_tb` is bound into the `ibex_icache` module [formal/icache/formal_tb.sv:5](). It includes:
*   **Protocol Assumptions:** Constraints on the instruction bus (e.g., `instr_gnt_i` vs `instr_rvalid_i` ordering) [formal/icache/formal_tb.sv:146-166]().
*   **State Machine Invariants:** Assertions ensuring that the Fill Buffers (`fill_busy_q`) and prefetch logic (`prefetch_addr_q`) behave correctly under all valid bus responses [formal/icache/formal_tb.sv:55-70]().
*   **ECC Verification:** If `ICacheECC` is enabled, formal properties verify that single-bit errors are corrected and double-bit errors trigger `err_o` [formal/icache/formal_tb.sv:23-42]().

### Verification Environment Configuration
The FPV environment is configured via the `ibex_icache_fpv.core` file, which sets parameters like `PMPEnable` and `ICacheECC` to explore different architectural configurations during formal analysis [formal/icache/ibex_icache_fpv.core]().

Sources: [formal/icache/formal_tb.sv:1-81](), [dv/formal/verify.tcl:29-33]().

---

## 4. Tooling and Execution

The Ibex formal flow supports both commercial (JasperGold) and open-source (Yosys + rIC3) tools.

| Toolflow | Entry Point | Script / Config |
| :--- | :--- | :--- |
| **JasperGold** | `make jg` | `dv/formal/verify.tcl` |
| **Yosys/rIC3** | `make build/all.aig` | `dv/formal/build_all.ys` |
| **CSR Unit** | `make run-csr-test` | `dv/cs_registers/tb_cs_registers.core` |

The JasperGold flow uses a task-based approach, splitting the massive end-to-end proof into manageable "Steps" (Step 0 to Step 22) to aid convergence [dv/formal/verify.tcl:77-121]().

Sources: [dv/formal/Makefile:81-88](), [dv/formal/README.md:19-38](), [Makefile:82-84]().

---

# Page: Example Systems

# Example Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/simple_system/README.md](examples/simple_system/README.md)
- [examples/sw/benchmarks/README.md](examples/sw/benchmarks/README.md)
- [examples/sw/benchmarks/coremark/Makefile](examples/sw/benchmarks/coremark/Makefile)
- [examples/sw/benchmarks/coremark/ibex/core_portme.c](examples/sw/benchmarks/coremark/ibex/core_portme.c)
- [examples/sw/benchmarks/coremark/ibex/core_portme.h](examples/sw/benchmarks/coremark/ibex/core_portme.h)
- [examples/sw/benchmarks/coremark/ibex/core_portme.mak](examples/sw/benchmarks/coremark/ibex/core_portme.mak)
- [examples/sw/benchmarks/coremark/ibex/ee_printf.c](examples/sw/benchmarks/coremark/ibex/ee_printf.c)
- [examples/sw/simple_system/common/common.mk](examples/sw/simple_system/common/common.mk)
- [examples/sw/simple_system/common/crt0.S](examples/sw/simple_system/common/crt0.S)
- [examples/sw/simple_system/common/link.ld](examples/sw/simple_system/common/link.ld)
- [examples/sw/simple_system/common/simple_system_common.c](examples/sw/simple_system/common/simple_system_common.c)
- [examples/sw/simple_system/common/simple_system_common.h](examples/sw/simple_system/common/simple_system_common.h)
- [examples/sw/simple_system/common/simple_system_regs.h](examples/sw/simple_system/common/simple_system_regs.h)
- [examples/sw/simple_system/hello_test/hello_test.c](examples/sw/simple_system/hello_test/hello_test.c)
- [shared/rtl/sim/simulator_ctrl.sv](shared/rtl/sim/simulator_ctrl.sv)
- [vendor/patches/eembc_coremark/0001-no-minimum-run-time.patch](vendor/patches/eembc_coremark/0001-no-minimum-run-time.patch)

</details>



This page provides an overview of the example systems included in the Ibex repository. These systems demonstrate how to integrate the Ibex RISC-V core with memories and peripherals, serving as reference designs for simulation and FPGA deployment.

## Simple System

The Simple System is a minimalist Ibex-based environment intended for standalone simulation. It allows users to run binaries (ELF or VMEM) and observe core behavior through logs and performance counters.

### System Architecture

The `ibex_simple_system` encapsulates the core and basic infrastructure required for execution:

```mermaid
flowchart TB
    subgraph "ibex_simple_system.sv"
        Core["ibex_top_tracing<br>(u_top_tracing)"]
        RAM["ram_2p<br>(u_ram)"]
        SimCtrl["simulator_ctrl<br>(u_simulator_ctrl)"]
        Timer["timer<br>(u_timer)"]
        Bus["bus_interconnect<br>(u_bus)"]
    end
    
    Core -- "instr_req" --> RAM
    Core -- "data_req" --> Bus
    Bus --> RAM
    Bus --> SimCtrl
    Bus --> Timer
    Timer -- "timer_irq" --> Core
    
    classDef codeEntity font-family:monospace, font-size:12px;
    class Core,RAM,SimCtrl,Timer,Bus codeEntity;
```

The system components include:
1.  **Ibex Core**: The processor instance, typically `ibex_top_tracing` to enable instruction logging [examples/simple_system/README.md:116-117]().
2.  **Memory**: A 1MB dual-port RAM [examples/simple_system/README.md:160]().
3.  **Simulator Control**: A peripheral used to output ASCII characters to `ibex_simple_system.log` and signal simulation termination [shared/rtl/sim/simulator_ctrl.sv:9-14]().
4.  **Timer**: A RISC-V compliant machine timer for generating interrupts [examples/simple_system/README.md:9]().

Sources: [examples/simple_system/README.md:1-10](), [shared/rtl/sim/simulator_ctrl.sv:5-20]()

### Memory Map and Software

The system uses a fixed memory map defined in both the RTL and the software header `simple_system_regs.h`.

| Entity | Address | Description |
| :--- | :--- | :--- |
| `SIM_CTRL_OUT` | `0x20000` | Write ASCII characters to simulation log [examples/sw/simple_system/common/simple_system_regs.h:9]() |
| `SIM_CTRL_CTRL` | `0x20008` | Write `1` to halt the simulation [examples/sw/simple_system/common/simple_system_regs.h:10]() |
| `TIMER_MTIME` | `0x30000` | RISC-V `mtime` register [examples/sw/simple_system/common/simple_system_regs.h:13]() |
| `RAM` | `0x100000` | 1MB Instruction/Data memory [examples/sw/simple_system/common/link.ld:13]() |

For details on simulation setup, memory mapping, and the CoreMark benchmark, see [Simple System](#5.1).

Sources: [examples/sw/simple_system/common/simple_system_regs.h:8-17](), [examples/sw/simple_system/common/link.ld:13-32]()

## FPGA Examples

Ibex provides ready-to-use examples for FPGA development boards, specifically targeting the Digilent Arty A7 series (A7-35 and A7-100). These examples bridge the gap between RTL simulation and physical hardware.

### Hardware-Software Mapping

The FPGA targets use a specific top-level RTL and constraint files to map Ibex signals to physical board pins (e.g., LEDs, Switches, and UART).

```mermaid
flowchart LR
    subgraph "Code Space"
        Top["top_artya7.sv"]
        CLK["clkgen_xilinx.sv"]
        SW["led_demo.c"]
    end

    subgraph "Physical Space"
        FPGA["Xilinx Artix-7"]
        LED["Board LEDs"]
        OSC["100MHz Oscillator"]
    end

    Top -- "instantiates" --> CLK
    CLK -- "drives" --> FPGA
    OSC -- "input to" --> CLK
    SW -- "writes to GPIO" --> Top
    Top -- "PMOD/Header" --> LED

    classDef codeEntity font-family:monospace, font-size:12px;
    class Top,CLK,SW codeEntity;
```

The FPGA designs include:
*   **Clock Generation**: Utilizing Xilinx-specific primitives to derive internal clocks from the onboard oscillator.
*   **Pin Constraints**: XDC files defining the mapping of the Ibex SoC signals to the Arty A7 hardware.
*   **Demo Software**: A simple LED flasher application that demonstrates basic GPIO control and timing.

For details on board support, pinouts, and synthesis instructions, see [FPGA Examples](#5.2).

Sources: [examples/sw/simple_system/common/link.ld:9-12](), [examples/simple_system/README.md:1-11]()

## Benchmarking

Ibex includes a port of the **CoreMark** benchmark to evaluate performance. The benchmark is integrated into the Simple System environment using a specialized porting layer.

*   **Timing**: Uses the `mcycle` CSR via `barebones_clock()` [examples/sw/benchmarks/coremark/ibex/core_portme.c:36-42]().
*   **Output**: Results and performance counters are dumped via `ee_printf` which redirects to the `simulator_ctrl` peripheral [examples/sw/benchmarks/coremark/ibex/core_portme.c:87-98]().
*   **Configurations**: Performance can be measured across different core configurations (e.g., `small` vs `maxperf-pmp-bmfull`) to see the impact of features like the instruction cache [examples/sw/benchmarks/README.md:13-26]().

Sources: [examples/sw/benchmarks/README.md:30-40](), [examples/sw/benchmarks/coremark/ibex/core_portme.c:59-83]()

---

# Page: Simple System

# Simple System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dv/cs_registers/tb/tb_cs_registers.cc](dv/cs_registers/tb/tb_cs_registers.cc)
- [dv/riscv_compliance/README.md](dv/riscv_compliance/README.md)
- [dv/riscv_compliance/ibex_riscv_compliance.cc](dv/riscv_compliance/ibex_riscv_compliance.cc)
- [dv/riscv_compliance/rtl/riscv_testutil.sv](dv/riscv_compliance/rtl/riscv_testutil.sv)
- [dv/verilator/pcount/cpp/ibex_pcounts.cc](dv/verilator/pcount/cpp/ibex_pcounts.cc)
- [dv/verilator/pcount/cpp/ibex_pcounts.h](dv/verilator/pcount/cpp/ibex_pcounts.h)
- [dv/verilator/pcount/ibex_pcounts.core](dv/verilator/pcount/ibex_pcounts.core)
- [examples/simple_system/README.md](examples/simple_system/README.md)
- [examples/simple_system/ibex_simple_system.cc](examples/simple_system/ibex_simple_system.cc)
- [examples/simple_system/ibex_simple_system.h](examples/simple_system/ibex_simple_system.h)
- [examples/simple_system/ibex_simple_system_core.core](examples/simple_system/ibex_simple_system_core.core)
- [examples/simple_system/ibex_simple_system_main.cc](examples/simple_system/ibex_simple_system_main.cc)
- [examples/sw/benchmarks/README.md](examples/sw/benchmarks/README.md)
- [examples/sw/benchmarks/coremark/Makefile](examples/sw/benchmarks/coremark/Makefile)
- [examples/sw/benchmarks/coremark/ibex/core_portme.c](examples/sw/benchmarks/coremark/ibex/core_portme.c)
- [examples/sw/benchmarks/coremark/ibex/core_portme.h](examples/sw/benchmarks/coremark/ibex/core_portme.h)
- [examples/sw/benchmarks/coremark/ibex/core_portme.mak](examples/sw/benchmarks/coremark/ibex/core_portme.mak)
- [examples/sw/benchmarks/coremark/ibex/ee_printf.c](examples/sw/benchmarks/coremark/ibex/ee_printf.c)
- [examples/sw/simple_system/common/crt0.S](examples/sw/simple_system/common/crt0.S)
- [examples/sw/simple_system/common/link.ld](examples/sw/simple_system/common/link.ld)
- [examples/sw/simple_system/common/simple_system_common.c](examples/sw/simple_system/common/simple_system_common.c)
- [examples/sw/simple_system/common/simple_system_common.h](examples/sw/simple_system/common/simple_system_common.h)
- [examples/sw/simple_system/common/simple_system_regs.h](examples/sw/simple_system/common/simple_system_regs.h)
- [examples/sw/simple_system/hello_test/hello_test.c](examples/sw/simple_system/hello_test/hello_test.c)
- [shared/rtl/bus.sv](shared/rtl/bus.sv)
- [shared/rtl/ram_1p.sv](shared/rtl/ram_1p.sv)
- [shared/rtl/ram_2p.sv](shared/rtl/ram_2p.sv)
- [shared/rtl/sim/simulator_ctrl.sv](shared/rtl/sim/simulator_ctrl.sv)
- [shared/rtl/timer.sv](shared/rtl/timer.sv)
- [vendor/patches/eembc_coremark/0001-no-minimum-run-time.patch](vendor/patches/eembc_coremark/0001-no-minimum-run-time.patch)

</details>



## Overview

The Simple System is a minimal Ibex-based simulation environment designed to run standalone RISC-V binaries. It provides a complete execution platform with an Ibex core, memory, and basic peripherals that can be simulated using Verilator, VCS, or Riviera-PRO [examples/simple_system/README.md:1-10](). It is primarily used for software development, architectural exploration, and running benchmarks like CoreMark [examples/sw/benchmarks/README.md:1-6]().

Sources: [examples/simple_system/README.md:1-10](), [examples/sw/benchmarks/README.md:1-6]()

## System Architecture

The Simple System consists of the following key components:

1.  **Ibex RISC-V Core**: The central processing unit.
2.  **Unified Memory**: A 1MB RAM used for both instructions and data [examples/simple_system/README.md:160-160]().
3.  **Simulator Control**: A peripheral for ASCII output to host logs and simulation termination [shared/rtl/sim/simulator_ctrl.sv:5-20]().
4.  **Timer Peripheral**: Implements RISC-V Machine Timer registers (`mtime`, `mtimecmp`) [shared/rtl/timer.sv:5-6]().
5.  **Simple Bus**: A priority-based arbiter connecting the core to memory and peripherals [shared/rtl/bus.sv:5-16]().

### System Block Diagram

```mermaid
flowchart TD
    subgraph "ibex_simple_system (RTL)"
        ibex["ibex_top (Core)"]
        bus_u["bus.sv (Interconnect)"]
        memory["ram_2p.sv\n(1MB RAM)\n0x100000-0x1FFFFF"]
        simctrl["simulator_ctrl.sv\n(Sim Control)\n0x20000"]
        timer["timer.sv\n(Timer)\n0x30000"]
    end
    
    ibex <--> |"instr/data req"| bus_u
    bus_u <--> memory
    bus_u --> simctrl
    bus_u <--> timer
    timer --> |"timer_intr_o"| ibex
    
    simctrl --> |"$fwrite"| log["ibex_simple_system.log"]
    simctrl --> |"$finish"| v_top["Verilator/VCS Process"]
```

Sources: [examples/simple_system/README.md:5-10](), [shared/rtl/sim/simulator_ctrl.sv:5-20](), [shared/rtl/bus.sv:17-52](), [shared/rtl/ram_2p.sv:15-38]()

### Memory Map

The system uses a simple address decoding scheme defined in the `bus` module [shared/rtl/bus.sv:77-87]().

| Address Range | Description | Code Reference |
| :--- | :--- | :--- |
| **0x20000** | ASCII Out (CHAR_OUT_ADDR) | [shared/rtl/sim/simulator_ctrl.sv:41-41]() |
| **0x20008** | Simulator Halt (SIM_CTRL_ADDR) | [shared/rtl/sim/simulator_ctrl.sv:42-42]() |
| **0x30000** | `mtime` register | [examples/simple_system/README.md:156-156]() |
| **0x30008** | `mtimecmp` register | [examples/simple_system/README.md:158-158]() |
| **0x100000** | 1MB RAM Start | [examples/sw/simple_system/common/link.ld:13-13]() |

Execution starts at `0x100080`, while the exception handler base is `0x100000` [examples/simple_system/README.md:160-160]().

Sources: [examples/simple_system/README.md:150-161](), [shared/rtl/sim/simulator_ctrl.sv:41-42](), [examples/sw/simple_system/common/link.ld:13-13]()

## Peripherals

### Simulator Control (`simulator_ctrl`)
This module provides a software-to-simulator interface. Writing to `CHAR_OUT_ADDR` (0x20000) triggers an `$fwrite` to the log file [shared/rtl/sim/simulator_ctrl.sv:69-77](). Writing a 1 to bit 0 of `SIM_CTRL_ADDR` (0x20008) calls `$finish` to terminate the simulation [shared/rtl/sim/simulator_ctrl.sv:78-83]().

### Timer
The timer peripheral implements the standard RISC-V 64-bit machine timer. It consists of `mtime` (the counter) and `mtimecmp` (the threshold). An interrupt is raised when `mtime >= mtimecmp` [shared/rtl/timer.sv:1-154]().

### Memory Implementation
The system typically uses `ram_2p.sv`, a dual-port RAM with 1-cycle latency [shared/rtl/ram_2p.sv:5-11](). It supports an `INSTR_CYCLE_DELAY` parameter to simulate slow non-volatile memory, which is useful for testing the effectiveness of the Ibex Instruction Cache [examples/sw/benchmarks/README.md:21-26]().

Sources: [shared/rtl/sim/simulator_ctrl.sv:5-98](), [shared/rtl/timer.sv:1-154](), [shared/rtl/ram_2p.sv:5-11](), [examples/sw/benchmarks/README.md:21-26]()

## Software Framework

The Simple System includes a C/ASM environment to target the custom memory map.

### Core Entities and Flow

```mermaid
flowchart TB
    subgraph "Software Stack (C/ASM)"
        crt0["crt0.S\n(Reset Handler)"]
        main["hello_test.c\n(User Code)"]
        lib["simple_system_common.c\n(HAL)"]
        ld["link.ld\n(Linker Script)"]
    end

    subgraph "C Functions"
        f_putc["putchar()"]
        f_halt["sim_halt()"]
        f_pcfg["pcount_enable()"]
    end

    crt0 --> |"jump"| main
    main --> f_putc
    main --> f_halt
    f_putc --> |"DEV_WRITE(0x20000)"| lib
    f_halt --> |"DEV_WRITE(0x20008)"| lib
    ld --> |"Defines"| ram_org["ORIGIN = 0x100000"]
```

### Key Software Components
*   **`crt0.S`**: Initializes the stack pointer (`_stack_start`), clears BSS, and jumps to `main` [examples/sw/simple_system/common/crt0.S:7-102]().
*   **`link.ld`**: Defines the `ram` (192KB) and `stack` (32KB) regions [examples/sw/simple_system/common/link.ld:13-14](). It maps the `tohost` symbol to `0x20008` for compatibility with Spike-style termination [examples/sw/simple_system/common/link.ld:32-32]().
*   **`simple_system_common.h`**: Provides macros like `PCOUNT_READ` for CSR access and `icache_enable` for manipulating custom Ibex CSRs (e.g., `0x7c0` for `CPUCTRLSTS`) [examples/sw/simple_system/common/simple_system_common.h:13-113]().

Sources: [examples/sw/simple_system/common/crt0.S:7-102](), [examples/sw/simple_system/common/link.ld:13-32](), [examples/sw/simple_system/common/simple_system_common.h:13-113]()

## Verilator Simulation Infrastructure

The Verilator C++ wrapper (`ibex_simple_system.cc`) manages the simulation lifecycle using `VerilatorSimCtrl` [examples/simple_system/ibex_simple_system.cc:68-79]().

### Performance Counters (PCounts)
At the end of a simulation, the system extracts performance counters via DPI calls (`mhpmcounter_get`) and prints them to the console and `ibex_simple_system_pcount.csv` [examples/simple_system/ibex_simple_system.cc:101-108](). The `ibex_pcount_string` function formats metrics such as "Instructions Retired", "LSU Busy", and "Compressed Instructions" [dv/verilator/pcount/cpp/ibex_pcounts.cc:21-34]().

Sources: [examples/simple_system/ibex_simple_system.cc:101-108](), [dv/verilator/pcount/cpp/ibex_pcounts.cc:21-34]()

## Benchmarking: CoreMark

CoreMark is the primary benchmark supported by the Simple System [examples/sw/benchmarks/README.md:32-34]().

*   **Porting Layer**: The `core_portme.c` file maps CoreMark timing to the Ibex `mcycle` CSR [examples/sw/benchmarks/coremark/ibex/core_portme.c:36-42]().
*   **Configuration**: To get the best results, Ibex should be built with the `maxperf-pmp-bmfull` configuration [examples/sw/benchmarks/README.md:14-18]().
*   **Execution**:
    ```shell
    build/lowrisc_ibex_ibex_simple_system_0/sim-verilator/Vibex_simple_system --meminit=ram,examples/sw/benchmarks/coremark/coremark.elf
    ```
*   **Scoring**: The score is calculated as `CoreMark/MHz = (10^6) * Iterations / Ticks` [examples/sw/benchmarks/README.md:120-122]().

Sources: [examples/sw/benchmarks/README.md:32-122](), [examples/sw/benchmarks/coremark/ibex/core_portme.c:36-42]()

---

# Page: FPGA Examples

# FPGA Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/sw/simple_system/common/common.mk](examples/sw/simple_system/common/common.mk)
- [shared/fpga_xilinx.core](shared/fpga_xilinx.core)
- [shared/rtl/fpga/xilinx/clkgen_xil7series.sv](shared/rtl/fpga/xilinx/clkgen_xil7series.sv)

</details>



The Ibex repository provides example designs for running the Ibex RISC-V core on Xilinx FPGA platforms, specifically targeting the Digilent Arty A7-35 and Arty A7-100 boards. These examples demonstrate how to integrate the core with basic peripherals, manage clocking and resets, and execute software from local memory.

## System Architecture

The FPGA example design follows a hierarchical structure where a top-level wrapper (`top_artya7`) instantiates the `ibex_simple_system`. This system includes the Ibex core, a basic memory-mapped interconnect, and peripherals such as a timer and a simple GPIO controller for driving LEDs.

### Data Flow and Entity Mapping

The following diagram illustrates the relationship between the physical FPGA pins, the Xilinx-specific clocking primitives, and the Ibex core within the `ibex_simple_system`.

**Figure 1: FPGA System Integration Map**

```mermaid
graph TD
    subgraph "Hardware (FPGA Pins)"
        IO_CLK["IO_CLK (100MHz)"]
        IO_RST_N["IO_RST_N (Reset Button)"]
        LED_PINS["LED[3:0]"]
    end

    subgraph "top_artya7.sv"
        CLKGEN["clkgen_xil7series"]
        SYSTEM["ibex_simple_system"]
    end

    subgraph "ibex_simple_system.sv"
        CORE["ibex_top (u_top)"]
        RAM["ram_2p (u_ram)"]
        TIMER["timer (u_timer)"]
        GPIO["gpio (u_gpio)"]
    end

    IO_CLK --> CLKGEN
    IO_RST_N --> CLKGEN
    CLKGEN -- "clk_sys (50MHz)" --> SYSTEM
    CLKGEN -- "rst_sys_n" --> SYSTEM
    
    SYSTEM -- "led_o" --> LED_PINS
    
    CORE -- "Instruction/Data Bus" --> RAM
    CORE -- "Peripheral Bus" --> TIMER
    CORE -- "Peripheral Bus" --> GPIO
```
Sources: [shared/rtl/fpga/xilinx/clkgen_xil7series.sv:5-10](), [shared/fpga_xilinx.core:11-13]()

## Clocking and Reset

Clock generation for Xilinx 7-series FPGAs is handled by the `clkgen_xil7series` module. This module uses standard Xilinx primitives to transform the incoming 100MHz oscillator signal into a stable internal system clock.

### Implementation Details
*   **Input Buffer**: The `IO_CLK` is passed through an `IBUF` primitive [shared/rtl/fpga/xilinx/clkgen_xil7series.sv:19-22]().
*   **PLL Configuration**: A `PLLE2_ADV` primitive is used to generate a 50MHz system clock (`clk_sys`). The PLL is configured with a multiplier of 12 and a divisor of 24 (100MHz * 12 / 24 = 50MHz) [shared/rtl/fpga/xilinx/clkgen_xil7series.sv:24-61]().
*   **Clock Buffering**: The PLL output and feedback signals are routed through `BUFG` primitives to ensure low-skew distribution across the FPGA fabric [shared/rtl/fpga/xilinx/clkgen_xil7series.sv:64-72]().
*   **Reset Logic**: The system reset (`rst_sys_n`) is active low and is only released once the PLL has achieved a stable lock (`locked_pll`) and the external reset button (`IO_RST_N`) is high [shared/rtl/fpga/xilinx/clkgen_xil7series.sv:79-79]().

Sources: [shared/rtl/fpga/xilinx/clkgen_xil7series.sv:1-80]()

## Software Environment

The FPGA examples utilize the same software framework as the `ibex_simple_system` simulation. Software is compiled into an ELF file and then converted into a Verilog Memory (VMEM) format for loading into the FPGA's block RAM.

### Build Flow

The software build process is managed by a central Makefile that defines the toolchain and compilation flags.

**Figure 2: Software Compilation Flow**

```mermaid
graph LR
    C_SRCS["*.c (Application)"] -- "riscv32-unknown-elf-gcc" --> OBJS["*.o"]
    ASM_SRCS["crt0.S (Startup)"] -- "riscv32-unknown-elf-gcc" --> OBJS
    OBJS -- "Linker Script (link.ld)" --> ELF["program.elf"]
    ELF -- "objcopy" --> BIN["program.bin"]
    BIN -- "srec_cat" --> VMEM["program.vmem"]
```

### Key Build Parameters
*   **Architecture**: By default, software is compiled for `rv32imc` (RISC-V 32-bit with Integer, Multiply/Divide, and Compressed extensions) [examples/sw/simple_system/common/common.mk:11-11]().
*   **Compiler Flags**: The flags `-march=rv32imc -mabi=ilp32 -static -mcmodel=medany` are used to ensure compatibility with the Ibex configuration used in the example [examples/sw/simple_system/common/common.mk:30-31]().
*   **Memory Formatting**: The `srec_cat` utility is used to convert the binary into a VMEM file with a 4-byte swap to match the 32-bit bus width of the Ibex memory interface [examples/sw/simple_system/common/common.mk:59-60]().

Sources: [examples/sw/simple_system/common/common.mk:1-76]()

## Hardware-Software Interface

The LED demo software interacts with the hardware through memory-mapped I/O (MMIO). The `ibex_simple_system` maps peripherals into the core's address space, allowing standard C code to control FPGA pins.

| Peripheral | Purpose | Address Range (Typical) |
| :--- | :--- | :--- |
| **RAM** | Instruction and Data storage | `0x0000_0000` |
| **Timer** | System ticks and delays | `0x8000_0000` |
| **GPIO** | LED Control | `0x8000_1000` |

The `crt0.S` file provides the C runtime startup code, including the initialization of the stack pointer and the trap vector table before jumping to the `main()` function of the LED demo [examples/sw/simple_system/common/common.mk:29-29]().

Sources: [examples/sw/simple_system/common/common.mk:28-33]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/ibex-rtl-ci-steps/action.yml](.github/actions/ibex-rtl-ci-steps/action.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr_lint.yml](.github/workflows/pr_lint.yml)
- [CREDITS.md](CREDITS.md)
- [ci/install-build-deps.sh](ci/install-build-deps.sh)
- [ci/run-cosim-test.sh](ci/run-cosim-test.sh)
- [ci/setup-cosim.sh](ci/setup-cosim.sh)
- [ci/vars.env](ci/vars.env)
- [dv/formal/check/peek/abs.sv](dv/formal/check/peek/abs.sv)
- [dv/uvm/core_ibex/scripts/objdump.sh](dv/uvm/core_ibex/scripts/objdump.sh)
- [dv/uvm/core_ibex/scripts/prettify.sh](dv/uvm/core_ibex/scripts/prettify.sh)
- [examples/simple_system/spike-simple-system.sh](examples/simple_system/spike-simple-system.sh)
- [ibex_configs.yaml](ibex_configs.yaml)
- [syn/lec_sv2v.sh](syn/lec_sv2v.sh)
- [syn/python/build_translated_names.py](syn/python/build_translated_names.py)
- [syn/python/get_kge.py](syn/python/get_kge.py)
- [syn/python/translate_timing_csv.py](syn/python/translate_timing_csv.py)
- [syn/syn_setup.example.sh](syn/syn_setup.example.sh)
- [syn/translate_timing_rpts.sh](syn/translate_timing_rpts.sh)

</details>



This document provides high-level information for developers working on or with the Ibex RISC-V core. It covers the build system, continuous integration infrastructure, synthesis flows, and contribution guidelines. Ibex is maintained by lowRISC and was originally developed as "Zero-riscy" at ETH Zürich [CREDITS.md:4-7]().

## Build System

Ibex uses **FuseSoC** as its primary build manager to handle IP dependencies and tool flows. The core's structure and build targets are defined in CAPI2 `.core` files, which specify filesets for RTL, benchmarks, and verification [syn/lec_sv2v.sh:25-26]().

Configuration is managed via `ibex_configs.yaml`, which defines named parameter sets such as `small`, `opentitan`, and `maxperf` [ibex_configs.yaml:19-64](). Developers can use the `ibex_config.py` utility to generate the appropriate FuseSoC parameters for a specific core target.

For details, see [Build System](#6.1).

## CI Infrastructure

The project utilizes **GitHub Actions** and **Azure Pipelines** to ensure code quality through automated checks [.github/workflows/ci.yml:7-9](). The CI pipeline performs several critical tasks:

*   **Linting**: Uses `verible-verilog-lint` for RTL style checks and `clang-format` for C/C++ code [.github/workflows/ci.yml:52-83]().
*   **RTL Simulation**: Runs regressions across multiple configurations (`small`, `opentitan`, `maxperf`, etc.) to catch functional regressions [.github/workflows/ci.yml:107-130]().
*   **Co-simulation**: Validates RTL behavior against the Spike ISA simulator using the `ibex_simple_system_cosim` target [ci/run-cosim-test.sh:26-27]().
*   **Tool Pinning**: Tool versions (Verilator, Spike, Toolchains) are strictly pinned in `ci/vars.env` to ensure reproducible environments [ci/vars.env:8-15]().

For details, see [CI Infrastructure](#6.2).

## Synthesis Flow

Ibex includes an experimental synthesis flow based on **Yosys** and **OpenSTA**. This flow allows developers to track area and timing estimates without requiring proprietary tools.

| Component | Role | Code Entity |
| --- | --- | --- |
| **Logic Synthesis** | RTL to Netlist | `yosys` |
| **Static Timing** | Timing Analysis | `OpenSTA` |
| **Equivalence** | SV to V Conversion | `sv2v` [syn/lec_sv2v.sh:47-50]() |
| **Area Analysis** | Gate Count Estimation | `get_kge.py` [syn/python/get_kge.py:46-61]() |

The flow supports logical equivalence checking (LEC) by converting SystemVerilog to Verilog and comparing them using Cadence Conformal [syn/lec_sv2v.sh:7-12]().

For details, see [Synthesis Flow](#6.3).

## Contributing

Contributions are welcomed and managed through GitHub Pull Requests. All code must adhere to the project's coding styles and pass the mandatory CI checks [.github/workflows/pr_lint.yml:9-21]().

*   **Style**: SystemVerilog follows the lowRISC style guide, enforced by Verible [pr_lint.yml:23-24]().
*   **Vendor Management**: Third-party IP is managed via a `vendor` mechanism to keep external code separate from core Ibex RTL.
*   **Review Process**: Changes require technical review and must maintain the core's verification status.

For details, see [Contributing](#6.4).

## System Entity Map

The following diagram maps high-level development tasks to the scripts and tools found in the repository.

```mermaid
graph TD
    subgraph "Development Tasks"
        Task_Setup["Environment Setup"]
        Task_Build["Core Building"]
        Task_Test["Co-Simulation"]
        Task_Syn["Synthesis/Area"]
    end

    subgraph "Code Entities"
        Script_Deps["ci/install-build-deps.sh"]
        Script_Cosim["ci/run-cosim-test.sh"]
        Script_Spike["examples/simple_system/spike-simple-system.sh"]
        Script_KGE["syn/python/get_kge.py"]
        Yaml_Configs["ibex_configs.yaml"]
    end

    Task_Setup --> Script_Deps
    Task_Build --> Yaml_Configs
    Task_Test --> Script_Cosim
    Task_Test --> Script_Spike
    Task_Syn --> Script_KGE
```
Sources: [ci/install-build-deps.sh:6-18](), [ci/run-cosim-test.sh:1-7](), [examples/simple_system/spike-simple-system.sh:6-9](), [syn/python/get_kge.py:7-8](), [ibex_configs.yaml:5-7]()

## CI Pipeline Logic

The CI environment is orchestrated to run checks in parallel across different Ibex configurations.

```mermaid
graph TD
    subgraph "GitHub Actions Pipeline"
        Trigger["on: push/pull_request"]
        Env["ci/vars.env"]
        Install["ci/install-build-deps.sh"]
        
        subgraph "Job: lint_dv"
            VLint["verible-verilog-lint"]
            CLint["clang-format-diff"]
            CSR["tb_cs_registers"]
        end

        subgraph "Job: ibex-rtl-ci-steps"
            Small["config: small"]
            OT["config: opentitan"]
            Max["config: maxperf"]
        end
    end

    Trigger --> Env
    Env --> Install
    Install --> VLint
    Install --> CLint
    Install --> CSR
    Install --> Small
    Install --> OT
    Install --> Max
```
Sources: [.github/workflows/ci.yml:9-18](), [.github/workflows/ci.yml:38-42](), [.github/workflows/ci.yml:52-90](), [.github/workflows/ci.yml:107-118]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/02_user/system_requirements.rst](doc/02_user/system_requirements.rst)
- [doc/_static/theme_overrides.css](doc/_static/theme_overrides.css)
- [doc/conf.py](doc/conf.py)
- [dv/riscv_compliance/ibex_riscv_compliance.core](dv/riscv_compliance/ibex_riscv_compliance.core)
- [dv/uvm/core_ibex/Makefile](dv/uvm/core_ibex/Makefile)
- [dv/uvm/core_ibex/riscv_dv_extension/ml_testlist.yaml](dv/uvm/core_ibex/riscv_dv_extension/ml_testlist.yaml)
- [dv/uvm/core_ibex/scripts/__init__.py](dv/uvm/core_ibex/scripts/__init__.py)
- [dv/uvm/core_ibex/scripts/directed_test_schema.py](dv/uvm/core_ibex/scripts/directed_test_schema.py)
- [dv/uvm/core_ibex/scripts/ibex_cmd.py](dv/uvm/core_ibex/scripts/ibex_cmd.py)
- [dv/uvm/core_ibex/scripts/scripts_lib.py](dv/uvm/core_ibex/scripts/scripts_lib.py)
- [dv/uvm/core_ibex/vcs.tcl](dv/uvm/core_ibex/vcs.tcl)
- [dv/uvm/core_ibex/yaml/rtl_simulation.yaml](dv/uvm/core_ibex/yaml/rtl_simulation.yaml)
- [dv/verilator/simple_system_cosim/ibex_simple_system_cosim.core](dv/verilator/simple_system_cosim/ibex_simple_system_cosim.core)
- [examples/simple_system/ibex_simple_system.core](examples/simple_system/ibex_simple_system.core)
- [ibex_core.core](ibex_core.core)
- [ibex_top.core](ibex_top.core)
- [ibex_top_tracing.core](ibex_top_tracing.core)
- [python-requirements.txt](python-requirements.txt)
- [util/check_tool_requirements.py](util/check_tool_requirements.py)
- [util/ibex_config.py](util/ibex_config.py)

</details>



This page documents the build system used by the Ibex RISC-V core project. It describes how to build the core, run simulations, execute tests, and manage different configurations using FuseSoC, CAPI2 `.core` files, and specialized Python utilities.

## Overview

The Ibex build system manages the complexity of a highly configurable RISC-V processor. It leverages **FuseSoC** as a package manager and build abstraction layer, while using a suite of Python scripts to orchestrate verification flows and configuration management.

### Build System Components
The following diagram illustrates the relationship between configuration files, build tools, and the resulting simulation/synthesis outputs.

**Figure 1: Build System Entity Map**
```mermaid
graph TD
    subgraph "Configuration Space"
        CFG_YAML["ibex_configs.yaml"]
        CFG_PY["util/ibex_config.py"]
    end
    
    subgraph "Code Entity Space (FuseSoC)"
        CORE_TOP["ibex_top.core"]
        CORE_IBEX["ibex_core.core"]
        CORE_SIMPLE["ibex_simple_system.core"]
    end

    subgraph "Execution Space"
        VERILATOR["Verilator (Sim/Lint)"]
        VCS["VCS (Sim/Cov)"]
        QUESTA["Questa (Sim)"]
    end

    CFG_YAML -->|Parsed by| CFG_PY
    CFG_PY -->|Generates Flags| CORE_TOP
    CORE_TOP -->|Depends on| CORE_IBEX
    CORE_IBEX -->|Defines| TARGETS["Targets: lint, sim, format"]
    
    CORE_TOP -->|Input to| VERILATOR
    CORE_TOP -->|Input to| VCS
    CORE_TOP -->|Input to| QUESTA

    classDef code font-family:monospace;
    class CFG_YAML,CFG_PY,CORE_TOP,CORE_IBEX,CORE_SIMPLE code;
```
Sources: [ibex_core.core:1-40](), [ibex_top.core:1-30](), [util/ibex_config.py:21-42]()

## FuseSoC and CAPI2 Core Files

Ibex uses **FuseSoC** to handle dependency resolution and tool invocation. Each component is defined in a CAPI2-compliant `.core` file.

### Key Core Files
*   `ibex_core.core`: Defines the internal pipeline components, including the ALU, Controller, and Load/Store Unit [ibex_core.core:19-38]().
*   `ibex_top.core`: Defines the top-level wrapper, including register file implementations (FF, Latch, FPGA) and lockstep logic [ibex_top.core:23-27]().
*   `examples/simple_system/ibex_simple_system.core`: Defines a simulation-friendly SoC environment for Verilator [examples/simple_system/ibex_simple_system.core:5-13]().

### Targets and Tools
The core files define multiple `targets` which map to specific tool flows [ibex_core.core:171-206]():
*   `default`: Standard synthesis/simulation setup.
*   `lint`: Uses `verilator` in `lint-only` mode with strict warnings (`-Wall`) [ibex_core.core:180-193]().
*   `format`: Uses `veribleformat` to enforce coding styles [ibex_top.core:183-198]().

Sources: [ibex_core.core:171-206](), [ibex_top.core:160-199](), [examples/simple_system/ibex_simple_system.core:135-198]()

## Configuration Management (`ibex_config.py`)

Ibex is highly parameterized. To manage the explosion of parameter combinations, the project uses `util/ibex_config.py` to map named configurations (from `ibex_configs.yaml`) to tool-specific arguments.

### The `Config` Class
The `Config` class in `util/ibex_config.py` validates configuration fields against a set of `known_fields` [util/ibex_config.py:23-42](). These fields correspond to RTL parameters such as:
*   `RV32M`: Multiplier implementation (e.g., `ibex_pkg::RV32MFast`) [ibex_core.core:69-73]().
*   `RegFile`: Register file type (FF, Latch, FPGA) [ibex_core.core:87-91]().
*   `ICache`: Instruction cache enablement [ibex_core.core:93-97]().

### Utility Functions
*   `fusesoc_opts`: Generates command-line flags for FuseSoC (e.g., `--RV32M=ibex_pkg::RV32MFast`) [util/ibex_config.py:124-136]().
*   `SimOpts`: Provides simulator-specific formatting for parameters, such as `-G` for Verilator or `+define+` for Verilog macros [util/ibex_config.py:159-210]().

Sources: [util/ibex_config.py:21-110](), [util/ibex_config.py:124-136](), [ibex_core.core:49-169]()

## Verification Build Flow

The UVM verification environment uses a complex Makefile and Python-based metadata system to coordinate simulations across different vendors.

### Data Flow in Simulation
The following diagram traces how a test moves from a Makefile goal to an RTL simulation result.

**Figure 2: Simulation Data Flow**
```mermaid
flowchart TD
    subgraph "Invocation"
        MK["dv/uvm/core_ibex/Makefile"]
        META_PY["dv/uvm/core_ibex/scripts/metadata.py"]
    end

    subgraph "Tool Configuration"
        RTL_SIM_YAML["dv/uvm/core_ibex/yaml/rtl_simulation.yaml"]
    end

    subgraph "Simulation Execution"
        VCS_CMD["vcs -full64 -ntb_opts uvm-1.2 ..."]
        QUESTA_CMD["vlog -mfcu -sv ..."]
    end

    MK -->|Calls| META_PY
    META_PY -->|Generates| METADATA_DIR["out/metadata/"]
    RTL_SIM_YAML -->|Defines| VCS_CMD
    RTL_SIM_YAML -->|Defines| QUESTA_CMD
    METADATA_DIR -->|Provides Seeds/Tests| VCS_CMD
    METADATA_DIR -->|Provides Seeds/Tests| QUESTA_CMD
```
Sources: [dv/uvm/core_ibex/Makefile:69-80](), [dv/uvm/core_ibex/yaml/rtl_simulation.yaml:20-62]()

### Makefile and Metadata
The top-level Makefile [dv/uvm/core_ibex/Makefile:1-80]() initializes the regression environment. It calls `metadata.py` to create a `METADATA-DIR` [dv/uvm/core_ibex/Makefile:71-79](), which stores the configuration for:
*   `SEED`: Random seed for instruction generation [dv/uvm/core_ibex/Makefile:27]().
*   `SIMULATOR`: Target tool (xlm, vcs, questa, dsim) [dv/uvm/core_ibex/Makefile:34]().
*   `IBEX_CONFIG`: The named configuration from `ibex_configs.yaml` [dv/uvm/core_ibex/Makefile:50]().

### RTL Simulation YAML
The file `dv/uvm/core_ibex/yaml/rtl_simulation.yaml` serves as a tool-agnostic database for compilation and simulation commands. It contains:
*   **VCS Configuration**: Includes `-ntb_opts uvm-1.2`, `-timescale=1ns/10ps`, and coverage options [dv/uvm/core_ibex/yaml/rtl_simulation.yaml:20-52]().
*   **Questa Configuration**: Includes `vmap` commands for UVM libraries and `vsim` execution flags [dv/uvm/core_ibex/yaml/rtl_simulation.yaml:90-128]().
*   **Co-simulation Flags**: Defines `-f ibex_dv_cosim_dpi.f` to link the Spike ISS during RTL runtime [dv/uvm/core_ibex/yaml/rtl_simulation.yaml:56-62]().

Sources: [dv/uvm/core_ibex/Makefile:14-53](), [dv/uvm/core_ibex/yaml/rtl_simulation.yaml:15-130]()

## Building and Running Tests

### Simple System (Verilator)
The `ibex_simple_system` is the primary target for quick software execution. It is built using the `sim` target:
```bash
fusesoc --cores-root . run --target=sim --tool=verilator lowrisc:ibex:ibex_simple_system
```
The build process involves compiling the C++ wrapper `ibex_simple_system_main.cc` and linking against `libelf` [examples/simple_system/ibex_simple_system.core:12-13](), [examples/simple_system/ibex_simple_system.core:192-193]().

### RISC-V Compliance
Compliance tests use a specialized core file `ibex_riscv_compliance.core` [dv/riscv_compliance/ibex_riscv_compliance.core:5](). This target includes `riscv_testutil.sv` to handle signature dumping required by the compliance framework [dv/riscv_compliance/ibex_riscv_compliance.core:13-14]().

### Tool Requirements
The build system includes a check utility `util/check_tool_requirements.py` that verifies the versions of installed tools (Verilator, RISC-V Toolchain, etc.) against a minimum required version defined in the project [util/check_tool_requirements.py:151-199](). This is integrated into the core files as a dependency [ibex_core.core:45-47]().

Sources: [examples/simple_system/ibex_simple_system.core:174-198](), [dv/riscv_compliance/ibex_riscv_compliance.core:134-174](), [util/check_tool_requirements.py:151-199]()

---

# Page: CI Infrastructure

# CI Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/ibex-rtl-ci-steps/action.yml](.github/actions/ibex-rtl-ci-steps/action.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr_lint.yml](.github/workflows/pr_lint.yml)
- [CREDITS.md](CREDITS.md)
- [ci/install-build-deps.sh](ci/install-build-deps.sh)
- [ci/run-cosim-test.sh](ci/run-cosim-test.sh)
- [ci/setup-cosim.sh](ci/setup-cosim.sh)
- [ci/vars.env](ci/vars.env)
- [dv/formal/check/peek/abs.sv](dv/formal/check/peek/abs.sv)
- [dv/uvm/core_ibex/scripts/objdump.sh](dv/uvm/core_ibex/scripts/objdump.sh)
- [dv/uvm/core_ibex/scripts/prettify.sh](dv/uvm/core_ibex/scripts/prettify.sh)
- [examples/simple_system/spike-simple-system.sh](examples/simple_system/spike-simple-system.sh)
- [ibex_configs.yaml](ibex_configs.yaml)
- [syn/lec_sv2v.sh](syn/lec_sv2v.sh)
- [syn/python/build_translated_names.py](syn/python/build_translated_names.py)
- [syn/python/get_kge.py](syn/python/get_kge.py)
- [syn/python/translate_timing_csv.py](syn/python/translate_timing_csv.py)
- [syn/syn_setup.example.sh](syn/syn_setup.example.sh)
- [syn/translate_timing_rpts.sh](syn/translate_timing_rpts.sh)

</details>



This page documents the Continuous Integration (CI) infrastructure for the Ibex RISC-V core. It describes the CI setup, tools, configuration, and workflows that ensure code quality and functional correctness of the codebase.

## Overview

The Ibex project uses a comprehensive CI infrastructure primarily based on GitHub Actions to automatically validate all code changes. The CI system performs various checks including code linting, RTL verification, and co-simulation testing across multiple Ibex configurations defined in `ibex_configs.yaml`. This ensures that changes to the codebase maintain quality standards and do not introduce regressions.

### CI Data Flow and Orchestration

The following diagram illustrates how a code change triggers the CI pipeline and how various tools are orchestrated.

**CI Orchestration Flow**
```mermaid
flowchart TD
    subgraph "Triggers [.github/workflows/ci.yml]"
        PR["pull_request"]
        Push["push (tags)"]
        Merge["merge_group"]
    end

    subgraph "Environment Setup"
        Vars["Load ci/vars.env"]
        Deps["ci/install-build-deps.sh"]
    end

    subgraph "Static Analysis & Style"
        Verible["Verible Format/Lint"]
        Clang["clang-format-diff"]
    end

    subgraph "Dynamic Verification"
        CSR["tb_cs_registers (Verilator)"]
        CoSim["Co-simulation (Spike)"]
        Compliance["RISC-V Compliance"]
    end

    PR --> Vars
    Push --> Vars
    Merge --> Vars
    
    Vars --> Deps
    Deps --> Verible
    Deps --> Clang
    Deps --> CSR
    Deps --> CoSim
    Deps --> Compliance

    CoSim --> Results["CI Pass/Fail"]
    Compliance --> Results
    Verible --> Results
```
Sources: [.github/workflows/ci.yml:9-23](), [.github/workflows/ci.yml:35-43]()

## CI Workflow Structure

The CI infrastructure consists of multiple workflows that run specific tests and checks against the codebase.

### Main CI Workflow (`ci.yml`)
The main workflow runs comprehensive tests on pull requests, merge queue requests, and tag pushes. To optimize performance and avoid copying large intermediate build artifacts (like the RISC-V toolchain or Verilator builds), most tests currently run as part of a single large job `lint_dv` on `ubuntu-22.04` [.github/workflows/ci.yml:25-29]().

### Pull Request Linting (`pr_lint.yml`)
A dedicated workflow `pr-lint` uses the `chipsalliance/verible-linter-action` to provide inline feedback on PRs. It uses the lowRISC style guide rules located at `vendor/lowrisc_ip/lint/tools/veriblelint/lowrisc-styleguide.rules.verible_lint` [.github/workflows/pr_lint.yml:21-38]().

## Tooling and Version Pinning

To ensure reproducible results, tool versions are pinned in `ci/vars.env`. The script `ci/install-build-deps.sh` uses these variables to fetch and install the correct binaries.

| Tool / Dependency | Environment Variable | Source / Version |
|:---|:---|:---|
| **Verilator** | `VERILATOR_VERSION` | `v4.210` |
| **Verible** | `VERIBLE_VERSION` | `v0.0-3622-g07b310a3` |
| **Spike (Co-sim)** | `IBEX_COSIM_VERSION` | `6d5b660` |
| **RISC-V Toolchain**| `RISCV_TOOLCHAIN_TAR_VERSION` | `20220210-1` |
| **Compliance Suite**| `RISCV_COMPLIANCE_GIT_VERSION`| `844c6660ef3f0d9b96957991109dfd80cc4938e2` |

Sources: [ci/vars.env:8-13](), [ci/install-build-deps.sh:14-17]()

## Configuration Testing

Ibex supports multiple hardware configurations. The CI pipeline iterates through a subset of configurations defined in `ibex_configs.yaml` using a reusable action `ibex-rtl-ci-steps`.

**Code Entity Mapping: CI Configurations to RTL Parameters**
```mermaid
flowchart LR
    subgraph "CI Action [.github/actions/ibex-rtl-ci-steps]"
        Step["Run RTL CI"]
    end

    subgraph "Config File [ibex_configs.yaml]"
        Small["small: RV32E=0, ICache=0"]
        OT["opentitan: SecureIbex=1, ICache=1"]
        Max["maxperf: RV32M=Fast, WritebackStage=1"]
    end

    subgraph "Verification Tasks"
        Lint["fusesoc --target=lint"]
        Sim["fusesoc --target=sim"]
    end

    Step -- "Input: ibex_config" --> Small
    Step -- "Input: ibex_config" --> OT
    Step -- "Input: ibex_config" --> Max

    Small --> Lint
    OT --> Sim
    Max --> Sim
```
Sources: [ibex_configs.yaml:19-82](), [.github/workflows/ci.yml:107-130]()

### Tested Configurations in CI
The following configurations are explicitly exercised in the CI pipeline:
*   `small`: Minimal 2-stage pipeline [.github/workflows/ci.yml:107-110]().
*   `opentitan`: Matches the OpenTitan project integration (Security features enabled) [.github/workflows/ci.yml:111-114]().
*   `maxperf`: 3-stage pipeline with single-cycle multiplier [.github/workflows/ci.yml:115-118]().
*   `maxperf-pmp-bmbalanced`: Adds PMP and balanced bitmanip extensions [.github/workflows/ci.yml:119-122]().
*   `experimental-branch-predictor`: Tests latest unverified features [.github/workflows/ci.yml:127-130]().

## Verification Components

### 1. Linting (Static Analysis)
*   **Verilator Lint**: Performed on the `ibex_simple_system` target to catch RTL coding errors [.github/workflows/ci.yml:133-141]().
*   **Verible Lint**: Checks SystemVerilog style against `lowrisc-styleguide` [.github/workflows/ci.yml:143-151]().
*   **C/C++ Lint**: Uses `clang-format-diff` to check software changes in PRs (excluding `vendor/` directories) [.github/workflows/ci.yml:70-83]().

### 2. CSR Register Verification
The CI builds and runs a specific testbench for Control and Status Registers (CSRs) using Verilator: `lowrisc:ibex:tb_cs_registers`. This check is independent of the core configuration [.github/workflows/ci.yml:85-89]().

### 3. Co-simulation Regression
Co-simulation compares the Ibex RTL execution against a Golden Model (Spike ISS). The script `ci/run-cosim-test.sh` orchestrates this by:
1.  Running the compiled ELF on the Verilator model `Vibex_simple_system` with co-simulation enabled [.ci/run-cosim-test.sh:27]().
2.  Checking the log file `ibex_simple_system.log` for 'PASS' or 'FAILURE' strings [.ci/run-cosim-test.sh:33-48]().

**Software tests used for Co-simulation:**
*   **CoreMark**: Performance benchmark (run with `SUPPRESS_PCOUNT_DUMP=1`) [.github/workflows/ci.yml:101]().
*   **Security Tests**: `pmp_smoke_test`, `dit_test` (Data-Independent Timing), and `dummy_instr_test` [.github/workflows/ci.yml:102-104]().

### 4. Logical Equivalence Checking (LEC)
While not run on every PR, the infrastructure includes `syn/lec_sv2v.sh` to verify that SystemVerilog-to-Verilog conversion (via `sv2v`) does not alter logic. It uses Cadence Conformal to compare the "gold" SystemVerilog against the "revised" Verilog [.syn/lec_sv2v.sh:7-16]().

## Synthesis CI (Experimental)
The repository contains scripts for an experimental Yosys/OpenSTA flow.
*   `syn/syn_setup.example.sh`: Sets up environment variables like `LR_SYNTH_CELL_LIBRARY_PATH` [.syn/syn_setup.example.sh:21-25]().
*   `syn/python/get_kge.py`: A utility to parse Yosys area reports and convert them to kilo-Gate Equivalents (kGE) based on a reference cell (default: `NAND2_X1`) [.syn/python/get_kge.py:7-71]().

Sources: [syn/lec_sv2v.sh:1-83](), [syn/python/get_kge.py:1-81](), [syn/syn_setup.example.sh:1-25]()

---

# Page: Synthesis Flow

# Synthesis Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [syn/README.md](syn/README.md)
- [syn/python/flow_utils.py](syn/python/flow_utils.py)
- [syn/rtl/latch_map.v](syn/rtl/latch_map.v)
- [syn/rtl/prim_clock_gating.v](syn/rtl/prim_clock_gating.v)
- [syn/syn_yosys.sh](syn/syn_yosys.sh)
- [syn/tcl/lr_synth_flow_var_setup.tcl](syn/tcl/lr_synth_flow_var_setup.tcl)
- [syn/tcl/sta_utils.tcl](syn/tcl/sta_utils.tcl)
- [syn/tcl/yosys_run_synth.tcl](syn/tcl/yosys_run_synth.tcl)

</details>



The Ibex codebase provides an experimental synthesis-only implementation flow using **Yosys** for RTL synthesis and **OpenSTA** for static timing analysis (STA). This flow is intended for rapid area and timing estimation rather than production tape-out, as it does not produce a fully verified physical implementation [syn/README.md:1-8]().

## Flow Architecture and Data Flow

The synthesis flow transforms SystemVerilog source code into a gate-level netlist mapped to a standard cell library. Because Yosys has limited support for SystemVerilog, the flow utilizes `sv2v` as a front-end converter [syn/README.md:21-23]().

### Synthesis Data Flow Diagram
This diagram illustrates the transformation of RTL through various stages of the flow, mapping tool names to their roles in the directory structure.

```mermaid
graph TD
    subgraph "Source Space"
        SV_RTL["RTL (*.sv)"]
        PRIM_SV["Primitives (*.sv)"]
    end

    subgraph "Preprocessing (sv2v)"
        SV2V_BIN["sv2v"]
        V_GEN["syn_out/generated/*.v"]
    end

    subgraph "Synthesis (Yosys)"
        YOSYS_BIN["yosys_run_synth.tcl"]
        PRE_MAP["ibex_top.pre_map.v"]
        NETLIST["ibex_top_netlist.v"]
    end

    subgraph "Timing Analysis (OpenSTA)"
        STA_BIN["sta_run_reports.tcl"]
        STA_NETLIST["ibex_top_netlist.sta.v"]
        SDC["ibex_top.out.sdc"]
    end

    SV_RTL --> SV2V_BIN
    PRIM_SV --> SV2V_BIN
    SV2V_BIN --> V_GEN
    V_GEN --> YOSYS_BIN
    YOSYS_BIN --> PRE_MAP
    YOSYS_BIN --> NETLIST
    NETLIST --> STA_BIN
    STA_NETLIST --> STA_BIN
    SDC --> STA_BIN
```
**Sources:** [syn/syn_yosys.sh:32-110](), [syn/README.md:7-19]()

## Setup and Configuration

The flow is driven by the `syn_yosys.sh` script and configured via environment variables defined in a user-provided `syn_setup.sh` file [syn/syn_yosys.sh:1-29]().

### Requirements
* **Python 3.5+**: For report processing and KGE (Kilo-Gate Equivalent) calculation [syn/README.md:29]().
* **sv2v**: SystemVerilog to Verilog conversion [syn/README.md:30]().
* **Yosys (0.9+)**: Logic synthesis [syn/README.md:31-34]().
* **OpenSTA (2.2+)**: Static timing analysis [syn/README.md:32-34]().
* **Standard Cell Library**: A `.lib` (Liberty) file (e.g., Nangate45) [syn/README.md:35-38]().

### Key Environment Variables
| Variable | Description |
| :--- | :--- |
| `LR_SYNTH_CELL_LIBRARY_PATH` | Absolute path to the `.lib` file [syn/README.md:50-52](). |
| `LR_SYNTH_CELL_LIBRARY_NAME` | Library identifier (currently supports 'nangate') [syn/README.md:53-55](). |
| `LR_SYNTH_OUT_DIR` | Output directory for logs, reports, and netlists [syn/syn_yosys.sh:46-49](). |

**Sources:** [syn/syn_yosys.sh:22-30](), [syn/README.md:40-56]()

## Synthesis Implementation

The synthesis process is orchestrated by `syn/tcl/yosys_run_synth.tcl`. It performs parameterization, hierarchy management, and technology mapping.

### RTL Processing and Primitives
The flow handles Ibex-specific primitives by converting them to generic versions (e.g., `prim_flop` to `prim_generic_flop`) using `sed` during the `sv2v` phase [syn/syn_yosys.sh:61-67](). For synthesis, certain modules like `ibex_tracer` and alternative register file implementations are removed to ensure the correct latch-based or FF-based target is used [syn/syn_yosys.sh:96-102]().

### Parameter Configuration
Yosys `chparam` commands are used to apply Ibex RTL parameters before synthesis [syn/tcl/yosys_run_synth.tcl:19-32]():
* `BranchTargetALU`: Enable/disable dedicated branch ALU.
* `WritebackStage`: Enable/disable the 3rd pipeline stage.
* `RV32B` / `RV32M`: Configure ISA extensions.
* `RegFile`: Select register file implementation.

### SecureIbex Hardening
When `SecureIbex` is enabled, the flow applies `keep_hierarchy` attributes to primitive gates (`prim_generic_and2`, etc.) to prevent Yosys from optimizing away security-critical logic redundancy [syn/tcl/yosys_run_synth.tcl:33-42](). These constraints are removed after optimization but before final flattening [syn/tcl/yosys_run_synth.tcl:63-70]().

**Sources:** [syn/syn_yosys.sh:50-102](), [syn/tcl/yosys_run_synth.tcl:1-75]()

## Timing Analysis and Reports

Timing analysis is performed by OpenSTA using generated SDC constraints. The flow groups paths to provide granular visibility into the design's performance.

### Path Groups
The flow categorizes timing paths into four primary groups using `syn/tcl/sta_utils.tcl` [syn/tcl/sta_utils.tcl:5-30]():
1. **reg2reg**: Internal paths between flip-flops [syn/README.md:101]().
2. **in2reg**: Paths from input ports to flip-flops [syn/README.md:102]().
3. **reg2out**: Paths from flip-flops to output ports [syn/README.md:103]().
4. **in2out**: Purely combinatorial paths from input to output [syn/README.md:104]().

### Code-to-Tool Entity Mapping
This diagram shows how Tcl procedures and Python utilities interact with synthesis outputs to produce reports.

```mermaid
graph LR
    subgraph "TCL Procedures (sta_utils.tcl)"
        PROC_PG["setup_path_groups"]
        PROC_TR["timing_report"]
    end

    subgraph "Python Utilities (flow_utils.py)"
        PY_EXTRACT["extract_path_info"]
        PY_TRANS["translate_path_info"]
    end

    subgraph "Reports (syn_out/reports)"
        AREA_RPT["area.rpt"]
        TIMING_CSV["timing/*.csv.rpt"]
        TIMING_RAW["timing/*.rpt"]
    end

    PROC_PG --> PROC_TR
    PROC_TR --> TIMING_RAW
    PROC_TR --> TIMING_CSV
    TIMING_CSV --> PY_EXTRACT
    PY_EXTRACT --> PY_TRANS
    PY_TRANS --> TIMING_CSV
```
**Sources:** [syn/tcl/sta_utils.tcl:5-50](), [syn/python/flow_utils.py:16-83]()

## Post-Synthesis Inspection

Developers can inspect the results using interactive sessions in Yosys or OpenSTA. The flow provides scripts to load the synthesized netlists with the correct environment [syn/README.md:114-117]().

### Inspection Commands
To load the post-synthesis netlist in Yosys:
```bash
yosys> tcl ./tcl/yosys_post_synth.tcl
```
To analyze timing interactively in OpenSTA:
```bash
sta> source ./tcl/sta_open_design.tcl
```

### Area and Gate Count
The flow calculates the **Kilo-Gate Equivalent (KGE)** by comparing the total area in `area.rpt` against the area of a NAND2 gate from the provided library [syn/syn_yosys.sh:114]().

**Sources:** [syn/README.md:114-144](), [syn/syn_yosys.sh:112-115]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/ibex-rtl-ci-steps/action.yml](.github/actions/ibex-rtl-ci-steps/action.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr_lint.yml](.github/workflows/pr_lint.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CREDITS.md](CREDITS.md)
- [README.md](README.md)
- [doc/01_overview/licensing.rst](doc/01_overview/licensing.rst)
- [doc/01_overview/targets.rst](doc/01_overview/targets.rst)
- [doc/02_user/configuration.rst](doc/02_user/configuration.rst)
- [doc/02_user/examples.rst](doc/02_user/examples.rst)
- [doc/02_user/getting_started.rst](doc/02_user/getting_started.rst)
- [doc/02_user/index.rst](doc/02_user/index.rst)
- [doc/02_user/system_requirements.rst](doc/02_user/system_requirements.rst)
- [doc/03_reference/instruction_decode_execute.rst](doc/03_reference/instruction_decode_execute.rst)
- [doc/_static/theme_overrides.css](doc/_static/theme_overrides.css)
- [doc/conf.py](doc/conf.py)
- [dv/formal/check/peek/abs.sv](dv/formal/check/peek/abs.sv)
- [dv/uvm/core_ibex/riscv_dv_extension/csr_description.yaml](dv/uvm/core_ibex/riscv_dv_extension/csr_description.yaml)
- [dv/uvm/core_ibex/scripts/directed_test_schema.py](dv/uvm/core_ibex/scripts/directed_test_schema.py)
- [python-requirements.txt](python-requirements.txt)
- [util/check_tool_requirements.py](util/check_tool_requirements.py)

</details>



This page provides comprehensive guidelines for contributing to the Ibex project. It covers the development workflow, coding standards, linting requirements, vendor management, and the review process. For information about building the Ibex core, see [Build System](#6.1). For details on the CI setup, see [CI Infrastructure](#6.2).

## Overview of the Contribution Process

Contributing to Ibex follows a standard open-source development workflow, with an emphasis on code quality, verification, and maintainability.

### Contribution Workflow
The following diagram maps the high-level contribution stages to the underlying project infrastructure.

```mermaid
flowchart TD
    subgraph "Natural Language / Intent"
        Idea["Feature/Bug Fix Idea"]
        Discuss["Zulip/GitHub Issue Discussion"]
    end

    subgraph "Code Entity Space"
        Branch["git checkout -b branch"]
        Code["RTL/C/C++ Development"]
        Lint["fusesoc run target=lint"]
        PR["GitHub Pull Request"]
        CI["GitHub Actions / Azure Pipelines"]
    end

    Idea --> Discuss
    Discuss --> Branch
    Branch --> Code
    Code --> Lint
    Lint --> PR
    PR --> CI
    CI -- "Fail" --> Code
    CI -- "Pass" --> Merge["Maintainer Merge"]

    style Code stroke-width:2px
    style Lint stroke-width:2px
    style CI stroke-width:2px
```
Sources: [README.md:73-82](), [README.md:95-104]()

## Coding Standards and Linting

Ibex enforces strict coding styles and automated linting to ensure long-term maintainability across different EDA tools.

### SystemVerilog Guidelines
Contributors must adhere to the [lowRISC Verilog coding style guide](https://github.com/lowRISC/style-guides/blob/master/VerilogCodingStyle.md). Key requirements include:
*   **Tool Compatibility**: RTL must remain compatible with major simulators and synthesis tools [doc/02_user/system_requirements.rst:7-17]().
*   **Linting**: All code must pass `verible-verilog-lint` and `verilator --lint-only` checks [.github/workflows/ci.yml:133-151]().
*   **Formatting**: The project is transitioning to automated formatting using `verible-verilog-format` [.github/workflows/ci.yml:56-68]().

### C/C++ Guidelines
Software contributions (examples, benchmarks, and testbench code) must follow the [OpenTitan C++ coding style](https://opentitan.org/book/doc/contributing/style_guides/c_cpp_coding_style.html) [README.md:87-88]().
*   **Formatting**: Use `clang-format` before committing.
*   **CI Enforcement**: The CI pipeline uses `clang-format-diff` to verify changes in PRs [.github/workflows/ci.yml:70-83]().

### Python Requirements
Scripts and tools (like `util/check_tool_requirements.py`) must be compatible with the versions specified in `python-requirements.txt` [python-requirements.txt:1-30]().

Sources: [README.md:84-91](), [.github/workflows/ci.yml:56-83](), [doc/02_user/system_requirements.rst:1-17]()

## Vendor Management

Ibex utilizes primitives and IP from other projects, primarily [OpenTitan](https://github.com/lowrisc/opentitan). These are located in the `vendor/` directory [doc/02_user/getting_started.rst:7-9]().

| Path | Purpose | Source |
| :--- | :--- | :--- |
| `vendor/lowrisc_ip` | Common primitives (logic, clocking) | OpenTitan |
| `vendor/google_riscv-dv` | Random instruction generator | Google RISC-V DV |

Contributors should avoid modifying files in `vendor/` directly. Changes to these files should be made in the upstream repository and then "re-vendored" into Ibex.

Sources: [doc/02_user/getting_started.rst:7-11](), [python-requirements.txt:29-29]()

## Commit and Review Process

### Commit Message Standards
*   **Focused Commits**: Split large contributions into smaller, atomic commits [README.md:77-78]().
*   **Imperative Mood**: Use "Add feature" instead of "Added feature" [CONTRIBUTING.md:1-19]().
*   **Clean History**: Maintainers may ask for `git rebase` or `git commit --fixup` to maintain a clean linear history [README.md:81-82]().

### Pull Request (PR) Requirements
Before a PR is merged, it must pass several automated gates:
1.  **License Check**: All files must have the Apache 2.0 header [README.md:108-109]().
2.  **Linting**: Verible and Verilator linting on `ibex_simple_system` [.github/workflows/ci.yml:133-151]().
3.  **CSR Test**: Build and run the `tb_cs_registers` testbench [.github/workflows/ci.yml:85-89]().
4.  **RTL Regression**: Verification across multiple named configurations (e.g., `small`, `opentitan`, `maxperf`) [.github/workflows/ci.yml:107-130]().

### Verification Mapping
The following diagram shows how code changes trigger specific verification entities.

```mermaid
graph LR
    subgraph "Input Entities"
        RTL["rtl/ibex_*.sv"]
        CSR_YAML["dv/uvm/core_ibex/riscv_dv_extension/csr_description.yaml"]
        SW["examples/sw/*.c"]
    end

    subgraph "Verification Tasks"
        LintTask["Verible/Verilator Lint"]
        CSRTask["tb_cs_registers"]
        SimTask["ibex_simple_system Sim"]
        DVTask["UVM Regression"]
    end

    RTL --> LintTask
    RTL --> SimTask
    RTL --> DVTask
    CSR_YAML --> CSRTask
    SW --> SimTask

    LintTask --> Status{Pass?}
    CSRTask --> Status
    SimTask --> Status
    DVTask --> Status
```
Sources: [.github/workflows/ci.yml:85-151](), [dv/uvm/core_ibex/riscv_dv_extension/csr_description.yaml:1-40]()

## Documentation Requirements

Documentation is maintained in the `doc/` directory using Sphinx and ReStructuredText [doc/conf.py:5-60]().
*   **Tool Requirements**: Documentation build requirements are managed via `util/check_tool_requirements.py` [doc/conf.py:173-181]().
*   **Visuals**: Use SVG for diagrams where possible (e.g., `doc/03_reference/images/logo.svg`) [doc/conf.py:110-110]().
*   **Reference Updates**: If RTL parameters are added or changed, update the corresponding documentation in `doc/02_user/configuration.rst`.

Sources: [doc/conf.py:1-181](), [util/check_tool_requirements.py:1-32]()

## Licensing

Unless otherwise noted, all contributions are covered by the **Apache License, Version 2.0** [README.md:108-109](). New files must include the standard lowRISC copyright header:
```systemverilog
// Copyright lowRISC contributors.
// Licensed under the Apache License, Version 2.0, see LICENSE for details.
// SPDX-License-Identifier: Apache-2.0
```
Sources: [README.md:108-109](), [.github/workflows/ci.yml:1-3]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/setup-cosim.sh](ci/setup-cosim.sh)
- [ci/vars.env](ci/vars.env)
- [doc/02_user/integration.rst](doc/02_user/integration.rst)
- [doc/03_reference/coverage_plan.rst](doc/03_reference/coverage_plan.rst)
- [doc/03_reference/verification_stages.rst](doc/03_reference/verification_stages.rst)
- [dv/cosim/cosim.h](dv/cosim/cosim.h)
- [dv/cosim/cosim_dpi.cc](dv/cosim/cosim_dpi.cc)
- [dv/cosim/cosim_dpi.h](dv/cosim/cosim_dpi.h)
- [dv/cosim/cosim_dpi.svh](dv/cosim/cosim_dpi.svh)
- [dv/cosim/spike_cosim.cc](dv/cosim/spike_cosim.cc)
- [dv/cosim/spike_cosim.h](dv/cosim/spike_cosim.h)
- [dv/riscv_compliance/rtl/ibex_riscv_compliance.sv](dv/riscv_compliance/rtl/ibex_riscv_compliance.sv)
- [dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_agent.sv](dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_agent.sv)
- [dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_scoreboard.sv](dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_scoreboard.sv)
- [dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_rvfi_monitor.sv](dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_rvfi_monitor.sv)
- [dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_rvfi_seq_item.sv](dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_rvfi_seq_item.sv)
- [dv/uvm/core_ibex/env/core_ibex_env.sv](dv/uvm/core_ibex/env/core_ibex_env.sv)
- [dv/uvm/core_ibex/env/core_ibex_env_cfg.sv](dv/uvm/core_ibex/env/core_ibex_env_cfg.sv)
- [dv/uvm/core_ibex/env/core_ibex_instr_monitor_if.sv](dv/uvm/core_ibex/env/core_ibex_instr_monitor_if.sv)
- [dv/uvm/core_ibex/env/core_ibex_rvfi_if.sv](dv/uvm/core_ibex/env/core_ibex_rvfi_if.sv)
- [dv/uvm/core_ibex/env/core_ibex_scoreboard.sv](dv/uvm/core_ibex/env/core_ibex_scoreboard.sv)
- [dv/uvm/core_ibex/fcov/core_ibex_csr_categories.svh](dv/uvm/core_ibex/fcov/core_ibex_csr_categories.svh)
- [dv/uvm/core_ibex/fcov/core_ibex_fcov_bind.sv](dv/uvm/core_ibex/fcov/core_ibex_fcov_bind.sv)
- [dv/uvm/core_ibex/fcov/core_ibex_fcov_if.sv](dv/uvm/core_ibex/fcov/core_ibex_fcov_if.sv)
- [dv/uvm/core_ibex/fcov/core_ibex_pmp_fcov_if.sv](dv/uvm/core_ibex/fcov/core_ibex_pmp_fcov_if.sv)
- [dv/uvm/core_ibex/riscv_dv_extension/ibex_asm_program_gen.sv](dv/uvm/core_ibex/riscv_dv_extension/ibex_asm_program_gen.sv)
- [dv/uvm/core_ibex/riscv_dv_extension/ibex_debug_triggers_overrides.sv](dv/uvm/core_ibex/riscv_dv_extension/ibex_debug_triggers_overrides.sv)
- [dv/uvm/core_ibex/riscv_dv_extension/ibex_directed_instr_lib.sv](dv/uvm/core_ibex/riscv_dv_extension/ibex_directed_instr_lib.sv)
- [dv/uvm/core_ibex/riscv_dv_extension/riscv_core_setting.tpl.sv](dv/uvm/core_ibex/riscv_dv_extension/riscv_core_setting.tpl.sv)
- [dv/uvm/core_ibex/riscv_dv_extension/testlist.yaml](dv/uvm/core_ibex/riscv_dv_extension/testlist.yaml)
- [dv/uvm/core_ibex/riscv_dv_extension/user_extension.svh](dv/uvm/core_ibex/riscv_dv_extension/user_extension.svh)
- [dv/uvm/core_ibex/tb/core_ibex_tb_top.sv](dv/uvm/core_ibex/tb/core_ibex_tb_top.sv)
- [dv/uvm/core_ibex/tests/core_ibex_base_test.sv](dv/uvm/core_ibex/tests/core_ibex_base_test.sv)
- [dv/uvm/core_ibex/tests/core_ibex_new_seq_lib.sv](dv/uvm/core_ibex/tests/core_ibex_new_seq_lib.sv)
- [dv/uvm/core_ibex/tests/core_ibex_test_lib.sv](dv/uvm/core_ibex/tests/core_ibex_test_lib.sv)
- [dv/uvm/core_ibex/tests/core_ibex_test_pkg.sv](dv/uvm/core_ibex/tests/core_ibex_test_pkg.sv)
- [dv/uvm/core_ibex/tests/core_ibex_vseq.sv](dv/uvm/core_ibex/tests/core_ibex_vseq.sv)
- [dv/verilator/simple_system_cosim/ibex_simple_system_cosim_checker.sv](dv/verilator/simple_system_cosim/ibex_simple_system_cosim_checker.sv)
- [examples/simple_system/rtl/ibex_simple_system.sv](examples/simple_system/rtl/ibex_simple_system.sv)
- [ibex_configs.yaml](ibex_configs.yaml)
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
- [rtl/ibex_pmp.sv](rtl/ibex_pmp.sv)
- [rtl/ibex_prefetch_buffer.sv](rtl/ibex_prefetch_buffer.sv)
- [rtl/ibex_top.sv](rtl/ibex_top.sv)
- [rtl/ibex_top_tracing.sv](rtl/ibex_top_tracing.sv)
- [rtl/ibex_tracer.sv](rtl/ibex_tracer.sv)
- [rtl/ibex_tracer_pkg.sv](rtl/ibex_tracer_pkg.sv)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within the Ibex RISC-V core project. It serves as a technical reference for onboarding engineers to understand how high-level RISC-V concepts map to specific SystemVerilog implementations and verification components.

## Core Architectural Terms

### Pipeline Stages
Ibex implements a 2-stage or 3-stage pipeline depending on the `WritebackStage` parameter [rtl/ibex_core.sv:30-30]().

*   **IF (Instruction Fetch):** Handled by `ibex_if_stage.sv`. It manages the Program Counter (PC) and fetches instructions from memory or the ICache [rtl/ibex_if_stage.sv:7-11]().
*   **ID (Instruction Decode):** Handled by `ibex_id_stage.sv`. This stage decodes instructions, reads the register file, and dispatches operations to the execution unit [rtl/ibex_id_stage.sv:11-15]().
*   **EX (Execute):** Part of the ID/EX combined logic in the 2-stage configuration, or a distinct phase where the ALU and Multiplier/Divider operate [rtl/ibex_ex_block.sv:11-14]().
*   **WB (Writeback):** An optional third stage enabled by the `WritebackStage` parameter. It handles the results of load instructions and late-completing operations to reduce the critical path [rtl/ibex_core.sv:30-30]().

### CSR (Control and Status Registers)
The `ibex_cs_registers.sv` module implements the RISC-V privileged architecture registers. It manages machine-mode status (`mstatus`), exception vectors (`mtvec`), and performance counters [rtl/ibex_cs_registers.sv:7-12]().

### LSU (Load/Store Unit)
The `ibex_load_store_unit.sv` module manages data memory accesses. It handles alignment, byte enables, and interfaces with the core pipeline to stall for data hazards [rtl/ibex_load_store_unit.sv:11-14]().

### PMP (Physical Memory Protection)
Implements the RISC-V PMP unit within `ibex_pmp.sv`. it checks all instruction fetches and data accesses against programmed regions and permissions [rtl/ibex_pmp.sv:11-14]().

### Controller FSM
The central state machine located in `ibex_controller.sv` that orchestrates pipeline flushes, exception handling, and debug mode transitions [rtl/ibex_controller.sv:7-13]().

**Diagram: Pipeline Control Flow**
```mermaid
graph TD
    subgraph "Instruction Flow"
        IF["ibex_if_stage.sv"] -- "instr_rdata_id_o" --> ID["ibex_id_stage.sv"]
        ID -- "alu_operator_ex_o" --> EX["ibex_ex_block.sv"]
        EX -- "result_ex_i" --> WB["Writeback (Optional)"]
    end

    subgraph "Control Entity Space"
        CTRL["ibex_controller.sv"]
        DECODE["ibex_decoder.sv"]
    end

    ID -- "illegal_insn_o" --> CTRL
    CTRL -- "pc_set_o" --> IF
    CTRL -- "flush_id_o" --> ID
    DECODE -- "alu_operator_o" --> ID
```
Sources: [rtl/ibex_core.sv:16-115](), [rtl/ibex_controller.sv:13-113](), [rtl/ibex_id_stage.sv:20-170](), [rtl/ibex_decoder.sv:16-99]()

---

## Security & Reliability Terms

### SecureIbex
A configuration parameter that enables a suite of security features including dummy instruction insertion, register file ECC, and bus integrity checking [rtl/ibex_top.sv:36-39]().

### Lockstep
A reliability feature where two Ibex cores run in parallel with a cycle offset (defined by `LockstepOffset`). The `ibex_lockstep.sv` module compares the outputs of both cores and triggers an alert on mismatch [rtl/ibex_top.sv:37-37]().

### Scrambling
The instruction cache (ICache) can scramble data and tags using a PRINCE-based primitive to prevent physical side-channel or probing attacks [rtl/ibex_top.sv:40-41]().

### Dummy Instructions
The core can pseudo-randomly insert "dummy" instructions into the pipeline to break power analysis patterns. This is controlled via the `DummyInstructions` parameter and `cpuctrl` CSR [rtl/ibex_core.sv:43-43](), [rtl/ibex_cs_registers.sv:94-97]().

---

## Verification Terms

### RVFI (RISC-V Formal Interface)
A standardized interface used for formal verification and instruction tracing. It exposes the architectural state changes (registers, PC, memory) for every retired instruction [rtl/ibex_core.sv:126-150]().

### Spike Co-simulation
A verification methodology where the Ibex RTL execution is compared instruction-by-instruction against the Spike ISA simulator. The `spike_cosim.cc` and `ibex_cosim_agent` handle the lock-step comparison [dv/cosim/spike_cosim.cc:1-20]().

### RISC-V DV
An open-source random instruction generator used to create stress tests for Ibex. The project uses `ibex_asm_program_gen.sv` to extend the base generator for Ibex-specific features [dv/uvm/core_ibex/riscv_dv_extension/ibex_asm_program_gen.sv:1-15]().

### Functional Coverage (FCov)
Ibex uses UVM-based functional coverage to ensure all architectural states, CSR fields, and PMP configurations are exercised. Key files include `core_ibex_fcov_if.sv` and `core_ibex_pmp_fcov_if.sv` [dv/uvm/core_ibex/fcov/core_ibex_fcov_if.sv:1-10]().

**Diagram: Verification Infrastructure**
```mermaid
graph LR
    subgraph "Verification Space"
        GEN["riscv_dv_extension"]
        SPIKE["spike_cosim"]
        SCORE["ibex_cosim_scoreboard"]
    end

    subgraph "RTL Space"
        DUT["ibex_top.sv"]
        RVFI["RVFI Interface"]
    end

    GEN -- "Program.hex" --> DUT
    DUT -- "Signals" --> RVFI
    RVFI -- "Retired Insn" --> SCORE
    SPIKE -- "Ref State" --> SCORE
    SCORE -- "Mismatch?" --> FAIL["Test Failure"]
```
Sources: [dv/uvm/core_ibex/tb/core_ibex_tb_top.sv:23-35](), [dv/uvm/core_ibex/riscv_dv_extension/testlist.yaml:5-41](), [dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_scoreboard.sv:1-20]()

---

## Configuration Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **RV32M** | Integer Multiplication and Division extension. Ibex supports `None`, `Slow`, `Fast`, and `SingleCycle` implementations. | [rtl/ibex_pkg.sv:41-46]() |
| **RV32B** | Bit-manipulation extension. Ibex supports `Balanced`, `OTEarlGrey`, and `Full` subsets. | [rtl/ibex_pkg.sv:48-53]() |
| **RV32ZC** | Code size reduction extension (subset of Zc*). | [rtl/ibex_pkg.sv:55-60]() |
| **PMP** | Physical Memory Protection. | [rtl/ibex_pmp.sv:11-14]() |
| **MHPM** | Machine Hardware Performance Monitors. | [rtl/ibex_cs_registers.sv:19-20]() |
| **ECC** | Error Correction Code (used in Register File and ICache). | [rtl/ibex_core.sv:44-47]() |

Sources: [rtl/ibex_pkg.sv:35-61](), [rtl/ibex_core.sv:17-56]()