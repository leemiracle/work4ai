<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page Lint, Formal and Synthesis Flows · fetched 2026-11-19 -->

# Lint, Formal and Synthesis Flows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/formal/tools/dvsim/common_fpv_cfg.hjson](hw/formal/tools/dvsim/common_fpv_cfg.hjson)
- [hw/formal/tools/jaspergold/fpv.tcl](hw/formal/tools/jaspergold/fpv.tcl)
- [hw/formal/tools/jaspergold/jaspergold.hjson](hw/formal/tools/jaspergold/jaspergold.hjson)
- [hw/formal/tools/jaspergold/synthesis_optimized.tcl](hw/formal/tools/jaspergold/synthesis_optimized.tcl)
- [hw/ip/prim/rtl/prim_fifo_assert.svh](hw/ip/prim/rtl/prim_fifo_assert.svh)
- [hw/ip/prim/rtl/prim_pad_wrapper_pkg.sv](hw/ip/prim/rtl/prim_pad_wrapper_pkg.sv)
- [hw/ip/prim_generic/lint/prim_generic_pad_wrapper.waiver](hw/ip/prim_generic/lint/prim_generic_pad_wrapper.waiver)
- [hw/ip/prim_generic/rtl/prim_pad_wrapper.sv](hw/ip/prim_generic/rtl/prim_pad_wrapper.sv)
- [hw/ip/prim_xilinx/rtl/prim_pad_wrapper.sv](hw/ip/prim_xilinx/rtl/prim_pad_wrapper.sv)
- [hw/ip/prim_xilinx_ultrascale/rtl/prim_pad_wrapper.sv](hw/ip/prim_xilinx_ultrascale/rtl/prim_pad_wrapper.sv)
- [hw/ip/rram_ctrl/dv/bkdr/rram_ctrl_bkdr_util_hier.svh](hw/ip/rram_ctrl/dv/bkdr/rram_ctrl_bkdr_util_hier.svh)
- [hw/ip/rram_ctrl/lint/rram_ctrl.waiver](hw/ip/rram_ctrl/lint/rram_ctrl.waiver)
- [hw/ip/rram_macro/README.md](hw/ip/rram_macro/README.md)
- [hw/ip/rram_macro/data/rram_macro.hjson](hw/ip/rram_macro/data/rram_macro.hjson)
- [hw/ip/rram_macro/lint/rram_macro.waiver](hw/ip/rram_macro/lint/rram_macro.waiver)
- [hw/ip/rram_macro/lint/rram_macro_lint.core](hw/ip/rram_macro/lint/rram_macro_lint.core)
- [hw/ip/rram_macro/pre_dv/rram_macro_sim.core](hw/ip/rram_macro/pre_dv/rram_macro_sim.core)
- [hw/ip/rram_macro/pre_dv/rram_macro_vendor_tests.core](hw/ip/rram_macro/pre_dv/rram_macro_vendor_tests.core)
- [hw/ip/rram_macro/pre_dv/rram_macro_vendor_tests.svh](hw/ip/rram_macro/pre_dv/rram_macro_vendor_tests.svh)
- [hw/ip/rram_macro/pre_dv/tb.sv](hw/ip/rram_macro/pre_dv/tb.sv)
- [hw/ip/rram_macro/rram_macro.core](hw/ip/rram_macro/rram_macro.core)
- [hw/ip/rram_macro/rram_macro_pkg.core](hw/ip/rram_macro/rram_macro_pkg.core)
- [hw/ip/rram_macro/rtl/rram_macro.sv](hw/ip/rram_macro/rtl/rram_macro.sv)
- [hw/ip/tlul/adapter_reg_racl.core](hw/ip/tlul/adapter_reg_racl.core)
- [hw/ip/tlul/lint/tlul_request_loopback.vlt](hw/ip/tlul/lint/tlul_request_loopback.vlt)
- [hw/ip/tlul/lint/tlul_request_loopback.waiver](hw/ip/tlul/lint/tlul_request_loopback.waiver)
- [hw/ip/tlul/request_loopback.core](hw/ip/tlul/request_loopback.core)
- [hw/ip/tlul/rtl/tlul_request_loopback.sv](hw/ip/tlul/rtl/tlul_request_loopback.sv)
- [hw/ip/tlul/tlul.core](hw/ip/tlul/tlul.core)
- [hw/ip_templates/clkmgr/dv/env/seq_lib/clkmgr_common_vseq.sv](hw/ip_templates/clkmgr/dv/env/seq_lib/clkmgr_common_vseq.sv)
- [hw/ip_templates/pinmux/fpv/pinmux_chip_expected_failure.hjson](hw/ip_templates/pinmux/fpv/pinmux_chip_expected_failure.hjson)
- [hw/top_darjeeling/dv/top_darjeeling_sim_cfgs.hjson](hw/top_darjeeling/dv/top_darjeeling_sim_cfgs.hjson)
- [hw/top_darjeeling/ip_autogen/clkmgr/dv/env/seq_lib/clkmgr_common_vseq.sv](hw/top_darjeeling/ip_autogen/clkmgr/dv/env/seq_lib/clkmgr_common_vseq.sv)
- [hw/top_darjeeling/lint/chip_darjeeling_asic.waiver](hw/top_darjeeling/lint/chip_darjeeling_asic.waiver)
- [hw/top_darjeeling/lint/top_darjeeling.vbl](hw/top_darjeeling/lint/top_darjeeling.vbl)
- [hw/top_darjeeling/lint/top_darjeeling.waiver](hw/top_darjeeling/lint/top_darjeeling.waiver)
- [hw/top_darjeeling/lint/top_darjeeling_dv_lint_cfgs.hjson](hw/top_darjeeling/lint/top_darjeeling_dv_lint_cfgs.hjson)
- [hw/top_darjeeling/lint/top_darjeeling_lint_cfgs.hjson](hw/top_darjeeling/lint/top_darjeeling_lint_cfgs.hjson)
- [hw/top_darjeeling/rtl/pad_orient_pkg.sv](hw/top_darjeeling/rtl/pad_orient_pkg.sv)
- [hw/top_earlgrey/dv/tb/chip_hier_macros.svh](hw/top_earlgrey/dv/tb/chip_hier_macros.svh)
- [hw/top_earlgrey/dv/tb/tb.sv](hw/top_earlgrey/dv/tb/tb.sv)
- [hw/top_earlgrey/dv/top_earlgrey_sim_cfgs.hjson](hw/top_earlgrey/dv/top_earlgrey_sim_cfgs.hjson)
- [hw/top_earlgrey/formal/after_load_tcl/otbn.tcl](hw/top_earlgrey/formal/after_load_tcl/otbn.tcl)
- [hw/top_earlgrey/formal/top_earlgrey_fpv_ip_cfgs.hjson](hw/top_earlgrey/formal/top_earlgrey_fpv_ip_cfgs.hjson)
- [hw/top_earlgrey/formal/top_earlgrey_fpv_sec_cm_cfgs.hjson](hw/top_earlgrey/formal/top_earlgrey_fpv_sec_cm_cfgs.hjson)
- [hw/top_earlgrey/ip/BUILD](hw/top_earlgrey/ip/BUILD)
- [hw/top_earlgrey/lint/chip_earlgrey_asic.waiver](hw/top_earlgrey/lint/chip_earlgrey_asic.waiver)
- [hw/top_earlgrey/lint/top_earlgrey.vbl](hw/top_earlgrey/lint/top_earlgrey.vbl)
- [hw/top_earlgrey/lint/top_earlgrey.waiver](hw/top_earlgrey/lint/top_earlgrey.waiver)
- [hw/top_earlgrey/lint/top_earlgrey_dv_lint_cfgs.hjson](hw/top_earlgrey/lint/top_earlgrey_dv_lint_cfgs.hjson)
- [hw/top_earlgrey/lint/top_earlgrey_fpv_lint_cfgs.hjson](hw/top_earlgrey/lint/top_earlgrey_fpv_lint_cfgs.hjson)
- [hw/top_earlgrey/lint/top_earlgrey_lint_cfgs.hjson](hw/top_earlgrey/lint/top_earlgrey_lint_cfgs.hjson)
- [hw/top_englishbreakfast/lint/top_englishbreakfast.vbl](hw/top_englishbreakfast/lint/top_englishbreakfast.vbl)
- [hw/top_englishbreakfast/lint/top_englishbreakfast.waiver](hw/top_englishbreakfast/lint/top_englishbreakfast.waiver)
- [util/site/blocks.json](util/site/blocks.json)
- [util/site/fetch_block_stats.py](util/site/fetch_block_stats.py)

