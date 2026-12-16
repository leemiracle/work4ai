<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page RISC-V Debug Module (RV_DM) · fetched 2026-11-19 -->

# RISC-V Debug Module (RV_DM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/dv/sv/jtag_dmi_agent/jtag_dmi_monitor.sv](hw/dv/sv/jtag_dmi_agent/jtag_dmi_monitor.sv)
- [hw/ip/lc_ctrl/dv/env/lc_ctrl_scoreboard.sv](hw/ip/lc_ctrl/dv/env/lc_ctrl_scoreboard.sv)
- [hw/ip/rv_dm/README.md](hw/ip/rv_dm/README.md)
- [hw/ip/rv_dm/data/rv_dm.hjson](hw/ip/rv_dm/data/rv_dm.hjson)
- [hw/ip/rv_dm/doc/checklist.md](hw/ip/rv_dm/doc/checklist.md)
- [hw/ip/rv_dm/doc/interfaces.md](hw/ip/rv_dm/doc/interfaces.md)
- [hw/ip/rv_dm/doc/registers.md](hw/ip/rv_dm/doc/registers.md)
- [hw/ip/rv_dm/dv/cov/rv_dm_cov_excl.el](hw/ip/rv_dm/dv/cov/rv_dm_cov_excl.el)
- [hw/ip/rv_dm/dv/env/rv_dm_env.sv](hw/ip/rv_dm/dv/env/rv_dm_env.sv)
- [hw/ip/rv_dm/dv/env/rv_dm_env_pkg.sv](hw/ip/rv_dm/dv/env/rv_dm_env_pkg.sv)
- [hw/ip/rv_dm/dv/env/rv_dm_if.sv](hw/ip/rv_dm/dv/env/rv_dm_if.sv)
- [hw/ip/rv_dm/dv/env/rv_dm_scoreboard.sv](hw/ip/rv_dm/dv/env/rv_dm_scoreboard.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_abstractcmd_status_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_abstractcmd_status_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_base_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_base_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_cmderr_busy_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_cmderr_busy_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_cmderr_exception_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_cmderr_exception_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_cmderr_halt_resume_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_cmderr_halt_resume_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_cmderr_not_supported_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_cmderr_not_supported_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_common_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_common_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_dataaddr_rw_access_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_dataaddr_rw_access_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_debug_disabled_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_debug_disabled_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_halt_resume_whereto_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_halt_resume_whereto_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_hart_unavail_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_hart_unavail_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_jtag_dmi_debug_disabled_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_jtag_dmi_debug_disabled_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_jtag_dmi_dm_inactive_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_jtag_dmi_dm_inactive_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_jtag_dtm_hard_reset_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_jtag_dtm_hard_reset_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_jtag_dtm_idle_hint_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_jtag_dtm_idle_hint_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_mem_tl_access_halted_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_mem_tl_access_halted_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_mem_tl_access_resuming_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_mem_tl_access_resuming_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_ndmreset_req_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_ndmreset_req_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_sba_debug_disabled_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_sba_debug_disabled_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_smoke_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_smoke_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_stress_all_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_stress_all_vseq.sv)
- [hw/ip/rv_dm/dv/rv_dm_mode_agent/rv_dm_mode_agent.core](hw/ip/rv_dm/dv/rv_dm_mode_agent/rv_dm_mode_agent.core)
- [hw/ip/rv_dm/dv/rv_dm_mode_agent/rv_dm_mode_agent.svh](hw/ip/rv_dm/dv/rv_dm_mode_agent/rv_dm_mode_agent.svh)
- [hw/ip/rv_dm/dv/rv_dm_mode_agent/rv_dm_mode_driver.svh](hw/ip/rv_dm/dv/rv_dm_mode_agent/rv_dm_mode_driver.svh)
- [hw/ip/rv_dm/dv/rv_dm_mode_agent/rv_dm_mode_if.sv](hw/ip/rv_dm/dv/rv_dm_mode_agent/rv_dm_mode_if.sv)
- [hw/ip/rv_dm/dv/rv_dm_mode_agent/rv_dm_mode_seq_item.svh](hw/ip/rv_dm/dv/rv_dm_mode_agent/rv_dm_mode_seq_item.svh)
- [hw/ip/rv_dm/dv/rv_dm_mode_agent/seq/rv_dm_mode_seq.svh](hw/ip/rv_dm/dv/rv_dm_mode_agent/seq/rv_dm_mode_seq.svh)
- [hw/ip/rv_dm/dv/sva/rv_dm_bind.sv](hw/ip/rv_dm/dv/sva/rv_dm_bind.sv)
- [hw/ip/rv_dm/dv/sva/rv_dm_enable_checker.sv](hw/ip/rv_dm/dv/sva/rv_dm_enable_checker.sv)
- [hw/ip/rv_dm/dv/tb.sv](hw/ip/rv_dm/dv/tb.sv)
- [hw/ip/rv_dm/lint/rv_dm.waiver](hw/ip/rv_dm/lint/rv_dm.waiver)
- [hw/ip/rv_dm/rtl/rv_dm.sv](hw/ip/rv_dm/rtl/rv_dm.sv)
- [hw/ip/rv_dm/rtl/rv_dm_dbg_reg_top.sv](hw/ip/rv_dm/rtl/rv_dm_dbg_reg_top.sv)
- [hw/ip/rv_dm/rtl/rv_dm_reg_pkg.sv](hw/ip/rv_dm/rtl/rv_dm_reg_pkg.sv)
- [hw/ip/rv_dm/rtl/rv_dm_regs_reg_top.sv](hw/ip/rv_dm/rtl/rv_dm_regs_reg_top.sv)
- [hw/ip/rv_dm/rv_dm.core](hw/ip/rv_dm/rv_dm.core)
- [hw/ip/tlul/generic_dv/tests/xbar_error_test.sv](hw/ip/tlul/generic_dv/tests/xbar_error_test.sv)
- [hw/ip/tlul/rtl/tlul_assert.sv](hw/ip/tlul/rtl/tlul_assert.sv)
- [hw/ip_templates/alert_handler/dv/env/alert_handler_scoreboard.sv.tpl](hw/ip_templates/alert_handler/dv/env/alert_handler_scoreboard.sv.tpl)
- [hw/ip_templates/flash_ctrl/dv/env/flash_ctrl_scoreboard.sv](hw/ip_templates/flash_ctrl/dv/env/flash_ctrl_scoreboard.sv)
- [hw/top_darjeeling/ip_autogen/alert_handler/dv/env/alert_handler_scoreboard.sv](hw/top_darjeeling/ip_autogen/alert_handler/dv/env/alert_handler_scoreboard.sv)
- [hw/top_earlgrey/ip_autogen/alert_handler/dv/env/alert_handler_scoreboard.sv](hw/top_earlgrey/ip_autogen/alert_handler/dv/env/alert_handler_scoreboard.sv)
- [hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/flash_ctrl_scoreboard.sv](hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/flash_ctrl_scoreboard.sv)

