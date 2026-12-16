<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page Lifecycle Controller and OTP · fetched 2026-11-19 -->

# Lifecycle Controller and OTP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/dv/sv/cip_lib/cip_base_scoreboard.sv](hw/dv/sv/cip_lib/cip_base_scoreboard.sv)
- [hw/dv/sv/kmac_app_agent/kmac_app_if.sv](hw/dv/sv/kmac_app_agent/kmac_app_if.sv)
- [hw/ip/lc_ctrl/data/lc_ctrl.hjson](hw/ip/lc_ctrl/data/lc_ctrl.hjson)
- [hw/ip/lc_ctrl/doc/interfaces.md](hw/ip/lc_ctrl/doc/interfaces.md)
- [hw/ip/lc_ctrl/doc/lc_ctrl_function_signals_table.md](hw/ip/lc_ctrl/doc/lc_ctrl_function_signals_table.md)
- [hw/ip/lc_ctrl/doc/registers.md](hw/ip/lc_ctrl/doc/registers.md)
- [hw/ip/lc_ctrl/doc/theory_of_operation.md](hw/ip/lc_ctrl/doc/theory_of_operation.md)
- [hw/ip/lc_ctrl/dv/env/lc_ctrl_env_pkg.sv](hw/ip/lc_ctrl/dv/env/lc_ctrl_env_pkg.sv)
- [hw/ip/lc_ctrl/dv/env/lc_ctrl_if.sv](hw/ip/lc_ctrl/dv/env/lc_ctrl_if.sv)
- [hw/ip/lc_ctrl/dv/lc_ctrl_sim.core](hw/ip/lc_ctrl/dv/lc_ctrl_sim.core)
- [hw/ip/lc_ctrl/dv/sva/lc_ctrl_bind.sv](hw/ip/lc_ctrl/dv/sva/lc_ctrl_bind.sv)
- [hw/ip/lc_ctrl/dv/tb.sv](hw/ip/lc_ctrl/dv/tb.sv)
- [hw/ip/lc_ctrl/rtl/lc_ctrl.sv](hw/ip/lc_ctrl/rtl/lc_ctrl.sv)
- [hw/ip/lc_ctrl/rtl/lc_ctrl_fsm.sv](hw/ip/lc_ctrl/rtl/lc_ctrl_fsm.sv)
- [hw/ip_templates/otp_ctrl/data/otp_ctrl.hjson.tpl](hw/ip_templates/otp_ctrl/data/otp_ctrl.hjson.tpl)
- [hw/ip_templates/otp_ctrl/doc/otp_ctrl_buf_part_fsm.svg](hw/ip_templates/otp_ctrl/doc/otp_ctrl_buf_part_fsm.svg)
- [hw/ip_templates/otp_ctrl/doc/otp_ctrl_dai_fsm.svg](hw/ip_templates/otp_ctrl/doc/otp_ctrl_dai_fsm.svg)
- [hw/ip_templates/otp_ctrl/doc/otp_ctrl_digests.md.tpl](hw/ip_templates/otp_ctrl/doc/otp_ctrl_digests.md.tpl)
- [hw/ip_templates/otp_ctrl/doc/otp_ctrl_field_descriptions.md.tpl](hw/ip_templates/otp_ctrl/doc/otp_ctrl_field_descriptions.md.tpl)
- [hw/ip_templates/otp_ctrl/doc/otp_ctrl_mmap.md.tpl](hw/ip_templates/otp_ctrl/doc/otp_ctrl_mmap.md.tpl)
- [hw/ip_templates/otp_ctrl/doc/otp_ctrl_partitions.md.tpl](hw/ip_templates/otp_ctrl/doc/otp_ctrl_partitions.md.tpl)
- [hw/ip_templates/otp_ctrl/doc/otp_ctrl_unbuf_part_fsm.svg](hw/ip_templates/otp_ctrl/doc/otp_ctrl_unbuf_part_fsm.svg)
- [hw/ip_templates/otp_ctrl/doc/programmers_guide.md](hw/ip_templates/otp_ctrl/doc/programmers_guide.md)
- [hw/ip_templates/otp_ctrl/doc/theory_of_operation.md](hw/ip_templates/otp_ctrl/doc/theory_of_operation.md)
- [hw/ip_templates/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv.tpl](hw/ip_templates/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv.tpl)
- [hw/ip_templates/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv.tpl](hw/ip_templates/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv.tpl)
- [hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv.tpl](hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv.tpl)
- [hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv.tpl](hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv.tpl)
- [hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv](hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv)
- [hw/ip_templates/otp_ctrl/rtl/otp_ctrl.sv.tpl](hw/ip_templates/otp_ctrl/rtl/otp_ctrl.sv.tpl)
- [hw/ip_templates/otp_ctrl/rtl/otp_ctrl_part_pkg.sv.tpl](hw/ip_templates/otp_ctrl/rtl/otp_ctrl_part_pkg.sv.tpl)
- [hw/top_darjeeling/data/autogen/top_darjeeling.secrets.testing.gen.hjson](hw/top_darjeeling/data/autogen/top_darjeeling.secrets.testing.gen.hjson)
- [hw/top_darjeeling/data/otp/otp_ctrl_mmap.hjson](hw/top_darjeeling/data/otp/otp_ctrl_mmap.hjson)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/data/otp_ctrl.hjson](hw/top_darjeeling/ip_autogen/otp_ctrl/data/otp_ctrl.hjson)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/data/top_darjeeling_otp_ctrl.ipconfig.hjson](hw/top_darjeeling/ip_autogen/otp_ctrl/data/top_darjeeling_otp_ctrl.ipconfig.hjson)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_buf_part_fsm.svg](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_buf_part_fsm.svg)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_dai_fsm.svg](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_dai_fsm.svg)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_digests.md](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_digests.md)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_field_descriptions.md](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_field_descriptions.md)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_mmap.md](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_mmap.md)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_partitions.md](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_partitions.md)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_unbuf_part_fsm.svg](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_unbuf_part_fsm.svg)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/programmers_guide.md](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/programmers_guide.md)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/registers.md](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/registers.md)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/theory_of_operation.md](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/theory_of_operation.md)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/rtl/otp_ctrl.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/rtl/otp_ctrl.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/rtl/otp_ctrl_core_reg_top.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/rtl/otp_ctrl_core_reg_top.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/rtl/otp_ctrl_part_pkg.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/rtl/otp_ctrl_part_pkg.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/rtl/otp_ctrl_reg_pkg.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/rtl/otp_ctrl_reg_pkg.sv)
- [hw/top_darjeeling/rtl/autogen/testing/top_darjeeling_rnd_cnst_pkg.sv](hw/top_darjeeling/rtl/autogen/testing/top_darjeeling_rnd_cnst_pkg.sv)
- [hw/top_earlgrey/data/autogen/top_earlgrey.secrets.testing.gen.hjson](hw/top_earlgrey/data/autogen/top_earlgrey.secrets.testing.gen.hjson)
- [hw/top_earlgrey/data/otp/otp_ctrl_mmap.hjson](hw/top_earlgrey/data/otp/otp_ctrl_mmap.hjson)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/data/otp_ctrl.hjson](hw/top_earlgrey/ip_autogen/otp_ctrl/data/otp_ctrl.hjson)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/data/top_earlgrey_otp_ctrl.ipconfig.hjson](hw/top_earlgrey/ip_autogen/otp_ctrl/data/top_earlgrey_otp_ctrl.ipconfig.hjson)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/doc/otp_ctrl_buf_part_fsm.svg](hw/top_earlgrey/ip_autogen/otp_ctrl/doc/otp_ctrl_buf_part_fsm.svg)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/doc/otp_ctrl_digests.md](hw/top_earlgrey/ip_autogen/otp_ctrl/doc/otp_ctrl_digests.md)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/doc/otp_ctrl_field_descriptions.md](hw/top_earlgrey/ip_autogen/otp_ctrl/doc/otp_ctrl_field_descriptions.md)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/doc/otp_ctrl_mmap.md](hw/top_earlgrey/ip_autogen/otp_ctrl/doc/otp_ctrl_mmap.md)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/doc/otp_ctrl_partitions.md](hw/top_earlgrey/ip_autogen/otp_ctrl/doc/otp_ctrl_partitions.md)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/doc/programmers_guide.md](hw/top_earlgrey/ip_autogen/otp_ctrl/doc/programmers_guide.md)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/doc/registers.md](hw/top_earlgrey/ip_autogen/otp_ctrl/doc/registers.md)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/doc/theory_of_operation.md](hw/top_earlgrey/ip_autogen/otp_ctrl/doc/theory_of_operation.md)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl_core_reg_top.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl_core_reg_top.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl_part_pkg.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl_part_pkg.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl_reg_pkg.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl_reg_pkg.sv)
- [hw/top_earlgrey/rtl/autogen/testing/top_earlgrey_rnd_cnst_pkg.sv](hw/top_earlgrey/rtl/autogen/testing/top_earlgrey_rnd_cnst_pkg.sv)
- [sw/host/ot_hal/src/dif/otp_ctrl.rs](sw/host/ot_hal/src/dif/otp_ctrl.rs)
- [util/design/lib/OtpMemMap.py](util/design/lib/OtpMemMap.py)

