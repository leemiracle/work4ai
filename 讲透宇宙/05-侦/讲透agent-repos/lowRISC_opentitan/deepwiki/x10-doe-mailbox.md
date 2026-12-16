<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page DOE Mailbox · fetched 2026-11-19 -->

# DOE Mailbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/mbx/data/mbx.hjson](hw/ip/mbx/data/mbx.hjson)
- [hw/ip/mbx/data/mbx_sec_cm_testplan.hjson](hw/ip/mbx/data/mbx_sec_cm_testplan.hjson)
- [hw/ip/mbx/data/mbx_testplan.hjson](hw/ip/mbx/data/mbx_testplan.hjson)
- [hw/ip/mbx/doc/interfaces.md](hw/ip/mbx/doc/interfaces.md)
- [hw/ip/mbx/doc/registers.md](hw/ip/mbx/doc/registers.md)
- [hw/ip/mbx/dv/env/mbx_env.core](hw/ip/mbx/dv/env/mbx_env.core)
- [hw/ip/mbx/dv/env/mbx_env.sv](hw/ip/mbx/dv/env/mbx_env.sv)
- [hw/ip/mbx/dv/env/mbx_env_cfg.sv](hw/ip/mbx/dv/env/mbx_env_cfg.sv)
- [hw/ip/mbx/dv/env/mbx_env_cov.sv](hw/ip/mbx/dv/env/mbx_env_cov.sv)
- [hw/ip/mbx/dv/env/mbx_env_pkg.sv](hw/ip/mbx/dv/env/mbx_env_pkg.sv)
- [hw/ip/mbx/dv/env/mbx_scoreboard.sv](hw/ip/mbx/dv/env/mbx_scoreboard.sv)
- [hw/ip/mbx/dv/env/mbx_seq_item.sv](hw/ip/mbx/dv/env/mbx_seq_item.sv)
- [hw/ip/mbx/dv/env/mbx_virtual_sequencer.sv](hw/ip/mbx/dv/env/mbx_virtual_sequencer.sv)
- [hw/ip/mbx/dv/env/seq_lib/mbx_async_msg_vseq.sv](hw/ip/mbx/dv/env/seq_lib/mbx_async_msg_vseq.sv)
- [hw/ip/mbx/dv/env/seq_lib/mbx_base_vseq.sv](hw/ip/mbx/dv/env/seq_lib/mbx_base_vseq.sv)
- [hw/ip/mbx/dv/env/seq_lib/mbx_common_vseq.sv](hw/ip/mbx/dv/env/seq_lib/mbx_common_vseq.sv)
- [hw/ip/mbx/dv/env/seq_lib/mbx_doe_intr_msg_vseq.sv](hw/ip/mbx/dv/env/seq_lib/mbx_doe_intr_msg_vseq.sv)
- [hw/ip/mbx/dv/env/seq_lib/mbx_imbx_oob_vseq.sv](hw/ip/mbx/dv/env/seq_lib/mbx_imbx_oob_vseq.sv)
- [hw/ip/mbx/dv/env/seq_lib/mbx_reg_reset_val_vseq.sv](hw/ip/mbx/dv/env/seq_lib/mbx_reg_reset_val_vseq.sv)
- [hw/ip/mbx/dv/env/seq_lib/mbx_smoke_vseq.sv](hw/ip/mbx/dv/env/seq_lib/mbx_smoke_vseq.sv)
- [hw/ip/mbx/dv/env/seq_lib/mbx_stress_vseq.sv](hw/ip/mbx/dv/env/seq_lib/mbx_stress_vseq.sv)
- [hw/ip/mbx/dv/env/seq_lib/mbx_vseq_list.sv](hw/ip/mbx/dv/env/seq_lib/mbx_vseq_list.sv)
- [hw/ip/mbx/dv/mbx_sim_cfg.hjson](hw/ip/mbx/dv/mbx_sim_cfg.hjson)
- [hw/ip/mbx/dv/sva/mbx_bind.sv](hw/ip/mbx/dv/sva/mbx_bind.sv)
- [hw/ip/mbx/dv/sva/mbx_sva.core](hw/ip/mbx/dv/sva/mbx_sva.core)
- [hw/ip/mbx/dv/tb.sv](hw/ip/mbx/dv/tb.sv)
- [hw/ip/mbx/mbx.core](hw/ip/mbx/mbx.core)
- [hw/ip/mbx/rtl/mbx.sv](hw/ip/mbx/rtl/mbx.sv)
- [hw/ip/mbx/rtl/mbx_core_reg_top.sv](hw/ip/mbx/rtl/mbx_core_reg_top.sv)
- [hw/ip/mbx/rtl/mbx_fsm.sv](hw/ip/mbx/rtl/mbx_fsm.sv)
- [hw/ip/mbx/rtl/mbx_hostif.sv](hw/ip/mbx/rtl/mbx_hostif.sv)
- [hw/ip/mbx/rtl/mbx_imbx.sv](hw/ip/mbx/rtl/mbx_imbx.sv)
- [hw/ip/mbx/rtl/mbx_ombx.sv](hw/ip/mbx/rtl/mbx_ombx.sv)
- [hw/ip/mbx/rtl/mbx_reg_pkg.sv](hw/ip/mbx/rtl/mbx_reg_pkg.sv)
- [hw/ip/mbx/rtl/mbx_sramrwarb.sv](hw/ip/mbx/rtl/mbx_sramrwarb.sv)
- [hw/ip/mbx/rtl/mbx_sysif.sv](hw/ip/mbx/rtl/mbx_sysif.sv)

