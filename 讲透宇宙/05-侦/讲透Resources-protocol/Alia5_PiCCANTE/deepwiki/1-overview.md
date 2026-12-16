<!-- source: DeepWiki mcp.deepwiki.com · repo Alia5/PiCCANTE · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Readme.md](Readme.md)
- [hardware/PiCCANTE-OBD-Dongle/PCB/.gitignore](hardware/PiCCANTE-OBD-Dongle/PCB/.gitignore)
- [src/CanBus/CanBus.cpp](src/CanBus/CanBus.cpp)
- [src/main.cpp](src/main.cpp)

</details>



PiCCANTE (**Pi**CCANTE **C**ar **C**ontroller **A**rea **N**etwork **T**ool for **E**xploration) is a lightweight, open-source vehicle hacking and exploration tool built on the Raspberry Pi Pico platform [Readme.md:12-16](). It provides researchers, security auditors, and automotive enthusiasts with an accessible interface to monitor, manipulate, and analyze vehicle CAN bus networks [Readme.md:16]().

Sources: [Readme.md:12-16]()

## The D.I.R.T.Y Philosophy

The project is guided by the **D.I.R.T.Y** design philosophy [Readme.md:30]():
- **Dead-Simple 🔨**: Designed for straightforward perfboard or custom PCB assembly with minimal supporting components [Readme.md:32-33](). Pre-built firmware releases eliminate complex compiler setup overhead [Readme.md:34]().
- **Inexpensive 💰**: Leverages affordable, off-the-shelf components to minimize project costs [Readme.md:36-37]().
- **Readily-Available 🌎**: Fully open-source hardware and software utilizing widely distributed Raspberry Pi Pico development boards [Readme.md:38-40]().
- **Tool-Compatible 🔌**: Integrates natively with industry-standard automotive software like [SavvyCAN](https://github.com/collin80/SavvyCAN) and Linux `can-utils` [Readme.md:41-42, 52-54]().
- **Your-First Choice 💡**: Driverless across major operating systems, offering an intuitive experience for beginners and advanced researchers alike [Readme.md:43-45]().

Sources: [Readme.md:30-45]()

## Supported Hardware

PiCCANTE supports both RP2040 and RP2350 microcontrollers across standard and wireless Pico form factors [Readme.md:99-100]():
- **RP2040 / Pico W**: Supports up to 2× CAN 2.0B interfaces via `can2040` PIO drivers, plus onboard WiFi and Bluetooth capabilities [Readme.md:50, 58, 71]().
- **RP2350 / Pico 2 W**: Recommended for full feature support, providing up to 3× CAN 2.0B interfaces alongside wireless stacks [Readme.md:50, 100]().
- **Transceivers**: Operates with standard 3.3V compatible CAN transceivers (such as SN65HVD parts) [Readme.md:101-102]().

Sources: [Readme.md:50, 58, 71, 99-102]()

## High-Level Architecture & Interface Map

The firmware is structured around a FreeRTOS multitasking architecture that coordinates low-level PIO-based CAN reception (`can_recieveTask`), USB CDC and Telnet command parsing (`main_interface_task`), and protocol translation layers (`gvret::handler`, `slcan::handler`, `elm327::emulator`).

```mermaid
graph TD
    subgraph HardwareLayer["Hardware & Drivers"]
        PIO["can2040 PIO Driver"] -->|ISR Callback| ISR["can2040_cb_can"]
        ISR -->|xQueueSendFromISR| RXQ["can_queues.rx"]
    end

    subgraph FreeRTORTasks["FreeRTOS Core Tasks"]
        RXTask["can_recieveTask"] -->|Dispatches Frame| GVRET["piccante::gvret::handler"]
        RXTask -->|Dispatches Frame| SLCAN["piccante::slcan::handler"]
        RXTask -->|Dispatches Frame| ELM["piccante::elm327::emu()"]
        
        MainTask["main_interface_task"] -->|Reads CDC/Telnet| Shell["piccante::sys::shell::handler"]
        MainTask -->|Processes Bytes| GVRET
    end

    RXQ --> RXTask
```

Sources: [src/main.cpp:73-202](), [src/CanBus/CanBus.cpp:120-152]()

## System Data Flow

CAN frames entering the transceiver pass through the hardware PIO state machines into FreeRTOS queues, where they are consumed by routing logic and forwarded to active protocol handlers or logging sinks.

```mermaid
graph LR
    Bus["Vehicle CAN Bus"] -->|Differential Signals| Transceiver["SN65HVD Transceiver"]
    Transceiver -->|RX Pin| PIO["can2040 State Machine"]
    PIO -->|Interrupt| ISR["can2040_cb_can"]
    ISR -->|Queue Send| Queue["can_queues.rx"]
    Queue -->|Task Notification| Task["can_recieveTask"]
    Task -->|Route Frames| Sinks["GVRET / SLCAN / ELM327 / MITM"]
```

Sources: [src/main.cpp:93-129](), [src/CanBus/CanBus.cpp:120-152]()

---

## Child Pages

For further details on setup, usage, and hardware fabrication, consult the following child pages:
- **[Getting Started & Usage](#1.1)** — Flashing instructions, USB-CDC interfaces, SavvyCAN/slcand integration, command shell reference, and web UI access.
- **[Hardware Designs](#1.2)** — OBD dongle PCB and perfboard schematics, KiCad sources, 3D printable case files, and pin assignments.

Sources: [Readme.md:88-140]()

---

