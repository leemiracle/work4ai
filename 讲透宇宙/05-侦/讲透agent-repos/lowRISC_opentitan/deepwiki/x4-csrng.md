<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page CSRNG · fetched 2026-11-19 -->

# CSRNG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/dv/sv/csrng_agent/csrng_agent.sv](hw/dv/sv/csrng_agent/csrng_agent.sv)
- [hw/dv/sv/csrng_agent/csrng_agent_cfg.sv](hw/dv/sv/csrng_agent/csrng_agent_cfg.sv)
- [hw/dv/sv/csrng_agent/csrng_if.sv](hw/dv/sv/csrng_agent/csrng_if.sv)
- [hw/dv/sv/csrng_agent/csrng_item.sv](hw/dv/sv/csrng_agent/csrng_item.sv)
- [hw/dv/sv/csrng_agent/csrng_monitor.sv](hw/dv/sv/csrng_agent/csrng_monitor.sv)
- [hw/dv/sv/csrng_agent/csrng_sequencer.sv](hw/dv/sv/csrng_agent/csrng_sequencer.sv)
- [hw/ip/csrng/data/csrng.hjson](hw/ip/csrng/data/csrng.hjson)
- [hw/ip/csrng/data/csrng_sec_cm_testplan.hjson](hw/ip/csrng/data/csrng_sec_cm_testplan.hjson)
- [hw/ip/csrng/data/csrng_testplan.hjson](hw/ip/csrng/data/csrng_testplan.hjson)
- [hw/ip/csrng/doc/interfaces.md](hw/ip/csrng/doc/interfaces.md)
- [hw/ip/csrng/doc/registers.md](hw/ip/csrng/doc/registers.md)
- [hw/ip/csrng/dv/README.md](hw/ip/csrng/dv/README.md)
- [hw/ip/csrng/dv/cov/csrng_cov_if.sv](hw/ip/csrng/dv/cov/csrng_cov_if.sv)
- [hw/ip/csrng/dv/env/csrng_env.sv](hw/ip/csrng/dv/env/csrng_env.sv)
- [hw/ip/csrng/dv/env/csrng_env_cfg.sv](hw/ip/csrng/dv/env/csrng_env_cfg.sv)
- [hw/ip/csrng/dv/env/csrng_env_pkg.sv](hw/ip/csrng/dv/env/csrng_env_pkg.sv)
- [hw/ip/csrng/dv/env/csrng_path_if.sv](hw/ip/csrng/dv/env/csrng_path_if.sv)
- [hw/ip/csrng/dv/env/csrng_scoreboard.sv](hw/ip/csrng/dv/env/csrng_scoreboard.sv)
- [hw/ip/csrng/dv/env/csrng_virtual_sequencer.sv](hw/ip/csrng/dv/env/csrng_virtual_sequencer.sv)
- [hw/ip/csrng/dv/env/seq_lib/csrng_alert_vseq.sv](hw/ip/csrng/dv/env/seq_lib/csrng_alert_vseq.sv)
- [hw/ip/csrng/dv/env/seq_lib/csrng_base_vseq.sv](hw/ip/csrng/dv/env/seq_lib/csrng_base_vseq.sv)
- [hw/ip/csrng/dv/env/seq_lib/csrng_cmds_vseq.sv](hw/ip/csrng/dv/env/seq_lib/csrng_cmds_vseq.sv)
- [hw/ip/csrng/dv/env/seq_lib/csrng_err_vseq.sv](hw/ip/csrng/dv/env/seq_lib/csrng_err_vseq.sv)
- [hw/ip/csrng/dv/env/seq_lib/csrng_intr_vseq.sv](hw/ip/csrng/dv/env/seq_lib/csrng_intr_vseq.sv)
- [hw/ip/csrng/dv/env/seq_lib/csrng_regwen_vseq.sv](hw/ip/csrng/dv/env/seq_lib/csrng_regwen_vseq.sv)
- [hw/ip/csrng/dv/env/seq_lib/csrng_smoke_vseq.sv](hw/ip/csrng/dv/env/seq_lib/csrng_smoke_vseq.sv)
- [hw/ip/csrng/dv/tb.sv](hw/ip/csrng/dv/tb.sv)
- [hw/ip/csrng/rtl/csrng.sv](hw/ip/csrng/rtl/csrng.sv)
- [hw/ip/csrng/rtl/csrng_block_encrypt.sv](hw/ip/csrng/rtl/csrng_block_encrypt.sv)
- [hw/ip/csrng/rtl/csrng_cmd_stage.sv](hw/ip/csrng/rtl/csrng_cmd_stage.sv)
- [hw/ip/csrng/rtl/csrng_core.sv](hw/ip/csrng/rtl/csrng_core.sv)
- [hw/ip/csrng/rtl/csrng_pkg.sv](hw/ip/csrng/rtl/csrng_pkg.sv)
- [hw/ip/csrng/rtl/csrng_reg_pkg.sv](hw/ip/csrng/rtl/csrng_reg_pkg.sv)
- [hw/ip/csrng/rtl/csrng_reg_top.sv](hw/ip/csrng/rtl/csrng_reg_top.sv)
- [hw/ip/csrng/rtl/csrng_state_db.sv](hw/ip/csrng/rtl/csrng_state_db.sv)
- [sw/device/lib/dif/dif_csrng.c](sw/device/lib/dif/dif_csrng.c)
- [sw/device/lib/dif/dif_csrng.h](sw/device/lib/dif/dif_csrng.h)

