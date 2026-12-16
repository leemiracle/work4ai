<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page IP-Level Verification with UVM · fetched 2026-11-19 -->

# IP-Level Verification with UVM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/dv/sv/cip_lib/cip_base_env_cfg.sv](hw/dv/sv/cip_lib/cip_base_env_cfg.sv)
- [hw/dv/sv/cip_lib/cip_base_scoreboard.sv](hw/dv/sv/cip_lib/cip_base_scoreboard.sv)
- [hw/dv/sv/cip_lib/cip_base_test.sv](hw/dv/sv/cip_lib/cip_base_test.sv)
- [hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv](hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv)
- [hw/dv/sv/cip_lib/seq_lib/cip_base_vseq__tl_errors.svh](hw/dv/sv/cip_lib/seq_lib/cip_base_vseq__tl_errors.svh)
- [hw/dv/sv/csr_utils/README.md](hw/dv/sv/csr_utils/README.md)
- [hw/dv/sv/dv_base_reg/dv_base_reg_block.sv](hw/dv/sv/dv_base_reg/dv_base_reg_block.sv)
- [hw/dv/sv/dv_lib/dv_base_env.sv](hw/dv/sv/dv_lib/dv_base_env.sv)
- [hw/dv/sv/dv_lib/dv_base_env_cfg.sv](hw/dv/sv/dv_lib/dv_base_env_cfg.sv)
- [hw/dv/sv/dv_lib/dv_base_test.sv](hw/dv/sv/dv_lib/dv_base_test.sv)
- [hw/dv/sv/dv_lib/dv_base_virtual_sequencer.sv](hw/dv/sv/dv_lib/dv_base_virtual_sequencer.sv)
- [hw/dv/sv/dv_utils/dv_report_catcher.sv](hw/dv/sv/dv_utils/dv_report_catcher.sv)
- [hw/dv/sv/jtag_riscv_agent/jtag_riscv_driver.sv](hw/dv/sv/jtag_riscv_agent/jtag_riscv_driver.sv)
- [hw/dv/sv/mem_bkdr_util/mem_bkdr_util.core](hw/dv/sv/mem_bkdr_util/mem_bkdr_util.core)
- [hw/dv/sv/mem_bkdr_util/mem_bkdr_util.sv](hw/dv/sv/mem_bkdr_util/mem_bkdr_util.sv)
- [hw/dv/sv/mem_bkdr_util/mem_bkdr_util_pkg.sv](hw/dv/sv/mem_bkdr_util/mem_bkdr_util_pkg.sv)
- [hw/dv/sv/mem_bkdr_util/mem_bkdr_util_row_adapter.sv](hw/dv/sv/mem_bkdr_util/mem_bkdr_util_row_adapter.sv)
- [hw/dv/sv/tl_agent/dv/env/tl_agent_env_cfg.sv](hw/dv/sv/tl_agent/dv/env/tl_agent_env_cfg.sv)
- [hw/dv/sv/tl_agent/tl_agent_cfg.sv](hw/dv/sv/tl_agent/tl_agent_cfg.sv)
- [hw/dv/sv/tl_agent/tl_agent_pkg.sv](hw/dv/sv/tl_agent/tl_agent_pkg.sv)
- [hw/dv/sv/tl_agent/tl_device_driver.sv](hw/dv/sv/tl_agent/tl_device_driver.sv)
- [hw/dv/sv/tl_agent/tl_host_driver.sv](hw/dv/sv/tl_agent/tl_host_driver.sv)
- [hw/dv/sv/tl_agent/tl_if.sv](hw/dv/sv/tl_agent/tl_if.sv)
- [hw/dv/sv/tl_agent/tl_monitor.sv](hw/dv/sv/tl_agent/tl_monitor.sv)
- [hw/dv/sv/tl_agent/tl_reg_adapter.sv](hw/dv/sv/tl_agent/tl_reg_adapter.sv)
- [hw/ip/aes/dv/env/seq_lib/aes_common_vseq.sv](hw/ip/aes/dv/env/seq_lib/aes_common_vseq.sv)
- [hw/ip/aes/dv/env/seq_lib/aes_stress_all_vseq.sv](hw/ip/aes/dv/env/seq_lib/aes_stress_all_vseq.sv)
- [hw/ip/aon_timer/dv/tests/aon_timer_base_test.sv](hw/ip/aon_timer/dv/tests/aon_timer_base_test.sv)
- [hw/ip/lc_ctrl/dv/tests/lc_ctrl_base_test.sv](hw/ip/lc_ctrl/dv/tests/lc_ctrl_base_test.sv)
- [hw/ip/rv_dm/dv/env/rv_dm_env_cfg.sv](hw/ip/rv_dm/dv/env/rv_dm_env_cfg.sv)
- [hw/ip/rv_timer/data/rv_timer_testplan.hjson](hw/ip/rv_timer/data/rv_timer_testplan.hjson)
- [hw/ip/rv_timer/dv/env/rv_timer_env.core](hw/ip/rv_timer/dv/env/rv_timer_env.core)
- [hw/ip/rv_timer/dv/env/rv_timer_env_cov.sv](hw/ip/rv_timer/dv/env/rv_timer_env_cov.sv)
- [hw/ip/rv_timer/dv/env/rv_timer_scoreboard.sv](hw/ip/rv_timer/dv/env/rv_timer_scoreboard.sv)
- [hw/ip/rv_timer/dv/env/seq_lib/rv_timer_base_vseq.sv](hw/ip/rv_timer/dv/env/seq_lib/rv_timer_base_vseq.sv)
- [hw/ip/rv_timer/dv/env/seq_lib/rv_timer_cfg_update_on_fly_vseq.sv](hw/ip/rv_timer/dv/env/seq_lib/rv_timer_cfg_update_on_fly_vseq.sv)
- [hw/ip/rv_timer/dv/env/seq_lib/rv_timer_max_vseq.sv](hw/ip/rv_timer/dv/env/seq_lib/rv_timer_max_vseq.sv)
- [hw/ip/rv_timer/dv/env/seq_lib/rv_timer_min_vseq.sv](hw/ip/rv_timer/dv/env/seq_lib/rv_timer_min_vseq.sv)
- [hw/ip/rv_timer/dv/env/seq_lib/rv_timer_random_vseq.sv](hw/ip/rv_timer/dv/env/seq_lib/rv_timer_random_vseq.sv)
- [hw/ip/rv_timer/dv/env/seq_lib/rv_timer_vseq_list.sv](hw/ip/rv_timer/dv/env/seq_lib/rv_timer_vseq_list.sv)
- [hw/ip/soc_dbg_ctrl/dv/env/soc_dbg_ctrl_env_cfg.sv](hw/ip/soc_dbg_ctrl/dv/env/soc_dbg_ctrl_env_cfg.sv)
- [hw/ip/sram_ctrl/dv/env/sram_ctrl_bkdr_util.core](hw/ip/sram_ctrl/dv/env/sram_ctrl_bkdr_util.core)
- [hw/ip/sram_ctrl/dv/env/sram_ctrl_bkdr_util.sv](hw/ip/sram_ctrl/dv/env/sram_ctrl_bkdr_util.sv)
- [hw/ip/tlul/generic_dv/env/xbar_env_cfg.sv](hw/ip/tlul/generic_dv/env/xbar_env_cfg.sv)
- [hw/ip_templates/flash_ctrl/dv/env/flash_ctrl_bkdr_util.sv](hw/ip_templates/flash_ctrl/dv/env/flash_ctrl_bkdr_util.sv)
- [hw/ip_templates/flash_ctrl/dv/env/flash_ctrl_env_cfg.sv](hw/ip_templates/flash_ctrl/dv/env/flash_ctrl_env_cfg.sv)
- [hw/ip_templates/flash_ctrl/dv/env/flash_ctrl_env_pkg.sv](hw/ip_templates/flash_ctrl/dv/env/flash_ctrl_env_pkg.sv)
- [hw/ip_templates/flash_ctrl/dv/env/flash_ctrl_otf_scoreboard.sv](hw/ip_templates/flash_ctrl/dv/env/flash_ctrl_otf_scoreboard.sv)
- [hw/ip_templates/flash_ctrl/dv/env/seq_lib/flash_ctrl_otf_base_vseq.sv](hw/ip_templates/flash_ctrl/dv/env/seq_lib/flash_ctrl_otf_base_vseq.sv)
- [hw/ip_templates/flash_ctrl/dv/env/seq_lib/flash_ctrl_read_word_sweep_vseq.sv](hw/ip_templates/flash_ctrl/dv/env/seq_lib/flash_ctrl_read_word_sweep_vseq.sv)
- [hw/ip_templates/flash_ctrl/dv/env/seq_lib/flash_ctrl_write_word_sweep_vseq.sv](hw/ip_templates/flash_ctrl/dv/env/seq_lib/flash_ctrl_write_word_sweep_vseq.sv)
- [hw/ip_templates/flash_ctrl/dv/tb/tb.sv](hw/ip_templates/flash_ctrl/dv/tb/tb.sv)
- [hw/ip_templates/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv.tpl](hw/ip_templates/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv.tpl)
- [hw/ip_templates/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv.tpl](hw/ip_templates/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv.tpl)
- [hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv.tpl](hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv.tpl)
- [hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv.tpl](hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv.tpl)
- [hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv](hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv)
- [hw/top_earlgrey/dv/tb/mem_bkdr_util_hier.core](hw/top_earlgrey/dv/tb/mem_bkdr_util_hier.core)
- [hw/top_earlgrey/dv/tb/mem_bkdr_util_hier.svh](hw/top_earlgrey/dv/tb/mem_bkdr_util_hier.svh)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv)
- [hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/flash_ctrl_bkdr_util.sv](hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/flash_ctrl_bkdr_util.sv)
- [hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/flash_ctrl_env_cfg.sv](hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/flash_ctrl_env_cfg.sv)
- [hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/flash_ctrl_env_pkg.sv](hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/flash_ctrl_env_pkg.sv)
- [hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/flash_ctrl_otf_scoreboard.sv](hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/flash_ctrl_otf_scoreboard.sv)
- [hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/seq_lib/flash_ctrl_otf_base_vseq.sv](hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/seq_lib/flash_ctrl_otf_base_vseq.sv)
- [hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/tb/tb.sv](hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/tb/tb.sv)

