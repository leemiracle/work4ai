<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page Key Manager DPE · fetched 2026-11-19 -->

# Key Manager DPE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/keymgr_dpe/BUILD](hw/ip/keymgr_dpe/BUILD)
- [hw/ip/keymgr_dpe/README.md](hw/ip/keymgr_dpe/README.md)
- [hw/ip/keymgr_dpe/data/BUILD](hw/ip/keymgr_dpe/data/BUILD)
- [hw/ip/keymgr_dpe/data/keymgr_dpe.hjson](hw/ip/keymgr_dpe/data/keymgr_dpe.hjson)
- [hw/ip/keymgr_dpe/data/keymgr_dpe_sec_cm_testplan.hjson](hw/ip/keymgr_dpe/data/keymgr_dpe_sec_cm_testplan.hjson)
- [hw/ip/keymgr_dpe/data/keymgr_dpe_testplan.hjson](hw/ip/keymgr_dpe/data/keymgr_dpe_testplan.hjson)
- [hw/ip/keymgr_dpe/doc/checklist.md](hw/ip/keymgr_dpe/doc/checklist.md)
- [hw/ip/keymgr_dpe/doc/interfaces.md](hw/ip/keymgr_dpe/doc/interfaces.md)
- [hw/ip/keymgr_dpe/doc/keymgr_dpe_diagram.svg](hw/ip/keymgr_dpe/doc/keymgr_dpe_diagram.svg)
- [hw/ip/keymgr_dpe/doc/programmers_guide.md](hw/ip/keymgr_dpe/doc/programmers_guide.md)
- [hw/ip/keymgr_dpe/doc/registers.md](hw/ip/keymgr_dpe/doc/registers.md)
- [hw/ip/keymgr_dpe/doc/theory_of_operation.md](hw/ip/keymgr_dpe/doc/theory_of_operation.md)
- [hw/ip/keymgr_dpe/dv/cov/keymgr_dpe_cov_bind.sv](hw/ip/keymgr_dpe/dv/cov/keymgr_dpe_cov_bind.sv)
- [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_ctrl_if.sv](hw/ip/keymgr_dpe/dv/env/keymgr_dpe_ctrl_if.sv)
- [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_env.core](hw/ip/keymgr_dpe/dv/env/keymgr_dpe_env.core)
- [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_env.sv](hw/ip/keymgr_dpe/dv/env/keymgr_dpe_env.sv)
- [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_env_cfg.sv](hw/ip/keymgr_dpe/dv/env/keymgr_dpe_env_cfg.sv)
- [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_env_cov.sv](hw/ip/keymgr_dpe/dv/env/keymgr_dpe_env_cov.sv)
- [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_env_pkg.sv](hw/ip/keymgr_dpe/dv/env/keymgr_dpe_env_pkg.sv)
- [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_if.sv](hw/ip/keymgr_dpe/dv/env/keymgr_dpe_if.sv)
- [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_scoreboard.sv](hw/ip/keymgr_dpe/dv/env/keymgr_dpe_scoreboard.sv)
- [hw/ip/keymgr_dpe/dv/env/seq_lib/keymgr_dpe_base_vseq.sv](hw/ip/keymgr_dpe/dv/env/seq_lib/keymgr_dpe_base_vseq.sv)
- [hw/ip/keymgr_dpe/dv/env/seq_lib/keymgr_dpe_smoke_vseq.sv](hw/ip/keymgr_dpe/dv/env/seq_lib/keymgr_dpe_smoke_vseq.sv)
- [hw/ip/keymgr_dpe/dv/env/seq_lib/keymgr_dpe_vseq_list.sv](hw/ip/keymgr_dpe/dv/env/seq_lib/keymgr_dpe_vseq_list.sv)
- [hw/ip/keymgr_dpe/dv/sva/keymgr_dpe_bind.sv](hw/ip/keymgr_dpe/dv/sva/keymgr_dpe_bind.sv)
- [hw/ip/keymgr_dpe/dv/tb.sv](hw/ip/keymgr_dpe/dv/tb.sv)
- [hw/ip/keymgr_dpe/keymgr_dpe_pkg.core](hw/ip/keymgr_dpe/keymgr_dpe_pkg.core)
- [hw/ip/keymgr_dpe/lint/keymgr_dpe.vlt](hw/ip/keymgr_dpe/lint/keymgr_dpe.vlt)
- [hw/ip/keymgr_dpe/lint/keymgr_dpe.waiver](hw/ip/keymgr_dpe/lint/keymgr_dpe.waiver)
- [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv](hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv)
- [hw/ip/keymgr_dpe/rtl/keymgr_dpe_cfg_en.sv](hw/ip/keymgr_dpe/rtl/keymgr_dpe_cfg_en.sv)
- [hw/ip/keymgr_dpe/rtl/keymgr_dpe_ctrl.sv](hw/ip/keymgr_dpe/rtl/keymgr_dpe_ctrl.sv)
- [hw/ip/keymgr_dpe/rtl/keymgr_dpe_op_state_ctrl.sv](hw/ip/keymgr_dpe/rtl/keymgr_dpe_op_state_ctrl.sv)
- [hw/ip/keymgr_dpe/rtl/keymgr_dpe_pkg.sv](hw/ip/keymgr_dpe/rtl/keymgr_dpe_pkg.sv)
- [hw/ip/keymgr_dpe/rtl/keymgr_dpe_reg_pkg.sv](hw/ip/keymgr_dpe/rtl/keymgr_dpe_reg_pkg.sv)
- [hw/ip/keymgr_dpe/rtl/keymgr_dpe_reg_top.sv](hw/ip/keymgr_dpe/rtl/keymgr_dpe_reg_top.sv)
- [hw/ip/otp_ctrl/rtl/otp_ctrl_pkg.sv](hw/ip/otp_ctrl/rtl/otp_ctrl_pkg.sv)
- [sw/device/lib/crypto/drivers/keymgr_dpe.c](sw/device/lib/crypto/drivers/keymgr_dpe.c)
- [sw/device/lib/crypto/drivers/keymgr_dpe.h](sw/device/lib/crypto/drivers/keymgr_dpe.h)
- [sw/device/lib/crypto/drivers/keymgr_dpe_test.c](sw/device/lib/crypto/drivers/keymgr_dpe_test.c)
- [sw/device/lib/dif/dif_keymgr_dpe.c](sw/device/lib/dif/dif_keymgr_dpe.c)
- [sw/device/lib/dif/dif_keymgr_dpe.h](sw/device/lib/dif/dif_keymgr_dpe.h)
- [sw/device/lib/dif/dif_keymgr_dpe_unittest.cc](sw/device/lib/dif/dif_keymgr_dpe_unittest.cc)
- [sw/device/silicon_creator/lib/BUILD](sw/device/silicon_creator/lib/BUILD)
- [sw/device/silicon_creator/lib/drivers/BUILD](sw/device/silicon_creator/lib/drivers/BUILD)
- [sw/device/silicon_creator/lib/drivers/keymgr_dpe.c](sw/device/silicon_creator/lib/drivers/keymgr_dpe.c)
- [sw/device/silicon_creator/lib/drivers/keymgr_dpe.h](sw/device/silicon_creator/lib/drivers/keymgr_dpe.h)
- [sw/device/silicon_creator/lib/drivers/keymgr_dpe_functest.c](sw/device/silicon_creator/lib/drivers/keymgr_dpe_functest.c)
- [sw/device/silicon_creator/lib/drivers/keymgr_dpe_unittest.cc](sw/device/silicon_creator/lib/drivers/keymgr_dpe_unittest.cc)
- [sw/device/silicon_creator/lib/drivers/pwrmgr.c](sw/device/silicon_creator/lib/drivers/pwrmgr.c)
- [sw/device/silicon_creator/lib/drivers/pwrmgr.h](sw/device/silicon_creator/lib/drivers/pwrmgr.h)
- [sw/device/silicon_creator/lib/sigverify/BUILD](sw/device/silicon_creator/lib/sigverify/BUILD)
- [sw/device/silicon_creator/rom/BUILD](sw/device/silicon_creator/rom/BUILD)
- [sw/device/silicon_creator/rom/rom.c](sw/device/silicon_creator/rom/rom.c)
- [sw/device/silicon_creator/rom/rom_state.c](sw/device/silicon_creator/rom/rom_state.c)
- [sw/device/silicon_creator/rom/rom_state.h](sw/device/silicon_creator/rom/rom_state.h)
- [sw/device/silicon_creator/rom_ext/imm_section/BUILD](sw/device/silicon_creator/rom_ext/imm_section/BUILD)
- [sw/device/silicon_creator/rom_ext/imm_section/defs.bzl](sw/device/silicon_creator/rom_ext/imm_section/defs.bzl)
- [sw/device/silicon_creator/rom_ext/imm_section/e2e/exec_env/BUILD](sw/device/silicon_creator/rom_ext/imm_section/e2e/exec_env/BUILD)
- [sw/device/silicon_creator/rom_ext/imm_section/e2e/exec_env/env_independent_test.py](sw/device/silicon_creator/rom_ext/imm_section/e2e/exec_env/env_independent_test.py)
- [sw/device/silicon_creator/rom_ext/imm_section/imm_section.c](sw/device/silicon_creator/rom_ext/imm_section/imm_section.c)
- [sw/device/silicon_creator/rom_ext/imm_section/imm_section.h](sw/device/silicon_creator/rom_ext/imm_section/imm_section.h)
- [sw/device/silicon_creator/rom_ext/imm_section/imm_section_common.ld](sw/device/silicon_creator/rom_ext/imm_section/imm_section_common.ld)
- [sw/device/silicon_creator/rom_ext/imm_section/imm_section_epmp.h](sw/device/silicon_creator/rom_ext/imm_section/imm_section_epmp.h)
- [sw/device/silicon_creator/rom_ext/imm_section/imm_section_start.S](sw/device/silicon_creator/rom_ext/imm_section/imm_section_start.S)
- [sw/device/silicon_creator/rom_ext/imm_section/imm_section_version.h](sw/device/silicon_creator/rom_ext/imm_section/imm_section_version.h)
- [sw/device/silicon_creator/rom_ext/imm_section/imm_section_version_def.c](sw/device/silicon_creator/rom_ext/imm_section/imm_section_version_def.c)
- [sw/device/silicon_creator/rom_ext/imm_section/utils.bzl](sw/device/silicon_creator/rom_ext/imm_section/utils.bzl)

