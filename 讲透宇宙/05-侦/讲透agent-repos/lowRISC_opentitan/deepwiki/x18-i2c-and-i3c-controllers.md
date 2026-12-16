<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page I2C and I3C Controllers · fetched 2026-11-19 -->

# I2C and I3C Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/i3c/README.md](hw/ip/i3c/README.md)
- [hw/ip/i3c/data/i3c.hjson](hw/ip/i3c/data/i3c.hjson)
- [hw/ip/i3c/doc/design_parameters.md](hw/ip/i3c/doc/design_parameters.md)
- [hw/ip/i3c/doc/implementation_status.md](hw/ip/i3c/doc/implementation_status.md)
- [hw/ip/i3c/doc/integration_notes.md](hw/ip/i3c/doc/integration_notes.md)
- [hw/ip/i3c/doc/interfaces.md](hw/ip/i3c/doc/interfaces.md)
- [hw/ip/i3c/doc/programmers_guide.md](hw/ip/i3c/doc/programmers_guide.md)
- [hw/ip/i3c/doc/registers.md](hw/ip/i3c/doc/registers.md)
- [hw/ip/i3c/doc/theory_of_operation.md](hw/ip/i3c/doc/theory_of_operation.md)
- [hw/ip/i3c/doc/tti.md](hw/ip/i3c/doc/tti.md)
- [hw/ip/i3c/lint/i3c.waiver](hw/ip/i3c/lint/i3c.waiver)
- [hw/ip/i3c/rtl/i3c_async_event_pkg.sv](hw/ip/i3c/rtl/i3c_async_event_pkg.sv)
- [hw/ip/i3c/rtl/i3c_buffer.sv](hw/ip/i3c/rtl/i3c_buffer.sv)
- [hw/ip/i3c/rtl/i3c_cmd_decode.sv](hw/ip/i3c/rtl/i3c_cmd_decode.sv)
- [hw/ip/i3c/rtl/i3c_consts_pkg.sv](hw/ip/i3c/rtl/i3c_consts_pkg.sv)
- [hw/ip/i3c/rtl/i3c_controller_ccc.sv](hw/ip/i3c/rtl/i3c_controller_ccc.sv)
- [hw/ip/i3c/rtl/i3c_controller_fsm.sv](hw/ip/i3c/rtl/i3c_controller_fsm.sv)
- [hw/ip/i3c/rtl/i3c_controller_pkg.sv](hw/ip/i3c/rtl/i3c_controller_pkg.sv)
- [hw/ip/i3c/rtl/i3c_controller_state.sv](hw/ip/i3c/rtl/i3c_controller_state.sv)
- [hw/ip/i3c/rtl/i3c_controller_trx.sv](hw/ip/i3c/rtl/i3c_controller_trx.sv)
- [hw/ip/i3c/rtl/i3c_core.sv](hw/ip/i3c/rtl/i3c_core.sv)
- [hw/ip/i3c/rtl/i3c_ctrl_ccc_pkg.sv](hw/ip/i3c/rtl/i3c_ctrl_ccc_pkg.sv)
- [hw/ip/i3c/rtl/i3c_ctrl_req_gen.sv](hw/ip/i3c/rtl/i3c_ctrl_req_gen.sv)
- [hw/ip/i3c/rtl/i3c_fifo_pkg.sv](hw/ip/i3c/rtl/i3c_fifo_pkg.sv)
- [hw/ip/i3c/rtl/i3c_input_buffers.sv](hw/ip/i3c/rtl/i3c_input_buffers.sv)
- [hw/ip/i3c/rtl/i3c_pkg.sv](hw/ip/i3c/rtl/i3c_pkg.sv)
- [hw/ip/i3c/rtl/i3c_reg_pkg.sv](hw/ip/i3c/rtl/i3c_reg_pkg.sv)
- [hw/ip/i3c/rtl/i3c_reg_top.sv](hw/ip/i3c/rtl/i3c_reg_top.sv)
- [hw/ip/i3c/rtl/i3c_targ_async_events.sv](hw/ip/i3c/rtl/i3c_targ_async_events.sv)
- [hw/ip/i3c/rtl/i3c_targ_ccc_pkg.sv](hw/ip/i3c/rtl/i3c_targ_ccc_pkg.sv)
- [hw/ip/i3c/rtl/i3c_target.sv](hw/ip/i3c/rtl/i3c_target.sv)
- [hw/ip/i3c/rtl/i3c_target_ccc.sv](hw/ip/i3c/rtl/i3c_target_ccc.sv)
- [hw/ip/i3c/rtl/i3c_target_fsm.sv](hw/ip/i3c/rtl/i3c_target_fsm.sv)
- [hw/ip/i3c/rtl/i3c_target_pkg.sv](hw/ip/i3c/rtl/i3c_target_pkg.sv)
- [hw/ip/i3c/rtl/i3c_target_trx.sv](hw/ip/i3c/rtl/i3c_target_trx.sv)