</details>



## Purpose and Scope

This page details the static analysis, formal property verification (FPV), clock/reset domain crossing (CDC/RDC), and synthesis flows used across OpenTitan hardware designs (such as `top_earlgrey` and `top_darjeeling`). It covers how RTL linting is configured and batched via `dvsim` and FuseSoC, how waivers manage structural warnings, how JasperGold is driven for formal verification, and how synthesis environments are set up.

---

## 1. RTL Linting and Waiver Infrastructure

OpenTitan enforces strict RTL linting rules across all IP blocks and top-level designs. Lint regressions are managed via `dvsim` configurations (`_lint_cfgs.hjson`) that invoke lint tools for individual IPs and full chip assemblies.

When structural constructs (such as dedicated reset trees, scan multiplexers, or multi-driven analog pads) trigger lint errors, explicit waivers are maintained in per-top waiver files (`.waiver`).

### Lint Configuration Architecture

```mermaid
graph TD
    A["Top-Level Lint Config <br/> top_earlgrey_lint_cfgs.hjson"] -->|Imports| B["Common Project Config <br/> common_project_cfg.hjson"]
    A -->|Imports| C["Tool Lint Config <br/> common_lint_cfg.hjson"]
    A -->|Executes IP Batch| D["FuseSoC Cores <br/> lowrisc:ip:aes, lowrisc:ip:kmac"]
    E["Waiver File <br/> top_earlgrey.waiver"] -->|Suppresses| F["Lint Violations <br/> RESET_MUX, CLOCK_MUX"]
    
    subgraph "Code Entity Space"
      D
      E
      A
    end
```
*Sources: [hw/top_earlgrey/lint/top_earlgrey_lint_cfgs.hjson:1-35](), [hw/top_darjeeling/lint/top_darjeeling.waiver:1-25]()*