</details>



## Overview

This page describes the Cryptographically Secure Random Number Generator (CSRNG) IP block in OpenTitan. It covers the CTR_DRBG construction, application interfaces for hardware and software consumers, the internal command processing pipeline, state storage, the DIF software API, and the UVM verification environment.

CSRNG sits between the Entropy Source (see [3.2.3]()) and entropy consumers such as the two Entropy Distribution Networks (EDN). It is a single shared hardware block implemented by `csrng_core.sv` that maintains independent DRBG state per client application. For information about how EDN distributes random bits to peripherals, see [3.2]().

Sources: [hw/ip/csrng/data/csrng.hjson:4-11](), [hw/ip/csrng/rtl/csrng_core.sv:27-34]()

---

## CTR_DRBG Construction

CSRNG implements the CTR_DRBG construction as specified in NIST SP 800-90A Rev1, using AES-256 as the underlying block cipher. It targets compliance with NIST SP 800-90C and BSI AIS31.

Key algorithm parameters, defined in [hw/ip/csrng/rtl/csrng_pkg.sv:15-23]():

| Parameter | Value | Description |
|---|---|---|
| `BlkLen` | 128 bits | Block size (AES output, also size of working variable V) |
| `KeyLen` | 256 bits | AES key length |
| `SeedLen` | 384 bits | Seed length = `BlkLen + KeyLen` |
| `CtrLen` | 32 bits | Counter field width fed into the cipher |
| `RsCtrWidth` | 32 bits | Reseed counter width per instance |

The five DRBG operations exposed to consumers are: **Instantiate**, **Reseed**, **Generate**, **Update**, and **Uninstantiate**. These are encoded in the 3-bit `acmd_e` enum defined in [hw/ip/csrng/rtl/csrng_pkg.sv:87-94]():

| Enum Value | Code Symbol | Meaning |
|---|---|---|
| `3'h0` | `INV` | Invalid |
| `3'h1` | `INS` | Instantiate |
| `3'h2` | `RES` | Reseed |
| `3'h3` | `GEN` | Generate |
| `3'h4` | `UPD` | Update |
| `3'h5` | `UNI` | Uninstantiate |

Sources: [hw/ip/csrng/rtl/csrng_pkg.sv:77-94](), [hw/ip/csrng/data/csrng.hjson:7-16]()

---

## RTL Module Structure

The top-level wrapper is `csrng.sv`. It instantiates the register adapter (`csrng_reg_top`) and the main logic core (`csrng_core`).

Diagram: CSRNG RTL Module Hierarchy bridging system components to code entities (`csrng.sv`, `csrng_reg_top.sv`, `csrng_core.sv`, `csrng_cmd_stage.sv`, `csrng_main_sm.sv`, `csrng_ctr_drbg`, `csrng_block_encrypt.sv`, `csrng_state_db.sv`).

```mermaid
graph TD
  csrng["csrng.sv"]
  reg_top["csrng_reg_top.sv"]
  core["csrng_core.sv"]
  cmd_stage["csrng_cmd_stage.sv"]
  arbiter["prim_arbiter_ppc"]
  main_sm["csrng_main_sm.sv"]
  ctr_drbg["csrng_ctr_drbg"]
  block_enc["csrng_block_encrypt.sv"]
  state_db["csrng_state_db.sv"]

  csrng --> reg_top
  csrng --> core
  core --> cmd_stage
  core --> arbiter
  core --> main_sm
  core --> ctr_drbg
  core --> block_enc
  core --> state_db
```

