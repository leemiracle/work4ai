<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/ibex · page 7 Glossary · fetched 2026-11-19 -->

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