### Waiver Management Example
Waiver files use regular expressions to selectively mask intentional design patterns, such as dedicated reset routing or clock multiplexers:
* Reset multiplexers driven by specific primitives are waived in `top_darjeeling.waiver` [hw/top_darjeeling/lint/top_darjeeling.waiver:11-14]().
* Scan reset utilization and multi-driven pins connected to the Analog Sensor Top (AST) are handled via explicit rules in `chip_earlgrey_asic.waiver` [hw/top_earlgrey/lint/chip_earlgrey_asic.waiver:7-10]().

Sources:
- `hw/top_darjeeling/lint/top_darjeeling.waiver`
- `hw/top_darjeeling/lint/top_darjeeling_lint_cfgs.hjson`
- `hw/top_earlgrey/lint/top_earlgrey.waiver`
- `hw/top_earlgrey/lint/chip_earlgrey_asic.waiver`

---

## 2. Formal Property Verification (FPV) and JasperGold Flows

Formal verification in OpenTitan relies on JasperGold-driven flows configured via Tcl scripts and HJSON task descriptors. The primary FPV script (`hw/formal/tools/jaspergold/fpv.tcl`) handles design analysis, blackboxing of primitive macro blocks, clock/reset definition, and assertion evaluation.

### Formal Verification Pipeline

```mermaid
graph TD
    A["FPV HJSON Config <br/> top_earlgrey_fpv_ip_cfgs.hjson"] -->|Invokes| B["JasperGold Tcl Driver <br/> fpv.tcl"]
    B -->|Defines Analysis| C["Analyze Phase <br/> analyze -sv09 +define+FPV_ON"]
    C -->|Blackboxes Primitives| D["Blackbox Targets <br/> prim_ram_1p, prim_count"]
    B -->|Elaborates Top| E["Elaboration <br/> elaborate -top $env(DUT_TOP)"]
    E -->|Binds Clocks/Resets| F["Clock and Reset Setup <br/> clock clk_i -both_edges"]
    F -->|Evaluates SVA| G["Assertion / FPV Engine <br/> JasperGold Proof Tasks"]

    subgraph "Code Entity Space"
      B
      C
      E
    end
```
*Sources: [hw/formal/tools/jaspergold/fpv.tcl:30-105]()*, [hw/top_earlgrey/formal/top_earlgrey_fpv_ip_cfgs.hjson]()

### Key FPV Script Mechanics
* **Blackboxing Countermeasures**: When executing security countermeasure verification (`FpvSecCm`), primitives such as `prim_count`, `prim_double_lfsr`, `prim_onehot_check`, and memory wrappers (`prim_ram_1p`, `prim_ram_1p_scr`) are blackboxed to simplify state spaces [hw/formal/tools/jaspergold/fpv.tcl:43-54]().
* **Clock and Reset Expressions**: Distinct DUTs configure their multi-clock environments within `fpv.tcl`. For instance, `pinmux` defines dual clocks (`clk_i` and `clk_aon_i`) and combined active-low resets (`!rst_ni !rst_aon_ni !rst_sys_ni`) [hw/formal/tools/jaspergold/fpv.tcl:135-140]().

Sources:
- `hw/formal/tools/jaspergold/fpv.tcl`
- `hw/top_earlgrey/formal/top_earlgrey_fpv_ip_cfgs.hjson`

---

## 3. Clock Domain Crossing (CDC) and Reset Domain Crossing (RDC) Flows

OpenTitan uses dedicated synchronization primitives to safely pass control and data signals across asynchronous clock and reset boundaries.
* **Synchronizer Primitives**: Components like `prim_flop_2sync` and `prim_sync_reqack` handle multi-flop synchronization.
* **Waivers for Crossings**: Crossings that are structurally guaranteed by handshake protocols or static configuration are documented via lint and CDC waiver rules (e.g., `RESET_MUX`, `CLOCK_MUX`, and `MULTI_DRIVEN` rules found in top-level waiver files).

Sources:
- `hw/top_darjeeling/lint/top_darjeeling.waiver`
- `hw/top_earlgrey/lint/top_earlgrey.waiver`

---

## 4. Synthesis Setup

Synthesis flows target both FPGA evaluation boards (such as CW310/CW340 via Vivado) and ASIC netlists. The synthesis infrastructure integrates automatically generated top-level packages, pin mappings from HJSON definitions, and timing constraints (SDC/XDC).

Sources:
- `hw/formal/tools/jaspergold/synthesis_optimized.tcl`

---