</details>



This page describes the Key Manager DPE (`keymgr_dpe`) hardware IP block: its RTL structure, key slot model, working state machine, KMAC-based and OTBN-based key derivation, sideload key interfaces, OTP/ROM_CTRL inputs, register interface, and UVM verification environment.

For information about the software-facing cryptographic driver that talks to this block, see [4.2.1](). For the DICE certificate chain that consumes the keys produced here, see [4.3.2]().

---

## Purpose and Scope

`keymgr_dpe` is the core hardware block for the **DICE Protection Environment (DPE)**, a TCG standard for managing hierarchically-derived cryptographic contexts across boot stages [hw/ip/keymgr_dpe/data/keymgr_dpe.hjson:9-11](). It maintains up to `NumInstHwSlot` independent key slots [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:32](), each associated with a boot stage, policy, and secret key material. Software and hardware consumers can derive versioned child keys from any valid slot by invoking KMAC- or OTBN-based key derivation.

Sources: [hw/ip/keymgr_dpe/data/keymgr_dpe.hjson:8-11](), [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:32]()

---

## RTL Module Hierarchy

The top-level module is implemented in `keymgr_dpe` [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:10](). It instantiates several submodules to handle register access, control logic, entropy, and external interfaces.

Title: Top-Level Module Hierarchy bridging System Architecture to Code Entities

