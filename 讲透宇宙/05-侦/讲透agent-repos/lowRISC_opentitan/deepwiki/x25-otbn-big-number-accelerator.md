<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page OTBN Big Number Accelerator · fetched 2026-11-19 -->

# OTBN Big Number Accelerator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/otbn/README.md](hw/ip/otbn/README.md)
- [hw/ip/otbn/data/csr.yml](hw/ip/otbn/data/csr.yml)
- [hw/ip/otbn/data/otbn.hjson](hw/ip/otbn/data/otbn.hjson)
- [hw/ip/otbn/data/wsr.yml](hw/ip/otbn/data/wsr.yml)
- [hw/ip/otbn/doc/interfaces.md](hw/ip/otbn/doc/interfaces.md)
- [hw/ip/otbn/doc/registers.md](hw/ip/otbn/doc/registers.md)
- [hw/ip/otbn/doc/theory_of_operation.md](hw/ip/otbn/doc/theory_of_operation.md)
- [hw/ip/otbn/dv/memutil/otbn_memutil.cc](hw/ip/otbn/dv/memutil/otbn_memutil.cc)
- [hw/ip/otbn/dv/model/iss_wrapper.cc](hw/ip/otbn/dv/model/iss_wrapper.cc)
- [hw/ip/otbn/dv/model/iss_wrapper.h](hw/ip/otbn/dv/model/iss_wrapper.h)
- [hw/ip/otbn/dv/model/otbn_core_model.sv](hw/ip/otbn/dv/model/otbn_core_model.sv)
- [hw/ip/otbn/dv/model/otbn_model.cc](hw/ip/otbn/dv/model/otbn_model.cc)
- [hw/ip/otbn/dv/model/otbn_model.h](hw/ip/otbn/dv/model/otbn_model.h)
- [hw/ip/otbn/dv/model/otbn_model_dpi.h](hw/ip/otbn/dv/model/otbn_model_dpi.h)
- [hw/ip/otbn/dv/model/otbn_model_dpi.svh](hw/ip/otbn/dv/model/otbn_model_dpi.svh)
- [hw/ip/otbn/dv/model/otbn_trace_checker.cc](hw/ip/otbn/dv/model/otbn_trace_checker.cc)
- [hw/ip/otbn/dv/model/otbn_trace_checker.h](hw/ip/otbn/dv/model/otbn_trace_checker.h)
- [hw/ip/otbn/dv/otbnsim/sim/BUILD](hw/ip/otbn/dv/otbnsim/sim/BUILD)
- [hw/ip/otbn/dv/otbnsim/sim/constants.py](hw/ip/otbn/dv/otbnsim/sim/constants.py)
- [hw/ip/otbn/dv/otbnsim/sim/csr.py](hw/ip/otbn/dv/otbnsim/sim/csr.py)
- [hw/ip/otbn/dv/otbnsim/sim/ext_regs.py](hw/ip/otbn/dv/otbnsim/sim/ext_regs.py)
- [hw/ip/otbn/dv/otbnsim/sim/insn.py](hw/ip/otbn/dv/otbnsim/sim/insn.py)
- [hw/ip/otbn/dv/otbnsim/sim/load_elf.py](hw/ip/otbn/dv/otbnsim/sim/load_elf.py)
- [hw/ip/otbn/dv/otbnsim/sim/mai.py](hw/ip/otbn/dv/otbnsim/sim/mai.py)
- [hw/ip/otbn/dv/otbnsim/sim/mai_ispr.py](hw/ip/otbn/dv/otbnsim/sim/mai_ispr.py)
- [hw/ip/otbn/dv/otbnsim/sim/sim.py](hw/ip/otbn/dv/otbnsim/sim/sim.py)
- [hw/ip/otbn/dv/otbnsim/sim/state.py](hw/ip/otbn/dv/otbnsim/sim/state.py)
- [hw/ip/otbn/dv/otbnsim/sim/trivium.py](hw/ip/otbn/dv/otbnsim/sim/trivium.py)
- [hw/ip/otbn/dv/otbnsim/sim/wsr.py](hw/ip/otbn/dv/otbnsim/sim/wsr.py)
- [hw/ip/otbn/dv/otbnsim/stepped.py](hw/ip/otbn/dv/otbnsim/stepped.py)
- [hw/ip/otbn/dv/smoke/smoke_expected.txt](hw/ip/otbn/dv/smoke/smoke_expected.txt)
- [hw/ip/otbn/dv/smoke/smoke_test.s](hw/ip/otbn/dv/smoke/smoke_test.s)
- [hw/ip/otbn/dv/tracer/rtl/otbn_trace_if.sv](hw/ip/otbn/dv/tracer/rtl/otbn_trace_if.sv)
- [hw/ip/otbn/dv/tracer/rtl/otbn_tracer.sv](hw/ip/otbn/dv/tracer/rtl/otbn_tracer.sv)
- [hw/ip/otbn/dv/uvm/otbn_model_agent/otbn_model_if.sv](hw/ip/otbn/dv/uvm/otbn_model_agent/otbn_model_if.sv)
- [hw/ip/otbn/dv/uvm/tb.sv](hw/ip/otbn/dv/uvm/tb.sv)
- [hw/ip/otbn/dv/verilator/otbn_top_sim.sv](hw/ip/otbn/dv/verilator/otbn_top_sim.sv)
- [hw/ip/otbn/lint/otbn.vlt](hw/ip/otbn/lint/otbn.vlt)
- [hw/ip/otbn/lint/otbn.waiver](hw/ip/otbn/lint/otbn.waiver)
- [hw/ip/otbn/otbn.core](hw/ip/otbn/otbn.core)
- [hw/ip/otbn/pre_sca/alma/README.md](hw/ip/otbn/pre_sca/alma/README.md)
- [hw/ip/otbn/pre_sca/alma/cpp/verilator_tb_hpc_gadget_impl.h](hw/ip/otbn/pre_sca/alma/cpp/verilator_tb_hpc_gadget_impl.h)
- [hw/ip/otbn/pre_sca/alma/cpp/verilator_tb_mask_accelerator_impl.h](hw/ip/otbn/pre_sca/alma/cpp/verilator_tb_mask_accelerator_impl.h)
- [hw/ip/otbn/pre_sca/alma/rtl/otbn_top_coco.v](hw/ip/otbn/pre_sca/alma/rtl/otbn_top_coco.v)
- [hw/ip/otbn/pre_sca/alma/shorten_alma_identifiers.py](hw/ip/otbn/pre_sca/alma/shorten_alma_identifiers.py)
- [hw/ip/otbn/pre_sca/alma/verify_mai.sh](hw/ip/otbn/pre_sca/alma/verify_mai.sh)
- [hw/ip/otbn/pre_sca/alma/verify_sec_add.sh](hw/ip/otbn/pre_sca/alma/verify_sec_add.sh)
- [hw/ip/otbn/pre_sca/prolead/README.md](hw/ip/otbn/pre_sca/prolead/README.md)
- [hw/ip/otbn/pre_sca/prolead/evaluate.sh](hw/ip/otbn/pre_sca/prolead/evaluate.sh)
- [hw/ip/otbn/pre_sca/prolead/server_config_otbn_mask_accelerator_sca_wrapper_a2b.json](hw/ip/otbn/pre_sca/prolead/server_config_otbn_mask_accelerator_sca_wrapper_a2b.json)
- [hw/ip/otbn/pre_sca/prolead/server_config_otbn_mask_accelerator_sca_wrapper_b2a.json](hw/ip/otbn/pre_sca/prolead/server_config_otbn_mask_accelerator_sca_wrapper_b2a.json)
- [hw/ip/otbn/pre_sca/prolead/server_config_otbn_mask_accelerator_sca_wrapper_sec_add.json](hw/ip/otbn/pre_sca/prolead/server_config_otbn_mask_accelerator_sca_wrapper_sec_add.json)
- [hw/ip/otbn/pre_sca/prolead/server_config_otbn_mask_accelerator_sca_wrapper_sec_add_mod.json](hw/ip/otbn/pre_sca/prolead/server_config_otbn_mask_accelerator_sca_wrapper_sec_add_mod.json)
- [hw/ip/otbn/pre_sca/prolead/server_config_otbn_sec_add_sca_wrapper.json](hw/ip/otbn/pre_sca/prolead/server_config_otbn_sec_add_sca_wrapper.json)
- [hw/ip/otbn/pre_sca/rtl/otbn_mask_accelerator_sca_wrapper.sv](hw/ip/otbn/pre_sca/rtl/otbn_mask_accelerator_sca_wrapper.sv)
- [hw/ip/otbn/pre_sca/rtl/otbn_mask_accelerator_sca_wrapper_prolead.sv](hw/ip/otbn/pre_sca/rtl/otbn_mask_accelerator_sca_wrapper_prolead.sv)
- [hw/ip/otbn/pre_sca/rtl/prim_hpc2_sca_wrapper.sv](hw/ip/otbn/pre_sca/rtl/prim_hpc2_sca_wrapper.sv)
- [hw/ip/otbn/pre_sca/rtl/prim_hpc2o_sca_wrapper.sv](hw/ip/otbn/pre_sca/rtl/prim_hpc2o_sca_wrapper.sv)
- [hw/ip/otbn/pre_sca/rtl/prim_hpc3_sca_wrapper.sv](hw/ip/otbn/pre_sca/rtl/prim_hpc3_sca_wrapper.sv)
- [hw/ip/otbn/pre_sca/rtl/prim_hpc3o_sca_wrapper.sv](hw/ip/otbn/pre_sca/rtl/prim_hpc3o_sca_wrapper.sv)
- [hw/ip/otbn/pre_syn/syn_yosys_mai.sh](hw/ip/otbn/pre_syn/syn_yosys_mai.sh)
- [hw/ip/otbn/pre_syn/tcl/yosys_run_synth_mai.tcl](hw/ip/otbn/pre_syn/tcl/yosys_run_synth_mai.tcl)
- [hw/ip/otbn/rtl/otbn.sv](hw/ip/otbn/rtl/otbn.sv)
- [hw/ip/otbn/rtl/otbn_alu_bignum.sv](hw/ip/otbn/rtl/otbn_alu_bignum.sv)
- [hw/ip/otbn/rtl/otbn_controller.sv](hw/ip/otbn/rtl/otbn_controller.sv)
- [hw/ip/otbn/rtl/otbn_core.sv](hw/ip/otbn/rtl/otbn_core.sv)
- [hw/ip/otbn/rtl/otbn_instruction_fetch.sv](hw/ip/otbn/rtl/otbn_instruction_fetch.sv)
- [hw/ip/otbn/rtl/otbn_keymgr_if.sv](hw/ip/otbn/rtl/otbn_keymgr_if.sv)
- [hw/ip/otbn/rtl/otbn_mac_bignum.sv](hw/ip/otbn/rtl/otbn_mac_bignum.sv)
- [hw/ip/otbn/rtl/otbn_mac_bignum_fsm.sv](hw/ip/otbn/rtl/otbn_mac_bignum_fsm.sv)
- [hw/ip/otbn/rtl/otbn_mai.sv](hw/ip/otbn/rtl/otbn_mai.sv)
- [hw/ip/otbn/rtl/otbn_mask_accelerator.sv](hw/ip/otbn/rtl/otbn_mask_accelerator.sv)
- [hw/ip/otbn/rtl/otbn_pkg.sv](hw/ip/otbn/rtl/otbn_pkg.sv)
- [hw/ip/otbn/rtl/otbn_predecode.sv](hw/ip/otbn/rtl/otbn_predecode.sv)
- [hw/ip/otbn/rtl/otbn_reg_pkg.sv](hw/ip/otbn/rtl/otbn_reg_pkg.sv)
- [hw/ip/otbn/rtl/otbn_reg_top.sv](hw/ip/otbn/rtl/otbn_reg_top.sv)
- [hw/ip/otbn/rtl/otbn_rnd.sv](hw/ip/otbn/rtl/otbn_rnd.sv)
- [hw/ip/otbn/rtl/otbn_sec_add.sv](hw/ip/otbn/rtl/otbn_sec_add.sv)
- [hw/ip/otbn/rtl/otbn_start_stop_control.sv](hw/ip/otbn/rtl/otbn_start_stop_control.sv)
- [hw/ip/otbn/util/shared/mem_layout.py](hw/ip/otbn/util/shared/mem_layout.py)
- [quality/BUILD.bazel](quality/BUILD.bazel)
- [sw/device/tests/otbn_isa_test.c](sw/device/tests/otbn_isa_test.c)
- [sw/otbn/crypto/p384_internal_mult.s](sw/otbn/crypto/p384_internal_mult.s)
- [sw/otbn/crypto/p384_mem.s](sw/otbn/crypto/p384_mem.s)
- [sw/otbn/crypto/tests/boot_key_endorse_valid.hjson](sw/otbn/crypto/tests/boot_key_endorse_valid.hjson)
- [sw/otbn/crypto/tests/p256_keygen_valid.hjson](sw/otbn/crypto/tests/p256_keygen_valid.hjson)
- [sw/otbn/crypto/tests/p256_scalar_reblind_test.exp](sw/otbn/crypto/tests/p256_scalar_reblind_test.exp)
- [sw/otbn/crypto/tests/p384_internal_mult_test.hjson](sw/otbn/crypto/tests/p384_internal_mult_test.hjson)
- [sw/otbn/crypto/tests/p384_masked_scalar_reblind_test.hjson](sw/otbn/crypto/tests/p384_masked_scalar_reblind_test.hjson)