</details>



## Purpose and Scope

The Lifecycle Controller (`lc_ctrl`) and One-Time Programmable Controller (`otp_ctrl`) form the root of trust (RoT) hardware security foundation in OpenTitan. The Lifecycle Controller manages chip lifecycle states, enforces security transitions, and broadcasts multi-bit encoded qualification signals (`lc_tx_t`) to gate access to processors, key managers, non-volatile memory (NVM/Flash), and debug infrastructure. The OTP Controller provides an abstraction layer over the proprietary OTP memory macro, managing logical partitions, ECC, scrambling, hardware digest verification, and direct access interfaces (DAI). 

This page details the RTL implementation, FSM state encodings, top-level autogenerated instances, memory mapping (`OtpMemMap.py`), and secret parameter generation pipelines.

Sources: `[hw/ip/lc_ctrl/rtl/lc_ctrl.sv](), [hw/ip/lc_ctrl/data/lc_ctrl.hjson](), [hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl.sv](), [hw/top_darjeeling/ip_otp_ctrl/data/otp_ctrl.hjson]()`

---

## 1. Lifecycle Controller (`lc_ctrl`) Architecture and FSM

The `lc_ctrl` module (`hw/ip/lc_ctrl/rtl/lc_ctrl.sv`) coordinates state transitions between manufacturing, prototyping, provisioning, and production phases. It interfaces with a JTAG TAP or TL-UL DMI interface, an OTP programming interface, and a KMAC hashing interface for secure token verification during raw unlocks [hw/ip/lc_ctrl/rtl/lc_ctrl.sv:10-126]().

