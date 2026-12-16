<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page Ibex Core Wrapper and SoC Proxy · fetched 2026-11-19 -->

# Ibex Core Wrapper and SoC Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl](hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl)
- [hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl](hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl)
- [hw/top_darjeeling/ip/soc_proxy/BUILD](hw/top_darjeeling/ip/soc_proxy/BUILD)
- [hw/top_darjeeling/ip/soc_proxy/README.md](hw/top_darjeeling/ip/soc_proxy/README.md)
- [hw/top_darjeeling/ip/soc_proxy/data/BUILD](hw/top_darjeeling/ip/soc_proxy/data/BUILD)
- [hw/top_darjeeling/ip/soc_proxy/data/soc_proxy.hjson](hw/top_darjeeling/ip/soc_proxy/data/soc_proxy.hjson)
- [hw/top_darjeeling/ip/soc_proxy/lint/soc_proxy.vlt](hw/top_darjeeling/ip/soc_proxy/lint/soc_proxy.vlt)
- [hw/top_darjeeling/ip/soc_proxy/lint/soc_proxy.waiver](hw/top_darjeeling/ip/soc_proxy/lint/soc_proxy.waiver)
- [hw/top_darjeeling/ip/soc_proxy/rtl/bat.sv](hw/top_darjeeling/ip/soc_proxy/rtl/bat.sv)
- [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy.sv](hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy.sv)
- [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy_core_reg_top.sv](hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy_core_reg_top.sv)
- [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy_ctn_reg_top.sv](hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy_ctn_reg_top.sv)
- [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy_pkg.sv](hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy_pkg.sv)
- [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy_reg_pkg.sv](hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy_reg_pkg.sv)
- [hw/top_darjeeling/ip/soc_proxy/soc_proxy.core](hw/top_darjeeling/ip/soc_proxy/soc_proxy.core)
- [hw/top_darjeeling/ip/soc_proxy/soc_proxy_pkg.core](hw/top_darjeeling/ip/soc_proxy/soc_proxy_pkg.core)
- [hw/top_darjeeling/ip_autogen/rv_core_ibex/data/rv_core_ibex.hjson](hw/top_darjeeling/ip_autogen/rv_core_ibex/data/rv_core_ibex.hjson)
- [hw/top_darjeeling/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv](hw/top_darjeeling/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv)
- [hw/top_earlgrey/ip_autogen/rv_core_ibex/data/rv_core_ibex.hjson](hw/top_earlgrey/ip_autogen/rv_core_ibex/data/rv_core_ibex.hjson)
- [hw/top_earlgrey/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv](hw/top_earlgrey/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv)
- [hw/top_englishbreakfast/ip_autogen/rv_core_ibex/data/rv_core_ibex.hjson](hw/top_englishbreakfast/ip_autogen/rv_core_ibex/data/rv_core_ibex.hjson)
- [hw/top_englishbreakfast/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv](hw/top_englishbreakfast/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv)

</details>



The purpose of this page is to document the implementation and architecture of the `rv_core_ibex` core wrapper template, its per-top instances across OpenTitan chips (Earl Grey, Darjeeling, and English Breakfast), the vendored Ibex RISC-V core integration, and the Darjeeling-specific `soc_proxy` IP block used for managing external SoC interrupts, alerts, resets, and base address translation.

---

## 1. `rv_core_ibex` Architecture and Templating

The `rv_core_ibex` IP block is a comportable IP template located under `hw/ip_templates/rv_core_ibex/` [hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl:1-149]() that instantiates the Ibex RISC-V CPU core and adapts its native instruction and data buses into TileLink Uncached Light (TL-UL) host interfaces [hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl:1-15]. It also provides configuration/status registers (`cfg`), handles crash dumps, manages escalation and NMI reception via the power manager, and interfaces with the Entropy Distribution Network (EDN) and Cryptographic Secure Random Number Generator (CSRNG).

### Key Architectural Features
- **Bus Interfaces**: Provides a TileLink host interface for instruction fetches (`corei`) [hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl:48], data accesses (`cored`) [hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl:50] (unless CHERIoT is enabled), and a TileLink device interface for configuration registers (`cfg`) [hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl:53].
- **Security Mechanisms**: Supports dual-core lockstep operation, instruction cache scrambling (`icache_otp_key`), register file integrity, physical memory protection (PMP / Smepmp), and hardware-driven alert generation (`fatal_hw_err`, `recov_hw_err`, `fatal_sw_err`, `recov_sw_err`) [hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl:61-83].
- **Power Management & Lifecycle Gating**: Interfaces with `lc_ctrl` and `pwrmgr` through `lc_cpu_en_i` and `pwrmgr_cpu_en_i` to cleanly gate execution and handle low-power entry/exit states [hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl:134-136].

