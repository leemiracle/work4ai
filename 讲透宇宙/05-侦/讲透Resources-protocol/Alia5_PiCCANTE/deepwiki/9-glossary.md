<!-- source: DeepWiki mcp.deepwiki.com · repo Alia5/PiCCANTE · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [PiCCANTE.code-workspace](PiCCANTE.code-workspace)
- [Readme.md](Readme.md)
- [hardware/PiCCANTE-OBD-Dongle/PCB/.gitignore](hardware/PiCCANTE-OBD-Dongle/PCB/.gitignore)
- [src/CanBus/CanBus.cpp](src/CanBus/CanBus.cpp)
- [src/ELM327/at_commands/commands.cpp](src/ELM327/at_commands/commands.cpp)
- [src/ELM327/emulator.cpp](src/ELM327/emulator.cpp)
- [src/ELM327/emulator.hpp](src/ELM327/emulator.hpp)
- [src/Logger/Logger.cpp](src/Logger/Logger.cpp)
- [src/Logger/Logger.hpp](src/Logger/Logger.hpp)
- [src/fmt.hpp](src/fmt.hpp)
- [src/main.cpp](src/main.cpp)
- [src/outstream/usb_cdc_stream.cpp](src/outstream/usb_cdc_stream.cpp)
- [src/outstream/usb_cdc_stream.hpp](src/outstream/usb_cdc_stream.hpp)
- [src/util/hexstr.hpp](src/util/hexstr.hpp)
- [src/wifi/telnet/buffered_sink.hpp](src/wifi/telnet/buffered_sink.hpp)

</details>



## Purpose and Scope

This page provides technical definitions and domain concepts specific to the PiCCANTE firmware architecture, communication protocols, hardware interfaces, and wireless subsystems. Each term includes code pointers mapping domain concepts to concrete C++ classes, functions, and modules within the codebase.

---

## 1. Protocol & Interface Terms

### GVRET (Vehicle Research and Exploration Tool Protocol)
A binary-first framing protocol designed by Collin Kidder and used extensively by tools like SavvyCAN to stream CAN frames, system status, and configure bus parameters. In PiCCANTE, the GVRET handler is instantiated as a unique pointer in `src/main.cpp` [src/main.cpp:69]() and processes incoming byte streams in `main_interface_task` [src/main.cpp:149]().

### SLCAN (Serial Line CAN)
A text-based ASCII protocol (originating from Lawicel AB) that maps CAN frames to simple serial commands (e.g., `t` for transmit, `r` for remote, configuration commands for bitrates). PiCCANTE provisions up to three independent SLCAN handlers—one dedicated per CAN channel [src/main.cpp:67](), allowing SocketCAN interoperability via `can-utils` over individual USB-CDC virtual serial interfaces.

### ELM327 & OBD-II Emulator
An onboard diagnostic protocol emulator mimicking the industry-standard ELM327 AT command set. It handles PID requests, ISO-TP multi-frame transport, and response formatting across USB, Bluetooth, or Wi-Fi. The emulator task lifecycle is managed via `piccante::elm327::emulator` [src/ELM327/emulator.hpp:42](), supporting standard AT/ST commands defined in `src/ELM327/at_commands/commands.cpp` [src/ELM327/at_commands/commands.cpp:61]().

### ISO-TP (ISO 15765-2)
A transport protocol used to transmit diagnostic payloads exceeding single CAN frame capacities (8 bytes). The emulator recognizes ISO-TP frame types via the `iso_tp::FrameType` enumeration defining `FirstFrame`, `ConsecutiveFrame`, and `FlowControl` frames [src/ELM327/emulator.hpp:152-158]().