```mermaid
graph TD
  subgraph NaturalLanguage["System Architecture"]
    TopBlock["Key Manager DPE Top"]
    RegBlock["Register File Top"]
    CtrlBlock["Main Controller FSM"]
  end

  subgraph CodeSpace["Code Entities"]
    keymgr_dpe["keymgr_dpe\n(hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv)"]
    u_reg["keymgr_dpe_reg_top\n(hw/ip/keymgr_dpe/rtl/keymgr_dpe_reg_top.sv)"]
    u_ctrl["keymgr_dpe_ctrl\n(hw/ip/keymgr_dpe/rtl/keymgr_dpe_ctrl.sv)"]
    u_reseed_ctrl["keymgr_reseed_ctrl\n(hw/ip/keymgr/rtl/keymgr_reseed_ctrl.sv)"]
    u_lfsr["prim_lfsr\n(hw/ip/prim/rtl/prim_lfsr.sv)"]
  end

  TopBlock --> keymgr_dpe
  RegBlock --> u_reg
  CtrlBlock --> u_ctrl

  keymgr_dpe --> u_reg
  keymgr_dpe --> u_ctrl
  keymgr_dpe --> u_reseed_ctrl
  keymgr_dpe --> u_lfsr
```

Sources: [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:10](), [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:171](), [hw/ip/keymgr_dpe/rtl/keymgr_dpe_ctrl.sv:10]()

