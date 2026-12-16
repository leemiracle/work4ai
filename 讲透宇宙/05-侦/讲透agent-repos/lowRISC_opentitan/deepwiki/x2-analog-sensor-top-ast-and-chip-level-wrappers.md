<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page Analog Sensor Top (AST) and Chip-Level Wrappers · fetched 2026-11-19 -->

# Analog Sensor Top (AST) and Chip-Level Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/prim_generic/prim_generic_ram_1p.core](hw/ip/prim_generic/prim_generic_ram_1p.core)
- [hw/ip/prim_generic/prim_generic_ram_1r1w.core](hw/ip/prim_generic/prim_generic_ram_1r1w.core)
- [hw/ip/prim_generic/prim_generic_ram_2p.core](hw/ip/prim_generic/prim_generic_ram_2p.core)
- [hw/ip/prim_xilinx/prim_xilinx_ram_1p.core](hw/ip/prim_xilinx/prim_xilinx_ram_1p.core)
- [hw/top_darjeeling/chip_darjeeling_asic.core](hw/top_darjeeling/chip_darjeeling_asic.core)
- [hw/top_darjeeling/dv/env/chip_if.sv](hw/top_darjeeling/dv/env/chip_if.sv)
- [hw/top_darjeeling/top_darjeeling.core](hw/top_darjeeling/top_darjeeling.core)
- [hw/top_earlgrey/chip_earlgrey_asic.core](hw/top_earlgrey/chip_earlgrey_asic.core)
- [hw/top_earlgrey/chip_earlgrey_cw340.core](hw/top_earlgrey/chip_earlgrey_cw340.core)
- [hw/top_earlgrey/chip_earlgrey_verilator.core](hw/top_earlgrey/chip_earlgrey_verilator.core)
- [hw/top_earlgrey/data/clocks.xdc](hw/top_earlgrey/data/clocks.xdc)
- [hw/top_earlgrey/data/clocks_cw341.xdc](hw/top_earlgrey/data/clocks_cw341.xdc)
- [hw/top_earlgrey/data/pins_cw341.xdc](hw/top_earlgrey/data/pins_cw341.xdc)
- [hw/top_earlgrey/data/placement.xdc](hw/top_earlgrey/data/placement.xdc)
- [hw/top_earlgrey/data/xbar_main.hjson](hw/top_earlgrey/data/xbar_main.hjson)
- [hw/top_earlgrey/dv/env/ast_ext_clk_if.sv](hw/top_earlgrey/dv/env/ast_ext_clk_if.sv)
- [hw/top_earlgrey/dv/env/ast_supply_if.sv](hw/top_earlgrey/dv/env/ast_supply_if.sv)
- [hw/top_earlgrey/dv/env/chip_if.sv](hw/top_earlgrey/dv/env/chip_if.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_adc_ctrl_sleep_debug_cable_wakeup_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_adc_ctrl_sleep_debug_cable_wakeup_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_ast_clk_rst_inputs_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_ast_clk_rst_inputs_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_deep_power_glitch_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_deep_power_glitch_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_main_power_glitch_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_main_power_glitch_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_pwrmgr_deep_sleep_all_wake_ups_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_pwrmgr_deep_sleep_all_wake_ups_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_sensor_ctrl_status_intr_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_sensor_ctrl_status_intr_vseq.sv)
- [hw/top_earlgrey/dv/sva/top_earlgrey_bind.sv](hw/top_earlgrey/dv/sva/top_earlgrey_bind.sv)
- [hw/top_earlgrey/formal/conn_csvs/ast_infra.csv](hw/top_earlgrey/formal/conn_csvs/ast_infra.csv)
- [hw/top_earlgrey/ip/ast/ast.core](hw/top_earlgrey/ip/ast/ast.core)
- [hw/top_earlgrey/ip/ast/data/ast.hjson](hw/top_earlgrey/ip/ast/data/ast.hjson)
- [hw/top_earlgrey/ip/ast/lint/ast.vlt](hw/top_earlgrey/ip/ast/lint/ast.vlt)
- [hw/top_earlgrey/ip/ast/lint/ast.waiver](hw/top_earlgrey/ip/ast/lint/ast.waiver)
- [hw/top_earlgrey/ip/ast/rtl/ast.sv](hw/top_earlgrey/ip/ast/rtl/ast.sv)
- [hw/top_earlgrey/ip/ast/rtl/ast_intraip_pkg.sv](hw/top_earlgrey/ip/ast/rtl/ast_intraip_pkg.sv)
- [hw/top_earlgrey/ip/ast/rtl/ast_part_primary.sv](hw/top_earlgrey/ip/ast/rtl/ast_part_primary.sv)
- [hw/top_earlgrey/ip/ast/rtl/ast_part_secondary.sv](hw/top_earlgrey/ip/ast/rtl/ast_part_secondary.sv)
- [hw/top_earlgrey/ip/ast/rtl/ast_pkg.sv](hw/top_earlgrey/ip/ast/rtl/ast_pkg.sv)
- [hw/top_earlgrey/padring.core](hw/top_earlgrey/padring.core)
- [hw/top_earlgrey/syn/chip_earlgrey_asic.sdc](hw/top_earlgrey/syn/chip_earlgrey_asic.sdc)
- [hw/top_earlgrey/syn/chip_earlgrey_asic_nonzero_upf_vals.tcl](hw/top_earlgrey/syn/chip_earlgrey_asic_nonzero_upf_vals.tcl)
- [hw/top_earlgrey/top_earlgrey.core](hw/top_earlgrey/top_earlgrey.core)
- [hw/top_englishbreakfast/chip_englishbreakfast_cw305.core](hw/top_englishbreakfast/chip_englishbreakfast_cw305.core)
- [hw/top_englishbreakfast/data/clocks.xdc](hw/top_englishbreakfast/data/clocks.xdc)
- [hw/top_englishbreakfast/top_englishbreakfast.core](hw/top_englishbreakfast/top_englishbreakfast.core)
- [hw/top_englishbreakfast/top_englishbreakfast_racl_pkg.core](hw/top_englishbreakfast/top_englishbreakfast_racl_pkg.core)
- [rules/opentitan/qemu.bzl](rules/opentitan/qemu.bzl)

