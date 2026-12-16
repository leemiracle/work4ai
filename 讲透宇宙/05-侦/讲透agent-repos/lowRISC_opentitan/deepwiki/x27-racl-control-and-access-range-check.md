<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page RACL Control and Access Range Check · fetched 2026-11-19 -->

# RACL Control and Access Range Check

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/i2c/rtl/i2c_reg_top.sv](hw/ip/i2c/rtl/i2c_reg_top.sv)
- [hw/ip/mbx/rtl/mbx_soc_reg_top.sv](hw/ip/mbx/rtl/mbx_soc_reg_top.sv)
- [hw/ip/prim/lint/prim_racl_error_arb.waiver](hw/ip/prim/lint/prim_racl_error_arb.waiver)
- [hw/ip/prim/prim_racl_error_arb.core](hw/ip/prim/prim_racl_error_arb.core)
- [hw/ip/racl_ctrl/dv/env/racl_ctrl_base_env.core](hw/ip/racl_ctrl/dv/env/racl_ctrl_base_env.core)
- [hw/ip/racl_ctrl/dv/env/racl_ctrl_base_env_cfg.sv](hw/ip/racl_ctrl/dv/env/racl_ctrl_base_env_cfg.sv)
- [hw/ip/racl_ctrl/dv/env/racl_ctrl_base_env_pkg.sv](hw/ip/racl_ctrl/dv/env/racl_ctrl_base_env_pkg.sv)
- [hw/ip/racl_ctrl/dv/env/racl_ctrl_env.sv](hw/ip/racl_ctrl/dv/env/racl_ctrl_env.sv)
- [hw/ip/racl_ctrl/dv/env/racl_ctrl_env_cov.sv](hw/ip/racl_ctrl/dv/env/racl_ctrl_env_cov.sv)
- [hw/ip/racl_ctrl/dv/env/racl_ctrl_env_wrapper_cfg.sv](hw/ip/racl_ctrl/dv/env/racl_ctrl_env_wrapper_cfg.sv)
- [hw/ip/racl_ctrl/dv/env/racl_ctrl_error_arb_predictor.sv](hw/ip/racl_ctrl/dv/env/racl_ctrl_error_arb_predictor.sv)
- [hw/ip/racl_ctrl/dv/env/racl_ctrl_policies_if.sv](hw/ip/racl_ctrl/dv/env/racl_ctrl_policies_if.sv)
- [hw/ip/racl_ctrl/dv/env/racl_ctrl_reg_window.sv](hw/ip/racl_ctrl/dv/env/racl_ctrl_reg_window.sv)
- [hw/ip/racl_ctrl/dv/env/racl_ctrl_scoreboard.sv](hw/ip/racl_ctrl/dv/env/racl_ctrl_scoreboard.sv)
- [hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_agent.core](hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_agent.core)
- [hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_agent.sv](hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_agent.sv)
- [hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_agent_cfg.sv](hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_agent_cfg.sv)
- [hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_agent_pkg.sv](hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_agent_pkg.sv)
- [hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_driver.sv](hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_driver.sv)
- [hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_if.sv](hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_if.sv)
- [hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_item.sv](hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_item.sv)
- [hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_monitor.sv](hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_monitor.sv)
- [hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_sequencer.sv](hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_sequencer.sv)
- [hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_vec_driver_item.sv](hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_vec_driver_item.sv)
- [hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_vec_item.sv](hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_vec_item.sv)
- [hw/ip/racl_ctrl/dv/env/seq_lib/racl_ctrl_base_vseq.sv](hw/ip/racl_ctrl/dv/env/seq_lib/racl_ctrl_base_vseq.sv)
- [hw/ip/racl_ctrl/dv/env/seq_lib/racl_ctrl_smoke_vseq.sv](hw/ip/racl_ctrl/dv/env/seq_lib/racl_ctrl_smoke_vseq.sv)
- [hw/ip/racl_ctrl/dv/tests/racl_ctrl_base_test.sv](hw/ip/racl_ctrl/dv/tests/racl_ctrl_base_test.sv)
- [hw/ip/racl_ctrl/dv/tests/racl_ctrl_test.core](hw/ip/racl_ctrl/dv/tests/racl_ctrl_test.core)
- [hw/ip/racl_ctrl/dv/tests/racl_ctrl_test_pkg.sv](hw/ip/racl_ctrl/dv/tests/racl_ctrl_test_pkg.sv)
- [hw/ip/spi_device/rtl/spi_device_reg_top.sv](hw/ip/spi_device/rtl/spi_device_reg_top.sv)
- [hw/ip/spi_host/rtl/spi_host_reg_top.sv](hw/ip/spi_host/rtl/spi_host_reg_top.sv)
- [hw/ip/sram_ctrl/rtl/sram_ctrl_regs_reg_top.sv](hw/ip/sram_ctrl/rtl/sram_ctrl_regs_reg_top.sv)
- [hw/ip/uart/rtl/uart_reg_top.sv](hw/ip/uart/rtl/uart_reg_top.sv)
- [hw/ip_templates/ac_range_check/data/ac_range_check.hjson.tpl](hw/ip_templates/ac_range_check/data/ac_range_check.hjson.tpl)
- [hw/ip_templates/ac_range_check/data/ac_range_check_testplan.hjson](hw/ip_templates/ac_range_check/data/ac_range_check_testplan.hjson)
- [hw/ip_templates/ac_range_check/dv/README.md.tpl](hw/ip_templates/ac_range_check/dv/README.md.tpl)
- [hw/ip_templates/ac_range_check/dv/ac_range_check_sim.core.tpl](hw/ip_templates/ac_range_check/dv/ac_range_check_sim.core.tpl)
- [hw/ip_templates/ac_range_check/dv/ac_range_check_sim_cfg.hjson.tpl](hw/ip_templates/ac_range_check/dv/ac_range_check_sim_cfg.hjson.tpl)
- [hw/ip_templates/ac_range_check/dv/doc/tb.svg](hw/ip_templates/ac_range_check/dv/doc/tb.svg)
- [hw/ip_templates/ac_range_check/dv/env/ac_range_check_env.core.tpl](hw/ip_templates/ac_range_check/dv/env/ac_range_check_env.core.tpl)
- [hw/ip_templates/ac_range_check/dv/env/ac_range_check_env_pkg.sv.tpl](hw/ip_templates/ac_range_check/dv/env/ac_range_check_env_pkg.sv.tpl)
- [hw/ip_templates/ac_range_check/dv/sva/ac_range_check_sva.core.tpl](hw/ip_templates/ac_range_check/dv/sva/ac_range_check_sva.core.tpl)
- [hw/ip_templates/ac_range_check/dv/tb/tb.sv.tpl](hw/ip_templates/ac_range_check/dv/tb/tb.sv.tpl)
- [hw/ip_templates/ac_range_check/dv/tests/ac_range_check_test.core.tpl](hw/ip_templates/ac_range_check/dv/tests/ac_range_check_test.core.tpl)
- [hw/ip_templates/ac_range_check/rtl/ac_range_check.sv.tpl](hw/ip_templates/ac_range_check/rtl/ac_range_check.sv.tpl)
- [hw/ip_templates/racl_ctrl/data/racl_ctrl.hjson.tpl](hw/ip_templates/racl_ctrl/data/racl_ctrl.hjson.tpl)
- [hw/ip_templates/racl_ctrl/data/racl_ctrl.tpldesc.hjson](hw/ip_templates/racl_ctrl/data/racl_ctrl.tpldesc.hjson)
- [hw/ip_templates/racl_ctrl/doc/interfaces.md.tpl](hw/ip_templates/racl_ctrl/doc/interfaces.md.tpl)
- [hw/ip_templates/racl_ctrl/doc/registers.md.tpl](hw/ip_templates/racl_ctrl/doc/registers.md.tpl)
- [hw/ip_templates/racl_ctrl/dv/racl_ctrl_sim.core.tpl](hw/ip_templates/racl_ctrl/dv/racl_ctrl_sim.core.tpl)
- [hw/ip_templates/racl_ctrl/dv/tb.sv.tpl](hw/ip_templates/racl_ctrl/dv/tb.sv.tpl)
- [hw/ip_templates/racl_ctrl/lint/racl_ctrl.waiver.tpl](hw/ip_templates/racl_ctrl/lint/racl_ctrl.waiver.tpl)
- [hw/ip_templates/racl_ctrl/racl_ctrl.core.tpl](hw/ip_templates/racl_ctrl/racl_ctrl.core.tpl)
- [hw/ip_templates/racl_ctrl/rtl/racl_ctrl.sv.tpl](hw/ip_templates/racl_ctrl/rtl/racl_ctrl.sv.tpl)
- [hw/top_darjeeling/ip_autogen/ac_range_check/data/ac_range_check.hjson](hw/top_darjeeling/ip_autogen/ac_range_check/data/ac_range_check.hjson)
- [hw/top_darjeeling/ip_autogen/ac_range_check/data/ac_range_check_testplan.hjson](hw/top_darjeeling/ip_autogen/ac_range_check/data/ac_range_check_testplan.hjson)
- [hw/top_darjeeling/ip_autogen/ac_range_check/doc/interfaces.md](hw/top_darjeeling/ip_autogen/ac_range_check/doc/interfaces.md)
- [hw/top_darjeeling/ip_autogen/ac_range_check/doc/registers.md](hw/top_darjeeling/ip_autogen/ac_range_check/doc/registers.md)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/README.md](hw/top_darjeeling/ip_autogen/ac_range_check/dv/README.md)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/ac_range_check_sim_cfg.hjson](hw/top_darjeeling/ip_autogen/ac_range_check/dv/ac_range_check_sim_cfg.hjson)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/doc/tb.svg](hw/top_darjeeling/ip_autogen/ac_range_check/dv/doc/tb.svg)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_env.core](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_env.core)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_env.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_env.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_env_cfg.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_env_cfg.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_env_cov.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_env_cov.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_env_pkg.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_env_pkg.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_predictor.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_predictor.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_scoreboard.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_scoreboard.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_virtual_sequencer.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_virtual_sequencer.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_base_vseq.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_base_vseq.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_bypass_vseq.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_bypass_vseq.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_common_vseq.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_common_vseq.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_lock_range_vseq.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_lock_range_vseq.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_smoke_vseq.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_smoke_vseq.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_stress_all_vseq.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_stress_all_vseq.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_vseq_list.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_vseq_list.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/tb/tb.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/tb/tb.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/tests/ac_range_check_base_test.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/tests/ac_range_check_base_test.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/rtl/ac_range_check.sv](hw/top_darjeeling/ip_autogen/ac_range_check/rtl/ac_range_check.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/rtl/ac_range_check_reg_pkg.sv](hw/top_darjeeling/ip_autogen/ac_range_check/rtl/ac_range_check_reg_pkg.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/rtl/ac_range_check_reg_top.sv](hw/top_darjeeling/ip_autogen/ac_range_check/rtl/ac_range_check_reg_top.sv)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/data/racl_ctrl.hjson](hw/top_darjeeling/ip_autogen/racl_ctrl/data/racl_ctrl.hjson)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/data/top_darjeeling_racl_ctrl.ipconfig.hjson](hw/top_darjeeling/ip_autogen/racl_ctrl/data/top_darjeeling_racl_ctrl.ipconfig.hjson)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/doc/registers.md](hw/top_darjeeling/ip_autogen/racl_ctrl/doc/registers.md)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/dv/racl_ctrl_sim.core](hw/top_darjeeling/ip_autogen/racl_ctrl/dv/racl_ctrl_sim.core)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/dv/tb.sv](hw/top_darjeeling/ip_autogen/racl_ctrl/dv/tb.sv)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/lint/racl_ctrl.waiver](hw/top_darjeeling/ip_autogen/racl_ctrl/lint/racl_ctrl.waiver)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/racl_ctrl.core](hw/top_darjeeling/ip_autogen/racl_ctrl/racl_ctrl.core)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl.sv](hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl.sv)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl_reg_pkg.sv](hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl_reg_pkg.sv)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl_reg_top.sv](hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl_reg_top.sv)
- [hw/top_darjeeling/rtl/autogen/top_racl_pkg.sv](hw/top_darjeeling/rtl/autogen/top_racl_pkg.sv)
- [hw/top_earlgrey/rtl/autogen/top_racl_pkg.sv](hw/top_earlgrey/rtl/autogen/top_racl_pkg.sv)
- [hw/top_englishbreakfast/rtl/autogen/top_racl_pkg.sv](hw/top_englishbreakfast/rtl/autogen/top_racl_pkg.sv)
- [util/raclgen.py](util/raclgen.py)
- [util/raclgen/lib.py](util/raclgen/lib.py)
- [util/reggen/reg_top.sv.tpl](util/reggen/reg_top.sv.tpl)
- [util/topgen/templates/top_racl_pkg.sv.tpl](util/topgen/templates/top_racl_pkg.sv.tpl)
- [util/topgen/templates/toplevel_racl_pkg.sv.tpl](util/topgen/templates/toplevel_racl_pkg.sv.tpl)
- [util/topgen/templates/toplevel_racl_pkg_parameters.tpl](util/topgen/templates/toplevel_racl_pkg_parameters.tpl)