---

## External Interfaces

`keymgr_dpe` communicates with the SoC bus, cryptographic accelerators, and lifecycle controllers via well-defined interface ports.

**Signals at `keymgr_dpe` Port**

| Signal | Direction | Package / Type | Description |
|---|---|---|---|
| `tl_i / tl_o` | in/out | `tlul_pkg` | TL-UL register bus [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:47-48]() |
| `lc_keymgr_en_i` | in | `lc_ctrl_pkg::lc_tx_t` | Lifecycle enable multibit signal [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:73]() |
| `lc_keymgr_div_i` | in | `lc_ctrl_pkg::lc_keymgr_div_t` | Lifecycle key manager diversification value [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:74]() |
| `creator_root_key_i` | in | `keymgr_dpe_creator_root_key_t` | Creator root key shares [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:75]() |
| `secondary_root_key_i` | in | `keymgr_dpe_creator_root_key_t` | Secondary root key shares [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:76]() |
| `device_id_i` | in | `keymgr_dpe_device_id_t` | OTP device identifier [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:79]() |
| `rom_digest_i` | in | `rom_ctrl_pkg::keymgr_data_t` | ROM digests from ROM controller [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:87]() |
| `edn_o / edn_i` | out/in | `edn_pkg` | EDN entropy interface [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:83-84]() |
| `kmac_app_o / kmac_app_i` | out/in | `kmac_pkg::app_req/rsp_t` | KMAC KDF application interface [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:57-58]() |
| `aes_key_o` | out | `hw_key_req_t` | AES sideload key output [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:51]() |
| `kmac_key_o` | out | `hw_key_req_t` | KMAC sideload key output [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:52]() |
| `hmac_key_o` | out | `wide_hw_key_req_t` | HMAC sideload key output [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:53]() |
| `otbn_key_o` | out | `wide_hw_key_req_t` | OTBN sideload key output [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:54]() |

Sources: [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:39-93](), [hw/ip/keymgr_dpe/data/keymgr_dpe.hjson:31-162]()

---

## Key Slot Model and Boot Stages

`keymgr_dpe` consists of `NumInstHwSlot` slots (defaulting to 4 hardware slots) [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:32](). Each slot stores a DPE context comprising a secret key, validity bit, boot stage, max key version, and key policy.

### Slot Structure

Each slot is dynamically controlled by software commands while secret keys remain protected within hardware. Software can read back metadata through the `METADATA_LOW` and `METADATA_HIGH` registers [hw/ip/keymgr_dpe/doc/theory_of_operation.md:73-75]().

### Key Policy

Each slot carries policy bits restricting advance and key generation:
- `allow_child`: If set, further advance operations can be requested from this slot [hw/ip/keymgr_dpe/doc/theory_of_operation.md:60-62]().
- `retain_parent`: If set, the parent slot remains valid after an advance call [hw/ip/keymgr_dpe/doc/theory_of_operation.md:64-65]().
- `allow_keygen`: If set, key generation operations (both software and sideload outputs) can be requested [hw/ip/keymgr_dpe/doc/theory_of_operation.md:66-67]().

Sources: [hw/ip/keymgr_dpe/rtl/keymgr_dpe_pkg.sv:10-34](), [hw/ip/keymgr_dpe/doc/theory_of_operation.md:33-77]()

---

## State Machine Implementation