Sources: [hw/ip/csrng/rtl/csrng_core.sv:509-944](), [hw/ip/csrng/rtl/csrng_reg_top.sv:9-20]()

---

## Application Interfaces

CSRNG supports `NumApps = 3` concurrent application contexts: two hardware interfaces (used by EDN0 and EDN1) and one software interface (via TL-UL registers).

### Hardware Interfaces

Two hardware interfaces are exposed as `csrng_req_t`/`csrng_rsp_t` struct pairs, defined in [hw/ip/csrng/rtl/csrng_pkg.sv:57-83]():

```
csrng_req_t {
    csrng_req_valid  : logic         // command valid strobe
    csrng_req_bus    : logic[31:0]   // command word (CmdBusWidth=32)
    genbits_ready    : logic         // consumer ready to accept bits
}

csrng_rsp_t {
    csrng_req_ready  : logic         // CSRNG ready to accept command
    csrng_rsp_ack    : logic         // command acknowledged
    csrng_rsp_sts    : csrng_cmd_sts_e  // completion status
    genbits_valid    : logic         // output bits valid
    genbits_fips     : logic         // output is FIPS/CC compliant
    genbits_bus      : logic[127:0]  // 128-bit output block
}
```

These signals are wired in [hw/ip/csrng/rtl/csrng_core.sv:25-31]() within the application interface connections.

Sources: [hw/ip/csrng/rtl/csrng_pkg.sv:57-83](), [hw/ip/csrng/rtl/csrng_core.sv:25-31]()

### Software Interface

The software application context is index `NumApps-1` (index 2). Commands are submitted by writing to the `CMD_REQ` register (`csrng_reg2hw_cmd_req_reg_t`). Generated bits are read from the `GENBITS` register (`csrng_hw2reg_genbits_reg_t`).

Reading `GENBITS` is gated by two conditions checked in hardware:
1. `CTRL.SW_APP_ENABLE = kMultiBitBool4True`
2. OTP input `otp_en_csrng_sw_app_read_i`

If either condition is false, `GENBITS` reads as 0.

Diagram: Application Interface Signal Map connecting hardware and software clients to `csrng_core.sv` and `csrng_reg_top.sv`.

```mermaid
graph LR
  subgraph "HW_App_0_and_1"
    hw0_req["csrng_cmd_i[0_1]"]
    hw0_rsp["csrng_cmd_o[0_1]"]
  end
  subgraph "SW_App"
    sw_cmd["cmd_req_reg"]
    sw_gen["genbits_reg"]
  end
  subgraph "csrng_core.sv"
    cs_core["csrng_core"]
  end

  hw0_req --> cs_core
  sw_cmd --> cs_core
  cs_core --> hw0_rsp
  cs_core --> sw_gen
```

Sources: [hw/ip/csrng/rtl/csrng_core.sv:18-31](), [hw/ip/csrng/rtl/csrng_reg_pkg.sv:107-121]()

### Application Command Format

Each command is a 32-bit word (matching `CmdBusWidth`). The `csrng_cmd_t` struct layout is defined in [hw/ip/csrng/rtl/csrng_pkg.sv:96-104]():

| Bits | Field | Description |
|---|---|---|
| `[2:0]` | `acmd` | Command type (`acmd_e`) |
| `[3]` | `gap` | Unused gap bit |
| `[7:4]` | `clen` | Number of additional 32-bit data words (0–12) |
| `[11:8]` | `flag0` | Entropy source toggle (`MuBi4`): `True` = deterministic mode |
| `[27:16]` | `glen` | Generate length in 128-bit blocks |
| `[31:28]` | `resv` | Reserved bits |

Sources: [hw/ip/csrng/rtl/csrng_pkg.sv:96-104](), [hw/ip/csrng/rtl/csrng_core.sv:810-831]()

---

## Command Processing Pipeline

### Command Staging — `csrng_cmd_stage`

Each application port has one `csrng_cmd_stage.sv` instance. It provides a command FIFO (`sfifo_cmd`), a genbits FIFO (`sfifo_genbits`), sequence validation, and reseed interval checking.

Sources: [hw/ip/csrng/rtl/csrng_cmd_stage.sv:9-60](), [hw/ip/csrng/rtl/csrng_pkg.sv:46-63]()