</details>



## Purpose and Scope
This wiki page provides full technical documentation for the OpenTitan Big Number Accelerator (OTBN) hardware IP block (`otbn`), its core processing logic (`otbn_core`), instruction set architecture, register models (GPR, WDR, WSR, CSR), masking accelerator features, the Python Instruction Set Simulator (`otbnsim`), debugging tracer, and pre-silicon side-channel analysis (SCA) evaluation flows (ALMA and PROLEAD).

---

## 1. Hardware Architecture and RTL Structure (`otbn.sv`, `otbn_core.sv`)

OTBN is a programmable coprocessor optimized for wide integer arithmetic and asymmetric cryptographic algorithms (such as RSA, Elliptic Curve Cryptography, and Post-Quantum Cryptography) [hw/ip/otbn/data/otbn.hjson:8-12](). It is integrated into OpenTitan chip top levels as a bus device communicating over TileLink-UL (`tl_i`, `tl_o`) [hw/ip/otbn/rtl/otbn.sv:51-52]() and featuring robust security countermeasures against side-channel analysis (SCA) and fault injection (FI).

The top-level module `otbn` instantiates the processing core `otbn_core`, manages clock domains (`clk_i`, `clk_edn_i`, `clk_otp_i`), handles lifecycle requests (`lc_escalate_en_i`, `lc_rma_req_i`), interfaces with the Entropy Distribution Network (`edn_rnd_o`, `edn_urnd_o`), and connects to the KMAC block and key manager [hw/ip/otbn/rtl/otbn.sv:47-101]().

