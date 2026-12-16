<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page ROM Controller and Memory Controllers · fetched 2026-11-19 -->

# ROM Controller and Memory Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/hmac/dv/cov/hmac_cov_excl.el](hw/ip/hmac/dv/cov/hmac_cov_excl.el)
- [hw/ip/hmac/dv/cov/hmac_unr_excl.el](hw/ip/hmac/dv/cov/hmac_unr_excl.el)
- [hw/ip/kmac/lint/sha3.waiver](hw/ip/kmac/lint/sha3.waiver)
- [hw/ip/lc_ctrl/rtl/lc_ctrl_pkg.sv](hw/ip/lc_ctrl/rtl/lc_ctrl_pkg.sv)
- [hw/ip/prim/fpv/prim_alert_rxtx_async_fatal_fpv.core](hw/ip/prim/fpv/prim_alert_rxtx_async_fatal_fpv.core)
- [hw/ip/prim/fpv/prim_alert_rxtx_async_fpv.core](hw/ip/prim/fpv/prim_alert_rxtx_async_fpv.core)
- [hw/ip/prim/fpv/prim_alert_rxtx_fatal_fpv.core](hw/ip/prim/fpv/prim_alert_rxtx_fatal_fpv.core)
- [hw/ip/prim/fpv/prim_alert_rxtx_fpv.core](hw/ip/prim/fpv/prim_alert_rxtx_fpv.core)
- [hw/ip/prim/fpv/prim_diff_decode_fpv.core](hw/ip/prim/fpv/prim_diff_decode_fpv.core)
- [hw/ip/prim/fpv/tb/prim_diff_decode_bind_fpv.sv](hw/ip/prim/fpv/tb/prim_diff_decode_bind_fpv.sv)
- [hw/ip/prim/fpv/tb/rxtx_after_load.tcl](hw/ip/prim/fpv/tb/rxtx_after_load.tcl)
- [hw/ip/prim/fpv/vip/prim_diff_decode_assert_fpv.sv](hw/ip/prim/fpv/vip/prim_diff_decode_assert_fpv.sv)
- [hw/ip/prim/lint/prim_secded.waiver](hw/ip/prim/lint/prim_secded.waiver)
- [hw/ip/prim/prim_secded.core](hw/ip/prim/prim_secded.core)
- [hw/ip/prim/rtl/prim_secded_inc.svh](hw/ip/prim/rtl/prim_secded_inc.svh)
- [hw/ip/prim/rtl/prim_secded_pkg.sv](hw/ip/prim/rtl/prim_secded_pkg.sv)
- [hw/ip/rom_ctrl/README.md](hw/ip/rom_ctrl/README.md)
- [hw/ip/rom_ctrl/data/rom_ctrl.hjson](hw/ip/rom_ctrl/data/rom_ctrl.hjson)
- [hw/ip/rom_ctrl/data/rom_ctrl_sec_cm_testplan.hjson](hw/ip/rom_ctrl/data/rom_ctrl_sec_cm_testplan.hjson)
- [hw/ip/rom_ctrl/data/rom_ctrl_testplan.hjson](hw/ip/rom_ctrl/data/rom_ctrl_testplan.hjson)
- [hw/ip/rom_ctrl/doc/interfaces.md](hw/ip/rom_ctrl/doc/interfaces.md)
- [hw/ip/rom_ctrl/doc/programmers_guide.md](hw/ip/rom_ctrl/doc/programmers_guide.md)
- [hw/ip/rom_ctrl/doc/rom_ctrl_blockdiag.svg](hw/ip/rom_ctrl/doc/rom_ctrl_blockdiag.svg)
- [hw/ip/rom_ctrl/doc/theory_of_operation.md](hw/ip/rom_ctrl/doc/theory_of_operation.md)
- [hw/ip/rom_ctrl/dv/cov/cover_reg_top.cfg](hw/ip/rom_ctrl/dv/cov/cover_reg_top.cfg)
- [hw/ip/rom_ctrl/dv/cov/rom_ctrl_cov_excl.el](hw/ip/rom_ctrl/dv/cov/rom_ctrl_cov_excl.el)
- [hw/ip/rom_ctrl/dv/env/rom_ctrl_env.core](hw/ip/rom_ctrl/dv/env/rom_ctrl_env.core)
- [hw/ip/rom_ctrl/dv/env/rom_ctrl_env.sv](hw/ip/rom_ctrl/dv/env/rom_ctrl_env.sv)
- [hw/ip/rom_ctrl/dv/env/rom_ctrl_env_cfg.sv](hw/ip/rom_ctrl/dv/env/rom_ctrl_env_cfg.sv)
- [hw/ip/rom_ctrl/dv/env/rom_ctrl_env_cov.sv](hw/ip/rom_ctrl/dv/env/rom_ctrl_env_cov.sv)
- [hw/ip/rom_ctrl/dv/env/rom_ctrl_env_pkg.sv](hw/ip/rom_ctrl/dv/env/rom_ctrl_env_pkg.sv)
- [hw/ip/rom_ctrl/dv/env/rom_ctrl_kmac_rsp_force_driver.svh](hw/ip/rom_ctrl/dv/env/rom_ctrl_kmac_rsp_force_driver.svh)
- [hw/ip/rom_ctrl/dv/env/rom_ctrl_kmac_rsp_force_item.svh](hw/ip/rom_ctrl/dv/env/rom_ctrl_kmac_rsp_force_item.svh)
- [hw/ip/rom_ctrl/dv/env/rom_ctrl_scoreboard.sv](hw/ip/rom_ctrl/dv/env/rom_ctrl_scoreboard.sv)
- [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_base_vseq.sv](hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_base_vseq.sv)
- [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_common_vseq.sv](hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_common_vseq.sv)
- [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_corrupt_sig_fatal_chk_vseq.sv](hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_corrupt_sig_fatal_chk_vseq.sv)
- [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_kmac_err_chk_vseq.sv](hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_kmac_err_chk_vseq.sv)
- [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_override_digest_seq.svh](hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_override_digest_seq.svh)
- [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_skip_middle_with_digest_vseq.svh](hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_skip_middle_with_digest_vseq.svh)
- [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_smoke_vseq.sv](hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_smoke_vseq.sv)
- [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_throughput_vseq.sv](hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_throughput_vseq.sv)
- [hw/ip/rom_ctrl/dv/formal/rom_ctrl_formal_cfg.hjson](hw/ip/rom_ctrl/dv/formal/rom_ctrl_formal_cfg.hjson)
- [hw/ip/rom_ctrl/dv/formal/rom_ctrl_fpv.core](hw/ip/rom_ctrl/dv/formal/rom_ctrl_fpv.core)
- [hw/ip/rom_ctrl/dv/formal/tb.sv](hw/ip/rom_ctrl/dv/formal/tb.sv)
- [hw/ip/rom_ctrl/dv/formal/verify.tcl](hw/ip/rom_ctrl/dv/formal/verify.tcl)
- [hw/ip/rom_ctrl/dv/rom_ctrl_base_sim_cfg.hjson](hw/ip/rom_ctrl/dv/rom_ctrl_base_sim_cfg.hjson)
- [hw/ip/rom_ctrl/dv/rom_ctrl_ifs.core](hw/ip/rom_ctrl/dv/rom_ctrl_ifs.core)
- [hw/ip/rom_ctrl/dv/rom_ctrl_sim.core](hw/ip/rom_ctrl/dv/rom_ctrl_sim.core)
- [hw/ip/rom_ctrl/dv/tb/rom_ctrl_bound_if.sv](hw/ip/rom_ctrl/dv/tb/rom_ctrl_bound_if.sv)
- [hw/ip/rom_ctrl/dv/tb/rom_ctrl_compare_bound_if.sv](hw/ip/rom_ctrl/dv/tb/rom_ctrl_compare_bound_if.sv)
- [hw/ip/rom_ctrl/dv/tb/rom_ctrl_compare_if.sv](hw/ip/rom_ctrl/dv/tb/rom_ctrl_compare_if.sv)
- [hw/ip/rom_ctrl/dv/tb/rom_ctrl_fsm_bound_if.sv](hw/ip/rom_ctrl/dv/tb/rom_ctrl_fsm_bound_if.sv)
- [hw/ip/rom_ctrl/dv/tb/rom_ctrl_fsm_if.sv](hw/ip/rom_ctrl/dv/tb/rom_ctrl_fsm_if.sv)
- [hw/ip/rom_ctrl/dv/tb/rom_ctrl_if.sv](hw/ip/rom_ctrl/dv/tb/rom_ctrl_if.sv)
- [hw/ip/rom_ctrl/dv/tb/tb.sv](hw/ip/rom_ctrl/dv/tb/tb.sv)
- [hw/ip/rom_ctrl/rtl/rom_ctrl.sv](hw/ip/rom_ctrl/rtl/rom_ctrl.sv)
- [hw/ip/rom_ctrl/rtl/rom_ctrl_pkg.sv](hw/ip/rom_ctrl/rtl/rom_ctrl_pkg.sv)
- [hw/ip/rom_ctrl/util/mem.py](hw/ip/rom_ctrl/util/mem.py)
- [hw/ip/rom_ctrl/util/scramble_image.py](hw/ip/rom_ctrl/util/scramble_image.py)
- [hw/ip/rram_ctrl/README.md](hw/ip/rram_ctrl/README.md)
- [hw/ip/rram_ctrl/data/rram_ctrl.hjson](hw/ip/rram_ctrl/data/rram_ctrl.hjson)
- [hw/ip/rram_ctrl/data/rram_ctrl_sec_cm_testplan.hjson](hw/ip/rram_ctrl/data/rram_ctrl_sec_cm_testplan.hjson)
- [hw/ip/rram_ctrl/data/rram_ctrl_testplan.hjson](hw/ip/rram_ctrl/data/rram_ctrl_testplan.hjson)
- [hw/ip/rram_ctrl/doc/interfaces.md](hw/ip/rram_ctrl/doc/interfaces.md)
- [hw/ip/rram_ctrl/doc/programmers_guide.md](hw/ip/rram_ctrl/doc/programmers_guide.md)
- [hw/ip/rram_ctrl/doc/registers.md](hw/ip/rram_ctrl/doc/registers.md)
- [hw/ip/rram_ctrl/doc/rram_organization.svg](hw/ip/rram_ctrl/doc/rram_organization.svg)
- [hw/ip/rram_ctrl/doc/rram_subsystem.svg](hw/ip/rram_ctrl/doc/rram_subsystem.svg)
- [hw/ip/rram_ctrl/doc/theory_of_operation.md](hw/ip/rram_ctrl/doc/theory_of_operation.md)
- [hw/ip/rram_ctrl/rram_ctrl.core](hw/ip/rram_ctrl/rram_ctrl.core)
- [hw/ip/rram_ctrl/rtl/rram_ctrl.sv](hw/ip/rram_ctrl/rtl/rram_ctrl.sv)
- [hw/ip/rram_ctrl/rtl/rram_ctrl_arb.sv](hw/ip/rram_ctrl/rtl/rram_ctrl_arb.sv)
- [hw/ip/rram_ctrl/rtl/rram_ctrl_core_reg_top.sv](hw/ip/rram_ctrl/rtl/rram_ctrl_core_reg_top.sv)
- [hw/ip/rram_ctrl/rtl/rram_ctrl_lcmgr.sv](hw/ip/rram_ctrl/rtl/rram_ctrl_lcmgr.sv)
- [hw/ip/rram_ctrl/rtl/rram_ctrl_mp.sv](hw/ip/rram_ctrl/rtl/rram_ctrl_mp.sv)
- [hw/ip/rram_ctrl/rtl/rram_ctrl_mp_region_sel.sv](hw/ip/rram_ctrl/rtl/rram_ctrl_mp_region_sel.sv)
- [hw/ip/rram_ctrl/rtl/rram_ctrl_otp.sv](hw/ip/rram_ctrl/rtl/rram_ctrl_otp.sv)
- [hw/ip/rram_ctrl/rtl/rram_ctrl_pkg.sv](hw/ip/rram_ctrl/rtl/rram_ctrl_pkg.sv)
- [hw/ip/rram_ctrl/rtl/rram_ctrl_rd.sv](hw/ip/rram_ctrl/rtl/rram_ctrl_rd.sv)
- [hw/ip/rram_ctrl/rtl/rram_ctrl_reg_pkg.sv](hw/ip/rram_ctrl/rtl/rram_ctrl_reg_pkg.sv)
- [hw/ip/rram_ctrl/rtl/rram_ctrl_region_cfg.sv](hw/ip/rram_ctrl/rtl/rram_ctrl_region_cfg.sv)
- [hw/ip/rram_ctrl/rtl/rram_ctrl_wr.sv](hw/ip/rram_ctrl/rtl/rram_ctrl_wr.sv)
- [hw/ip/rram_ctrl/rtl/rram_phy.sv](hw/ip/rram_ctrl/rtl/rram_phy.sv)
- [hw/ip/rram_ctrl/rtl/rram_phy_rd.sv](hw/ip/rram_ctrl/rtl/rram_phy_rd.sv)
- [hw/ip/rram_ctrl/rtl/rram_phy_rd_buffer.sv](hw/ip/rram_ctrl/rtl/rram_phy_rd_buffer.sv)
- [hw/ip/rram_ctrl/rtl/rram_phy_wr.sv](hw/ip/rram_ctrl/rtl/rram_phy_wr.sv)
- [hw/ip/rram_ctrl/rtl/rram_scramble.sv](hw/ip/rram_ctrl/rtl/rram_scramble.sv)
- [hw/ip/spi_device/dv/cov/spi_device_1r1w_unr_cov_excl.el](hw/ip/spi_device/dv/cov/spi_device_1r1w_unr_cov_excl.el)
- [hw/ip/spi_device/dv/cov/spi_device_2p_unr_cov_excl.el](hw/ip/spi_device/dv/cov/spi_device_2p_unr_cov_excl.el)
- [hw/ip/spi_device/rtl/spi_device.sv](hw/ip/spi_device/rtl/spi_device.sv)
- [hw/ip/spi_host/rtl/spi_host_data_fifos.sv](hw/ip/spi_host/rtl/spi_host_data_fifos.sv)
- [hw/ip/spi_host/rtl/spi_host_shift_register.sv](hw/ip/spi_host/rtl/spi_host_shift_register.sv)
- [hw/ip/spi_host/rtl/spi_host_window.sv](hw/ip/spi_host/rtl/spi_host_window.sv)
- [hw/ip/sram_ctrl/data/sram_ctrl.hjson](hw/ip/sram_ctrl/data/sram_ctrl.hjson)
- [hw/ip/sram_ctrl/doc/interfaces.md](hw/ip/sram_ctrl/doc/interfaces.md)
- [hw/ip/sram_ctrl/doc/programmers_guide.md](hw/ip/sram_ctrl/doc/programmers_guide.md)
- [hw/ip/sram_ctrl/doc/theory_of_operation.md](hw/ip/sram_ctrl/doc/theory_of_operation.md)
- [hw/ip/sram_ctrl/rtl/sram_ctrl.sv](hw/ip/sram_ctrl/rtl/sram_ctrl.sv)
- [hw/ip/tlul/adapter_racl.core](hw/ip/tlul/adapter_racl.core)
- [hw/ip/tlul/adapter_sram_racl.core](hw/ip/tlul/adapter_sram_racl.core)
- [hw/ip/tlul/lint/tlul_adapter_racl.vlt](hw/ip/tlul/lint/tlul_adapter_racl.vlt)
- [hw/ip/tlul/lint/tlul_adapter_racl.waiver](hw/ip/tlul/lint/tlul_adapter_racl.waiver)
- [hw/ip/tlul/rtl/tlul_adapter_racl.sv](hw/ip/tlul/rtl/tlul_adapter_racl.sv)
- [hw/ip/tlul/rtl/tlul_adapter_reg_racl.sv](hw/ip/tlul/rtl/tlul_adapter_reg_racl.sv)
- [hw/ip/tlul/rtl/tlul_adapter_sram.sv](hw/ip/tlul/rtl/tlul_adapter_sram.sv)
- [hw/ip/tlul/rtl/tlul_adapter_sram_racl.sv](hw/ip/tlul/rtl/tlul_adapter_sram_racl.sv)
- [hw/ip_templates/otp_ctrl/README.md.tpl](hw/ip_templates/otp_ctrl/README.md.tpl)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/README.md](hw/top_darjeeling/ip_autogen/otp_ctrl/README.md)
- [hw/top_darjeeling/rtl/autogen/darjeeling_pd_aon.sv](hw/top_darjeeling/rtl/autogen/darjeeling_pd_aon.sv)
- [hw/top_earlgrey/formal/top_earlgrey_fpv_prim_cfgs.hjson](hw/top_earlgrey/formal/top_earlgrey_fpv_prim_cfgs.hjson)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/README.md](hw/top_earlgrey/ip_autogen/otp_ctrl/README.md)
- [util/design/data/secded_cfg.hjson](util/design/data/secded_cfg.hjson)
- [util/design/gen-flash-img.py](util/design/gen-flash-img.py)
- [util/design/gen-rram-img.py](util/design/gen-rram-img.py)
- [util/design/secded_gen.py](util/design/secded_gen.py)
- [util/design/test_secded_gen.py](util/design/test_secded_gen.py)