### Main State Machine — `csrng_main_sm`

`csrng_main_sm` coordinates entropy fetching and dispatches commands. It uses a sparse FSM encoding (`MAIN_SM.FSM.SPARSE`).

Sources: [hw/ip/csrng/rtl/csrng_pkg.sv:152-187]()

### CTR_DRBG Core — `csrng_ctr_drbg`

`csrng_ctr_drbg` implements the CTR_DRBG_Update and CTR_DRBG_Generate functions using `csrng_core_data_t` structs defined in [hw/ip/csrng/rtl/csrng_pkg.sv:109-126]().

Sources: [hw/ip/csrng/rtl/csrng_pkg.sv:109-126]()

### Block Encryption — `csrng_block_encrypt`

`csrng_block_encrypt.sv` wraps `aes_cipher_core` for use as the AES-256 primitive in CTR_DRBG.

Sources: [hw/ip/csrng/rtl/csrng_core.sv:132-139]()

---

## State Storage — `csrng_state_db`

`csrng_state_db.sv` holds one `csrng_state_t` entry per application instance (indexed 0 to `NumApps-1`). The struct layout is defined in [hw/ip/csrng/rtl/csrng_pkg.sv:129-148]().

Sources: [hw/ip/csrng/rtl/csrng_pkg.sv:129-148]()

---

## Entropy Source Interface

CSRNG connects to the Entropy Source block via `entropy_src_hw_if_req_t` and `entropy_src_hw_if_rsp_t` signals defined in [hw/ip/csrng/rtl/csrng_core.sv:25-26]().

Sources: [hw/ip/csrng/rtl/csrng_core.sv:25-26](), [hw/ip/csrng/data/csrng.hjson:34-45]()

---

## Reseed Interval Enforcement

The `RESEED_INTERVAL` register [hw/ip/csrng/doc/registers.md:15-15]() limits how many consecutive Generate commands are allowed per instance without an intervening Instantiate or Reseed.

Sources: [hw/ip/csrng/doc/registers.md:15-15](), [hw/ip/csrng/rtl/csrng_core.sv:546-551]()

---

## Internal State Readout

The internal CTR_DRBG state of any instance can be read via `INT_STATE_NUM` and `INT_STATE_VAL` registers if enabled.

Sources: [hw/ip/csrng/doc/registers.md:24-25](), [hw/ip/csrng/rtl/csrng_state_db.sv:43-140]()

---

## Software DIF API

The DIF is defined in [sw/device/lib/dif/dif_csrng.h:27-430]() and implemented in `sw/device/lib/dif/dif_csrng.c`.

| Function | Description |
|---|---|
| `dif_csrng_init()` | Initializes the CSRNG handle |
| `dif_csrng_configure()` | Configures the CSRNG module |
| `dif_csrng_instantiate()` | Sends an instantiate command |
| `dif_csrng_reseed()` | Sends a reseed command |
| `dif_csrng_generate_start()` | Sends a generate command |
| `dif_csrng_uninstantiate()` | Sends an uninstantiate command |

Sources: [sw/device/lib/dif/dif_csrng.h:27-164]()

---

## Register Map

The register definitions are autogenerated from `csrng.hjson`. Key registers include `INTR_STATE`, `CTRL`, `CMD_REQ`, `SW_CMD_STS`, `GENBITS`, and `ERR_CODE`.

Sources: [hw/ip/csrng/doc/registers.md:6-44](), [hw/ip/csrng/data/csrng.hjson:4-84]()

---

## Interrupts and Alerts

Interrupts (`cs_cmd_req_done`, `cs_entropy_req`, `cs_hw_inst_exc`, `cs_fatal_err`) and alerts (`recov_alert`, `fatal_alert`) are defined in [hw/ip/csrng/data/csrng.hjson:63-84]().

Sources: [hw/ip/csrng/data/csrng.hjson:63-84](), [hw/ip/csrng/rtl/csrng_core.sv:33-43]()

---

## Verification Environment

The DV environment is located in `hw/ip/csrng/dv/`. Key sequences include `csrng_intr_vseq.sv` and `csrng_err_vseq.sv`.

Sources: [hw/ip/csrng/dv/env/seq_lib/csrng_intr_vseq.sv:8-58](), [hw/ip/csrng/dv/env/seq_lib/csrng_err_vseq.sv:7-35]()

---