</details>



This page covers the DOE Mailbox (`mbx`) IP block: its purpose, internal sub-module structure, TL-UL interfaces, FSM, register map, interrupt/alert behavior, and verification environment. The `mbx` block implements the Data Object Exchange (DOE) mailbox mechanism that allows a SoC host to send requests to and receive responses from the OpenTitan Root of Trust (RoT). For details on how IP blocks are integrated into the chip top-level, see [Top-Level Generation with topgen.py](#3.1). For the RACL access control framework referenced below, see [Hardware IP Blocks](#3.2).

---

## Purpose

The DOE Mailbox provides a secure, DWORD-granular request/response channel between external SoC agents (CPU or execution engines) and OpenTitan firmware. It exposes two separate register interfaces connected over TL-UL:

- **Core interface** (`core_tl_d_i/o`): used by OpenTitan firmware to configure and monitor the mailbox [hw/ip/mbx/data/mbx.hjson:21-22]().
- **SoC interface** (`soc_tl_d_i/o`): used by the SoC requester to submit requests and read responses [hw/ip/mbx/data/mbx.hjson:24]().

Both directions use a private SRAM as intermediate storage, accessed through a third TL-UL **host port** (`sram_tl_h_i/o`) [hw/ip/mbx/rtl/mbx.sv:49-51]().

Sources: [hw/ip/mbx/data/mbx.hjson:1-25](), [hw/ip/mbx/rtl/mbx.sv:25-52]()

---

## Module Hierarchy

The top-level module is `mbx` in [hw/ip/mbx/rtl/mbx.sv](). It instantiates five sub-modules.

**Module instantiation and code-entity mapping**

```mermaid
graph TD
  mbx["mbx"]
  mbx --> u_hostif["mbx_hostif u_hostif"]
  mbx --> u_sysif["mbx_sysif u_sysif"]
  mbx --> u_imbx["mbx_imbx u_imbx"]
  mbx --> u_ombx["mbx_ombx u_ombx"]
  mbx --> u_sramrwarb["mbx_sramrwarb u_sramrwarb"]
  u_hostif --> u_regs_core["mbx_core_reg_top u_regs_core"]
  u_sysif --> u_regs_soc["mbx_soc_reg_top u_regs_soc"]
  u_imbx --> u_mbxfsm_imbx["mbx_fsm u_mbxfsm"]
  u_ombx --> u_mbxfsm_ombx["mbx_fsm u_mbxfsm"]
  u_sramrwarb --> u_sram_host_adapter["tlul_adapter_host u_sram_host_adapter"]
```

Sources: [hw/ip/mbx/rtl/mbx.sv:124-385](), [hw/ip/mbx/mbx.core:14-26]()

---

## Sub-Module Reference

| Sub-module | File | Role |
|---|---|---|
| `mbx_hostif` | `rtl/mbx_hostif.sv` | RoT-facing register interface, alerts, interrupts [hw/ip/mbx/mbx.core:14-26]() |
| `mbx_sysif` | `rtl/mbx_sysif.sv` | SoC-facing register interface, DOE control/status, WDATA/RDATA windows [hw/ip/mbx/mbx.core:14-26]() |
| `mbx_imbx` | `rtl/mbx_imbx.sv` | Inbound mailbox: accepts SoC writes, drives SRAM writes [hw/ip/mbx/mbx.core:14-26]() |
| `mbx_ombx` | `rtl/mbx_ombx.sv` | Outbound mailbox: drives SRAM reads, serves SoC reads [hw/ip/mbx/mbx.core:14-26]() |
| `mbx_sramrwarb` | `rtl/mbx_sramrwarb.sv` | Arbitrates SRAM TL-UL host port between imbx and ombx [hw/ip/mbx/mbx.core:14-26]() |
| `mbx_fsm` | `rtl/mbx_fsm.sv` | Shared FSM; parameterised for inbound (`CfgOmbx=0`) or outbound (`CfgOmbx=1`) [hw/ip/mbx/mbx.core:14-26]() |
| `mbx_core_reg_top` | `rtl/mbx_core_reg_top.sv` | Auto-generated register block for the core (RoT) interface [hw/ip/mbx/mbx.core:14-26]() |
| `mbx_soc_reg_top` | `rtl/mbx_soc_reg_top.sv` | Auto-generated register block for the SoC interface [hw/ip/mbx/mbx.core:14-26]() |

Sources: [hw/ip/mbx/mbx.core:14-26]()

---

## TL-UL Interfaces

The `mbx` module has three TL-UL ports:

**Interface connectivity mapping**

```mermaid
graph LR
  SoC["SoC_Host_CPU"]
  RoT["OpenTitan_Firmware"]
  SRAM["Private_SRAM"]

  SoC -- "soc_tl_d_i/o\n(device)" --> u_sysif["mbx_sysif"]
  RoT -- "core_tl_d_i/o\n(device)" --> u_hostif["mbx_hostif"]
  u_sramrwarb["mbx_sramrwarb"] -- "sram_tl_h_o/i\n(host)" --> SRAM
```

| Port | Direction | Connected To | Purpose |
|---|---|---|---|
| `core_tl_d_i/o` | Device | `mbx_hostif` → `mbx_core_reg_top` | RoT firmware registers [hw/ip/mbx/rtl/mbx.sv:44-45](), [hw/ip/mbx/data/mbx.hjson:22]() |
| `soc_tl_d_i/o` | Device | `mbx_sysif` → `mbx_soc_reg_top` | SoC control, WDATA/RDATA windows [hw/ip/mbx/rtl/mbx.sv:47-48](), [hw/ip/mbx/data/mbx.hjson:24]() |
| `sram_tl_h_i/o` | Host | `mbx_sramrwarb` → private SRAM | Inbound writes and outbound reads [hw/ip/mbx/rtl/mbx.sv:50-51]() |

Sources: [hw/ip/mbx/rtl/mbx.sv:44-52](), [hw/ip/mbx/data/mbx.hjson:21-25]()

---

## Top-Level Parameters

| Parameter | Default | Description |
|---|---|---|
| `CfgSramAddrWidth` | 32 | SRAM address bus width [hw/ip/mbx/rtl/mbx.sv:14]() |
| `CfgSramDataWidth` | 32 | SRAM data width (DWORD) [hw/ip/mbx/rtl/mbx.sv:15]() |
| `CfgObjectSizeWidth` | 11 | Width of outbound object size counter (max 1024 DWORDs) [hw/ip/mbx/rtl/mbx.sv:16]() |
| `DoeIrqSupport` | `1'b1` | Enables DOE interrupt capability straps [hw/ip/mbx/rtl/mbx.sv:17]() |
| `DoeAsyncMsgSupport` | `1'b1` | Enables DOE asynchronous message capability straps [hw/ip/mbx/rtl/mbx.sv:18]() |
| `EnableRacl` | `1'b0` | Enables RACL access control on both register banks [hw/ip/mbx/rtl/mbx.sv:19]() |
| `RaclErrorRsp` | `EnableRacl` | Returns a bus error on RACL violations [hw/ip/mbx/rtl/mbx.sv:20]() |
| `RaclPolicySelVecSoc` | `0` | Per-register RACL policy selectors for the SoC interface [hw/ip/mbx/rtl/mbx.sv:21]() |
| `RaclPolicySelWinSocWdata` | `0` | RACL policy for the WDATA window [hw/ip/mbx/rtl/mbx.sv:22]() |
| `RaclPolicySelWinSocRdata` | `0` | RACL policy for the RDATA window [hw/ip/mbx/rtl/mbx.sv:23]() |
| `RaclPolicySelVecCore` | `0` | Per-register RACL policy selectors for the core interface [hw/ip/mbx/rtl/mbx.sv:24]() |

Sources: [hw/ip/mbx/rtl/mbx.sv:10-24]()

---

## Register Map

### Core (RoT-Facing) Registers — `mbx_core_reg_top`

Address width: `CoreAw = 7`. Defined in `mbx_reg_pkg.sv` as `NumRegsCore = 17` [hw/ip/mbx/rtl/mbx_reg_pkg.sv:13-17].

| Offset | Name | SW Access | Description |
|---|---|---|---|
| `0x00` | `INTR_STATE` | RW1C | Interrupt state: `mbx_ready`, `mbx_abort`, `mbx_error` [hw/ip/mbx/rtl/mbx_reg_pkg.sv:209]() |
| `0x04` | `INTR_ENABLE` | RW | Interrupt enable mask [hw/ip/mbx/rtl/mbx_reg_pkg.sv:210]() |
| `0x08` | `INTR_TEST` | WO | Software-triggered interrupt test [hw/ip/mbx/rtl/mbx_reg_pkg.sv:211]() |
| `0x0C` | `ALERT_TEST` | WO | Software-triggered alert test [hw/ip/mbx/rtl/mbx_reg_pkg.sv:212]() |
| `0x10` | `CONTROL` | RW | `abort` (clear abort), `error` (set error), `sys_async_msg` [hw/ip/mbx/rtl/mbx_reg_pkg.sv:213]() |
| `0x14` | `STATUS` | RO | `busy`, `sys_intr_state`, `sys_intr_enable`, `sys_async_enable` (aliases) [hw/ip/mbx/rtl/mbx_reg_pkg.sv:214]() |
| `0x18` | `ADDRESS_RANGE_REGWEN` | RW0C | MuBi4 lock for base/limit registers; locks until reset [hw/ip/mbx/rtl/mbx_reg_pkg.sv:215]() |
| `0x1C` | `ADDRESS_RANGE_VALID` | RW | Set to mark base/limit registers as valid [hw/ip/mbx/rtl/mbx_reg_pkg.sv:216]() |
| `0x20` | `INBOUND_BASE_ADDRESS` | RW | Base address of inbound SRAM region [hw/ip/mbx/rtl/mbx_reg_pkg.sv:217]() |
| `0x24` | `INBOUND_LIMIT_ADDRESS` | RW | Inclusive end address of inbound SRAM region [hw/ip/mbx/rtl/mbx_reg_pkg.sv:218]() |
| `0x28` | `INBOUND_WRITE_PTR` | RO | Hardware-updated write pointer for inbound data [hw/ip/mbx/rtl/mbx_reg_pkg.sv:219]() |
| `0x2C` | `OUTBOUND_BASE_ADDRESS` | RW | Base address of outbound SRAM region [hw/ip/mbx/rtl/mbx_reg_pkg.sv:220]() |
| `0x30` | `OUTBOUND_LIMIT_ADDRESS` | RW | Inclusive end address of outbound SRAM region [hw/ip/mbx/rtl/mbx_reg_pkg.sv:221]() |
| `0x34` | `OUTBOUND_READ_PTR` | RO | Hardware-updated read pointer for outbound data [hw/ip/mbx/rtl/mbx_reg_pkg.sv:222]() |
| `0x38` | `OUTBOUND_OBJECT_SIZE` | RW | Number of DWORDs in the outbound response object [hw/ip/mbx/rtl/mbx_reg_pkg.sv:223]() |
| `0x3C` | `DOE_INTR_MSG_ADDR` | RO | Read-only alias of SoC's `SOC_DOE_INTR_MSG_ADDR` [hw/ip/mbx/data/mbx.hjson:330-340]() |
| `0x40` | `DOE_INTR_MSG_DATA` | RO | Read-only alias of SoC's `SOC_DOE_INTR_MSG_DATA` [hw/ip/mbx/data/mbx.hjson:341-355]() |

Sources: [hw/ip/mbx/rtl/mbx_reg_pkg.sv:208-225](), [hw/ip/mbx/data/mbx.hjson:104-355]()

### SoC-Facing Registers — `mbx_soc_reg_top`

Address width: `SocAw = 5`. Defined in `mbx_reg_pkg.sv` as `NumRegsSoc = 4` [hw/ip/mbx/rtl/mbx_reg_pkg.sv:14-18].

| Offset | Name | SW Access | Description |
|---|---|---|---|
| `0x08` | `SOC_CONTROL` | RW | `abort`, `doe_intr_en`, `doe_async_msg_en`, `go` [hw/ip/mbx/data/mbx.hjson:356-395]() |
| `0x0C` | `SOC_STATUS` | RO/RW1C | `busy`, `doe_intr_status`, `error`, `doe_async_msg_status`, `ready` [hw/ip/mbx/data/mbx.hjson:396-440]() |
| `0x10` | `WDATA` (window) | WO | Write data register; each write adds one DWORD to inbound object [hw/ip/mbx/data/mbx.hjson:441-455]() |
| `0x14` | `RDATA` (window) | RW | Read data register; read returns next DWORD; write ACKs read [hw/ip/mbx/data/mbx.hjson:456-475]() |
| `0x18` | `SOC_DOE_INTR_MSG_ADDR` | RW | Interrupt message target address [hw/ip/mbx/data/mbx.hjson:476-490]() |
| `0x1C` | `SOC_DOE_INTR_MSG_DATA` | RW | Interrupt message data [hw/ip/mbx/data/mbx.hjson:491-506]() |

Sources: [hw/ip/mbx/data/mbx.hjson:356-506](), [hw/ip/mbx/rtl/mbx_sysif.sv:91-138]()

---

## FSM — `mbx_fsm`

A single parameterized FSM module (`mbx_fsm`) is used twice — once for the inbound mailbox (`CfgOmbx=0`) and once for the outbound mailbox (`CfgOmbx=1`) [hw/ip/mbx/rtl/mbx_imbx.sv:153-154](), [hw/ip/mbx/rtl/mbx_fsm.sv:7-8]().

**FSM state transition diagram**

```mermaid
stateDiagram-v2
  [*] --> MbxIdle
  MbxIdle --> MbxWrite : "range_valid & writer_write_valid"
  MbxIdle --> MbxRead : "range_valid & writer_close_mbx"
  MbxIdle --> MbxError : "mbx_error_set"
  MbxIdle --> MbxSysAbortHost : "sysif_control_abort_set"
  MbxWrite --> MbxWaitFinalWord : "writer_close_mbx & ~writer_last_word_written"
  MbxWrite --> MbxRead : "writer_close_mbx & writer_last_word_written"
  MbxWrite --> MbxError : "mbx_error_set"
  MbxWrite --> MbxSysAbortHost : "sysif_control_abort_set"
  MbxWaitFinalWord --> MbxRead : "writer_last_word_written"
  MbxWaitFinalWord --> MbxError : "mbx_error_set"
  MbxWaitFinalWord --> MbxSysAbortHost : "sysif_control_abort_set"
  MbxRead --> MbxIdle : "sys_read_all"
  MbxRead --> MbxError : "mbx_error_set"
  MbxRead --> MbxSysAbortHost : "sysif_control_abort_set"
  MbxError --> MbxSysAbortHost : "sysif_control_abort_set"
  MbxSysAbortHost --> MbxIdle : "hostif_abort_ack"
```

Sources: [hw/ip/mbx/rtl/mbx_fsm.sv:32-176]()

---

## Data Flow

### Inbound Transfer (SoC → RoT)

1. SoC writes DWORDs sequentially to `WDATA` window [hw/ip/mbx/rtl/mbx_sysif.sv:59-60]().
2. `mbx_imbx` asserts `hostif_sram_write_req_o` with current `sram_write_ptr_q` [hw/ip/mbx/rtl/mbx_imbx.sv:51-76]().
3. `mbx_sramrwarb` arbitrates SRAM host port and forwards via `u_sram_host_adapter` [hw/ip/mbx/rtl/mbx_sramrwarb.sv:99-125]().
4. On `SOC_CONTROL.go`, the FSM transitions to `MbxRead` and asserts `intr_mbx_ready_o` [hw/ip/mbx/rtl/mbx_fsm.sv:67](), [hw/ip/mbx/rtl/mbx_hostif.sv:131-142]().

Sources: [hw/ip/mbx/rtl/mbx_imbx.sv:1-211](), [hw/ip/mbx/rtl/mbx_sysif.sv:59-67](), [hw/ip/mbx/rtl/mbx_sramrwarb.sv:42-97]()

### Outbound Transfer (RoT → SoC)

1. RoT writes response data to outbound SRAM region and sets `OUTBOUND_OBJECT_SIZE` [hw/ip/mbx/rtl/mbx_ombx.sv:187-245]().
2. `mbx_ombx` initiates SRAM read requests [hw/ip/mbx/rtl/mbx_ombx.sv:60-75]().
3. FSM enters `MbxRead`, setting `SOC_STATUS.ready` and `doe_intr_o` [hw/ip/mbx/rtl/mbx_ombx.sv:108-115](), [hw/ip/mbx/rtl/mbx_sysif.sv:114-122]().
4. SoC reads `RDATA` until all words are consumed, returning FSM to `MbxIdle` [hw/ip/mbx/rtl/mbx_ombx.sv:112-114]().

Sources: [hw/ip/mbx/rtl/mbx_ombx.sv:1-317](), [hw/ip/mbx/rtl/mbx_sysif.sv:192-224]()

---

## SRAM Arbiter — `mbx_sramrwarb`

`mbx_sramrwarb` arbitrates between inbound (write) and outbound (read) requests on the single SRAM TL-UL host port [hw/ip/mbx/rtl/mbx_sramrwarb.sv:7-36](). Read requests take priority over writes [hw/ip/mbx/rtl/mbx_sramrwarb.sv:42-49](). Up to `LCFG_MAX_REQS = 4` outstanding requests are tracked [hw/ip/mbx/rtl/mbx_sramrwarb.sv:39-97]().

Sources: [hw/ip/mbx/rtl/mbx_sramrwarb.sv:1-141]()

---

## Interrupts and Alerts

Three interrupts are driven from `mbx_hostif`: `intr_mbx_ready_o`, `intr_mbx_abort_o`, `intr_mbx_error_o` [hw/ip/mbx/rtl/mbx.sv:29-31](). Protocol straps include `doe_intr_o` and `doe_async_msg_support_o` [hw/ip/mbx/rtl/mbx.sv:33-36]().

Two alerts (`fatal_fault`, `recov_fault`) are supported via `prim_alert_sender` [hw/ip/mbx/rtl/mbx_hostif.sv:92-107]().

Sources: [hw/ip/mbx/rtl/mbx_hostif.sv:80-142](), [hw/ip/mbx/data/mbx.hjson:76-94]()

---

## Verification (DV) Environment

The IP-level verification environment for `mbx` is structured around UVM and CIP base classes [hw/ip/mbx/dv/env/seq_lib/mbx_base_vseq.sv:19-24]().

- **`mbx_env_cfg`**: Configures RAL models (`mbx_core_reg_block`, `mbx_soc_reg_block`) and the SRAM device agent `m_tl_agent_sram_cfg` [hw/ip/mbx/dv/env/mbx_env_cfg.sv:5-56]().
- **`mbx_base_vseq`**: Implements basic stimulus generation alternating requests, responses, and fault injections (SOC aborts, core errors, panics) [hw/ip/mbx/dv/env/seq_lib/mbx_base_vseq.sv:6-68]().
- **`mbx_scoreboard`**: Monitors transactions across core, SoC, and SRAM TL-UL channels to verify mailbox state consistency [hw/ip/mbx/dv/env/mbx_scoreboard.sv:5-48]().

Sources: [hw/ip/mbx/dv/env/mbx_env_cfg.sv:1-69](), [hw/ip/mbx/dv/env/seq_lib/mbx_base_vseq.sv:1-170](), [hw/ip/mbx/dv/env/mbx_scoreboard.sv:1-48]()

---