</details>



## Purpose and Scope
This document details the Register Access Control List (RACL) subsystem within OpenTitan, covering RACL policy generation via `raclgen` and `top_racl_pkg`, the `racl_ctrl` IP template and its verification environment, and the `ac_range_check` IP block along with its scoreboard. RACL enforces granular, role-based read and write permissions across system registers and address ranges in complex multi-master SoC architectures such as Earl Grey and Darjeeling.

---

## 1. RACL Policy Generation (`raclgen` & `top_racl_pkg`)

RACL configurations are defined via HJSON files specifying system roles, groups, policies, and address/register mappings. The `util/raclgen/lib.py` module parses and validates these configurations, asserting policy constraints and computing default permission bitmasks [util/raclgen/lib.py:79-145]().

The top-level RACL package template `util/topgen/templates/toplevel_racl_pkg.sv.tpl` processes these parsed configurations to generate SystemVerilog packages (`top_${topcfg["name"]}_racl_pkg`) containing policy definitions, role vectors, and register mapping metadata for each IP instance [util/topgen/templates/toplevel_racl_pkg.sv.tpl:7-49]().

```mermaid
graph TD
    A["Top-level HJSON Config"] --> B["util/raclgen.py"]
    B --> C["util/raclgen/lib.py: parse_racl_config"]
    C --> D["util/raclgen/lib.py: parse_racl_mapping"]
    D --> E["util/topgen/templates/toplevel_racl_pkg.sv.tpl"]
    E --> F["top_darjeeling/rtl/autogen/top_racl_pkg.sv"]

    subgraph "Code Entity Space"
        C
        D
        E
        F
    end

    Sources: util/raclgen/lib.py:79-145, util/topgen/templates/toplevel_racl_pkg.sv.tpl:7-49
```