</details>



## Purpose and Scope
This page details the Analog Sensor Top (AST) analog block model, the chip-level verification interface (`chip_if`), padring integration, chip-level wrappers across different deployment targets (ASIC, CW340/CW341 FPGA, and Verilator simulation), and the synthesis/timing constraints (SDC/XDC) used within the OpenTitan hardware ecosystem.

---

## 1. Analog Sensor Top (AST) Architecture

The Analog Sensor Top (`ast`) is a mixed-signal IP block responsible for power management, clock generation, voltage/temperature/clock sensing, entropy generation, and analog testing [hw/top_earlgrey/ip/ast/rtl/ast.sv:9-11](). Because analog requirements differ between technology nodes, the AST is wrapped and partitioned per top-level design. 

In OpenTitan architectures (such as Earl Grey), the AST is split into primary and secondary partitions corresponding to the main and always-on (AON) power domains:
* **Primary Partition (`ast_part_primary`)**: Resides in the main power domain and handles the TL-UL register interface [hw/top_earlgrey/ip/ast/rtl/ast_part_primary.sv:72-86](), main domain oscillators (SYS, IO, USB) [hw/top_earlgrey/ip/ast/rtl/ast_part_primary.sv:173-178](), and entropy/RNG streaming [hw/top_earlgrey/ip/ast/rtl/ast_part_primary.sv:24-30]().
* **Secondary Partition (`ast_part_secondary`)**: Resides in the AON power domain, handling power-on-reset (`rstmgr_por_n_o`), power status indication (`ast_pwst_h_o`), and always-on clock buffers (`u_clk_aon_buf`) [hw/top_earlgrey/ip/ast/rtl/ast_part_secondary.sv:38-41, 137-144]().

### AST Component Mapping Diagram