### Lifecycle State Encoding and Qualification Signals
Lifecycle states are redundantly encoded using multi-bit values to prevent fault injection (FI) attacks. The controller broadcasts these encoded signals (`lc_tx_t`) across the SoC to control subsystem functionality:
* `lc_cpu_en_o`: Enables the RISC-V core (`rv_core_ibex`).
* `lc_keymgr_en_o`: Enables the Key Manager (`keymgr_dpe`).
* `lc_hw_debug_en_o`: Enables hardware debugging via RV_DM.
* `lc_escalate_en_o`: Triggers immediate system-wide wiping/scraping upon alert escalation.

```mermaid
graph TD
  subgraph "CodeEntitySpace"
    LC[lc_ctrl.sv] --> REG[lc_ctrl_reg_pkg.sv]
    LC --> ST[lc_ctrl_state_pkg.sv]
    LC --> JTAG[jtag_pkg]
    LC --> OTP_REQ[lc_otp_program_o]
    LC --> KMAC[kmac_data_o]
    LC --> BROADCAST[lc_cpu_en_o / lc_keymgr_en_o]
  end
  subgraph "NaturalLanguageSpace"
    NL_LC["Lifecycle Controller FSM"] --> NL_State["State Transition & Token Validation"]
    NL_State --> NL_Qual["Multi-bit Qualification Broadcast"]
  end
  NL_LC -.-> LC
  NL_Qual -.-> BROADCAST
```
Sources: `[hw/ip/lc_ctrl/rtl/lc_ctrl.sv](), [hw/ip/lc_ctrl/dv/tb.sv]()`