</details>



## Purpose and Scope

This page documents two related hardware IP blocks in OpenTitan: the established **I2C Controller/Target** (`hw/ip/i2c/`) and the newer **MIPI I3C Controller/Target** (`hw/ip/i3c/`). 

It covers the RTL module structures, controller and target operating modes, FIFO and message buffer architectures, bus arbitration, clock stretching, timing parameter configuration, Common Command Code (CCC) handling, asynchronous events, the target reset detector, and their respective register and interrupt interfaces.

For DMA-assisted transfers using triggers, see [3.2.1](). For host-side test transport implementations (e.g., HyperDebug), see [6.2](). For verification environments, see [3.4.2]().

---

## Part 1: I2C Controller (`hw/ip/i2c/`)

### Protocol Support & Features

The I2C IP implements the I2C specification rev. 6 and supports:
- **Speed Modes**: Standard (100 kbaud), Fast (400 kbaud), Fast-mode Plus (1 Mbaud).
- **Address Space**: 7-bit target addresses with mask-based matching.
- **Functional Modes**: Controller, Target, or both simultaneously.
- **Clock Stretching**: Detection in controller mode; automatic generation in target mode.
- **Multi-Controller**: Clock synchronization and bus arbitration.
- **SMBus Compatibility**: Bus timeout (`tTIMEOUT`), cumulative stretch timeout, ACK Control Mode.

Sources: [hw/ip/i2c/data/i2c.hjson:1-30](), [hw/ip/i2c/README.md:15-46]()

### I2C RTL Module Hierarchy

```mermaid
graph TD
  ipkg["i2c_pkg\nrtl/i2c_pkg.sv"]
  rpkg["i2c_reg_pkg\nrtl/i2c_reg_pkg.sv"]
  top["i2c\nrtl/i2c.sv"]
  reg["i2c_reg_top\nrtl/i2c_reg_top.sv"]
  core["i2c_core\nrtl/i2c_core.sv"]
  mon["i2c_bus_monitor\nrtl/i2c_bus_monitor.sv"]
  cfsm["i2c_controller_fsm\nrtl/i2c_controller_fsm.sv"]
  tfsm["i2c_target_fsm\nrtl/i2c_target_fsm.sv"]
  fifos["i2c_fifos\nrtl/i2c_fifos.sv"]
  sram["i2c_fifo_sync_sram_adapter\nrtl/i2c_fifo_sync_sram_adapter.sv"]

  top --> reg
  top --> core
  reg -.->|"imports"| rpkg
  core -.->|"imports"| ipkg
  core --> mon
  core --> cfsm
  core --> tfsm
  core --> fifos
  fifos --> sram
```

Sources: [hw/ip/i2c/i2c.core:7-27](), [hw/ip/i2c/rtl/i2c.sv:1-60](), [hw/ip/i2c/rtl/i2c_core.sv:1-50]()