```mermaid
graph TD
    subgraph "MainDomain"
        AST_Pri["ast_part_primary.sv"]
        SYS_Clk["sys_clk.sv"]
        IO_Clk["io_clk.sv"]
        USB_Clk["usb_clk.sv"]
    end

    subgraph "AONDomain"
        AST_Sec["ast_part_secondary.sv"]
        AON_Buf["u_clk_aon_buf"]
    end

    AST_Top["ast.sv"] --> AST_Pri
    AST_Top --> AST_Sec
    AST_Pri --> SYS_Clk
    AST_Pri --> IO_Clk
    AST_Pri --> USB_Clk
    AST_Sec --> AON_Buf
```
**Sources:** `hw/top_earlgrey/ip/ast/rtl/ast.sv` [hw/top_earlgrey/ip/ast/rtl/ast.sv:15-119](), `hw/top_earlgrey/ip/ast/rtl/ast_part_primary.sv` [hw/top_earlgrey/ip/ast/rtl/ast_part_primary.sv:14-66](), `hw/top_earlgrey/ip/ast/rtl/ast_part_secondary.sv` [hw/top_earlgrey/ip/ast/rtl/ast_part_secondary.sv:15-98]()

---

## 2. Chip-Level Verification Interface (`chip_if`)

The chip-level verification interface (`chip_if`) serves as the top-level gateway between chip IO pads and functional verification agents in UVM environments [hw/top_earlgrey/dv/env/chip_if.sv:6-10](). It defines hierarchical path macros (`TOP_HIER`, `PD_MAIN_HIER`, `PD_AON_HIER`, and peripheral paths like `AES_HIER`, `UART_HIER`) to peer directly into DUT internal structures [hw/top_earlgrey/dv/env/chip_if.sv:33-80]().

### Key Features of `chip_if`
* **IO Signal Management**: Exposes direct IO (`dios`) and muxed IO (`mios`) wires along with `pins_if` helper interfaces [hw/top_earlgrey/dv/env/chip_if.sv:92-97]().
* **Weak Pull Configuration**: `cfg_default_weak_pulls_on_dios` applies safe default pull-downs (and pull-ups for active-low lines like `PorN` or `UsbP`) to avoid `X` propagation or SVA failures when agents are disconnected [hw/top_earlgrey/dv/env/chip_if.sv:112-141]().
* **X-Propagation Monitoring**: Continuously monitors muxed pads to detect multi-driver contention (where multiple peripherals attempt to drive the same muxed pad simultaneously) [hw/top_earlgrey/dv/env/chip_if.sv:143-147]().

### Chip Interface Verification Architecture

```mermaid
graph TD
    subgraph "Testbench"
        UVM_Env["UVM Environment"]
        Chip_IF["chip_if.sv"]
    end

    subgraph "DUT_Hierarchy"
        Top["top_earlgrey"]
        MainPD["earlgrey_pd_main"]
        AonPD["earlgrey_pd_aon"]
    end

    Chip_IF -->|Binds to| Top
    Chip_IF -->|Defines Macros| MainPD
    Chip_IF -->|Defines Macros| AonPD
    UVM_Env -->|Config DB| Chip_IF
```
**Sources:** `hw/top_earlgrey/dv/env/chip_if.sv` [hw/top_earlgrey/dv/env/chip_if.sv:20-147](), `hw/top_darjeeling/dv/env/chip_if.sv` [hw/top_darjeeling/dv/env/chip_if.sv:20-137]()

---

## 3. Padring and IO Infrastructure

The padring connects the internal core logic to physical package pins via dedicated IO cell primitives. 
* **Fixed IOs (DIO)**: Dedicated peripheral connections (e.g., USB transceiver pins, SPI device clock/data, power-on reset pins).
* **Muxed IOs (MIO)**: General-purpose input/output pads routed through the `pinmux` module, allowing dynamic assignment of peripheral signals to physical pins.
* **Differential USB Pads**: Specialized wrappers (`u_prim_usb_diff_rx`) handle differential USB full-speed receiving, timing skew budgeting, and open-drain emulation [hw/top_earlgrey/syn/chip_earlgrey_asic.sdc:110-124]().