Sources: util/raclgen/lib.py:79-145, util/topgen/templates/toplevel_racl_pkg.sv.tpl:7-49

---

## 2. `racl_ctrl` IP Template and DV Environment

### Hardware Implementation
The `racl_ctrl` IP template (`hw/ip_templates/racl_ctrl/rtl/racl_ctrl.sv.tpl`, instantiated at `hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl.sv`) implements the live RACL policy configuration registers (`POLICY_*`) and broadcasts the active policy vector (`racl_policies_o`) to all subscribing IPs [hw/ip_templates/racl_ctrl/rtl/racl_ctrl.sv.tpl:7-34]().

Policies are assigned from register fields and concatenated into a unified policy vector [hw/ip_templates/racl_ctrl/rtl/racl_ctrl.sv.tpl:115-138](). Errors from internal and external subscribing IPs are gathered and arbitrated using `prim_racl_error_arb` [hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl.sv:122-154]().

### DV Environment & Scoreboard
The verification environment for `racl_ctrl` utilizes `racl_ctrl_scoreboard` (`hw/ip/racl_ctrl/dv/env/racl_ctrl_scoreboard.sv`) and `racl_ctrl_base_vseq` (`hw/ip/racl_ctrl/dv/env/seq_lib/racl_ctrl_base_vseq.sv`) [hw/ip/racl_ctrl/dv/env/racl_ctrl_scoreboard.sv:5-10](), [hw/ip/racl_ctrl/dv/env/seq_lib/racl_ctrl_base_vseq.sv:5-10](). 