### I2C FIFO Architecture

| FIFO | Width (bits) | Default Depth | Direction | Software Access |
|------|-------------|---------------|-----------|-----------------|
| FMT FIFO | 13 | 64 | SW → Controller FSM | Write via `FDATA` register |
| RX FIFO | 8 | 64 | Controller FSM → SW | Read via `RDATA` register |
| TX FIFO | 8 | 64 | SW → Target FSM | Write via `TXDATA` register |
| ACQ FIFO | 11 | 268 | Target FSM → SW | Read via `ACQDATA` register |

Sources: [hw/ip/i2c/rtl/i2c_pkg.sv:40-51](), [hw/ip/i2c/rtl/i2c_reg_pkg.sv:9-12]()

---

## Part 2: MIPI I3C Controller and Target (`hw/ip/i3c/`)

### Overview and Protocol Support

The I3C IP block (`hw/ip/i3c/`) implements the MIPI Alliance Improved Inter-Integrated Chip (I3C) protocol, providing both Controller- and Target-side functionality. The Controller side implements both the Transaction Command Response Interface (TCRI) and Host Controller Interface (HCI). The Target side implements a bespoke Target Transaction Interface (TTI) supporting up to four Virtual Targets.

Supported bus modes include:
- **Single Data Rate (SDR)**: Broadly similar to I2C signaling (Start, Repeated Start, Stop), transferring 8 data bits and a T-bit in 9 SCL cycles.
- **Double Data Rate (HDR-DDR)**: Transfers data on both edges of SCL, employing parity and checksum error detection (16 data bits, preamble, and parity in 10 SCL cycles).

Sources: [hw/ip/i3c/data/i3c.hjson:8-13](), [hw/ip/i3c/doc/theory_of_operation.md:20-29]()

### I3C RTL Module Hierarchy

```mermaid
graph TD
  corepkg["i3c_pkg\nrtl/i3c_pkg.sv"]
  rpkg["i3c_reg_pkg\nrtl/i3c_reg_pkg.sv"]
  top["i3c\nrtl/i3c.sv"]
  reg["i3c_reg_top\nrtl/i3c_reg_top.sv"]
  i3ccore["i3c_core\nrtl/i3c_core.sv"]
  cfsm["i3c_controller_fsm\nrtl/i3c_controller_fsm.sv"]
  ctrx["i3c_controller_trx\nrtl/i3c_controller_trx.sv"]
  tfsm["i3c_target_fsm\nrtl/i3c_target_fsm.sv"]
  ttrx["i3c_target_trx\nrtl/i3c_target_trx.sv"]
  rstd["i3c_reset_detector\nrtl/i3c_reset_detector.sv"]

  top --> reg
  top --> i3ccore
  reg -.->|"imports"| rpkg
  i3ccore -.->|"imports"| corepkg
  i3ccore --> cfsm
  i3ccore --> ctrx
  i3ccore --> tfsm
  i3ccore --> ttrx
  i3ccore --> rstd
```

Sources: [hw/ip/i3c/rtl/i3c_core.sv:16-143](), [hw/ip/i3c/rtl/i3c_controller_fsm.sv:8-28](), [hw/ip/i3c/rtl/i3c_target_fsm.sv:8-24]()

### Clocking and Message Buffer

The I3C design operates predominantly on a 50 MHz IP clock (`clk_i`), but parts of the Target transceiver operate directly on the Controller-supplied `SCL` clock to meet tight protocol turnaround times without excessive oversampling [hw/ip/i3c/doc/theory_of_operation.md:50-58](). 

Cross-domain data transfers between SCL and IP domains utilize a toggle handshake mechanism (`i3c_sync_data`) rather than traditional valid/ready FIFOs [hw/ip/i3c/doc/theory_of_operation.md:59-61]().

The shared internal memory implements separate logically-partitioned FIFOs/buffers for Controller TX/RX, Command/Response queues, In-Band Interrupts (IBI), and TTI descriptors [hw/ip/i3c/doc/theory_of_operation.md:39-44]().