</details>



This section covers the architecture, implementation, verification environment, and host tooling for OpenTitan's memory subsystem IPs. This includes the ROM Controller (`rom_ctrl`), SRAM Controller (`sram_ctrl`) alongside Tile-Link SRAM adapters (`tlul_adapter_sram`), and the Darjeeling-class RRAM Controller (`rram_ctrl`) with its vendor macro interface.

---

## 1. ROM Controller (`rom_ctrl`)

The ROM Controller (`rom_ctrl`) manages the internal boot ROM, ensuring data integrity, confidentiality via address/data scrambling, and boot-time integrity checks using the KMAC hardware accelerator before releasing execution control to the power manager (`pwrmgr`) and key manager (`keymgr`).

### Implementation & Scrambled ROM
The ROM Controller interfaces with a physical ROM primitive (`prim_rom`) and supports hardware scrambling using the PRINCE cipher [hw/ip/rom_ctrl/rtl/rom_ctrl.sv:1-189](). Scrambling protects boot code from physical probing and fault injection. If scrambling is disabled via the `SecDisableScrambling` parameter, a raw 32-bit image is stored with on-the-fly ECC generation [hw/ip/rom_ctrl/rtl/rom_ctrl.sv:71-76]().

When scrambling is enabled, `rom_ctrl` transmits unshared data blocks to the KMAC application interface using a 64-bit request interface with byte enables [hw/ip/rom_ctrl/rtl/rom_ctrl.sv:132-152]().