---

## 2. OTP Controller (`otp_ctrl`) Template and Autogen Instances

The OTP controller is implemented as an IP template (`hw/ip_templates/otp_ctrl/`) that is instantiated and customized per top-level design (`top_earlgrey`, `top_darjeeling`) via `topgen.py`. 

### RTL Structure and Data Flow
The top-level instance (`otp_ctrl.sv`) receives configuration parameters, bus interfaces (`core_tl_i`), power manager requests (`pwr_otp_i`), lifecycle programming requests (`lc_otp_program_i`), and scrambling key requests [hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl.sv:10-96]().

```mermaid
graph TD
  subgraph "CodeEntitySpace"
    TOP[otp_ctrl.sv] --> MACRO[otp_ctrl_macro]
    TOP --> PART[otp_ctrl_part_pkg.sv]
    TOP --> REG[otp_ctrl_reg_pkg.sv]
    TOP --> EDN[edn_o / edn_i]
    TOP --> SLAD[sram_otp_key_i / nvm_otp_key_i]
  end
  subgraph "NaturalLanguageSpace"
    NL_OTP["OTP Controller IP Template"] --> NL_Map["Partition Buffering & Scrambling"]
    NL_Map --> NL_Dai["Direct Access Interface & Background Checks"]
  end
  NL_OTP -.-> TOP
  NL_Dai -.-> MACRO
```
Sources: `[hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl.sv](), [hw/top_earlgrey/ip_autogen/otp_ctrl/data/otp_ctrl.hjson]()`

---

## 3. OTP Memory Map and Python Generation (`OtpMemMap.py`)

The memory map of the OTP array is governed by `util/design/lib/OtpMemMap.py`, which parses the partition specifications in `otp_ctrl_mmap.hjson` [hw/top_earlgrey/data/otp/otp_ctrl_mmap.hjson](). 

### Partition Structure
An OTP memory map is partitioned into logically isolated regions with specific access controls:
* **Vendor Test (`VENDOR_TEST`)**: Unbuffered partition for manufacturing smoke checks.
* **Creator Software Config (`CREATOR_SW_CFG`)**: Stores AST configurations, ROM execution parameters, and signature verification flags.
* **Owner Software Config (`OWNER_SW_CFG`)**: Stores owner boot policy and lifecycle parameters.
* **Secret Partitions (`SECRET0`, `SECRET1`, `SECRET2`, `SECRET3`)**: Scrambled partitions containing key material for SRAM, NVM, and OTBN.
* **Lifecycle Partition (`LIFE_CYCLE`)**: Manages lifecycle transition state and transition counters (`LC_STATE` and `LC_CNT`).

Sources: `[util/design/lib/OtpMemMap.py](), [hw/top_earlgrey/data/otp/otp_ctrl_mmap.hjson]()`

---

## 4. Image Generation and Secrets HJSON

Compile-time secrets and pseudo-random constants are injected into the top-level design via autogenerated HJSON files such as `top_earlgrey.secrets.testing.gen.hjson` [hw/top_earlgrey/data/autogen/top_earlgrey.secrets.testing.gen.hjson:1-27]().

### Parameters and Seeds
The topgen pipeline (`util/topgen.py`) consumes the chip specification and outputs random constants for scrambling keys (`RndCnstScrmblKey0`, `RndCnstScrmblKey1`), digest constants (`RndCnstDigestConst0`), and initial vectors [hw/top_earlgrey/data/autogen/top_earlgrey.secrets.testing.gen.hjson:74-142]():

```json
{
  seed:
  {
    topgen_seed: { seed_mode: testing, value: 29644012399843606761155865046213904595566399179946856377972331600428548641958 }
    otp_img_seed: { seed_mode: testing, value: 52408960416235844780753299194502148156786072650816676092165912261205302331741 }
  }
  module:
  [
    {
      name: otp_ctrl
      param_list:
      [
        {
          name: RndCnstScrmblKey0
          default: 0xf9089cf2787c6c14b7d1a6c0618e831f
        }
      ]
    }
  ]
}
```
Sources: `[hw/top_earlgrey/data/autogen/top_earlgrey.secrets.testing.gen.hjson:1-125]()`

---

