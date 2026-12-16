<!-- source: DeepWiki mcp.deepwiki.com · repo infinition/capybara · page 3 Peripherals · fetched 2026-11-16 -->

# Peripherals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/emulator/peripherals/crc.rs](src/emulator/peripherals/crc.rs)
- [src/emulator/peripherals/mod.rs](src/emulator/peripherals/mod.rs)

</details>



This page provides an overview of the emulated Sonix SNC73410 hardware peripherals and their dispatch from the memory-mapped I/O (MMIO) bus. The `Peripherals` structure aggregates all peripheral controllers, handling register-level reads and writes invoked by the CPU core and memory bus.

As a parent page, this section outlines the major peripheral subsystems and their integration. For deep technical details, register maps, and edge-case behaviors, refer to the child pages linked below.

## Overview and MMIO Dispatch

The SNC73410 SoC integrates a variety of hardware blocks mapped into the memory address space. The central aggregation point is the `Peripherals` struct defined in `src/emulator/peripherals/mod.rs`, which holds instances of all emulated controllers ranging from timers and GPIO ports to custom accelerators like the checksum unit and flash controller.

```mermaid
title "MMIO Bus Dispatch to Peripherals"
graph TD
    CPU["CPUCore"] -->|"MemoryAccess"| Bus["MemoryBus"]
    Bus -->|"MMIO Address Match"| Periph["Peripherals"]
    Periph --> Sys["SysRegisters"]
    Periph --> Uart["UartController"]
    Periph --> Display["DisplayController"]
    Periph --> Crc["ChecksumUnit"]
    Periph --> Flash["FlashController"]

    style CPU fill:#fff,stroke:#333,stroke-width:2px
    style Bus fill:#fff,stroke:#333,stroke-width:2px
    style Periph fill:#fff,stroke:#333,stroke-width:2px
    style Sys fill:#fff,stroke:#333,stroke-width:2px
    style Uart fill:#fff,stroke:#333,stroke-width:2px
    style Display fill:#fff,stroke:#333,stroke-width:2px
    style Crc fill:#fff,stroke:#333,stroke-width:2px
    style Flash fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [src/emulator/peripherals/mod.rs:39-65]()

---

## Peripheral Subsystems

```mermaid
title "Peripheral Container Structure"
classDiagram
    class Peripherals {
        +SysRegisters sys
        +FuseRegisters fuses
        +SnSysRegisters snsys
        +DisplayController display
        +GpioController gpio
        +UartController uart
        +Timers timers
        +XipController xip
        +SarAdc[2] adc
        +FlashController flashctl
        +ChecksumUnit crc
        +AdcPile adc_pile
        +TicSysteme tic
        +DmaController dma
        +GpioPort port0
        +GpioPort port1
        +GpioPort port2
        +SpiController spi0
        +PmuController pmu
        +UsbController usb
    }
```

Sources: [src/emulator/peripherals/mod.rs:39-65]()

### 3.1 UART & Serial Link
The UART subsystem manages serial communications, baud rate timing, and data buffering through `UartController`. It supports communication with the host environment and diagnostic replay tooling. 

For details, see [UART & Serial Link](#3.1).

Sources: [src/emulator/peripherals/mod.rs:35]()

### 3.2 Flash Controller, DMA and Checksum
This subsystem coordinates flash memory access, direct memory access (`DmaController`) transfers, and hardware-accelerated checksum validation (`ChecksumUnit`). The checksum unit implements custom CRC logic (such as CRC-16/ARC reflected polynomials) required to validate firmware state and save slots.

For details, see [Flash Controller, DMA and Checksum](#3.2).

Sources: [src/emulator/peripherals/crc.rs:27-38](), [src/emulator/peripherals/mod.rs:4-9]()

### 3.3 GPIO, Display and Timing
Handles General-Purpose I/O ports (`GpioController`, `GpioPort`), button pin mappings, the LCD display controller (`DisplayController`), system timers (`Timers`, `TicSysteme`), and timekeeping registers (`SnSysRegisters`).

For details, see [GPIO, Display and Timing](#3.3).

Sources: [src/emulator/peripherals/mod.rs:3]()

### 3.4 Power, ADC, SPI, USB and Fuses
Manages power management unit states (`PmuController`), Successive Approximation Register analog-to-digital converters (`SarAdc`, `AdcPile`), SPI master interfaces (`SpiController`), USB connectivity (`UsbController`), hardware fuses (`FuseRegisters`), and eXecute-In-Place (`XipController`) configurations.

For details, see [Power, ADC, SPI, USB and Fuses](#3.4).

Sources: [src/emulator/peripherals/mod.rs:5-18]()

---

