# Page: Overview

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

# Page: Getting Started & Usage

# Getting Started & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Readme.md](Readme.md)
- [hardware/PiCCANTE-OBD-Dongle/PCB/.gitignore](hardware/PiCCANTE-OBD-Dongle/PCB/.gitignore)
- [src/SysShell/handler.cpp](src/SysShell/handler.cpp)
- [src/SysShell/handler.hpp](src/SysShell/handler.hpp)

</details>



This page covers practical instructions for getting started with PiCCANTE: flashing firmware, understanding the multi-channel USB-CDC interface layout, connecting automotive tools like SavvyCAN and SocketCAN (`slcand`), referencing system shell commands, and accessing the web user interface.

## 1. Flashing & Firmware Deployment

PiCCANTE runs on Raspberry Pi Pico development boards powered by RP2040 or RP2350 (including Pico W and Pico 2 W variants) [Readme.md:99-100](). 

To deploy firmware:
1. Disconnect the board from power.
2. Press and hold the BOOTSEL button while plugging the USB cable into your host computer. The board mounts as a USB Mass Storage Device (`RPI-RP2`).
3. Drag and drop the pre-built `.uf2` firmware binary onto the drive, or build from source using CMake. The board will automatically reboot into the PiCCANTE firmware.

Sources: `[Readme.md:99-100]()`

---

## 2. USB-CDC Interface Layout

Upon boot, PiCCANTE enumerates as a composite USB device via TinyUSB, exposing multiple virtual serial communication (CDC) interfaces. These interfaces separate low-level interactive administration from high-speed binary bus streaming and SocketCAN tunneling.

```mermaid
graph TD
    subgraph "Host PC"
        A["SavvyCAN"] -->|Binary GVRET| B["USB-CDC 0"]
        C["Terminal / CLI"] -->|ASCII Shell| B
        D["can-utils / slcand"] -->|SLCAN Frames| E["USB-CDC 1..N"]
    end
    subgraph "PiCCANTE Firmware"
        B --> F["piccante::sys::shell::handler"]
        B --> G["gvret::handler"]
        E --> H["SLCAN Parsers"]
    end
    
    style B fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: USB-CDC Multiplexing and Protocol Endpoints mapping host software to internal firmware handlers.*

* **USB-CDC Channel 0:** Dedicated to the interactive PiCCANTE command shell (`piccante::sys::shell::handler`) and the binary GVRET protocol stream [Readme.md:51-52](). Switching between the ASCII shell and binary GVRET mode is handled dynamically via shell commands or protocol handshakes.
* **USB-CDC Channels 1 to 3 (SLCAN):** Dedicated SLCAN virtual serial ports mapped one-to-one with available physical CAN channels [Readme.md:53-54](). These interfaces allow direct integration with Linux `can-utils` and SocketCAN via `slcand` [Readme.md:53-54]().

Sources: `[Readme.md:51-54]()`, `[src/SysShell/handler.hpp:31-35]()`

---

## 3. SavvyCAN and SLCAN Usage

### SavvyCAN (GVRET Protocol)
PiCCANTE implements the binary GVRET protocol over USB-CDC 0 [Readme.md:51-52](). 
* Launch **SavvyCAN**.
* Add a new connection device and select **GVRET Serial Device**.
* Choose the virtual serial port corresponding to PiCCANTE's primary USB-CDC interface.
* SavvyCAN will automatically query bus speeds, device info, and stream CAN frames bidirectionally. Binary mode can also be explicitly toggled via the shell command `binary on` [src/SysShell/handler.hpp:69]().

### SocketCAN (`slcand`)
For Linux environments, the SLCAN endpoints expose standard serial line discipline interfaces:
```bash
# Attach USB-CDC channel 1 to SocketCAN interface can0 at 500000 bps
slcand -o -s6 /dev/ttyACM1 can0
ip link set can0 up
candump can0
```

Sources: `[Readme.md:51-54]()`, `[src/SysShell/handler.hpp:67-75]()`

---

## 4. System Shell Commands Quick Reference

The interactive shell processes incoming bytes byte-by-byte via `piccante::sys::shell::handler::process_byte()` [src/SysShell/handler.cpp:42-76](), handling backspace, echoing, line termination (`\r`, `\n`), and interruption via `Ctrl+C` (`byte == 3`) [src/SysShell/handler.cpp:57-64](). Commands are tokenized and looked up in the internal command dispatch map (`handler::commands`) [src/SysShell/handler.cpp:85-107]().

```mermaid
graph TD
    A["Incoming Byte"] --> B["piccante::sys::shell::handler::process_byte"]
    B --> C{"Check Special Char"}
    C -->|Backspace/Del| D["Pop Buffer & Erase Echo"]
    C -->|Ctrl+C| E["Set cancel_requested = true"]
    C -->|Newline/CR| F["piccante::sys::shell::handler::handle_cmd"]
    C -->|Normal Byte| G["Push to Buffer & Echo"]
    
    F --> H["Split Command & Arguments"]
    H --> I["Lookup in handler::commands map"]
    I --> J["Invoke Command Handler Function"]

    style B fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Shell input byte processing and dispatch control flow.*

### Built-in Command Reference Table

| Command | Arguments | Description | Code Reference |
| :--- | :--- | :--- | :--- |
| `echo` | `<on\|off>` | Toggle command echo in the shell | `[src/SysShell/handler.cpp:180-192]()` |
| `help` | None | Display list of available commands and descriptions | `[src/SysShell/handler.cpp:194-220]()` |
| `binary` | `<on\|off>` | Toggle GVRET binary streaming mode | `[src/SysShell/handler.cpp:109-115]()` |
| `can_enable` | `<bus> <bitrate>` | Enable specified CAN bus with bitrate | `[src/SysShell/handler.cpp:116-118]()` |
| `can_disable` | `<bus>` | Disable specified CAN bus | `[src/SysShell/handler.cpp:119-120]()` |
| `can_bitrate` | `<bus> <bitrate>` | Change active CAN bus bitrate | `[src/SysShell/handler.cpp:121-122]()` |
| `can_status` | None | Show operational status and statistics of all CAN buses | `[src/SysShell/handler.cpp:123-124]()` |
| `set_num_busses` | `[number]` | Configure active number of CAN buses | `[src/SysShell/handler.cpp:125-126]()` |
| `can_lock_rate` | `<on\|off>` | Lock baud rate against external GVRET/SLCAN changes | `[src/SysShell/handler.cpp:127-129]()` |
| `can_bridge` | `<off \| bus1 bus2>` | Bridge two CAN interfaces for MITM routing | `[src/SysShell/handler.cpp:130-132]()` |
| `settings` | None | Print current system configuration settings | `[src/SysShell/handler.cpp:133-133]()` |
| `save` | None | Persist active configuration settings to non-volatile flash | `[src/SysShell/handler.cpp:134-134]()` |
| `led_mode` | `<0-3>` | Set LED operational mode (0=OFF, 1=Power, 2=Activity) | `[src/SysShell/handler.cpp:135-137]()` |
| `log_level` | `<0-3>` | Set system log verbosity (0=DEBUG, 1=INFO, 2=WARN, 3=ERROR) | `[src/SysShell/handler.cpp:138-140]()` |
| `sys_stats` | `[cpu\|heap\|fs\|tasks\|uptime\|adc\|wifi]` | Display system performance statistics | `[src/SysShell/handler.cpp:141-148]()` |
| `wifi` | `info \| connect <ssid> <pass> \| ap <ssid> <pass> <chan> \| disable` | Configure Wi-Fi STA/AP modes (Pico W only) | `[src/SysShell/handler.cpp:151-157]()` |
| `telnet` | `enable \| disable \| <port>` | Configure embedded Telnet server | `[src/SysShell/handler.cpp:158-161]()` |
| `reset` | None | Perform a hardware system reboot via watchdog | `[src/SysShell/handler.cpp:162-163]()` |
| `sleep` | None | Enter immediate low-power sleep mode | `[src/SysShell/handler.cpp:164-165]()` |
| `idle_timeout` | `disable \| <minutes>` | Configure automatic inactivity deep sleep timeout | `[src/SysShell/handler.cpp:166-168]()` |
| `elm` | `<usb\|bt\|wifi> <can>` | Configure ELM327 emulator interface mapping | `[src/SysShell/handler.cpp:169-175]()` |
| `atz` | None | Trigger ELM emulator reset / initialization | `[src/SysShell/handler.cpp:176-178]()` |

Sources: `[src/SysShell/handler.cpp:40-178]()`, `[src/SysShell/handler.hpp:31-95]()`

---

## 5. Web UI Access (Pico W Models)

On Pico W and Pico 2 W builds equipped with CYW43 wireless support, PiCCANTE hosts an embedded web application [Readme.md:58-66]().

### Access Modes
1. **Access Point (AP) Mode:** PiCCANTE boots its own Wi-Fi network. Connect to the broadcasted SSID and navigate to `http://192.168.4.1` in your browser.
2. **Station (STA) Mode:** Configure the device to join your local network using the shell command:
   ```text
   wifi connect <ssid> <password>
   ```
   Once connected, retrieve the assigned IP address via `wifi info` and access it via browser.

### Features
* **Device Dashboard & Settings:** Modify system parameters, CAN bitrates, and routing rules [Readme.md:63-66]().
* **REST API:** Automated tools can query configuration and system statistics endpoints directly over HTTP.

Sources: `[Readme.md:58-66]()`

---

# Page: Hardware Designs

# Hardware Designs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hardware/PiCCANTE-OBD-Dongle/PCB/PiCCANTE-OBD-Dongle.kicad_pro](hardware/PiCCANTE-OBD-Dongle/PCB/PiCCANTE-OBD-Dongle.kicad_pro)
- [hardware/PiCCANTE-OBD-Dongle/PCB/PiCCANTE-OBD-Dongle.kicad_sch](hardware/PiCCANTE-OBD-Dongle/PCB/PiCCANTE-OBD-Dongle.kicad_sch)
- [hardware/PiCCANTE-OBD-Dongle/PCB/Top.jpg](hardware/PiCCANTE-OBD-Dongle/PCB/Top.jpg)
- [hardware/PiCCANTE-OBD-Dongle/PCB/case/Bottom.stl](hardware/PiCCANTE-OBD-Dongle/PCB/case/Bottom.stl)
- [hardware/PiCCANTE-OBD-Dongle/PCB/case/LID.stl](hardware/PiCCANTE-OBD-Dongle/PCB/case/LID.stl)
- [hardware/PiCCANTE-OBD-Dongle/Perfboard/Case.jpg](hardware/PiCCANTE-OBD-Dongle/Perfboard/Case.jpg)
- [hardware/PiCCANTE-OBD-Dongle/Perfboard/Perfboard_Bottom_Complete.jpg](hardware/PiCCANTE-OBD-Dongle/Perfboard/Perfboard_Bottom_Complete.jpg)
- [hardware/Simple.svg](hardware/Simple.svg)

</details>



## Purpose and Scope
This section details the physical hardware implementations supported by PiCCANTE, including custom printed circuit board (PCB) designs using KiCad, alternative perfboard wiring blueprints, 3D-printable enclosure models (`.stl`), and comprehensive pin assignments. PiCCANTE targets the RP2040 and RP2350 microcontrollers (such as the Raspberry Pi Pico W), integrating CAN transceiver circuitry, Micro SD card storage, and power management into a compact OBD-II form factor.

Sources:
- `hardware/PiCCANTE-OBD-Dongle/PCB/PiCCANTE-OBD-Dongle.kicad_sch` [hardware/PiCCANTE-OBD-Dongle/PCB/PiCCANTE-OBD-Dongle.kicad_sch:1-50]()
- `hardware/PiCCANTE-OBD-Dongle/PCB/PiCCANTE-OBD-Dongle.kicad_pro` [hardware/PiCCANTE-OBD-Dongle/PCB/PiCCANTE-OBD-Dongle.kicad_pro:1-50]()

---

## KiCad Sources & PCB Layout
The official OBD dongle PCB is designed using KiCad 9.0 (`PiCCANTE-OBD-Dongle.kicad_pro` [hardware/PiCCANTE-OBD-Dongle/PCB/PiCCANTE-OBD-Dongle.kicad_pro:1-10]). The schematic file `PiCCANTE-OBD-Dongle.kicad_sch` [hardware/PiCCANTE-OBD-Dongle/PCB/PiCCANTE-OBD-Dongle.kicad_sch:1-10] defines symbol libraries for generic connectors (`Conn_01x02_Pin` [hardware/PiCCANTE-OBD-Dongle/PCB/PiCCANTE-OBD-Dongle.kicad_sch:8-15]) and storage peripherals (`Micro_SD_Card` [hardware/PiCCANTE-OBD-Dongle/PCB/PiCCANTE-OBD-Dongle.kicad_sch:171-180]), alongside microcontroller pinouts for the RP2040/RP2350 core.

The layout emphasizes minimal track lengths for high-speed SPI communication with the Micro SD card socket and clean separation of CAN high/low lines from digital logic planes. Visual representations of the assembled PCB top and bottom layers are available via `Top.jpg` [hardware/PiCCANTE-OBD-Dongle/PCB/Top.jpg:1-4].

Sources:
- `hardware/PiCCANTE-OBD-Dongle/PCB/PiCCANTE-OBD-Dongle.kicad_sch` [hardware/PiCCANTE-OBD-Dongle/PCB/PiCCANTE-OBD-Dongle.kicad_sch:1-180]()
- `hardware/PiCCANTE-OBD-Dongle/PCB/PiCCANTE-OBD-Dongle.kicad_pro` [hardware/PiCCANTE-OBD-Dongle/PCB/PiCCANTE-OBD-Dongle.kicad_pro:1-52]()
- `hardware/PiCCANTE-OBD-Dongle/PCB/Top.jpg` [hardware/PiCCANTE-OBD-Dongle/PCB/Top.jpg:1-3]()

---

## Perfboard & Prototype Alternative Layouts
For users building PiCCANTE manually without custom PCB fabrication, alternative prototyping guides are provided. Fritzing breadboard design assets (`Simple.svg` [hardware/Simple.svg:1-10]) layout the connection nodes, strip lines, and power rails (`breadboardbreadboard` [hardware/Simple.svg:5-10], `sockets` [hardware/Simple.svg:22-27]). Completed perfboard wiring references are documented via `Perfboard_Bottom_Complete.jpg` [hardware/PiCCANTE-OBD-Dongle/Perfboard/Perfboard_Bottom_Complete.jpg:1-4] and `Case.jpg` [hardware/PiCCANTE-OBD-Dongle/Perfboard/Case.jpg:1-4].

Sources:
- `hardware/Simple.svg` [hardware/Simple.svg:1-25]()
- `hardware/PiCCANTE-OBD-Dongle/Perfboard/Perfboard_Bottom_Complete.jpg` [hardware/PiCCANTE-OBD-Dongle/Perfboard/Perfboard_Bottom_Complete.jpg:1-3]()
- `hardware/PiCCANTE-OBD-Dongle/Perfboard/Case.jpg` [hardware/PiCCANTE-OBD-Dongle/Perfboard/Case.jpg:1-3]()

---

## 3D-Printed Enclosure
The PiCCANTE OBD dongle includes a custom-designed 3D-printable enclosure split into a top lid and a bottom shell. 

- `LID.stl` [hardware/PiCCANTE-OBD-Dongle/PCB/case/LID.stl:1-10]: Contains the top cover mesh data, accommodating status LED visibility and USB port clearance.
- `Bottom.stl` [hardware/PiCCANTE-OBD-Dongle/PCB/case/Bottom.stl:1-12]: Contains the bottom chassis mesh, featuring mounting standoffs for the PCB/perfboard and alignment slots for the OBD-II connector interface.

Sources:
- `hardware/PiCCANTE-OBD-Dongle/PCB/case/LID.stl` [hardware/PiCCANTE-OBD-Dongle/PCB/case/LID.stl:1-10]()
- `hardware/PiCCANTE-OBD-Dongle/PCB/case/Bottom.stl` [hardware/PiCCANTE-OBD-Dongle/PCB/case/Bottom.stl:1-12]()

---

## Pin Assignments & Hardware Mapping
PiCCANTE maps specific microcontroller GPIO pins to peripherals like CAN transceivers (driven via `can2040` / PIO), SPI SD card interfaces, and status LEDs.

```mermaid
graph TD
    subgraph "Microcontroller"
        RP["RP2040/RP2350_MCU"]
    end
    subgraph "Peripherals"
        CAN["CAN_Transceiver"]
        SD["Micro_SD_Card"]
        LED["Status_LED"]
    end
    RP -->|"PIO_CAN_Pins"| CAN
    RP -->|"SPI_Pins"| SD
    RP -->|"GPIO_PWM"| LED

    classDef default fill:#none,stroke:#000,stroke-width:1px;
```
*Figure 1: Hardware peripheral mapping to RP2040/RP2350 internal subsystems.*

Sources:
- `hardware/PiCCANTE-OBD-Dongle/PCB/PiCCANTE-OBD-Dongle.kicad_sch` [hardware/PiCCANTE-OBD-Dongle/PCB/PiCCANTE-OBD-Dongle.kicad_sch:1-350]()

---

## Hardware Artifacts to Source Entity Association

```mermaid
graph TD
    SCH["PiCCANTE-OBD-Dongle.kicad_sch"] -->|DefinesSymbols| SYM["Micro_SD_Card"]
    PRO["PiCCANTE-OBD-Dongle.kicad_pro"] -->|ConfiguresBoard| DRC["DRC_Rules_And_Settings"]
    STL1["LID.stl"] -->|EnclosureTop| CASE["OBD_Dongle_Housing"]
    STL2["Bottom.stl"] -->|EnclosureBottom| CASE
    SVG["Simple.svg"] -->|BreadboardLayout| FRITZ["Fritzing_Design"]

    classDef default fill:#none,stroke:#000,stroke-width:1px;
```
*Figure 2: Association between hardware files in repository and physical design entities.*

Sources:
- `hardware/PiCCANTE-OBD-Dongle/PCB/PiCCANTE-OBD-Dongle.kicad_sch` [hardware/PiCCANTE-OBD-Dongle/PCB/PiCCANTE-OBD-Dongle.kicad_sch:1-50]()
- `hardware/PiCCANTE-OBD-Dongle/PCB/PiCCANTE-OBD-Dongle.kicad_pro` [hardware/PiCCANTE-OBD-Dongle/PCB/PiCCANTE-OBD-Dongle.kicad_pro:1-50]()
- `hardware/PiCCANTE-OBD-Dongle/PCB/case/LID.stl` [hardware/PiCCANTE-OBD-Dongle/PCB/case/LID.stl:1-5]()
- `hardware/PiCCANTE-OBD-Dongle/PCB/case/Bottom.stl` [hardware/PiCCANTE-OBD-Dongle/PCB/case/Bottom.stl:1-5]()
- `hardware/Simple.svg` [hardware/Simple.svg:1-10]()

---

# Page: Firmware Core Architecture

# Firmware Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [src/CanBus/CanBus.cpp](src/CanBus/CanBus.cpp)
- [src/config/FreeRTOSConfig.h](src/config/FreeRTOSConfig.h)
- [src/config/FreeRTOSFATConfig.h](src/config/FreeRTOSFATConfig.h)
- [src/config/sd_config.c](src/config/sd_config.c)
- [src/main.cpp](src/main.cpp)
- [src/sd_card/sd_card.cpp](src/sd_card/sd_card.cpp)
- [src/sd_card/sd_card.hpp](src/sd_card/sd_card.hpp)

</details>



The firmware core architecture establishes the runtime environment for PiCCANTE on RP2040 and RP2350 microcontrollers. It integrates FreeRTOS for multi-tasking, hardware-accelerated CAN bus communication via `can2040`, USB device stacks via TinyUSB, and various peripheral and protocol layers. 