The main controller `keymgr_dpe_ctrl` uses a sparse FSM (`keymgr_dpe_working_state_e`) mapped to software-visible exposed states (`keymgr_dpe_exposed_working_state_e`) [hw/ip/keymgr_dpe/rtl/keymgr_dpe_ctrl.sv:109-124]().

Title: Key Manager DPE FSM State Transitions

```mermaid
stateDiagram-v2
  [*] --> StWorkDpeReset
  StWorkDpeReset --> StWorkDpeAvailable : root_key_valid
  StWorkDpeAvailable --> StWorkDpeDisabled : disable_cmd
  StWorkDpeAvailable --> StWorkDpeDisabled : en_i == 0
  StWorkDpeDisabled --> StWorkDpeInvalid : fault_detected
  StWorkDpeAvailable --> StWorkDpeInvalid : fault_detected
```

Sources: [hw/ip/keymgr_dpe/rtl/keymgr_dpe_ctrl.sv:109-124](), [hw/ip/keymgr_dpe/rtl/keymgr_dpe_ctrl.sv:447-583]()

---

## Key Derivation via KMAC and OTBN

`keymgr_dpe` supports KDF operations using either KMAC or software running on OTBN [hw/ip/keymgr_dpe/doc/theory_of_operation.md:15-18]().

### Advance Operation

An advance operation (`OpDpeAdvance`) derives a child key from a source slot. The input message to the KDF depends on the boot stage and bound software inputs (`SoftwareBinding`, `HardwareRevisionSecret`, `DeviceIdentifier`, `RomDigests`, etc.) [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_scoreboard.sv:18-45]().

### Generate Operation

Versioned key generation (`OpDpeGenSwOut` or `OpDpeGenHwOut`) compares `max_key_version` against the requested `key_version` before triggering the KMAC transaction with salt and key IDs [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_scoreboard.sv:81-86]().

Sources: [hw/ip/keymgr_dpe/doc/theory_of_operation.md:12-25](), [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_scoreboard.sv:18-87]()

---

## Sideload Interfaces

Derived keys can be securely sideloaded to hardware accelerators without exposing them to the CPU [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:50-54]().
- **AES**: `aes_key_o` [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:51]()
- **KMAC**: `kmac_key_o` [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:52]()
- **HMAC**: `hmac_key_o` [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:53]()
- **OTBN**: `otbn_key_o` [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:54]()

Sources: [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:50-54](), [hw/ip/keymgr_dpe/doc/interfaces.md]()

---

## UVM Verification Environment and Drivers

The verification environment is located in `hw/ip/keymgr_dpe/dv/` and is built on the CIP base classes [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_scoreboard.sv:8-12]().

Title: Verification Environment and UVM Component Hierarchy

```mermaid
graph TD
  subgraph VerificationComponents["UVM Testbench Architecture"]
    tb["tb.sv\n(hw/ip/keymgr_dpe/dv/tb.sv)"]
    env["keymgr_dpe_env"]
    scb["keymgr_dpe_scoreboard\n(hw/ip/keymgr_dpe/dv/env/keymgr_dpe_scoreboard.sv)"]
    vif["keymgr_dpe_if\n(hw/ip/keymgr_dpe/dv/env/keymgr_dpe_if.sv)"]
    kmac_agent["m_kmac_agent\n(kmac_app_agent)"]
  end

  tb --> env
  env --> scb
  env --> kmac_agent
  tb --> vif
  vif -.-> scb
```

### Key Scoreboard and Virtual Sequence
- `keymgr_dpe_scoreboard`: Tracks internal key slots and predicts KDF outputs [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_scoreboard.sv:8-12]().
- `keymgr_dpe_base_vseq`: Base virtual sequence providing routines for initialization, advance, erase, and generate tests [hw/ip/keymgr_dpe/dv/env/seq_lib/keymgr_dpe_base_vseq.sv:5-188]().
- `keymgr_dpe_if`: Interface abstracting OTP, lifecycle, and EDN connections [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_if.sv:6-32]().

Sources: [hw/ip/keymgr_dpe/dv/tb.sv:5-150](), [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_scoreboard.sv:8-131](), [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_if.sv:6-110](), [hw/ip/keymgr_dpe/dv/env/seq_lib/keymgr_dpe_base_vseq.sv:5-188]()

---