```mermaid
graph TD
    subgraph "rv_core_ibex_tpl"
      A["rv_core_ibex.sv.tpl"] --> B["ibex_top"]
      A --> C["rv_core_ibex_cfg_reg_top"]
      A --> D["tlul_adapter_host (corei)"]
      A --> E["tlul_adapter_host (cored)"]
    end
    F["TopGen Autogen"] --> G["rv_core_ibex instance"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
*Sources: `hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl` [hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl:1-149](), `hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl` [hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl:1-208]()*

---

## 2. Per-Top Instantiation and Integration

The `topgen` autogeneration pipeline renders the `rv_core_ibex` template for each chip target (Earl Grey, Darjeeling, and English Breakfast) [hw/top_earlgrey/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv:1-155] [hw/top_darjeeling/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv:1-153] [hw/top_englishbreakfast/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv:1-153]().

### Top-Level Instantiation Parameters and Signals
- **Clock and Reset Domains**: Operates primarily on `clk_i` and `rst_ni`, with secondary clock domains for EDN (`clk_edn_i`), escalation receivers (`clk_esc_i`), and OTP key scrambling (`clk_otp_i`) [hw/top_earlgrey/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv:64-146].
- **Fetch Enable and Reset Control**: Controlled by power manager and lifecycle inputs to manage `rst_cpu_n_o` feedback to `rstmgr`.
- **NMI and Escalation**: Receives watchdog NMI signals (`nmi_wdog_i`) and hardware escalation signals (`esc_tx_i` / `esc_rx_o`) to trigger non-maskable interrupts or fatal state transitions [hw/top_earlgrey/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv:107-112].

---

## 3. Vendored Ibex Core & Sub-Modules

The actual CPU pipeline resides as a vendored dependency (`ibex_top`) instantiated within the wrapper. 
- **Pipeline Structure**: Implements a 3-stage or 4-stage pipeline depending on parameterization (RV32IMCB support with optional branch target ALU and instruction cache) [hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl:7-11].
- **Lockstep Module**: In secure configurations (`SecureIbex = 1`), a duplicate Ibex core runs in lockstep with a configurable cycle offset (`LockstepOffset`), signaling divergence via major internal alerts [hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl:43-44].
- **Instruction Cache (ICache)**: Integrates a 4 KiB 2-way set-associative instruction cache with scrambling supported by OTP key interfaces (`icache_otp_key_o` / `icache_otp_key_i`) [hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl:36-38, 140-141].

```mermaid
graph LR
    subgraph "rv_core_ibex"
      I["ibex_top"] --> J["ibex_core"]
      I --> K["ibex_lockstep"]
      I --> L["ibex_icache"]
      J --> M["corei_tl_h_o"]
      J --> N["cored_tl_h_o"]
    end
    
    style I fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
```
*Sources: `hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl` [hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl:1-149]()*

---

## 4. Darjeeling SoC Proxy (`soc_proxy`) IP

In the Darjeeling SoC architecture, the `soc_proxy` IP block (`hw/top_darjeeling/ip/soc_proxy/`) acts as an intermediary bridge facilitating the breakout of internal signals, buses, triggers, and resets to and from the external SoC environment [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy.sv:5-16], [hw/top_darjeeling/ip/soc_proxy/data/soc_proxy.hjson:5-8].

### Key Components of `soc_proxy`
1. **TL-UL Egress Port Muxing**: Combines multiple incoming TileLink host ports (`ctn_tl_i`, `dma_tl_h2d_i`, `misc_tl_h2d_i`) into a single egress stream using `tlul_socket_m1` [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy.sv:64-100].
2. **Base Address Translation (BAT)**: Implements `bat.sv` to translate addresses before they exit through access control ranges, using an `integrator_id_i` input [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy.sv:35-36, 102-109].
3. **GPIO Feed-Through**: Directs asynchronous general-purpose inputs (`cio_soc_gpi_i`) and outputs (`soc_gpo_async_i`) across the boundary with enable controls [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy.sv:38-40, 111-114].
4. **AON Wakeup and Reset Synchronization**: Synchronizes asynchronous external wakeup requests (`soc_wkup_async_i`) and reset requests (`soc_rst_req_async_i`) onto the Always-On (AON) clock domain (`clk_aon_i`) using robust multi-flop synchronizers and glitch filters (`prim_filter`) [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy.sv:154-174].
5. **LSIO Trigger Collator**: Synchronizes and collates low-speed I/O triggers from UART, SPI Host, and I2C peripherals into a unified `dma_lsio_trigger` vector [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy.sv:42-46, 176-212].

```mermaid
graph TD
    subgraph "soc_proxy"
      A["ctn_tl_i"] --> M["u_ctn_egress_mux"]
      B["dma_tl_h2d_i"] --> M
      C["misc_tl_h2d_i"] --> M
      M --> D["u_bat (Base Address Translation)"]
      D --> E["ctn_tl_h2d_o"]
      
      F["soc_wkup_async_i"] --> G["u_prim_flop_2sync_soc_wkup"] --> H["wkup_external_req_o"]
      I["soc_rst_req_async_i"] --> J["u_prim_filter_soc_rst_req"] --> K["rst_req_external_o"]
      
      L["uart_i / i2c_i / spi_i"] --> N["prim_flop_2sync"] --> O["dma_lsio_trigger_o"]
    end
    
    style A fill:none,stroke:#000,stroke-width:2px
    style M fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
```
*Sources: `hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy.sv` [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy.sv:1-221](), `hw/top_darjeeling/ip/soc_proxy/data/soc_proxy.hjson` [hw/top_darjeeling/ip/soc_proxy/data/soc_proxy.hjson:1-208]()*

---

