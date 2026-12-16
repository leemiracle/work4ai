<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · page 6 Host Tools and Infrastructure · fetched 2026-11-19 -->

# Host Tools and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [MODULE.bazel](MODULE.bazel)
- [MODULE.bazel.lock](MODULE.bazel.lock)
- [doc/contributing/style_guides/c_cpp_coding_style.md](doc/contributing/style_guides/c_cpp_coding_style.md)
- [hw/bitstream/universal/BUILD](hw/bitstream/universal/BUILD)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_power_sleep_load_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_power_sleep_load_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_sysrst_ctrl_inputs_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_sysrst_ctrl_inputs_vseq.sv)
- [rules/host.bzl](rules/host.bzl)
- [rules/rv.bzl](rules/rv.bzl)
- [sw/host/hsmtool/BUILD](sw/host/hsmtool/BUILD)
- [sw/host/opentitanlib/BUILD](sw/host/opentitanlib/BUILD)
- [sw/host/opentitanlib/reexport.rs](sw/host/opentitanlib/reexport.rs)
- [sw/host/opentitanlib/src/app/config/mod.rs](sw/host/opentitanlib/src/app/config/mod.rs)
- [sw/host/opentitanlib/src/app/config/structs.rs](sw/host/opentitanlib/src/app/config/structs.rs)
- [sw/host/opentitanlib/src/app/mod.rs](sw/host/opentitanlib/src/app/mod.rs)
- [sw/host/opentitanlib/src/backend/mod.rs](sw/host/opentitanlib/src/backend/mod.rs)
- [sw/host/opentitanlib/src/io/fpga_backdoor.rs](sw/host/opentitanlib/src/io/fpga_backdoor.rs)
- [sw/host/opentitanlib/src/io/usb/desc.rs](sw/host/opentitanlib/src/io/usb/desc.rs)
- [sw/host/opentitanlib/src/io/usb/mod.rs](sw/host/opentitanlib/src/io/usb/mod.rs)
- [sw/host/opentitanlib/src/rescue/usbdfu.rs](sw/host/opentitanlib/src/rescue/usbdfu.rs)
- [sw/host/opentitanlib/src/test_utils/fpga_backdoor.rs](sw/host/opentitanlib/src/test_utils/fpga_backdoor.rs)
- [sw/host/opentitanlib/src/transport/common/usb.rs](sw/host/opentitanlib/src/transport/common/usb.rs)
- [sw/host/opentitanlib/src/transport/errors.rs](sw/host/opentitanlib/src/transport/errors.rs)
- [sw/host/opentitanlib/src/transport/mod.rs](sw/host/opentitanlib/src/transport/mod.rs)
- [sw/host/opentitanlib/src/util/fs.rs](sw/host/opentitanlib/src/util/fs.rs)
- [sw/host/opentitanlib/src/util/mod.rs](sw/host/opentitanlib/src/util/mod.rs)
- [sw/host/opentitanlib/src/util/regex.rs](sw/host/opentitanlib/src/util/regex.rs)
- [sw/host/opentitantool/src/command/fpga_backdoor.rs](sw/host/opentitantool/src/command/fpga_backdoor.rs)
- [sw/host/opentitantool/src/command/transport.rs](sw/host/opentitantool/src/command/transport.rs)
- [sw/host/ot_transports/chipwhisperer/config/opentitan_cw340.json5](sw/host/ot_transports/chipwhisperer/config/opentitan_cw340.json5)
- [sw/host/ot_transports/chipwhisperer/src/board.rs](sw/host/ot_transports/chipwhisperer/src/board.rs)
- [sw/host/ot_transports/chipwhisperer/src/lib.rs](sw/host/ot_transports/chipwhisperer/src/lib.rs)
- [sw/host/ot_transports/chipwhisperer/src/usb.rs](sw/host/ot_transports/chipwhisperer/src/usb.rs)
- [sw/host/ot_transports/dediprog/BUILD](sw/host/ot_transports/dediprog/BUILD)
- [sw/host/ot_transports/dediprog/config/dediprog.json5](sw/host/ot_transports/dediprog/config/dediprog.json5)
- [sw/host/ot_transports/dediprog/src/gpio.rs](sw/host/ot_transports/dediprog/src/gpio.rs)
- [sw/host/ot_transports/dediprog/src/lib.rs](sw/host/ot_transports/dediprog/src/lib.rs)
- [sw/host/ot_transports/ftdi/BUILD](sw/host/ot_transports/ftdi/BUILD)
- [sw/host/ot_transports/ftdi/config/opentitan_ftdi_voyager.json5](sw/host/ot_transports/ftdi/config/opentitan_ftdi_voyager.json5)
- [sw/host/ot_transports/ftdi/src/chip.rs](sw/host/ot_transports/ftdi/src/chip.rs)
- [sw/host/ot_transports/ftdi/src/gpio.rs](sw/host/ot_transports/ftdi/src/gpio.rs)
- [sw/host/ot_transports/ftdi/src/lib.rs](sw/host/ot_transports/ftdi/src/lib.rs)
- [sw/host/ot_transports/hyperdebug/config/hyperdebug_chipwhisperer.json5](sw/host/ot_transports/hyperdebug/config/hyperdebug_chipwhisperer.json5)
- [sw/host/ot_transports/hyperdebug/config/hyperdebug_cw340.json5](sw/host/ot_transports/hyperdebug/config/hyperdebug_cw340.json5)
- [sw/host/ot_transports/hyperdebug/config/hyperdebug_teacup.json5](sw/host/ot_transports/hyperdebug/config/hyperdebug_teacup.json5)
- [sw/host/ot_transports/hyperdebug/src/dfu.rs](sw/host/ot_transports/hyperdebug/src/dfu.rs)
- [sw/host/ot_transports/hyperdebug/src/gpio.rs](sw/host/ot_transports/hyperdebug/src/gpio.rs)
- [sw/host/ot_transports/hyperdebug/src/i2c.rs](sw/host/ot_transports/hyperdebug/src/i2c.rs)
- [sw/host/ot_transports/hyperdebug/src/lib.rs](sw/host/ot_transports/hyperdebug/src/lib.rs)
- [sw/host/ot_transports/hyperdebug/src/spi.rs](sw/host/ot_transports/hyperdebug/src/spi.rs)
- [sw/host/ot_transports/verilator/BUILD](sw/host/ot_transports/verilator/BUILD)
- [sw/host/ot_transports/verilator/config/opentitan_verilator.json5](sw/host/ot_transports/verilator/config/opentitan_verilator.json5)
- [sw/host/ot_transports/verilator/src/gpio.rs](sw/host/ot_transports/verilator/src/gpio.rs)
- [sw/host/ot_transports/verilator/src/lib.rs](sw/host/ot_transports/verilator/src/lib.rs)
- [sw/host/ot_transports/verilator/src/subprocess.rs](sw/host/ot_transports/verilator/src/subprocess.rs)
- [sw/host/ot_transports/verilator/src/transport.rs](sw/host/ot_transports/verilator/src/transport.rs)
- [third_party/cc/patches/BUILD](third_party/cc/patches/BUILD)
- [third_party/cc/patches/remove_gold.patch](third_party/cc/patches/remove_gold.patch)
- [third_party/rust/Cargo.lock](third_party/rust/Cargo.lock)
- [third_party/rust/Cargo.toml](third_party/rust/Cargo.toml)
- [toolchain/README.md](toolchain/README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the host-side tools, libraries, and transport layers used to interact with OpenTitan devices across simulation, FPGA, and silicon targets. The host infrastructure enables automated testing, firmware flashing, console logging, JTAG debugging, and provisioning.

As a parent page, this section introduces the primary host subsystems and links to detailed child pages:
- **[OpenTitan Library (opentitanlib)](#6.1)**: Core abstractions, transport capability models, configuration parsing, image handling, and RPC utilities [sw/host/opentitanlib/BUILD:55-207]().
- **[Transport Layer and Hardware Backends](#6.2)**: Concrete hardware drivers for HyperDebug, ChipWhisperer, FTDI, DediProg, and Verilator simulation [sw/host/ot_transports/hyperdebug/src/lib.rs:57-69]().
- **[Rust-based Host Tests and opentitantool](#6.3)**: CLI command dispatchers and host test executables integrated via Bazel `opentitan_test` rules [sw/host/opentitantool/src/command/fpga_backdoor.rs:23-39]().

```mermaid
graph TB
    subgraph "HostInfrastructure"
        CLI["opentitantool<br/>sw/host/opentitantool"]
        LIB["opentitanlib<br/>sw/host/opentitanlib"]
        TRANSPORTS["Transport Backends<br/>sw/host/ot_transports"]
    end

    CLI --> LIB
    LIB --> TRANSPORTS
```
Sources: [sw/host/opentitanlib/BUILD:55-207](), [sw/host/opentitantool/src/command/fpga_backdoor.rs:23-39]()

---

## 6.1 OpenTitan Library (`opentitanlib`)

The `opentitanlib` crate (`sw/host/opentitanlib`) serves as the foundational host library for OpenTitan interactions. It defines the central `Transport` trait and capability system (`Capability`), allowing upper-level applications to query and request features like UART, SPI, I2C, GPIO, and JTAG [sw/host/opentitanlib/src/transport/mod.rs:28-101](). 

Configuration management is driven by JSON5 files processed via `TransportWrapperBuilder`, mapping logical pin aliases and strappings to physical hardware interfaces [sw/host/opentitanlib/src/app/mod.rs:203-251](). For comprehensive details on `opentitanlib`, backend registration via `define_interface!`, image/manifest handling, and test utilities, see [OpenTitan Library (opentitanlib)](#6.1).

```mermaid
graph LR
    subgraph "opentitanlib::app"
        TW["TransportWrapper<br/>sw/host/opentitanlib/src/app/mod.rs"]
        CFG["config::*<br/>JSON5 Parser"]
    end
    subgraph "opentitanlib::transport"
        TR["Transport Trait<br/>sw/host/opentitanlib/src/transport/mod.rs"]
        CAP["Capability Flags<br/>sw/host/opentitanlib/src/transport/mod.rs"]
    end

    TW --> CFG
    TW --> TR
    TR --> CAP
```
Sources: [sw/host/opentitanlib/src/app/mod.rs:203-251](), [sw/host/opentitanlib/src/transport/mod.rs:28-101]()

---

## 6.2 Transport Layer and Hardware Backends

Concrete transport implementations bridge host software to physical or simulated targets. Supported backends include HyperDebug (STM32 Nucleo-based multi-interface board), ChipWhisperer (CW310/CW340 FPGA platforms), FTDI (FT4232HQ USB-to-serial/MPSSE bridges), DediProg (SPI flash programmers), and Verilator (Unix domain socket/FIFO simulation) [sw/host/ot_transports/hyperdebug/src/lib.rs:57-69]().

These backends implement interface traits for GPIO manipulation, SPI transactions, UART logging, and OpenOCD-integrated JTAG debugging [sw/host/opentitanlib/src/transport/mod.rs:109-145](). For detailed architecture, USB endpoint discovery, and bitbanging encoders, see [Transport Layer and Hardware Backends](#6.2).

```mermaid
graph TB
    subgraph "ot_transports"
        HD["Hyperdebug<br/>sw/host/ot_transports/hyperdebug"]
        CW["ChipWhisperer<br/>sw/host/ot_transports/chipwhisperer"]
        FTDI["Ftdi<br/>sw/host/ot_transports/ftdi"]
        VERI["Verilator<br/>sw/host/ot_transports/verilator"]
    end

    subgraph "opentitanlib::io"
        UART["Uart Trait"]
        SPI["Target Trait"]
        GPIO["GpioPin Trait"]
        JTAG["JtagChain Trait"]
    end

    HD --> UART
    HD --> SPI
    HD --> GPIO
    HD --> JTAG
    CW --> SPI
    CW --> GPIO
    FTDI --> SPI
    VERI --> UART
```
Sources: [sw/host/ot_transports/hyperdebug/src/lib.rs:57-69](), [sw/host/opentitanlib/src/transport/mod.rs:109-145]()

---

## 6.3 Rust-based Host Tests and `opentitantool`

The `opentitantool` utility provides command-line interfaces for image generation, transport management, console monitoring, rescue operations, and ownership transfers [sw/host/opentitantool/src/command/fpga_backdoor.rs:23-39](). 

In addition to the CLI, host-side test executables are written in Rust to execute chip-level integration tests (such as validating `rv_dm`, `uart`, `flash_ctrl`, and attestation flows) via Bazel `opentitan_test` rules. For detailed command listings, subcommand dispatch patterns, and test integration frameworks, see [Rust-based Host Tests and opentitantool](#6.3).

```mermaid
graph TB
    subgraph "opentitantool"
        CMD_DISPATCH["CommandDispatch Trait<br/>sw/host/opentitanlib/src/app/command.rs"]
        BKDR_CMD["InternalBackdoorCommand<br/>sw/host/opentitantool/src/command/fpga_backdoor.rs"]
    end

    subgraph "Host Tests"
        TEST_EXEC["Rust Host Test Binaries"]
        BAZEL_RULE["opentitan_test Bazel Macro"]
    end

    BKDR_CMD --> CMD_DISPATCH
    BAZEL_RULE --> TEST_EXEC
```
Sources: [sw/host/opentitantool/src/command/fpga_backdoor.rs:23-39](), [sw/host/opentitanlib/src/app/command.rs]()

---