The base virtual sequence periodically inspects and clears error logs via backdoor peeking and register transactions (`clear_error_log`) [hw/ip/racl_ctrl/dv/env/seq_lib/racl_ctrl_base_vseq.sv:101-163]().

```mermaid
graph TD
    A["racl_ctrl_base_vseq"] --> B["racl_ctrl_scoreboard"]
    B --> C["racl_ctrl_error_arb_predictor"]
    D["hw/ip_templates/racl_ctrl/rtl/racl_ctrl.sv.tpl"] --> E["hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl.sv"]
    E --> F["prim_racl_error_arb"]

    subgraph "Code Entity Space"
        A
        B
        C
        E
        F
    end

    Sources: hw/ip_templates/racl_ctrl/rtl/racl_ctrl.sv.tpl:7-34, hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl.sv:122-154, hw/ip/racl_ctrl/dv/env/racl_ctrl_scoreboard.sv:5-10
```

Sources: hw/ip_templates/racl_ctrl/rtl/racl_ctrl.sv.tpl:7-34, hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl.sv:122-154, hw/ip/racl_ctrl/dv/env/racl_ctrl_scoreboard.sv:5-10, hw/ip/racl_ctrl/dv/env/seq_lib/racl_ctrl_base_vseq.sv:101-163

---