</details>



## Purpose and Scope

This page covers the `rv_dm` IP block: the RISC-V Debug Module used in OpenTitan to provide debug access to the Ibex core and attached bus peripherals. It documents the RTL structure, lifecycle-gated enablement logic, System Bus Access (SBA), the register interface, NDM reset tracking, and the UVM verification environment.

The `rv_dm` block wraps the [PULP riscv-dbg](https://github.com/pulp-platform/riscv-dbg) `dm_top` module, adapting it to OpenTitan's TL-UL interconnect and lifecycle control signals. For background on lifecycle states that gate debug access, see the Device Lifecycle Management page ([5.3]()). For chip-level integration context, see the Top-Level Generation page ([3.1]()).

Sources: [hw/ip/rv_dm/rtl/rv_dm.sv:5-90](), [hw/ip/rv_dm/data/rv_dm.hjson:4-12](), [hw/ip/rv_dm/doc/interfaces.md:1-4]()

---

## Architecture Overview

`rv_dm` acts as a bridge between the external debug interface (JTAG TAP or a TL-UL-based DMI) and the Ibex core plus the TL-UL system bus. All debug traffic—both to the core and outward to bus-attached memory—passes through lifecycle-controlled TL-UL gates.

```mermaid
graph TD
    subgraph "External_Debug_Interface"
        JTAG["jtag_i / jtag_o"]
        DMI["dbg_tl_d (TL-UL DMI)"]
    end

    subgraph "hw/ip/rv_dm/rtl/rv_dm.sv"
        TAP["dmi_jtag (JTAG TAP)"]
        DMIGATE["rv_dm_dmi_gate"]
        DMTOP["dm_top (PULP Debug Module)"]
        SBATGATE["tlul_lc_gate (SBA)"]
        ROMGATE["tlul_lc_gate (ROM/MEM)"]
        REGS["rv_dm_regs_reg_top (CSRs)"]
    end

    subgraph "Lifecycle_Control"
        LCDEBUG["lc_hw_debug_en_i"]
        LCDFT["lc_dft_en_i"]
        PMDEBUG["pinmux_hw_debug_en_i"]
        OTP["otp_dis_rv_dm_late_debug_i"]
        LATECSR["LATE_DEBUG_ENABLE CSR"]
    end

    subgraph "System_Connections"
        CPU["Ibex Core (debug_req_o)"]
        SYSBUS["sba_tl_h (TL-UL System Bus)"]
        MEMTL["mem_tl_d (Debug Memory)"]
        REGSTL["regs_tl_d (Regs TL-UL)"]
    end

    JTAG --> TAP
    DMI --> DMIGATE
    TAP -->|"DMI req/rsp"| DMTOP
    DMIGATE -->|"DMI req/rsp"| DMTOP
    DMTOP --> SBATGATE --> SYSBUS
    DMTOP --> CPU
    MEMTL --> ROMGATE --> DMTOP
    REGS --> LATECSR
    LCDEBUG --> DMTOP
    LCDFT --> DMTOP
    PMDEBUG --> TAP
    OTP --> DMTOP
    LATECSR --> DMTOP
    REGSTL --> REGS
```

Sources: [hw/ip/rv_dm/rtl/rv_dm.sv:5-90](), [hw/ip/rv_dm/data/rv_dm.hjson:4-120]()

---

## Key Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `IdcodeValue` | `logic [31:0]` | `32'h0000_0001` | RISC-V debug module JTAG ID code |
| `UseDmiInterface` | `bit` | `0` | When 1, a TLUL-based DMI interface is used. When 0, a JTAG TAP is used. |
| `CheriotSupport` | `bit` | `0` | When 1, cheriot_ena can select CHERIoT mode. When 0, CHERIoT logic is removed. |
| `SecVolatileRawUnlockEn` | `bit` | `1'b0` | Disable (0) or enable (1) volatile RAW UNLOCK capability (test chips only) |
| `TlulHostUserRsvdBits` | `logic[...]` | `'0` | TLUL user bits sent on outgoing transfers |
| `NrHarts` | `int` | `1` | Number of hardware threads in the system |

Sources: [hw/ip/rv_dm/data/rv_dm.hjson:50-97](), [hw/ip/rv_dm/rtl/rv_dm.sv:17-28]()

---

## Lifecycle-Gated Debug Enablement

Debug access is gated by a combination of lifecycle signals, OTP configuration, and a software-writable CSR. The gating logic implements a "late debug enable" policy for the DEV lifecycle state.

### Enable Logic

The core gating logic computes `lc_hw_debug_en_gated` based on the lifecycle state and late debug configuration. This determines if the Debug Module is functionally active.

| Lifecycle State | `otp_dis_rv_dm_late_debug` | `LATE_DEBUG_ENABLE` CSR | Result |
|---|---|---|---|
| TEST_UNLOCKED\*, RMA | any | any | Debug **always enabled** (via `lc_dft_en`) |
| DEV | `MuBi8True` | any | Debug **always enabled** (via `lc_hw_debug_en`) |
| DEV | `MuBi8False` (or invalid) | `MuBi32True` | Debug **conditionally enabled** |
| DEV | `MuBi8False` (or invalid) | other | Debug **disabled** |
| TEST_LOCKED\*, PROD\*, invalid | any | any | Debug **always disabled** |

### Signal Routing

Two separate enable paths exist:
- **Bus-side** (`lc_hw_debug_en_gated`): Gates `dm_top`, SBA TL gate, ROM/MEM TL gate, `debug_req_o`, and the `en_ifetch` signal.
- **TAP-side** (`pinmux_hw_debug_en_i`): Gates the JTAG input/output mux and the `dmi_en` signal. This is a **latched** copy from pinmux, kept stable during NDM reset so debug sessions survive system reset.

```mermaid
flowchart LR
    A["lc_hw_debug_en_i"] -->|"prim_lc_sync"| B["lc_hw_debug_en"]
    C["lc_dft_en_i"] -->|"prim_lc_sync"| D["lc_dft_en"]
    E["otp_dis_rv_dm_late_debug_i"] -->|"prim_mubi8_sync"| F["otp_dis_rv_dm_late_debug"]
    G["LATE_DEBUG_ENABLE CSR"] -->|"prim_mubi32_sync"| H["late_debug_enable"]
    B --> MUX["gen_mubi_mux"]
    D --> MUX
    F --> MUX
    H --> MUX
    MUX --> I["lc_hw_debug_en_gated"]
    I -->|"NDM latch"| J["lc_hw_debug_en_gated_ndm"]
    J -->|"LcEnSba"| K["tlul_lc_gate_sba"]
    J -->|"LcEnRom"| L["tlul_lc_gate_rom"]
    J -->|"LcEnDebugReq"| M["debug_req_o gate"]
    J -->|"LcEnResetReq"| N["ndmreset_req gate"]
    P["pinmux_hw_debug_en_i"] -->|"prim_lc_sync"| Q["pinmux_hw_debug_en"]
    Q -->|"PmEnJtag"| R["JTAG mux"]
    Q -->|"PmEnDmiReq"| S["dmi_en gate"]
```

Sources: [hw/ip/rv_dm/rtl/rv_dm.sv:37-63](), [hw/ip/rv_dm/data/rv_dm.hjson:108-190]()

---

## Interface Summary

### TL-UL Bus Interfaces

| Interface | Direction | Name | Description |
|---|---|---|---|
| `regs_tl_d` | Device | `regs` | Comportable CSR access; supports RACL |
| `mem_tl_d` | Device | `mem` | Debug memory window into PULP debug module |
| `dbg_tl_d` | Device | `dbg` | TL-UL DMI access (when `UseDmiInterface=1`) |
| `sba_tl_h` | Host | `sba` | System Bus Access outgoing transactions |

### Key Inter-Module Signals

| Signal | Direction | Type | Description |
|---|---|---|---|
| `lc_hw_debug_en_i` | In | `lc_tx_t` | Live LC hardware debug enable from LC controller |
| `lc_dft_en_i` | In | `lc_tx_t` | Live LC DFT enable from LC controller |
| `pinmux_hw_debug_en_i` | In | `lc_tx_t` | Latched debug enable from pinmux (gates JTAG side) |
| `lc_hw_debug_clr_i` | In | `lc_tx_t` | Debug clear signal (asserted when debug transitions off) |
| `lc_init_done_i` | In | `lc_tx_t` | LC initialization done (clears NDM latch) |
| `otp_dis_rv_dm_late_debug_i` | In | `mubi8_t` | OTP signal for late debug mode disablement |
| `unavailable_i` | In | `logic` | Hart unavailability (e.g. power down) |
| `ndmreset_req_o` | Out | `logic` | Non-debug module reset request |
| `dmactive_o` | Out | `logic` | Debug module active |
| `debug_req_o` | Out | `logic` | Async debug request to harts |

Sources: [hw/ip/rv_dm/rtl/rv_dm.sv:29-90](), [hw/ip/rv_dm/data/rv_dm.hjson:42-190](), [hw/ip/rv_dm/doc/interfaces.md:1-31]()

---

## RTL Module Hierarchy

```mermaid
graph TD
    RV_DM["rv_dm (rv_dm.sv)"]
    REGS["u_reg_regs (rv_dm_regs_reg_top.sv)"]
    SBGATE["u_tlul_lc_gate_sba (tlul_lc_gate)"]
    ROMGATE["u_tlul_lc_gate_rom (tlul_lc_gate)"]
    DMTOP["u_dm_top (dm_top)"]

    subgraph "JTAG_Path"
        DMIJTAG["dap (dmi_jtag)"]
    end

    subgraph "DMI_Path"
        DBGREG["u_rv_dm_dbg_reg_top (rv_dm_dbg_reg_top.sv)"]
        DMIGATE["u_rv_dm_dmi_gate (rv_dm_dmi_gate.sv)"]
    end

    subgraph "LC_Sync"
        LCDBG["u_prim_lc_sync_lc_hw_debug_en"]
        LCDFT["u_prim_lc_sync_lc_dft_en"]
    end

    RV_DM --> REGS
    RV_DM --> SBGATE
    RV_DM --> ROMGATE
    RV_DM --> DMTOP
    RV_DM --> DMIJTAG
    RV_DM --> DBGREG
    RV_DM --> DMIGATE
    RV_DM --> LCDBG
    RV_DM --> LCDFT
```

Sources: [hw/ip/rv_dm/rtl/rv_dm.sv:133-147](), [hw/ip/rv_dm/rv_dm.core:8-30]()

---

## NDM Reset Tracking

Non-Debug Module (NDM) reset allows the debug module to reset the rest of the system while keeping itself alive. The tracking logic ensures the debug session survives system reset.

```mermaid
sequenceDiagram
    participant DM as "dm_top"
    participant RV as "rv_dm (NDM logic)"
    participant SYS as "Rest of System"
    participant LC as "LC Controller"

    DM->>RV: "ndmreset_o asserted"
    RV->>SYS: "ndmreset_req_o asserted"
    SYS->>LC: "System reset"
    LC->>RV: "rst_lc_ni asserted"
    SYS->>LC: "System comes back up"
    LC->>RV: "lc_init_done_i asserted"
    DM->>RV: "ndmreset_o deasserted"
    RV->>DM: "ndmreset_ack_i"
```

Sources: [hw/ip/rv_dm/rtl/rv_dm.sv:58-68](), [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_ndmreset_req_vseq.sv:42-98]()

---

## System Bus Access (SBA)

The System Bus Access (SBA) unit allows an external debugger to read and write system memory via TL-UL (`sba_tl_h`) without halting the processor harts. SBA transactions are protected by lifecycle gating (`u_tlul_lc_gate_sba`) and integrity checks.

Sources: [hw/ip/rv_dm/rtl/rv_dm.sv:72-74](), [hw/ip/rv_dm/data/rv_dm.hjson:43]()

---

## UVM Verification Environment

### Environment Structure

```mermaid
graph TD
    TB["tb.sv"]
    ENV["rv_dm_env (rv_dm_env_pkg)"]
    CFG["rv_dm_env_cfg"]
    SCB["rv_dm_scoreboard"]

    subgraph "Agents"
        JTAG["m_jtag_agent (jtag_agent)"]
        TL_REGS["m_tl_agent_rv_dm_regs_reg_block"]
        TL_MEM["m_tl_agent_rv_dm_mem_reg_block"]
        TL_SBA["m_tl_sba_agent"]
    end

    subgraph "RAL_Models"
        DTM_RAL["jtag_dtm_ral"]
        DMI_RAL["jtag_dmi_ral"]
        MEM_RAL["tl_mem_ral"]
    end

    TB --> ENV
    ENV --> CFG
    ENV --> SCB
    ENV --> JTAG
    ENV --> TL_REGS
    ENV --> TL_MEM
    ENV --> TL_SBA
    CFG --> DTM_RAL
    CFG --> DMI_RAL
    CFG --> MEM_RAL
```

Sources: [hw/ip/rv_dm/dv/tb.sv:5-181](), [hw/ip/rv_dm/dv/env/rv_dm_env.sv:15-42]()

### Base Virtual Sequence: `rv_dm_base_vseq`

`rv_dm_base_vseq` provides randomized control over lifecycle pins and JTAG/DMI traffic during test execution.

Sources: [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_base_vseq.sv:5-110]()

### Test Sequences

| Sequence | Key Behavior |
|---|---|
| `rv_dm_smoke_vseq` | Checks IDCODE, `haltreq` to `debug_req_o`, `ndmreset` to `ndmreset_req_o`, and `unavailable_i` to `dmstatus`. |
| `rv_dm_ndmreset_req_vseq` | Asserts NDM reset via DMI, verifies `ndmreset_req_o`, checks reset completion state and hart availability. |
| `rv_dm_cmderr_busy_vseq` | Issues conflicting DMI accesses during ongoing abstract commands to verify `CmdErrBusy`. |
| `rv_dm_debug_disabled_vseq` | Verifies that when `lc_hw_debug_en=0`, all debug access is correctly blocked. |

Sources: [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_smoke_vseq.sv:1-156](), [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_ndmreset_req_vseq.sv:5-147](), [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_cmderr_busy_vseq.sv:1-20](), [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_debug_disabled_vseq.sv:1-20]()

---