Sources: [hw/ip/i3c/doc/theory_of_operation.md:39-65]()

### I3C Controller Submodules

- **`i3c_controller_fsm.sv`**: Manages Command and Response queues, command parsing, Device Address Table (DAT), Device Characteristics Table (DCT) access, and bus state machine transitions.
- **`i3c_controller_trx.sv`**: SCL-driving transmitter/receiver supporting SDR, HDR-DDR, start/stop/repeated start generation, and half-cycle SCL high extensions (`HalfCycleScl`) [hw/ip/i3c/rtl/i3c_controller_trx.sv:9-20]().

Sources: [hw/ip/i3c/rtl/i3c_controller_fsm.sv:8-28](), [hw/ip/i3c/rtl/i3c_controller_trx.sv:9-21]()

### I3C Target Submodules

- **`i3c_target.sv` / `i3c_target_fsm.sv`**: Manages Virtual Targets, Dynamic Address Assignment (DAA), Max Write/Read Length (MWL/MRL), Group Addresses, Common Command Code (CCC) execution, and In-Band Interrupt (IBI) generation [hw/ip/i3c/rtl/i3c_target_fsm.sv:5-75]().
- **`i3c_target_trx.sv`**: Reactive SCL/SDA transceiver sampling incoming data on SCL edges and transmitting private reads or CCC responses [hw/ip/i3c/rtl/i3c_target_trx.sv:5-22]().
- **`i3c_reset_detector.sv`**: Placed in an Always-On (AON) power domain (secondary partition) to detect the Target Reset Pattern and wake up the core [hw/ip/i3c/data/i3c.hjson:30-46]().

Sources: [hw/ip/i3c/rtl/i3c_target.sv:9-21](), [hw/ip/i3c/rtl/i3c_target_fsm.sv:8-24](), [hw/ip/i3c/rtl/i3c_target_trx.sv:24-34]()

---

## Register and Interrupt Summary

### I3C Register Summary (Selected)

| Register | Offset | Description |
|----------|--------|-------------|
| `INTR_STATE` / `INTR_ENABLE` | `0x0`–`0x4` | Global HCI and Target interrupt states |
| `CTRL_STATUS` | `0x14` | Controller-side Status register |
| `TARG_CONTROL` | `0x1c` | Target Control register |
| `TARG_STATUS` | `0x20` | Target-side Status register |
| `RESET_DET_CTRL` / `STATUS` | `0x2c`–`0x30` | Target Reset Detector control and status |
| `CTRL_TIME_SP` / `OD` / `PP` / `SDR0`–`4` | `0x34`–`0x50` | Controller timing parameter configuration |
| `BUFFER_CTRL` / `STATUS` | `0x6c`–`0x70` | Buffer control and status |

Sources: [hw/ip/i3c/doc/registers.md:6-45]()

### Interrupts
- `hci`: Global HCI interrupt, asserted when any HCI interrupt source is pending [hw/ip/i3c/data/i3c.hjson:76-82]().
- `targ`: Global Target interrupt, asserted when any Target interrupt source is pending [hw/ip/i3c/data/i3c.hjson:83-89]().

Sources: [hw/ip/i3c/data/i3c.hjson:76-89]()

---

## Security Features

Both controllers incorporate:
- **TL-UL Integrity Checking**: Incoming requests are checked via `tlul_cmd_intg_chk` and register write enable checkers (`prim_reg_we_check`) to prevent fault injection [hw/ip/i3c/rtl/i3c_reg_top.sv:71-87]().
- **RACL (Register Access Control Lists)**: Gated register access policies managed via `racl_policies_i` and `racl_error_o` [hw/ip/i3c/rtl/i3c_reg_top.sv:37-40]().

Sources: [hw/ip/i3c/rtl/i3c_reg_top.sv:37-100]()

---