## 3. Access Range Check (`ac_range_check`) IP and Scoreboard

### Hardware Implementation
The `ac_range_check` IP (`hw/ip_templates/ac_range_check/rtl/ac_range_check.sv.tpl`, instantiated at `hw/top_darjeeling/ip_autogen/ac_range_check/rtl/ac_range_check.sv`) validates incoming TL-UL requests against configurable address ranges, RACL permissions, and instruction/data access types [hw/ip_templates/ac_range_check/rtl/ac_range_check.sv.tpl:7-42]().

The module extracts the RACL role from the TL-UL user bits (`ctn_tl_h2d_i.a_user.rsvd`) using `top_racl_pkg::tlul_extract_racl_role_bits` [hw/ip_templates/ac_range_check/rtl/ac_range_check.sv.tpl:123-134]() and evaluates whether the access is a read, write, or execute operation [hw/ip_templates/ac_range_check/rtl/ac_range_check.sv.tpl:140-147](). Blocked requests can trigger TL-UL error responses (`RangeCheckErrorRsp`) or drop writes and return zero-padded reads.

### DV Environment & Scoreboard
The `ac_range_check` scoreboard (`hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_scoreboard.sv`) manages expected filtered A-channel and unfiltered D-channel transactions against actual monitored traffic [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_scoreboard.sv:5-55](). The run phase forks verification threads to process FIFOs and compare responses (`tl_filt_wait_and_compare`, `tl_unfilt_wait_and_compare`) [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_scoreboard.sv:85-126]().

```mermaid
graph TD
    A["ac_range_check_scoreboard"] --> B["ac_range_check_predictor"]
    B --> C["tl_filt_wait_and_compare"]
    B --> D["tl_unfilt_wait_and_compare"]
    E["hw/ip_templates/ac_range_check/rtl/ac_range_check.sv.tpl"] --> F["hw/top_darjeeling/ip_autogen/ac_range_check/rtl/ac_range_check.sv"]

    subgraph "Code Entity Space"
        A
        B
        C
        D
        F
    end

    Sources: hw/ip_templates/ac_range_check/rtl/ac_range_check.sv.tpl:7-42, hw/top_darjeeling/ip_autogen/ac_range_check/rtl/ac_range_check.sv:123-147, hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_scoreboard.sv:5-126
```

Sources: hw/ip_templates/ac_range_check/rtl/ac_range_check.sv.tpl:7-42, hw/top_darjeeling/ip_autogen/ac_range_check/rtl/ac_range_check.sv:123-147, hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_scoreboard.sv:5-126

---