```mermaid
graph TD
    subgraph "rom_ctrl.sv"
        A["rom_tl_i (TileLink Bus)"] --> B["u_tl_adapter_rom"]
        C["rom_cfg_i"] --> D["gen_rom_scramble_enabled.u_rom"]
        D --> E["prince_cipher"]
        E --> F["kmac_data_o"]
    end
    F --> G["kmac (SHA-3 / cSHAKE)"]
    G --> H["kmac_data_i"]
    H --> I["rom_ctrl_checker"]
    I --> J["pwrmgr_data_o"]
    I --> K["keymgr_data_o"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [hw/ip/rom_ctrl/rtl/rom_ctrl.sv:1-156]()*

### KMAC Digest Check and Boot FSM
During boot, `rom_ctrl` reads the entire contents of the ROM, streams them through the KMAC interface to compute a cryptographic digest, and compares the resulting digest against the expected digest embedded in the top words of the ROM image. 

The finite state machine (`rom_ctrl_fsm`) enforces strict control-flow checks. If a mismatch occurs, or if internal counters and state signals experience faults or unauthorized tampering, the FSM transitions to an invalid state, asserts fatal alerts, and prevents the assertion of `pwrmgr_data_o.done` [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_corrupt_sig_fatal_chk_vseq.sv:13-52]().

### DV Environment and Verification
The `rom_ctrl` verification environment uses UVM with a custom scoreboard (`rom_ctrl_scoreboard`) [hw/ip/rom_ctrl/dv/env/rom_ctrl_scoreboard.sv:8-44]() and environment configuration (`rom_ctrl_env_cfg`) [hw/ip/rom_ctrl/dv/env/rom_ctrl_env_cfg.sv:5-101](). It tracks requests sent to KMAC (`write_kmac_req`) [hw/ip/rom_ctrl/dv/env/rom_ctrl_scoreboard.sv:56-108]() and validates incoming responses against backdoor memory reads.

Specialized virtual sequences such as `rom_ctrl_corrupt_sig_fatal_chk_vseq` inject faults into FSM states, address counters, and multiplexer select signals to verify that fatal alerts are correctly raised [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_corrupt_sig_fatal_chk_vseq.sv:5-96]().

```mermaid
graph TD
    subgraph "rom_ctrl_dv_env"
        A["rom_ctrl_virtual_sequencer"] --> B["rom_ctrl_base_vseq"]
        B --> C["rom_ctrl_corrupt_sig_fatal_chk_vseq"]
        D["rom_ctrl_scoreboard"] --> E["write_kmac_req"]
        D --> F["write_kmac_txn"]
        G["rom_ctrl_env_cfg"] --> H["kmac_app_agent_cfg"]
    end
    C --> I["tb.dut.gen_fsm_scramble_enabled.u_checker_fsm"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [hw/ip/rom_ctrl/dv/env/rom_ctrl_scoreboard.sv:8-66](), [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_corrupt_sig_fatal_chk_vseq.sv:5-27]()ခင်*

### Image Scrambling Tooling (`scramble_image.py`)
Host-side ROM and SRAM images are scrambled prior to flashing or simulation loading using `hw/ip/rom_ctrl/util/scramble_image.py`. This script reads top-level HJSON configuration files and secret parameters to apply PRINCE encryption and SECDED ECC generation matching the hardware configuration [hw/ip/rom_ctrl/util/scramble_image.py:29-71]().

---

## 2. SRAM Controller & TL-UL Adapters (`sram_ctrl`)

The SRAM controller (`sram_ctrl`) manages internal single-port RAM primitives (`prim_ram_1p_scr`), providing address/data scrambling, execution permission checks (`otp_en_sram_ifetch_i`), sideloaded encryption keys from OTP, and life-cycle escalation bindings [hw/ip/sram_ctrl/rtl/sram_ctrl.sv:10-84]().

### Tile-Link SRAM Adapter (`tlul_adapter_sram`)
The Tile-Link UL adapter (`tlul_adapter_sram`) bridges standard TL-UL host requests to SRAM-like memory interfaces. 

```mermaid
graph TD
    subgraph "tlul_adapter_sram.sv"
        A["tl_h2d_t (A Channel)"] --> B["tlul_adapter_sram"]
        B --> C["req_o"]
        B --> D["we_o"]
        B --> E["addr_o"]
        B --> F["wdata_o"]
        G["rdata_i"] --> B
        H["rvalid_i"] --> B
        B --> I["tl_d2h_t (D Channel)"]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [hw/ip/tlul/rtl/tlul_adapter_sram.sv:60-116]()*

Key behaviors of `tlul_adapter_sram`:
- **Timing Decoupling**: There is no combinational path between A channel input signals (including `a_valid`) and `a_ready` to prevent long timing paths [hw/ip/tlul/rtl/tlul_adapter_sram.sv:14-20]().
- **Error Responses**: If the underlying memory is not ready (`gnt_i` is low) or protocol/integrity errors occur, the adapter can generate D channel error responses locally without forwarding requests to the memory primitive [hw/ip/tlul/rtl/tlul_adapter_sram.sv:21-27]().
- **RACL Integration**: Supports Register Access Control Lists (RACL) and policy filtering for multi-master isolation [hw/ip/sram_ctrl/rtl/sram_ctrl.sv:38-66]().

---

## 3. RRAM Controller and Macro (`rram_ctrl`)

The RRAM controller (`rram_ctrl`) manages integrated non-volatile resistive RAM (RRAM) memories designed for Darjeeling-class chips. It provides memory-mapped read access (`host_tl`) and configuration/operation access (`core_tl`) [hw/ip/rram_ctrl/rtl/rram_ctrl.sv:19-55]().

### Architecture and Interfaces
The controller interfaces with a third-party RRAM macro and handles the following subsystems:
- **Partitions**: Distinguishes between data and info partitions, supporting page-level memory protection and ECC [hw/ip/rram_ctrl/data/rram_ctrl.hjson:8-16]().
- **OTP Emulation**: Manages read, write, and zeroize requests directed to the emulated OTP region within RRAM via a read-set-write algorithm [hw/ip/rram_ctrl/data/rram_ctrl.hjson:13-14]().
- **Life Cycle and RMA**: Integrates with the Life Cycle Controller to handle `rma_req_i`, seed loading, and secure wipe operations [hw/ip/rram_ctrl/rtl/rram_ctrl.sv:41-68]().
- **Sideload Keys**: Interfaces with `otp_ctrl` for scrambled memory keys [hw/ip/rram_ctrl/rtl/rram_ctrl.sv:57-61]().

```mermaid
graph TD
    subgraph "rram_ctrl.sv"
        A["core_tl_i / host_tl_i"] --> B["rram_ctrl_core"]
        C["lc_creator_seed_sw_rw_en_i"] --> D["rram_ctrl_lcmgr"]
        E["otp_macro_i"] --> F["rram_ctrl_otp"]
        B --> G["rram_ctrl_arb"]
        D --> G
        F --> G
        G --> H["rram_macro_o (RRAM Macro)"]
    end
    H --> I["rram_macro_i"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [hw/ip/rram_ctrl/rtl/rram_ctrl.sv:19-85]()*

---

## Sources
- [hw/ip/rram_ctrl/data/rram_ctrl.hjson]()
- [hw/ip/rom_ctrl/dv/env/rom_ctrl_scoreboard.sv]()
- [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_corrupt_sig_fatal_chk_vseq.sv]()
- [hw/ip/rram_ctrl/rtl/rram_ctrl.sv]()
- [hw/ip/rom_ctrl/rtl/rom_ctrl.sv]()
- [hw/ip/rram_ctrl/doc/registers.md]()
- [hw/ip/sram_ctrl/rtl/sram_ctrl.sv]()
- [hw/ip/rom_ctrl/dv/env/rom_ctrl_env_cfg.sv]()
- [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_base_vseq.sv]()
- [hw/ip/rom_ctrl/util/scramble_image.py]()
- [hw/ip/tlul/rtl/tlul_adapter_sram.sv]()
- [hw/ip/rom_ctrl/dv/cov/rom_ctrl_cov_excl.el]()

---