**Sources:** `hw/top_earlgrey/padring.core` [hw/top_earlgrey/padring.core:1-1]()

---

## 4. Chip-Level Wrappers

OpenTitan provides distinct top-level wrappers tailored to different execution targets and fabrication flows:
* **ASIC Wrapper (`chip_earlgrey_asic.core`)**: Targets foundry tapeout requirements, integrating precise padring cells, UPF power intent files, and scan/DFT infrastructure.
* **FPGA Wrappers (`chip_earlgrey_cw340.core`, `chip_englishbreakfast_cw305.core`)**: Targets FPGA evaluation boards (ChipWhisperer CW310/CW340), mapping internal clock modules to FPGA primitives such as Xilinx MMCMs and BUFGs [hw/top_earlgrey/data/clocks_cw341.xdc:6-22]().
* **Verilator Simulation Wrapper (`chip_earlgrey_verilator.core`)**: Instantiates simulation-friendly clock drivers, DPI-C testbenches, and trace generators without strict synthesis restrictions.

**Sources:** `hw/top_earlgrey/chip_earlgrey_asic.core` [hw/top_earlgrey/chip_earlgrey_asic.core:1-1](), `hw/top_earlgrey/chip_earlgrey_cw340.core` [hw/top_earlgrey/chip_earlgrey_cw340.core:1-1](), `hw/top_earlgrey/chip_earlgrey_verilator.core` [hw/top_earlgrey/chip_earlgrey_verilator.core:1-1]()

---

## 5. Synthesis and Timing Constraints (SDC/XDC)

Synthesis and implementation flows rely on Synopsys Design Constraints (`.sdc`) for ASIC synthesis and Xilinx Design Constraints (`.xdc`) for FPGA implementations.

### Key Constraint Strategies
* **Ideal Clock Networks**: During early synthesis, architectural clock gating cells (`u_clkgate/Q`) and internal AST clock outputs are treated as ideal networks to avoid premature hold-time optimization failures [hw/top_earlgrey/syn/chip_earlgrey_asic.sdc:34-40]().
* **Generated Clocks**: MMCM and divider outputs are mapped explicitly using `create_generated_clock` to define derived domains (e.g., `clk_main`, `clk_io_div4`, `clk_usb_48`) [hw/top_earlgrey/data/clocks_cw341.xdc:16-21]().
* **USB and SPI Timing**: Strict input/output delay budgets and max-delay constraints are enforced on USB differential pairs (`USB_P`, `USB_N`) and SPI host/device lines to accommodate board skew and transition time specifications [hw/top_earlgrey/syn/chip_earlgrey_asic.sdc:82-124](), [hw/top_earlgrey/data/clocks_cw341.xdc:57-74]()

### Clock Tree & Constraint Flow Diagram

```mermaid
graph TD
    IO_CLK["IO_CLK Pin"] --> MMCM["MMCM / PLL (clkgen)"]
    MMCM -->|CLKOUT0| Clk_Main["clk_main (100MHz)"]
    MMCM -->|CLKOUT1| Clk_USB["clk_usb_48 (48MHz)"]
    MMCM -->|CLKOUT4| Clk_AON["clk_aon"]
    
    AST_Primary["ast_part_primary"] -->|IO Clock Source| Clk_IO["clk_io"]
    Clk_IO --> Clk_Div4["clk_io_div4 (clkmgr)"]
    
    subgraph "Constraints"
        SDC["chip_earlgrey_asic.sdc"]
        XDC["clocks_cw341.xdc"]
    end
    
    Clk_Main --> SDC
    Clk_USB --> SDC
    Clk_IO --> XDC
```
**Sources:** `hw/top_earlgrey/syn/chip_earlgrey_asic.sdc` [hw/top_earlgrey/syn/chip_earlgrey_asic.sdc:15-125](), `hw/top_earlgrey/data/clocks_cw341.xdc` [hw/top_earlgrey/data/clocks_cw341.xdc:6-55]()

---