As a parent page, this section offers a high-level overview of the firmware's foundational layers. Detailed technical specifications are maintained in the respective child pages:
- [Startup & Task Scheduling](#2.1) — `main()`, task creation, `FreeRTOSConfig.h`, priorities, idle handling, and multicore considerations.
- [CAN Bus Subsystem](#2.2) — `can2040`/PIO driver integration, queues, ISRs, frame structures, enabling/disabling, bitrates, and the MITM bridge.
- [Output Streams & Logging](#2.3) — `base_sink`/stream abstraction, USB CDC sink, UART sink, buffered sink, logger levels, format (`fmt`), and hex utilities.
- [Power Management & LED](#2.4) — Idle timeout, dormant sleep, watchdog, wake-on-CAN, and LED modes.
- [Storage, Settings & Stats](#2.5) — LittleFS driver and flash regions, settings persistence files, system/CAN/WiFi settings structs, and stats collection (heap, CPU, ADC, tasks).

---

## High-Level System Architecture

The firmware is structured around specialized FreeRTOS tasks communicating via thread-safe queues, task notifications, and direct hardware integrations. The diagram below illustrates how CAN frames flow from the hardware PIO engines through the receive pipeline into protocol translation layers, user shells, and interfaces.

```mermaid
graph TD
    subgraph "Hardware Layer"
        CAN_HW["CAN Transceiver / Pins"] --> PIO["RP2040 PIO / can2040"]
    end

    subgraph "FreeRTOS Tasks & Core Architecture"
        PIO --> ISR["can2040_cb_can (ISR)"]
        ISR --> RX_QUEUE["can_queues[bus].rx"]
        RX_QUEUE --> CAN_RX_TASK["can_recieveTask\n[src/main.cpp]"]
        
        CAN_RX_TASK --> MITM["piccante::can::mitm::bridge::handle()"]
        CAN_RX_TASK --> ELM["piccante::elm327::emu()"]
        CAN_RX_TASK --> GVRET["gvret_handler->comm_can_frame()"]
        CAN_RX_TASK --> SLCAN["slcan_handler[bus]->comm_can_frame()"]
        
        USB_DEVICE["usbDeviceTask\n[src/main.cpp]"] --> TUD["tud_task() / TinyUSB"]
        MAIN_TASK["main_interface_task\n[src/main.cpp]"] --> SHELL["piccante::sys::shell::handler"]
        MAIN_TASK --> GVRET_PROC["gvret_handler->process_byte()"]
    end

    subgraph "Output & Interfaces"
        GVRET --> OUSTREAM["piccante::out::stream"]
        SHELL --> OUSTREAM
        OUSTREAM --> SINK_MUX["sink_mux / usb_cdc_stream"]
    end

    Sources: ["src/main.cpp:73-202()", "src/CanBus/CanBus.cpp:120-152()"]
```

---

## Boot Sequence and Main Loop

Upon device reset, control enters `main()` in `src/main.cpp`. The initialization sequence prepares fundamental hardware layers, mounts internal storage, and spawns the FreeRTOS scheduler:

1. **UART & Logging**: Initializes diagnostic output via `piccante::uart::sink0.init()` and sets log levels (`src/main.cpp:206-210()`).
2. **Filesystem**: Mounts the LittleFS storage partition (`piccante::fs::init()`, `src/main.cpp:213()`).
3. **Task & Peripheral Launch**: Spawns FreeRTOS tasks responsible for USB management (`usbDeviceTask`), CAN frame processing (`can_recieveTask`), and user command interfaces (`main_interface_task`).
4. **Scheduler Start**: Hands control over to `vTaskStartScheduler()`.

Sources: [`src/main.cpp:205-218()`]

---

## FreeRTOS Task Layout

PiCCANTE runs several concurrent tasks managed by the FreeRTOS kernel configured in `src/config/FreeRTOSConfig.h`. The system task layout is summarized below:

| Task Name / Function | Role & Description | Coded Entity / Source |
| :--- | :--- | :--- |
| **USB Device Task** | Drives TinyUSB stack polls (`tud_task()`) for USB CDC and control requests. | `usbDeviceTask` (`src/main.cpp:73-90()`) |
| **CAN Receive Task** | Polls CAN receive queues, routes frames to the MITM bridge, ELM327 emulator, GVRET, and SLCAN handlers. | `can_recieveTask` (`src/main.cpp:93-129()`) |
| **Main Interface Task** | Processes incoming bytes from USB CDC / Telnet streams, driving both GVRET binary protocols and the interactive shell CLI. | `main_interface_task` (`src/main.cpp:132-202()`) |
| **Timer Task** | FreeRTOS daemon task processing software timers. | Managed by FreeRTOS kernel (`src/config/FreeRTOSConfig.h:109-112()`) |

```mermaid
classDiagram
    class MainApp {
        +int main()
        -usbDeviceTask()
        -can_recieveTask()
        -main_interface_task()
    }
    class CanBusDriver {
        +can2040_cb_can()
        +receive()
        +send()
    }
    class ProtocolHandlers {
        +gvret::handler
        +slcan::handler
        +elm327::emulator
    }
    class SystemShell {
        +sys::shell::handler
    }

    MainApp --> CanBusDriver : "Polls queues via can_recieveTask"
    MainApp --> ProtocolHandlers : "Dispatches frames"
    MainApp --> SystemShell : "Feeds unhandled bytes"
    CanBusDriver --> ProtocolHandlers : "Data Flow"

    Sources: ["src/main.cpp:73-202()", "src/CanBus/CanBus.cpp:120-152()"]
```

For detailed scheduling configurations, priority definitions, tickless idle behavior, and SMP multicore allocations, see [Startup & Task Scheduling](#2.1).

Sources: [`src/main.cpp:73-202()`, `src/config/FreeRTOSConfig.h:43-135()`]

---

## Data Flow: CAN to Protocol Handlers

The path of a CAN frame from physical bus wiring to application protocols follows a low-latency, interrupt-driven pipeline:

1. **Interrupt Capture**: The `can2040` PIO IRQ handler (`can2040_pio_irq_handler`) fires on frame reception.
2. **ISR Dispatch**: `can2040_cb_can` converts the raw hardware message into a internal `piccante::can::frame` struct and posts it to the respective bus RX queue using `xQueueSendFromISR` (`src/CanBus/CanBus.cpp:120-145()`).
3. **Receive Worker**: `can_recieveTask` awakens on queue data or task notifications, pulling frames from all active buses (`src/main.cpp:93-120()`).
4. **Routing**:
   - **MITM Bridge**: Evaluates if the frame should be modified or bridged to another bus (`piccante::can::mitm::bridge::handle`, `src/main.cpp:107()`).
   - **ELM327 Emulator**: If configured as the active OBD bus, passes the frame for PID matching and ISO-TP reassembly (`src/main.cpp:112-114()`).
   - **GVRET & SLCAN**: Feeds the frame into GVRET and SLCAN protocol handlers for transmission over USB or network sockets (`src/main.cpp:116-117()`).

For detailed implementation of the CAN driver, PIO state machine allocation, bitrates, and filtering, see [CAN Bus Subsystem](#2.2).

Sources: [`src/main.cpp:93-129()`, `src/CanBus/CanBus.cpp:120-152()`]

---

# Page: Startup & Task Scheduling

# Startup & Task Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [src/CanBus/CanBus.cpp](src/CanBus/CanBus.cpp)
- [src/config/FreeRTOSConfig.h](src/config/FreeRTOSConfig.h)
- [src/config/FreeRTOSFATConfig.h](src/config/FreeRTOSFATConfig.h)
- [src/config/sd_config.c](src/config/sd_config.c)
- [src/main.cpp](src/main.cpp)
- [src/sd_card/sd_card.cpp](src/sd_card/sd_card.cpp)
- [src/sd_card/sd_card.hpp](src/sd_card/sd_card.hpp)

</details>



## Purpose and Scope
This page documents the startup sequence, FreeRTOS configuration, task architecture, scheduling priorities, and multicore considerations for the PiCCANTE firmware. It details how `main()` initializes hardware subsystems, mounts storage, and spawns real-time tasks to handle USB communication, CAN bus frames, protocol translators, and the interactive shell.

Sources: `[src/main.cpp:1-218]`, `[src/config/FreeRTOSConfig.h:1-188]()`

---

## 1. Firmware Entry Point and Initialization (`main()`)

The execution begins in `main()` defined in `[src/main.cpp:205-218]`. Prior to starting the FreeRTOS scheduler, synchronous board initialization tasks are performed to ensure logging, serial outputs, and storage layers are accessible.

The startup sequence performs the following steps:
1. **UART Initialization**: Initializes `piccante::uart::sink0` at the configured baud rate for early logging or alternative serial output `[src/main.cpp:206]()`.
2. **Logging Level Configuration**: If compiled in debug mode (`DEBUG`), the global log level is set to `LEVEL_DEBUG` `[src/main.cpp:208-210]()`.
3. **Filesystem Mounting**: Initializes LittleFS via `piccante::fs::init()` to load persistent settings and static web assets `[src/main.cpp:213-217]()`.

```mermaid
sequenceDiagram
    title "Boot and Initialization Sequence"
    participant "main()" as main
    participant "piccante::uart::sink0" as UART
    participant "piccante::Log" as Log
    participant "piccante::fs" as FS
    participant "FreeRTOS Scheduler" as RTOS

    main->>UART: init(0, 1, piccanteUART_SPEED)
    main->>Log: set_log_level(LEVEL_DEBUG)
    main->>FS: init()
    alt FS Mount Success
        FS-->>main: true
        main->>Log: debug("LittleFS mounted successfully")
    else FS Mount Failure
        FS-->>main: false
        main->>Log: error("LittleFS mount failed")
    end
    main->>RTOS: vTaskStartScheduler()
```
Sources: `[src/main.cpp:205-218]()`

---

##  2. FreeRTOS Configuration (`FreeRTOSConfig.h`)

The FreeRTOS kernel is configured via `[src/config/FreeRTOSConfig.h]()` to support preemption, symmetric multiprocessing (SMP) on RP2040/RP2350 processors, and high-resolution tracking.

### Key Configuration Parameters
* **Preemption & Tick Rate**: `configUSE_PREEMPTION` is set to `1` with a tick rate (`configTICK_RATE_HZ`) of `1000` Hz (`[src/config/FreeRTOSConfig.h:44-48]()`).
* **Priorities**: `configMAX_PRIORITIES` is defined as `32` (`[src/config/FreeRTOSConfig.h:49]()`).
* **Heap Allocation**: Uses both static and dynamic allocation (`configSUPPORT_STATIC_ALLOCATION` and `configSUPPORT_DYNAMIC_ALLOCATION` are `1`) (`[src/config/FreeRTOSConfig.h:73-74]()`). Total heap size varies by target architecture:
  * RP2350: `182 * 1024` bytes (`[src/config/FreeRTOSConfig.h:75-76]()`).
  * Default/RP2040: `128 * 1024` bytes (`[src/config/FreeRTOSConfig.h:77-78]()`).
* **SMP Configuration**: When `FREE_RTOS_KERNEL_SMP` is active, `configNUMBER_OF_CORES` is set to `2`, core affinity is enabled (`configUSE_CORE_AFFINITY = 1`), and Core `0` acts as the ticking core (`[src/config/FreeRTOSConfig.h:123-135]()`).
* **Run-Time Stats**: `configGENERATE_RUN_TIME_STATS` is enabled, using `time_us_64()` as the high-resolution counter (`[src/config/FreeRTOSConfig.h:89-102]()`).

Sources: `[src/config/FreeRTOSConfig.h:1-188]()`

---

## 3. Task Layout & Architecture

PiCCANTE runs several concurrent tasks managed by the FreeRTOS scheduler. The core operational tasks defined in `[src/main.cpp]()` include:

1. **`usbDeviceTask`**: Initializes TinyUSB stack via `tud_init(0)` after a short delay and pumps the USB event loop (`tud_task()`) using adaptive delays depending on connection state (`[src/main.cpp:73-90]()`).
2. **`can_recieveTask`**: Periodically or via task notifications polls configured CAN busses (`piccante::can::receive`), processes MITM bridges (`piccante::can::mitm::bridge::handle`), handles ELM327 CAN interactions, and passes frames to GVRET and SLCAN protocol handlers (`[src/main.cpp:93-129]()`).
3. **`main_interface_task`**: Acts as the central command hub. It reads incoming bytes from USB CDC or Telnet queues, feeds the GVRET state machine (`gvret_handler->process_byte`), dispatches characters to the system shell (`shell_handler.process_byte`), and routes ELM327 serial commands (`[src/main.cpp:132-202]()`).

```mermaid
graph TD
    subgraph "Task Architecture & Data Flow"
        direction BT
        USB["usbDeviceTask()"] -->|tud_task| TUSB["TinyUSB Stack"]
        CAN["can_recieveTask()"] -->|receive()| CBUS["CanBus Subsystem"]
        CBUS -->|mitm::bridge| CBUS
        CBUS -->|comm_can_frame| GVRET["gvret_handler"]
        CBUS -->|comm_can_frame| SLCAN["slcan_handler"]
        
        MAIN["main_interface_task()"] -->|process_byte| GVRET
        MAIN -->|process_byte| SHELL["piccante::sys::shell::handler"]
        MAIN -->|queue send| ELM["piccante::elm327"]
    end
```
Sources: `[src/main.cpp:73-202]()`

---

## 4. Multicore Considerations

The firmware leverages the RP2040/RP2350 dual-core architecture through the official SMP port of FreeRTOS. 
* **SMP Kernel Integration**: Controlled via `FREE_RTOS_KERNEL_SMP`, the scheduler distributes ready tasks across available execution cores (`configNUMBER_OF_CORES = 2`) (`[src/config/FreeRTOSConfig.h:123-128]()`).
* **Core Affinity & Tick Core**: Core `0` is designated as the tick core (`configTICK_CORE = 0`), and core affinity features (`configUSE_CORE_AFFINITY`) allow explicit binding of performance-critical tasks to specific hardware cores if required (`[src/config/FreeRTOSConfig.h:129-133]()`).

Sources: `[src/config/FreeRTOSConfig.h:123-135]()`

---

## 5. Idle Handling & Power Management

Task execution loops leverage task notifications and yields to prevent unnecessary CPU spinning:
* **Idle Yielding**: `configIDLE_SHOULD_YIELD` is enabled to ensure tasks of equal priority yield the processor to the idle task when appropriate (`[src/config/FreeRTOSConfig.h:53]()`).
* **Sleep and Idle Reset**: When CAN frames or shell inputs are processed, idle timers are reset (`piccante::power::sleep::reset_idle_timer()`), preventing premature transitions into dormant sleep states (`[src/main.cpp:123]`, `[src/main.cpp:196-200]()`).

Sources: `[src/main.cpp:121-127]`, `[src/main.cpp:196-200]`, `[src/config/FreeRTOSConfig.h:53]()`

---

# Page: CAN Bus Subsystem

# CAN Bus Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fs_files/can_settings](fs_files/can_settings)
- [src/CanBus/CanBus.cpp](src/CanBus/CanBus.cpp)
- [src/CanBus/CanBus.hpp](src/CanBus/CanBus.hpp)
- [src/CanBus/frame.hpp](src/CanBus/frame.hpp)
- [src/CanBus/mitm_bridge/bridge.cpp](src/CanBus/mitm_bridge/bridge.cpp)
- [src/CanBus/mitm_bridge/bridge.hpp](src/CanBus/mitm_bridge/bridge.hpp)
- [src/SysShell/handler_can.cpp](src/SysShell/handler_can.cpp)
- [src/main.cpp](src/main.cpp)

</details>



The CAN Bus Subsystem provides multi-bus Controller Area Network (CAN) support for the PiCCANTE firmware, targeting RP2040 and RP2350 microcontrollers. It leverages the lightweight `can2040` software CAN implementation combined with the RP microcontroller's Programmable I/O (PIO) hardware blocks. The subsystem manages hardware initialization, interrupt service routines, FreeRTOS queueing abstractions for asynchronous frame processing, dynamic bitrate configuration, and bridging capabilities.

---

## Architecture & Driver Integration

The subsystem abstracts physical and soft-CAN interfaces through the `piccante::can` namespace. Each configured CAN bus maps to a specific PIO instance, state machine mask, and dedicated IRQ handler via the `CanGPIO` structure and global `can_buses` array. The `can2040` library drives the physical bit-timing entirely through PIO state machines and CPU interrupts.

```mermaid
graph TD
    subgraph "Hardware / PIO"
        PIO0[""PIO0 Instance / State Machines""] -->|Interrupt| ISR0[""PIOx_IRQHandler_CAN0()""]
    end

    subgraph "Code Entity Space"
        ISR0 -->|Invokes| CB[""can2040_pio_irq_handler(&can_buses[0])""]
        CB -->|Triggers Callback| CbCan[""can2040_cb_can()""]
        CbCan -->|Pushes Frame| Q[""can_queues[bus_num].rx""]
        Q -->|Consumed By| Task[""can_recieveTask()""]
    end

    Sources: src/CanBus/CanBus.hpp:31-75, src/CanBus/CanBus.cpp:54-101, src/main.cpp:93-129
```

Sources: `src/CanBus/CanBus.hpp:31-75`(), `src/CanBus/CanBus.cpp:54-101`(), `src/main.cpp:93-129`()

---

## Queues and ISR Handling

To decouple high-frequency CAN bus interrupts from protocol processing, the subsystem uses FreeRTOS queues for both transmission (`tx`) and reception (`rx`) buffers stored within `CanQueues`. When a valid frame is received, `can2040_cb_can()` parses the notification type and pushes the decoded `frame` structure into the appropriate bus queue using `xQueueSendFromISR()`.

```mermaid
graph LR
    subgraph "ISR Context"
        A[""can2040_cb_can()""] -->|""xQueueSendFromISR()""| B[""can_queues[bus_num].rx""]
    end
    subgraph "Task Context"
        B -->|""receive()""| C[""can_recieveTask()""]
    end

    Sources: src/CanBus/CanBus.cpp:49-53, src/CanBus/CanBus.cpp:120-152, src/main.cpp:93-129
```

If a queue fills up, overflow counters (`rx_overflow_counts`) are incremented inside a critical section. The core `can_recieveTask()` polls these queues, feeding frames concurrently into protocol handlers, logging sinks, and the MITM bridge.

Sources: `src/CanBus/CanBus.cpp:49-53`(), `src/CanBus/CanBus.cpp:120-152`(), `src/main.cpp:93-129`()

---

## Frame Data Structure

CAN frames are represented throughout the firmware via the unified `piccante::can::frame` struct. It normalizes standard and extended identifiers, Remote Transmission Requests (RTR), Data Length Codes (DLC), and payload data bytes or 32-bit words.

```cpp
struct frame {
    bool extended;
    bool rtr;
    uint32_t id;
    uint32_t dlc;
    union {
        uint8_t data[8];
        uint32_t data32[2];
    };
};
```

Sources: `src/CanBus/frame.hpp:23-32`()

---

## Lifecycle Control, Enable/Disable, & Bitrates

The subsystem provides functions to dynamically enable, disable, and reconfigure CAN bus parameters at runtime. Bus speeds default to `DEFAULT_BUS_SPEED` (500,000 bps) but can be reconfigured via shell commands or the web API.

Shell commands handled by `piccante::sys::shell::handler` translate operator requests into subsystem API calls such as `piccante::can::enable()`, `piccante::can::disable()`, and `piccante::can::set_bitrate()`.

Sources: `src/CanBus/CanBus.hpp:65-71`(), `src/SysShell/handler_can.cpp:30-112`()

---

## MITM Bridge Integration

PiCCANTE includes a Man-in-the-Middle (MITM) bridging mechanism that intercepts frames arriving on one CAN bus and selectively forwards or modifies them before transmitting them onto another bus. 

For full technical details on bridge configuration, routing state machines, and modification hooks, see [MITM Bridge](#2.2.1).

Sources: `src/CanBus/mitm_bridge/bridge.hpp:22-25`(), `src/CanBus/mitm_bridge/bridge.cpp:30-63`()

---

# Page: MITM Bridge

# MITM Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fs_files/can_settings](fs_files/can_settings)
- [src/CanBus/frame.hpp](src/CanBus/frame.hpp)
- [src/CanBus/mitm_bridge/bridge.cpp](src/CanBus/mitm_bridge/bridge.cpp)
- [src/CanBus/mitm_bridge/bridge.hpp](src/CanBus/mitm_bridge/bridge.hpp)
- [src/SysShell/handler_can.cpp](src/SysShell/handler_can.cpp)

</details>



## Purpose and Scope

This page documents section 2.2.1, the **Man-in-the-Middle (MITM) Bridge** subsystem of PiCCANTE. The MITM bridge provides bus-to-bus frame forwarding, allowing frames captured on one Controller Area Network (CAN) bus to be transparently retransmitted onto another. This is useful for active protocol analysis, injection, and selective frame modification between isolated vehicle networks (e.g., bridging Infotainment and Powertrain CAN buses).

---

## Architecture & Implementation

The MITM bridge is implemented within the `piccante::can::mitm::bridge` namespace. It coordinates frame forwarding between two selected buses using a FreeRTOS mutex to guarantee thread safety when modifying or reading the active bridge configuration.

### Data Flow

When a frame is received on any CAN bus, the frame handling pipeline evaluates whether a bridge is active between the source bus and its partner. If a match occurs, the frame is duplicated and transmitted to the target bus via `can::send_can()`.

```mermaid
graph TD
    subgraph "CAN Subsystem"
        A["CAN ISR / RX Task"] --> B["can::frame"]
    end
    
    subgraph "piccante::can::mitm::bridge"
        B --> C["bridge::handle(bus, frame)"]
        C --> D{{"xSemaphoreTake(bridge_mtx)"}}
        D -->|Failed| E["Return false"]
        D -->|Success| F{{"bridged.first == bridged.second?"}}
        F -->|Yes (Disabled)| G["Release Mutex & Return false"]
        F -->|No| H{{"bus == bridged.first?"}}
        H -->|Yes| I["can::send_can(bridged.second, frame)"]
        H -->|No| J{{"bus == bridged.second?"}}
        J -->|Yes| K["can::send_can(bridged.first, frame)"]
        I --> L["Release Mutex & Return true"]
        K --> L
    end
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#fbb,stroke:#333,stroke-width:2px
```

*Sources: `src/CanBus/mitm_bridge/bridge.cpp` [src/CanBus/mitm_bridge/bridge.cpp:44-63]()*

---

## Key Functions and Classes

The subsystem exposes two primary functions defined in `src/CanBus/mitm_bridge/bridge.hpp`:

*   `void set_bridge(uint8_t bus1, uint8_t bus2)`: Configures the two bus IDs to be bridged together. If `bus1` equals `bus2`, bridging is effectively disabled. The state is saved to non-volatile storage via `store_bridge_settings()`. Protected by `bridge_mtx`.
*   `bool handle(uint8_t bus, const can::frame& frame)`: Intercepts a `can::frame` arriving from `bus`. If the source bus matches one side of the active bridge configuration, it forwards the frame to the alternate bus using `can::send_can()`. Returns `true` if the frame was bridged, `false` otherwise.

```mermaid
classDiagram
    class bridge {
        <<namespace>>
        -std::pair<uint8_t, uint8_t> bridged
        -SemaphoreHandle_t bridge_mtx
        +set_bridge(uint8_t bus1, uint8_t bus2) void
        +handle(uint8_t bus, const can::frame& frame) bool
    }
    class frame {
        +bool extended
        +bool rtr
        +uint32_t id
        +uint32_t dlc
        +uint8_t data[8]
    }
    bridge ..> frame : inspects / forwards
```

*Sources: `src/CanBus/mitm_bridge/bridge.hpp` [src/CanBus/mitm_bridge/bridge.hpp:22-25](), `src/CanBus/mitm_bridge/bridge.cpp` [src/CanBus/mitm_bridge/bridge.cpp:23-63]()*

---

## Shell Configuration & CLI Commands

The MITM bridge parameters can be inspected and altered interactively via the system command-line interface (CLI). Shell handlers interact with the underlying CAN subsystem and bridge configurations through dedicated commands.

*   `can_enable <bus> <bitrate>`: Enables a specified CAN bus at the given bitrate [src/SysShell/handler_can.cpp:30-63]().
*   `can_disable <bus>`: Disables a running CAN bus [src/SysShell/handler_can.cpp:64-80]().
*   `can_status`: Prints diagnostics, buffer metrics, and error statistics for all configured buses [src/SysShell/handler_can.cpp:113-159]().

*Sources: `src/SysShell/handler_can.cpp` [src/SysShell/handler_can.cpp:30-159]()*

---

# Page: Output Streams & Logging

# Output Streams & Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fs_files/wifi_data](fs_files/wifi_data)
- [src/Logger/Logger.cpp](src/Logger/Logger.cpp)
- [src/Logger/Logger.hpp](src/Logger/Logger.hpp)
- [src/fmt.hpp](src/fmt.hpp)
- [src/outstream/stream.hpp](src/outstream/stream.hpp)
- [src/outstream/uart_stream.cpp](src/outstream/uart_stream.cpp)
- [src/outstream/usb_cdc_stream.cpp](src/outstream/usb_cdc_stream.cpp)
- [src/outstream/usb_cdc_stream.hpp](src/outstream/usb_cdc_stream.hpp)
- [src/util/hexstr.hpp](src/util/hexstr.hpp)
- [src/wifi/telnet/buffered_sink.hpp](src/wifi/telnet/buffered_sink.hpp)

</details>



## Purpose & Scope
This page documents the output stream and logging architecture in PiCCANTE. The system provides a unified abstraction layer over hardware output interfaces (such as USB CDC virtual serial ports and physical UARTs) supporting formatted string streaming (`operator<<`), multiplexing (`sink_mux`), buffered timed flushing (`timeout_buffer_sink`), centralized severity-based logging (`Log`), and utility functions for string formatting (`fmt::sprintf`) and hexadecimal parsing.

Sources: `[src/outstream/stream.hpp:1-190]()`, `[src/Logger/Logger.hpp:1-120]`, `[src/outstream/usb_cdc_stream.hpp:1-58]()`

---

## Sink & Stream Abstraction Architecture

PiCCANTE decouples data formatting from physical transport channels through two core abstractions:
1. `piccante::out::base_sink`: An abstract interface defining raw byte writing and flushing functions `[src/outstream/stream.hpp:37-43]()`.
2. `piccante::out::stream`: A type-safe stream wrapper providing `operator<<` overloads for strings, integers, floating-point numbers, raw memory buffers, and pointers `[src/outstream/stream.hpp:72-188]()`.
3. `piccante::out::sink_mux`: A multiplexing sink that fans out incoming `write()` and `flush()` calls to multiple registered underlying sinks `[src/outstream/stream.hpp:45-70]()`.

```mermaid
classDiagram
    direction TB
    class base_sink {
        <<interface>>
        +write(const char* v, std::size_t s)* void
        +flush()* void
    }
    class sink_mux {
        -sinks_ std::vector<base_sink*>
        +add_sink(base_sink* sink) void
        +remove_sink(base_sink* sink) void
        +write(const char* v, std::size_t s) void
        +flush() void
    }
    class USB_CDC_Sink {
        -itf uint8_t
        -retries uint8_t
        +write(const char* v, std::size_t s) void
        +flush() void
    }
    class uart_sink {
        -uart_instance uart_inst_t*
        +init(uint8_t pin_tx, uint8_t pin_rx, uint32_t baud) void
        +write(const char* v, std::size_t s) void
        +flush() void
    }
    class timeout_buffer_sink {
        -underlying_sink base_sink&
        -buffer std::vector<char>
        -buffer_mutex SemaphoreHandle_t
        -flush_task_handle TaskHandle_t
        +write(const char* data, std::size_t len) void
        +force_flush() void
        +flush() void
    }
    class stream {
        -sink_ base_sink&
        +operator<<(const std::string_view& str) stream&
        +operator<<(T value) stream&
        +flush() void
    }

    base_sink <|-- sink_mux
    base_sink <|-- USB_CDC_Sink
    base_sink <|-- uart_sink
    base_sink <|-- timeout_buffer_sink
    sink_mux o-- base_sink : "aggregates"
    stream --> base_sink : "targets"
```

Sources: `[src/outstream/stream.hpp:37-188]()`

---

## Concrete Sinks: USB CDC & UART

### USB CDC Sink (`USB_CDC_Sink`)
The `USB_CDC_Sink` class adapts TinyUSB's CDC class device driver into a `base_sink` [src/outstream/usb_cdc_stream.hpp:27-37](). It handles backpressure by checking available write space using `tud_cdc_n_write_available()`, retrying writes, yielding CPU cycles via FreeRTOS `taskYIELD()` or `vTaskDelay()`, and flushing buffers `[src/outstream/usb_cdc_stream.cpp:23-55]()`.

Interface helper functions manage multiple virtual CDC endpoints dynamically:
```cpp
// Dynamic stream/sink factory for USB CDC interfaces
inline out::stream& out(uint8_t itf);
inline out::stream& out0 = out(0);
```
Sources: `[src/outstream/usb_cdc_stream.hpp:42-56]`, `[src/outstream/usb_cdc_stream.cpp:23-56]()`

### UART Sink (`uart_sink`)
The `uart_sink` class wraps the Raspberry Pi Pico SDK UART hardware interface, supporting blocking data transmission and transmission waiting (`uart_tx_wait_blocking`) for synchronous logging or direct serial communication `[src/outstream/uart_stream.cpp:28-43]()`.

Sources: `[src/outstream/uart_stream.cpp:28-43]()`

---

## Buffered Sinks

### Timeout Buffer Sink (`timeout_buffer_sink`)
The `timeout_buffer_sink` decorator buffers writes to reduce overhead on slow transports (such as network sockets or telnet links) `[src/wifi/telnet/buffered_sink.hpp:29-120]()`. 

Key mechanisms include:
* **Mutex Protection**: Thread-safe access to internal buffers via FreeRTOS mutexes `[src/wifi/telnet/buffered_sink.hpp:35]`.
* **Background Flush Task**: A dedicated FreeRTOS task running `flush_task()` periodically checks if `DEFAULT_FLUSH_TIMEOUT` (26 ms) has elapsed since the last flush, triggering `force_flush()` automatically `[src/wifi/telnet/buffered_sink.hpp:37-39]`, `[src/wifi/telnet/buffered_sink.hpp:105-116]()`.
* **Capacity Overflow**: Forces an immediate write-through if incoming data exceeds `BUFFER_SIZE` (1000 bytes) `[src/wifi/telnet/buffered_sink.hpp:55-63]`, `[src/wifi/telnet/buffered_sink.hpp:118]()`.

Sources: `[src/wifi/telnet/buffered_sink.hpp:29-120]()`

---

## Logging Subsystem (`Log`)

The `piccante::Log` class provides a centralized, severity-filtered logging facility `[src/Logger/Logger.hpp:28-120]()`.

### Log Levels
Severity levels are defined in `piccante::Log::Level`:
* `LEVEL_DEBUG` (0)
* `LEVEL_INFO` (1)
* `LEVEL_WARNING` (2)
* `LEVEL_ERROR` (3)

### Components & Data Flow
```mermaid
graph TD
    subgraph ClientCode["Client Code"]
        A1["piccante::Log::info << 'Message'"]
    end

    subgraph LogSubsystem["piccante::Log Subsystem"]
        A2["piccante::Log::LogStream"]
        A3["piccante::Log::LogSink"]
        A4{{"current_level <= level?"}}
    end

    subgraph OutputDestination["Output Streams"]
        A5["piccante::out::stream"]
        A6["uart_sink / USB_CDC_Sink"]
    end

    A1 -->|operator<<| A2
    A2 -->|forwards chunks| A3
    A3 --> A4
    A4 -- Yes -->|prepends [LEVEL] & formats lines| A5
    A4 -- No -->|drops message| Drop["Discard"]
    A5 --> A6
```

Sources: `[src/Logger/Logger.hpp:28-120]`, `[src/Logger/Logger.cpp:22-39]()`

---

## Utilities: `fmt` & `hex`

### Formatting (`fmt::sprintf`)
The `fmt::sprintf` utility wraps standard `std::snprintf` and C-string formatting into a safe C++ `std::string` return type `[src/fmt.hpp:24-44]()`.

```cpp
namespace fmt {
template <typename... Args>
static std::string sprintf(const std::string_view& fmtstr, const Args&... args);
}
```
Sources: `[src/fmt.hpp:24-44]()`

### Hexadecimal Parsing (`piccante::hex`)
The `piccante::hex` namespace provides parsing functions for individual hex characters and full hex strings (e.g., converting `"DEADBEEF"` into its integer representation) `[src/util/hexstr.hpp:22-57]()`.

```cpp
namespace piccante::hex {
inline unsigned int parse(char byte);
inline unsigned int parse(const std::string_view& str);
}
```
Sources: `[src/util/hexstr.hpp:22-57]()`

---

# Page: Power Management & LED

# Power Management & LED

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/led/led.cpp](src/led/led.cpp)
- [src/led/led.hpp](src/led/led.hpp)
- [src/power/sleep.cpp](src/power/sleep.cpp)
- [src/power/sleep.hpp](src/power/sleep.hpp)

</details>



## Purpose and Scope
This page details the implementation of power management, system sleep, idle timeout detection, the hardware watchdog, wake-on-CAN functionality, and LED operational modes within PiCCANTE. These subsystems ensure the device can safely enter low-power states when vehicle activity ceases, automatically recover upon network activity, monitor system health against hangs, and provide visual indicators via onboard or wireless-chip LEDs.

---

## Power Management Architecture

The power management subsystem resides under `src/power/sleep.cpp` and `src/power/sleep.hpp`. It relies on FreeRTOS software timers to monitor bus activity and utilizes the RP2040/RP2350 hardware sleep API (`pico/sleep.h`) and hardware watchdog (`hardware/watchdog.h`) to govern power consumption and recovery.

### Idle Timeout and Sleep Lifecycle

The system tracks inactivity via an idle detection task (`idle_detection_task`) running at `tskIDLE_PRIORITY + 1` [src/power/sleep.cpp:59-132](). 

```
+-----------------------------------------------------------------+
|                   Idle Detection & Sleep Flow                   |
+-----------------------------------------------------------------+

  [System Start: piccante::power::sleep::init()]
                        |
                        v
         [Create Task: idle_detection_task]
                        |
                        v
         [Query Settings: get_idle_sleep_minutes()]
                        |
         +--------------+--------------+
         | > 0                         | == 0
         v                             v
[Create/Update xTimer]        [Disable/Delete Timer]
         |
         v
[Timer Expires: idle_timer_callback()]
         |
         v
[enter_sleep_mode()]
   - Stop Watchdog
   - Set LED MODE_OFF
   - Stop WiFi (if WIFI_ENABLED)
   - Suspend FreeRTOS Scheduler (vTaskSuspendAll)
   - Reset Core 1 (multicore_reset_core1)
   - Switch ROSC (sleep_run_from_rosc)
   - Enter Dormant Sleep (sleep_goto_dormant_until_edge_high)
         |
         v (Wake-on-CAN Edge on piccanteCAN0_RX_PIN)
[wake_up()]
   - Trigger Watchdog Reboot (watchdog_reboot)
```

Sources: `src/power/sleep.cpp`

### Key Functions and Data Structures

- `piccante::power::sleep::init()`: Creates the idle detection task and initializes the hardware watchdog with a 10-second timeout (`src/power/sleep.cpp:126-141]`).
- `piccante::power::sleep::reset_idle_timer()`: Resets the FreeRTOS software timer (`idle_timer`) and triggers `wake_up()` if the system is currently sleeping (`src/power/sleep.cpp:143-148]`).
- `piccante::power::sleep::enter_sleep_mode()`: Disables the watchdog, sets the LED mode to off, deinitializes wireless peripherals, suspends the scheduler, halts Core 1, switches clock execution to the Ring Oscillator (ROSC), and enters dormant sleep until an edge high transition is detected on `piccanteCAN0_RX_PIN` (`src/power/sleep.cpp:151-183]`).
- `piccante::power::sleep::wake_up()`: Reboots the system cleanly via the hardware watchdog to restore full operational state following a wake event (`src/power/sleep.cpp:185-200]`).

---

## Watchdog Integration

The hardware watchdog protects against deadlocks or task freezes:
- Enabled during startup in `init()` with a `10000` ms (10-second) window (`src/power/sleep.cpp:139-140]`).
- Refreshed periodically inside the `idle_detection_task` loop via `watchdog_update()` (`src/power/sleep.cpp:120`).
- Explicitly disabled inside `enter_sleep_mode()` before dropping into dormant sleep (`src/power/sleep.cpp:159`).

---

## LED Subsystem

The LED controller (`src/led/led.cpp` and `src/led/led.hpp`) manages visual feedback depending on board variant and system state.

### LED Operational Modes

```
+-----------------------------------------------------------------+
|                    LED Modes & Data Flow                        |
+-----------------------------------------------------------------+

  [piccante::led::set_mode(Mode)]
                 |
        +--------+--------+
        |                 |
        v                 v
   [MODE_OFF]        [MODE_PWR / MODE_CAN]
   - LED Off         - LED On (Solid)
                     - blink() triggers
                       asynchronous toggle
                       via blink_task()
```

Sources: `src/led/led.cpp`, `src/led/led.hpp`

- `MODE_OFF`: LED is turned completely off (`src/led/led.hpp:24`).
- `MODE_PWR`: LED remains solidly lit to indicate power state (`src/led/led.hpp:25`).
- `MODE_CAN`: Default mode. LED remains lit and supports brief activity blinks (`src/led/led.hpp:26`).

### Hardware Abstraction (Standard vs Pico W)
- **Non-W Variants**: Utilizes standard GPIO `25` (`src/led/led.cpp:36`).
- **Pico W Variants**: Utilizes the CYW43 wireless chip's onboard WL GPIO LED pin (`CYW43_WL_GPIO_LED_PIN`), guarded by `WIFI_ENABLED` (`src/led/led.cpp:23-25`, `50`).

### Key Functions
- `piccante::led::init(Mode mode)`: Initializes GPIO or CYW43 architecture state and spawns the asynchronous `blink_task` at priority `tskIDLE_PRIORITY + 2` (`src/led/led.cpp:68-81`).
- `piccante::led::set_mode(Mode mode)`: Switches the operational mode and updates the physical output state immediately (`src/led/led.cpp:83-97`).
- `piccante::led::blink()`: Requests a brief toggle cycle (duration `50` ms) when frame activity occurs, provided the mode is `MODE_CAN` (`src/led/led.cpp:39, 101-106`).

---

## Summary of Subsystem Interactions

| Subsystem Component | File Path | Role |
| :--- | :--- | :--- |
| `piccante::power::sleep` | `src/power/sleep.cpp` | Idle tracking, FreeRTOS timers, dormant sleep entry, wake-on-CAN. |
| `piccante::led` | `src/led/led.cpp` | LED modes (`MODE_OFF`, `MODE_PWR`, `MODE_CAN`), blink task, Pico W / GPIO bridging. |

Sources: `src/power/sleep.cpp`, `src/led/led.cpp`, `src/power/sleep.hpp`, `src/led/led.hpp`

---

# Page: Storage, Settings & Stats

# Storage, Settings & Stats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [flash_region.template.ld](flash_region.template.ld)
- [fs_end_flash.ld](fs_end_flash.ld)
- [fs_files/system_settings](fs_files/system_settings)
- [src/CommProto/gvret/gvret.hpp](src/CommProto/gvret/gvret.hpp)
- [src/SysShell/settings.cpp](src/SysShell/settings.cpp)
- [src/SysShell/settings.hpp](src/SysShell/settings.hpp)
- [src/config/FreeRTOSConfig.h](src/config/FreeRTOSConfig.h)
- [src/config/FreeRTOSFATConfig.h](src/config/FreeRTOSFATConfig.h)
- [src/config/sd_config.c](src/config/sd_config.c)
- [src/fs/littlefs_driver.cpp](src/fs/littlefs_driver.cpp)
- [src/fs/littlefs_driver.hpp](src/fs/littlefs_driver.hpp)
- [src/sd_card/sd_card.cpp](src/sd_card/sd_card.cpp)
- [src/sd_card/sd_card.hpp](src/sd_card/sd_card.hpp)
- [src/stats/stats.cpp](src/stats/stats.cpp)
- [src/stats/stats.hpp](src/stats/stats.hpp)

</details>



## Purpose and Scope
This page details the persistent storage, configuration management, and system telemetry architecture of PiCCANTE. It covers the LittleFS driver integration mapped onto RP2040/RP2350 internal flash memory regions, the serialization of system and wireless settings structs, and the statistics collection subsystem gathering real-time telemetry including FreeRTOS task CPU utilization, heap utilization, filesystem stats, and hardware metrics.

---

## LittleFS Driver & Flash Memory Layout

PiCCANTE utilizes **LittleFS** as its embedded filesystem, mapped directly to an allocated flash region on the microcontroller. The flash layout is defined by the linker script symbols `__filesystem_start` and `__filesystem_end` [src/fs/littlefs_driver.cpp:36-38](), which reserve a designated sector range at the tail end of program flash memory.

### Driver Architecture & Safety

The LittleFS driver is implemented in `piccante::fs` [src/fs/littlefs_driver.cpp:39-188]() and bridges LittleFS block device callbacks to the Pico SDK flash API:
* **`flash_read`**: Directly reads from XIP memory mapped base address via `memcpy` [src/fs/littlefs_driver.cpp:59-64]().
* **`flash_prog` & `flash_erase`**: Program and erase operations utilize Pico SDK's `flash_safe_execute` wrapper [src/fs/littlefs_driver.cpp:87-126]() to safely suspend dual-core operations and disable interrupts during raw flash manipulation.
* **`lock` & `unlock`**: Mutex protection is enforced using a FreeRTOS mutex (`flash_mutex`) to ensure thread-safe concurrent filesystem access across multiple tasks [src/fs/littlefs_driver.cpp:49-56], [src/fs/littlefs_driver.cpp:131-143]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        LFS["piccante::fs::lfs"]
        CFG["lfs_config cfg"]
        INIT["piccante::fs::init()"]
        READ["flash_read()"]
        PROG["flash_prog()"]
        ERASE["flash_erase()"]
        SAFE["flash_safe_execute()"]
    end

    INIT -->|Mounts| LFS
    LFS -->|Reads via XIP| READ
    LFS -->|Programs via wrapper| PROG
    LFS -->|Erases via wrapper| ERASE
    PROG -->|Calls| SAFE
    ERASE -->|Calls| SAFE
    CFG -->|Context Pointer| LFS

    style LFS fill:#f9f,stroke:#333,stroke-width:2px
    style INIT fill:#f9f,stroke:#333,stroke-width:2px
```
*Sources: [src/fs/littlefs_driver.cpp:39-188]()*

---

## Settings Persistence & Configuration Structs

Configuration parameters are stored on the LittleFS filesystem under dedicated binary/serialized files (`system_settings` and `wifi_data`) [src/SysShell/settings.cpp:57-58](). Thread safety for runtime configuration changes and disk writes is managed via a FreeRTOS settings mutex [src/SysShell/settings.cpp:53-80]().

### Configuration Structs

All settings structures use `#pragma pack(push, 1)` to guarantee deterministic memory layouts when reading and writing raw byte buffers to flash:

* **`system_settings`** [src/SysShell/settings.hpp:25-34]():
  * `bool echo`: Shell command echoing enabled/disabled.
  * `uint8_t log_level`: Global logging verbosity threshold.
  * `led::Mode led_mode`: Status LED display mode.
  * `uint8_t wifi_mode`: Operational wireless mode (Station/AP/Off).
  * `uint8_t idle_sleep_minutes`: Inactivity timeout before dormant sleep.
  * `uint8_t elm_can_bus`: Selected CAN bus index for ELM327 emulation.
  * `bool baudrate_lockout`: Lockout flag preventing external interfaces from altering CAN bus speeds.

* **`wifi_settings`** [src/SysShell/settings.hpp:39-50]() (compiled when `WIFI_ENABLED` is active):
  * `std::string ssid`: Wireless network SSID.
  * `std::string password`: Pre-shared key.
  * `uint8_t channel`: Wi-Fi operating channel.
  * `telnet_settings telnet`: Nested struct containing `port` (uint16_t) and `enabled` (bool).
  * `uint8_t elm_interface`: Selected transport layer for ELM327 (USB, Bluetooth, WiFi).
  * `uint32_t bluetooth_pin`: Pairing PIN for Bluetooth SPP.

```mermaid
graph TD
    subgraph "Code Entity Space"
        LOAD["piccante::sys::settings::load_settings()"]
        STORE["piccante::sys::settings::store()"]
        SYS_STRUCT["system_settings cfg"]
        WIFI_STRUCT["wifi_settings wifi_cfg"]
        LFS_FILE["LittleFS File API"]
    end

    LOAD -->|Reads bytes| LFS_FILE
    LFS_FILE -->|Populates| SYS_STRUCT
    LFS_FILE -->|Populates| WIFI_STRUCT
    STORE -->|Serializes & Writes| LFS_FILE
    SYS_STRUCT -->|Modified via Setters| STORE
    WIFI_STRUCT -->|Modified via Setters| STORE

    style LOAD fill:#f9f,stroke:#333,stroke-width:2px
    style STORE fill:#f9f,stroke:#333,stroke-width:2px
    style SYS_STRUCT fill:#f9f,stroke:#333,stroke-width:2px
```
*Sources: [src/SysShell/settings.hpp:23-51](), [src/SysShell/settings.cpp:37-214]()*

---

## Telemetry & Statistics Subsystem

The statistics collection module (`piccante::sys::stats`) runs a dedicated background FreeRTOS task (`StatsTask`) that samples system health, RTOS task states, heap usage, uptime, filesystem capacity, and hardware analog inputs [src/stats/stats.cpp:44-167]().

### Core Metrics & Data Structures

* **`MemoryStats`**: Captures free heap, minimum ever free heap (high water mark), total heap size (`configTOTAL_HEAP_SIZE`), and usage percentage [src/stats/stats.cpp:169-180]().
* **`UptimeInfo`**: Computes days, hours, minutes, seconds, and raw tick counts from `xTaskGetTickCount()` [src/stats/stats.cpp:182-194]().
* **`FilesystemStats`**: Queries `lfs_fs_size(&piccante::fs::lfs)` to report total blocks, block size, and storage utilization [src/stats/stats.cpp:196-204]().
* **`TaskStats` & `TaskInfo`**: Uses `uxTaskGetSystemState()` to iterate over active RTOS tasks, tracking stack high-water marks, core affinities, state, and per-core CPU utilization derived from run-time stats counters [src/stats/stats.cpp:54-133]().

### Run-Time Stats Configuration

FreeRTOS run-time stats gathering is enabled via `configGENERATE_RUN_TIME_STATS 1` in `FreeRTOSConfig.h` [src/config/FreeRTOSConfig.h:90](). The high-resolution microsecond timer `time_us_64()` acts as the underlying time counter source (`portGET_RUN_TIME_COUNTER_VALUE()`) [src/config/FreeRTOSConfig.h:98-102]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        STATS_TASK["stats_task()"]
        POPULATE["populate_task_stats()"]
        SYS_STATE["uxTaskGetSystemState()"]
        MEM_STATS["get_memory_stats()"]
        FS_STATS["get_filesystem_stats()"]
        UPTIME["get_uptime()"]
    end

    STATS_TASK -->|Periodic 1s Delay| POPULATE
    POPULATE -->|Queries OS| SYS_STATE
    STATS_TASK -->|Exposes API| MEM_STATS
    STATS_TASK -->|Exposes API| FS_STATS
    STATS_TASK -->|Exposes API| UPTIME

    style STATS_TASK fill:#f9f,stroke:#333,stroke-width:2px
    style POPULATE fill:#f9f,stroke:#333,stroke-width:2px
```
*Sources: [src/stats/stats.cpp:44-194](), [src/config/FreeRTOSConfig.h:90-102]*

---

## SD Card Integration (FreeRTOS-FAT)

In addition to internal flash storage via LittleFS, PiCCANTE includes support for external SD card interfacing using **FreeRTOS-FAT** (`piccante::sd`) [src/sd_card/sd_card.cpp:32-143](). 

* **Initialization**: The SD card is initialized via `FF_SDDiskInit("sd0")` over a hardware SPI interface configured in `src/config/sd_config.c` [src/sd_card/sd_card.cpp:38-43](), [src/config/sd_config.c:38-51]().
* **Mount Point**: Successfully mounted disks are registered to the virtual filesystem root at `/sd0` [src/sd_card/sd_card.cpp:52]().
* **File Operations**: Wrappers such as `open_file()`, `read_file()`, and `write_file()` provide standard `FF_FILE*` abstractions for logging raw CAN captures or data logs [src/sd_card/sd_card.cpp:78-140]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        SD_MOUNT["piccante::sd::mount()"]
        INIT_DISK["FF_SDDiskInit()"]
        MOUNT_DISK["FF_SDDiskMount()"]
        ADD_FS["FF_FS_Add()"]
        FILE_OPS["open_file() / write_file()"]
    end

    SD_MOUNT --> INIT_DISK
    INIT_DISK --> MOUNT_DISK
    MOUNT_DISK --> ADD_FS
    ADD_FS --> FILE_OPS

    style SD_MOUNT fill:#f9f,stroke:#333,stroke-width:2px
    style FILE_OPS fill:#f9f,stroke:#333,stroke-width:2px
```
*Sources: [src/sd_card/sd_card.cpp:32-143](), [src/config/sd_config.c:35-61]*

---

# Page: Communication Protocols

# Communication Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PiCCANTE.code-workspace](PiCCANTE.code-workspace)
- [src/CommProto/gvret/gvret.cpp](src/CommProto/gvret/gvret.cpp)
- [src/CommProto/gvret/handler.cpp](src/CommProto/gvret/handler.cpp)
- [src/CommProto/gvret/handler.hpp](src/CommProto/gvret/handler.hpp)
- [src/CommProto/gvret/states/build_can_frame.hpp](src/CommProto/gvret/states/build_can_frame.hpp)
- [src/CommProto/gvret/states/echo_can_frame.hpp](src/CommProto/gvret/states/echo_can_frame.hpp)
- [src/CommProto/slcan/slcan.cpp](src/CommProto/slcan/slcan.cpp)
- [src/CommProto/slcan/slcan.hpp](src/CommProto/slcan/slcan.hpp)
- [src/ELM327/at_commands/commands.cpp](src/ELM327/at_commands/commands.cpp)
- [src/ELM327/emulator.cpp](src/ELM327/emulator.cpp)
- [src/ELM327/emulator.hpp](src/ELM327/emulator.hpp)

</details>



PiCCANTE exposes multiple protocol translation layers over its communication interfaces (USB CDC, Telnet, and Bluetooth SPP) to bridge host-side automotive tools—such as SavvyCAN, standard `slcand` utilities, and OBD-II diagnostic scanners—directly to the underlying Controller Area Network (CAN) bus subsystem. This parent page provides a high-level architectural overview of these translation layers and links to their respective child pages for detailed command states and parser mechanics.

## Protocol Translation Architecture

The firmware decouples physical transport streams (handled via USB virtual COM ports, network sockets, or Bluetooth serial port profiles) from protocol logic. Incoming bytes are routed into specific protocol handlers (`piccante::gvret::handler`, `piccante::slcan::handler`, or `piccante::elm327::emulator`), which parse commands or binary frames and interact with the CAN subsystem (`piccante::can`).

```mermaid
graph TD
    subgraph Transports["Transport Streams"]
        USB["USB CDC Stream"]
        TELNET["Telnet Server Socket"]
        BT["Bluetooth SPP Stream"]
    end

    subgraph ProtocolLayers["Protocol Translation Layers"]
        GVRET["GVRET Binary/ASCII Handler\n`piccante::gvret::handler`"]
        SLCAN["SLCAN Command Handler\n`piccante::slcan::handler`"]
        ELM["ELM327 Emulator\n`piccante::elm327::emulator`"]
    end

    subgraph CANSubsystem["CAN Core"]
        CANAPI["CAN Bus Driver\n`piccante::can`"]
    end

    USB --> GVRET
    USB --> SLCAN
    USB --> ELM
    TELNET --> ELM
    BT --> ELM

    GVRET --> CANAPI
    SLCAN --> CANAPI
    ELM --> CANAPI

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: [src/CommProto/gvret/handler.hpp:40-84](), [src/CommProto/slcan/slcan.hpp:70-102](), [src/ELM327/emulator.hpp:42-150]()

---

## 3.1. GVRET Protocol

The GVRET protocol implementation handles both binary-mode streaming and ASCII command exchanges, heavily utilized by tools like SavvyCAN for high-speed logging, bus parameter configuration, and device status queries. The `piccante::gvret::handler` class manages state machine transitions through a robust Finite State Machine (`fsm::StateMachine`) framework that processes incoming bytes and constructs outgoing frame streams with microsecond-level timestamps.

For complete technical details, state machine architectures, and command mappings, see [GVRET Protocol](#3.1).

Sources: [src/CommProto/gvret/handler.hpp:40-84](), [src/CommProto/gvret/handler.cpp:27-63]()

---

## 3.2. SLCAN Interfaces

The SLCAN subsystem (`piccante::slcan::handler`) implements the standard CAN232 / SLCAN ASCII command set used across Linux `slcand` interfaces and various automotive utilities. It parses short single-character commands (such as channel open/close and polling) as well as long multi-character command strings (such as standard `t` and extended `T` CAN frame transmissions, baud rate adjustments, and V2 extended multi-bus routing) [src/CommProto/slcan/slcan.cpp:58-181](). Each instance maps 1-to-1 with a CDC or network stream channel [src/CommProto/slcan/slcan.hpp:70-102]().

For detailed command specifications, per-CDC-channel mappings, and SocketCAN interoperability, see [SLCAN Interfaces](#3.2).

Sources: [src/CommProto/slcan/slcan.hpp:70-102](), [src/CommProto/slcan/slcan.cpp:58-181]()

---

## 3.3. ELM327 Emulator

PiCCANTE includes a fully-featured ELM327 emulator (`piccante::elm327::emulator`) designed to respond to standard AT and ST command sets, translate OBD-II PID requests into ISO-15765-4 (ISO-TP) CAN frames, handle flow control/reassembly, and support monitor modes (`ATMA`) [src/ELM327/emulator.hpp:42-150](), [src/ELM327/emulator.cpp:69-154](). Running as a dedicated FreeRTOS task [src/ELM327/emulator.cpp:40-41](), it can be accessed over USB, network sockets, or Bluetooth SPP.

For detailed information on the emulator task loop, PID parsing, ISO-TP flow control, and AT/ST command reference tables, see [ELM327 Emulator](#3.3).

Sources: [src/ELM327/emulator.hpp:42-150](), [src/ELM327/emulator.cpp:33-154]()

---

# Page: GVRET Protocol

# GVRET Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CommProto/gvret/gvret.cpp](src/CommProto/gvret/gvret.cpp)
- [src/CommProto/gvret/handler.cpp](src/CommProto/gvret/handler.cpp)
- [src/CommProto/gvret/handler.hpp](src/CommProto/gvret/handler.hpp)
- [src/CommProto/gvret/proto.hpp](src/CommProto/gvret/proto.hpp)
- [src/CommProto/gvret/states/build_can_frame.hpp](src/CommProto/gvret/states/build_can_frame.hpp)
- [src/CommProto/gvret/states/echo_can_frame.hpp](src/CommProto/gvret/states/echo_can_frame.hpp)
- [src/CommProto/gvret/states/get_command.hpp](src/CommProto/gvret/states/get_command.hpp)
- [src/CommProto/gvret/states/set_d_out.hpp](src/CommProto/gvret/states/set_d_out.hpp)
- [src/StateMachine/StateMachine.hpp](src/StateMachine/StateMachine.hpp)
- [src/StateMachine/state.hpp](src/StateMachine/state.hpp)
- [src/util/bin.hpp](src/util/bin.hpp)

</details>



## Purpose and Scope

This section covers the GVRET (General Vehicle Reverse Engineering Tool) protocol implementation within PiCCANTE. GVRET serves as the primary binary-mode protocol used to interface with tools like SavvyCAN for real-time CAN bus exploration, data logging, and frame transmission. The protocol layer manages a state machine framework to parse incoming byte streams from host connections, coordinate command handling, and manage bi-directional CAN frame transmission and echoing paths.

For granular details on individual command states (such as bus parameter configuration, device information queries, time synchronization, and CAN-FD settings), see [GVRET Command States Reference](#3.1.1).

Sources: [src/CommProto/gvret/handler.hpp:27-37](), [src/CommProto/gvret/handler.cpp:26-69]()

---

## Handler and State Machine Architecture

The GVRET subsystem centers around the `piccante::gvret::handler` class, which manages protocol state and host communication output streams [src/CommProto/gvret/handler.hpp:40-84](). Incoming bytes from the host are processed sequentially via `handler::process_byte()` [src/CommProto/gvret/handler.cpp:27-32](). If a byte matches `ENABLE_BINARY_MODE` (`0xE7`), binary transmission mode is activated [src/CommProto/gvret/handler.cpp:28-30]().

All subsequent bytes are delegated to an internal finite state machine (`protocol_fsm`) instantiated with `piccante::fsm::StateMachine` [src/CommProto/gvret/handler.hpp:59-83](). The base state `piccante::gvret::state::get_command` evaluates incoming command specifiers (defined in `piccante::gvret::Protocol`) and routes execution to specific functional states [src/CommProto/gvret/states/get_command.hpp:29-93](), [src/CommProto/gvret/proto.hpp:22-48]().

```mermaid
graph TD
    A["IncomingHostByte"] --> B["piccante::gvret::handler::process_byte"]
    B --> C{"CheckEnableBinaryMode"}
    C -- "0xE7" --> D["SetBinaryModeTrue"]
    C -- "Other" --> E["piccante::fsm::StateMachine::tick"]
    E --> F["piccante::gvret::state::get_command"]
    F --> G["TransitionToCommandState"]

    sub:Sources: [src/CommProto/gvret/handler.cpp:27-32](), [src/CommProto/gvret/handler.hpp:59-83](), [src/CommProto/gvret/states/get_command.hpp:29-93]()
```

Sources: [src/CommProto/gvret/handler.hpp:40-84](), [src/CommProto/gvret/handler.cpp:27-32](), [src/CommProto/gvret/states/get_command.hpp:29-93](), [src/CommProto/gvret/proto.hpp:22-48](), [src/StateMachine/StateMachine.hpp:31-118]()

---

## Frame Build and Echo Paths

The protocol manages two primary pathways for CAN frames: frame building (host-to-device injection) and frame transmission/echoing (device-to-host monitoring).

### Host-to-Device (Build Path)
When the host requests sending a CAN frame using the `SEND_CAN_FRAME` command, the `piccante::gvret::state::build_can_frame` state parses the incoming multi-byte sequence (identifier, extended flag, output bus index, data length code, and payload bytes) [src/CommProto/gvret/states/build_can_frame.hpp:28-89](). Once assembled, the frame is transmitted onto the CAN bus via `can::send_can()` [src/CommProto/gvret/states/build_can_frame.hpp:69]().

### Device-to-Host (Echo / RX Path)
Conversely, when frames are received from the physical CAN bus or require echoing, `handler::comm_can_frame()` serializes the frame into a binary buffer [src/CommProto/gvret/handler.cpp:34-63](). The packet structure includes a header byte (`GET_COMMAND`), a sub-command (`SEND_CAN_FRAME`), a 4-byte microsecond timestamp from boot (`to_us_since_boot`), the 4-byte CAN ID, a combined DLC/bus number byte, the payload bytes, and a trailing delimiter [src/CommProto/gvret/handler.cpp:40-61](). This buffer is written directly to the host output stream (`host_out`) [src/CommProto/gvret/handler.cpp:61-62]().

```mermaid
graph TD
    subgraph HostToDevice [Host to Device Build Path]
        H1["HostStream"] --> H2["piccante::gvret::state::build_can_frame"]
        H2 --> H3["can::send_can"]
    end

    subgraph DeviceToHost [Device to Host RX/Echo Path]
        D1["CanBusFrame"] --> D2["piccante::gvret::handler::comm_can_frame"]
        D2 --> D3["SerializeBufferTimestampIDDLCData"]
        D3 --> D4["host_out::write"]
    end

    sub:Sources: [src/CommProto/gvret/handler.cpp:34-63](), [src/CommProto/gvret/states/build_can_frame.hpp:28-89]()
```

Sources: [src/CommProto/gvret/handler.cpp:34-63](), [src/CommProto/gvret/states/build_can_frame.hpp:28-89]()

---

## Command States Reference

For comprehensive documentation on every supported GVRET state—including parameter retrieval, device information formatting, digital/analog inputs, keepalive handlers, and CAN-FD configurations—consult the child page:

*   For details, see [GVRET Command States Reference](#3.1.1)

Sources: [src/CommProto/gvret/handler.hpp:59-83]()

---

# Page: GVRET Command States Reference

# GVRET Command States Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CommProto/gvret/states/get_a_inputs.hpp](src/CommProto/gvret/states/get_a_inputs.hpp)
- [src/CommProto/gvret/states/get_canbus_params_1_2.hpp](src/CommProto/gvret/states/get_canbus_params_1_2.hpp)
- [src/CommProto/gvret/states/get_canbus_params_3_4_5.hpp](src/CommProto/gvret/states/get_canbus_params_3_4_5.hpp)
- [src/CommProto/gvret/states/get_d_inputs.hpp](src/CommProto/gvret/states/get_d_inputs.hpp)
- [src/CommProto/gvret/states/get_dev_info.hpp](src/CommProto/gvret/states/get_dev_info.hpp)
- [src/CommProto/gvret/states/get_fd_settings.hpp](src/CommProto/gvret/states/get_fd_settings.hpp)
- [src/CommProto/gvret/states/get_num_buses.hpp](src/CommProto/gvret/states/get_num_buses.hpp)
- [src/CommProto/gvret/states/idle.hpp](src/CommProto/gvret/states/idle.hpp)
- [src/CommProto/gvret/states/keepalive.hpp](src/CommProto/gvret/states/keepalive.hpp)
- [src/CommProto/gvret/states/send_fd_frame.hpp](src/CommProto/gvret/states/send_fd_frame.hpp)
- [src/CommProto/gvret/states/set_canbus_params_3_4_5.hpp](src/CommProto/gvret/states/set_canbus_params_3_4_5.hpp)
- [src/CommProto/gvret/states/set_sw_mode.hpp](src/CommProto/gvret/states/set_sw_mode.hpp)
- [src/CommProto/gvret/states/set_systype.hpp](src/CommProto/gvret/states/set_systype.hpp)
- [src/CommProto/gvret/states/setup_canbus_1_2.hpp](src/CommProto/gvret/states/setup_canbus_1_2.hpp)
- [src/CommProto/gvret/states/setup_fd.hpp](src/CommProto/gvret/states/setup_fd.hpp)
- [src/CommProto/gvret/states/states.hpp](src/CommProto/gvret/states/states.hpp)
- [src/CommProto/gvret/states/time_sync.hpp](src/CommProto/gvret/states/time_sync.hpp)

</details>



## Purpose and Scope
This page provides comprehensive technical documentation for the GVRET protocol command states implemented within the PiCCANTE firmware. It details the underlying Finite State Machine (FSM) classes, multi-byte parsing logic, hardware interaction points (such as CAN bitrate configurations and bus enable/disable states), device metadata exposure, time synchronization, keepalive procedures, and placeholders for CAN-FD operations.

---

## 1. GVRET State Machine Architecture
The GVRET protocol implementation relies on a state machine framework where individual command bytes transition the parser into specific state classes derived from `fsm::state<uint8_t, Protocol, bool>`. Each state handles either instantaneous response generation (`enter()`) or multi-byte payload accumulation (`tick(uint8_t& byte)`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Idle Protocol Parser"]
        B["CAN Bus 1/2 Setup Handler"]
        C["Device Info Query"]
        D["Time Synchronization"]
    end

    subgraph "Code Entity Space"
        E["piccante::gvret::state::idle"]:::cls
        F["piccante::gvret::state::setup_canbus_1_2"]:::cls
        G["piccante::gvret::state::get_dev_info"]:::cls
        H["piccante::gvret::state::time_sync"]:::cls
    end

    A --> E
    B --> F
    C --> G
    D --> H

    classDef cls font-family:monospace;
```
*Sources: `src/CommProto/gvret/states/setup_canbus_1_2.hpp:31-34` [src/CommProto/gvret/states/setup_canbus_1_2.hpp:31-34](), `src/CommProto/gvret/states/get_dev_info.hpp:28-32` [src/CommProto/gvret/states/get_dev_info.hpp:28-32](), `src/CommProto/gvret/states/time_sync.hpp:28-32` [src/CommProto/gvret/states/time_sync.hpp:28-32]()*

---

## 2. CAN Bus Configuration & Parameter States

### Get CAN Bus Parameters (Buses 1 & 2)
The `get_canbus_params_1_2` state reads current configuration flags and bitrates for CAN buses 0 and 1, serializing them directly to the host output stream.

* **Class:** `piccante::gvret::state::get_canbus_params_1_2`
* **Implementation Flow:**
  1. Computes status flags (`enabled + (listen_only << 4)`) for bus 0 and bus 1 [src/CommProto/gvret/states/get_canbus_params_1_2.hpp:35-37]().
  2. Retrieves current bitrates using `can::get_bitrate(0)` and `can::get_bitrate(1)` [src/CommProto/gvret/states/get_canbus_params_1_2.hpp:39-40]().
  3. Writes packet header, flags, and binary-encoded bitrates to `out::stream`, flushes, and returns to `IDLE` [src/CommProto/gvret/states/get_canbus_params_1_2.hpp:38-45]().

*Sources: `src/CommProto/gvret/states/get_canbus_params_1_2.hpp:29-53` [src/CommProto/gvret/states/get_canbus_params_1_2.hpp:29-53]()*

### Setup CAN Bus Parameters (Buses 1 & 2)
The `setup_canbus_1_2` state processes an 8-byte payload streamed from the host across multiple FSM ticks to configure bus speeds, enablement, and listen-only flags.

* **Class:** `piccante::gvret::state::setup_canbus_1_2`
* **State Steps (`tick` execution):**
  * **Steps 0–3:** Accumulates 32-bit integer for Bus 0 configuration [src/CommProto/gvret/states/setup_canbus_1_2.hpp:41-52](). Extracts speed, checks `baudrate_lockout` settings via `sys::settings::get()`, and applies changes via `can::enable`, `can::disable`, and `can::set_listenonly` [src/CommProto/gvret/states/setup_canbus_1_2.hpp:61-75]().
  * **Steps 4–7:** Accumulates 32-bit integer for Bus 1 configuration, executing identical validation and hardware adjustment logic [src/CommProto/gvret/states/setup_canbus_1_2.hpp:87-129]().

*Sources: `src/CommProto/gvret/states/setup_canbus_1_2.hpp:31-140` [src/CommProto/gvret/states/setup_canbus_1_2.hpp:31-140]()*

### Extended Bus Parameters (Buses 3, 4, 5)
For hardware configurations exceeding two primary buses, auxiliary states handle parameter retrieval and setup:
* `get_canbus_params_3_4_5`: Duplicates parameters from bus 2 across indices 3, 4, and 5 due to hardware limits [src/CommProto/gvret/states/get_canbus_params_3_4_5.hpp:35-41]().
* `set_canbus_params_3_4_5`: Accepts a 12-byte payload, configuring bus 2 while stubbing/ignoring higher indices [src/CommProto/gvret/states/set_canbus_params_3_4_5.hpp:39-113]().

*Sources: `src/CommProto/gvret/states/get_canbus_params_3_4_5.hpp:28-53` [src/CommProto/gvret/states/get_canbus_params_3_4_5.hpp:28-53](), `src/CommProto/gvret/states/set_canbus_params_3_4_5.hpp:31-123` [src/CommProto/gvret/states/set_canbus_params_3_4_5.hpp:31-123]()*

---

## 3. System Information & Control States

### Get Number of Buses
* **Class:** `piccante::gvret::state::get_num_buses`
* **Behavior:** Queries `can::get_num_busses()`, appends the count to the response header, flushes the output stream, and transitions back to `IDLE` [src/CommProto/gvret/states/get_num_buses.hpp:32-37]().

*Sources: `src/CommProto/gvret/states/get_num_buses.hpp:27-44` [src/CommProto/gvret/states/get_num_buses.hpp:27-44]()*

### Device Information
* **Class:** `piccante::gvret::state::get_dev_info`
* **Behavior:** Transmits a hardcoded build number (`0x0001`), system type codes (`0x20`), and mode flags to the host stream upon entry [src/CommProto/gvret/states/get_dev_info.hpp:33-44]().

*Sources: `src/CommProto/gvret/states/get_dev_info.hpp:28-56` [src/CommProto/gvret/states/get_dev_info.hpp:28-56]()*

### Time Synchronization
* **Class:** `piccante::gvret::state::time_sync`
* **Behavior:** Queries the FreeRTOS tick count via `xTaskGetTickCount() * portTICK_PERIOD_MS`, encodes the resulting millisecond timestamp in binary, and sends it to the host [src/CommProto/gvret/states/time_sync.hpp:32-43]().

*Sources: `src/CommProto/gvret/states/time_sync.hpp:28-52` [src/CommProto/gvret/states/time_sync.hpp:28-52]()*

### Keepalive
* **Class:** `piccante::gvret::state::keepalive`
* **Behavior:** Emits the constant keepalive payload bytes (`0xDEAD`, represented as `\xf1\x09\xDE\xAD` with command framing) to maintain session state [src/CommProto/gvret/states/keepalive.hpp:35-39]().

*Sources: `src/CommProto/gvret/states/keepalive.hpp:27-47` [src/CommProto/gvret/states/keepalive.hpp:27-47]()*

---

## 4. Inputs & Specialized States

### Digital Inputs
* **Class:** `piccante::gvret::state::get_d_inputs`
* **Behavior:** Assembles digital input states into a buffer, calculates a checksum via `check_sum()`, outputs the frame, and returns to `IDLE` [src/CommProto/gvret/states/get_d_inputs.hpp:34-49]().

*Sources: `src/CommProto/gvret/states/get_d_inputs.hpp:29-57` [src/CommProto/gvret/states/get_d_inputs.hpp:29-57]()*

### Unsupported / Stubbed States
* `set_systype`: Ignores incoming payload configuration and immediately transitions back to `IDLE` [src/CommProto/gvret/states/set_systype.hpp:25-35]().
* `get_fd_settings` & `send_fd_frame`: Placeholders for future CAN-FD support, currently returning `{IDLE, false}` without side effects [src/CommProto/gvret/states/get_fd_settings.hpp:28-35](), [src/CommProto/gvret/states/send_fd_frame.hpp:25-32]().

*Sources: `src/CommProto/gvret/states/set_systype.hpp:25-35` [src/CommProto/gvret/states/set_systype.hpp:25-35](), `src/CommProto/gvret/states/get_fd_settings.hpp:28-35` [src/CommProto/gvret/states/get_fd_settings.hpp:28-35](), `src/CommProto/gvret/states/send_fd_frame.hpp:25-32` [src/CommProto/gvret/states/send_fd_frame.hpp:25-32]()*

---

## 5. Multi-Byte Tick Data Flow
The sequence below illustrates how incoming bytes stream into multi-step configuration states such as `setup_canbus_1_2`.

```mermaid
sequenceDiagram
    participant Host as "Host Serial/USB"
    participant Parser as "piccante::gvret::gvret"
    participant State as "piccante::gvret::state::setup_canbus_1_2"
    participant CAN as "can::enable / can::set_listenonly"

    Host->>Parser: "Byte Stream (8-byte CAN setup)"
    loop For each byte (steps 0 to 7)
        Parser->>State: tick(byte)
        State->>State: "Accumulate into buff_int"
    end
    Note over State: "Step 3: Apply Bus 0 Config"
    State->>CAN: "can::set_listenonly(0, flag)"
    State->>CAN: "can::enable(0, speed)"
    Note over State: "Step 7: Apply Bus 1 Config"
    State->>CAN: "can::set_listenonly(1, flag)"
    State->>CAN: "can::enable(1, speed)"
    State-->>Parser: "Return {IDLE, true}"
```
*Sources: `src/CommProto/gvret/states/setup_canbus_1_2.hpp:40-134` [src/CommProto/gvret/states/setup_canbus_1_2.hpp:40-134]()*

---

# Page: SLCAN Interfaces

# SLCAN Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CommProto/slcan/slcan.cpp](src/CommProto/slcan/slcan.cpp)
- [src/CommProto/slcan/slcan.hpp](src/CommProto/slcan/slcan.hpp)

</details>



## Purpose and Scope

The SLCAN (Serial Line CAN / LAWICEL protocol) interface module provides a standardized serial-to-CAN translation layer within PiCCANTE. It allows host systems—such as Linux running SocketCAN via `slcand` or tools like SavvyCAN—to interact directly with physical CAN buses over USB CDC virtual serial ports. This page details the command parsing state machine, per-CDC-channel task architecture, bitrate mapping, and frame translation routines implemented in `piccante::slcan`.

Sources: `src/CommProto/slcan/slcan.hpp:18-103` [src/CommProto/slcan/slcan.hpp](), `src/CommProto/slcan/slcan.cpp:48-52` [src/CommProto/slcan/slcan.cpp]()

---

## SLCAN Command Parsing Architecture

The core of the protocol engine resides in the `piccante::slcan::handler` class [src/CommProto/slcan/slcan.hpp:70-102](). Incoming byte streams from the host interface are parsed into either short single-character commands (`SHORT_CMD`) or long ASCII-encoded command strings (`LONG_CMD`). 

Short commands manage channel states (such as opening or closing the port, entering listen-only mode, polling frames, or querying device info). Long commands handle frame transmission (`t`, `T`), baud rate configuration (`s`, `S`), and filter settings.

Title: "SLCAN Command Dispatch Flow"
```mermaid
graph TD
    subgraph Natural_Language_Space ["Protocol Processing Layer"]
        HostInput["Host Serial Stream"] --> CommandRouter["SLCAN Command Router"]
        CommandRouter --> ShortParser["Short Command Parser"]
        CommandRouter --> LongParser["Long Command Parser"]
    end

    subgraph Code_Entity_Space ["Code Implementation"]
        ShortParser --> HandleShort["piccante::slcan::handler::handle_short_cmd"]
        LongParser --> HandleLong["piccante::slcan::handler::handle_long_cmd"]
        
        HandleShort -->|Case 'O'/'L'| CanEnable["piccante::can::enable"]
        HandleShort -->|Case 'C'| CanDisable["piccante::can::disable"]
        
        HandleLong -->|Case 't'/'T'| ParseFrame["piccante::hex::parse"]
        ParseFrame --> CanSend["piccante::can::send_can"]
    end

    Sources: "src/CommProto/slcan/slcan.hpp:32-64" "src/CommProto/slcan/slcan.cpp:58-181"
```

Sources: `src/CommProto/slcan/slcan.hpp:32-64` [src/CommProto/slcan/slcan.hpp](), `src/CommProto/slcan/slcan.cpp:58-181` [src/CommProto/slcan/slcan.cpp]()

---

## Per-CDC-Channel Mapping & Task Lifecycle

Each SLCAN instance operates as an independent FreeRTOS task mapped to a specific virtual USB CDC interface and CAN bus. The `handler::create_task` method spawns the task runner using `xTaskCreate`, executing the internal `task_dispatcher` loop.

Title: "SLCAN Task Dispatcher and Stream Architecture"
```mermaid
graph TD
    subgraph Natural_Language_Space ["Task & Interface Mapping"]
        TaskSpawn["FreeRTOS Task Creation"] --> TaskLoop["CDC Stream Polling Loop"]
        TaskLoop --> StreamOut["Virtual COM / USB CDC Output"]
    end

    subgraph Code_Entity_Space ["Code Implementation"]
        TaskSpawn --> CreateTask["piccante::slcan::handler::create_task"]
        CreateTask --> XTC["xTaskCreate"]
        XTC --> Dispatcher["piccante::slcan::handler::task_dispatcher"]
        Dispatcher --> InternalTask["piccante::slcan::handler::task"]
        
        InternalTask --> StreamRef["out::stream& host_out"]
        StreamRef --> USB_CDC["class/cdc/cdc_device.h"]
    end

    Sources: "src/CommProto/slcan/slcan.hpp:70-102" "src/CommProto/slcan/slcan.cpp:53-57"
```

The handler maintains references to an output stream (`host_out`), an interface identifier (`read_itf`), and a target bus index (`bus`). Received CAN frames are serialized into ASCII SLCAN format via `handler::comm_can_frame` and written directly to the host stream.

Sources: `src/CommProto/slcan/slcan.hpp:70-102` [src/CommProto/slcan/slcan.hpp](), `src/CommProto/slcan/slcan.cpp:53-57` [src/CommProto/slcan/slcan.cpp]()

---

## SocketCAN Interoperability & Bitrate Mapping

To support standard Linux SocketCAN tools via `slcand`, the SLCAN interface translates LAWICEL bitrate index characters into concrete frequency values using the `bus_speeds` lookup map.

| Index | Baud Rate (bps) |
| :---: | :---: |
| `0` | 10,000 |
| `1` | 20,000 |
| `2` | 50,000 |
| `3` | 100,000 |
| `4` | 125,000 |
| `5` | 250,000 |
| `6` | 500,000 |
| `7` | 750,000 |
| `8` | 1,000,000 |

When a standard (`t`) or extended (`T`) frame command is received, hex substrings are parsed using `piccante::hex::parse` and packed into a `piccante::can::frame` structure before being handed off to the lower-level CAN driver via `piccante::can::send_can`.

Sources: `src/CommProto/slcan/slcan.hpp:67-69` [src/CommProto/slcan/slcan.hpp](), `src/CommProto/slcan/slcan.cpp:130-159` [src/CommProto/slcan/slcan.cpp]()

---

# Page: ELM327 Emulator

# ELM327 Emulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PiCCANTE.code-workspace](PiCCANTE.code-workspace)
- [src/ELM327/at_commands/commands.cpp](src/ELM327/at_commands/commands.cpp)
- [src/ELM327/elm.cpp](src/ELM327/elm.cpp)
- [src/ELM327/elm.hpp](src/ELM327/elm.hpp)
- [src/ELM327/emulator.cpp](src/ELM327/emulator.cpp)
- [src/ELM327/emulator.hpp](src/ELM327/emulator.hpp)

</details>



## Purpose and Scope

The ELM327 Emulator subsystem provides a full-featured emulation layer compatible with standard ELM327 AT and ST diagnostic commands. It bridges serial, Bluetooth SPP, or Telnet clients to the underlying Controller Area Network (CAN) buses [src/ELM327/elm.hpp:35-39](). This subsystem handles incoming serial character streams, parses command tokens or hex-encoded OBD-II PID requests, constructs and transmits CAN frames, and processes incoming CAN responses using ISO-TP conventions.

For deep technical details regarding specific AT and ST commands, parameter defaults, and reset behaviors, see [AT & ST Command Reference](#3.3.1).

---

## 1. Emulator Lifecycle & Task Management

The emulator runs as a dedicated FreeRTOS task instantiated via `piccante::elm327::start()` and managed through the `piccante::elm327::emulator` class [src/ELM327/emulator.cpp:33-50](). Depending on configuration settings, it multiplexes input and output across USB CDC streams, Bluetooth SPP tasks, or lwIP-based Telnet servers [src/ELM327/elm.cpp:58-88]().

```mermaid
graph TD
    A["Interface Configuration" --> B["piccante::elm327::start()"]]
    B --> C["piccante::elm327::emulator::start()"]
    C --> D["xTaskCreate(emulator_task)"]
    D --> E["emulator::emulator_task"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```

*Figure 1: Lifecycle initialization mapping user interfaces to the FreeRTOS task scheduler.*

Sources: `src/ELM327/emulator.cpp:33-65` [src/ELM327/emulator.cpp:33-65](), `src/ELM327/elm.cpp:50-103` [src/ELM327/elm.cpp:50-103]()

---

## 2. PID Requests & CAN Frame Processing

When an incoming command consists purely of hexadecimal characters, the emulator interprets it as an OBD-II PID request [src/ELM327/emulator.cpp:79-82](). The function `emulator::handle_pid_request()` parses the service mode and parameter ID, wraps the payload into standard or extended CAN frames using configured headers (`params.obd_header`), and transmits them onto the active CAN bus [src/ELM327/emulator.cpp:102-154]().

Conversely, incoming CAN frames are filtered and processed by `emulator::handle_can_frame()`, which checks against expected ECU response IDs and coordinates timeouts [src/ELM327/emulator.cpp:157-181]().

Sources: `src/ELM327/emulator.cpp:102-181` [src/ELM327/emulator.cpp:102-181]()

---

## 3. ISO-TP Reassembly & Flow Control

To support multi-frame diagnostic responses exceeding standard 8-byte CAN limits, the emulator implements foundational ISO-TP frame type definitions within the `iso_tp` namespace [src/ELM327/emulator.hpp:152-158](). These structure types categorize frames into `FirstFrame`, `ConsecutiveFrame`, and `FlowControl` payloads to coordinate multi-packet OBD-II diagnostics.

```mermaid
graph TD
    A["Raw CAN Frame" --> B["emulator::handle_can_frame()"]]
    B --> C["iso_tp::FirstFrame"]
    B --> D["iso_tp::ConsecutiveFrame"]
    B --> E["iso_tp::FlowControl"]
    C --> F["Reassembly Buffer"]
    D --> F
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```

*Figure 2: ISO-TP frame routing and handling flow.*

Sources: `src/ELM327/emulator.hpp:152-158` [src/ELM327/emulator.hpp:152-158](), `src/ELM327/emulator.cpp:157-181` [src/ELM327/emulator.cpp:157-181]()

---

## 4. Monitor Mode

Monitor mode allows the emulator to act as an unconstrained passive sniffer on the CAN bus. When activated via AT commands (such as `ATMA`), filtering restrictions on ECU response IDs are bypassed, enabling raw observation of all traffic traversing the selected bus [src/ELM327/emulator.cpp:158-172]().

Sources: `src/ELM327/emulator.cpp:158-172` [src/ELM327/emulator.cpp:158-172](), `src/ELM327/at_commands/commands.cpp:95-98` [src/ELM327/at_commands/commands.cpp:95-98]()

---

## 5. Emulator Settings & State

The emulator maintains an internal `elm327::settings` structure containing protocol configuration parameters including OBD headers, response timeouts, line feed options, echo state, whitespace formatting, DLC printing, and adaptive timing flags [src/ELM327/emulator.hpp:96-108](). These parameters can be modified dynamically via AT commands or reset via `emulator::reset()` [src/ELM327/emulator.cpp:183-208]().

Sources: `src/ELM327/emulator.hpp:96-108` [src/ELM327/emulator.hpp:96-108](), `src/ELM327/emulator.cpp:183-208` [src/ELM327/emulator.cpp:183-208]()

---

## 6. AT & ST Command Reference

The emulator parses incoming textual commands by delegating to `piccante::elm327::at` and `piccante::elm327::st` handlers [src/ELM327/emulator.cpp:88-100](). 

For a complete specification of supported AT/ST commands, parameters, default states, and reset handling, refer to the child page:
- [AT & ST Command Reference](#3.3.1)

Sources: `src/ELM327/emulator.cpp:88-100` [src/ELM327/emulator.cpp:88-100](), `src/ELM327/at_commands/commands.cpp:61-223` [src/ELM327/at_commands/commands.cpp:61-223]()

---

# Page: AT & ST Command Reference

# AT & ST Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PiCCANTE.code-workspace](PiCCANTE.code-workspace)
- [src/ELM327/at_commands/commands.cpp](src/ELM327/at_commands/commands.cpp)
- [src/ELM327/at_commands/commands.hpp](src/ELM327/at_commands/commands.hpp)
- [src/ELM327/emulator.cpp](src/ELM327/emulator.cpp)
- [src/ELM327/emulator.hpp](src/ELM327/emulator.hpp)
- [src/ELM327/settings.hpp](src/ELM327/settings.hpp)
- [src/ELM327/st_commands/commands.cpp](src/ELM327/st_commands/commands.cpp)
- [src/ELM327/st_commands/commands.hpp](src/ELM327/st_commands/commands.hpp)

</details>



## Purpose and Scope
This page documents the supported AT (Attention) and ST (ScanTool) diagnostic command sets implemented within the PiCCANTE ELM327 emulator subsystem. It details how command strings are parsed, dispatched, and executed, outlines the configuration parameters and their default values, and explains the runtime reset behavior. 

---

## Command Dispatch & Routing Architecture

When characters or command strings arrive at the ELM327 emulator instance (`piccante::elm327::emulator`), they pass through `emulator::handle()`. If the input consists purely of valid hexadecimal digits, it is processed as an OBD-II PID request; otherwise, it is routed to either the standard AT command handler (`piccante::elm327::at`) or the ST extension handler (`piccante::elm327::st`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Command String Input"]
        A["AT Command String"]
        B["ST Command String"]
        C["Hex PID Request"]
    end

    subgraph CodeEntitySpace ["ELM327 Processing Subsystem"]
        D["piccante::elm327::emulator::handle"] --> E{"is_valid_hex?"}
        E -- "Yes" --> F["piccante::elm327::emulator::handle_pid_request"]
        E -- "No" --> G["piccante::elm327::emulator::handle_command"]
        
        G --> H{"at_h.is_at_command"}
        H -- "Yes" --> I["piccante::elm327::at::handle"]
        H -- "No" --> J{"st_h.is_st_command"}
        J -- "Yes" --> K["piccante::elm327::st::handle"]
        J -- "No" --> L["Error: '?' Output"]
    end

    A --> D
    B --> D
    C --> D

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [src/ELM327/emulator.cpp:69-100](), [src/ELM327/at_commands/commands.cpp:32-124](), [src/ELM327/st_commands/commands.cpp:36-50]()*

---

## Supported AT Commands

The `at` class handles classic ELM327 configuration and diagnostic commands. Parameters are updated in the shared `elm327::settings` structure.

| Command | Description | Parameters / Options | Default State |
| :--- | :--- | :--- | :--- |
| **`ATZ`** | Reset all settings to defaults and identify device | None | N/A |
| **`ATI`** | Print device identification string (`ELM327 v1.4`) | None | N/A |
| **`ATat1`** | Print OBDLink description (`ODBLink MX`) | None | N/A |
| **`ATD`** | Set/Reset DLC (Data Length Code) printing | `1` (on), `0` (off) | `0` (off) |
| **`ATE`** | Echo control | `1` (on), `0` (off) | `1` (on) |
| **`ATMA`** | Monitor All (sniffer mode) | `1` (on), `0` (off) | `0` (off) |
| **`ATM`** | Memory buffer control | `1` (on), `0` (off) | `0` (off) |
| **`ATL`** | Linefeed control | `1` (on), `0` (off) | `0` (off) |
| **`ATSH`** | Set OBD Header | Hexadecimal string (11-bit or 29-bit) | `0x7DF` (11-bit broadcast) |
| **`ATST`** | Set Timeout | Hex value multiplied by 4ms | `250` ms (`0x32`) |
| **`ATS`** | Spaces control | `1` (on), `0` (off) | `1` (on) |
| **`ATH`** | Headers control (print CAN headers) | `1` (on), `0` (off) | `0` (off) |
| **`ATSP`** | Set Protocol | `6` (11/500), `7` (29/500), `8` (11/250), `9` (29/250) | `6` (ISO 15765-4 11/500) |
| **`ATAT`** | Adaptive Timing control | `0` (off), non-zero (on) | `1` (on) |
| **`ATDP`** | Describe Protocol | Optional `N` for numeric ID | N/A |
| **`ATPC`** | Protocol Close / Disconnect | None | N/A |

### Implementation Details of Key AT Handlers
- **`ATSH`**: Parses headers dynamically. If the input size is $\ge 5$ characters or explicitly extended, it sets `params.use_extended_frames = true` [src/ELM327/at_commands/commands.cpp:108-124]().
- **`ATSP`**: Configures the CAN protocol number, mapping standard IDs to `params.obd_header` (`0x7DF` or `0x18DB33F1`) and bitrates [src/ELM327/at_commands/commands.cpp:157-188]().
- **`ATPC`**: Terminates active sessions and optionally stops the ELM327 task to restore CDC interface access back to PiCCANTE / GVRET [src/ELM327/at_commands/commands.cpp:200-215]().

Sources: [src/ELM327/at_commands/commands.cpp:61-223](), [src/ELM327/at_commands/commands.hpp:26-70]()

---

## Supported ST Commands

ScanTool (ST) proprietary extensions are handled by the `piccante::elm327::st` class.

| Command | Description | Implementation Details |
| :--- | :--- | :--- |
| **`STDI`** | Device Identifier string | Responds with `PiCCANTE ELM327 Emulator` |

Sources: [src/ELM327/st_commands/commands.cpp:31-50](), [src/ELM327/st_commands/commands.hpp:26-50]()

---

## Default Parameters & Reset Mechanics

The ELM327 emulator manages configuration state using the `elm327::settings` struct. When an `ATZ` command is received or a timeout reset is triggered, `emulator::reset()` re-initializes these default values.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Command / Trigger"]
        A["ATZ Command Received"]
        B["Timeout / Error Reset"]
    end

    subgraph CodeEntitySpace ["Reset & Settings State Machine"]
        C["piccante::elm327::emulator::reset"] --> D{"settings == true?"}
        C --> E{"timeout == true?"}
        
        D -- "Yes" --> F["Initialize elm327::settings Defaults"]
        E -- "Yes" --> G["Reset Timeout to 500ms / Adaptive Timing"]
        
        F --> H["Reset current_request State Struct"]
        G --> H
    end

    A --> C
    B --> C

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [src/ELM327/emulator.cpp:183-208](), [src/ELM327/settings.hpp:22-36]()`

### Default Settings Structure Values
- `obd_header`: `0x7DF` (`obd2_11bit_broadcast`) [src/ELM327/emulator.cpp:186]()
- `timeout`: `250` or `500` ms [src/ELM327/emulator.cpp:187,200]()
- `line_feed`: `false` [src/ELM327/emulator.cpp:188]()
- `echo`: `true` [src/ELM327/emulator.cpp:189]()
- `white_spaces`: `true` [src/ELM327/emulator.cpp:190]()
- `dlc`: `false` [src/ELM327/emulator.cpp:191]()
- `monitor_mode`: `false` [src/ELM327/emulator.cpp:192]()
- `memory`: `false` [src/ELM327/emulator.cpp:193]()
- `print_headers`: `false` [src/ELM327/emulator.cpp:194]()
- `use_extended_frames`: `false` [src/ELM327/emulator.cpp:195]()
- `adaptive_timing`: `true` [src/ELM327/emulator.cpp:196]()

Sources: [src/ELM327/emulator.cpp:183-208](), [src/ELM327/settings.hpp:22-36]()

---

# Page: System Shell (CLI)

# System Shell (CLI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/SysShell/handler.cpp](src/SysShell/handler.cpp)
- [src/SysShell/handler.hpp](src/SysShell/handler.hpp)

</details>



The System Shell provides an interactive command-line interface (CLI) over USB CDC and network streams (such as Telnet). It allows operators to inspect system status, configure CAN parameters, manage network interfaces, adjust logging levels, and persist configuration changes to non-volatile storage. 

The shell engine is implemented by `piccante::sys::shell::handler`, which processes incoming byte streams character by character, handles line editing, manages command cancellation (`Ctrl+C`), and dispatches commands via a static lookup table.

For detailed command breakdowns, refer to the child pages:
- [CAN & System Commands](#4.1)
- [WiFi & Telnet Commands](#4.2)

---

## Architecture & Byte Processing

The shell operates asynchronously as part of the system task layout, consuming incoming bytes through `piccante::sys::shell::handler::process_byte()`. It supports line editing (backspace/delete), input echo, and an asynchronous cancel flag triggered by `Ctrl+C`.

### Byte Ingestion & Stream Control
```mermaid
graph TD
    A[""USB/Telnet Stream input""] --> B[""piccante::sys::shell::handler::process_byte()""]
    B --> C{""Control or Special Key?""}
    C -->|""Backspace (8, 127)""| D[""Buffer Pop & Echo Back""]
    C -->|""Ctrl+C (3)""| E[""Set cancel_requested = true""]
    C -->|""Newline (\n, \r)""| F[""piccante::sys::shell::handler::handle_cmd()""]
    C -->|""Regular Character""| G[""Push to buffer & Echo""]
```
Sources: [`src/SysShell/handler.cpp:42-76`]()

Incoming bytes are evaluated for control codes before being buffered:
- **Backspace / Delete (`\b`, `127`)**: Removes the last character from the internal buffer and emits an ANSI erase sequence if echo is enabled [src/SysShell/handler.cpp:43-52]().
- **Null bytes (`0`)**: Ignored entirely [src/SysShell/handler.cpp:53-55]().
- **Ctrl+C (`3`)**: Sets `cancel_requested` to `true`, which long-running routines can poll using `check_and_reset_cancel()` [src/SysShell/handler.cpp:57-64, src/SysShell/handler.cpp:78-82]().
- **Newlines (`\n`, `\r`)**: Triggers command evaluation on the accumulated buffer contents via `handle_cmd()` and clears the buffer [src/SysShell/handler.cpp:70-75]().

---

## Command Dispatch & Execution

Once a complete command line is received, `handle_cmd()` tokenizes the string into a command name and its argument payload. The command name is converted to lowercase and looked up in the static dispatch table.

### Command Dispatch Mapping
```mermaid
graph TD
    A[""Command String View""] --> B[""piccante::sys::shell::handler::handle_cmd()""]
    B --> C[""Lowercase Transform & Tokenize""]
    C --> D[""std::map commands lookup""]
    D --> E[""CommandInfo struct dispatch""]
    E --> F[""Member Function Pointer Execution""]
```
Sources: [`src/SysShell/handler.hpp:57-64`](), [`src/SysShell/handler.cpp:85-107`]()

The dispatch mechanism relies on `handler::CommandInfo` structures stored within a `std::map`, mapping command names to descriptions and member function pointers [src/SysShell/handler.hpp:57-64]():
- `commands`: A static map associating string keys (e.g., `"can_enable"`, `"settings"`, `"wifi"`) with execution handlers [src/SysShell/handler.cpp:109-178]().
- **Argument Parsing**: Space-delimited arguments are passed as a `std::string_view` to the target member function pointer [src/SysShell/handler.cpp:89-107]().

---

## Command Groups & Child Pages

The shell commands are organized into distinct functional categories. For complete reference documentation, arguments, and usage examples, see the respective child pages:

- **[CAN & System Commands](#4.1)**: Covers bus configuration (`can_enable`, `can_disable`, `can_bitrate`, `can_status`, `can_bridge`), system settings persistence (`settings`, `save`), operational modes (`led_mode`, `log_level`), diagnostics (`sys_stats`), and power/lifecycle controls (`reset`, `sleep`).
- **[WiFi & Telnet Commands](#4.2)**: Covers wireless management (`wifi`), network daemons (`telnet`), and protocol multiplexing interfaces (`elm`).

Sources: [`src/SysShell/handler.cpp:109-178`]()

---

# Page: CAN & System Commands

# CAN & System Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fs_files/can_settings](fs_files/can_settings)
- [src/CanBus/frame.hpp](src/CanBus/frame.hpp)
- [src/CanBus/mitm_bridge/bridge.cpp](src/CanBus/mitm_bridge/bridge.cpp)
- [src/CanBus/mitm_bridge/bridge.hpp](src/CanBus/mitm_bridge/bridge.hpp)
- [src/CommProto/gvret/gvret.hpp](src/CommProto/gvret/gvret.hpp)
- [src/SysShell/handler.cpp](src/SysShell/handler.cpp)
- [src/SysShell/handler.hpp](src/SysShell/handler.hpp)
- [src/SysShell/handler_can.cpp](src/SysShell/handler_can.cpp)
- [src/stats/stats.cpp](src/stats/stats.cpp)
- [src/stats/stats.hpp](src/stats/stats.hpp)

</details>



## Purpose and Scope

This page documents the system shell (CLI) command set responsible for low-level configuration, hardware diagnostics, CAN bus management, Man-in-the-Middle (MITM) bridging, persistent storage management, system telemetry, and power state transitions. All commands are processed interactively via `piccante::sys::shell::handler`, which parses incoming byte streams from USB-CDC, Telnet, or other terminal interfaces and dispatches them to corresponding subsystem actions [src/SysShell/handler.cpp:42-107]().

Sources: [src/SysShell/handler.cpp:42-107](), [src/SysShell/handler.hpp:31-96]()

---

## Interactive Command Parsing & Dispatch

The system shell reads characters incrementally via `piccante::sys::shell::handler::process_byte()`, supporting line editing, character deletion (`\b`, `127`), cancellation (`Ctrl+C`), and command echoing [src/SysShell/handler.cpp:42-76](). When a newline (`\n` or `\r`) is detected, `handle_cmd()` extracts the root command keyword, converts it to lowercase, and performs a lookup in the static `commands` dispatch table [src/SysShell/handler.cpp:85-107]().

```mermaid
graph TD
    "UserInput" -->|process_byte| "BufferAccumulation"
    "BufferAccumulation" -->|Newline / CR| "handle_cmd"
    "handle_cmd" -->|Lowercase Transform| "CommandMapLookup"
    "CommandMapLookup" -->|Match Found| "CommandInfoFunc"
    "CommandMapLookup" -->|Not Found| "UnknownCommandError"

    subgraph "Code Entities"
        "process_byte"[""piccante::sys::shell::handler::process_byte""]
        "handle_cmd"[""piccante::sys::shell::handler::handle_cmd""]
        "CommandMapLookup"[""handler::commands std::map""]
        "CommandInfoFunc"[""CommandInfo::operator()""]
    end
```

Sources: [src/SysShell/handler.cpp:42-107](), [src/SysShell/handler.hpp:57-64]()

---

## CAN Bus Configuration & Status Commands

The CAN shell extension maps user-facing CLI inputs to underlying driver functions in the `piccante::can` namespace and `can2040` PIO driver [src/SysShell/handler_can.cpp:30-159]().

### Command Reference Table

| Command | Arguments | Description | Code Entity / Implementation |
| :--- | :--- | :--- | :--- |
| `can_enable` | `<bus> <bitrate>` | Activates and configures a CAN bus interface with the specified frequency. | `piccante::sys::shell::handler::cmd_can_enable()` -> `piccante::can::enable()` [src/SysShell/handler_can.cpp:30-63]() |
| `can_disable` | `<bus>` | Shuts down the specified CAN bus interface. | `piccante::sys::shell::handler::cmd_can_disable()` -> `piccante::can::disable()` [src/SysShell/handler_can.cpp:64-80]() |
| `can_bitrate` | `<bus> <bitrate>` | Updates the baud rate of an active CAN interface. | `piccante::sys::shell::handler::cmd_can_bitrate()` -> `piccante::can::set_bitrate()` [src/SysShell/handler_can.cpp:82-112]() |
| `can_status` | *None* | Dumps diagnostics, packet counters, and `can2040_stats` for all buses. | `piccante::sys::shell::handler::cmd_can_status()` -> `can::get_statistics()` [src/SysShell/handler_can.cpp:113-159]() |
| `can_bridge` | `<off \| <bus1> <bus2>>` | Establishes a bidirectional MITM hardware bridge between two CAN channels. | `piccante::sys::shell::handler::cmd_can_bridge()` -> `piccante::can::mitm::bridge::set_bridge()` [src/SysShell/handler.cpp:131-132]() |

### MITM Bridge Implementation & Data Flow

When `can_bridge` links two buses, incoming frames intercepted on one bus are automatically retransmitted onto the paired bus via `piccante::can::mitm::bridge::handle()` [src/CanBus/mitm_bridge/bridge.cpp:44-63](). Access to bridge pairs is thread-safe using a FreeRTOS mutex [src/CanBus/mitm_bridge/bridge.cpp:30-42]().

```mermaid
graph TD
    "CanIsr" -->|Frame Received| "BridgeHandle"
    "BridgeHandle" -->|Take Mutex| "BridgeMtx"
    "BridgeMtx" -->|Check Pair Match| "MatchCheck"
    "MatchCheck" -->|Bus A matches| "SendBusB"[""piccante::can::send_can(bridged.second)""]
    "MatchCheck" -->|Bus B matches| "SendBusA"[""piccante::can::send_can(bridged.first)""]

    subgraph "Code Entities"
        "CanIsr"[""can2040 RX Interrupt""]
        "BridgeHandle"[""piccante::can::mitm::bridge::handle""]
        "BridgeMtx"[""bridge_mtx (SemaphoreHandle_t)""]
    end
```

Sources: [src/SysShell/handler_can.cpp:30-159](), [src/CanBus/mitm_bridge/bridge.cpp:18-63]()

---

## Settings & Persistent Storage Commands

Settings commands interface with the LittleFS-backed flash persistence system to inspect or commit runtime parameters.

*   `settings`: Invokes `handler::cmd_settings_show()` to print the active system configuration struct (`settings::system_settings`) to the host output stream [src/SysShell/handler.cpp:133]() [src/SysShell/handler.hpp:75]().
*   `save`: Invokes `handler::cmd_settings_store()` to serialize and write the current runtime configuration state to non-volatile flash storage [src/SysShell/handler.cpp:134]() [src/SysShell/handler.hpp:76]().

Sources: [src/SysShell/handler.cpp:133-134](), [src/SysShell/handler.hpp:75-76]()

---

## Telemetry, Logging & LED Control Commands

System diagnostics and visualization parameters can be adjusted dynamically at runtime.

*   `led_mode <0-3>`: Sets physical status LED behavior (0 = Off, 1 = Power/Heartbeat, 2 = CAN Activity, etc.) via `handler::cmd_led_mode()` [src/SysShell/handler.cpp:135-137]().
*   `log_level <0-3>`: Configures global logging verbosity (0 = DEBUG, 1 = INFO, 2 = WARNING, 3 = ERROR) through `handler::cmd_log_level()` [src/SysShell/handler.cpp:138-140]().
*   `sys_stats [cpu|heap|fs|tasks|uptime|adc|wifi]`: Collects and formats real-time metrics using the stats aggregation subsystem [src/SysShell/handler.cpp:141-148]() [src/stats/stats.hpp:88-104]().

### Stats Collection Functions

| Metric Scope | Underlying Functions | Description |
| :--- | :--- | :--- |
| Memory | `piccante::sys::stats::get_memory_stats()` | Free heap, minimum ever free heap, and total allocated heap pool [src/stats/stats.hpp:89]() |
| Uptime | `piccante::sys::stats::get_uptime()` | System tick count translated into days, hours, minutes, and seconds [src/stats/stats.hpp:90]() |
| Filesystem | `piccante::sys::stats::get_filesystem_stats()` | LittleFS block counts, total size, used space, and usage percentage [src/stats/stats.hpp:100]() |
| Tasks / CPU | `piccante::sys::stats::get_task_stats()` | FreeRTOS task states, stack high water marks, core affinity, and core CPU usage percentages [src/stats/stats.hpp:104]() |
| ADC | `piccante::sys::stats::get_adc_stats()` | Raw and processed analog measurements (e.g., input voltage) [src/stats/stats.hpp:102]() |

Sources: [src/SysShell/handler.cpp:135-148](), [src/stats/stats.hpp:88-104]()

---

## Power & Lifecycle Commands

Management of system reset and deep sleep states allows for remote or automated power cycling.

*   `reset`: Executes `handler::cmd_reset()`, triggering a hardware watchdog reboot via Pico SDK APIs (`watchdog_reboot`) [src/SysShell/handler.cpp:162-163]().
*   `sleep`: Executes `handler::cmd_sleep()`, putting the device into a low-power dormant or sleep state managed by `piccante::power::sleep` [src/SysShell/handler.cpp:164-165]() [src/SysShell/handler.cpp:33]().

Sources: [src/SysShell/handler.cpp:162-165]()

---

# Page: WiFi & Telnet Commands

# WiFi & Telnet Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/SysShell/handler.cpp](src/SysShell/handler.cpp)
- [src/SysShell/handler.hpp](src/SysShell/handler.hpp)
- [src/SysShell/handler_wifi.cpp](src/SysShell/handler_wifi.cpp)
- [src/wifi/wifi.hpp](src/wifi/wifi.hpp)

</details>



This page documents section 4.2 of the PiCCANTE codebase: **WiFi & Telnet Commands**. It details the interactive system shell (CLI) commands governing wireless networking (Wi-Fi station and Access Point modes) and remote management via the Telnet interface, and how these shell commands interact with the underlying network stack (`cyw43` and `lwIP`).

---

## Purpose and Scope

The system shell (`piccante::sys::shell::handler`) processes incoming command strings from various host interfaces (USB CDC, UART, or Telnet connections). When compiled with Wi-Fi support (`WIFI_ENABLED`), the shell exposes specific commands to configure, query, and disable wireless states, manage Telnet remote terminal sessions, and control ELM327 emulation over network layers. 

This page covers:
- The command dispatcher structure handling `wifi` and `telnet` commands.
- Implementation details of `wifi info`, `wifi connect`, `wifi ap`, and `wifi disable`.
- Implementation details of `telnet` configuration commands (`telnet enable`, `telnet disable`, and setting port numbers).
- Interaction points between shell execution contexts, FreeRTOS tasks, and the network subsystem (`piccante::wifi`).

---

## Architecture & Command Flow

Commands are received byte-by-byte via `handler::process_byte()` [src/SysShell/handler.cpp:42-76] and evaluated upon encountering a newline. Parsed tokens map to member functions within `piccante::sys::shell::handler` via a static command map [src/SysShell/handler.cpp:109-178].

The following sequence diagram illustrates how a user command (such as `wifi connect`) flows from the shell processor through to the wireless subsystem and network stack.

```mermaid
sequenceDiagram
    participant User as "User/Host"
    participant Shell as "piccante::sys::shell::handler"
    participant WifiMod as "piccante::wifi"
    participant Cyw43 as "cyw43 / lwIP Stack"

    User->>Shell: "wifi connect <ssid> <password>"
    Shell->>Shell: handle_cmd() -> cmd_wifi()
    Note over Shell,WifiMod: Parses SSID and Password arguments
    Shell->>WifiMod: connect_to_network(ssid, password, timeout, task)
    WifiMod->>Cyw43: Initialize connection sequence
    
    loop Connection Loop
        Shell->>WifiMod: get_connection_status()
        WifiMod-->>Shell: status {state, ssid, error_code}
        Shell->>User: Output dots (...) / check cancel
    end

    Cyw43-->>WifiMod: Connection established / failed
    WifiMod-->>Shell: Return result code
    Shell->>User: "\nConnected to WiFi network: <ssid>"
```
*Sources: [src/SysShell/handler.cpp:42-107](), [src/SysShell/handler_wifi.cpp:33-119](), [src/wifi/wifi.hpp:53-62]()*

---

## Command Reference

When `WIFI_ENABLED` is defined at compile time, the command parser registers specific sub-commands [src/SysShell/handler.cpp:151-161].

| Command | Arguments | Description |
| :--- | :--- | :--- |
| `wifi` | `info` | Displays current mode (Client/AP), SSID, channel, RSSI, IP address, and MAC address. |
| `wifi` | `connect <ssid> <password>` | Connects to an existing Wi-Fi network as a client station with a 30-second timeout. |
| `wifi` | `ap <ssid> <password> [channel]` | Starts an Access Point with the specified SSID, password, and optional channel (1–13). |
| `wifi` | `disable` | Stops the Wi-Fi interface and deactivates wireless services. |
| `telnet` | `enable \| disable \| <port>` | Enables or disables the Telnet server or reconfigures its listening port. |

### Code Mapping & Class Relationships

```mermaid
classDiagram
    class handler {
        -gvret::handler& gvret
        -out::stream& host_out
        -const settings::system_settings& cfg
        +process_byte(char byte)
        +handle_cmd(const std::string_view& cmd)
        -cmd_wifi(const std::string_view& arg)
        -cmd_telnet(const std::string_view& arg)
    }

    class wifi {
        +task() TaskHandle_t
        +connect_to_network(ssid, password, timeout_ms, task_handle) int
        +start_ap(ssid, password, channel) bool
        +is_connected() bool
        +wifi_stats() optional~WifiStats~
        +stop() void
        +get_connection_status() ConnectionStatus
        +cancel_connection() bool
    }

    class telnet {
        ;; Telnet server interaction
    }

    handler --> wifi : "Invokes wifi::* APIs"
    handler --> telnet : "Configures port/state"
```
*Sources: [src/SysShell/handler.hpp:31-95](), [src/SysShell/handler_wifi.cpp:33-224](), [src/wifi/wifi.hpp:28-64]()*

---

## Implementation Details

### Wi-Fi Command Handler (`cmd_wifi`)

The `cmd_wifi` function [src/SysShell/handler_wifi.cpp:33-184] parses sub-commands from the argument string:

1. **`info`**: Retrieves the current operating mode (`wifi::Mode`) via system settings and queries runtime statistics through `wifi::wifi_stats()` [src/SysShell/handler_wifi.cpp:36-57]. If active, it streams SSID, channel, RSSI, IP address, and MAC address to `host_out`.
2. **`connect`**: Extracts the SSID and password. It initiates a non-blocking asynchronous connection request via `wifi::connect_to_network()` passing the current FreeRTOS task handle [src/SysShell/handler_wifi.cpp:58-82]. The shell enters a polling loop every 10ms checking `wifi::get_connection_status()` [src/SysShell/handler_wifi.cpp:90-108]. It supports user cancellation via `check_and_reset_cancel()` (Ctrl+C), which invokes `wifi::cancel_connection()` [src/SysShell/handler_wifi.cpp:91-97].
3. **`ap`**: Parses AP parameters including SSID, password, and an optional Wi-Fi channel (validated between 1 and 13) [src/SysShell/handler_wifi.cpp:121-175]. It invokes `wifi::start_ap()` to spin up the built-in DHCP server and Access Point interface.
4. **`disable`**: Calls `wifi::stop()` to tear down the wireless interface [src/SysShell/handler_wifi.cpp:176-179].

### Telnet Command Handler (`cmd_telnet`)

The `cmd_telnet` function manages the embedded Telnet server settings:
- Accepts `enable` or `disable` keywords to toggle network terminal access.
- Accepts numeric port inputs to rebind the listening TCP port used by the non-blocking lwIP Telnet server.

---

## Sources

- [src/SysShell/handler.cpp]()
- [src/SysShell/handler.hpp]()
- [src/SysShell/handler_wifi.cpp]()
- [src/wifi/wifi.hpp]()

---

# Page: Connectivity (WiFi & Bluetooth)

# Connectivity (WiFi & Bluetooth)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/btstack_config.h](src/config/btstack_config.h)
- [src/config/lwipopts.h](src/config/lwipopts.h)
- [src/wifi/bt_spp/bt_spp.cpp](src/wifi/bt_spp/bt_spp.cpp)
- [src/wifi/bt_spp/bt_spp.hpp](src/wifi/bt_spp/bt_spp.hpp)
- [src/wifi/wifi.cpp](src/wifi/wifi.cpp)

</details>



## Purpose and Scope

This page provides a high-level overview of the wireless communication stack implemented on the Raspberry Pi Pico W within the PiCCANTE codebase. The firmware leverages the onboard Infineon CYW43439 wireless chip to provide both Wi-Fi connectivity (via `cyw43` and `lwIP` networking stack) and Classic Bluetooth (via `BTstack` supporting Serial Port Profile). 

The wireless stack exposes services such as an embedded HTTP web server, a network Telnet shell, and a Bluetooth SPP interface for wireless ELM327 command emulation and telemetry streaming. 

```mermaid
graph TD
    subgraph "Wireless Stack"
        A["cyw43_arch_init()"] --> B["piccante::wifi::wifi_task()"]
        B --> C["lwIP Network Stack"]
        B --> D["BTstack Bluetooth Stack"]
        C --> E["HTTP Server /api/"]
        C --> F["Telnet Server"]
        D --> G["piccante::bluetooth::bt_task()"]
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [src/wifi/wifi.cpp:65-115](), [src/config/lwipopts.h:10-25](), [src/wifi/bt_spp/bt_spp.hpp:26-31]()*

---

## Architecture Overview

The wireless subsystems run concurrently inside dedicated FreeRTOS tasks initialized during startup. Wi-Fi management and network services operate over `lwIP`, while Bluetooth Classic runs through `BTstack` configured via `btstack_config.h`.

```mermaid
graph TB
    subgraph "Code Entity Space"
        W["src/wifi/wifi.cpp"] -->|Initializes| C["cyw43_arch"]
        W -->|Configures| L["src/config/lwipopts.h"]
        B["src/wifi/bt_spp/bt_spp.cpp"] -->|Configures| BC["src/config/btstack_config.h"]
        B -->|Registers SPP Service| SPP["spp_create_sdp_record()"]
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [src/wifi/wifi.cpp:65-114](), [src/config/lwipopts.h:1-111](), [src/config/btstack_config.h:1-94](), [src/wifi/bt_spp/bt_spp.cpp:170-203]()*

---

## 5.1. WiFi Station/AP & DHCP

Wi-Fi operations are managed centrally in `src/wifi/wifi.cpp`, which supports dual operational modes: `Mode::CLIENT` (Station mode connecting to an existing access point) and `Mode::ACCESS_POINT` (AP mode hosting its own network). Network parameters and TCP/IP options are defined globally via `lwipopts.h`. When running in Access Point mode, a built-in lightweight DHCP server (`dhcpserver.h`) handles IP address assignment for connected clients.

For details, see [WiFi Station/AP & DHCP](#5.1).

*Sources: [src/wifi/wifi.cpp:45-114](), [src/config/lwipopts.h:1-111]() *

---

## 5.2. Telnet Server

The Telnet server provides a remote interactive command shell over TCP connections. Built on top of `lwIP` raw or socket APIs, it manages client sessions asynchronously, handles Telnet option negotiation (IAC), and multiplexes output streams to pipe system logs, shell responses, and diagnostic data directly to connected network clients.

For details, see [Telnet Server](#5.2).

*Sources: [src/wifi/wifi.cpp:147-151]()*

---

## 5.3. Bluetooth SPP

Classic Bluetooth connectivity is implemented using `BTstack` inside `src/wifi/bt_spp/bt_spp.cpp`. It registers an RFCOMM service and an SDP record identifying the device as "PiCCANTE ELM327" (`src/wifi/bt_spp/bt_spp.cpp:170-203`). A dedicated FreeRTOS task handles packet event callbacks, transmission buffering via `out::base_sink` (`src/wifi/bt_spp/bt_spp.cpp:205-224`), and flow control to prevent shared bus overruns on the CYW43 interface (`src/config/btstack_config.h:56-68`).

For details, see [Bluetooth SPP](#5.3).

*Sources: [src/wifi/bt_spp/bt_spp.cpp:1-233](), [src/config/btstack_config.h:31-75]() *

---

# Page: WiFi Station/AP & DHCP

# WiFi Station/AP & DHCP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/SysShell/handler_wifi.cpp](src/SysShell/handler_wifi.cpp)
- [src/config/lwipopts.h](src/config/lwipopts.h)
- [src/wifi/dhcpd/LICENSE](src/wifi/dhcpd/LICENSE)
- [src/wifi/dhcpd/dhcpserver.c](src/wifi/dhcpd/dhcpserver.c)
- [src/wifi/dhcpd/dhcpserver.h](src/wifi/dhcpd/dhcpserver.h)
- [src/wifi/wifi.cpp](src/wifi/wifi.cpp)
- [src/wifi/wifi.hpp](src/wifi/wifi.hpp)

</details>



## Purpose and Scope
This document details the wireless connectivity subsystem on the Raspberry Pi Pico W within PiCCANTE. It covers the wireless management core (`src/wifi/wifi.cpp` and `src/wifi/wifi.hpp`), the underlying lwIP network stack configuration (`src/config/lwipopts.h`), the embedded DHCP server utilized in Access Point mode (`src/wifi/dhcpd/dhcpserver.c`), and the interactive system shell commands for network provisioning (`src/SysShell/handler_wifi.cpp`).

---

## Wireless Stack & lwIP Configuration

PiCCANTE configures lwIP with operating system support enabled (`NO_SYS = 0`) to integrate natively with FreeRTOS tasks and synchronization primitives. The configuration defines buffer pools, socket layers, and DHCP parameters required for network communication over the CYW43439 wireless chip.

Key configuration parameters in `src/config/lwipopts.h`:
- `NO_SYS` is set to `0` to run lwIP within a multi-threaded FreeRTOS environment [src/config/lwipopts.h:9-11]().
- `LWIP_SOCKET` is enabled (`1`) to provide standard socket APIs [src/config/lwipopts.h:13-15]().
- `LWIP_DHCP` is enabled (`1`) to allow automatic IP assignment when running in Client/Station mode [src/config/lwipopts.h:50]().
- `TCPIP_THREAD_STACKSIZE` is configured to `2048` bytes to support network services such as mDNS and HTTP [src/config/lwipopts.h:96]().
- `MEM_SIZE` is allocated to `16384` bytes for heap management within the stack [src/config/lwipopts.h:26-28]().

```
Sources: src/config/lwipopts.h
```

---

## WiFi Manager Implementation (`wifi.cpp` & `wifi.hpp`)

The WiFi manager operates as a dedicated background FreeRTOS task initialized via `piccante::wifi::task()` [src/wifi/wifi.hpp:52](). It abstracts the underlying `cyw43` driver architecture, supporting two operational modes defined by `piccante::wifi::Mode`: `CLIENT` (Station) and `ACCESS_POINT` [src/wifi/wifi.hpp:30-34]().

### Core Data Structures and Functions
- **`piccante::wifi::Mode`**: Enumerates network modes (`NONE`, `CLIENT`, `ACCESS_POINT`) [src/wifi/wifi.hpp:30-34]().
- **`piccante::wifi::WifiStats`**: Struct returning operational telemetry including RSSI, channel, SSID, IP, and MAC addresses [src/wifi/wifi.hpp:36-44]().
- **`wifi_task(void*)`**: Background task function that initializes `cyw43_arch_init()` [src/wifi/wifi.cpp:65-72](), checks system settings, and manages connection states (`ConnectionState::IDLE`, `ConnectionState::CONNECTING`, `ConnectionState::CONNECTED`, `ConnectionState::FAILED`) [src/wifi/wifi.cpp:49]().
- **`connect_to_network()`**: Asynchronously triggers connection attempts via `cyw43_arch_wifi_connect_async()` [src/wifi/wifi.cpp:96-101]().
- **`start_ap()`**: Provisions the device as an access point with a configurable SSID, password, and Wi-Fi channel [src/wifi/wifi.hpp:55-56]().

Title: WiFi Task State Machine & Mode Dispatch
```mermaid
graph TD
    A["wifi_task()"] --> B["cyw43_arch_init()"]
    B --> C["sys::settings::get_wifi_mode()"]
    C -->|"CLIENT"| D["cyw43_arch_enable_sta_mode()"]
    D --> E["cyw43_arch_wifi_connect_async()"]
    C -->|"ACCESS_POINT"| F["start_ap()"]
    E --> G["ConnectionState::CONNECTING"]
    G --> H{LinkStatus}
    H -->|"CYW43_LINK_UP"| I["ConnectionState::CONNECTED"]
    H -->|"Failed/Negative"| J["ConnectionState::FAILED"]
    I --> K["telnet::reconfigure() & httpd::start()"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
```

```
Sources: src/wifi/wifi.cpp, src/wifi/wifi.hpp
```

---

## Built-in DHCP Server for Access Point Mode

When PiCCANTE runs in `ACCESS_POINT` mode, it does not rely on an external router for IP provisioning. Instead, it embeds a lightweight DHCP server ported from MicroPython (`src/wifi/dhcpd/dhcpserver.c`) [src/wifi/dhcpd/dhcpserver.c:2-6].

### Server Architecture
- **`dhcp_server_t`**: Manages the server state, bound network interface configuration (`ip`, `nm`), active client leases (`lease` array of size `DHCPS_MAX_IP`), and the raw UDP protocol control block (`udp_pcb`) [src/wifi/dhcpd/dhcpserver.h:39-44]().
- **`dhcp_server_init()` / `dhcp_server_deinit()`**: Binds and unbinds the DHCP server to port `67` (`PORT_DHCP_SERVER`) using lwIP UDP APIs [src/wifi/dhcpd/dhcpserver.h:46-47]().
- **`dhcp_server_process()`**: Callback invoked upon receiving UDP packets on port 67. It inspects DHCP message types (`DHCPDISCOVER`, `DHCPREQUEST`) [src/wifi/dhcpd/dhcpserver.c:39-46](), allocates IP leases from the pool starting at `DHCPS_BASE_IP` [src/wifi/dhcpd/dhcpserver.h:31](), and returns `DHCPOFFER` or `DHCPACK` payloads using `dhcp_socket_sendto()` [src/wifi/dhcpd/dhcpserver.c:117-147]().

Title: DHCP Server Packet Processing Flow
```mermaid
graph TD
    A["lwIP UDP Callback"] --> B["dhcp_server_process()"]
    B --> C["pbuf_copy_partial() -> dhcp_msg_t"]
    C --> D["opt_find(DHCP_OPT_MSG_TYPE)"]
    D --> E{Message Type}
    E -->|"DHCPDISCOVER"| F["Allocate/Find Lease in dhcp_server_t"]
    F --> G["Send DHCPOFFER via dhcp_socket_sendto()"]
    E -->|"DHCPREQUEST"| H["Confirm IP Lease & Bind MAC"]
    H --> I["Send DHCPACK via dhcp_socket_sendto()"]

    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```

```
Sources: src/wifi/dhcpd/dhcpserver.c, src/wifi/dhcpd/dhcpserver.h
```

---

## CLI & Shell Integration

The system shell provides interactive command-line interfaces to query and manipulate the wireless subsystem via `handler::cmd_wifi` [src/SysShell/handler_wifi.cpp:33]().

Supported subcommands:
- `wifi info`: Retrieves statistics via `wifi::wifi_stats()` and displays SSID, channel, RSSI, IP address, and MAC address [src/SysShell/handler_wifi.cpp:36-57]().
- `wifi connect <ssid> <password>`: Initiates a client connection task and blocks/polls until connection status resolves [src/SysShell/handler_wifi.cpp:58-120]().
- `wifi ap <ssid> <password> [channel]`: Configures and starts the local Access Point mode with optional Wi-Fi channel selection (1-13) [src/SysShell/handler_wifi.cpp:121-175]().
- `wifi disable`: Stops wireless subsystems via `wifi::stop()` [src/SysShell/handler_wifi.cpp:176-179]().

```
Sources: src/SysShell/handler_wifi.cpp
```

---

# Page: Telnet Server

# Telnet Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wifi/telnet/telnet.cpp](src/wifi/telnet/telnet.cpp)
- [src/wifi/telnet/telnet.hpp](src/wifi/telnet/telnet.hpp)
- [src/wifi/telnet/telnet_server.cpp](src/wifi/telnet/telnet_server.cpp)
- [src/wifi/telnet/telnet_server.hpp](src/wifi/telnet/telnet_server.hpp)

</details>



## Purpose and Scope
The Telnet Server module provides a robust, non-blocking network interface utilizing lwIP on the Pico W platform. It enables multiple concurrent client connections, handles Telnet option negotiation (IAC - Interpret As Command), multiplexes system output streams via `out::sink_mux`, and funnels received client bytes into a FreeRTOS input queue (`rx_byte_queue`) for downstream protocol and shell processing.

Sources: `src/wifi/telnet/telnet_server.hpp` [1-112](), `src/wifi/telnet/telnet_server.cpp` [1-236]()

---

## Module Initialization and Lifecycle
The subsystem is wrapped by module-level functions in `piccante::wifi::telnet` that integrate with system settings (`sys::settings`). 

* `initialize()` checks if telnet is enabled, allocates a `piccante::wifi::telnet::server` instance, registers its sink multiplexer, and starts the server task [src/wifi/telnet/telnet.cpp:30-49]().
* `stop()` halts and destroys the server instance [src/wifi/telnet/telnet.cpp:51-57]().
* `reconfigure()` safely restarts or adjusts the port based on runtime configuration changes [src/wifi/telnet/telnet.cpp:59-76]().

Sources: `src/wifi/telnet/telnet.cpp` [1-108](), `src/wifi/telnet/telnet.hpp` [1-36]()

---

## Server Architecture and Task Layout

The `piccante::wifi::telnet::server` class manages a primary background task (`server_task`) that blocks on `lwip_select()` waiting for incoming connections. When a client connects, it spawns a dedicated worker task (`client_handler_task`) to read from and write to the client socket.

Title: Telnet Server Initialization and Task Creation Flow

```mermaid
graph TD
    A["piccante::wifi::telnet::initialize"] --> B["piccante::wifi::telnet::server::server"]
    B --> C["piccante::wifi::telnet::server::start"]
    C --> D["xTaskCreate(server_task)"]
    D --> E["server::server_task"]
    E --> F["server::create_socket"]
    F --> G["server::accept_connections"]
    G --> H["lwip_select"]
    H -->|ClientConnected| I["xTaskCreate(client_handler_task)"]
    I --> J["piccante::wifi::telnet::sink"]
```
Sources: `src/wifi/telnet/telnet_server.cpp` [48-236](), `src/wifi/telnet/telnet_server.hpp` [50-96]()

---

## Non-Blocking lwIP Socket & Multiplexing

The server socket is created using standard lwIP BSD sockets APIs (`lwip_socket`), configured with `TCP_NODELAY` to minimize latency, and set to non-blocking mode (`FIONBIO`) via `lwip_ioctl` [src/wifi/telnet/telnet_server.cpp:144-165](). 

`accept_connections()` uses `lwip_select()` with a 500ms timeout to poll `server_socket` without locking the FreeRTOS execution thread [src/wifi/telnet/telnet_server.cpp:211-235]().

Sources: `src/wifi/telnet/telnet_server.cpp` [144-235]()

---

## IAC Negotiation & Client Handling

Clients connecting to the server undergo Telnet command negotiation. The server sends `WILL ECHO` and `WILL SGA` (Suppress Go Ahead) directives to establish line-mode or character-mode expectations. 

Incoming byte streams in `client_handler_task` inspect for the `IAC` (255) control character. Command sequences (e.g., `IAC WILL`, `IAC DO`) are intercepted and processed by `process_telnet_command()`, preventing raw protocol control bytes from leaking into the application's RX queue.

Title: Telnet Client Data Flow and IAC Negotiation

```mermaid
graph TD
    A["client_handler_task"] --> B["lwip_read"]
    B --> C{"Contains IAC (255)?"}
    C -->|Yes| D["process_telnet_command"]
    D --> E["Negotiate Options (WILL/DO/ECHO/SGA)"]
    C -->|No| F["Push to rx_byte_queue"]
    F --> G["Shell / Protocol Handlers"]
```
Sources: `src/wifi/telnet/telnet_server.cpp` [39-47](), `src/wifi/telnet/telnet_server.hpp` [80-81]()

---

## Sink Multiplexing & RX Queue

Output logging and shell responses are abstracted using the sink architecture. 
* The `piccante::wifi::telnet::sink` class inherits from `out::base_sink` and wraps an active client socket, buffering and writing text streams thread-safely with an internal `write_mutex` [src/wifi/telnet/telnet_server.hpp:98-110]().
* `out::sink_mux` aggregates multiple client sinks so that broadcasts (such as logging or multi-client outputs) reach all connected telnet sessions simultaneously [src/wifi/telnet/telnet.cpp:28](), [src/wifi/telnet/telnet_server.hpp:95]().
* Received valid payload bytes are posted to `rx_byte_queue` (sized to `RX_QUEUE_LENGTH` = 1024 bytes) [src/wifi/telnet/telnet_server.hpp:52](), making client input available to the system shell or GVRET protocol parsers.

Sources: `src/wifi/telnet/telnet_server.hpp` [34-35], [98-110](), `src/wifi/telnet/telnet_server.cpp` [51-53]()

---

# Page: Bluetooth SPP

# Bluetooth SPP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/btstack_config.h](src/config/btstack_config.h)
- [src/wifi/bt_spp/bt_spp.cpp](src/wifi/bt_spp/bt_spp.cpp)
- [src/wifi/bt_spp/bt_spp.hpp](src/wifi/bt_spp/bt_spp.hpp)

</details>



## Purpose & Scope
This page details the Bluetooth Classic Serial Port Profile (SPP) implementation for PiCCANTE, designed to interface ELM327-compatible scan tools and apps over Bluetooth on the Raspberry Pi Pico W using BTstack. It covers resource initialization, FreeRTOS queue and mutex management, the custom `spp_sink` stream adapter, and underlying BTstack configuration constraints required to maintain stability alongside the shared CYW43 wireless interface.

---

## 1. Initialization and Task Lifecycle

The Bluetooth SPP subsystem is initialized within the `piccante::bluetooth` namespace [src/wifi/bt_spp/bt_spp.hpp:25](). Resource allocation and stack bring-up are split into FreeRTOS primitives initialization and BTstack protocol stack configuration.

- **`init_resources()`**: Allocates `tx_buffer_mutex`, `state_mutex`, `rx_queue` (sized to `SPP_RX_QUEUE_SIZE` = 256 bytes), and `bt_request_queue` (sized to `BT_REQUEST_QUEUE_SIZE` = 10 requests) [src/wifi/bt_spp/bt_spp.cpp:37-40, 129-168]().
- **`init()`**: Initializes L2CAP and RFCOMM layers, registers an RFCOMM service on `RFCOMM_SERVER_CHANNEL` (channel 1), creates and registers an SDP record for `"PiCCANTE SPP"`, hooks the HCI event handler, configures GAP security mode 2 (non-SSP, auto-accept disabled), sets the local device name to `"PiCCANTE ELM327"`, and powers on the HCI controller [src/wifi/bt_spp/bt_spp.cpp:36, 170-203]().

```mermaid
graph TD
    A["Main Application"] -->|Calls| B["init_resources()"]
    B -->|Creates| C["tx_buffer_mutex"]
    B -->|Creates| D["state_mutex"]
    B -->|Creates| E["rx_queue"]
    B -->|Creates| F["bt_request_queue"]
    A -->|Calls| G["piccante::bluetooth::init()"]
    G -->|Initializes| H["l2cap_init()"]
    G -->|Initializes| I["rfcomm_init()"]
    G -->|Registers Service| J["rfcomm_register_service()"]
    G -->|Registers SDP| K["spp_create_sdp_record()"]
    G -->|Powers HCI| L["hci_power_control(HCI_POWER_ON)"]
    
    style A stroke:#000,stroke-width:2px
    style G stroke:#000,stroke-width:2px
```
*Sources: `src/wifi/bt_spp/bt_spp.cpp:107-203`*

---

## 2. Stream Abstraction & Data Flow

Data exchange bridging the ELM327 emulator and remote Bluetooth SPP clients is handled via `out::base_sink` and FreeRTOS queues.

- **`spp_sink`**: A concrete subclass of `out::base_sink` implementing `write()` and `flush()` [src/wifi/bt_spp/bt_spp.cpp:205-224](). 
- **`write()`**: Safely copies outgoing byte streams into a local `tx_buffer` protected by `tx_buffer_mutex` [src/wifi/bt_spp/bt_spp.cpp:207-217]().
- **`flush()`**: Triggers transmission availability checks by calling `request_can_send_now()` if no send is currently pending [src/wifi/bt_spp/bt_spp.cpp:219-223]().
- **`rx_queue`**: Receives incoming bytes from remote clients via RFCOMM packet handlers and feeds them into the application's ELM327 command parser [src/wifi/bt_spp/bt_spp.cpp:37, 145]().

```mermaid
graph TD
    A["ELM327 Emulator / App"] -->|Writes Data| B["spp_sink::write()"]
    B -->|Takes Mutex| C["tx_buffer_mutex"]
    B -->|Copies to| D["tx_buffer"]
    A -->|Flushes| E["spp_sink::flush()"]
    E -->|Checks & Requests| F["request_can_send_now()"]
    F -->|Enqueues Request| G["bt_request_queue"]
    G -->|Processed by BTstack| H["can_send_now_callback()"]
    H -->|RFCOMM Send| I["Remote BT Device"]

    style B stroke:#000,stroke-width:2px
    style E stroke:#000,stroke-width:2px
    style H stroke:#000,stroke-width:2px
```
*Sources: `src/wifi/bt_spp/bt_spp.cpp:78-105, 205-224`*

---

## 3. BTstack Configuration

The underlying configuration file `src/config/btstack_config.h` tailors BTstack to the RP2040/Cypress CYW43 shared-bus constraints. Key parameters include:

- **Channel and Connection Limits**: Constrains resource footprints with `MAX_NR_RFCOMM_CHANNELS 1`, `MAX_NR_L2CAP_CHANNELS 4`, and `MAX_NR_HCI_CONNECTIONS 2` [src/config/btstack_config.h:42, 46, 48]().
- **Bus Overrun Protections**: Limits controller ACL buffers (`MAX_NR_CONTROLLER_ACL_BUFFERS 3`) and enables host-to-controller flow control (`ENABLE_HCI_CONTROLLER_TO_HOST_FLOW_CONTROL`) with explicit host ACL packet lengths (`HCI_HOST_ACL_PACKET_LEN 1024`, `HCI_HOST_ACL_PACKET_NUM 3`) to prevent flooding the shared Wi-Fi/Bluetooth SPI interface [src/config/btstack_config.h:57, 63-65]().
- **Database & Storage**: Allocates NVM link keys and device database entries using TLV flash sectors (`NVM_NUM_LINK_KEYS 16`) [src/config/btstack_config.h:70-71]().

*Sources: `src/config/btstack_config.h:31-72`*

---

# Page: HTTP Server & REST API

# HTTP Server & REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wifi/http/api/about.cpp](src/wifi/http/api/about.cpp)
- [src/wifi/http/api/about.hpp](src/wifi/http/api/about.hpp)
- [src/wifi/http/api/stats.cpp](src/wifi/http/api/stats.cpp)
- [src/wifi/http/api/stats.hpp](src/wifi/http/api/stats.hpp)
- [src/wifi/http/httpd.cpp](src/wifi/http/httpd.cpp)
- [src/wifi/http/httpd.hpp](src/wifi/http/httpd.hpp)
- [src/wifi/http/server/httpserver.c](src/wifi/http/server/httpserver.c)
- [src/wifi/http/server/httpserver.h](src/wifi/http/server/httpserver.h)

</details>



PiCCANTE embeds a lightweight, multi-threaded HTTP server implemented in C (`src/wifi/http/server/httpserver.c` [src/wifi/http/server/httpserver.c:1-540]()) and wrapped with C++ handlers (`src/wifi/http/httpd.cpp` [src/wifi/http/httpd.cpp:1-203]()). This server powers the embedded SvelteKit web frontend by serving static files directly from the LittleFS flash filesystem and providing a RESTful JSON API for configuration management, telemetry, and system inspection.

```mermaid
graph TD
    Client["Client Browser"] -->|HTTP Request| LwIP["lwIP Network Stack"]
    LwIP -->|Socket Connection| Server["http_server_create\nsrc/wifi/http/server/httpserver.h"]
    Server -->|Match Zone| ZoneRouter{"Zone Routing"}
    
    ZoneRouter -->|Prefix: ''| RootZone["root_zone\nsrc/wifi/http/httpd.cpp"]
    ZoneRouter -->|Prefix: '/api'| ApiZone["api_zone\nsrc/wifi/http/httpd.cpp"]
    
    RootZone -->|Serve Asset| FileHandler["file_handler\nsrc/wifi/http/httpd.cpp"]
    ApiZone -->|Dispatch API| ApiHandler["api_handler\nsrc/wifi/http/httpd.cpp"]
    
    FileHandler -->|Read File| LittleFS["piccante::fs::lfs\nsrc/wifi/http/httpd.cpp"]
    ApiHandler -->|Stats / About / Settings| Endpoints["API Endpoints\nsrc/wifi/http/api/"]

    subgraph Code Entity Space
        Server
        RootZone
        ApiZone
        FileHandler
        ApiHandler
        LittleFS
        Endpoints
    end

    Sources: src/wifi/http/server/httpserver.h:37-41, src/wifi/http/httpd.cpp:42-201
```

---

## 6.1 HTTP Server Internals

The HTTP server infrastructure initializes a primary listener socket via `http_server_create()` [src/wifi/http/server/httpserver.h:37-38]() and registers distinct request zones using `http_server_add_zone()` [src/wifi/http/server/httpserver.h:39-41](). Incoming requests are parsed for headers, methods (`HTTP_GET`, `HTTP_POST`), and URI paths [src/wifi/http/server/httpserver.c:161-192](). 

Static asset delivery is handled by `file_handler()` [src/wifi/http/httpd.cpp:60-153](), which maps incoming paths to LittleFS file paths (e.g., translating `/` to `/index.html`) [src/wifi/http/httpd.cpp:70-73](). It implements automatic fallback to `.gz` compressed variants for efficient ROM usage and determines correct MIME types via a lookup map (`mime_map`) [src/wifi/http/httpd.cpp:46-57,80-83](). A thread mutex (`lfs_mutex`) protects concurrent file reads across multiple server worker threads [src/wifi/http/httpd.cpp:58-68]().

For deep technical details on request parsing loops, raw header extraction, buffer management, and connection handling, see [HTTP Server Internals](#6.1).

Sources: `src/wifi/http/server/httpserver.h:17-55`, `src/wifi/http/server/httpserver.c:21-205`, `src/wifi/http/httpd.cpp:42-153`

---

## 6.2 Settings API

The `/api` zone routes API requests through `api_handler()` [src/wifi/http/httpd.cpp:155-190](), which dispatches traffic to specific module handlers depending on the URL path and request method. The settings endpoints (`/api/settings` and `/api/save`) support `GET` and `POST` methods to inspect active configuration structs, apply runtime updates, and persist parameters to non-volatile storage [src/wifi/http/httpd.cpp:159-181]().

POST payloads are parsed and applied atomically before optionally triggering system reboots or subsystem re-initialization. For details on JSON parsing utilities, persistence contracts, and runtime application logic, see [Settings API](#6.2).

Sources: `src/wifi/http/httpd.cpp:155-181`

---

## 6.3 Stats & About APIs

System telemetry and metadata are exposed via dedicated JSON endpoints under the `/api` zone (`/api/stats` and `/api/about`) [src/wifi/http/httpd.cpp:182-187](). 

The about endpoint (`piccante::httpd::api::about::get` [src/wifi/http/api/about.cpp:27-43]()) compiles build constants, firmware version tags (`PICCANTE_VERSION`), target hardware flags (`PICO_RP2040` / `PICO_RP2350`), and compilation timestamps into a lightweight JSON payload [src/wifi/http/api/about.cpp:28-39](). 

```mermaid
graph TD
    ReqStats["GET /api/stats"] --> ApiStats["piccante::httpd::api::stats::get\nsrc/wifi/http/api/stats.cpp"]
    
    ApiStats --> Uptime["sys::stats::get_uptime"]
    ApiStats --> Mem["sys::stats::get_memory_stats"]
    ApiStats --> Cpu["sys::stats::get_task_stats"]
    ApiStats --> Adc["sys::stats::get_adc_stats"]
    ApiStats --> Fs["sys::stats::get_filesystem_stats"]
    ApiStats --> Wifi["wifi::wifi_stats"]
    ApiStats --> Can["can::get_num_busses"]

    Uptime --> JsonBuild["fmt::sprintf JSON Builder"]
    Mem --> JsonBuild
    Cpu --> JsonBuild
    Adc --> JsonBuild
    Fs --> JsonBuild
    Wifi --> JsonBuild
    Can --> JsonBuild

    JsonBuild --> Resp["http_server_write_raw\nsrc/wifi/http/server/httpserver.h"]

    subgraph Code Entity Space
        ApiStats
        Uptime
        Mem
        Cpu
        Adc
        Fs
        Wifi
        Can
        JsonBuild
        Resp
    end

    Sources: src/wifi/http/api/stats.cpp:30-150
```

The stats endpoint (`piccante::httpd::api::stats::get` [src/wifi/http/api/stats.cpp:30-150]()) aggregates core metrics from underlying system subsystems, including FreeRTOS task runtime loads, heap allocation boundaries, ADC channels, LittleFS capacity, CAN bus frame counters, and CYW43 wireless link statistics [src/wifi/http/api/stats.cpp:34-128]().

For detailed payload schemas and data source mappings, see [Stats & About APIs](#6.3).

Sources: `src/wifi/http/api/about.cpp:27-43`, `src/wifi/http/api/stats.cpp:30-150`, `src/wifi/http/server/httpserver.h:44`

---

# Page: HTTP Server Internals

# HTTP Server Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/wifi/http/api/about.cpp](src/wifi/http/api/about.cpp)
- [src/wifi/http/api/about.hpp](src/wifi/http/api/about.hpp)
- [src/wifi/http/api/stats.cpp](src/wifi/http/api/stats.cpp)
- [src/wifi/http/api/stats.hpp](src/wifi/http/api/stats.hpp)
- [src/wifi/http/httpd.cpp](src/wifi/http/httpd.cpp)
- [src/wifi/http/httpd.hpp](src/wifi/http/httpd.hpp)
- [src/wifi/http/server/httpserver.c](src/wifi/http/server/httpserver.c)
- [src/wifi/http/server/httpserver.h](src/wifi/http/server/httpserver.h)

</details>



## Purpose and Scope
This page details the implementation of the embedded HTTP server and static file serving pipeline in PiCCANTE. The server is adapted from the lightweight `PicoHTTPServer` architecture and integrated with FreeRTOS, lwIP sockets, and LittleFS to serve the SvelteKit frontend control interface and REST APIs (`/api/*`).

---

## 1. Core Architecture & Initialization
The HTTP server layer is initialized in `piccante::httpd::start()` [src/wifi/http/httpd.cpp:193-201](). It creates an instance of `_http_server_instance` [src/wifi/http/server/httpserver.c:21-28]() using a maximum thread count (`MAX_THREAD_COUNT = 4`) and a buffer size (`BUFFER_SIZE = 4096`) [src/wifi/http/httpd.hpp:22-23](). 

Two primary routing zones are registered during startup:
1. **Root Zone (`root_zone`)**: Maps the empty prefix `""` to `file_handler` for serving static assets from LittleFS [src/wifi/http/httpd.cpp:199]().
2. **API Zone (`api_zone`)**: Maps the prefix `"/api"` to `api_handler` for handling backend JSON endpoints [src/wifi/http/httpd.cpp:200]().

```mermaid
graph TD
    subgraph Initialization ["piccante::httpd::start"]
        A["http_server_create"] --> B["http_server_add_zone (root_zone)"]
        A --> C["http_server_add_zone (api_zone)"]
        B --> D["file_handler"]
        C --> E["api_handler"]
    end
```
*Sources: [src/wifi/http/httpd.cpp:193-201](), [src/wifi/http/httpd.hpp:20-26](), [src/wifi/http/server/httpserver.c:21-28]()*

---

## 2. Request Parsing and Routing
When a client connects, `parse_and_handle_http_request` [src/wifi/http/server/httpserver.c:161]() reads the HTTP request line using `recv_line` [src/wifi/http/server/httpserver.c:44-58](). It parses the request method (`HTTP_GET` or `HTTP_POST`) [src/wifi/http/server/httpserver.c:168-179]() and extracts the target URI path.

Headers are buffered and processed line-by-line using `recv_next_line_buffered` [src/wifi/http/server/httpserver.c:63-118](). The server then traverses the registered `http_zone` linked list to match the longest prefix and dispatch control to the corresponding `http_request_handler` callback.

```mermaid
graph TD
    subgraph ServerCore ["httpserver.c"]
        REQ["client socket recv"] --> PARSE["parse_and_handle_http_request"]
        PARSE --> LINE["recv_line"]
        LINE --> HZ["Zone Matching loop"]
        HZ -->|"/api/*"| API["api_handler"]
        HZ -->|"/*"| FILE["file_handler"]
    end
```
*Sources: [src/wifi/http/server/httpserver.c:44-118](), [src/wifi/http/server/httpserver.c:161-205](), [src/wifi/http/httpd.cpp:60-190]()*

---

## 3. Static File Serving from LittleFS
The `file_handler` function [src/wifi/http/httpd.cpp:60-153]() handles all requests passing through the root zone. Because LittleFS operations are not natively thread-safe across concurrent connection tasks, file system access is synchronized using a FreeRTOS mutex (`lfs_mutex`) [src/wifi/http/httpd.cpp:58-68]().

### File Resolution & Fallback Strategy
1. **Root Normalization**: Requests for `/`, `/index`, or empty paths are mapped to `/index.html` [src/wifi/http/httpd.cpp:70-73]().
2. **Directory Prefix**: Paths are prefixed with `web/` to locate them within the LittleFS partition (e.g., `web/index.html`) [src/wifi/http/httpd.cpp:74]().
3. **Gzip Pre-compression Check**: If the exact file is missing, `file_handler` appends `.gz` and attempts to open the compressed variant [src/wifi/http/httpd.cpp:80-83]().
4. **SPA Fallback**: If a file containing no extension cannot be found, it falls back to `web/index.html` (or `web/index.html.gz`) to support Single Page Application (SPA) client-side routing [src/wifi/http/httpd.cpp:86-102]().

```mermaid
graph TD
    FH["file_handler"] --> LOCK["xSemaphoreTake (lfs_mutex)"]
    LOCK --> OPEN1["lfs_file_open (web/path)"]
    OPEN1 -->|Fail| OPEN2["lfs_file_open (web/path.gz)"]
    OPEN2 -->|Fail| SPA["Fallback to web/index.html"]
    OPEN1 -->|Success| MIME["Detect MIME type from extension"]
    OPEN2 -->|Success| GZIP["Set Content-Encoding: gzip"]
    SPA --> MIME
    MIME --> STREAM["http_server_write_raw chunking loop"]
    STREAM --> UNLOCK["xSemaphoreGive (lfs_mutex)"]
```
*Sources: [src/wifi/http/httpd.cpp:58-153]()`*

### MIME Mapping
File extensions are mapped to standard Content-Type headers using `mime_map` [src/wifi/http/httpd.cpp:46-57](). Supported types include HTML, CSS, JavaScript, JSON, PNG, JPEG, GIF, SVG, and ICO. Files are read in chunks using `lfs_file_read` and streamed to the client connection handle using `http_server_write_raw` [src/wifi/http/httpd.cpp:139-146]().

*Sources: [src/wifi/http/httpd.cpp:46-153]()*

---

## 4. POST Body Reads & Streaming
For endpoints processing incoming payloads (such as `/api/settings`), the server tracks POST input state inside the `_http_connection` structure [src/wifi/http/server/httpserver.c:30-41]() via the `post` substructure:

```c
struct _http_connection {
    http_server_instance server;
    int socket;
    size_t buffered_size;
    struct {
        int buffer_used, buffer_pos;
        int remaining_input_len;
        int offset_from_main_buffer;
    } post;
    char buffer[1];
};
```
*Sources: [src/wifi/http/server/httpserver.c:30-41]()*

The helper function `http_server_read_post_line(http_connection conn)` [src/wifi/http/server/httpserver.c:47]() enables handlers to read incoming POST bodies line-by-line using the internal connection buffer, decrementing `remaining_input_len` until the entire payload has been consumed.

*Sources: [src/wifi/http/server/httpserver.c:30-47]()`*

---

# Page: Settings API

# Settings API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/util/json.hpp](src/util/json.hpp)
- [src/wifi/http/api/settings.cpp](src/wifi/http/api/settings.cpp)
- [src/wifi/http/api/settings.hpp](src/wifi/http/api/settings.hpp)

</details>



## Purpose and Scope

The Settings API provides REST endpoints under `src/wifi/http/api/settings.cpp` [src/wifi/http/api/settings.cpp:41-94] and `src/wifi/http/api/settings.hpp` [src/wifi/http/api/settings.hpp:26-30] to retrieve and modify firmware configuration parameters at runtime. This includes system-level parameters, CAN bus states, ELM327 emulator configurations, and Wi-Fi/telnet parameters. It works in tandem with lightweight JSON parsing utilities [src/util/json.hpp:24-107] to process web frontend payloads without requiring heavy third-party JSON libraries.

Sources: `src/wifi/http/api/settings.cpp` [src/wifi/http/api/settings.hpp:1-30], `src/wifi/http/api/settings.hpp` [src/wifi/http/api/settings.hpp:1-30]

---

## Endpoints and Implementation

The Settings API exposes three primary request handlers managed within the `piccante::httpd::api::settings` namespace [src/wifi/http/api/settings.hpp:26-30]:

1. `GET /api/settings` (`piccante::httpd::api::settings::get`) [src/wifi/http/api/settings.cpp:42]:
   - Begins a write reply using `http_server_begin_write_reply` with an `application/json` content type [src/wifi/http/api/settings.cpp:43-44].
   - Queries system settings via `sys::settings::get()` [src/wifi/http/api/settings.cpp:46] and CAN bus parameters using `can::get_num_busses()` [src/wifi/http/api/settings.cpp:47], `can::is_enabled()` [src/wifi/http/api/settings.cpp:53], `can::get_bitrate()` [src/wifi/http/api/settings.cpp:54], and `can::is_listenonly()` [src/wifi/http/api/settings.cpp:55].
   - Appends ELM327 settings (`elm_settings`) and Wi-Fi configurations (`wifi_settings`) into a formatted JSON string [src/wifi/http/api/settings.cpp:70-90].
   - Writes the raw payload back over the HTTP connection and terminates the reply [src/wifi/http/api/settings.cpp:91-92].

2. `POST /api/settings` (`piccante::httpd::api::settings::set`) [src/wifi/http/api/settings.cpp:96]:
   - Iterates through incoming HTTP POST chunks via `http_server_read_post_line` to accumulate the request body [src/wifi/http/api/settings.cpp:98-103].
   - Validates whether the body is empty, returning a `400 Bad Request` JSON error response if true [src/wifi/http/api/settings.cpp:105-109].
   - Parses root-level configurations such as `echo`, `log_level`, `led_mode`, `wifi_mode`, and `idle_sleep_minutes` [src/wifi/http/api/settings.cpp:112-132].
   - Extracts nested objects like `elm_settings` [src/wifi/http/api/settings.cpp:134-150] and `wifi_settings` [src/wifi/http/api/settings.cpp:153-160] to update the corresponding runtime configurations.

3. `/api/save` (`piccante::httpd::api::settings::save`) [src/wifi/http/api/settings.hpp:29]:
   - Handles flushing current in-memory configurations to persistent storage (LittleFS).

Sources: `src/wifi/http/api/settings.cpp` [src/wifi/http/api/settings.cpp:42-160], `src/wifi/http/api/settings.hpp` [src/wifi/http/api/settings.hpp:26-30]

---

## JSON Parsing Utilities

Due to resource constraints on embedded microcontrollers, PiCCANTE implements a zero-allocation, string-view-based JSON parsing utility in `src/util/json.hpp` [src/util/json.hpp:24-107]. 

- `piccante::util::json::get_value`: Locates a specified key within a `std::string_view` of JSON text, skips whitespace and formatting markers, and returns a `std::optional<std::string_view>` pointing directly to the value substring [src/util/json.hpp:26-61].
- `piccante::util::json::get_object`: Extracts nested JSON object blocks by tracking brace depth (`brace_count`), validating object boundaries, and returning the nested substring range [src/util/json.hpp:63-105].

Sources: `src/util/json.hpp` [src/util/json.hpp:1-107]

---

## Data Flow: Settings GET and POST Execution

The diagram below maps the natural language execution flow to actual code entities within the HTTP server API layer.

Title: "Settings API Request Flow"
```mermaid
graph TD
    Client["HTTP Client"] -->|GET /api/settings| GetFunc["piccante::httpd::api::settings::get"]
    Client -->|POST /api/settings| SetFunc["piccante::httpd::api::settings::set"]
    
    GetFunc --> ReadSys["sys::settings::get()"]
    GetFunc --> ReadCan["can::get_num_busses()"]
    GetFunc --> WriteReply["http_server_write_raw()"]

    SetFunc --> ReadPost["http_server_read_post_line()"]
    ReadPost --> ParseJson["piccante::util::json::get_value()"]
    ParseJson --> UpdateSys["piccante::sys::settings::set_*()"]
    SetFunc --> ParseObj["piccante::util::json::get_object()"]
    ParseObj --> UpdateNested["Update ELM/WiFi Settings"]
```
Sources: `src/wifi/http/api/settings.cpp` [src/wifi/http/api/settings.cpp:42-160], `src/util/json.hpp` [src/util/json.hpp:26-105]

---

## Applying Settings at Runtime & Reboot

When configuration values are modified via `POST /api/settings`, settings setters update global variables and active driver states immediately. For network or security parameters (such as Wi-Fi SSIDs, passwords, or baud-rate configurations), changes are staged in memory. 

To ensure persistence across reboots, the `/api/save` endpoint triggers storage serialization. When hardware-level resets are required (e.g., following major system or network reconfiguration), the firmware leverages hardware watchdog timers (`hardware/watchdog.h`) [src/wifi/http/api/settings.cpp:29] to safely restart the RP2040/RP2350 microcontroller.

Title: "Runtime Settings Application and Persistence Flow"
```mermaid
graph TD
    API["piccante::httpd::api::settings::set"] -->|Extracts Value| JSONUtil["piccante::util::json::get_value"]
    JSONUtil -->|Applies Parameter| RuntimeState["piccante::sys::settings::set_*"]
    RuntimeState -->|Updates Subsystem| Subsystems["CAN / ELM / WiFi Subsystems"]
    API -->|Triggers Persistence| SaveAPI["piccante::httpd::api::settings::save"]
    SaveAPI -->|Flushes to Flash| LittleFS["LittleFS Flash Region"]
    SaveAPI -->|Reboots Device| Watchdog["watchdog_reboot()"]
```
Sources: `src/wifi/http/api/settings.cpp` [src/wifi/http/api/settings.cpp:29], [src/wifi/http/api/settings.cpp:96-160], `src/util/json.hpp` [src/util/json.hpp:26-61]

---

# Page: Stats & About APIs

# Stats & About APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CommProto/gvret/gvret.hpp](src/CommProto/gvret/gvret.hpp)
- [src/stats/stats.cpp](src/stats/stats.cpp)
- [src/stats/stats.hpp](src/stats/stats.hpp)
- [src/wifi/http/api/about.cpp](src/wifi/http/api/about.cpp)
- [src/wifi/http/api/about.hpp](src/wifi/http/api/about.hpp)
- [src/wifi/http/api/stats.cpp](src/wifi/http/api/stats.cpp)
- [src/wifi/http/api/stats.hpp](src/wifi/http/api/stats.hpp)
- [src/wifi/http/httpd.cpp](src/wifi/http/httpd.cpp)

</details>



This section covers the technical implementation, data structures, and data flows of the embedded REST API endpoints `/api/about` and `/api/stats`. These endpoints provide the SvelteKit-based web frontend with real-time hardware metrics, FreeRTOS task status, CPU/memory usage, CAN bus states, and build metadata.

---

## 1. API Routing and Request Dispatch

Incoming HTTP requests under the `/api` URI prefix are intercepted by the embedded HTTP server initialization logic and dispatched to `api_handler` defined in `src/wifi/http/httpd.cpp`. The request path is parsed to route GET requests for `about` and `stats` to their respective handler functions.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["HTTP GET Request"] --> B["API Routing Layer"]
        B --> C["About Endpoint /api/about"]
        B --> D["Stats Endpoint /api/stats"]
    end
    subgraph "CodeEntitySpace"
        E["src/wifi/http/httpd.cpp:api_handler()"] --> F["src/wifi/http/api/about.cpp:get()"]
        E["src/wifi/http/httpd.cpp:api_handler()"] --> G["src/wifi/http/api/stats.cpp:get()"]
    end
    A -.-> E
    C -.-> F
    D -.-> G
```
Sources: `src/wifi/http/httpd.cpp:155-190`

---

## 2. The About API (`/api/about`)

The About API endpoint (`/api/about`) provides firmware version metadata, compile timestamps, and target board identification. 

### Implementation
When a GET request hits `/api/about`, `piccante::httpd::api::about::get` formats a JSON string using macro definitions (`PICCANTE_VERSION`, `__DATE__`, `__TIME__`) and board conditional compilation flags (`PICO_RP2040` vs `PICO_RP2350`).

```cpp
// Example schema returned by /api/about
{
  "version": "1.0.0",
  "board": "RP2350, Pico 2 W",
  "build_date": "Jan 1 2025",
  "build_time": "12:00:00"
}
```

The reply is transmitted over the active `http_connection` handle using `http_server_send_reply`.

Sources: `src/wifi/http/api/about.cpp:27-43`, `src/wifi/http/httpd.cpp:182-184`

---

## 3. The Stats API (`/api/stats`)

The Stats API (`/api/stats`) aggregates live telemetry from multiple firmware subsystems, serializing them into a single comprehensive JSON payload.

### Data Aggregation Dataflow

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        H["piccante::httpd::api::stats::get()"] --> I["piccante::sys::stats::get_uptime()"]
        H --> J["piccante::sys::stats::get_memory_stats()"]
        H --> K["piccante::sys::stats::get_task_stats()"]
        H --> L["piccante::sys::stats::get_adc_stats()"]
        H --> M["piccante::sys::stats::get_filesystem_stats()"]
        H --> N["piccante::wifi::wifi_stats()"]
        H --> O["piccante::can::get_num_busses()"]
    end
    subgraph "PayloadComponents"
        I --> P["uptime_json"]
        J --> Q["memory_json"]
        K --> R["cpu_json"]
        M --> S["fs_json"]
        L --> T["adc_json"]
        O --> U["can_json"]
        N --> V["wifi_json"]
    end
    P & Q & R & S & T & U & V --> W["Combined JSON Response"]
    W --> X["http_server_write_raw()"]
```
Sources: `src/wifi/http/api/stats.cpp:30-150`

### Payload Structure

The generated JSON object contains the following primary keys:
* `is_pico2`: Boolean indicator evaluating `PICO_RP2350`.
* `uptime`: Days, hours, minutes, seconds, and total RTOS ticks (`UptimeInfo`).
* `memory`: Free heap, minimum ever free heap, total heap, and heap used in bytes (`MemoryStats`).
* `cpu`: Total runtime, core 0/1 load averages, and an array of individual FreeRTOS task telemetry (`TaskStats`).
* `fs`: LittleFS filesystem block size, block count, total size, used size, and free size (`FilesystemStats`).
* `adc`: Array of active ADC sensor channels with raw and processed values (`AdcStats`).
* `can`: Array of CAN controller statuses, bitrates, queue depths, overflow counters, and driver statistics (`can2040_stats`).
* `wifi`: CYW43 wireless connection state, RSSI, channel, IP address, and MAC address (`wifi_stats`).

Sources: `src/wifi/http/api/stats.cpp:30-144`, `src/stats/stats.hpp:31-105`

---

## 4. System Statistics Collection Backend (`src/stats/stats.cpp`)

The backend stats engine (`src/stats/stats.cpp`) runs a dedicated background task (`stats_task`) that periodically samples FreeRTOS states, memory pools, and peripheral subsystems.

### Core Metrics Functions

| Function Name | Return Type | Description |
| :--- | :--- | :--- |
| `get_memory_stats()` | `MemoryStats` | Queries heap boundaries using `xPortGetFreeHeapSize()` and `xPortGetMinimumEverFreeHeapSize()`. [src/stats/stats.cpp:169-180]() |
| `get_uptime()` | `UptimeInfo` | Computes system uptime based on `xTaskGetTickCount()` and `configTICK_RATE_HZ`. [src/stats/stats.cpp:182-194]() |
| `get_filesystem_stats()` | `FilesystemStats` | Inspects LittleFS block usage via `lfs_fs_size()`. [src/stats/stats.cpp:196-215]() |
| `get_task_stats()` | `TaskStats` | Iterates over tasks using `uxTaskGetSystemState()` to compute per-core CPU usage percentages and stack high water marks. [src/stats/stats.cpp:54-133]() |
| `get_adc_stats()` | `std::vector<AdcStats>` | Reads available hardware ADC input channels. |

Sources: `src/stats/stats.cpp:54-215`, `src/stats/stats.hpp:31-105`

### Task Statistics & CPU Load Computation
The `populate_task_stats()` function calculates per-task CPU utilization by computing task runtime deltas against total core runtime deltas over sampling intervals. Task information tracked includes:
* `name`: Task identifier string.
* `state`: FreeRTOS state (`eTaskState`).
* `priority`: Current task priority (`UBaseType_t`).
* `stack_high_water`: Minimum remaining stack space (`uint16_t`).
* `core_affinity`: Task core affinity mask.
* `cpu_usage`: Array of floating-point usage percentages per core.

Sources: `src/stats/stats.cpp:54-133`, `src/stats/stats.hpp:52-63`

---

# Page: Web Frontend

# Web Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Web/.gitignore](Web/.gitignore)
- [Web/package.json](Web/package.json)
- [Web/pnpm-lock.yaml](Web/pnpm-lock.yaml)
- [Web/postcss.config.js](Web/postcss.config.js)
- [Web/src/lib/components/Drawer.svelte](Web/src/lib/components/Drawer.svelte)
- [Web/src/lib/components/Nav.svelte](Web/src/lib/components/Nav.svelte)
- [Web/src/routes/+layout.svelte](Web/src/routes/+layout.svelte)
- [Web/src/routes/+page.svelte](Web/src/routes/+page.svelte)
- [Web/src/routes/about/+page.svelte](Web/src/routes/about/+page.svelte)
- [Web/static/logo.svg](Web/static/logo.svg)
- [Web/svelte.config.js](Web/svelte.config.js)

</details>



The web frontend of PiCCANTE is a SvelteKit-based single-page application (SPA) bundled directly into the firmware’s embedded LittleFS filesystem. It provides a real-time configuration dashboard, system statistics, and build metadata visualization. The user interface communicates with the device's embedded HTTP server via REST APIs over Wi-Fi or Access Point mode.

The frontend codebase is located under the `Web/` directory and is structured around modern Svelte 5 runes, PostCSS styling, and a single-bundle build strategy optimized for low memory footprints and rapid static asset serving.

```mermaid
graph TD
    subgraph "Frontend Codebase Web/src"
        Config[("svelte.config.js")] --> Kit["SvelteKit SPA Engine"]
        Layout["+layout.svelte"] --> HeaderNav["Header & Nav Components"]
        Layout --> PageStatus["Status Route +page.svelte"]
        Layout --> PageAbout["About Route about/+page.svelte"]
    end
    subgraph "Build & Output"
        Kit --> ViteBuild["Vite Build Output (single bundle)"]
        ViteBuild --> CMakeFS["generate_littlefs.cmake"]
    end
    
    Sources: [Web/svelte.config.js:1-47](), [Web/src/routes/+layout.svelte:1-36](), [Web/src/routes/+page.svelte:1-35]()
```

---

## Architecture & Sub-Topics Overview

The web frontend architecture is divided into three primary functional domains managed by child pages:
1. **Routes & Settings Page**: Covers the SvelteKit layout, real-time dashboard status page, about page, and settings interface contract (`PiCCANTE_Settings`), partial updates, and runtime mocks. For details, see [Routes & Settings Page](#7.1).
2. **UI Components & Styling**: Covers reusable layout components (Masonry grids, Dropdown, Bar graphs, Navigation drawers, headers) and global PostCSS theming (`main.pcss`). For details, see [UI Components & Styling](#7.2).
3. **Frontend Tooling**: Covers the build pipeline (`pnpm`, Vite, SvelteKit config, TypeScript, ESLint, Prettier) and how final static outputs are bundled and consumed by CMake. For details, see [Frontend Tooling](#7.3).

---

## Frontend-Firmware Interaction

The single-page application interacts with the PiCCANTE firmware by fetching system statistics, telemetry, and configuration parameters through asynchronous REST endpoints exposed by the embedded HTTP server. For example, the status dashboard periodically polls `/api/stats` to render CPU load per core, task priorities, and memory utilization.

```mermaid
sequenceDiagram
    participant Browser as "Browser SPA (+page.svelte)"
    participant HTTPServer as "Firmware HTTP Server (httpserver.c)"
    
    Browser->>HTTPServer: GET /api/stats
    HTTPServer-->>Browser: JSON System & CPU Stats
    Note over Browser,HTTPServer: Periodic polling via fetch() with fallback timeout
    Browser->>HTTPServer: GET /api/settings
    HTTPServer-->>Browser: JSON Configuration Payload
    Browser->>HTTPServer: POST /api/settings (Save/Apply)
    HTTPServer-->>Browser: 200 OK / Reboot Trigger
    
    Sources: [Web/src/routes/+page.svelte:29-58]()
```

---

## Key Frontend Modules

- **Layout & Shell**: The root layout (`[Web/src/routes/+layout.svelte:1-36]()`) establishes a responsive CSS grid structure combining a persistent navigation sidebar (`[Web/src/lib/components/Nav.svelte:1-31]`) and header components.
- **Status Dashboard**: The root route (`[Web/src/routes/+page.svelte:1-58]()`) initializes reactive state bindings for system metrics, rendering dynamic CPU usage bars and sorted FreeRTOS task lists via masonry layouts (`[Web/src/routes/+page.svelte:100-163]()`).
- **About Build Info**: The about page (`[Web/src/routes/about/+page.svelte:1-42]()`) parses firmware version strings, extract commit hashes, and links directly to GitHub commit history.
- **Build Configuration**: SvelteKit is configured with `@sveltejs/adapter-static` using a single-file bundle strategy to optimize file storage within the embedded flash filesystem [Web/svelte.config.js:26-37]().

Sources: [Web/src/routes/+layout.svelte:1-36](), [Web/src/routes/+page.svelte:1-58](), [Web/src/routes/about/+page.svelte:1-42](), [Web/svelte.config.js:1-47]()

---

# Page: Routes & Settings Page

# Routes & Settings Page

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Web/src/lib/components/Drawer.svelte](Web/src/lib/components/Drawer.svelte)
- [Web/src/lib/components/Loadingspinner.svelte](Web/src/lib/components/Loadingspinner.svelte)
- [Web/src/lib/components/Nav.svelte](Web/src/lib/components/Nav.svelte)
- [Web/src/mocks/about.server.ts](Web/src/mocks/about.server.ts)
- [Web/src/mocks/settings.server.ts](Web/src/mocks/settings.server.ts)
- [Web/src/mocks/stats.server.ts](Web/src/mocks/stats.server.ts)
- [Web/src/routes/+layout.svelte](Web/src/routes/+layout.svelte)
- [Web/src/routes/+layout.ts](Web/src/routes/+layout.ts)
- [Web/src/routes/+page.svelte](Web/src/routes/+page.svelte)
- [Web/src/routes/+page.ts](Web/src/routes/+page.ts)
- [Web/src/routes/about/+page.svelte](Web/src/routes/about/+page.svelte)
- [Web/src/routes/about/+page.ts](Web/src/routes/about/+page.ts)
- [Web/src/routes/settings/+page.svelte](Web/src/routes/settings/+page.svelte)
- [Web/src/routes/settings/+page.ts](Web/src/routes/settings/+page.ts)

</details>



## Purpose and Scope
This page details the SvelteKit-based single-page configuration and monitoring UI bundled directly into the PiCCANTE firmware. It covers the core layout architecture, the real-time status dashboard (`/`), the build information view (`/about`), and the comprehensive configuration interface (`/settings`). Particular attention is given to the TypeScript interface contract (`PiCCANTE_Settings`), partial state updates, runtime persistence mechanisms, and local development mocking structures.

---

## 1. Layout & Core Navigation Architecture

The web frontend relies on a shared layout defined in `[Web/src/routes/+layout.svelte]()`, which structures the application viewport into a top header, a persistent side navigation panel (`aside`), and a main view section where child routes are rendered. Navigation links and active state tracking are handled in `[Web/src/lib/components/Nav.svelte]()`, observing the SvelteKit `page` state to highlight active routes such as Status, Settings, and About.

Title: UI Navigation and Layout Code Mapping
```mermaid
graph TD
    subgraph "Layout and Navigation Space"
        LayoutComp["Layout Component (+layout.svelte)"]
        NavComp["Navigation Component (Nav.svelte)"]
        HeaderComp["Header Component (Header.svelte)"]
    end
    
    subgraph "Route Views"
        StatusRoute["Status Dashboard Route (+page.svelte)"]
        SettingsRoute["Settings Route (settings/+page.svelte)"]
        AboutRoute["About Route (about/+page.svelte)"]
    end

    LayoutComp --> HeaderComp
    LayoutComp --> NavComp
    LayoutComp --> StatusRoute
    LayoutComp --> SettingsRoute
    LayoutComp --> AboutRoute
    
    NavComp -->|URL Path Match| StatusRoute
    NavComp -->|URL Path Match| SettingsRoute
    NavComp -->|URL Path Match| AboutRoute
```
*Sources: [Web/src/routes/+layout.svelte:18-36](), [Web/src/lib/components/Nav.svelte:18-31]()*

---

## 2. Dashboard Status Route

The root route (`/`) serves as the real-time system monitoring dashboard. It loads initial status metrics via its server/client load function `[Web/src/routes/+page.ts:4-11]()` and maintains a continuous polling loop using `setTimeout` and `fetch('/api/stats')` inside `[Web/src/routes/+page.svelte:29-58]()`.

Key metrics displayed on the dashboard include:
* **CPU Core Loads**: Real-time core utilization percentages (`load0`, `load1`) rendered via bar components (`[Web/src/routes/+page.svelte:109-138]()`).
* **FreeRTOS Tasks**: A dynamically sorted breakdown of all active tasks, their priorities, and individual CPU time consumption (`[Web/src/routes/+page.svelte:100-163]()`).
* **Memory Heap**: Heap usage metrics (`heap_used`, `total_heap`) (`[Web/src/routes/+page.svelte:167-178]()`).

Sources: [Web/src/routes/+page.ts:1-11](), [Web/src/routes/+page.svelte:18-103]()

---

## 3. Settings Route & `PiCCANTE_Settings` Contract

The settings route configuration is initialized by loading data from the firmware REST endpoint in `[Web/src/routes/settings/+page.ts:21-28]()`. The strict TypeScript contract governing all configurable properties is defined by the `PiCCANTE_Settings` interface (`[Web/src/routes/settings/+page.ts:30-65]()`).

### `PiCCANTE_Settings` Interface Structure

```typescript
export interface PiCCANTE_Settings {
    'echo': boolean;
    'log_level': 0 | 1 | 2 | 3 | 4;
    'led_mode': 0 | 1 | 2;
    'wifi_mode': 0 | 1 | 2;
    'idle_sleep_minutes': number;
    'wifi_settings'?: {
        'ssid': string;
        'password': string;
        'channel': number;
        'telnet_port': number;
        'telnet_enabled': boolean;
    };
    'can_settings': {
        baud_lockout: boolean;
        'max_supported': 1 | 2 | 3;
        'enabled': 1 | 2 | 3;
        'can0'?: { 'enabled': true; 'bitrate': number; };
        'can1'?: { 'enabled': false; 'bitrate': number; };
        'can2'?: { 'enabled': false; 'bitrate': number; };
    };
    'elm_settings': {
        'interface': number;
        'bus': number;
        'bt_pin': number;
    };
}
```

Sources: [Web/src/routes/settings/+page.ts:21-65]()

---

## 4. Partial Updates, Runtime Persistence & Save Actions

The settings form allows users to adjust individual configurations without necessarily serializing and sending the entire settings payload. This is achieved through `applySetting`, which accepts a deeply partial type (`PartialNested<PiCCANTE_Settings>`) and transmits it via an asynchronous `POST` request to `/api/settings` (`[Web/src/routes/settings/+page.svelte:76-96]()`).

Title: Settings Update and Persistence Flow
```mermaid
graph TD
    subgraph "Frontend Interaction Space"
        UserAction["User Modifies Setting (settings/+page.svelte)"]
        ApplyFn["applySetting function"]
        SaveFn["saveSettings function"]
    end

    subgraph "REST API Space"
        PostSettings["POST /api/settings"]
        GetSettings["GET /api/settings"]
        PostSave["POST /api/save"]
    end

    subgraph "Firmware Storage"
        LittleFS["LittleFS / Flash Storage"]
    end

    UserAction -->|Partial Object| ApplyFn
    UserAction -->|Full Snapshot| SaveFn
    ApplyFn --> PostSettings
    PostSettings --> GetSettings
    SaveFn --> PostSettings
    SaveFn --> PostSave
    PostSave --> LittleFS
```
*Sources: [Web/src/routes/settings/+page.svelte:76-114]()*

When the user triggers a permanent save or reset action via `saveSettings`, a deep copy of the active settings object is transmitted, accompanied by a request to `/api/save` (`[Web/src/routes/settings/+page.svelte:98-114]()`).

Sources: [Web/src/routes/settings/+page.svelte:76-114]()

---

## 5. About Route & Build Information

The `/about` route retrieves build-time metadata supplied by the firmware (such as active board target, version hash, build date, and build time) and renders it using `[Web/src/routes/about/+page.svelte:18-42]()`. It parses the git commit hash out of the version string to construct a direct hyperlink to the corresponding commit on GitHub (`[Web/src/routes/about/+page.svelte:23-27]()`).

Sources: [Web/src/routes/about/+page.svelte:18-42]()

---

## 6. Frontend Mock Infrastructure

For local SvelteKit development outside of the embedded target, mock handlers are provided for REST endpoints. Specifically, `[Web/src/mocks/settings.server.ts:2-78]()` simulates GET and POST operations on `/api/settings`. The mock POST function dynamically updates the in-memory mock state to replicate the behavior of the firmware's settings handler (`[Web/src/mocks/settings.server.ts:53-75]()`).

Sources: [Web/src/mocks/settings.server.ts:2-78]()

---

# Page: UI Components & Styling

# UI Components & Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Web/src/app.html](Web/src/app.html)
- [Web/src/hooks.server.ts](Web/src/hooks.server.ts)
- [Web/src/lib/components/Bar.svelte](Web/src/lib/components/Bar.svelte)
- [Web/src/lib/components/Dropdown.svelte](Web/src/lib/components/Dropdown.svelte)
- [Web/src/lib/components/Header.svelte](Web/src/lib/components/Header.svelte)
- [Web/src/lib/components/Masonry.svelte](Web/src/lib/components/Masonry.svelte)
- [Web/src/lib/index.ts](Web/src/lib/index.ts)
- [Web/src/main.pcss](Web/src/main.pcss)
- [logo.svg](logo.svg)

</details>



This page covers section 7.2 of the PiCCANTE wiki, detailing the Svelte frontend UI components, styling architecture, PostCSS theming variables, and server hooks used in the configuration web application.

## Purpose and Scope

The SvelteKit single-page configuration application embedded into the PiCCANTE firmware relies on a lightweight set of custom UI components designed for responsiveness, low resource consumption, and integration with the embedded HTTP server backend. This page documents the layout primitives, control components, global styling system (`main.pcss`), and the server hooks architecture used for mocking and API routing.

Sources: 
- `Web/src/main.pcss` [Web/src/main.pcss:1-376]()
- `Web/src/hooks.server.ts` [Web/src/hooks.server.ts:1-38]()

---

## Theming & Global Styling (`main.pcss`)

The global styling layer is implemented using PostCSS (`main.pcss`) and defines structural resets, core typography, form element styling (inputs, checkboxes, toggles, radios), and CSS custom properties (variables) for theming.

### CSS Custom Properties & Color Schemes

PiCCANTE supports explicit light and dark color schemes via `[data-theme="light"]` and `[data-theme="dark"]` attributes [Web/src/main.pcss:1-6](). The root variables establish standard transitions, typography colors, card surfaces, and primary/secondary brand accents [Web/src/main.pcss:8-17]().

```postcss
:root {
  --transition-duration: 0.25s;
  --text-color: #f0f0f0;
  --inverse-text-color: #070707;
  --card-color: color-mix(in srgb, var(--text-color), #1b1a1a 100%);
  --background-color: color-mix(in srgb, var(--text-color), #000000 87%);
  --color-primary: #d32928;
  --color-secondary: #2e5c2e;
}
```

Sources: 
- `Web/src/main.pcss` [Web/src/main.pcss:1-17]()

### Interactive Elements & Form Controls

`main.pcss` provides custom styles for native HTML elements:
- **Buttons (`button`, `.button`)**: Styled with `--color-primary`, box-shadows, uppercase text, and a ripple-like pseudo-element (`::after`) scaling on hover, focus, or active states [Web/src/main.pcss:100-150]().
- **Text Inputs (`input:not([type="checkbox"])`, `.input`)**: Transparent backgrounds with borders reacting to hover/focus via `var(--text-color)` [Web/src/main.pcss:152-172]().
- **Toggles (`input[type="checkbox"].toggle`)**: Custom switch component utilizing pseudo-elements for track and sliding indicator [Web/src/main.pcss:174-224]().
- **Checkboxes & Radios**: Custom-styled appearance using CSS grid and check/bullet clipping paths [Web/src/main.pcss:226-288]().

Sources: 
- `Web/src/main.pcss` [Web/src/main.pcss:100-288]()

---

## UI Component Architecture

The frontend contains several modular Svelte 5 components located in `Web/src/lib/components/`.

```
+------------------------------------------------------------+
|                         Header.svelte                      |
|  [Menu Button]  [Page Title]  [Logo (/logo.svg)]          |
+------------------------------+-----------------------------+
                               | controls
                               v
+------------------------------------------------------------+
|                         Drawer.svelte                      |
|                              +-----------------------------+
|                              |          Nav.svelte         |
|                              +-----------------------------+
+------------------------------------------------------------+

+--------------------+  +--------------------+  +------------+
|   Masonry.svelte   |  |   Dropdown.svelte  |  | Bar.svelte |
| (Auto-fit Grid)    |  | (<select> wrapper) |  | (Progress) |
+--------------------+  +--------------------+  +------------+
```

Sources:
- `Web/src/lib/components/Header.svelte` [Web/src/lib/components/Header.svelte:1-86]()
- `Web/src/lib/components/Masonry.svelte` [Web/src/lib/components/Masonry.svelte:1-110]()
- `Web/src/lib/components/Dropdown.svelte` [Web/src/lib/components/Dropdown.svelte:1-46]()
- `Web/src/lib/components/Bar.svelte` [Web/src/lib/components/Bar.svelte:1-73]()

### Component Inventory & Specifications

| Component Name | File Path | Key Props / State | Description |
| --- | --- | --- | --- |
| **Masonry** | `Web/src/lib/components/Masonry.svelte` | `gridGap`, `colWidth`, `children` | Responsive masonry layout container that calculates item bounds on mount and resize events [Web/src/lib/components/Masonry.svelte:6-10, 72-80](). |
| **Dropdown** | `Web/src/lib/components/Dropdown.svelte` | `options`, `selected`, `disabled`, `onchange` | Wraps a native HTML `<select>` element with a custom SVG dropdown indicator icon [Web/src/lib/components/Dropdown.svelte:21-34](). |
| **Bar** | `Web/src/lib/components/Bar.svelte` | `backgroundColor`, `animate`, `vertical`, `value`, `min`, `max`, `color`, `radius`, `children` | Progress or level indicator bar supporting horizontal/vertical fill and smooth CSS transitions [Web/src/lib/components/Bar.svelte:21-41](). |
| **Header** | `Web/src/lib/components/Header.svelte` | internal `drawerOpen` state | Top navigation bar containing a mobile menu trigger button, dynamic page title, and branding logo [Web/src/lib/components/Header.svelte:23-37](). |
| **Drawer** | `Web/src/lib/components/Drawer.svelte` | `open` (bindable) | Off-canvas sliding panel container controlled by the header menu toggle [Web/src/lib/components/Header.svelte:39-41](). |
| **Nav** | `Web/src/lib/components/Nav.svelte` | — | Sidebar/drawer navigation link list. |

Sources:
- `Web/src/lib/components/Masonry.svelte` [Web/src/lib/components/Masonry.svelte:1-110]()
- `Web/src/lib/components/Dropdown.svelte` [Web/src/lib/components/Dropdown.svelte:1-46]()
- `Web/src/lib/components/Bar.svelte` [Web/src/lib/components/Bar.svelte:1-73]()
- `Web/src/lib/components/Header.svelte` [Web/src/lib/components/Header.svelte:1-86]()

---

## Masonry Layout Implementation

The `Masonry` component [Web/src/lib/components/Masonry.svelte:1-110]() organizes child elements into a dense grid layout using CSS grid with row layout calculations.

```mermaid
graph TD
    A["onMount / Resize Event"] --> B["calcGrid()"]
    B --> C["Query gridTemplateColumns count"]
    C --> D["Measure child bounding client rects"]
    D --> E["Calculate vertical offset margins"]
    E --> F["Apply margin-top adjustments to wrap items"]
    
    subgraph "Sources"
    G["Web/src/lib/components/Masonry.svelte"]
    end
```

### Key Logic & Functions
- **`refreshLayout()`**: Evaluates column count from `gridTemplateColumns`, compares item heights against cached `data-h` attributes, and adjusts CSS `margin-top` properties on items starting from the second row to close vertical gaps [Web/src/lib/components/Masonry.svelte:24-53]().
- **`calcGrid()`**: Waits for DOM ticks via `tick()` before discovering child elements and triggering layout calculations [Web/src/lib/components/Masonry.svelte:55-70]().
- **`$effect`**: Automatically re-calculates the grid layout when the masonry container element mounts or updates [Web/src/lib/components/Masonry.svelte:82-86]().

Sources:
- `Web/src/lib/components/Masonry.svelte` [Web/src/lib/components/Masonry.svelte:24-86]()

---

## Server Hooks & Mocking Layer (`hooks.server.ts`)

During development and offline testing, `Web/src/hooks.server.ts` intercepts incoming SvelteKit requests and matches them against mock datasets for settings, statistics, and about endpoints.

```mermaid
graph TD
    A["Incoming HTTP Request (event.url.pathname)"] --> B{"Mock found for pathname?"}
    B -- Yes --> C{"Check HTTP Method (GET/POST)"}
    C -- POST --> D["Parse request JSON body"]
    D --> E["Execute mock handler function"]
    C -- GET --> F["Return mock response body (status 200)"]
    E --> F
    B -- No --> G["Pass request to SvelteKit resolve(event)"]

    subgraph "Sources"
    H["Web/src/hooks.server.ts"]
    end
```

### Hook Implementation Details
- Aggregates mock definitions from `about.server.ts`, `settings.server.ts`, and `stats.server.ts` [Web/src/hooks.server.ts:2-4]().
- Intercepts requests matching endpoint paths, extracts method-specific responses, handles JSON payloads for `POST` requests, and returns formatted JSON Responses [Web/src/hooks.server.ts:13-35]().
- Falls back to standard SvelteKit routing (`resolve(event)`) if no mock is registered for the given path [Web/src/hooks.server.ts:37]().

Sources:
- `Web/src/hooks.server.ts` [Web/src/hooks.server.ts:1-38]()

---

## Sources

- `Web/src/main.pcss` [Web/src/main.pcss:1-376]()
- `Web/src/hooks.server.ts` [Web/src/hooks.server.ts:1-38]()
- `Web/src/lib/components/Masonry.svelte` [Web/src/lib/components/Masonry.svelte:1-110]()
- `Web/src/lib/components/Dropdown.svelte` [Web/src/lib/components/Dropdown.svelte:1-46]()
- `Web/src/lib/components/Header.svelte` [Web/src/lib/components/Header.svelte:1-86]()
- `Web/src/lib/components/Bar.svelte` [Web/src/lib/components/Bar.svelte:1-73]()

---

# Page: Frontend Tooling

# Frontend Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Web/.gitignore](Web/.gitignore)
- [Web/.npmrc](Web/.npmrc)
- [Web/.nvmrc](Web/.nvmrc)
- [Web/.prettierignore](Web/.prettierignore)
- [Web/.prettierrc](Web/.prettierrc)
- [Web/README.md](Web/README.md)
- [Web/eslint.config.js](Web/eslint.config.js)
- [Web/package.json](Web/package.json)
- [Web/pnpm-lock.yaml](Web/pnpm-lock.yaml)
- [Web/postcss.config.js](Web/postcss.config.js)
- [Web/static/logo.svg](Web/static/logo.svg)
- [Web/svelte.config.js](Web/svelte.config.js)
- [Web/tsconfig.json](Web/tsconfig.json)
- [Web/vite.config.ts](Web/vite.config.ts)
- [bin2c.cmake](bin2c.cmake)
- [generate_littlefs.cmake](generate_littlefs.cmake)

</details>



## Purpose and Scope
This page details the frontend tooling infrastructure used to build, lint, format, and bundle the PiCCANTE single-page configuration web UI. It covers the configuration files for SvelteKit, Vite, PostCSS, ESLint, Prettier, and TypeScript, as well as the build-time bridge connecting frontend asset generation to the C/C++ firmware build via CMake and LittleFS image packing.

Sources: `Web/package.json:1-55](), [Web/svelte.config.js:1-47](), [Web/vite.config.ts:1-183]()`

---

## Build Pipeline & Firmware Asset Integration

The PiCCANTE build system integrates the Node.js/pnpm frontend toolchain directly into the CMake firmware build. When the frontend is built, compiled static assets are written to a designated output directory (`WEB_ASSET_OUT_DIR` or a fallback path), which is subsequently packed into a binary LittleFS filesystem image using `mklittlefs` and converted into a C byte array (`fs_data.c`) via `bin2c.cmake`. This byte array is linked into the compiled ELF binary under the `.littlefs_fs` section.

```mermaid
graph TD
    A["SvelteKit App Web/"] -->|"pnpm build"| B["copyBuildOutput() Web/vite.config.ts"]
    B -->|"Writes assets"| C["WEB_ASSET_OUT_DIR /build/fs_files/web"]
    C -->|"generate_littlefs_image()"| D["mklittlefs generate_littlefs.cmake"]
    D -->|"littlefs.bin"| E["bin2c.cmake"]
    E -->|"fs_data.c (.littlefs_fs)"| F["target_link_libraries() CMake"]
    
    classDef default stroke:#000,fill:none;
```
*Figure 1: Frontend build output ingestion pipeline into firmware storage.*

Sources: `Web/vite.config.ts:107-148](), [generate_littlefs.cmake:48-155](), [bin2c.cmake:1-29]()`

---

## SvelteKit and Vite Configuration

The frontend relies on Svelte 5 (with runes enabled) and SvelteKit configured with a static adapter (`@sveltejs/adapter-static`) for client-side execution on the Pico W embedded HTTP server.

### SvelteKit Configuration (`svelte.config.js`)
* **Adapter**: Uses `adapter-static` wrapped with `sveltekit-html-minifier` for precompressed static file generation `[Web/svelte.config.js:26-30]()`.
* **Bundle Strategy**: Forces `bundleStrategy: 'single'` to reduce fragment overhead and minimize filesystem inode usage on LittleFS `[Web/svelte.config.js:35-37]()`.
* **Path Aliases**: Sets up convenient directory mapping for `$` (`src`), `$components`, `$assets`, and `$mocks` `[Web/svelte.config.js:38-44]()`.
* **Compiler Options**: Enables modern runes (`runes: true`, `modernAst: true`) and custom CSS hashing `[Web/svelte.config.js:11-20]()`.

### Vite Plugin Architecture (`vite.config.ts`)
Vite orchestrates the build process with custom plugins handling compression, minification, and asset synchronization:

```mermaid
graph TD
    subgraph ViteBuild["Vite Build Pipeline (Web/vite.config.ts)"]
        V1["sveltekit()"] --> V2["unplugin-icons & svg()"]
        V2 --> V3["minifyHtmlPlugin()"]
        V3 --> V4["removeUncompressed()"]
        V4 --> V5["bundleAnalyzer()"]
        V5 --> V6["copyBuildOutput()"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 2: Vite plugin execution sequence during bundle generation.*

* **`copyBuildOutput()`**: A custom plugin executed during `closeBundle()` that reads `WEB_ASSET_OUT_DIR` environment variable (falling back to `../build/fs_files/web`), cleans the destination, and recursively copies compiled assets `[Web/vite.config.ts:107-148]()`.
* **`minifyHtmlPlugin()`**: Post-processes generated `.html` files using `html-minifier-terser` `[Web/vite.config.ts:81-105]()`.
* **`removeUncompressed()`**: Strips uncompressed assets if compressed variants are smaller, optimizing embedded storage space `[Web/vite.config.ts:20-55]()`.

Sources: `Web/svelte.config.js:1-47](), [Web/vite.config.ts:1-183]()`

---

## PostCSS and Styling Toolchain

Styling is processed via PostCSS using advanced modern CSS features.

* **`postcss.config.js`**: Configured with `postcss-preset-env` (stage 3 with `nesting-rules` enabled) and `cssnano` (advanced preset) to minimize CSS payload size for constrained embedded delivery `[Web/postcss.config.js:1-18]()`.

Sources: `Web/postcss.config.js:1-18]()`

---

## Linting, Formatting, and Type Checking

Code quality and style enforcement are handled via ESLint flat config, Prettier, and TypeScript compiler checks.

* **`eslint.config.js`**: Integrates `@eslint/js`, `typescript-eslint`, `eslint-plugin-svelte`, and `@stylistic/eslint-plugin` rules. It enforces explicit member accessibility, strict null/type checks, and unified semicolon/quote rules `[Web/eslint.config.js:1-188]()`.
* **NPM Scripts (`package.json`)**:
  * `pnpm dev`: Starts the local Vite development server `[Web/package.json:7]()`.
  * `pnpm build`: Generates the production static bundle `[Web/package.json:8]()`.
  * `pnpm check`: Runs SvelteKit synchronization and `svelte-check` against `tsconfig.json` `[Web/package.json:11]()`.
  * `pnpm lint`: Executes ESLint and Prettier check passes `[Web/package.json:13]()`.

Sources: `[Web/eslint.config.js:1-188](), [Web/package.json:1-55]()`

---

# Page: Build System & Tooling

# Build System & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/PR_check.yml](.github/workflows/PR_check.yml)
- [.github/workflows/build_base.yml](.github/workflows/build_base.yml)
- [.github/workflows/generate-changelog.yml](.github/workflows/generate-changelog.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/snapshots.yml](.github/workflows/snapshots.yml)
- [CMakeLists.txt](CMakeLists.txt)

</details>



## Purpose and Scope
This page provides a high-level overview of the CMake-driven build system, external submodules, development environment setup, and CI/CD pipelines used in PiCCANTE. The build configuration targets both Raspberry Pi Pico (`rp2040`) and Pico 2 (`rp2350-arm-s`) platforms, handling multi-board compilation matrices, conditional WiFi asset inclusion, compile definitions, and release packaging.

For deep technical specifics, consult the respective child pages:
- [CMake Configuration & Options](#8.1)
- [Filesystem Image Generation](#8.2)
- [External Dependencies & USB Config](#8.3)
- [CI/CD & Contributing](#8.4)

***

## Build System Architecture
The build setup centers around CMake and the Raspberry Pi Pico SDK, orchestrating target executables, compile definitions, and source filtering based on hardware capabilities (such as detecting `pico_w` or `pico2_w` variants).

Title: Build System Target Mapping
```mermaid
graph TD
    subgraph "Configuration Files"
        CMake["CMakeLists.txt"]
        Ver["version.cmake"]
        SdkImport["pico_sdk_import.cmake"]
    end
    subgraph "Compilation Targets"
        Target["PiCCANTE (add_executable)"]
        SrcFiles["src/*.cpp / src/*.c"]
    end
    CMake -->|includes| Ver
    CMake -->|invokes| SdkImport
    CMake -->|scans and filters| SrcFiles
    SrcFiles -->|linked to| Target
```
Sources: `CMakeLists.txt:1-65`, `CMakeLists.txt:172-200`

***

## 8.1 CMake Configuration & Options
The root configuration parses environment variables and sets sensible defaults for board types, hardware platforms, CAN transceiver GPIO pins, and queue parameters. It supports conditional compilation flags such as `PICO_BOARD`, `PICO_PLATFORM`, and `WIFI_ENABLED`.

For configuration parameters, pin definitions, and SDK integration details, see [CMake Configuration & Options](#8.1).

Sources: `CMakeLists.txt:30-167`

***

## 8.2 Filesystem Image Generation
PiCCANTE embeds static assets (such as the SvelteKit web frontend and default system files) into a LittleFS flash region. The build system integrates image generation tools to pack filesystem contents into binary formats compatible with the Pico flash layout.

For details on LittleFS image generation scripts and flash partitioning, see [Filesystem Image Generation](#8.2).

Sources: `CMakeLists.txt:172-200`

***

## 8.3 External Dependencies & USB Config
External libraries—including `can2040`, `tinyusb`, `FreeRTOS-Kernel`, `littlefs`, `pico-extras`, and `FreeRTOS-FAT-CLI`—are managed as Git submodules inside the `ext/` directory. USB stack behavior and descriptors are configured via custom TinyUSB headers and integration hooks.

For submodule paths, TinyUSB configuration options, and USB descriptor setups, see [External Dependencies & USB Config](#8.3).

Sources: `CMakeLists.txt:44-55`

***

## 8.4 CI/CD & Contributing
Continuous integration and release workflows are driven by GitHub Actions. These workflows handle automated PR checks, matrix builds across multiple board targets (`pico`, `pico_w`, `pico2`, `pico2_w`), snapshot generation, automated changelog compilation from commit footers, and release asset tagging.

Title: CI/CD Workflow Architecture
```mermaid
graph TD
    subgraph "GitHub Workflows"
        PR["PR_check.yml"]
        Snap["snapshots.yml"]
        Rel["release.yml"]
        Base["build_base.yml"]
        Changelog["generate-changelog.yml"]
    end
    subgraph "Artifacts & Releases"
        Binaries["PiCCANTE-*.uf2 / .elf"]
        GitHubRelease["GitHub Pre-Release / Release"]
    end
    PR -->|calls| Base
    Snap -->|calls| Base
    Rel -->|calls| Base
    Snap -->|calls| Changelog
    Rel -->|calls| Changelog
    Base -->|produces| Binaries
    Binaries -->|packaged into| GitHubRelease
    Changelog -->|attaches notes to| GitHubRelease
```
For CI workflows, formatting guidelines, and contribution instructions, see [CI/CD & Contributing](#8.4).

Sources: `.github/workflows/release.yml:1-30`, `.github/workflows/snapshots.yml:1-27`, `.github/workflows/build_base.yml:55-68`, `.github/workflows/generate-changelog.yml:1-25`

---

# Page: CMake Configuration & Options

# CMake Configuration & Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [pico_sdk_import.cmake](pico_sdk_import.cmake)
- [version.cmake](version.cmake)

</details>



## Purpose & Scope
This section details the build configuration and compile-time options for the PiCCANTE firmware, driven by CMake (`CMakeLists.txt`) [CMakeLists.txt:1-227](). It covers platform and board selection, git-based versioning (`version.cmake`) [version.cmake:1-50](), SDK imports (`pico_sdk_import.cmake`) [pico_sdk_import.cmake:1-121](), hardware pin/queue definitions, conditional Wi-Fi compilation, and target optimization flags.

---

## 1. Board, Platform & SDK Initialization
The build system targets the Raspberry Pi Pico SDK and supports multiple hardware targets (RP2040 and RP2350 platforms, including Pico W variants) [CMakeLists.txt:30-42]. 

- **Board Selection**: If `PICO_BOARD` is not defined in the environment, it defaults to `pico2_w` [CMakeLists.txt:30-35].
- **Platform Selection**: If `PICO_PLATFORM` is unset, it defaults to `rp2350-arm-s` [CMakeLists.txt:37-42].
- **Pico SDK Import**: The script includes `pico_sdk_import.cmake` [CMakeLists.txt:51-52], which checks `PICO_SDK_PATH` or automatically fetches the SDK from GitHub via `FetchContent` if configured [pico_sdk_import.cmake:28-107].

```mermaid
graph TD
    A["Environment Check"] --> B{{"PICO_BOARD defined?"}}
    B -- No --> C["Default to pico2_w"]
    B -- Yes --> D["Use PICO_BOARD"]
    A --> E{{"PICO_PLATFORM defined?"}}
    E -- No --> D2["Default to rp2350-arm-s"]
    E -- Yes --> F["Use PICO_PLATFORM"]
    C & D & D2 & F --> G["include(pico_sdk_import.cmake)"]
    G --> H["pico_sdk_init()"]

    sub-graph Sources
        style A fill:none
    end
```
**Sources:** `CMakeLists.txt` [CMakeLists.txt:30-53], `pico_sdk_import.cmake` [CMakeLists.txt:28-121]

---

## 2. Version Management (`version.cmake`)
The versioning subsystem extracts semantic version metadata from Git tags during the CMake configuration step [version.cmake:1-50].

- **`get_version_from_git()`**: Executes `git describe --tags` to find matching version tags [version.cmake:1-9].
- **Fallback Logic**: If git tags are unavailable, it counts total commits (`git rev-list --count HEAD`) and retrieves the short commit hash (`git rev-parse --short HEAD`) to construct a pre-release version string (`v0.0.0-count-hash`) [version.cmake:12-34].
- **Regex Extraction**: Parses the version string to populate parent scope variables `VERSION_MAJOR`, `VERSION_MINOR`, and `VERSION_PATCH` [version.cmake:39-49], which are injected into the compiler definitions [CMakeLists.txt:66-71].

```mermaid
graph TD
    A["get_version_from_git()"] --> B["git describe --tags"]
    B -- "Match found" --> C["Extract Major, Minor, Patch"]
    B -- "No match / Error" --> D["git rev-list --count HEAD"]
    D --> E["git rev-parse --short HEAD"]
    E --> F["Generate v0.0.0-count-hash"]
    C & F --> G["Set Parent Scope Variables"]

    sub-graph Sources
        style A fill:none
    end
```
**Sources:** `version.cmake` [version.cmake:1-50], `CMakeLists.txt` [CMakeLists.txt:16-18,66-71]

---

## 3. Compile Definitions & Hardware Pin Assignments
CMake processes environment variables to configure CAN controllers, buffer queues, idle timeouts, and pin mappings. Defaults are assigned based on whether an RP2040 or RP2350 (`rp2350-arm-s`) platform is targeted [CMakeLists.txt:73-167].

| Configuration Parameter | Environment Variable | Default (RP2350 / RP2040) | Description |
| :--- | :--- | :--- | :--- |
| `NUM_CAN_BUSSES` | `PICCANTE_NUM_CAN_BUSSES` | `3` (RP2350) / `2` (RP2040) | Number of active CAN bus interfaces [CMakeLists.txt:84-92] |
| `CAN0_RX_PIN` / `TX_PIN` | `PICCANTE_CAN0_RX_PIN` / `TX_PIN` | `4` / `5` | GPIO pins for CAN channel 0 [CMakeLists.txt:94-102] |
| `CAN1_RX_PIN` / `TX_PIN` | `PICCANTE_CAN1_RX_PIN` / `TX_PIN` | `7` / `8` | GPIO pins for CAN channel 1 [CMakeLists.txt:104-112] |
| `CAN2_RX_PIN` / `TX_PIN` | `PICCANTE_CAN2_RX_PIN` / `TX_PIN` | `10` / `11` | GPIO pins for CAN channel 2 [CMakeLists.txt:114-122] |
| `CAN_QUEUE_SIZE` | `PICCANTE_CAN_QUEUE_SIZE` | `64` | Frame queue capacity per bus [CMakeLists.txt:129-132] |
| `UART_SPEED` | `PICCANTE_UART_SPEED` | `115200` | Default debug/serial baud rate [CMakeLists.txt:134-137] |

### Conditional Wi-Fi Source Filtering
If the selected `PICO_BOARD` contains `w` (indicating Wi-Fi capability like `pico2_w`), `WIFI_ENABLED=1` is added to compile definitions [CMakeLists.txt:179-183]. Otherwise, all files matching `src/wifi/` are excluded from the source file list (`srcFiles`) [CMakeLists.txt:185-195].

**Sources:** `CMakeLists.txt` [CMakeLists.txt:73-195]

---

## 4. Build Flags, Optimization & Linkage
The build type controls compiler optimization levels and debugging symbols [CMakeLists.txt:205-210]:

- **Debug Builds**: Enabled via `PICO_DEBUG` environment variable or `CMAKE_BUILD_TYPE=Debug`. Applies `-Wall -Wextra -Og -DDEBUG` along with deoptimized debug flags (`PICO_DEOPTIMIZED_DEBUG 1`) [CMakeLists.txt:205-207].
- **Release Builds**: Defaults to `-Wall -Wextra -O3` [CMakeLists.txt:208-210].
- **Linker Options**: `-Xlinker --print-memory-usage` is passed to output flash and RAM utilization statistics post-link [CMakeLists.txt:212].
- **Library Linkage**: Links `pico_stdlib` [CMakeLists.txt:223-224] and integrates the `can2040` PIO driver submodule [CMakeLists.txt:227].

**Sources:** `CMakeLists.txt` [CMakeLists.txt:205-227]

---

# Page: Filesystem Image Generation

# Filesystem Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Web/vite.config.ts](Web/vite.config.ts)
- [bin2c.cmake](bin2c.cmake)
- [flash_region.template.ld](flash_region.template.ld)
- [fs_end_flash.ld](fs_end_flash.ld)
- [fs_files/wifi_data](fs_files/wifi_data)
- [generate_littlefs.cmake](generate_littlefs.cmake)
- [src/fs/littlefs_driver.cpp](src/fs/littlefs_driver.cpp)
- [src/fs/littlefs_driver.hpp](src/fs/littlefs_driver.hpp)
- [src/outstream/stream.hpp](src/outstream/stream.hpp)

</details>



## Purpose and Scope
This page details the build-time generation, linker layout, and runtime mounting of the LittleFS filesystem used in PiCCANTE. The filesystem embeds static web assets and default configuration files (such as Wi-Fi credentials) directly into the microcontroller's flash memory partition during the CMake build process, and mounts it at runtime via a custom hardware-backed block device driver.

---

## 1. Build-Time Generation Pipeline (`generate_littlefs.cmake` & `bin2c.cmake`)

The filesystem packaging workflow is driven by `generate_littlefs.cmake` and helper script `bin2c.cmake`. 

1. **Tool Acquisition**: `download_mklittlefs()` inspects the host platform (`WIN32`, `APPLE`, or Linux architecture via `uname -m`) and downloads the appropriate version of the `mklittlefs` utility from the `earlephilhower/mklittlefs` GitHub releases (`generate_littlefs.cmake:1-46`).
2. **Local Overrides**: `generate_littlefs_image()` checks if a local override directory (`${FS_DIR}.local`) exists. If found, it takes precedence over the default `fs_files` folder (`generate_littlefs.cmake:58-64`).
3. **Image Compilation**: The `mklittlefs` binary packs the directory contents into a binary blob (`littlefs.bin`) of fixed size (`FS_SIZE`) (`generate_littlefs.cmake:121-127`).
4. **Binary-to-C Conversion**: `bin2c.cmake` reads `littlefs.bin`, strips trailing `0xff` padding bytes to conserve flash space, and generates a C source file (`fs_data.c`) defining `const unsigned char fs_data[]` inside the `.littlefs_fs` section (`bin2c.cmake:1-29`).
5. **Object Compilation**: The generated C file is compiled into an object library (`${TARGET}_fs_data`) with optimizations disabled (`-fno-lto -fno-builtin`) to guarantee that the linker preserves the section (`generate_littlefs.cmake:137-147`).

```mermaid
graph TD
    subgraph "CMake Build Stage"
        A[fs_files] -->|mklittlefs_binary| B["generate_littlefs_image()"]
        C[download_mklittlefs] -->|fetches| B
        B -->|littlefs.bin| D["bin2c.cmake"]
        D -->|fs_data.c| E["target_fs_data (OBJECT)"]
    end
    
    subgraph "Linker Stage"
        E -->|section .littlefs_fs| F[ELF_Binary]
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: `generate_littlefs.cmake:1-154`, `bin2c.cmake:1-29`*

---

## 2. Linker Integration & Flash Layout

The flash memory is divided between application code and the LittleFS partition using template linker files.

- `flash_region.template.ld` defines the `FLASH` and `LITTLEFS` memory regions based on total flash size and configured LittleFS size in kilobytes (`flash_region.template.ld:1-2`).
- `fs_end_flash.ld` places the `.littlefs_fs` input section into the `LITTLEFS` memory region and exports symbols `__filesystem_start` and `__filesystem_end` (`fs_end_flash.ld:1-15`).

```mermaid
graph LR
    subgraph "Flash Memory Map"
        R1["FLASH (rx) \n ORIGIN: 0x10000000"] --> R2["LITTLEFS (r) \n ORIGIN: End of Flash - Size"]
    end
    
    subgraph "Linker Symbols"
        S1["__filesystem_start"] -.-> R2
        S2["__filesystem_end"] -.-> R2
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: `flash_region.template.ld:1-2`, `fs_end_flash.ld:1-15`*

---

## 3. Runtime Mounting & Driver (`littlefs_driver.cpp`)

At runtime, LittleFS interacts with the RP2040/RP2350 flash controller via callbacks defined in `src/fs/littlefs_driver.cpp`.

- **Context & Symbols**: The configuration `lfs_config cfg` points `context` to the linker symbol `__filesystem_start` (`src/fs/littlefs_driver.cpp:35-37, 147-162`).
- **Thread Safety**: Access to flash operations is guarded by a FreeRTOS mutex (`flash_mutex`), managed through `lock()` and `unlock()` callbacks (`src/fs/littlefs_driver.cpp:49-56, 131-143`).
- **Safe Execution**: Flash programming and erasing utilize Pico SDK's `flash_safe_execute()` wrapper (`flash_program_wrapper` and `flash_erase_wrapper`) to prevent cache and core conflict issues during XIP (Execute In Place) operations (`src/fs/littlefs_driver.cpp:77-126`).
- **Mount & Format**: `init()` attempts to mount LittleFS via `lfs_mount(&lfs, &cfg)`. If mounting fails due to corruption or uninitialized sectors, it formats the partition via `lfs_format(&lfs, &cfg)` and remounts (`src/fs/littlefs_driver.cpp:168-188`).

```mermaid
graph TD
    subgraph "Runtime Initialization"
        I["piccante::fs::init()"] --> M1{"lfs_mount()"}
        M1 -- Success --> OK[Mounted]
        M1 -- Fail --> F["lfs_format()"]
        F --> M2["lfs_mount()"]
    end

    subgraph "Flash Operations"
        O1[flash_prog] --> SE1["flash_safe_execute()"]
        O2[flash_erase] --> SE2["flash_safe_execute()"]
        SE1 --> W1["flash_program_wrapper()"]
        SE2 --> W2["flash_erase_wrapper()"]
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: `src/fs/littlefs_driver.cpp:35-188`*

---

# Page: External Dependencies & USB Config

# External Dependencies & USB Config

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.gitmodules](.gitmodules)
- [.vscode/c_cpp_properties.json](.vscode/c_cpp_properties.json)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/settings.json](.vscode/settings.json)
- [src/config/FreeRTOSConfig.h](src/config/FreeRTOSConfig.h)
- [src/config/FreeRTOSFATConfig.h](src/config/FreeRTOSFATConfig.h)
- [src/config/sd_config.c](src/config/sd_config.c)
- [src/config/tusb_config.h](src/config/tusb_config.h)
- [src/sd_card/sd_card.cpp](src/sd_card/sd_card.cpp)
- [src/sd_card/sd_card.hpp](src/sd_card/sd_card.hpp)
- [src/usb/usb_descriptors.c](src/usb/usb_descriptors.c)
- [src/usb/usb_descriptors.h](src/usb/usb_descriptors.h)

</details>



This page details the external submodules integrated into PiCCANTE under the `ext/` directory, the TinyUSB stack configuration, custom USB descriptors, and the SD card subsystem utilizing FreeRTOS-FAT.

---

## 1. External Submodules (`ext/`)

PiCCANTE manages external libraries and kernel dependencies as Git submodules anchored within the `ext/` directory. These are compiled directly into the firmware image via CMake.

| Submodule Path | Repository / Purpose |
| -------------- | -------------------- |
| `ext/FreeRTOS-Kernel` | FreeRTOS real-time operating system kernel (`.gitmodules`) |
| `ext/can2040` | PIO-based CAN controller driver (`.gitmodules`) |
| `ext/littlefs` | Embedded flash filesystem (`.gitmodules`) |
| `ext/tinyusb` | USB stack implementation (`.gitmodules`) |
| `ext/pico-extras` | Raspberry Pi Pico extra libraries (`.gitmodules`) |
| `ext/FreeRTOS-FAT-CLI` | FAT filesystem and SD card support utilities (`.gitmodules`) |

Sources: [.gitmodules:1-18]()

---

## 2. TinyUSB Configuration (`tusb_config.h`)

The USB device stack is configured via `src/config/tusb_config.h`. It links TinyUSB directly with the FreeRTOS task scheduler and dynamically scales the number of USB Communication Device Class (CDC) interfaces based on active CAN buses.

```c
#define CFG_TUSB_OS OPT_OS_FREERTOS
#define CFG_TUD_ENABLED (1)
#define CFG_TUD_CDC ((piccanteNUM_CAN_BUSSES + 1))
#define CFG_TUD_CDC_RX_BUFSIZE (64)
#define CFG_TUD_CDC_TX_BUFSIZE (64)
#define CFG_TUD_CDC_EP_BUFSIZE (64)
#define CFG_TUD_ENDPOINT0_SIZE (64)
```

Sources: [src/config/tusb_config.h:27-52]()

---

## 3. USB Descriptors & Endpoints

USB device characteristics, vendor/product IDs, interface numbers, and endpoints are defined in `src/usb/usb_descriptors.c`. 

### Device & Vendor IDs
PiCCANTE presents itself under the Raspberry Pi USB Vendor ID (`0x2E8A`), with Product IDs dynamically assigned depending on the target RP2040 (`0x000A`) or RP2350 (`0x000B` / `0x0009`) platform.

### Configuration Descriptors & Endpoints
The device configuration descriptor supports multiple CDC interfaces (one per CAN bus plus an extra interface for logging or CLI interactions). Endpoints are explicitly allocated for control notifications (`_NOTIF`), bulk-out (`_OUT`), and bulk-in (`_IN`) transfers.

```c
#define EPNUM_CDC_0_NOTIF 0x81
#define EPNUM_CDC_0_OUT 0x02
#define EPNUM_CDC_0_IN  0x82

#define EPNUM_CDC_1_NOTIF 0x84
#define EPNUM_CDC_1_OUT 0x05
#define EPNUM_CDC_1_IN  0x85
```

Sources: [src/usb/usb_descriptors.c:30-105]()

### Diagram: USB Descriptor & Stack Mapping

```mermaid
graph TD
    subgraph "Host OS"
        OS["USB Host / Driver"]
    end

    subgraph "Firmware Code Entity Space"
        DD["desc_device src/usb/usb_descriptors.c"] -->|Descriptors| TUSB["TinyUSB Stack ext/tinyusb"]
        CFG["desc_fs_configuration_max src/usb/usb_descriptors.c"] -->|Endpoints| TUSB
        TCFG["tusb_config.h CFG_TUD_CDC"] -->|Interface Count| TUSB
    end

    OS <-->|Control & Bulk Transfers| TUSB

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [src/config/tusb_config.h:27-44](), [src/usb/usb_descriptors.c:44-130]()

---

## 4. SD Card Subsystem & FreeRTOS-FAT

SD card storage and FAT filesystem access are implemented using `ext/FreeRTOS-FAT-CLI` primitives and wrapped inside the `piccante::sd` namespace (`src/sd_card/sd_card.cpp`).

### SPI Hardware Configuration (`sd_config.c`)
The SD card communicates over hardware SPI (`spi0`) configured with specific GPIO pins for Serial Clock, MOSI, MISO, and Slave Select.

```c
static spi_t spi = {
    .hw_inst = spi0,
    .sck_gpio = 18,
    .mosi_gpio = 19,
    .miso_gpio = 16,
    .baud_rate = 12 * 1000 * 1000
};

static sd_spi_if_t spi_if = {
    .spi = &spi,
    .ss_gpio = 17
};

static sd_card_t sd_card = {
    .device_name = "sd0",
    .mount_point = "/sd0",
    .type = SD_IF_SPI,
    .spi_if_p = &spi_if
};
```

Sources: [src/config/sd_config.c:38-61]()

### Filesystem Operations (`sd_card.hpp`)
The wrapper exposes standard file operations backed by FreeRTOS-FAT (`FF_FILE`):

* `mount()` / `unmount()`: Initializes and mounts `sd0` to `/sd0` [src/sd_card/sd_card.cpp:38-69]()
* `open_file()`: Opens files relative to `/sd0` using `ff_fopen()` [src/sd_card/sd_card.cpp:78-89]()
* `read_file()` / `write_file()`: Stream data buffers using `FF_Read` and `FF_Write` [src/sd_card/sd_card.cpp:101-140]()

### FreeRTOS-FAT Configuration (`FreeRTOSFATConfig.h`)
Key configuration flags define little-endian byte ordering, removable media support, and inline memory access:

```c
#define ffconfigBYTE_ORDER pdFREERTOS_LITTLE_ENDIAN
#define ffconfigREMOVABLE_MEDIA 1
#define ffconfigINLINE_MEMORY_ACCESS 1
#define ffconfigHAS_CWD 1
```

Sources: [src/config/FreeRTOSFATConfig.h:5-13]()

### Diagram: SD Card Lifecycle and I/O Data Flow

```mermaid
sequenceDiagram
    participant App as "Application Layer"
    participant SD as "piccante::sd namespace"
    participant FAT as "FreeRTOS-FAT"
    participant HW as "spi0 / Hardware"

    App->>SD: mount()
    SD->>FAT: FF_SDDiskInit("sd0")
    FAT->>HW: SPI Initialization
    FAT-->>SD: FF_Disk_t* disk
    SD->>FAT: FF_SDDiskMount(disk)
    FAT-->>SD: Mount Success
    
    App->>SD: open_file("log.txt", "w")
    SD->>FAT: ff_fopen("/sd0/log.txt", "w")
    FAT-->>SD: FF_FILE* file
    
    App->>SD: write_file(file, data)
    SD->>FAT: FF_Write(file, ...)
    FAT->>HW: SPI Block Transfers
    
    App->>SD: close_file(file)
    SD->>FAT: ff_fclose(file)
```

Sources: [src/sd_card/sd_card.cpp:38-140](), [src/config/sd_config.c:38-61]()

---
Sources: [.gitmodules:1-18](), [src/config/tusb_config.h:27-52](), [src/usb/usb_descriptors.c:30-130](), [src/sd_card/sd_card.cpp:38-140](), [src/config/sd_config.c:38-61](), [src/config/FreeRTOSFATConfig.h:5-13]()

---

# Page: CI/CD & Contributing

# CI/CD & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/documentation.md](.github/ISSUE_TEMPLATE/documentation.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/PR_check.yml](.github/workflows/PR_check.yml)
- [.github/workflows/build_base.yml](.github/workflows/build_base.yml)
- [.github/workflows/generate-changelog.yml](.github/workflows/generate-changelog.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/snapshots.yml](.github/workflows/snapshots.yml)
- [.vscode/cmake-kits.json](.vscode/cmake-kits.json)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE.txt](LICENSE.txt)

</details>



## Purpose and Scope
This page details the continuous integration and continuous deployment (CI/CD) pipelines, automated changelog generation, code quality standards (`.clang-tidy`), issue/PR governance templates, contributor code of conduct, and local development configurations (VSCode tasks) for the PiCCANTE project. 

Sources: [/.github/workflows/release.yml](), [/.github/workflows/snapshots.yml](), [/.vscode/tasks.json]()

---

## GitHub Actions CI/CD Workflows
The project's automation is driven by GitHub Actions workflows located in `.github/workflows/`. These workflows handle pull request validation, automated snapshot builds on `main`, tagged official releases, and shared matrix compilation across all targeted hardware configurations (`pico`, `pico_w`, `pico2`, `pico2_w`).

```mermaid
graph TD
    subgraph "Triggers"
        PR["Pull Request to main\nPR_check.yml"]
        PushMain["Push to main\nsnapshots.yml"]
        PushTag["Tag Push v*.*.* \nrelease.yml"]
    end

    subgraph "Shared Build Base"
        Setup["setup\nbuild_base.yml:22-54"]
        MatrixBuild["build matrix\nbuild_base.yml:55-128"]
    end

    subgraph "Artifacts & Actions"
        PRChk["Run Compiler Checks\nPR_check.yml:15-19"]
        Snap["Generate Changelog & Pre-Release\nsnapshots.yml:21-113"]
        Rel["Generate Changelog & GitHub Release\nrelease.yml:23-109"]
    end

    PR --> PRChk
    PushMain --> Snap
    PushTag --> Rel
    PRChk -.-> Setup
    Snap -.-> Setup
    Rel -.-> Setup
    Setup --> MatrixBuild
    MatrixBuild --> PRChk
    MatrixBuild --> Snap
    MatrixBuild --> Rel
```
*Figure 1: GitHub Actions CI/CD pipeline hierarchy bridging workflow files to matrix compilation jobs.*

The central build logic resides in `build_base.yml`, which defines a caching layer for the Raspberry Pi Pico SDK (`raspberrypi/pico-sdk` at ref `2.1.1`) and builds across a 4-board matrix (`pico`, `pico_w`, `pico2`, `pico2_w`) using the Arm GNU Toolchain (`14.2.Rel1`) [.github/workflows/build_base.yml:55-65]().

Sources: [/.github/workflows/PR_check.yml](), [/.github/workflows/snapshots.yml](), [/.github/workflows/release.yml](), [/.github/workflows/build_base.yml]()

---

## Changelog Generation & Release Automation
When commits land on `main` or tags match `v*.*.*`, the changelog generation workflow parses commit history looking for a structured `Changelog:` footer in commit bodies [.github/workflows/generate-changelog.yml:66-86]().

```mermaid
graph TD
    GitLog["git log --pretty=format\ngenerate-changelog.yml:66"] --> ParseBody["Extract commit_body\ngenerate-changelog.yml:69"]
    ParseBody --> CheckFooter{"Has Changelog footer?\ngenerate-changelog.yml:72"}
    CheckFooter -- "Yes" --> ExtractType["Extract type: feature | fix | misc\ngenerate-changelog.yml:74"]
    ExtractType --> GroupSections["Group by category\ngenerate-changelog.yml:90-92"]
    GroupSections --> OutputMarkdown["Generate Markdown Sections\ngenerate-changelog.yml:95-123"]
    OutputMarkdown --> ReleaseAction["softprops/action-gh-release\nrelease.yml:90"]
```
*Figure 2: Commit parsing and changelog generation data flow.*

### Changelog Footer Convention
Commits intended for release notes must include one of the following footers in their commit message:
* `Changelog: feature` — Added to the `### ✨ New Features` section.
* `Changelog: fix` — Added to the `### 🐛 Fixes` section.
* `Changelog: misc` — Added to the `### 🔧 Miscellaneous` section.

Sources: [/.github/workflows/generate-changelog.yml](), [/.github/workflows/release.yml](), [/.github/workflows/snapshots.yml]()

---

## Code Quality, Formatting & Linting
Static analysis and style consistency are enforced using Clang-Tidy. The project configuration disables overly restrictive or incompatible checks while focusing on safety, modern C++ patterns, and readability.

The `.clang-tidy` configuration explicitly excludes rules such as Abseil, Fuchsia, Google, and LLVM naming conventions, while tailoring identifier length parameters [.clang-tidy:1-24]():

```yaml
Checks: "*,
  -abseil-*,
  -altera-*,
  -android-*,
  -fuchsia-*,
  -google-*,
  -llvm*,
  -modernize-use-trailing-return-type,
  -zircon-*,
  -readability-else-after-return,
  -readability-static-accessed-through-instance,
  -readability-avoid-const-params-in-decls,
  -cppcoreguidelines-non-private-member-variables-in-classes,
  -misc-non-private-member-variables-in-classes"
CheckOptions:
  - key: readability-identifier-length.IgnoredVariableNames
    value: "x|y|z|it|id|v|s"
  - key: readability-identifier-length.IgnoredParameterNames
    value: "x|y|z|id|v|s"
```

Sources: [/.clang-tidy]()

---

## Issue and PR Templates & Governance
To maintain high contributions quality, the repository provides structured templates for issues and pull requests:

| Template Path | Purpose |
| :--- | :--- |
| `/.github/ISSUE_TEMPLATE/bug_report.md` | Structured bug reports capturing reproduction steps, environment, hardware (`RP2040`/`RP2350`, transceiver, firmware version). |
| `/.github/ISSUE_TEMPLATE/feature_request.md` | Feature proposals outlining problems, proposed solutions, and alternatives. |
| `/.github/ISSUE_TEMPLATE/documentation.md` | Documentation improvement requests. |
| `/.github/PULL_REQUEST_TEMPLATE.md` | PR checklist enforcing code style compliance, documentation updates, and test validation [.github/PULL_REQUEST_TEMPLATE.md:1-29](). |

### Code of Conduct
Community interactions are governed by the **Contributor Covenant Code of Conduct v2.1** (`CODE_OF_CONDUCT.md`), which outlines community standards, unacceptable behaviors, and an enforcement ladder ranging from private warnings to permanent bans [CODE_OF_CONDUCT.md:1-133]().

Sources: [/.github/ISSUE_TEMPLATE/bug_report.md](), [/.github/ISSUE_TEMPLATE/feature_request.md](), [/.github/ISSUE_TEMPLATE/documentation.md](), [/.github/PULL_REQUEST_TEMPLATE.md](), [CODE_OF_CONDUCT.md]()

---

## Local Development & VSCode Tasks
For developers working within Visual Studio Code, the workspace defines predefined build, run, and flash tasks inside `.vscode/tasks.json` [.vscode/tasks.json:1-58]().

| Task Label | Tool Executed | Arguments / Configuration |
| :--- | :--- | :--- |
| **Compile Project** | `ninja` | `-C ${workspaceFolder}/build` [.vscode/tasks.json:5-9]() |
| **Run Project** | `picotool` | `load ${command:raspberry-pi-pico.launchTargetPath} -fx` [.vscode/tasks.json:21-28]() |
| **Flash** | `openocd` | CMSIS-DAP interface configuration, target configuration, adapter speed `5000` [.vscode/tasks.json:39-51]() |

Sources: [/.vscode/tasks.json]()

---

# Page: Glossary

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