```mermaid
graph TD
    subgraph "otbn.sv"
        TL[("TL-UL Bus Interface")] --> RegTop["otbn_reg_top.sv"]
        RegTop --> Core["otbn_core.sv"]
        EDN["EDN Complex"] -->|edn_rnd / edn_urnd| Core
        OTP["OTP Controller"] -->|otbn_otp_key_o| Core
        KMAC["KMAC IP"] -->|kmac_app_o| Core
    end

    subgraph "otbn_core.sv"
        Core --> Ctrl["otbn_controller.sv"]
        Core --> RfBase["otbn_rf_base.sv"]
        Core --> RfBignum["otbn_rf_bignum.sv"]
        Core --> AluBn["otbn_alu_bignum.sv"]
        Core --> MacBn["otbn_mac_bignum.sv"]
        Core --> Mai["otbn_mask_accelerator.sv"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: High-level architectural dataflow from `otbn.sv` down to sub-components in `otbn_core.sv`.*

### Memories and Prefetch
OTBN employs a Harvard architecture with two dedicated on-chip memories:
* **IMEM (Instruction Memory)**: 16 KiB, 32-bit wide, supplying instruction streams [hw/ip/otbn/doc/theory_of_operation.md:11-17](). It is not directly readable or writable by user code via load/store instructions [hw/ip/otbn/doc/theory_of_operation.md:17-18]().
* **DMEM (Data Memory)**: 32 KiB total (16 KiB accessible via the register/bus interface, 16 KiB reserved for sensitive internal data to protect against leakage to Ibex) [hw/ip/otbn/doc/theory_of_operation.md:11-13,43-45](). It is 256 bits wide and accessible via base load/store instructions (`LW`, `SW`) or big number indirect instructions (`BN.LID`, `BN.SID`) [hw/ip/otbn/doc/theory_of_operation.md:20-25]().

An instruction prefetch stage pre-decodes instructions to support blanking SCA countermeasures without speculation or non-linear jumps without stalls [hw/ip/otbn/doc/theory_of_operation.md:49-55]().

Sources: [hw/ip/otbn/rtl/otbn.sv:11-101](), [hw/ip/otbn/rtl/otbn_core.sv:15-127](), [hw/ip/otbn/doc/theory_of_operation.md:9-55]()

---

## 2. Instruction Set Architecture & Register Model (GPR, WDR, WSR, CSR)

The OTBN instruction set architecture (ISA) is split into two disjoint execution subsets:
1. **Base Instruction Subset**: Operates on 32 General Purpose Registers (`x0` through `x31`, where `x0` is hardwired zero and `x1` interfaces with the built-in call stack) [hw/ip/otbn/README.md:64-78,83-93]() and handles control flow (branches, jumps, loops).
2. **Big Number Instruction Subset**: Operates on 32 Wide Data Registers (`w0` through `w31`), each 256 bits wide (`WLEN = 256`), supporting full-width wide arithmetic and 32-bit SIMD vector operations [hw/ip/otbn/README.md:27-29,68-70]().

### Register Files and Special Registers
* **GPRs (`otbn_rf_base`)**: Thirty-two 32-bit registers used for control flow and pointers [hw/ip/README.md]().
* **WDRs (`otbn_rf_bignum`)**: Thirty-two 256-bit registers used for wide data computation [hw/ip/otbn/README.md:28]().
* **WSRs (Wide Special Registers)**: Accessed via special instructions to manage flags, loop bounds, and cryptographic control state.
* **CSRs (Control and Status Registers)**: Exposed to software to interact with flag groups (`fg0`, `fg1`, `flags`), modulus operands (`mod0` through `mod7`), `urnd_ctrl`, `rnd_prefetch`, and the KMAC interface (`kmac_status`, `kmac_ctrl`, `kmac_cfg`) [hw/ip/otbn/data/csr.yml:5-173]().

Sources: [hw/ip/otbn/README.md:59-114](), [hw/ip/otbn/data/csr.yml:1-173](), [hw/ip/otbn/rtl/otbn_pkg.sv:11-46]()

---

## 3. Masking Accelerator and Side-Channel Countermeasures

OTBN implements rigorous hardware countermeasures to defeat Side-Channel Analysis (SCA) and Fault Injection (FI) [hw/ip/otbn/data/otbn.hjson:8-18]().

### Masking Accelerator Interface (MAI) and Mask Accelerator
The Masking Accelerator (`otbn_mask_accelerator.sv`) and its interface (`hw/ip/otbn/rtl/otbn_mai.sv`) provide first-order SCA-hardened masking operations using shared gadgets (`hpc3_vec`) [hw/ip/otbn/dv/otbnsim/sim/mai.py:14-68](). Operations fetch fresh randomness from the local Bivium PRNG (`URND`) and external EDN (`RND`) [hw/ip/otbn/doc/theory_of_operation.md:57-84]().

```mermaid
graph TD
    subgraph "Randomness Generation"
        EDN["EDN Complex"] -->|edn_rnd / edn_urnd| RndBlock["otbn_rnd.sv"]
        RndBlock -->|URND Keystream| Mai["otbn_mask_accelerator.sv"]
        RndBlock -->|RND Cache| RegAccess["RND CSR / WSR"]
    end

    subgraph "Masking & Arithmetic"
        Mai -->|HPC3 Gadgets| SecAdd["otbn_sec_add.sv"]
        SecAdd --> AluBn["otbn_alu_bignum.sv"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Randomness distribution and masking dataflow in OTBN.*

Sources: [hw/ip/otbn/rtl/otbn_mask_accelerator.sv](), [hw/ip/otbn/rtl/otbn_sec_add.sv](), [hw/ip/otbn/dv/otbnsim/sim/mai.py:1-68](), [hw/ip/otbn/doc/theory_of_operation.md:57-112]()

---

## 4. Python ISS (`otbnsim`) and Tracer

To verify OTBN assembly and firmware routines, OpenTitan provides a cycle-accurate Python Instruction Set Simulator (`otbnsim`) and a Verilog tracing interface (`otbn_trace_if.sv`).

### Python ISS (`otbnsim`)
`otbnsim` models the entire architectural state of OTBN, including GPRs, WDRs, DMEM, IMEM, FSM states, and cryptographic extensions.
* **`OTBNSim` (`hw/ip/otbn/dv/otbnsim/sim/sim.py`)**: Manages instruction loading, stepping, loop warps, and secure memory wipes [hw/ip/otbn/dv/otbnsim/sim/sim.py:26-66]().
* **`OTBNState` (`hw/ip/otbn/dv/otbnsim/sim/state.py`)**: Houses register files (`gprs`, `wdrs`), CSRs, WSRs, DMEM, and the execution FSM (`FsmState`) [hw/ip/otbn/dv/otbnsim/sim/state.py:80-115]().

### Tracer (`otbn_trace_if.sv`)
The tracer interface is bound into `otbn_core` to extract internal control, instruction fetch, register write-back, and error signals, translating them into uniform human-readable execution traces [hw/ip/otbn/dv/tracer/rtl/otbn_trace_if.sv:7-136]().

Sources: [hw/ip/otbn/dv/otbnsim/sim/sim.py:26-66](), [hw/ip/otbn/dv/otbnsim/sim/state.py:80-150](), [hw/ip/otbn/dv/tracer/rtl/otbn_trace_if.sv:27-136]()

---

## 5. Pre-SCA Evaluation Flows (ALMA, PROLEAD)

OpenTitan includes integration for pre-silicon Side-Channel Analysis (SCA) tooling such as **ALMA** and **PROLEAD** to evaluate hardware gadgets and wrapper modules for leakage before tapeout [quality/BUILD.bazel:78-87]().

* **Wrapper Testbenches**: Specialized Verilator testbenches under `hw/ip/otbn/pre_sca/alma/cpp/` (e.g., `verilator_tb_otbn_sec_add_sca_wrapper.cpp`, `verilator_tb_hpc_gadget_impl.h`) drive RTL modules under simulated power/leakage measurement models [quality/BUILD.bazel:84-87]().
* **Exclusions**: These pre-SCA verification frameworks maintain dedicated test harnesses and header structures exempted from general repository formatting rules [quality/BUILD.bazel:78-87]().

Sources: [quality/BUILD.bazel:78-87](), [hw/ip/otbn/pre_sca/alma/cpp/testbench.h]()

---