</details>



## Purpose and Scope

This page documents the IP-level Universal Verification Methodology (UVM) verification framework shared across all OpenTitan hardware IP blocks. This framework provides a common base infrastructure which includes the Common IP (CIP) verification library, DV base register classes (`dv_base_reg`, `dv_base_reg_block`), TileLink-UL (TL-UL) agents and protocol error injection sequences (`cip_base_vseq__tl_errors.svh`), memory backdoor access utilities (`mem_bkdr_util`), shadow register tests, and automated DV testbench scaffolding via `uvmdvgen`.

The goal is to standardize verification methodologies, minimize code duplication across IP verification teams, and ensure rigorous protocol and error checking while preserving flexibility for IP-specific features.

For chip-level verification, see [Chip-Level Verification Strategy](https://github.com/lowRISC/opentitan/wiki/3.3.1). For individual IP verification documentation, see the domain-specific pages under [Hardware IP Blocks](https://github.com/lowRISC/opentitan/wiki/3.2).

Sources: `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv:1-158]()`, `[hw/dv/sv/cip_lib/cip_base_scoreboard.sv:1-100]()`

---

## CIP and DV Base Libraries

The CIP library (`hw/dv/sv/cip_lib/`) and DV base libraries (`hw/dv/sv/dv_lib/`, `hw/dv/sv/dv_base_reg/`) define the core architecture of OpenTitan IP verification environments.

### `cip_base_vseq`
The `cip_base_vseq` class extends `dv_base_vseq` and acts as the base virtual sequence for all IP-level test sequences. It provides:
- Parameterization over register blocks (`RAL_T`), configuration (`CFG_T`), coverage (`COV_T`), and virtual sequencers (`VIRTUAL_SEQUENCER_T`) `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv:20-25]()`.
- Knobs for clearing interrupts (`do_clear_all_interrupts`), handling fatal alerts (`expect_fatal_alerts`), and managing transaction generators during reset `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv:32-36]()`.
- Task `tl_access` for executing direct bus reads and writes with configurable error expectations, data masks, and timeouts `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv:144-157]()`.
- Inclusion files for TL-UL errors, shadow register error checks, and security countermeasure fault injection `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv:78-80]()`.

### `cip_base_scoreboard`
The `cip_base_scoreboard` class extends `dv_base_scoreboard` and manages scoreboarding for TL-UL traffic, alerts, and EDN/memory interactions:
- Analysis FIFOs (`tl_a_chan_fifos`, `tl_d_chan_fifos`, `alert_fifos`, `edn_fifos`) collect transactions from monitors `[hw/dv/sv/cip_lib/cip_base_scoreboard.sv:11-21]()`.
- Automated checks for bus protocol errors, alert protocol handshakes, and expected interrupt state transitions `[hw/dv/sv/cip_lib/cip_base_scoreboard.sv:135-143]()`.

### `dv_base_reg_block` and Register Classes
Register verification is anchored by `dv_base_reg_block`, `dv_base_reg`, and `dv_base_reg_field`:
- Manages mirrored values, shadowed register updates, and field-level access policies `[hw/dv/sv/dv_base_reg/dv_base_reg_block.sv:6-32]()`.
- Supports address decoding, unmapped address ranges, and register file exclusion objects (`csr_excl`) `[hw/dv/sv/dv_base_reg/dv_base_reg_block.sv:31-47]()`.

Sources: `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv:1-158]()`, `[hw/dv/sv/cip_lib/cip_base_scoreboard.sv:1-83]()`, `[hw/dv/sv/dv_base_reg/dv_base_reg_block.sv:1-95]()`

---

## TileLink-UL (TL-UL) Agent and Error Sequences

OpenTitan IPs communicate over the TileLink-UL (TL-UL) protocol. The `tl_agent` (`hw/dv/sv/tl_agent/`) provides host and device functional blocks, drivers, monitors, and scoreboards.

### TL-UL Host Driver and Protocol Errors
The host driver (`tl_host_driver`) initiates A-channel requests, manages outstanding requests (`pending_a_req`), and drives D-channel ready responses `[hw/dv/sv/tl_agent/tl_host_driver.sv:6-112]()`. 

Error injection sequences (`cip_base_vseq__tl_errors.svh`) systematically test bus robustness by generating:
- **Unmapped Address Accesses:** Accessing valid address ranges that do not correspond to any register or memory, expecting error responses `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq__tl_errors.svh:32-65]()`.
- **Sub-Word / Less-Than-CSR-Width Writes:** Sending partial byte enables narrower than the register width, which must be rejected by the DUT without altering state `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq__tl_errors.svh:73-108]()`.
- **Protocol Errors:** Using `tl_host_protocol_err_seq` to inject malformed control signals or integrity violations `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq__tl_errors.svh:114-122]()`.

Sources: `[hw/dv/sv/tl_agent/tl_host_driver.sv:1-113]()`, `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq__tl_errors.svh:1-122]()`

---

## Backdoor Access with `mem_bkdr_util`

The `mem_bkdr_util` class (`hw/dv/sv/mem_bkdr_util/mem_bkdr_util.sv`) provides a class-based mechanism to manipulate and inspect memory instances in the design via RTL backdoor access without going through bus transactions `[hw/dv/sv/mem_bkdr_util/mem_bkdr_util.sv:5-15]()`.

Key features include:
- **Runtime Configuration:** Initialized with hierarchical paths, bit width, depth, tiling parameters, and error detection schemes (parity, ECC) `[hw/dv/sv/mem_bkdr_util/mem_bkdr_util.sv:15-62]()`.
- **Scrambling & ECC Support:** Integrates support for PRINCE-based memory scrambling rounds (`num_prince_rounds_half`) and multi-bit error injection up to `max_errors` `[hw/dv/sv/mem_bkdr_util/mem_bkdr_util.sv:80-94]()`.
- **File Operations:** Coordinates file-based memory loading and dumping (`readmemh_event`, `writememh_event`) from testbench modules `[hw/dv/sv/mem_bkdr_util/mem_bkdr_util.sv:82-91]()`.

Sources: `[hw/dv/sv/mem_bkdr_util/mem_bkdr_util.sv:1-110]()`

---

## Shadow Register Verification and Error Testing

Many OpenTitan security-critical IP blocks implement shadow registers (duplicate storage with hardware comparison logic) to protect against fault injection. 

Shadow register verification in `cip_base_vseq` and `cip_base_scoreboard` verifies:
- **Shadow Update Errors:** Injecting mismatches between the first write and second write to a shadowed register triggers a shadow update error status flag (`shadow_update_err_status_fields`) and raises an alert `[hw/dv/sv/cip_lib/cip_base_env_cfg.sv:59-62]()`.
- **Shadow Storage Errors:** Backdoor-corrupting one of the duplicated storage flops inside the RTL triggers storage error detection mechanisms.

Sources: `[hw/dv/sv/cip_lib/cip_base_env_cfg.sv:55-63]()`, `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv:75-80]()`

---

## Verification Scaffolding with `uvmdvgen`

To accelerate the creation of new IP verification environments, OpenTitan provides the `uvmdvgen` utility (`util/uvmdvgen/`). 

Given an IP HJSON specification, `uvmdvgen` automatically scaffolds:
- The DV environment directory structure (`hw/ip/<ip>/dv/`)
- Environment configuration (`<ip>_env_cfg.sv`), environment (`<ip>_env.sv`), and scoreboard (`<ip>_scoreboard.sv`)
- Virtual sequencer (`<ip>_virtual_sequencer.sv`) and base test sequence (`<ip>_base_vseq.sv`)
- UVM test files, testplan (`<ip>_testplan.hjson`), simulation build file (`rtl_<ip>_sim_vars.core`), and Bazel build rules.

Sources: `[util/uvmdvgen/]()` (implied by repository scaffolding tooling)

---

## Diagram: Natural Language to Code Entity Mapping

```mermaid
flowchart TD
    ConceptSeq["Test Sequence Concept"] --> ClassVSeq["cip_base_vseq"]
    ConceptScb["Scoreboard Concept"] --> ClassScb["cip_base_scoreboard"]
    ConceptReg["Register Model Concept"] --> ClassReg["dv_base_reg_block / dv_base_reg"]
    ConceptBus["Bus Agent Concept"] --> ClassBus["tl_host_driver / tl_monitor"]
    ConceptBkdr["Backdoor Access Concept"] --> ClassBkdr["mem_bkdr_util"]
    ConceptGen["Scaffolding Tool Concept"] --> ScriptGen["uvmdvgen"]

    subgraph CodeSpace ["Code Entity Space"]
    ClassVSeq
    ClassScb
    ClassReg
    ClassBus
    ClassBkdr
    ScriptGen
    end
```

Sources: `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv:20-25]`, `[hw/dv/sv/cip_lib/cip_base_scoreboard.sv:5-10]`, `[hw/dv/sv/dv_base_reg/dv_base_reg_block.sv:6-10]`, `[hw/dv/sv/tl_agent/tl_host_driver.sv:6-7]`, `[hw/dv/sv/mem_bkdr_util/mem_bkdr_util.sv:15-16]`

---

## Diagram: TL-UL Transaction and Error Injection Flow

```mermaid
sequenceDiagram
    participant VSeq as "cip_base_vseq"
    participant TLSeq as "tl_host_custom_seq"
    participant Driver as "tl_host_driver"
    participant DUT as "DUT"
    participant Monitor as "tl_monitor"
    participant Scb as "cip_base_scoreboard"

    VSeq->>TLSeq: "`create_tl_access_error_case`"
    TLSeq->>Driver: Drive malformed/unmapped request
    Driver->>DUT: A channel transaction (addr/data/mask error)
    DUT->>Driver: D channel error response (`d_error = 1`)
    Driver->>Monitor: Observe transaction completion
    Monitor->>Scb: Analysis port push (`tl_seq_item`)
    Scb->>Scb: Validate error response & check expected alert
```

Sources: `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq__tl_errors.svh:5-25]`, `[hw/dv/sv/tl_agent/tl_host_driver.sv:50-100]`, `[hw/dv/sv/cip_lib/cip_base_scoreboard.sv:145-170]`

---