```mermaid
graph TD
    subcode["Natural Language & Protocol Layer"]
    subcode_gvret["GVRET Binary Stream"] --> code_gvret["piccante::gvret::handler [src/main.cpp:149]()"]
    subcode_slcan["SLCAN Serial Stream"] --> code_slcan["piccante::slcan::handler [src/main.cpp:67]()"]
    subcode_elm["ELM327 AT Commands"] --> code_elm["piccante::elm327::emulator [src/ELM327/emulator.hpp:42]()"]
    subcode_isotp["ISO-TP Transport Layer"] --> code_isotp["iso_tp::FrameType [src/ELM327/emulator.hpp:152-158]()"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Natural Language to Code Entity Mapping for Protocols*

Sources: `src/main.cpp`, `src/ELM327/emulator.hpp`, `src/ELM327/at_commands/commands.cpp`

---

## 2. Hardware & Low-Level Subsystems

### can2040
An open-source software-emulated CAN 2.0b controller library that utilizes RP2040/RP2350 PIO state machines. Integrated into PiCCANTE via `can2040` structures and callback handlers [src/CanBus/CanBus.cpp:58](), it handles low-level bit timing, arbitration, error frames, and reception callbacks [src/CanBus/CanBus.cpp:120]().

### PIO (Programmable I/O)
Hardware state machine blocks present on RP2040 and RP2350 microcontrollers. PiCCANTE allocates PIO blocks and state machines for `can2040` CAN bus communication [src/CanBus/CanBus.cpp:200](). When Wi-Fi is enabled, state machine allocation logic selectively carves out SM masks to coexist with the wireless driver [src/CanBus/CanBus.cpp:201-207]().

### LittleFS
A lightweight embedded flash filesystem designed for microcontrollers. PiCCANTE mounts LittleFS during system boot to persist system configurations, network profiles, and filesystem assets [src/main.cpp:44](), verified in `main()` [src/main.cpp:213-217]().

### Dormant Sleep & Idle Management
A power-saving feature that puts the microcontroller into a low-power dormant state after a configurable period of inactivity. The idle timer is reset upon incoming CAN bus activity [src/main.cpp:123](), managed by `piccante::power::sleep` [src/main.cpp:51]().

```mermaid
graph TD
    subcode["Hardware & Storage Concepts"]
    subcode_can2040["can2040 Driver"] --> code_can2040["can2040 struct [src/CanBus/CanBus.cpp:58]()"]
    subcode_pio["RP2040 PIO Blocks"] --> code_pio["pio_get_instance [src/CanBus/CanBus.cpp:200]()"]
    subcode_lfs["LittleFS Filesystem"] --> code_lfs["piccante::fs::init [src/main.cpp:213]()"]
    subcode_sleep["Idle / Dormant Sleep"] --> code_sleep_fn["piccante::power::sleep::reset_idle_timer [src/main.cpp:123]()"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Natural Language to Code Entity Mapping for Hardware Subsystems*

Sources: `src/main.cpp`, `src/CanBus/CanBus.cpp`

---

## 3. Architecture & Data Flow

### Sink / Stream Abstraction
An extensible I/O multiplexing abstraction (`base_sink`, `stream`) used to route text, logs, and binary frames across multiple physical or virtual interfaces (USB CDC, UART, Telnet). Sinks inherit from `base_sink` (e.g., `LogSink` [src/Logger/Logger.hpp:61](), `USB_CDC_Sink` [src/outstream/usb_cdc_stream.hpp:23]()), while `stream` wraps sinks to provide stream insertion operators (`operator<<`).

### MITM (Man-In-The-Middle) Bridge
A bus-to-bus bridging and frame modification subsystem. Incoming CAN frames on one bus can be intercepted, evaluated, modified, and re-injected onto another bus before being processed by standard application handlers [src/main.cpp:107-110](), driven by `piccante::can::mitm::bridge` [src/main.cpp:28]().

```mermaid
graph TD
    subcode["Architecture Concepts"]
    subcode_sink["Sink / Stream Multiplexing"] --> code_sink["piccante::out::base_sink [src/Logger/Logger.hpp:61]()"]
    subcode_sink --> code_cdc["piccante::usb_cdc::USB_CDC_Sink [src/outstream/usb_cdc_stream.hpp:23]()"]
    subcode_mitm["MITM Bridge"] --> code_mitm["piccante::can::mitm::bridge::handle [src/main.cpp:107]()"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 3: Architecture & Data Flow Code Mapping*

Sources: `src/main.cpp`, `src/Logger/Logger.hpp`, `src/outstream/usb_cdc_stream.hpp`

---

## 4. Wireless & Network Stack

### cyw43
The Cypress/Infineon Wi-Fi and Bluetooth chipset driver used on Raspberry Pi Pico W boards. It initializes the wireless hardware, coordinates shared PIO state machine usage with CAN buses [src/CanBus/CanBus.cpp:207](), and manages network interfaces.

### BNEP & SPP (Bluetooth Network Encapsulation Protocol & Serial Port Profile)
Bluetooth profiles handled via BTstack on Pico W models. SPP provides a serial port emulation layer enabling wireless ELM327 command interaction over Bluetooth classic, while BNEP supports network bridging [src/main.cpp:63]().

### IAC (Interpret As Command)
A Telnet protocol control sequence byte (value `255` / `0xFF`) used for negotiating network options and terminal modes. Non-blocking lwIP Telnet servers parse IAC sequences while multiplexing client rx queues into the system shell and protocol handlers [src/main.cpp:184-194]().

Sources: `src/main.cpp`, `src/CanBus/CanBus.cpp`