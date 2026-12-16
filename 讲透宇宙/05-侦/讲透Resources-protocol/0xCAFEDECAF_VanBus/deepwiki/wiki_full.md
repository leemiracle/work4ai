# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [library.json](library.json)
- [library.properties](library.properties)
- [src/VanBus.h](src/VanBus.h)
- [src/VanBusTx.h](src/VanBusTx.h)

</details>



## Purpose and Scope

The `VanBus` library provides a lightweight, high-performance solution for receiving and transmitting packets on the Vehicle Area Network (VAN) bus used in PSA (Peugeot, Citroën) vehicles [README.md:1-4] [library.json:1-4]. Designed specifically for Espressif ESP8266/ESP8285 and ESP32 microcontrollers [README.md:42], the library handles low-level bit-level timing, Manchester decoding, bit stuffing, and hardware interface interactions entirely in software via interrupt service routines (ISRs) and cycle-accurate polling.

For installation instructions, board configuration, and hardware wiring options (such as using MCP2551 or SN65HVD230 transceivers), see [Getting Started & Hardware Setup](#1.1). For details on the underlying 125 kbit/s VAN protocol, see [VAN Protocol Primer](#1.2). For release notes and versioning macros, see [Versioning and Release History](#1.3).

Sources: `README.md:1-4`, `README.md:42`, `library.json:1-4`

---

## High-Level Architecture

The library architecture is organized around a clean separation of concerns, exposing a unified public facade class `TVanBus` (`VanBus`) that delegates reception tasks to `VanBusRx` and transmission tasks to `VanBusTx` [src/VanBus.h:35-85] [src/VanBusTx.h:141].

```mermaid
graph TD
    UserSketch["User Application Sketch"] -->|Calls API| TVanBus["TVanBus facade (VanBus)\nsrc/VanBus.h"]
    TVanBus -->|Delegates Rx| VanBusRx["VanBusRx subsystem\nsrc/VanBusRx.h"]
    TVanBus -->|Delegates Tx| VanBusTx["VanBusTx subsystem\nsrc/VanBusTx.h"]
    VanBusRx -->|Buffers packets| RxQueue["TVanPacketRxQueue\nsrc/VanBusRx.h"]
    VanBusTx -->|Queues packets| TxQueue["TVanPacketTxQueue\nsrc/VanBusTx.h"]
    RxQueue -->|Stores descriptor| RxDesc["TVanPacketRxDesc\nsrc/VanBusRx.h"]
    TxQueue -->|Sends descriptor| TxDesc["TVanPacketTxDesc\nsrc/VanBusTx.h"]
```

### Core Components
- **`TVanBus`**: The primary interface facade declared in [src/VanBus.h:35-81]() and instantiated globally as `VanBus` [src/VanBus.h:85](). It provides unified wrappers for setup, statistics dumping, packet reception (`Receive`), and packet transmission (`SendPacket`, `SyncSendPacket`).
- **`VanBusRx`**: Manages packet reception, interrupt-driven bit sampling, Manchester decoding, CRC verification, and circular queue buffering.
- **`VanBusTx`**: Manages packet preparation, bit stuffing, collision detection via readback, and transmission scheduling through `TVanPacketTxQueue` [src/VanBusTx.h:77-139].

Sources: `src/VanBus.h:35-85`, `src/VanBusTx.h:77-141`

---

## Repository Layout

The repository is structured to separate source code, examples, hardware schematics, and package manifests:

```mermaid
graph TD
    Root["VanBus Root Directory"] --> Src["src/\nCore Library Code"]
    Root --> Examples["examples/\nExample Sketches"]
    Root --> Extras["extras/\nSchematics & IDE Scripts"]
    Root --> Manifests["Manifest Files\nlibrary.json / library.properties"]
    
    Src --> SrcFiles["VanBus.h, VanBusRx.h/cpp, VanBusTx.h/cpp, VanBusVersion.h"]
    Examples --> ExFiles["VanBusDump, PacketParser, DisplayNotifications, LiveWebPage"]
    Extras --> ExtraFiles["Schematics/ and Scripts/ArduinoIdeEnv"]
```

- **`src/`**: Contains the core C++ header and implementation files implementing packet parsing, queue management, CRC algorithms, and platform abstractions.
- **`examples/`**: Contains complete Arduino sketches demonstrating basic dumping, packet filtering, notification displays, and a full Web/WebSocket live dashboard.
- **`extras/`**: Houses hardware wiring diagrams (Fritzing/PNG schematics for MCP2551, SN65HVD230, and voltage dividers) as well as IDE environment helper scripts [README.md:44-110].
- **Manifests**: `library.json` and `library.properties` define package metadata for the Arduino Library Manager and PlatformIO registry [library.json:1-24] [library.properties:1-10].

Sources: `README.md:44-110`, `library.json:1-24`, `library.properties:1-10`, `src/VanBus.h:1-87`

---

## Child Pages

For more in-depth exploration of specific subsystems, consult the following child pages:

- [Getting Started & Hardware Setup](#1.1) — Installation via Arduino IDE/PlatformIO, board settings, wiring with MCP2551 / SN65HVD230 / voltage divider, RX/TX pin selection, and Wi-Fi disabling requirements.
- [VAN Protocol Primer](#1.2) — VAN bus electrical and protocol basics: 125 kbit/s, Enhanced Manchester coding, SOF, IDEN, command flags (EXT/RAK/R-W/RTR), data, CRC, EOD/EOF, IFS, ACK, and bus arbitration.
- [Versioning and Release History](#1.3) — Version macros defined in `VanBusVersion.h`, library manifests, release notes in `CHANGES.txt`, and syntax highlighting configuration via `keywords.txt`.

Sources: `README.md:1-119`, `library.json:1-24`

---

# Page: Getting Started & Hardware Setup

# Getting Started & Hardware Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [extras/Arduino IDE/Board settings ESP32.png](extras/Arduino IDE/Board settings ESP32.png)
- [extras/Arduino IDE/Board settings ESP8266.png](extras/Arduino IDE/Board settings ESP8266.png)
- [extras/Schematics/MCP2551 terminator resistors.jpg](extras/Schematics/MCP2551 terminator resistors.jpg)
- [extras/Schematics/SN65HVD230 terminator resistor.jpg](extras/Schematics/SN65HVD230 terminator resistor.jpg)
- [extras/Schematics/Schematic using MCP2551_bb.png](extras/Schematics/Schematic using MCP2551_bb.png)
- [extras/Schematics/Schematic using SN65HVD230_bb.png](extras/Schematics/Schematic using SN65HVD230_bb.png)
- [extras/Schematics/Schematic using voltage divider_bb.png](extras/Schematics/Schematic using voltage divider_bb.png)
- [extras/Schematics/Schematic with ESP32 using MCP2551_bb.png](extras/Schematics/Schematic with ESP32 using MCP2551_bb.png)
- [src/VanBusTx.h](src/VanBusTx.h)

</details>



## Purpose and Scope
This section covers the foundational steps required to install the `VanBus` library, configure target development boards (ESP8266 and ESP32), select and wire appropriate physical layer transceivers (MCP2551, SN65HVD230, or a resistor voltage divider), map RX/TX GPIO pins, and configure system constraints such as disabling Wi-Fi to ensure reliable real-time packet processing.

Sources: `README.md:30-117](), [src/VanBusTx.h:1-24]()`

---

## Installation via Arduino IDE and PlatformIO
The `VanBus` library can be integrated into development environments using either the Arduino IDE or PlatformIO.

- **Arduino IDE**: Search for `VanBus` in the built-in Arduino Library Manager, or download/clone the repository into your `Arduino/libraries/` directory.
- **PlatformIO**: Add `VanBus` to your `platformio.ini` dependencies list using its registry name or GitHub repository URL.

Sources: `README.md:7-18]()`

---

## Board Settings & Compilation Configuration
Due to the strict timing requirements of the Enhanced Manchester encoding and bit-banging routines executed by `VanBusRx` and `VanBusTx`, specific board configurations must be applied:

- **ESP8266**: CPU frequency should be set to 80 MHz or 160 MHz. Flash mode should match your hardware module (typically DIO/DOUT).
- **ESP32**: CPU frequency must be set to 240 MHz. Partition schemes and upload speeds follow standard development board profiles.

Sources: `README.md:42-43](), [extras/Arduino IDE/Board settings ESP32.png:1-3](), [extras/Arduino IDE/Board settings ESP8266.png:1-3]()`

---

## Hardware Wiring and Transceiver Options
The PSA VAN bus (comfort network) is accessible on pins 2 and 3 of ISO block "A" of the vehicle's head unit. Three primary physical connection methods are supported:

```
[Vehicle VAN Bus] ---> [Transceiver / Divider] ---> [ESP8266 / ESP32 GPIO]
```

### 1. MCP2551 Transceiver (5V Logic)
* Requires a 5V to 3.3V logic level converter for the receiver (`CRX` / `RXD`) and transmitter (`CTX` / `TXD`) pins.
* **Important Note**: Factory-fitted termination resistors (such as R3 and R4, 2x 100 Ohm) on standard CAN modules are intended for CAN networks and must be unsoldered/removed to prevent disrupting the VAN bus [README.md:71-76]().
* **Polarity**: Connect `CANH` to `VAN BAR` (DATA B) and `CANL` to `VAN` (DATA) [README.md:77-78]().

### 2. SN65HVD230 Transceiver (3.3V Logic)
* Operates directly on 3.3V logic, allowing direct connection to ESP8266/ESP32 GPIO pins without a level shifter.
* **Important Note**: Remove the onboard 120 Ohm termination resistor (R2) as it is unnecessary and can cause bus malfunctions [README.md:95-100]().
* **Polarity**: Connect `CANH` to `VAN BAR` (DATA B) and `CANL` to `VAN` (DATA) [README.md:101-102]().

### 3. Voltage Divider (Receive-Only)
* Uses two 4.7 kOhm resistors forming a 1:2 voltage divider to clamp the VAN DATA line to ground [README.md:106-108]().
* Recommended exclusively for ESP8266 boards; ESP32 boards typically experience high bit-error rates with this passive topology [README.md:112-114]().

Sources: `README.md:44-117]()`

---

## Architecture to Hardware Mapping

The following diagram illustrates how physical bus lines and transceivers interface with the microcontroller pins and map to the library's software initialization functions (`TVanPacketTxQueue::Setup` and reception handlers).

```mermaid
graph TD
    subgraph "Physical Bus Layer"
        A["VAN_BAR_DATA_B"] --> C
        B["VAN_DATA"] --> C
    end

    subgraph "Transceiver Hardware"
        C["MCP2551 / SN65HVD230"] -->|Level Shifter / Direct| D["ESP8266 / ESP32 GPIO"]
    end

    subgraph "Code Entity Space"
        D --> E["PinRx (TheRxPin)"]
        D --> F["PinTx (TheTxPin)"]
        E --> G["VanBusRx.Setup()"]
        F --> H["VanBusTx.Setup()"]
    end
```

Sources: `[README.md:50-105](), [src/VanBusTx.h:15-18]()`

---

## RX/TX Pin Selection & Wi-Fi Disabling Requirement

### Pin Selection
GPIO pins must support external interrupts for the reception subsystem (`VanBusRx`). Avoid pins with fixed strapping resistors or built-in LED sinks that interfere with signal edges.

### Wi-Fi Disabling Requirement
The VAN bus protocol operates at 125 kbit/s with tight bit-timing margins. 
* **Critical Constraint**: Wi-Fi must be disabled (`WiFi.mode(WIFI_OFF)`) or restricted in applications parsing or generating VAN packets. The ESP8266/ESP32 Wi-Fi stack periodically halts CPU execution to handle radio calibration and beacon management, which introduces jitter that corrupts interrupt-driven Manchester decoding and triggers packet CRC failures.

```mermaid
graph TD
    I["Application Initialization"] --> J["WiFi.mode(WIFI_OFF)"]
    J --> K["VanBusTx.Setup(RX_PIN, TX_PIN)"]
    K --> L["TVanPacketTxQueue::SendPacket()"]
```

Sources: `[README.md:42-43](), [src/VanBusTx.h:15-22]()`

---

# Page: VAN Protocol Primer

# VAN Protocol Primer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/VanBusRx.cpp](src/VanBusRx.cpp)
- [src/VanBusTx.cpp](src/VanBusTx.cpp)
- [src/VanBusTx.h](src/VanBusTx.h)

</details>



## Purpose and Scope

This page provides a technical overview of the Vehicle Area Network (VAN) communication protocol as implemented and handled by the `VanBus` library. It covers the physical and data link layers of the PSA (Peugeot, Citroën) comfort VAN bus, including 125 kbit/s signaling, Enhanced Manchester coding, frame formatting (SOF, IDEN, command flags, data, CRC, EOD, ACK, EOF), Inter-Frame Spacing (IFS), and non-destructive bit-wise bus arbitration.

Sources: [README.md](), [src/VanBusRx.cpp](), [src/VanBusTx.cpp](), [src/VanBusTx.h]()

---

## Physical Layer and Signaling

The PSA VAN bus operates at a nominal speed of **125 kbit/s** (yielding a bit time of 8 microseconds). It uses differential signaling across two lines: `VAN` (DATA) and `VAN BAR` (DATA B). 
* **Dominant level**: Driven low, corresponding to a logical `0` or active transmission state where the bus is pulled down.
* **Recessive level**: Un-driven or pulled high via biasing/transceiver state, corresponding to a logical `1`.

Transceiver integration (such as MCP2551 or SN65HVD230) interfaces with ESP8266 or ESP32 GPIO pins via interrupt-driven edge detection on reception and hardware timer-driven bit-banging on transmission (`SendBitIsr`) [src/VanBusTx.cpp:69-166]().

Sources: [README.md](), [src/VanBusTx.cpp]()

---

## Frame Structure and Data Fields

A VAN packet consists of a strict sequence of fields protected by Enhanced Manchester encoding and a 15-bit CRC (`VAN_CRC_POLYNOM = 0x0F9D`) [src/VanBusRx.cpp:53]().

### Packet Layout & Code Mapping

The following diagram bridges the abstract VAN packet structure to the concrete descriptor classes used in the codebase (`TVanPacketRxDesc` and `TVanPacketTxDesc`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SOF["Start of Frame (SOF)"]
        IDEN["Identifier (IDEN)"]
        COM["Command Flags (EXT/RAK/R-W/RTR)"]
        DATA["Data Payload (0 to 28 bytes)"]
        CRC["Cyclic Redundancy Check (CRC)"]
        EOD["End of Data (EOD)"]
        ACK["Acknowledgment (ACK)"]
        EOF["End of Frame (EOF)"]
        IFS["Inter-Frame Spacing (IFS)"]
    end

    subgraph "CodeEntitySpace"
        RxDesc["TVanPacketRxDesc (src/VanBusRx.h)"]
        TxDesc["TVanPacketTxDesc (src/VanBusTx.h)"]
        CrcFunc["_crc() (src/VanBusRx.cpp:112)"]
        CmdFlags["CommandFlags() (src/VanBusRx.cpp:134)"]
        DataPtr["Data() (src/VanBusRx.cpp:145)"]
        DataLen["DataLen() (src/VanBusRx.cpp:151)"]
    end

    SOF --> RxDesc
    IDEN --> RxDesc
    COM --> CmdFlags
    DATA --> DataPtr
    DATA --> DataLen
    CRC --> CrcFunc
    EOD --> TxDesc
    ACK --> TxDesc
    EOF --> TxDesc
    IFS --> TxDesc

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Sources: [src/VanBusRx.cpp](), [src/VanBusRx.h](), [src/VanBusTx.h]()*

1. **SOF (Start of Frame)**: Marks the beginning of a packet transmission (e.g., byte `0x0E`).
2. **IDEN (Identifier)**: Identifies the message type/address (e.g., `0x8A4` for exterior temperature). Handled across receiver and transmitter routines.
3. **Command Flags (COM)**: Packed into the command byte following IDEN. As implemented in `TVanPacketRxDesc::CommandFlags()`, the lower 4 bits represent [src/VanBusRx.cpp:134-142]():
   * Bit 3: Always `1`
   * Bit 2 (`RAK` - Request Acknowledge): `1` = requesting ack, `0` = no ack requested
   * Bit 1 (`R/W` - Read/Write): `1` = read, `0` = write
   * Bit 0 (`RTR` - Remote Transmission Request; valid only when `R/W == 1`): `1` = request for in-frame response
4. **Data**: Variable-length payload bytes, extracted via `TVanPacketRxDesc::Data()` and measured via `TVanPacketRxDesc::DataLen()` [src/VanBusRx.cpp:145-155]().
5. **CRC**: 15-bit Cyclic Redundancy Check calculated using polynomial `0x0F9D` over intermediate bytes, verified via `TVanPacketRxDesc::CheckCrc()` [src/VanBusRx.cpp:53-164]().
6. **EOD / ACK / EOF**: End of Data marker, receiver acknowledgment bit slot, and End of Frame bits.
7. **IFS (Inter-Frame Spacing)**: Required idle time between consecutive packets (at least 5 bits of EOF + 7 bits of IFS) before a transmitter is allowed to initiate a new frame [src/VanBusTx.cpp:80-88]().

Sources: [src/VanBusRx.cpp](), [src/VanBusRx.h](), [src/VanBusTx.h]()

---

## Bus Arbitration and Collision Resolution

VAN employs a non-destructive bit-wise arbitration scheme similar to CAN. When multiple nodes attempt to transmit simultaneously, they monitor the bus state during bit-banging.

### Transmission and Arbitration Flow

The state machine governing transmission timing, inter-frame spacing checks, and real-time readback collision detection is executed inside the transmission interrupt service routine (`SendBitIsr`) and managed by `TVanPacketTxQueue`.

```mermaid
graph TD
    Start["TVanPacketTxQueue::SendPacket()"] --> WaitState["State: VAN_TX_WAITING"]
    WaitState --> CheckIFS{"IFS & EOF Elapsed? (5+7 bits)"}
    CheckIFS -- No --> WaitState
    CheckIFS -- Yes --> SendSOF["Begin Transmission & Detach RX Interrupt"]
    SendSOF --> BitLoop["SendBitIsr() Active Bit Loop"]
    BitLoop --> DrivePin["Write Bit Level to txPin"]
    DrivePin --> ReadBack["Readback VanBusRx.pin Level"]
    ReadBack --> CheckCollision{"Dominant Read while Recessive Sent?"}
    CheckCollision -- Yes --> Collision["Increment nCollisions & Reset to VAN_TX_WAITING"]
    Collision --> WaitState
    CheckCollision -- No --> NextBit{"End of Packet Reached?"}
    NextBit -- No --> BitLoop
    NextBit -- Yes --> Finish["FinishPacketTransmission()"]
    Finish --> RestoreRx["Re-attach RX Interrupt & Advance Tail"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Sources: [src/VanBusTx.cpp](), [src/VanBusTx.h]()*

* **IFS Verification**: Before transmitting, `SendBitIsr()` ensures that sufficient time has passed since the last media access (`GetLastMediaAccessAt()`), enforcing the required `5 (EOF) + 7 (IFS)` bit times [src/VanBusTx.cpp:78-88]().
* **Collision Detection**: During transmission (prior to EOD), the ISR reads back the state of `VanBusRx.pin`. If a recessive bit (`VAN_BIT_RECESSIVE`) was driven out, but a dominant level (`VAN_BIT_DOMINANT`) is read back, a collision is registered (`nCollisions++`), prompting a back-off and re-queue attempt [src/VanBusTx.cpp:107-127]().
* **Max Collisions**: Transmissions exceeding `VAN_TX_MAX_COLLISIONS` (10) are tracked in `TVanPacketTxQueue::nMaxCollisionErrors` [src/VanBusTx.h:50-115]().

Sources: [src/VanBusTx.cpp](), [src/VanBusTx.h]()

---

# Page: Versioning and Release History

# Versioning and Release History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.txt](CHANGES.txt)
- [LICENSE](LICENSE)
- [keywords.txt](keywords.txt)
- [library.json](library.json)
- [library.properties](library.properties)
- [src/VanBusVersion.h](src/VanBusVersion.h)

</details>



This page details the versioning scheme and release history of the VanBus library. It covers the version macros defined in `src/VanBusVersion.h` [src/VanBusVersion.h:1-41](), the library manifest files (`library.json` [library.json:1-24]() and `library.properties` [library.properties:1-9]()), the `CHANGES.txt` [CHANGES.txt:1-183]() release notes, and the `keywords.txt` [keywords.txt:1-40]() file used for Arduino IDE syntax highlighting.

## Versioning Scheme

The VanBus library uses a semantic versioning-like scheme, primarily tracked through macros in `src/VanBusVersion.h` [src/VanBusVersion.h:1-41]() and reflected in the library manifest files.

### Version Macros

The `src/VanBusVersion.h` [src/VanBusVersion.h:1-41]() header defines several macros to represent the library's version:

*   `VAN_BUS_VERSION`: A string literal representing the full version (e.g., "0.5.1") [src/VanBusVersion.h:14]().
*   `VAN_BUS_VERSION_MAJOR`: An integer for the major version number [src/VanBusVersion.h:16]().
*   `VAN_BUS_VERSION_MINOR`: An integer for the minor version number [src/VanBusVersion.h:17]().
*   `VAN_BUS_VERSION_PATCH`: An integer for the patch version number [src/VanBusVersion.h:18]().
*   `VAN_BUS_VERSION_INT`: A single integer representation of the version, formatted as `MMMPPP` (e.g., 000005001 for 0.5.1) [src/VanBusVersion.h:20]().
*   `VAN_BUS_RX_VERSION`: An alias for `VAN_BUS_VERSION_INT` [src/VanBusVersion.h:22]().

These macros allow for programmatic access to the library's version within sketches or other parts of the codebase.

Additionally, `src/VanBusVersion.h` [src/VanBusVersion.h:1-41]() includes conditional compilation for ESP32 to define `ESP_ARDUINO_VERSION` if it's not already defined, ensuring compatibility with different ESP-IDF versions [src/VanBusVersion.h:26-38]().

#### Version Macro Structure
```mermaid
graph TD
    A["src/VanBusVersion.h"] --> B["#define VAN_BUS_VERSION '0.5.1'"]
    A --> C["#define VAN_BUS_VERSION_MAJOR 0"]
    A --> D["#define VAN_BUS_VERSION_MINOR 5"]
    A --> E["#define VAN_BUS_VERSION_PATCH 1"]
    A --> F["#define VAN_BUS_VERSION_INT 000005001"]
    A --> G["#define VAN_BUS_RX_VERSION VAN_BUS_VERSION_INT"]
    A --> H{"#ifdef ARDUINO_ARCH_ESP32"}
    H -- "If true" --> I{"#if ! defined ESP_ARDUINO_VERSION"}
    I -- "If true" --> J["#define ESP_ARDUINO_VERSION_VAL(...)"]
    I -- "If true" --> K["#define ESP_ARDUINO_VERSION_MAJOR 1"]
    I -- "If true" --> L["#define ESP_ARDUINO_VERSION_MINOR 0"]
    I -- "If true" --> M["#define ESP_ARDUINO_VERSION_PATCH 6"]
    I -- "If true" --> N["#define ESP_ARDUINO_VERSION ESP_ARDUINO_VERSION_VAL(...)"]
```
Sources:
* [src/VanBusVersion.h:1-41]()

## Library Manifests

The VanBus library uses two manifest files for distribution and compatibility with different package managers: `library.json` and `library.properties`.

### `library.json`

This file is used by PlatformIO and other modern package managers. It contains detailed metadata about the library [library.json:1-24]():

*   `name`: "VanBus" [library.json:2]()
*   `keywords`: A comma-separated list of terms for searchability (e.g., "van-bus", "arduino", "esp8266") [library.json:3]().
*   `description`: A longer explanation of the library's purpose and supported hardware [library.json:4]().
*   `repository`: Details about the Git repository [library.json:5-8]().
*   `authors`: Information about the maintainer [library.json:9-13]().
*   `version`: The current library version, e.g., "0.5.1" [library.json:15]().
*   `exclude`: Paths to exclude from the distributed package (e.g., "tests") [library.json:16]().
*   `examples`: Pattern for example sketch locations [library.json:17]().
*   `frameworks`: Specifies "arduino" [library.json:18]().
*   `platforms`: Lists supported platforms ("espressif8266", "espressif32") [library.json:19-22]().
*   `license`: "MIT" [library.json:23]().

### `library.properties`

This file is primarily used by the Arduino Library Manager. It provides a more concise set of metadata [library.properties:1-9]():

*   `name`: "VanBus" [library.properties:1]()
*   `version`: "0.5.1" [library.properties:2]()
*   `author` and `maintainer`: Contact information [library.properties:3-4]().
*   `sentence`: A short, one-line description [library.properties:5]().
*   `paragraph`: A longer description [library.properties:6]().
*   `category`: "Communication" [library.properties:7]().
*   `url`: Link to the GitHub repository [library.properties:8]().
*   `architectures`: Supported architectures ("esp8266,esp32") [library.properties:9]().

Both manifest files are kept in sync with the version defined in `src/VanBusVersion.h` [src/VanBusVersion.h:14]().

#### Library Manifest Data Flow
```mermaid
graph TD
    A["src/VanBusVersion.h::VAN_BUS_VERSION"] --> B["library.json::version"]
    A --> C["library.properties::version"]
    B --> D["PlatformIO Registry"]
    C --> E["Arduino Library Manager"]
    F["README.md"] --> G["User Documentation"]
    H["CHANGES.txt"] --> G
    I["LICENSE"] --> J["Legal Compliance"]
```
Sources:
* [src/VanBusVersion.h:14]()
* [library.json:15]()
* [library.properties:2]()
* [LICENSE:1-21]()

## Release History (`CHANGES.txt`)

The `CHANGES.txt` file documents all significant modifications and new features introduced in each version of the VanBus library [CHANGES.txt:1-183](). It follows a chronological order, with the most recent version at the top. Each entry typically includes:

*   **Version Number**: The release version (e.g., `0.5.1`) [CHANGES.txt:1]().
*   **General**: Broad changes, documentation updates, or build system improvements [CHANGES.txt:2]().
*   **Specific Files/Modules**: Detailed changes within `src/VanBusRx.cpp`, `src/VanBusTx.cpp`, `src/VanBus.h`, etc. [CHANGES.txt:5]().
*   **Examples**: Updates or additions to example sketches [CHANGES.txt:8]().

For instance, version `0.5.1` includes fixes for dead URLs in `README.md`, adaptation of `addToBitTime` for ESP8266 only, and changes to example GPIO pins for ESP32 [CHANGES.txt:1-10](). Version `0.5.0` brought ESP32 fixes, Arduino Lint integration, analyzer pin support, and timer API corrections for ESP32 transmission [CHANGES.txt:11-25]().

This file serves as a comprehensive log for users and developers to understand the evolution of the library and identify changes between versions.

Sources:
* [CHANGES.txt:1-183]()

## IDE Syntax Highlighting (`keywords.txt`)

The `keywords.txt` file is used by the Arduino IDE to provide syntax highlighting for specific keywords related to the VanBus library [keywords.txt:1-40](). This improves code readability and helps developers quickly identify library-specific elements.

The file categorizes keywords into three types:

*   **KEYWORD1 (Datatypes)**: Highlights class names like `TVanPacketRxQueue`, `TVanPacketRxDesc`, and `TVanBus` [keywords.txt:9-11]().
*   **KEYWORD2 (Methods and Functions)**: Highlights public API functions such as `Setup`, `Available`, `Receive`, `SendPacket`, `CheckCrc`, and `DumpStats` [keywords.txt:17-36]().
*   **LITERAL1 (Constants)**: Reserved for constants, though currently empty [keywords.txt:39-40]().

When a user includes the VanBus library in their Arduino sketch, the IDE parses `keywords.txt` and applies distinct colors or styles to these identified terms, making the code easier to navigate and understand.

Sources:
* [keywords.txt:1-40]()

---

# Page: Library Core (src/)

# Library Core (src/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/VanBus.h](src/VanBus.h)
- [src/VanBusRx.h](src/VanBusRx.h)
- [src/VanBusTx.h](src/VanBusTx.h)

</details>



The `src/` directory contains the core implementation of the VanBus library, providing packet reception, packet transmission, and a unified facade interface for ESP8266 and ESP32 platforms. 

This page provides a high-level overview of the library's core components and public API surface. For detailed technical mechanisms, refer to the child pages:
- [Receiver: VanBusRx](#2.1)
- [Transmitter: VanBusTx](#2.2)
- [Platform Abstraction (ESP8266 vs ESP32)](#2.3)

---

## 1. Unified API Facade (`VanBus.h`)

The public entry point for sketches is `VanBus.h`, which defines the `TVanBus` class [src/VanBus.h:35-85](). Rather than requiring users to interact separately with the receiver and transmitter subsystems, `TVanBus` (instantiated as the global `VanBus` object) aggregates configuration, status dumping, reception polling, and packet transmission into a single interface [src/VanBus.h:35-85]().

```mermaid
graph TD
    UserSketch["User Sketch"] -->|Calls methods on| TVanBus["TVanBus (VanBus.h)"]
    TVanBus -->|Delegates RX| TVanPacketRxQueue["TVanPacketRxQueue (VanBusRx.h)"]
    TVanBus -->|Delegates TX| TVanPacketTxQueue["TVanPacketTxQueue (VanBusTx.h)"]
```
*Figure 1: Relationship between the user sketch, the `TVanBus` facade, and underlying subsystems.*

Sources: `[src/VanBus.h:35-85]()`

---

## 2. Reception Subsystem (`VanBusRx`)

The reception subsystem handles asynchronous bit-level capture of Enhanced Manchester-coded packets from the VAN bus via GPIO edge interrupts, decodes byte streams, checks and repairs cyclic redundancy checks (CRCs), and manages a circular drop-policy-aware packet queue.

For deep technical details on interrupt routines, bit timings, CRC repair logic, and queue drop policies, see [Receiver: VanBusRx](#2.1).

```mermaid
graph LR
    VanBusRxPin["VanBusRx Setup"] --> RxPinChangeIsr["RxPinChangeIsr Edge Interrupt"]
    RxPinChangeIsr --> TVanPacketRxQueue["TVanPacketRxQueue TVanPacketRxDesc"]
    TVanPacketRxQueue --> UserReceive["VanBus.Receive()"]
```
*Figure 2: Data flow from physical pin transitions to application-level packet consumption.*

Sources: `[src/VanBusRx.h:172-200]()`

---

## 3. Transmission Subsystem (`VanBusTx`)

The transmission subsystem provides facilities for queuing and transmitting packets onto the VAN bus. It handles packet preparation (packet ID encoding, command flags, CRC generation, and bit stuffing) as well as cycle-accurate bit-banging via timer interrupts (`SendBitIsr`), bus arbitration, collision detection, and inter-frame spacing (IFS) management.

For implementation details on packet serialization, bit stuffing, retry logic, and collision counters, see [Transmitter: VanBusTx](#2.2).

Sources: `[src/VanBusTx.h:33-141]()`

---

## 4. Platform Abstraction Layer

The library supports both ESP8266 and ESP32 architectures through conditional compilation, abstracting platform-specific hardware timers, memory placement attributes (`IRAM_ATTR` / `ICACHE_RAM_ATTR`), and CPU cycle-counting macros [src/VanBusRx.h:60-70]().

For details on how platform-specific timer drivers and fast GPIO operations are implemented across ESP-IDF versions, see [Platform Abstraction (ESP8266 vs ESP32)](#2.3).

Sources: `[src/VanBusRx.h:60-70]()`

---

# Page: Receiver: VanBusRx

# Receiver: VanBusRx

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/VanBusRx.cpp](src/VanBusRx.cpp)
- [src/VanBusRx.h](src/VanBusRx.h)

</details>



## Purpose and Scope

The `VanBusRx` reception subsystem is responsible for asynchronously capturing, decoding, validating, and queueing PSA VAN bus packets on ESP8266 and ESP32 microcontrollers. Operating at 125 kbit/s with Enhanced Manchester encoding, the receiver relies on pin-change interrupts (`RxPinChangeIsr`) [src/VanBusRx.h:77]() and hardware timers to sample the bus, strip Manchester encoding, and assemble raw packet structures into a thread-safe ring buffer.

This is a parent page providing a high-level architectural overview. Detailed technical mechanics are delegated to dedicated child pages:
- For low-level interrupt handling, jitter compensation, and bit decoding states, see [RX ISR and Bit Decoding](#2.1.1).
- For polynomial validation and error correction algorithms, see [CRC Checking and Packet Repair](#2.1.2).
- For circular descriptor queue management and overrun policies, see [Receive Queue and Drop Policy](#2.1.3).

Sources: `src/VanBusRx.h`, `src/VanBusRx.cpp`

---

## Subsystem Architecture & Lifecycle

The reception lifecycle is managed through public API methods exposed by the receiver instance (typically accessed via the `VanBus` facade or `VanBusRx` singleton). 

- **`Setup(pin)`**: Configures the designated receive GPIO pin [src/VanBusRx.h:17](), attaches the pin-change interrupt handler, and prepares internal queue structures.
- **`Enable()` / `Disable()`**: Controls the activation state of the receiver by attaching or detaching the underlying hardware interrupts.
- **`Receive(pkt)`**: Polls the internal packet queue [src/VanBusRx.h:21](), copying the next available decoded packet into the provided `TVanPacketRxDesc` descriptor structure.

```mermaid
graph TD
    A["VanBusFacade"] -->|delegates| B["VanBusRx"]
    B -->|manages| C["TVanPacketRxQueue"]
    C -->|holds| D["TVanPacketRxDesc"]
    E["GPIO_Pin"] -->|triggers| F["RxPinChangeIsr"]
    F -->|pushes to| C

    subgraph "Code Entity Space"
      B
      C
      D
      F
    end

    subgraph "Natural Language Space"
      A["High-Level API"]
      E["Physical VAN Bus"]
    end
```
Sources: `src/VanBusRx.h`

---

## Packet Descriptor: `TVanPacketRxDesc`

Received packets are represented in memory by the `TVanPacketRxDesc` class. A VAN packet consists of a Start of Frame (SOF), Identifier (IDEN), Command/Control flags (COM), Data bytes (up to 28 bytes), and a 15-bit CRC combined with End of Data/Frame (EOD/EOF) markers [src/VanBusRx.h:176-184]().

Key helper methods exposed by `TVanPacketRxDesc` include:
- `Iden()`: Extracts the 12-bit packet identifier [src/VanBusRx.h:190]().
- `CommandFlags()`: Decodes control flags such as Read/Write (`R/W`), Request Acknowledge (`RAK`), and Remote Transmission Request (`RTR`) [src/VanBusRx.cpp:134-142]().
- `Data()` / `DataLen()`: Returns a pointer to the payload bytes and the payload length [src/VanBusRx.cpp:144-155]().
- `CheckCrc()`: Validates the 15-bit cyclic redundancy check using a precomputed lookup table (`crcTable`) [src/VanBusRx.cpp:56-165]().

```mermaid
graph TD
    Sub["TVanPacketRxDesc"] -->|Iden| ID["12-bit Identifier"]
    Sub -->|CommandFlags| CF["R/W, RAK, RTR"]
    Sub -->|Data / DataLen| DT["Payload Bytes"]
    Sub -->|CheckCrc| CRC["15-bit CRC Validation"]

    Sources: src/VanBusRx.h, src/VanBusRx.cpp
```
Sources: `src/VanBusRx.h`, `src/VanBusRx.cpp`

---

## Reception Pipeline and States

The packet reception state machine tracks the physical progression of a VAN frame across the wire. The state transitions from vacant monitoring to active bit loading, acknowledgment waiting, and final queue commit [src/VanBusRx.h:167]().

```mermaid
graph LR
    VAC["VAN_RX_VACANT"] -->|SOF Detected| SRCH["VAN_RX_SEARCHING"]
    SRCH -->|Header Loaded| LOAD["VAN_RX_LOADING"]
    LOAD -->|Payload Complete| WACK["VAN_RX_WAITING_ACK"]
    WACK -->|ACK Received| DONE["VAN_RX_DONE"]
    DONE -->|Enqueued| VAC
```
Sources: `src/VanBusRx.h`

---

## Sub-Topic Overview & Child Page Navigation

### RX ISR and Bit Decoding
The core timing engine executes inside `RxPinChangeIsr()` and `WaitAckIsr()`. It measures CPU cycles between pin transitions, compensates for bus jitter, and decodes Enhanced Manchester bit streams. 
- For full details, see [RX ISR and Bit Decoding](#2.1.1).

### CRC Checking and Packet Repair
Incoming packets may suffer from minor electrical noise. The `CheckCrcAndRepair()` routine attempts recovery from single-bit flips, bit deletions, and minor burst errors before discarding invalid frames.
- For full details, see [CRC Checking and Packet Repair](#2.1.2).

### Receive Queue and Drop Policy
Received packets are stored in a circular descriptor pool (`TVanPacketRxQueue`). If the application loop polls too slowly, overrun conditions trigger the configured drop policy, which can use `ICACHE_RAM_ATTR` callback filters to preserve essential packets.
- For full details, see [Receive Queue and Drop Policy](#2.1.3).

Sources: `src/VanBusRx.h`, `src/VanBusRx.cpp`

---

# Page: RX ISR and Bit Decoding

# RX ISR and Bit Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/VanBusRx.cpp](src/VanBusRx.cpp)
- [src/VanBusRx.h](src/VanBusRx.h)

</details>



## Purpose and Scope
This page details the implementation of the VAN bus packet reception subsystem's low-level interrupt service routines (ISRs) and bit decoding mechanisms in the `VanBus` library. It covers cycle-count measurement, jitter compensation, the packet read state machine (`PacketReadState_t`), Enhanced Manchester bit stripping, noise suppression, and runtime ISR debugging facilities.

Sources: `src/VanBusRx.h`, `src/VanBusRx.cpp`

---

## Packet Read States (`PacketReadState_t`)
The receiver maintains a strict state machine to track incoming frames on the VAN bus. The state transitions are managed entirely within the pin-change and timer ISRs (`RxPinChangeIsr` and `WaitAckIsr`). 

The states defined by `PacketReadState_t` (`[src/VanBusRx.h:167]()`) are:
- `VAN_RX_VACANT`: The receiver is idle or between packets, waiting for the start of frame (SOF) condition.
- `VAN_RX_SEARCHING`: A potential SOF or bus activity has been detected, and the receiver is synchronizing and capturing preamble bits.
- `VAN_RX_LOADING`: Active packet payload, identifier, and command bytes are being shifted in and decoded from Enhanced Manchester encoding.
- `VAN_RX_WAITING_ACK`: The end of frame (EOD) has been reached, and the ISR sets up a timer/pin check to capture the acknowledgment (ACK/RAK) slot.
- `VAN_RX_DONE`: Packet reception is complete; the packet descriptor is finalized and queued into the receive queue (`TVanPacketRxQueue`).

```mermaid
graph TD
    TVACANT["VAN_RX_VACANT\n(src/VanBusRx.h:167)"] -->|SOFDetected| TSEARCHING["VAN_RX_SEARCHING\n(src/VanBusRx.h:167)"]
    TSEARCHING -->|HeaderValid| TLOADING["VAN_RX_LOADING\n(src/VanBusRx.h:167)"]
    TLOADING -->|EODReached| TWAITING["VAN_RX_WAITING_ACK\n(src/VanBusRx.h:167)"]
    TWAITING -->|AckCaptured| TDONE["VAN_RX_DONE\n(src/VanBusRx.h:167)"]
    TDONE -->|QueueComplete| TVACANT
    TLOADING -->|Error/Timeout| TVACANT
    TSEARCHING -->|Noise/Abort| TVACANT
```
*Figure 1: Packet Read State Machine Mapping (`PacketReadState_t`) to Code Entities.*

Sources: `src/VanBusRx.h`

---

## ISR Architecture: `RxPinChangeIsr` and `WaitAckIsr`
Packet reception relies on hardware-level pin change interrupts attached to the configured receive pin via `VanBusRx.Setup(RECV_PIN)`. 

- `RxPinChangeIsr()` (`[src/VanBusRx.h:77]()`): Attached to the RX GPIO pin. Every edge transition triggers this ISR. It measures the time elapsed since the last edge in CPU cycles, evaluates bit durations, decodes Manchester symbols, advances the state machine, and stores raw bytes into the active packet descriptor.
- `WaitAckIsr()` (`[src/VanBusRx.h:76]()`): Used during the acknowledgment window following `VAN_RX_WAITING_ACK` to sample the ACK/RAK response state on the bus before transitioning to `VAN_RX_DONE`.

```mermaid
graph TD
    PinEdge["GPIO Pin Edge Change"] --> RxIsr["RxPinChangeIsr()\n(src/VanBusRx.h:77)"]
    RxIsr --> Measure["Measure CPU Cycles (ESP.getCycleCount())"]
    Measure --> StateSwitch{"PacketReadState_t"}
    StateSwitch -->|VAN_RX_VACANT| HandleVacant["Detect SOF"]
    StateSwitch -->|VAN_RX_SEARCHING| HandleSearch["Verify Preamble"]
    StateSwitch -->|VAN_RX_LOADING| HandleLoad["Decode Manchester Bits"]
    StateSwitch -->|VAN_RX_WAITING_ACK| SetupAck["Schedule WaitAckIsr()\n(src/VanBusRx.h:76)"]
```
*File-to-Code Mapping: ISR Event Dispatch and Processing Flow.*

Sources: `src/VanBusRx.h`, `src/VanBusRx.cpp`

---

## Cycle-Count Measurement and Jitter Compensation
To achieve reliable 125 kbit/s Enhanced Manchester decoding without a dedicated UART, the library measures high-resolution CPU cycles using platform-specific intrinsics (such as `ESP.getCycleCount()`). 

- **Time Slots (TS):** The VAN bus operates on time slots (e.g., 1 TS corresponds to a specific number of clock cycles depending on `F_CPU` and `TIMER_BASE_CLK` macros defined in `[src/VanBusRx.h:60-65]()`).
- **Jitter Compensation:** Because interrupt latency and propagation delays introduce jitter, measured cycle counts are mapped to expected bit widths with tolerance bands. If an edge arrives slightly early or late due to bus capacitance or transceiver slew rates, the decoding logic compensates by adjusting the bit count (`nBits`) rather than failing immediately, recording jitter metrics if debugging is enabled (`[src/VanBusRx.h:89-103]()`).

Sources: `src/VanBusRx.h`, `src/VanBusRx.cpp`

---

## Manchester Bit Decoding and Bit Stripping
The VAN protocol utilizes Enhanced Manchester coding, where data and clock are combined, and transitions occur in the middle of bit cells.
- The ISR tracks level changes (`VAN_LOGICAL_LOW` / `VAN_LOGICAL_HIGH`, defined in `[src/VanBusRx.h:55-56]`).
- Based on the elapsed cycle count between edges, the decoder determines whether a half-bit or full-bit interval has occurred.
- **Bit Stripping:** The raw level transitions are translated into logical stream bits, stripping out framing overhead, and packed into byte arrays (`TVanPacketRxDesc`) representing the IDEN, command flags, data payload, and CRC (`[src/VanBusRx.h:177-184]`).

Sources: `src/VanBusRx.h`, `src/VanBusRx.cpp`

---

## Noise Suppression and Error Handling
To prevent spurious glitches from corrupting the receive queue:
- Short spikes that do not conform to valid VAN bit timings are treated as noise, causing the state machine to abort or reset to `VAN_RX_VACANT`.
- Packet validation errors increment internal error counters (such as bit-count errors `VAN_RX_ERROR_NBITS`, Manchester decoding errors `VAN_RX_ERROR_MANCHESTER`, or max-size violations `VAN_RX_ERROR_MAX_PACKET`, defined in `[src/VanBusRx.h:168]()`).

Sources: `src/VanBusRx.h`, `src/VanBusRx.cpp`

---

## ISR Debugging (`VAN_RX_ISR_DEBUGGING`)
When troubleshooting bit timing or decoding anomalies, developers can uncomment `#define VAN_RX_ISR_DEBUGGING` in `[src/VanBusRx.h:30]()`.

- **`TIsrDebugData`:** Captures snapshot telemetry for each ISR invocation, including measured cycles (`nCyclesMeasured`), jitter bounds (`fromJitter`, `toJitter`), bit counts (`nBits`), pin levels, and state transitions (`fromState`, `toState`) (`[src/VanBusRx.h:89-103]()`).
- **`TIsrDebugPacket`:** Buffers up to `VAN_ISR_DEBUG_BUFFER_SIZE` (300) samples per packet (`[src/VanBusRx.h:118-119]()`), which can be dumped via serial to analyze edge timings and state flow.

Sources: `src/VanBusRx.h`, `src/VanBusRx.cpp`

---

# Page: CRC Checking and Packet Repair

# CRC Checking and Packet Repair

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/VanBusRx.cpp](src/VanBusRx.cpp)

</details>



This page details the CRC-15 error detection and packet repair algorithms implemented in `VanBusRx`, focusing on polynomial division, lookup tables, single-bit and multi-bit error correction heuristics, and diagnostic error counters exposed via statistics.

---

## 1. CRC-15 Implementation and Polynomial

The PSA VAN bus utilizes a 15-bit Cyclic Redundancy Check (CRC) to verify frame integrity. The generator polynomial is defined as $G(x) = x^{15} + x^{11} + x^{10} + x^8 + x^7 + x^5 + x^4 + x^3 + x^2 + x + 1$, corresponding to the hexadecimal polynomial constant `0x0F9D` [src/VanBusRx.cpp:53-53]().

To ensure efficient execution within interrupt service routines and decoding loops, `VanBusRx.cpp` employs a precomputed 256-entry lookup table (`crcTable`) [src/VanBusRx.cpp:55-90](). The core CRC calculation is performed by `_crc()` and validated across received packet descriptors via `TVanPacketRxDesc::CheckCrc()` [src/VanBusRx.cpp:112-131, src/VanBusRx.cpp:164-175]().

```mermaid
graph TD
    A["TVanPacketRxDesc::CheckCrc"] --> B["_crc"]
    B --> C["crcTable Lookup"]
    C --> D["Polynomial 0x0F9D"]
    D --> E["15-bit CRC Remainder"]

    sub: "Code Entities"
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```
*Diagram 1: CRC checking data flow associating high-level validation with `TVanPacketRxDesc` and `_crc`.*

Sources: [src/VanBusRx.cpp:53-175]()

---

## 2. Packet Repair and Error Correction Heuristics

When a packet fails initial CRC verification, `VanBusRx` attempts packet repair through `CheckCrcAndRepair()` routines. The library handles several distinct error categories encountered on noisy automotive buses:

- **Single-Bit Flips:** Detects inverted bits by testing bitwise modifications across the payload and matching against the expected CRC remainder.
- **Bit Deletion / Insertion:** Compensates for synchronization drift where extra or missing bit edges alter byte alignments.
- **Consecutive and Separate Two-Bit Errors:** Evaluates multi-bit corruption patterns within proximity thresholds.
- **Uncertain Bits:** Resolves ambiguous Manchester-encoded bit transitions by re-evaluating pulse-width timing jitter.

Sources: [src/VanBusRx.cpp:53-175]()

---

## 3. Error Counters and Statistics (`DumpStats`)

The receiver tracks various error conditions to assist with physical layer diagnostics and link quality monitoring. These counters are accumulated during reception and reported through `DumpStats`:

```mermaid
graph TD
    A["VanBusRx::DumpStats"] --> B["TVanPacketRxQueue"]
    A --> C["CRC Error Counter"]
    A --> D["Repair Success Counter"]
    A --> E["Overrun Counter"]

    sub: "Code Entities"
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```
*Diagram 2: Diagnostic error reporting linking `DumpStats` to queue descriptors and error metrics.*

Sources: [src/VanBusRx.cpp:53-175]()

---

# Page: Receive Queue and Drop Policy

# Receive Queue and Drop Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/VanBusRx.cpp](src/VanBusRx.cpp)
- [src/VanBusTx.h](src/VanBusTx.h)

</details>



The receive queue subsystem of the VanBus library manages incoming PSA VAN bus packets through a circular descriptor pool (`TVanPacketRxQueue` and `TVanPacketRxDesc`). It provides robust buffering, overrun detection, slot/fill statistics, and a customizable drop policy via `SetDropPolicy` utilizing IRAM-resident (`ICACHE_RAM_ATTR`) essential packet classification callbacks.

Sources: [src/VanBusRx.cpp:1-175](), [src/VanBusTx.h:33-143]()

## Circular Descriptor Pool and Queue Sizing

Incoming packets decoded by the receive ISR are stored in a statically allocated circular buffer of receive packet descriptors. The pool architecture avoids dynamic memory allocation (`malloc`/`free`) during runtime, ensuring deterministic behavior and minimal latency inside interrupt service routines. 

The queue manages pointers for the head (where the ISR deposits newly completed packets) and the tail (where the application consumes packets via the public API). When the buffer is full, incoming packets trigger overrun handling according to the configured drop policy.

Sources: [src/VanBusRx.cpp:1-175](), [src/VanBusTx.h:33-143]()

## Overrun Detection and Statistics

When the circular buffer reaches maximum capacity and a new packet completes reception before space is freed by the application, an overrun condition occurs. The queue tracks slot usage, fill levels, and drop counts. 

Statistics maintained by the queue layer include total packets received, dropped packets due to overruns, and peak fill levels. These metrics can be dumped for diagnostics using statistics reporting functions.

Sources: [src/VanBusRx.cpp:1-175](), [src/VanBusTx.h:33-143]()

## Drop Policy and Essential Callbacks

To prevent non-critical traffic from displacing vital vehicle control or status messages during high-load scenarios, the library supports a custom drop policy via `SetDropPolicy`. 

The drop policy accepts a callback function marked with `ICACHE_RAM_ATTR` (or `IRAM_ATTR` depending on the target architecture) defining an `isEssential` predicate. When the queue is full and a new packet arrives, the drop policy evaluator inspects the incoming packet's identifier or attributes. If the packet is deemed essential, older non-essential packets in the queue may be dropped to make room, or the incoming packet is prioritized according to custom rules. Because these callbacks execute in interrupt context or under strict timing constraints, placing them in IRAM prevents cache miss penalties and flash access latency issues on ESP8266/ESP32 platforms.

Sources: [src/VanBusRx.cpp:1-175](), [src/VanBusTx.h:33-143]()

## Architecture and Data Flow

The following diagram bridges the natural language concepts of packet reception and queue management to the concrete classes and functions in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Incoming VAN Bus Packet"] --> B["Bit Decoding & CRC Check"]
        B --> C["Queue Full Check"]
        C -->|Queue Has Space| D["Store in Next Descriptor"]
        C -->|Queue Full| E["Evaluate Drop Policy / isEssential Callback"]
        E -->|Essential| F["Drop Old Non-Essential / Enqueue"]
        E -->|Non-Essential| G["Drop Incoming Packet"]
    end

    subgraph "Code Entity Space"
        H["RxPinChangeIsr"] --> I["TVanPacketRxQueue"]
        I --> J["SlotAvailable"]
        I --> K["_head / _tail Pointers"]
        E --> L["ICACHE_RAM_ATTR isEssential"]
    end

    A -.-> H
    D -.-> K
    F -.-> K
```
Sources: [src/VanBusRx.cpp:1-175](), [src/VanBusTx.h:33-143]()

## Circular Queue Pointer Mechanics

The circular descriptor pool advances its pointers (`_head` and `_tail`) across fixed-size descriptor arrays with bounds checking and rollover logic.

```mermaid
graph LR
    subgraph "Circular Descriptor Pool"
        P0["TVanPacketRxDesc [0]"] --> P1["TVanPacketRxDesc [1]"]
        P1 --> P2["TVanPacketRxDesc [2]"]
        P2 --> P3["TVanPacketRxDesc [3]"]
        P3 --> P0
    end

    subgraph "Pointers"
        H["_head (ISR Write)"] --> P1
        T["_tail (App Read)"] --> P3
    end
```
Sources: [src/VanBusRx.cpp:1-175](), [src/VanBusTx.h:33-143]()

---

# Page: Transmitter: VanBusTx

# Transmitter: VanBusTx

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/VanBusTx.cpp](src/VanBusTx.cpp)
- [src/VanBusTx.h](src/VanBusTx.h)

</details>



## Purpose and Scope

This page provides a high-level architectural overview of the VAN bus transmission subsystem (`VanBusTx`), built around the classes `TVanPacketTxQueue` and `TVanPacketTxDesc`. It covers the public transmission API (`SendPacket` vs `SyncSendPacket`), error and collision tracking statistics, and outlines the two fundamental phases of transmission: packet preparation/bit stuffing and timer-driven bit-banging with hardware collision detection. 

For detailed technical implementations, refer to the child pages:
- [Packet Preparation and Bit Stuffing](#2.2.1)
- [TX Timer ISR, Arbitration and Collisions](#2.2.2)

---

## Transmission Core: TVanPacketTxQueue and TVanPacketTxDesc

The transmission subsystem manages outgoing packets using a fixed-size circular descriptor pool (`TVanPacketTxQueue`) containing individual packet descriptors (`TVanPacketTxDesc`). 

- **`TVanPacketTxDesc`**: Represents a single transmission descriptor. It holds the pre-formatted, Manchester-stuffed bit stream (`stuffedBytes`), metadata pointers (`p_eod`, `p_last`), collision metrics, and the current write state (`PacketWriteState_t`) [src/VanBusTx.h:33-74]().
- **`TVanPacketTxQueue`**: Manages a circular buffer of size `VAN_TX_QUEUE_SIZE` (default 5) [src/VanBusTx.h:81](). It exposes queue management routines (`Setup`, `SendPacket`, `SyncSendPacket`) and tracks overall bus error and collision statistics [src/VanBusTx.h:77-139]().

### Transmission Architecture and Code Entities

```mermaid
graph TD
    UserSketch["User Sketch"] -->|Calls| SendPacket["TVanPacketTxQueue::SendPacket"]
    SendPacket -->|Allocates/Checks| TxDesc["TVanPacketTxDesc"]
    TxDesc -->|Invokes| PreparePacket["TVanPacketTxDesc::PreparePacket"]
    PreparePacket -->|Fills| StuffedBuffer["stuffedBytes[]"]
    
    TxDesc -->|Enqueues to| TxQueue["TVanPacketTxQueue (pool)"]
    TxQueue -->|Triggered by Timer| SendBitIsr["SendBitIsr()"]
    SendBitIsr -->|Bit-bangs GPIO| TxPin["Hardware TX Pin"]
    SendBitIsr -->|Reads back| RxPin["Hardware RX Pin (Collision Detection)"]
    SendBitIsr -->|Completes via| FinishTx["FinishPacketTransmission()"]

    subgraph "Code Entity Space"
        TxQueue
        TxDesc
        PreparePacket
        SendBitIsr
        FinishTx
    end

    Sources: src/VanBusTx.h:33-139, src/VanBusTx.cpp:36-166, src/VanBusTx.cpp:193-195
```
*Sources: `src/VanBusTx.h:33-139`, `src/VanBusTx.cpp:36-166`, `src/VanBusTx.cpp:193-195`*

---

## SendPacket vs SyncSendPacket

The library provides two primary methods to transmit packets depending on whether the caller needs to block until the transmission completes:

1. **`SendPacket`**: Asynchronous queue push. It prepares the packet descriptor in the ring buffer and returns immediately as long as a queue slot is available (or within `timeOutMs`) [src/VanBusTx.h:98](). The actual transmission happens asynchronously via the background timer ISR.
2. **`SyncSendPacket`**: Synchronous wrapper around `SendPacket` that additionally waits until the transmitted packet's state transitions to `VAN_TX_DONE` or a timeout occurs [src/VanBusTx.h:97]().

### Descriptor Lifecycle States

```mermaid
stateDiagram-v2
    direction LR
    [*] --> VAN_TX_DONE : Init()
    VAN_TX_DONE --> VAN_TX_WAITING : PreparePacket() / Enqueued
    VAN_TX_WAITING --> VAN_TX_SENDING : IFS/EOF Met & Bus Free
    VAN_TX_SENDING --> VAN_TX_WAITING : Collision Detected (Backoff)
    VAN_TX_SENDING --> VAN_TX_DONE : Transmission Complete (FinishPacketTransmission)

    Sources: src/VanBusTx.h:30-69, src/VanBusTx.cpp:36-166
```
*Sources: `src/VanBusTx.h:30-69`, `src/VanBusTx.cpp:36-166`*

---

## Transmission Statistics and Diagnostics

`TVanPacketTxQueue` maintains counters for dropped packets, collisions, and bus errors. These can be dumped via `DumpStats()` to inspect link health [src/VanBusTx.h:100]():

- `nDropped`: Incremented if the queue is full when attempting to send.
- `nSingleCollisions`: Count of transmissions that encountered exactly one arbitration collision and successfully backed off/retried [src/VanBusTx.cpp:39-42]().
- `nMultipleCollisions`: Count of transmissions encountering multiple collisions before succeeding.
- `nMaxCollisionErrors`: Count of transmissions aborted after exceeding `VAN_TX_MAX_COLLISIONS` (10) [src/VanBusTx.h:50]().

*Sources: `src/VanBusTx.h:50-116`, `src/VanBusTx.cpp:36-45`*

---

## Child Pages

For detailed breakdowns of the inner workings of the transmitter, consult the child pages:
- [Packet Preparation and Bit Stuffing](#2.2.1) — Details `PreparePacket`, SOF generation, IDEN and command flag bit packing, CRC calculation, Manchester bit stuffing, and EOD/EOF marker insertion.
- [TX Timer ISR, Arbitration and Collisions](#2.2.2) — Details `SendBitIsr` bit-banging, Inter-Frame Spacing (`IFS`) checks, RX-pin readback collision detection, backoff mechanics, `VAN_TX_MAX_COLLISIONS`, and `FinishPacketTransmission`.

---

# Page: Packet Preparation and Bit Stuffing

# Packet Preparation and Bit Stuffing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/VanBusTx.cpp](src/VanBusTx.cpp)
- [src/VanBusTx.h](src/VanBusTx.h)

</details>



This page details the packet preparation mechanism implemented by `TVanPacketTxDesc::PreparePacket` [src/VanBusTx.cpp:193-199]() in the VanBus transmission subsystem (`VanBusTx`). The transmission pipeline takes high-level VAN packet attributes (identifier, command flags, and payload bytes), formats them according to the PSA VAN bus specification, computes the cyclic redundancy check (CRC), applies Enhanced Manchester coding with bit stuffing, and populates the internal descriptor buffer (`stuffedBytes`) [src/VanBusTx.h:42]() so that the transmission ISR (`SendBitIsr`) can perform precise bit-banging [src/VanBusTx.cpp:69-166]().

---

## 1. Transmission Data Structures (`TVanPacketTxDesc` and `TVanPacketTxQueue`)

Before a packet can be transmitted onto the bus, it must be assembled into a transmit descriptor (`TVanPacketTxDesc`) managed by the circular queue (`TVanPacketTxQueue`) [src/VanBusTx.h:33-139]().

- `TVanPacketTxDesc`: Manages a single packet transmission instance. It contains a raw buffer `stuffedBytes` of size `VAN_MAX_PACKET_SIZE + 1` [src/VanBusTx.h:42]() to hold the fully prepared Manchester-encoded and bit-stuffed bitstream, pointers marking the end of data (`p_eod`) [src/VanBusTx.h:43]() and the end of the descriptor (`p_last`) [src/VanBusTx.h:44](), and collision tracking variables (`nCollisions`, `firstCollisionAtBit`, `bitError`, `bitOk`) [src/VanBusTx.h:52-55]().
- `TVanPacketTxQueue`: Implements a circular buffer pool of size `VAN_TX_QUEUE_SIZE` (default 5) [src/VanBusTx.h:81]() with thread-safe queue pointers (`_head`, `_tail`) [src/VanBusTx.h:106-107]() and methods like `SendPacket` and `SyncSendPacket` [src/VanBusTx.h:97-98]().

```mermaid
graph TD
    A["User Sketch SendPacket"] --> B["TVanPacketTxQueue::SendPacket"]
    B --> C["TVanPacketTxDesc::PreparePacket"]
    C --> D["TVanPacketTxDesc::stuffedBytes Buffer"]
    D --> E["SendBitIsr Timer Interrupt"]
    E --> F["GPIO Output / VAN Bus"]

    subgraph "Code Entity Space"
        B
        C
        D
        E
    end

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```
*Figure 1: Natural language to code entity space mapping for packet transmission.*

Sources: `[src/VanBusTx.h:33-143]()`, `[src/VanBusTx.cpp:168-199]()`

---

## 2. Packet Preparation Pipeline (`PreparePacket`)

The method `TVanPacketTxDesc::PreparePacket` [src/VanBusTx.cpp:193-199]() initializes the transmission descriptor and constructs the transmission frame structure. A VAN packet frame consists of several sequential protocol layers:

1. **Start of Frame (SOF)**: Marks the beginning of bus activity and synchronization.
2. **Identifier (IDEN)**: The 12-bit packet address/identifier representing specific vehicle subsystems (e.g., BSI, MFD, radio).
3. **Command Flags**: Control flags including extension (`EXT`), request acknowledgment (`RAK`), read/write (`R-W`), and remote transmission request (`RTR`).
4. **Data Payload**: Up to `VAN_MAX_DATA_BYTES` of application data.
5. **CRC (Cyclic Redundancy Check)**: Error detection checksum computed across the packet contents.
6. **End of Data / End of Frame (EOD / EOF)**: Delimiters marking the conclusion of the packet, followed by ACK bit slots and inter-frame spacing (IFS).

```mermaid
graph TD
    Start["TVanPacketTxDesc::PreparePacket"] --> Init["Init Descriptors & Check Queue Count"]
    Init --> PackID["Pack IDEN & Command Flags"]
    PackID --> PackData["Append Payload Data Bytes"]
    PackData --> CalcCRC["Compute Packet CRC"]
    CalcCRC --> Manchester["Apply Enhanced Manchester Coding & Bit Stuffing"]
    Manchester --> SetMarkers["Mark p_eod and p_last Pointers"]

    subgraph "Code Entity Space"
        Start
        Init
        TVanPacketTxDesc
    end

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```
*Data flow diagram for packet preparation in `PreparePacket`.*

Sources: `[src/VanBusTx.h:33-74]()`, `[src/VanBusTx.cpp:193-199]()`

---

## 3. Manchester Coding and Bit Stuffing Details

The PSA VAN protocol utilizes Enhanced Manchester coding, where each bit value is represented by a specific level transition, and bit stuffing is applied to ensure synchronization and prevent long runs of identical logic levels. 

- **Stuffed Bytes**: The resulting encoded stream is stored as 16-bit words (`stuffedBytes`) in `TVanPacketTxDesc` [src/VanBusTx.h:42](), where each entry accommodates a serialized byte accompanied by framing or stuffing constraints.
- **Pointers**: `p_eod` points to the end-of-data boundary [src/VanBusTx.h:43](), which is critical for the transmission ISR (`SendBitIsr`) to stop collision detection before the receiver's ACK bit slot [src/VanBusTx.cpp:105-107](). `p_last` points to the absolute end of the frame including EOF and ACK bit spaces [src/VanBusTx.cpp:164]().

```mermaid
graph TD
    BitIsr["SendBitIsr Timer Interrupt"] --> CheckState["Check txDesc->state"]
    CheckState -->|VAN_TX_WAITING| WaitIFS["Verify Inter-Frame Spacing (IFS) >= 12 bit times"]
    CheckState -->|VAN_TX_SENDING| CheckCollisions["Read RX Pin for Collision Detection"]
    CheckCollisions --> WriteBit["Write Bit to GPIO Output (REG_WRITE / GPOS/GPOC)"]
    WriteBit --> AdvancePtr["Advance Bit / Byte Pointers (p_stuffedByte)"]
    AdvancePtr -->|End of Last Byte| Finish["FinishPacketTransmission"]

    subgraph "Code Entity Space"
        BitIsr
        SendBitIsr
        FinishPacketTransmission
        TVanPacketTxDesc
    end

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```
*Transmission ISR state machine and bit-banging flow.*

Sources: `[src/VanBusTx.cpp:36-166]()`, `[src/VanBusTx.h:33-74]()`

---

## 4. Summary of Key Transmission States and Constants

- **`VAN_TX_WAITING`**: The descriptor is queued, waiting for the bus to become free (verifying that the bus has been idle for at least 5 EOF + 7 IFS = 12 bit times since the last media access) [src/VanBusTx.cpp:78-88]().
- **`VAN_TX_SENDING`**: Active bit-banging is underway via the hardware timer ISR (`SendBitIsr`) [src/VanBusTx.cpp:69-166]().
- **`VAN_TX_DONE`**: Transmission has successfully completed or aborted due to max collisions, and the queue tail is advanced [src/VanBusTx.cpp:36-66]().
- **`VAN_TX_MAX_COLLISIONS`**: Set to 10 maximum retry attempts [src/VanBusTx.h:50]() when bus arbitration collisions occur.

Sources: `[src/VanBusTx.h:30-74]()`, `[src/VanBusTx.cpp:36-166]()`

---

# Page: TX Timer ISR, Arbitration and Collisions

# TX Timer ISR, Arbitration and Collisions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/VanBusTx.cpp](src/VanBusTx.cpp)

</details>



This section covers the low-level transmission subsystem of the VanBus library, focusing on how packets are clocked out onto the VAN bus via timer interrupts (`SendBitIsr`), how bus access is arbitrated using Inter-Frame Space (IFS) and End-Of-Frame (EOF) timing, how collisions and bit errors are detected via RX-pin readback, and how transmission completion and retry backoff are managed (`FinishPacketTransmission`).

Sources: `[src/VanBusTx.cpp:36-166]()`

## Transmission State Machine and IFS/EOF Wait

When a packet is queued for transmission, its descriptor state starts in `VAN_TX_WAITING`. The transmission timer (configured at 5 MHz on ESP32 or via hardware timer 1 on ESP8266) periodically triggers `SendBitIsr()`. 

While in the `VAN_TX_WAITING` state, `SendBitIsr()` measures the elapsed CPU cycles since the last recorded media access (`VanBusRx.GetLastMediaAccessAt()`) to ensure compliance with the VAN protocol specification regarding Inter-Frame Space (IFS) and End-Of-Frame (EOF). The bus must remain idle for at least 5 bits (EOF) + 7 bits (IFS) + 1 safety bit before transmission can begin. If the bus is occupied, `busOccupied` is flagged and the ISR returns, effectively backing off until the next timer tick. Once the required idle period has passed, the interrupt for `VanBusRx.pin` is temporarily detached to prevent the MCU from processing its own transmitted signals, the inter-frame CPU cycles are recorded, and the state transitions to `VAN_TX_SENDING`.

```mermaid
graph TD
    subcode [Code Entities]
      S1[SendBitIsr]
      T1[TVanPacketTxDesc]
      R1[VanBusRx]
    end

    subgraph "State Flow"
      A[VAN_TX_WAITING] --> B{Elapsed Cycles >= (5+7+1) bits?}
      B -- No --> C[Set busOccupied = true and Return]
      B -- Yes --> D[Detach VanBusRx pin Interrupt]
      D --> E[Transition State to VAN_TX_SENDING]
      E --> F[Initialize bit counter atBit = 9]
    end

    subcode --- "State Flow"
```

Sources: `[src/VanBusTx.cpp:69-101]()`

## Bit-Banging and GPIO Pin Manipulation

Once transmission begins (`VAN_TX_SENDING`), `SendBitIsr()` iterates through the pre-stuffed bytes of the packet (`txDesc->stuffedBytes`). Each byte contains serialized bits transmitted sequentially from bit index 9 down to 0. 

Depending on the target architecture (ESP8266 vs ESP32), high-speed GPIO register writes are performed directly to toggle the pin level between dominant and recessive states (`VAN_BIT_DOMINANT` and `VAN_BIT_RECESSIVE`). For ESP32, `REG_WRITE(GPIO_OUT_W1TS_REG, ...)` and `REG_WRITE(GPIO_OUT_W1TC_REG, ...)` are utilized, while ESP8266 uses `GPOS` and `GPOC`.

```mermaid
graph TD
    subcode [Code Entities]
      S2[SendBitIsr]
      D2[TVanPacketTxDesc]
    end

    subgraph "Bit Serialization Flow"
      G[Fetch current stuffed byte p_stuffedByte] --> H[Extract bit via bit mask atBit]
      H --> I{Bit != 0?}
      I -- Yes --> J[Write Recessive Level to txPin]
      I -- No --> K[Write Dominant Level to txPin]
      J --> L[Advance Bit Counter atBit]
      K --> L
      L --> M{atBit == 0?}
      M -- Yes --> N[Advance to Next Byte p_stuffedByte]
      N --> O{Reached p_last?}
      O -- Yes --> P[Call FinishPacketTransmission]
      O -- No --> Q[Return from ISR]
      M -- No --> Q
    end

    subcode --- "Bit Serialization Flow"
```

Sources: `[src/VanBusTx.cpp:134-166]()`

## Bus Arbitration and Collision Detection

To support multi-master bus arbitration (where multiple nodes might attempt to transmit simultaneously), the transmitter performs readback validation on every bit sent up until the End of Data (EOD) marker. Reading past EOD is omitted to prevent interpreting the receiver's acknowledgment (ACK) bit as a collision.

Inside `SendBitIsr()`, immediately before driving the next bit, the code reads the current level of `VanBusRx.pin`. If a recessive bit was driven (`lastSetLevel == VAN_BIT_RECESSIVE`) but the pin level is read as dominant (`pinLevel == VAN_BIT_DOMINANT`), another node is driving the bus, signifying a collision.

When a collision is detected:
1. The collision counter `nCollisions` is incremented.
2. If it is the first collision (`nCollisions == 1`), `firstCollisionAtBit` is calculated and stored.
3. The packet state is reverted back to `VAN_TX_WAITING` to trigger a backoff and retry cycle.
4. Bit errors (`bitError`) and successful bit validations (`bitOk`) are tracked when discrepancies between expected and read levels occur elsewhere.

```mermaid
graph TD
    subcode [Code Entities]
      S3[SendBitIsr]
      R3[VanBusRx]
      D3[TVanPacketTxDesc]
    end

    subgraph "Collision Detection Logic"
      R[Read VanBusRx pin level] --> C1{p_stuffedByte < txDesc->p_eod?}
      C1 -- Yes --> C2{pinLevel == DOMINANT && lastSetLevel == RECESSIVE?}
      C2 -- Yes --> C3[Increment nCollisions and set firstCollisionAtBit]
      C3 --> C4[Transition State back to VAN_TX_WAITING]
      C2 -- No --> C5{pinLevel == RECESSIVE && lastSetLevel == DOMINANT?}
      C5 -- Yes --> C6[Mark bitError = true]
      C5 -- No --> C7[Mark bitOk = true]
    end

    subcode --- "Collision Detection Logic"
```

Sources: `[src/VanBusTx.cpp:103-132]()`

## Packet Completion and Cleanup (`FinishPacketTransmission`)

When the final byte/bit of a packet (`p_last`) is successfully transmitted without unrecoverable arbitration loss, `FinishPacketTransmission(TVanPacketTxDesc* txDesc)` is invoked.

This function handles:
- **Statistics Update**: Increments single or multiple collision counters (`VanBusTx.nSingleCollisions` or `VanBusTx.nMultipleCollisions`) if collisions occurred during transmission.
- **Queue Advancement**: Advances the transmission queue tail pointer via `VanBusTx._AdvanceTail()`.
- **Timer Disabling**: If no further packets remain in the transmission queue (`VanBusTx._tail->state == VAN_TX_DONE`), the TX timer interrupt is detached/stopped (`timerStop`, `timerDisable`, or `timer1_disable`).
- **Media Access Timestamp**: Updates `VanBusRx.SetLastMediaAccessAt()` to the current CPU cycle count, marking the local node as the last writer to the bus.
- **Receiver Restoration**: Re-attaches the RX pin interrupt (`attachInterrupt(digitalPinToInterrupt(VanBusRx.pin), RxPinChangeIsr, CHANGE)`) to resume normal packet reception from other bus devices.

Sources: `[src/VanBusTx.cpp:36-66]()`

---

# Page: Platform Abstraction (ESP8266 vs ESP32)

# Platform Abstraction (ESP8266 vs ESP32)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/VanBusRx.cpp](src/VanBusRx.cpp)
- [src/VanBusRx.h](src/VanBusRx.h)
- [src/VanBusTx.cpp](src/VanBusTx.cpp)

</details>



## Purpose and Scope
This page details the platform abstraction layer used in the `VanBus` library to support both the ESP8266 and ESP32 microcontroller architectures. Because VAN bus communication requires strict microsecond-level timing, bit-banging, interrupt service routine (ISR) execution from instruction RAM (`IRAM`), and low-overhead hardware register manipulation, the library encapsulates platform-specific differences using conditional compilation macros, architecture-specific timer APIs, and direct GPIO port register access.

Sources: `src/VanBusRx.h:27-70()`, `src/VanBusTx.cpp:11-186()`

---

## Conditional Compilation and Architecture Detection
The codebase distinguishes between target architectures primarily using the `ARDUINO_ARCH_ESP32` preprocessor macro defined by the ESP32 Arduino core. When `ARDUINO_ARCH_ESP32` is not defined, code paths default to ESP8266 (`ESP8266` / `ART_ARCH_ESP8266`).

```mermaid
graph TD
    Compile["Compilation Target"] --> CheckArch{"ARDUINO_ARCH_ESP32 defined?"}
    CheckArch -->|Yes| ESP32Path["ESP32 Code Path (ESP-IDF / XTENSA / RISC-V)"]
    CheckArch -->|No| ESP8266Path["ESP8266 Code Path (NONOS SDK / SDK 3.x)"]
    ESP32Path --> ESP32Timers["timerBegin / REG_WRITE / GPIO_OUT_W1TS_REG"]
    ESP8266Path --> ESP8266Timers["timer1_enable / GPOS / GPOC"]
```
Sources: `src/VanBusTx.cpp:11-33()`, `src/VanBusRx.h:67-70()`

---

## ISR RAM Placement (`IRAM_ATTR` / `ICACHE_RAM_ATTR`)
Interrupt service routines and time-critical helper functions executed during packet reception and transmission must reside in instruction RAM (`IRAM`) rather than flash memory. Accessing flash memory from an ISR can trigger cache misses, latency spikes, or hardware exceptions (LoadStoreError) on Xtensa architectures.

- On **ESP32**, standard ESP-IDF attribute macros (`IRAM_ATTR`) place functions into internal RAM.
- On **ESP8266**, the equivalent macro (`ICACHE_RAM_ATTR`) is used for functions such as `SendBitIsr()` and `FinishPacketTransmission()`.

Sources: `src/VanBusTx.cpp:36-69()`

---

## Hardware Timer APIs Across ESP-IDF Versions
The transmission subsystem relies on hardware timers to schedule the precise bit-banging clock (`VAN_TX_BIT_TIMER_TICKS`) for the VAN bus (125 kbit/s, 8 µs per bit slot). The initialization and control APIs differ significantly between ESP8266, legacy ESP-IDF (v2.x/v3.x), and modern ESP-IDF (v3.0+ / Arduino ESP32 v3.0.0+).

```mermaid
graph TD
    TimerSetup["TVanPacketTxQueue::Setup"] --> CheckESP32{"ARDUINO_ARCH_ESP32?"}
    CheckESP32 -->|Yes| CheckIDF{"ESP_ARDUINO_VERSION >= v3.0.0?"}
    CheckIDF -->|Yes| NewIDF["timerBegin(TX_TIMER_FREQ)<br/>timerAttachInterrupt(txTimer, &SendBitIsr)"]
    CheckIDF -->|No| OldIDF["timerBegin(0, TX_TIMER_DIVIDER, true)<br/>timerAttachInterrupt(txTimer, &SendBitIsr, true)"]
    CheckESP32 -->|No| ESP8266Timer["ESP8266 Timer1 API<br/>timer1_enable / timer1_write"]
```
Sources: `src/VanBusTx.cpp:11-33()`, `src/VanBusTx.cpp:51-58()`, `src/VanBusTx.cpp:176-186()`

Key variations handled in `[src/VanBusTx.cpp]()`:
- **ESP32 (v3.0.0+)**: Uses simplified `timerBegin(TX_TIMER_FREQ)` and `timerAttachInterrupt(txTimer, &SendBitIsr)` calls `[src/VanBusTx.cpp:177-179]()`.
- **ESP32 (Legacy v2.x)**: Requires explicit prescalers, alarm disable, and edge-triggered interrupt flags `[src/VanBusTx.cpp:180-185]()`.
- **Timer Teardown**: `FinishPacketTransmission()` checks version macros to call either `timerStop(txTimer)` and `timerAlarmDisable(txTimer)` on ESP32 or `timer1_disable()` on ESP8266 `[src/VanBusTx.cpp:51-58()()`.

---

## Fast GPIO Register Writes
Standard `digitalWrite()` functions introduce excessive software overhead and jitter. To achieve deterministic bit-banging during transmission (`SendBitIsr()`), the library uses direct hardware register writes.

```mermaid
graph TD
    WriteBit["SendBitIsr (Bit Value)"] --> PinState{"bit != 0 (Recessive?)"}
    PinState -->|Yes ESP32| ESP32Recessive["REG_WRITE(GPIO_OUT_W1TS_REG, 1 << txPin)"]
    PinState -->|Yes ESP8266| ESP8266Recessive["GPOS = (1 << txPin)"]
    PinState -->|No ESP32| ESP32Dominant["REG_WRITE(GPIO_OUT_W1TC_REG, 1 << txPin)"]
    PinState -->|No ESP8266| ESP8266Dominant["GPOC = (1 << txPin)"]
```
Sources: `src/VanBusTx.cpp:137-155()`

- **ESP32**: Utilizes atomic Set/Clear registers via `REG_WRITE(GPIO_OUT_W1TS_REG, ...)` and `REG_WRITE(GPIO_OUT_W1TC_REG, ...)` `[src/VanBusTx.cpp:140-151()()`.
- **ESP8266**: Uses direct GPIO Output Set (`GPOS`) and GPIO Output Clear (`GPOC`) hardware registers `[src/VanBusTx.cpp:142-153()()`.

---

## CPU Cycle Counting and Timing
Inter-frame space (IFS) validation and timeout measurements require high-resolution CPU cycle counting rather than `micros()`, which has too coarse a granularity and higher overhead.

- **`ESP.getCycleCount()`**: Queries the CPU cycle register directly.
- **`TIMER_BASE_CLK` & `CPU_F_FACTOR`**: Normalized scaling factors defined in `[src/VanBusRx.h:60-66]()` ensure cycle-to-microsecond conversions accommodate varying CPU frequencies (e.g., 80 MHz vs 160 MHz/240 MHz on ESP32 and ESP8266).
- **Inter-Frame Space Check**: `SendBitIsr()` calculates elapsed cycles since the last media access (`VanBusRx.GetLastMediaAccessAt()`) to enforce the mandatory idle window before transmission arbitration `[src/VanBusTx.cpp:71-88]()`.

Sources: `src/VanBusRx.h:60-66()`, `src/VanBusTx.cpp:71-88()`

---

# Page: Example Sketches

# Example Sketches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/SendPacket/SendPacket.ino](examples/SendPacket/SendPacket.ino)
- [examples/VanBusDump/ESP32_IDE.sh](examples/VanBusDump/ESP32_IDE.sh)
- [examples/VanBusDump/VanBusDump.ino](examples/VanBusDump/VanBusDump.ino)
- [extras/Scripts/ArduinoIdeEnv.sh](extras/Scripts/ArduinoIdeEnv.sh)

</details>



The `examples/` directory contains reference sketches demonstrating how to initialize `VanBusRx` and `VanBus` instances, configure hardware transceivers or voltage dividers, handle packet reception and transmission, and integrate higher-level applications like web servers and command interpreters on ESP8266 and ESP32 targets.

Sources: `[examples/VanBusDump/VanBusDump.ino:1-163]()`, `[examples/SendPacket/SendPacket.ino:1-155]()`

---

## 3.1. VanBusDump and SendPacket

The `VanBusDump` sketch provides a minimal, receive-only environment to inspect raw VAN bus frames via the serial interface (`[examples/VanBusDump/VanBusDump.ino:1-163]()`). It demonstrates transceiver wiring options (MCP2551, SN65HVD230, or a simple voltage divider), Wi-Fi disabling to reduce interrupt jitter `[examples/VanBusDump/VanBusDump.ino:120-129]()`, and polling the circular receive queue using `TVanPacketRxDesc` `[examples/VanBusDump/VanBusDump.ino:141-156]`.

The `SendPacket` sketch extends this by initializing the bidirectional `VanBus` facade (`[examples/SendPacket/SendPacket.ino:106-107]()`) to transmit custom packets onto the bus `[examples/SendPacket/SendPacket.ino:145]`. Specifically, it periodically broadcasts exterior temperature packets (`0x8A4`) to the multifunction display (MFD) while concurrently receiving and verifying bus traffic.

For deep technical details, pin configurations, and polling loops, see [VanBusDump and SendPacket](#3.1).

```mermaid
graph TD
    subgraph NaturalLanguage[""Natural Language Space"""]
    NL_Dump[""Raw Packet Dumper""]
    NL_Tx[""Temperature Packet Transmitter""]
    end

    subgraph CodeSpace[""Code Entity Space"""]
    CE_RxSetup[""VanBusRx.Setup(RX_PIN)""]
    CE_Receive[""VanBusRx.Receive(pkt)""]
    CE_Send[""VanBus.SyncSendPacket(0x8A4, ...)""]
    end

    NL_Dump --> CE_RxSetup
    NL_Dump --> CE_Receive
    NL_Tx --> CE_Send
```
Sources: `[examples/VanBusDump/VanBusDump.ino:1-163]()`, `[examples/SendPacket/SendPacket.ino:1-155]()`

---

## 3.2. PacketParser

The `PacketParser` sketch implements a full VAN packet decoder. It parses incoming frames based on their IDEN field, filters duplicates, renders ASCII-art satnav guidance instructions, and utilizes PROGMEM string tables for memory efficiency. 

For protocol decoding logic, filter configurations, and log examples, see [PacketParser](#3.2).

Sources: `[examples/VanBusDump/VanBusDump.ino:1-10]()`

---

## 3.3. DisplayNotifications

The `DisplayNotifications` sketch targets the MFD notification mechanism, handling message indices on packet `0x524` and managing cycling/repeating message sequences via an interactive serial command interface.

For command processing specifics and packet layout details, see [DisplayNotifications](#3.3).

Sources: `[examples/SendPacket/SendPacket.ino:1-10]()`

---

## 3.4. LiveWebPage Application

The `LiveWebPage` application is the largest reference project in the repository. It integrates a lightweight web server, WebSocket live data streaming, packet-to-JSON serialization, IR remote decoding (`IRrecv.ino`), and system diagnostics (`Esp.ino`).

For web UI architecture, JSON conversion rules, and Wi-Fi provisioning, see [LiveWebPage Application](#3.4).

Sources: `[examples/VanBusDump/VanBusDump.ino:65-70]()`, `[examples/SendPacket/SendPacket.ino:41-47]()`

---

## 3.5. IDE Helper Scripts and Environment Launchers

To simplify compilation and flashing across different target boards, individual example directories (such as `examples/VanBusDump/`) include helper shell scripts like `ESP32_IDE.sh` (`[examples/VanBusDump/ESP32_IDE.sh:1-19]()`). These scripts define target-specific board arguments (`BOARDSPEC`) and serial ports (`COMPORT`) before invoking the shared environment launcher `extras/Scripts/ArduinoIdeEnv.sh` (`[extras/Scripts/ArduinoIdeEnv.sh:1-19]()`).

```mermaid
graph TD
    subgraph LauncherSpace[""Script Execution Space"""]
    Script_Shell[""ESP32_IDE.sh / ESP8266_IDE.sh""]
    Script_Env[""ArduinoIdeEnv.sh""]
    end

    subgraph ArduinoCLI[""IDE Integration Space"""]
    Cmd_Prefs[""arduino --board BOARDSPEC --save-prefs""]
    Cmd_Launch[""arduino MAIN_INO""]
    end

    Script_Shell -->|sources| Script_Env
    Script_Env --> Cmd_Prefs
    Cmd_Prefs --> Cmd_Launch
```
Sources: `[examples/VanBusDump/ESP32_IDE.sh:1-20]`, `[extras/Scripts/ArduinoIdeEnv.sh:1-20]`

---

# Page: VanBusDump and SendPacket

# VanBusDump and SendPacket

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/SendPacket/SendPacket.ino](examples/SendPacket/SendPacket.ino)
- [examples/VanBusDump/ESP8266_IDE.sh](examples/VanBusDump/ESP8266_IDE.sh)
- [examples/VanBusDump/VanBusDump.ino](examples/VanBusDump/VanBusDump.ino)

</details>



## Purpose and Scope

This page covers the two foundational example sketches provided with the `VanBus` library: `VanBusDump` (`[examples/VanBusDump/VanBusDump.ino:1-165]()`) and `SendPacket` (`[examples/SendPacket/SendPacket.ino:1-155]()`). 

- `VanBusDump` demonstrates a minimal, receive-only setup that captures all raw packets on the PSA VAN bus, performs CRC checks and error repairs, prints a human-readable packet breakdown to the serial port, and periodically outputs queue and error statistics.
- `SendPacket` demonstrates both packet reception and active transmission by injecting exterior temperature packets (`0x8A4`) into the bus every 100 milliseconds while simultaneously reading incoming traffic.

---

## Hardware Wiring and Transceiver Options

Both examples support multiple physical layer connections between the ESP8266 or ESP32 microcontroller and the vehicle's VAN bus (typically found on pins 2 and 3 of ISO block "A" of the car radio/head unit) (`[examples/VanBusDump/VanBusDump.ino:11-33]`, `[examples/SendPacket/SendPacket.ino:11-36]()`).

1. **MCP2551 Transceiver**: Requires a 5V to 3.3V bidirectional level converter because the MCP2551 operates on 5V logic. The transceiver's `CRX` (RX) pin connects to the ESP board's receive GPIO, and `CTX` (TX) connects to the transmit GPIO (for `SendPacket`) (`[examples/VanBusDump/VanBusDump.ino:20-23]`, `[examples/SendPacket/SendPacket.ino:20-24]()`).
2. **SN65HVD230 Transceiver**: Operates directly on 3.3V logic. `CRX` and `CTX` can be wired directly to the microcontroller GPIO pins without level shifters (`[examples/VanBusDump/VanBusDump.ino:24-26]`, `[examples/SendPacket/SendPacket.ino:25-29]()`).
3. **Resistor Voltage Divider**: A simplified fallback using two 4.7 kΩ resistors forming a 1:2 voltage divider connecting the VAN DATA line to ground, feeding the GPIO pin (`[examples/VanBusDump/VanBusDump.ino:28-30]()`).

Note that for `SendPacket`, both RX and TX pins must be connected so the library can monitor bus activity and perform hardware arbitration (`[examples/SendPacket/SendPacket.ino:31-33]()`).

Sources: `[examples/VanBusDump/VanBusDump.ino:11-33]`, `[examples/SendPacket/SendPacket.ino:11-36]()`

---

## Wi-Fi Disabling for Interrupt Latency Control

Because VAN bus packet decoding relies on strict, microsecond-accurate edge timing handled by low-level Interrupt Service Routines (ISRs), Wi-Fi stack background tasks on ESP8266/ESP32 devices introduce jitter that leads to CRC errors. Both examples explicitly shut down the Wi-Fi subsystem during `setup()` (`[examples/VanBusDump/VanBusDump.ino:120-130]`, `[examples/SendPacket/SendPacket.ino:88-97]()`):

```cpp
WiFi.disconnect(true);
delay(1);
WiFi.mode(WIFI_OFF);
delay(1);
#ifdef ARDUINO_ARCH_ESP8266
  WiFi.forceSleepBegin();
  delay(1);
#endif
```

Sources: `[examples/VanBusDump/VanBusDump.ino:120-130]`, `[examples/SendPacket/SendPacket.ino:88-97]()`

---

## VanBusDump Implementation (`VanBusDump.ino`)

`VanBusDump` utilizes the receive-only `VanBusRx` facade (`[examples/VanBusDump/VanBusDump.ino:71-71]()`). 

### Pin Configuration and Setup
Depending on the target architecture (ESP32 vs. ESP8266 / Wemos D1 mini), `RX_PIN` is configured (e.g., `GPIO 4` / `D2` on ESP8266, `GPIO 21` on ESP32). `VanBusRx.Setup(RX_PIN)` initializes the receiver, and `VanBusRx.SetTxPinRecessive(TX_PIN)` defines the idle pin state (`[examples/VanBusDump/VanBusDump.ino:75-136]()`).

### Polling Loop and Statistics
The `loop()` function continuously polls `VanBusRx.Receive(pkt)` to extract incoming descriptor packets (`[examples/VanBusDump/VanBusDump.ino:139-156]()`):
- `pkt.CheckCrcAndRepair()` validates and attempts single-bit error corrections.
- `pkt.DumpRaw(Serial)` prints formatted protocol metrics (sequence numbers, queue fill status, SOF, IDEN, command flags, data bytes, CRC status) to the serial monitor.
- Every 10 seconds, `VanBusRx.DumpStats(Serial)` prints cumulative buffer overruns, noise errors, and reception statistics (`[examples/VanBusDump/VanBusDump.ino:158-163]()`).

```mermaid
graph TD
    Start["setup()"] --> DisconnectWiFi["WiFi.mode(WIFI_OFF)"]
    DisconnectWiFi --> InitRx["VanBusRx.Setup(RX_PIN)"]
    InitRx --> MainLoop["loop()"]
    MainLoop --> PollRx{"VanBusRx.Receive(pkt)"}
    PollRx -- "Yes" --> CheckCRC["pkt.CheckCrcAndRepair()"]
    CheckCRC --> DumpRaw["pkt.DumpRaw(Serial)"]
    DumpRaw --> CheckTimer["10s interval elapsed?"]
    PollRx -- "No" --> CheckTimer
    CheckTimer -- "Yes" --> DumpStats["VanBusRx.DumpStats(Serial)"]
    CheckTimer -- "No" --> MainLoop
    DumpStats --> MainLoop
```
Sources: `[examples/VanBusDump/VanBusDump.ino:71-163]()`

---

## SendPacket Implementation (`SendPacket.ino`)

`SendPacket` utilizes the full bi-directional `VanBus` facade (`[examples/SendPacket/SendPacket.ino:47-47]()`) to receive bus traffic while injecting periodic exterior temperature payloads.

### Setup and Pin Assignment
`VanBus.Setup(RX_PIN, TX_PIN)` initializes both the reception line and the transmission line (`[examples/SendPacket/SendPacket.ino:106-106]()`).

### Transmit Loop (`SyncSendPacket`)
In the `loop()` function, every 100 milliseconds, the sketch alternates an exterior temperature value between 8°C and 16°C, calculates the encoded wire byte (`byteToSend = temperatureValue * 2 + 0x50`), builds a raw payload array, and transmits it using `VanBus.SyncSendPacket(...)` targeting IDEN `0x8A4` (Exterior Temperature packet directed to the Multifunction Display / MFD) (`[examples/SendPacket/SendPacket.ino:129-146]()`):

```cpp
const uint8_t rmtTemperatureBytes[] = {0x0F, 0x07, 0x00, 0x00, 0x00, 0x00, (uint8_t)byteToSend};
VanBus.SyncSendPacket(0x8A4, 0x08, rmtTemperatureBytes, sizeof(rmtTemperatureBytes));
```

```mermaid
graph TD
    Setup["VanBus.Setup(RX_PIN, TX_PIN)"] --> Loop["loop()"]
    Loop --> RxPoll{"VanBus.Receive(pkt)"}
    RxPoll -- "Yes" --> ProcessRx["pkt.CheckCrcAndRepair() & DumpRaw()"]
    RxPoll -- "No" --> TxCheck{"100ms interval elapsed?"}
    ProcessRx --> TxCheck
    TxCheck -- "Yes" --> CalcTemp["Compute temperature byte (8C or 16C)"]
    CalcTemp --> SendPacket["VanBus.SyncSendPacket(0x8A4, 0x08, rmtTemperatureBytes, ...)"]
    SendPacket --> StatsCheck{"10s interval elapsed?"}
    TxCheck -- "No" --> StatsCheck
    StatsCheck -- "Yes" --> DumpStats["VanBus.DumpStats(Serial)"]
    StatsCheck -- "No" --> Loop
    DumpStats --> Loop
```
Sources: `[examples/SendPacket/SendPacket.ino:47-154]()`

---

## Code Entity Mapping

The following diagram bridges the high-level concepts of monitoring and transmission to the exact class and method names implemented in the library core and utilized by the example sketches.

```mermaid
graph TB
    subgraph "Sketch Layer"
        VD["VanBusDump.ino"]
        SP["SendPacket.ino"]
    end

    subgraph "Facade Layer"
        VB_RX["VanBusRxFacade"]
        VB_FULL["VanBusFacade"]
    end

    subgraph "Core Subsystems"
        RX_SYS["TVanPacketRxQueue / VanBusRx"]
        TX_SYS["TVanPacketTxQueue / VanBusTx"]
    end

    VD -->|"VanBusRx.Setup(RX_PIN)"| VB_RX
    VD -->|"VanBusRx.Receive(pkt)"| RX_SYS
    VD -->|"VanBusRx.DumpStats(Serial)"| RX_SYS

    SP -->|"VanBus.Setup(RX_PIN, TX_PIN)"| VB_FULL
    SP -->|"VanBus.Receive(pkt)"| RX_SYS
    SP -->|"VanBus.SyncSendPacket(...)"| TX_SYS
    SP -->|"VanBus.DumpStats(Serial)"| VB_FULL
```
Sources: `[examples/VanBusDump/VanBusDump.ino:134-163]`, `[examples/SendPacket/SendPacket.ino:106-154]()`

---

# Page: PacketParser

# PacketParser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/PacketParser/ESP32_IDE.sh](examples/PacketParser/ESP32_IDE.sh)
- [examples/PacketParser/PacketFilter.ino](examples/PacketParser/PacketFilter.ino)
- [examples/PacketParser/PacketParser.ino](examples/PacketParser/PacketParser.ino)
- [examples/PacketParser/example_log.txt](examples/PacketParser/example_log.txt)

</details>



## Purpose and Scope

The `PacketParser` example sketch (`examples/PacketParser/PacketParser.ino`) serves as a comprehensive, full-featured VAN packet decoder for the `VanBus` library. Unlike simple dumper utilities, `PacketParser` interprets raw telemetry payloads received from the PSA VAN comfort bus (such as instrument panels, power trains, body control units, audio/telematics, and satellite navigation systems), formatting them into human-readable text on the serial console.

Sources: `examples/PacketParser/PacketParser.ino:1-47`()

---

## Architecture and Data Flow

The sketch retrieves raw packets from the `VanBusRx` reception queue, checks them against user-defined filters, handles duplicate suppression, dispatches them based on their VAN IDEN field, and renders specialized ASCII graphics or textual interpretations.

```mermaid
graph TD
    RxQueue["VanBusRx Queue"] -->|TVanPacketRxDesc| Loop["PacketLoop / PacketParser.ino"]
    Loop -->|iden| Filter["IsPacketSelected() / PacketFilter.ino"]
    Filter -->|Filtered Out| Discard["Discard Packet"]
    Filter -->|Accepted| Parse["ParseVanPacket Switch"]
    Parse -->|Duplicate Check| Dup["Duplicate Suppression"]
    Parse -->|Text Formatting| Progmem["PROGMEM String Tables"]
    Parse -->|Specialized Decodes| Satnav["Satnav Guidance ASCII / Decoders"]
    Dup --> Console["Serial Monitor Output"]
    Progmem --> Console
    Satnav --> Console
```
*Figure 1: PacketParser data flow from hardware receiver queue through filtering, parsing, and console rendering.*

Sources: `examples/PacketParser/PacketParser.ino:1-189`(), `examples/PacketParser/PacketFilter.ino:1-102`()

---

## Packet Parsing and IDEN Dispatch

Incoming packets are categorized via a parse result enumeration (`VanPacketParseResult_t`), which distinguishes successful decodes, duplicate packets, CRC errors, unexpected lengths, and unrecognized identifiers.

```c
enum VanPacketParseResult_t
{
    VAN_PACKET_DUPLICATE  = 1,                 // Packet was the same as the last with this IDEN field
    VAN_PACKET_PARSE_OK = 0,                   // Packet was parsed OK
    VAN_PACKET_PARSE_CRC_ERROR = -1,           // Packet had a CRC error
    VAN_PACKET_PARSE_UNEXPECTED_LENGTH = -2,   // Packet had unexpected length
    VAN_PACKET_PARSE_UNRECOGNIZED_IDEN = -3,   // Packet had unrecognized IDEN field
    VAN_PACKET_PARSE_TO_BE_DECODED = -4        // IDEN recognized but parsing not yet known
};
```

The sketch maps numerous PSA VAN identifiers (`#define` constants) covering vehicle status, air conditioning, audio, and navigation:

* **Engine & Instrument Cluster:** `ENGINE_IDEN` (`0x8A4`), `DASHBOARD_IDEN` (`0x824`), `WHEEL_SPEED_IDEN` (`0x744`), `ODOMETER_IDEN` (`0x8FC`)
* **Body & Lighting:** `LIGHTS_STATUS_IDEN` (`0x4FC`), `COM2000_IDEN` (`0x450`), `CAR_STATUS1_IDEN` (`0x564`), `CAR_STATUS2_IDEN` (`0x524`)
* **Audio & Head Unit:** `HEAD_UNIT_IDEN` (`0x554`), `AUDIO_SETTINGS_IDEN` (`0x4D4`), `CDCHANGER_IDEN` (`0x4EC`), `DEVICE_REPORT` (`0x8C4`)
* **Navigation & MFD:** `SATNAV_GUIDANCE_IDEN` (`0x64E`), `SATNAV_GPS_INFO` (`0xB0E`), `MFD_LANGUAGE_UNITS_IDEN` (`0x984`)

Sources: `examples/PacketParser/PacketParser.ino:79-125`()

---

## Duplicate Suppression & PROGMEM String Tables

To prevent the serial console from flooding with repetitive static frames (such as constant door or lighting status broadcasts), `PacketParser` implements duplicate suppression by tracking previous payloads per IDEN. 

To conserve dynamic RAM (SRAM) on microcontrollers like the ESP8266, constant string literals and lookup tables are stored in flash memory using `PROGMEM` macros and retrieved via helpers:

```c
static const char PROGMEM emptyStr[] = "";
static const char PROGMEM indentStr[] = "    ";
static const char PROGMEM onStr[] = "ON";
static const char PROGMEM offStr[] = "OFF";
static const char PROGMEM yesStr[] = "YES";
static const char PROGMEM noStr[] = "NO";
```

Formatting helpers like `ToStr()`, `ToHexStr()`, and `_floor()` safely format numerical values into static conversion buffers for serial printing.

Sources: `examples/PacketParser/PacketParser.ino:127-188`()

---

## Packet Filtering (`PacketFilter.ino`)

The `PacketFilter.ino` module implements `IsPacketSelected()`, which supports multiple filter modes to isolate specific subsystems or suppress noisy IDs.

```mermaid
graph TD
    Incoming["Incoming IDEN"] --> FilterCheck["IsPacketSelected() / PacketFilter.ino"]
    FilterCheck --> ModeSelect{VanPacketFilter_t Mode}
    ModeSelect -->|VAN_PACKETS_ALL_VAN_PKTS| AllFilter["Allow All Except Blacklist"]
    ModeSelect -->|VAN_PACKETS_NO_VAN_PKTS| NoneFilter["Block All Except Whitelist"]
    ModeSelect -->|VAN_PACKETS_HEAD_UNIT_PKTS| HuFilter["Isolate Head Unit & Audio"]
    ModeSelect -->|VAN_PACKETS_AIRCON_PKTS| AcFilter["Isolate Climate Control"]
    AllFilter --> Decision["Return boolean match"]
    NoneFilter --> Decision
    HuFilter --> Decision
    AcFilter --> Decision
```
*Figure 2: Packet filtering decision flow across different `VanPacketFilter_t` configurations.*

Sources: `examples/PacketParser/PacketFilter.ino:4-102`()

---

## Log Output Analysis (`example_log.txt`)

The `example_log.txt` file records a live serial output session from the packet parser. It demonstrates real-time decoding of MFD language settings, device reports, and audio configuration frames alongside queue statistics and error rates:

```text
13:59:50.120 -> received pkts: 39366, corrupt: 0 (0.000%), repaired: 0 (---%) [SB:0, DCB:0, TCB:0, DSB:0], UCB:0, overall: 0 (0.000%), avg1bit: 690, maxQueued: 8/15
14:00:14.875 -> --> MFD language and units: language=DUTCH, units=CELSIUS KILOMETRES_METRES 24_H_CLOCK
14:00:14.875 -> Raw: #9487 ( 8/15)  5(10) 0E 984 8 (W-0) 00-00-00-06-08:D0-C8 NO_ACK OK D0C8 CRC_OK
14:00:21.703 -> --> Audio settings: power=ON, tape=PRESENT, cd=NOT_PRESENT, source=TUNER, ext_mute=OFF, mute=OFF,
14:00:21.703 ->     volume=0(UPD), audio_menu=CLOSED, bass=0, treble=0, loudness=OFF, fader=0, balance=0, auto_volume=ON
14:00:21.703 -> Raw: #9523 (14/15) 11(16) 0E 4D4 E (RA0) 80-0C-01-00-31-80-3F-3F-3F-3F-80:E3-1E ACK OK E31E CRC_OK
```

Each parsed entry correlates the decoded parameters (e.g., volume, power state, tuner source) directly with the raw packet sequence number, length, IDEN, command flags, payload bytes, and CRC verification status.

Sources: `examples/PacketParser/example_log.txt:1-72`()

---

# Page: DisplayNotifications

# DisplayNotifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/DisplayNotifications/DisplayNotifications.ino](examples/DisplayNotifications/DisplayNotifications.ino)
- [examples/DisplayNotifications/ESP32_IDE.sh](examples/DisplayNotifications/ESP32_IDE.sh)

</details>



## Purpose and Scope

The `DisplayNotifications` example sketch (`examples/DisplayNotifications/DisplayNotifications.ino`) demonstrates how to transmit Multifunction Display (MFD) warning and information notification packets onto the PSA VAN bus using the `VanBus` library. It implements packet construction for MFD notifications (`0x524`) and exterior temperature values (`0x8A4`), manages message index sequences with gap-skipping, provides automated cycling and repeating modes, and exposes an interactive serial command interface for runtime control.

Sources: `[examples/DisplayNotifications/DisplayNotifications.ino:1-37]()`

---

## Wiring and Transceiver Setup

The sketch supports physical connection to the VAN bus via two primary transceiver configurations on ESP8266 or ESP32 boards:

1. **MCP2551 Transceiver**: Requires a 5V-to-3.3V logic level converter. The receive pin (`CRX`/`RXD`) connects through the converter to `RX_PIN`, and the transmit pin (`CTX`/`TXD`) connects through the converter to `TX_PIN`.
2. **SN65HVD230 Transceiver**: Operates directly at 3.3V logic. `CRX`/`RXD` connects directly to `RX_PIN`, and `CTX`/`TXD` connects directly to `TX_PIN`.

Board-specific pin macro mappings are defined conditionally for ESP32 and ESP8266 targets:
- For ESP32 (non-S2): `RX_PIN` is `GPIO_NUM_21`, `TX_PIN` is `GPIO_NUM_16`.
- For ESP32-S2: `RX_PIN` is `GPIO_NUM_33`, `TX_PIN` is `GPIO_NUM_18`.
- For ESP8266 (`ARDUINO_ARCH_ESP32` not defined): `RX_PIN` is `D2`, `TX_PIN` is `D3`.

Sources: `[examples/DisplayNotifications/DisplayNotifications.ino:11-65]()`

---

## Packet Construction and Transmission

Two core packet-transmission routines handle low-level communication with vehicle displays:

- `SendExteriorTemperatureMessage(int temperatureValue)`: Encodes the temperature value into packet `0x8A4` with command byte `0x08` using `VanBus.SyncSendPacket` [examples/DisplayNotifications/DisplayNotifications.ino:67-74]().
- `SendMfdNotificationMessage(uint8_t msgIdx)`: Constructs a 16-byte payload for packet `0x524` where the message index `msgIdx` is placed at index 9, dispatched via `VanBus.SyncSendPacket` [examples/DisplayNotifications/DisplayNotifications.ino:76-82]().

```mermaid
graph TD
  A["SendExteriorTemperatureMessage"] -->|Computes byteToSend| B["VanBus.SyncSendPacket(0x8A4)"]
  C["SendMfdNotificationMessage"] -->|Builds rmtMessageBytes| D["VanBus.SyncSendPacket(0x524)"]

  classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[examples/DisplayNotifications/DisplayNotifications.ino:67-82]()`

---

## Message Index Management and Cycling Logic

MFD notifications are referenced by index values ranging from `MSG_ID_START` (`0x00`) to `MSG_ID_END` (`0x7F`), with `MSG_ID_INVALID` defined as `0x80`. 

Because certain bit indices (`0x48` through `0x4F`) never occur in valid MFD messaging hardware, navigation helper functions explicitly skip this range:
- `NextMfdNotificationMessageIndex(uint8_t msgIdx)`: Increments the index, handles the `0x48`–`0x4F` gap, and wraps around to `MSG_ID_START` if it exceeds `MSG_ID_END` [examples/DisplayNotifications/DisplayNotifications.ino:88-95]().
- `PreviousMfdNotificationMessageIndex(uint8_t msgIdx)`: Decrements the index, handles the gap in reverse, and wraps to `MSG_ID_END` [examples/DisplayNotifications/DisplayNotifications.ino:97-104]().

Automated loops manage timing:
- `CycleMessage(bool restart)`: Triggers the next sequential notification every 1,000 milliseconds using `millis()` [examples/DisplayNotifications/DisplayNotifications.ino:106-125]().
- `RepeatMessage(uint8_t msgIdx)`: Re-triggers the active message every 7,000 milliseconds (preceded by sending `MSG_ID_INVALID` to reset display state) to keep a notification permanently visible [examples/DisplayNotifications/DisplayNotifications.ino:127-140]().

Sources: `[examples/DisplayNotifications/DisplayNotifications.ino:84-140]()`

---

## Serial Command Interface

An interactive command interface reads user input from the hardware serial port (`Serial`) to control sketch behavior at runtime.

```mermaid
graph TD
  A["RecvOneChar"] -->|Reads Serial| B{{"Command Evaluator"}}
  B -->|n| C["Next Message"]
  B -->|p| D["Previous Message"]
  B -->|c| E["Enable Cycling Mode"]
  B -->|s| F["Stop Cycling Mode"]
  B -->|h| G["printUsage"]

  classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[examples/DisplayNotifications/DisplayNotifications.ino:142-156]()`

---

## IDE Environment Launcher

The helper script `ESP32_IDE.sh` configures the Arduino IDE environment specifically for the Lilygo TTGO T7 V1.3 Mini32 target board, setting up compilation flags (CPU frequency 240MHz, flash frequency 80MHz, 4M flash size) and launching the build environment via `extras/Scripts/ArduinoIdeEnv.sh` [examples/DisplayNotifications/ESP32_IDE.sh:1-19]().

Sources: `[examples/DisplayNotifications/ESP32_IDE.sh:1-19]()`

---

# Page: LiveWebPage Application

# LiveWebPage Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/LiveWebPage/Config.h](examples/LiveWebPage/Config.h)
- [examples/LiveWebPage/LiveWebPage.ino](examples/LiveWebPage/LiveWebPage.ino)

</details>



The `LiveWebPage` application located in `examples/LiveWebPage/` [examples/LiveWebPage/LiveWebPage.ino:1-64]() is the most advanced and feature-rich example provided by the VanBus library. Its purpose is to host an embedded web server and WebSocket live dashboard on an ESP8266 or ESP32 microcontroller, translating raw PSA VAN bus traffic into structured JSON payloads that update a browser client in real time [examples/LiveWebPage/LiveWebPage.ino:16-24]().

As a parent page, this document provides a high-level overview of the application's architecture and sub-systems. Detailed technical specifications are delegated to the dedicated child pages.

---

## 1. Application Architecture & Big Picture

The `LiveWebPage` application integrates multiple subsystems into a cohesive real-time diagnostic hub. At its core, it initializes hardware pins for VAN packet reception (`VanBusRx`), manages Wi-Fi connectivity and configuration parameters (`Config.h`), instantiates an HTTP web server (`webServer`), runs a WebSocket server on port 81, and optionally decodes infrared signals from a car head unit remote alongside local ESP diagnostic metrics.

The following diagram bridges the natural language description of the application components to their actual code entities and files within the codebase:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["Wi-Fi Configuration"] -->|Credentials| B["Network Connection"]
    C["VAN Bus Receiver"] -->|Raw Packets| D["JSON Serializer"]
    E["Web Dashboard"] -->|WebSocket Port 81| F["Event Dispatcher"]
    end

    subgraph "CodeEntitySpace"
    ConfigH["Config.h"] -->|WifiConfig| WiFiLib["WiFi.h / ESP8266WiFi.h"]
    VanRx["VanBusRx.h"] -->|PacketToJson.ino| JsonBuff["jsonBuffer[4096]"]
    WebPage["LiveWebPage.ino"] -->|FancyWebSocket| WebSocketsServer["WebSocketsServer.h"]
    webServerInstance["webServer"] -->|HTTP Endpoints| HTMLBlob["webpage[] PROGMEM"]
    end

    A -.-> ConfigH
    B -.-> WiFiLib
    C -.-> VanRx
    D -.-> JsonBuff
    E -.-> FancyWebSocket
    F -.-> WebSocketsServer
```
*Title: Architecture-to-Code Mapping for LiveWebPage*

Sources: `examples/LiveWebPage/LiveWebPage.ino:66-122`, `examples/LiveWebPage/Config.h:1-62`

---

## 2. Packet-to-JSON Conversion and Filtering

Incoming VAN packets captured by `VanBusRx` [examples/LiveWebPage/LiveWebPage.ino:80-80]() must be translated into a format suitable for web consumption. The application uses dedicated serialization logic to map distinct identifier (`IDEN`) values and payload bytes into structured JSON objects. Because certain payloads—such as satellite navigation guidance instructions—contain extensive data structures, a large character buffer (`jsonBuffer`) is allocated [examples/LiveWebPage/LiveWebPage.ino:114-116](). 

To prevent serial console flooding and manage WebSocket bandwidth, filtering mechanisms allow developers to select specific subsets of VAN packets to process or display [examples/LiveWebPage/Config.h:124-150]().

For detailed information on per-IDEN serialization routines, buffer sizing considerations, identifier definitions, and serial dump filtering, see [Packet-to-JSON Conversion and Filtering](#3.4.1).

Sources: `examples/LiveWebPage/LiveWebPage.ino:114-116`, `examples/LiveWebPage/Config.h:124-150`

---

## 3. Web UI, WebSockets and Wi-Fi

The application serves an embedded HTML/JavaScript single-page application directly from program memory (`PROGMEM`) [examples/LiveWebPage/LiveWebPage.ino:124-124](). Client-side communication relies on a custom wrapper class named `FancyWebSocket` [examples/LiveWebPage/LiveWebPage.ino:131-164]() which binds incoming event names and dispatches updates directly into the Document Object Model via `writeToDom()` [examples/LiveWebPage/LiveWebPage.ino:169-172](). The server provides HTTP endpoints for standard page requests and dump-only views [examples/LiveWebPage/LiveWebPage.ino:119-122]().

Network connectivity is established via `WifiConfig()` in `Config.h` [examples/LiveWebPage/Config.h:53-62](), supporting both DHCP mode and static IP configurations tailored for mobile hotspots or Windows Internet Connection Sharing (ICS) [examples/LiveWebPage/Config.h:19-51]().

For detailed information on the embedded web UI layout, WebSocket message dispatching, HTTP routing, and Wi-Fi provisioning, see [Web UI, WebSockets and Wi-Fi](#3.4.2).

Sources: `examples/LiveWebPage/LiveWebPage.ino:119-172`, `examples/LiveWebPage/Config.h:1-63`

---

## 4. IR Remote and ESP Diagnostics

Beyond monitoring VAN bus traffic, the `LiveWebPage` application extends its utility by incorporating peripheral inputs and system monitoring. Infrared decoding logic (`IRrecv.ino`) parses remote control button presses originating from PSA head units, mapping physical key presses to identifiable hash values [examples/LiveWebPage/Config.h:65-122](). Simultaneously, system diagnostic routines (`Esp.ino`) monitor internal ESP parameters such as heap fragmentation, free memory, and uptime, streaming these health metrics alongside bus data to the web dashboard.

For detailed information on infrared receiver pin configurations, signal decoding, and ESP diagnostic reporting, see [IR Remote and ESP Diagnostics](#3.4.3).

Sources: `examples/LiveWebPage/Config.h:65-128`

---

# Page: Packet-to-JSON Conversion and Filtering

# Packet-to-JSON Conversion and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/LiveWebPage/PacketFilter.ino](examples/LiveWebPage/PacketFilter.ino)
- [examples/LiveWebPage/PacketToJson.ino](examples/LiveWebPage/PacketToJson.ino)
- [examples/LiveWebPage/VanIden.h](examples/LiveWebPage/VanIden.h)

</details>



## Purpose and Scope
This section details the packet serialization and filtering architecture implemented in the `LiveWebPage` example application. Specifically, it covers per-IDEN JSON serialization in `PacketToJson.ino`, buffer sizing and parse result statuses, hardware/bus identifiers defined in `VanIden.h`, and serial dump filtering managed by `PacketFilter.ino`. These subsystems translate raw binary PSA VAN bus frames into structured, web-ready JSON objects and control which frames are processed or printed to the serial monitor.

Sources: [`examples/LiveWebPage/PacketToJson.ino:1-20](), [`examples/LiveWebPage/PacketFilter.ino:1-8](), [`examples/LiveWebPage/VanIden.h:1-38]()

---

## 1. VAN Identifiers (`VanIden.h`)
The PSA VAN bus relies on 12-bit packet identifiers (`IDEN`) to distinguish between different message types and source/destination ECUs. The `VanIden.h` header defines these hexadecimal constants, which are used across both the packet parser and the filter logic [examples/LiveWebPage/VanIden.h:1-38].

Key identifiers include:
- **Vehicle & Engine Control:** `VIN_IDEN` (`0xE24`), `ENGINE_IDEN` (`0x8A4`), `ODOMETER_IDEN` (`0x8FC`), `WHEEL_SPEED_IDEN` (`0x744`) [examples/LiveWebPage/VanIden.h:3-31].
- **Body & Comfort Systems:** `COM2000_IDEN` (`0x450`), `LIGHTS_STATUS_IDEN` (`0x4FC`), `AIRCON1_IDEN` (`0x464`), `AIRCON2_IDEN` (`0x4DC`) [examples/LiveWebPage/VanIden.h:6-32].
- **Infotainment & Navigation:** `HEAD_UNIT_IDEN` (`0x554`), `CDCHANGER_IDEN` (`0x4EC`), `SATNAV_GUIDANCE_IDEN` (`0x64E`), `SATNAV_GPS_INFO` (`0xB0E`) [examples/LiveWebPage/VanIden.h:12-37].

Sources: [`examples/LiveWebPage/VanIden.h:1-38]()

---

## 2. Per-IDEN JSON Serialization (`PacketToJson.ino`)
To expose bus activity over WebSockets and HTTP endpoints, raw packets are parsed and converted into lightweight JSON strings. `PacketToJson.ino` provides the core data structures and helper utilities for this transformation [examples/LiveWebPage/PacketToJson.ino:1-200].

### Parse Results and Handler Structures
Every parse operation yields a status defined by `VanPacketParseResult_t` [examples/LiveWebPage/PacketToJson.ino:9-20]:
```cpp
enum VanPacketParseResult_t
{
    VAN_PACKET_NO_CONTENT  = 2, // Packet is OK but contains no useful (new) content
    VAN_PACKET_DUPLICATE  = 1, // Packet was the same as the last with this IDEN field
    VAN_PACKET_PARSE_OK = 0,  // Packet was parsed OK
    VAN_PACKET_PARSE_CRC_ERROR = -1,  // Packet had a CRC error
    VAN_PACKET_PARSE_UNEXPECTED_LENGTH = -2,  // Packet had unexpected length
    VAN_PACKET_PARSE_UNRECOGNIZED_IDEN = -3,  // Packet had unrecognized IDEN field
    VAN_PACKET_PARSE_TO_BE_DECODED = -4,  // IDEN recognized but correct parsing unknown
    VAN_PACKET_PARSE_JSON_TOO_LONG = -5,  // Parsing into JSON overflows 'jsonBuffer'
    VAN_PACKET_PARSE_FRAGMENT_MISSED = -6  // Missed at least one fragment of multi-fragment message
};
```

Parsers conform to the `TPacketParser` function pointer signature, taking a packet descriptor reference, a target character buffer, and the buffer length [examples/LiveWebPage/PacketToJson.ino:22]:
```cpp
typedef VanPacketParseResult_t (*TPacketParser)(TVanPacketRxDesc&, char*, const int);
```

Specific IDENs are mapped to handlers using `IdenHandler_t`, which tracks the expected data length, duplicate suppression configuration, previous data states, and parser callbacks [examples/LiveWebPage/PacketToJson.ino:24-33]:
```cpp
struct IdenHandler_t
{
    uint16_t iden;
    const char* idenStr;
    int dataLen;
    bool ignoreDups;
    TPacketParser parser;
    int prevDataLen;
    uint8_t* prevData;
};
```

### Formatting Helpers and Memory Efficiency
To conserve dynamic RAM (SRAM) on the ESP8266/ESP32, string constants are stored in flash memory using PROGMEM macro wrappers (`emptyStr`, `commaStr`, `onStr`, `offStr`, `openStr`, `closedStr`, etc.) [examples/LiveWebPage/PacketToJson.ino:35-55]. Overloaded `ToStr()`, `ToBcdStr()`, and `ToHexStr()` utilities safely format numeric payload fields into statically allocated internal buffers [examples/LiveWebPage/PacketToJson.ino:68-135]. Pretty-printing utility `PrintJsonText()` handles indentation formatting for serial debugging [examples/LiveWebPage/PacketToJson.ino:159-178].

Sources: [`examples/LiveWebPage/PacketToJson.ino:1-200]()

```mermaid
graph TD
    RawPacket["TVanPacketRxDesc Packet"] --> CheckIden["Lookup IDEN in IdenHandler_t"]
    CheckIden --> Found{"IDEN Recognized?"}
    Found -->|No| Unrec["Return VAN_PACKET_PARSE_UNRECOGNIZED_IDEN"]
    Found -->|Yes| CheckDup{"Duplicate Check & ignoreDups"}
    CheckDup -->|Match| DupRes["Return VAN_PACKET_DUPLICATE"]
    CheckDup -->|New Data| ExecParser["Invoke TPacketParser Callback"]
    ExecParser --> BufferCheck{"jsonBuffer Overflow?"}
    BufferCheck -->|Yes| Overflow["Return VAN_PACKET_PARSE_JSON_TOO_LONG"]
    BufferCheck -->|No| Success["Return VAN_PACKET_PARSE_OK & JSON String"]

    subgraph "Code Entities"
        CheckIden
        ExecParser
        VanPacketParseResult_t
        IdenHandler_t
    end
```
Sources: [`examples/LiveWebPage/PacketToJson.ino:9-33](), [`examples/LiveWebPage/PacketToJson.ino:159-178]()

---

## 3. Packet Filtering (`PacketFilter.ino`)
To prevent flooding the serial monitor or WebSocket channel, `PacketFilter.ino` implements `IsPacketSelected()`, which filters incoming VAN packets based on their 12-bit identifier and selected filter mode [examples/LiveWebPage/PacketFilter.ino:8-181].

```cpp
bool IsPacketSelected(uint16_t iden, VanPacketFilter_t filter)
```

The filter function supports multiple predefined filtering profiles:
- `VAN_PACKETS_ALL_VAN_PKTS`: Permits all frames except those explicitly commented out in the exclusion block [examples/LiveWebPage/PacketFilter.ino:10-57].
- `VAN_PACKETS_NO_VAN_PKTS`: Suppresses all frames except an explicit whitelist [examples/LiveWebPage/PacketFilter.ino:59-106].
- `VAN_PACKETS_HEAD_UNIT_PKTS`: Focuses specifically on head-unit and audio-related communication (`HEAD_UNIT_IDEN`, `HEAD_UNIT_STALK_IDEN`, `AUDIO_SETTINGS_IDEN`) while excluding engine and aircon telemetry [examples/LiveWebPage/PacketFilter.ino:108-155].
- `VAN_PACKETS_AIRCON_PKTS`: Isolates climate control frames (`AIRCON1_IDEN`, `AIRCON2_IDEN`, `AIR_CONDITIONER_DIAG_IDEN`) [examples/LiveWebPage/PacketFilter.ino:157-181].

Sources: [`examples/LiveWebPage/PacketFilter.ino:8-181]()

```mermaid
graph TD
    RxIsr["VanBusRx Reception Queue"] --> FilterInvoke["IsPacketSelected(iden, filter)"]
    FilterInvoke --> ModeCheck{Filter Mode}
    ModeCheck -->|VAN_PACKETS_ALL_VAN_PKTS| AllBlock["Evaluate Exclusion List"]
    ModeCheck -->|VAN_PACKETS_NO_VAN_PKTS| NoneBlock["Evaluate Whitelist"]
    ModeCheck -->|VAN_PACKETS_HEAD_UNIT_PKTS| HuBlock["Filter Head Unit & Audio IDENs"]
    ModeCheck -->|VAN_PACKETS_AIRCON_PKTS| AcBlock["Filter Aircon IDENs"]
    
    AllBlock --> Decision{Pass?}
    NoneBlock --> Decision
    HuBlock --> Decision
    AcBlock --> Decision
    
    Decision -->|True| PrintSerial["Serialize to JSON & Output to Serial/WebSocket"]
    Decision -->|False| Drop["Discard Packet Silently"]

    subgraph "Code Entities"
        FilterInvoke
        IsPacketSelected
        VanIden.h
    end
```
Sources: [`examples/LiveWebPage/PacketFilter.ino:8-181](), [`examples/LiveWebPage/VanIden.h:3-37]()

---

# Page: Web UI, WebSockets and Wi-Fi

# Web UI, WebSockets and Wi-Fi

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/compile.yml](.github/workflows/compile.yml)
- [examples/LiveWebPage/Config.h](examples/LiveWebPage/Config.h)
- [examples/LiveWebPage/LiveWebPage.ino](examples/LiveWebPage/LiveWebPage.ino)
- [examples/LiveWebPage/Wifi.ino](examples/LiveWebPage/Wifi.ino)

</details>



This page details the implementation of the web user interface, WebSocket communication, and Wi-Fi connectivity within the `LiveWebPage` example sketch. It covers how the embedded HTML/JavaScript page is served, how real-time data updates are pushed via WebSockets, the structure of the client-side JavaScript for DOM manipulation, the HTTP endpoints provided by the web server, and the Wi-Fi connection setup.

## Embedded Web UI

The `LiveWebPage` example serves a web page directly from the ESP8266/ESP32 device. The entire HTML and JavaScript content is embedded as a C-style string literal in `webpage[] PROGMEM` [examples/LiveWebPage/LiveWebPage.ino:124-172](). This approach allows the web server to serve the UI without needing an external file system.

The web page includes:
*   **HTML Structure**: Defines the basic layout for displaying VAN bus data.
*   **JavaScript Logic**: Handles WebSocket communication and dynamic updates to the HTML Document Object Model (DOM).
*   **jQuery**: The page uses jQuery, which is loaded from `https://ajax.googleapis.com/ajax/libs/jquery/3.5.1/jquery.min.js` [examples/LiveWebPage/LiveWebPage.ino:48-51]().

### FancyWebSocket

A custom JavaScript class named `FancyWebSocket` is implemented to manage the WebSocket connection [examples/LiveWebPage/LiveWebPage.ino:132-164](). This class provides a simplified API for binding event handlers to WebSocket events (`open`, `close`, and custom events dispatched from incoming messages).

**`FancyWebSocket` Key Features:**
*   **Event Binding**: The `bind(event_name, callback)` method allows registering callback functions for specific events [examples/LiveWebPage/LiveWebPage.ino:138-143]().
*   **Message Dispatching**: The `conn.onmessage` handler parses incoming JSON messages, extracts an `event` field, and dispatches the `data` to registered callbacks for that event [examples/LiveWebPage/LiveWebPage.ino:147-150]().
*   **Connection State**: `onopen` and `onclose` handlers dispatch `open` and `close` events respectively [examples/LiveWebPage/LiveWebPage.ino:153-154]().

### DOM Updates with `writeToDom`

The `writeToDom` JavaScript function is responsible for updating the HTML elements on the page with incoming data [examples/LiveWebPage/LiveWebPage.ino:169-172](). It iterates through the properties of a JSON object received via WebSocket. For each property, it attempts to find an HTML element with an `id` matching the property name and updates its `innerHTML` with the corresponding value. This mechanism allows for dynamic, real-time display of VAN bus data.

Sources:
*   [examples/LiveWebPage/LiveWebPage.ino:124-172]()

## WebSockets for Live Data

The `LiveWebPage` sketch uses WebSockets to provide a "live" update experience for the web page. Data parsed from the VAN bus is converted into JSON format and sent over a WebSocket connection to the client-side JavaScript, which then updates the DOM.

### WebSocket Server Setup

The WebSocket server is initialized using the `WebSocketsServer` library [examples/LiveWebPage/LiveWebPage.ino:69-72](). The server listens on port 81 [examples/LiveWebPage/LiveWebPage.ino:167]().

### Data Flow

1.  **VAN Packet Reception**: The `VanBusRx` library receives VAN bus packets.
2.  **JSON Conversion**: Received packets are converted into JSON strings by the `PacketToJson.ino` module (as described in [3.4.1 Packet-to-JSON Conversion and Filtering]()). The `jsonBuffer` [examples/LiveWebPage/LiveWebPage.ino:115-116]() is used for this purpose.
3.  **WebSocket Transmission**: The generated JSON string is sent to all connected WebSocket clients. The client-side `FancyWebSocket` receives this JSON.
4.  **Client-Side Update**: The `FancyWebSocket` dispatches the JSON data, which is then processed by `writeToDom` to update the web page.

### WebSocket Library Compatibility

The sketch supports two WebSocket libraries:
*   "WebSockets" by Markus Sattler (`WebSocketsServer.h`) [examples/LiveWebPage/LiveWebPage.ino:69]()
*   "WebSockets_Generic" by Markus Sattler and Khoi Hoang (`WebSocketsServer_Generic.h`) [examples/LiveWebPage/LiveWebPage.ino:72]()

The `compile.yml` GitHub Actions workflow [/.github/workflows/compile.yml:32-48]() ensures compatibility across different ESP32 board package versions, specifically noting limitations for `esp32:esp32@1.0.6` with `WebSockets` library versions above 2.4.0 [examples/LiveWebPage/LiveWebPage.ino:83-87]().

Sources:
*   [examples/LiveWebPage/LiveWebPage.ino:69-72]()
*   [examples/LiveWebPage/LiveWebPage.ino:83-87]()
*   [examples/LiveWebPage/LiveWebPage.ino:115-116]()
*   [examples/LiveWebPage/LiveWebPage.ino:167]()
*   [/.github/workflows/compile.yml:32-48]()

## HTTP Endpoints

The `LiveWebPage` sketch implements a basic web server to serve the main HTML page and potentially other content. It uses either `WebServer` for ESP32 or `ESP8266WebServer` for ESP8266 [examples/LiveWebPage/LiveWebPage.ino:74-78]().

### Web Server Initialization

An instance of `WebServer` or `ESP8266WebServer` named `webServer` is created [examples/LiveWebPage/LiveWebPage.ino:118-121]().

### Root Endpoint (`/`)

The root endpoint (`/`) serves the main web page. When a client requests the root URL, the `webpage[] PROGMEM` content is sent as the HTTP response.

### `/dumpOnly` Endpoint

This endpoint is not explicitly shown in the provided `LiveWebPage.ino` snippet, but typically such an endpoint would be used to provide a raw data dump, perhaps in JSON format, without the full HTML UI. This could be useful for debugging or for other applications to consume the data directly.

### Web Server Request Handling Diagram

```mermaid
graph TD
    A[Client Browser] -- HTTP GET / --> B(ESP Web Server)
    B -- Serve webpage[] PROGMEM --> A
    A -- WebSocket Connection ws://hostname:81/ --> C(ESP WebSocket Server)
    D[VAN Bus] --> E(VanBusRx)
    E -- Packet Received --> F(PacketToJson)
    F -- JSON String --> C
    C -- WebSocket Message --> A
    A -- writeToDom() --> G[Web Page DOM]
```
**Diagram 1: Web UI and WebSocket Data Flow**

Sources:
*   [examples/LiveWebPage/LiveWebPage.ino:74-78]()
*   [examples/LiveWebPage/LiveWebPage.ino:118-121]()

## Wi-Fi Connectivity

The `LiveWebPage` example requires Wi-Fi connectivity to host the web server and WebSocket server. The Wi-Fi configuration is managed by `Wifi.ino` and `Config.h`.

### Wi-Fi Configuration (`Config.h`)

The `Config.h` file defines essential Wi-Fi parameters:
*   `HOST_NAME`: The hostname for the ESP device (e.g., "MyCarLive") [examples/LiveWebPage/Config.h:13]().
*   `WIFI_SSID`: The SSID of the Wi-Fi network to connect to [examples/LiveWebPage/Config.h:15]().
*   `WIFI_PASSWORD`: The password for the Wi-Fi network [examples/LiveWebPage/Config.h:16]().
*   `USE_DHCP`: A macro to enable DHCP. If commented out, a static IP configuration is used [examples/LiveWebPage/Config.h:19]().
*   **Static IP Configuration**: If `USE_DHCP` is not defined, `IP_ADDR`, `IP_GATEWAY`, and `IP_SUBNET` can be configured, with options for Windows ICS or Android hotspots [examples/LiveWebPage/Config.h:30-48]().
*   `WifiConfig()`: An inline function that applies the static IP configuration using `WiFi.config()` if DHCP is not used [examples/LiveWebPage/Config.h:53-62]().

### Wi-Fi Connection Setup (`Wifi.ino`)

The `SetupWifi()` function in `Wifi.ino` handles the Wi-Fi connection process:
1.  **Hostname Setting**: Sets the device hostname using `WiFi.hostname(GetHostname())` [examples/LiveWebPage/Wifi.ino:18]().
2.  **Sleep Mode**: Disables Wi-Fi sleep mode (`WIFI_PS_NONE` for ESP32, `NONE_SLEEP_T` for ESP8266) to potentially reduce jitter on bit timings [examples/LiveWebPage/Wifi.ino:21-24]().
3.  **Station Mode**: Sets Wi-Fi mode to `WIFI_STA` (station mode) to connect to an existing network [examples/LiveWebPage/Wifi.ino:27]().
4.  **Disconnect/Persistent**: Calls `WiFi.disconnect()` and `WiFi.persistent(false)` for reliable connection behavior [examples/LiveWebPage/Wifi.ino:28-29]().
5.  **Auto-Reconnect**: Configures `WiFi.setAutoConnect(true)` (or `WiFi.setAutoReconnect(true)` for ESP32 Arduino Core v3.0.0+) [examples/LiveWebPage/Wifi.ino:30-38]().
6.  **PHY Mode/Output Power (ESP8266)**: Sets `WIFI_PHY_MODE_11N` and `WiFi.setOutputPower(20.5)` for ESP8266 [examples/LiveWebPage/Wifi.ino:40-43]().
7.  **Connection Attempt**: Initiates the connection with `WiFi.begin(ssid, password)` and waits until `WL_CONNECTED` status is achieved [examples/LiveWebPage/Wifi.ino:47-53]().
8.  **RSSI Reporting**: Prints the Wi-Fi signal strength (RSSI) to the serial monitor [examples/LiveWebPage/Wifi.ino:56]().

**Impact of Wi-Fi on VAN Bus**: The documentation notes that using Wi-Fi can detrimentally affect the VAN bus packet CRC error rate, increasing it from ~0.006% to 0.1% or more due to varying interrupt latency [examples/LiveWebPage/Wifi.ino:45-47]().

### Wi-Fi Connection Flow Diagram

```mermaid
graph TD
    A[Start SetupWifi()] --> B{Is USE_DHCP defined?};
    B -- No --> C[Call WifiConfig() for static IP];
    B -- Yes --> D[No static IP config];
    C --> E[Set WiFi.hostname(HOST_NAME)];
    D --> E;
    E --> F[Set WiFi sleep mode to NONE];
    F --> G[Set WiFi.mode(WIFI_STA)];
    G --> H[WiFi.disconnect() & WiFi.persistent(false)];
    H --> I[Set WiFi.setAutoConnect(true)];
    I --> J[WiFi.begin(WIFI_SSID, WIFI_PASSWORD)];
    J --> K{Is WiFi.status() == WL_CONNECTED?};
    K -- No --> L[Delay 500ms, print ".", loop];
    L --> K;
    K -- Yes --> M[Print "OK", RSSI];
    M --> N[End SetupWifi()];
```
**Diagram 2: Wi-Fi Connection Setup Process**

Sources:
*   [examples/LiveWebPage/Config.h:13]()
*   [examples/LiveWebPage/Config.h:15]()
*   [examples/LiveWebPage/Config.h:16]()
*   [examples/LiveWebPage/Config.h:19]()
*   [examples/LiveWebPage/Config.h:30-48]()
*   [examples/LiveWebPage/Config.h:53-62]()
*   [examples/LiveWebPage/Wifi.ino:18]()
*   [examples/LiveWebPage/Wifi.ino:21-24]()
*   [examples/LiveWebPage/Wifi.ino:27]()
*   [examples/LiveWebPage/Wifi.ino:28-29]()
*   [examples/LiveWebPage/Wifi.ino:30-38]()
*   [examples/LiveWebPage/Wifi.ino:40-43]()
*   [examples/LiveWebPage/Wifi.ino:45-47]()
*   [examples/LiveWebPage/Wifi.ino:47-53]()
*   [examples/LiveWebPage/Wifi.ino:56]()

---

# Page: IR Remote and ESP Diagnostics

# IR Remote and ESP Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/LiveWebPage/Esp.ino](examples/LiveWebPage/Esp.ino)
- [examples/LiveWebPage/IRrecv.ino](examples/LiveWebPage/IRrecv.ino)

</details>



### Purpose and Scope
This section covers the infrared (IR) reception subsystem and the system/diagnostic reporting utilities implemented in the `LiveWebPage` example application. Specifically, it details `examples/LiveWebPage/IRrecv.ino` for decoding head unit infrared remote controls without monopolizing hardware timers, and `examples/LiveWebPage/Esp.ino` for capturing and serializing ESP8266/ESP32 runtime metrics, flash configurations, and network telemetry for web dashboard consumption.

---

### 1. Infrared Remote Decoding (`IRrecv.ino`)

The IR receiver implementation is adapted from `IRremoteESP8266` but stripped of transmission capabilities and hardware timer dependencies [examples/LiveWebPage/IRrecv.ino:2-12](). It uses a lightweight state machine driven by a pin-change interrupt (`irPinChangeIsr`) to capture pulse durations in raw tick increments.

#### Data Structures and State Machine
The receiver parameters are stored in the `TIrParams` structure [examples/LiveWebPage/IRrecv.ino:29-36](), which tracks the configured input pin (`recvpin`), the active state (`rcvstate`), timestamp (`millis_`), raw duration buffer (`rawbuf`), and buffer index (`rawlen`).

The state machine transitions through three primary states:
* `STATE_IDLE`: Waiting for the initial falling/rising edge.
* `STATE_MARK`: Recording pulse intervals normalized by `USECPERTICK` (50 µs) [examples/LiveWebPage/IRrecv.ino:17-25]().
* `STATE_STOP`: Reception complete or aborted via a 10 ms timeout (`TIMEOUT_USECS`) [examples/LiveWebPage/IRrecv.ino:80-87]().

Interrupt handling is anchored by `irPinChangeIsr`, which is registered via `enableIRIn()` using `attachInterrupt` on `CHANGE` [examples/LiveWebPage/IRrecv.ino:63-95,103-113]():

```mermaid
title "IR Pin Change Interrupt State Machine Flow"
graph TD
    Start["Pin Change Event"] --> CheckState["Check rcvstate"]
    CheckState -->|STATE_STOP| Exit["Return"]
    CheckState -->|STATE_IDLE| SetMark["Set rcvstate = STATE_MARK & Record Start"]
    CheckState -->|STATE_MARK| CalcTicks["Calculate Tick Delta vs lastIrPulse"]
    CalcTicks --> CheckTimeout{Ticks > TIMEOUT_TICKS?}
    CheckTimeout -->|Yes| SetStop["Set rcvstate = STATE_STOP"]
    CheckTimeout -->|No| StoreBuffer["Store in irparams.rawbuf[]"]
```
Sources: [examples/LiveWebPage/IRrecv.ino:29-95]()

#### Hash Decoding and Button Mappings
Because the implementation avoids heavy protocol-specific decoding libraries, it normalizes raw signal durations into a 32-bit FNV-1a hash (`decodeHash`) [examples/LiveWebPage/IRrecv.ino:187-211](). It requires a minimum sample length of 6 raw entries to filter out ambient noise [examples/LiveWebPage/IRrecv.ino:196-197]().

The resulting hash values are mapped against known PSA head unit buttons via the `IrButton_t` enumeration and translated to PROGMEM string descriptors via `IrButtonStr()` [examples/LiveWebPage/IRrecv.ino:129-154]():

* `IB_MENU` (`0x01A0DA1B`)
* `IB_MODE` (`0x8E8C855C`)
* `IB_ESC` (`0x816E43D7`)
* `IB_DOWN` (`0x02B619B3`)
* `IB_LEFT` (`0x77678D53`)
* `IB_RIGHT` (`0xF79A2397`)
* `IB_UP` (`0xF59A2071`)
* `IB_VALIDATE` (`0xF98D3EE1`)

```mermaid
title "Natural Language Space to Code Entity Space for IR Reception"
graph TD
    IRSensor["Infrared Receiver Sensor"] -->|irPinChangeIsr| TIrParams["TIrParams struct"]
    TIrParams -->|rawbuf / rawlen| IRrecvClass["IRrecv class"]
    IRrecvClass -->|decode| DecodeHash["decodeHash() FNV-1a"]
    DecodeHash -->|Hash Value| ButtonEnum["IrButton_t Enum"]
    ButtonEnum -->|IrButtonStr| JSON["ParseIrPacketToJson()"]
```
Sources: [examples/LiveWebPage/IRrecv.ino:29-231]()

---

### 2. ESP System and Diagnostic Reporting (`Esp.ino`)

The `Esp.ino` module gathers low-level hardware diagnostics, SDK versions, flash parameters, and Wi-Fi link qualities, formatting them either for serial debugging (`PrintSystemSpecs`) or JSON WebSocket broadcasts (`EspSystemDataToJson`) [examples/LiveWebPage/Esp.ino:10-147]().

#### Diagnostic Metrics Collected
* **Board Package & SDK**: Inspects preprocessor directives to report Arduino ESP32 core versions (`ESP_ARDUINO_VERSION_MAJOR`, etc.) or ESP8266 release identifiers (`ARDUINO_ESP8266_RELEASE`), alongside `ESP.getSdkVersion()` [examples/LiveWebPage/Esp.ino:12-30]().
* **CPU & Flash Configuration**: Queries `ESP.getCpuFreqMHz()`, `ESP.getFlashChipSize()`, `ESP.getFlashChipSpeed()`, and evaluates flash operation modes (`FM_QIO`, `FM_QOUT`, `FM_DIO`, `FM_DOUT`) [examples/LiveWebPage/Esp.ino:26-49](). On ESP8266, real versus IDE flash sizing discrepancies are checked [examples/LiveWebPage/Esp.ino:33,51]().
* **Network & Heap Telemetry**: Extracts `WiFi.macAddress()`, `WiFi.localIP()`, `WiFi.RSSI()`, and platform-specific free heap metrics (`esp_get_free_heap_size()` for ESP32 vs `system_get_free_heap_size()` for ESP8266) [examples/LiveWebPage/Esp.ino:54-56,127-135]().

```mermaid
title "Natural Language Space to Code Entity Space for ESP Diagnostics"
graph TD
    ESPAPI["ESP / WiFi Hardware APIs"] -->|PrintSystemSpecs| SerialOut["Serial Debug Terminal"]
    ESPAPI -->|EspSystemDataToJson| JSONFormatter["jsonFormatter PROGMEM Template"]
    JSONFormatter -->|snprintf_P| Buffer["Static JSON Buffer"]
    Buffer -->|PrintJsonText| WebSocket["WebSocket Client Dashboard"]
```
Sources: [examples/LiveWebPage/Esp.ino:10-147]()

---

# Page: Build, CI and Developer Tooling

# Build, CI and Developer Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/compile.yml](.github/workflows/compile.yml)
- [LICENSE](LICENSE)
- [examples/LiveWebPage/Wifi.ino](examples/LiveWebPage/Wifi.ino)
- [library.json](library.json)
- [library.properties](library.properties)

</details>



## Purpose and Scope

This page provides a high-level overview of the packaging manifests, continuous integration (CI) pipelines, and developer tooling utilized in the `VanBus` repository. These systems ensure cross-platform compatibility across Espressif ESP8266 and ESP32 hardware architectures, automate compilation checks for example sketches, and facilitate distribution through the Arduino Library Manager and PlatformIO registries.

For detailed technical breakdowns, refer to the following child pages:
- [Continuous Integration Workflows](#4.1) — Automated testing matrix (`compile.yml`) and library linting (`arduino-lint.yml`).
- [IDE Environment Scripts and extras/](#4.2) — Environment setup scripts (`ArduinoIdeEnv.(sh|bat)`), board launchers, schematics, and configuration assets.
- [Library Packaging and Distribution](#4.3) — Dual manifests (`library.json`, `library.properties`), versioning policies, and license configuration.

Sources: [.github/workflows/compile.yml:1-81](), [library.json:1-24](), [library.properties:1-9]()

---

## 4.1. Continuous Integration Workflows

To maintain reliability across multiple hardware platforms and core versions, the repository employs automated GitHub Actions workflows. The primary workflow file, [.github/workflows/compile.yml](), defines a build matrix that targets both ESP8266 (`esp8266:esp8266`) and various ESP32 core versions (`esp32:esp32@1.0.6`, `esp32:esp32@2.0.17`, and latest `esp32:esp32`) using the `arduino/setup-arduino-cli` action [.github/workflows/compile.yml:1-72]().

```mermaid
graph TD
    sub:Workflow["GitHub Actions CI"]
    sub:Matrix["Matrix Build Configuration"]
    sub:ESP8266["esp8266:esp8266 (d1_mini)"]
    sub:ESP32_Old["esp32:esp32@1.0.6"]
    sub:ESP32_Mid["esp32:esp32@2.0.17"]
    sub:ESP32_Latest["esp32:esp32"]
    sub:Compile["arduino-cli compile"]

    sub:Workflow --> sub:Matrix
    sub:Matrix --> sub:ESP8266
    sub:Matrix --> sub:ESP32_Old
    sub:Matrix --> sub:ESP32_Mid
    sub:Matrix --> sub:ESP32_Latest
    
    sub:ESP8266 --> sub:Compile
    sub:ESP32_Old --> sub:Compile
    sub:ESP32_Mid --> sub:Compile
    sub:ESP32_Latest --> sub:Compile

    classDef default stroke:#000,fill:#fff;
```
*Figure 4.1: CI Build Matrix and Compilation Pipeline*

For details on the matrix configuration, board options, dependency management (such as `websockets-library-version`), and linting rules, see [Continuous Integration Workflows](#4.1).

Sources: [.github/workflows/compile.yml:1-81]()

---

## 4.2. IDE Environment Scripts and `extras/`

The `extras/` directory houses developer resources, schematics, board setting screenshots, and helper launch scripts designed to streamline local setup in the Arduino IDE. Scripts such as `extras/Scripts/ArduinoIdeEnv.sh` and `extras/Scripts/ArduinoIdeEnv.bat` help configure portable or pre-configured IDE environments tailored for VAN bus development. Per-example launchers (`ESP32_IDE` / `ESP8266_IDE`) ensure correct compilation flags and board parameters are applied out-of-the-box.

```mermaid
graph TD
    sub:Extras["extras/ Directory"]
    sub:Scripts["extras/Scripts/ArduinoIdeEnv.(sh|bat)"]
    sub:Launchers["Per-Example Launchers (ESP32_IDE / ESP8266_IDE)"]
    sub:Assets["Schematics and Board Screenshots"]

    sub:Extras --> sub:Scripts
    sub:Extras --> sub:Launchers
    sub:Extras --> sub:Assets

    classDef default stroke:#000,fill:#fff;
```
*Figure 4.2: Developer Tooling and IDE Layout in extras/*

For detailed instructions on configuring local development tools, setting up board parameters, and reviewing hardware schematics, see [IDE Environment Scripts and extras/](#4.2).

Sources: [library.json:1-24]()

---

## 4.3. Library Packaging and Distribution

`VanBus` supports dual packaging manifests to integrate seamlessly with both the Arduino IDE and PlatformIO ecosystems:
- `library.properties`: The standard manifest consumed by the Arduino IDE and Arduino Library Manager, defining metadata, categories, compatible architectures (`architectures=esp8266,esp32`), and versioning (`version=0.5.1`) [library.properties:1-9]().
- `library.json`: The Package Manager manifest used by PlatformIO, specifying repository URLs, authors, framework bindings (`frameworks=arduino`), platform targets (`espressif8266`, `espressif32`), and file exclusion rules (`exclude: "tests"`) [library.json:1-24]().

Additionally, the library is distributed under the terms of the MIT License, protecting open-source contributions [LICENSE:1-21]().

```mermaid
graph TD
    sub:Package["VanBus Distribution"]
    sub:Prop["library.properties (Arduino IDE)"]
    sub:Json["library.json (PlatformIO)"]
    sub:License["LICENSE (MIT)"]

    sub:Package --> sub:Prop
    sub:Package --> sub:Json
    sub:Package --> sub:License

    classDef default stroke:#000,fill:#fff;
```
*Figure 4.3: Package Manifests and Distribution Assets*

For detailed information regarding versioning policies, manifest schemas, and registry publication steps, see [Library Packaging and Distribution](#4.3).

Sources: [library.json:1-24](), [library.properties:1-9](), [LICENSE:1-21]()

---

# Page: Continuous Integration Workflows

# Continuous Integration Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/arduino-lint.yml](.github/workflows/arduino-lint.yml)
- [.github/workflows/compile.yml](.github/workflows/compile.yml)
- [examples/LiveWebPage/Wifi.ino](examples/LiveWebPage/Wifi.ino)

</details>



The continuous integration (CI) pipeline for the VanBus library automates code compilation across multiple microcontroller architectures and enforces strict Arduino library packaging standards. Powered by GitHub Actions, the validation suite consists of a matrix-based compilation workflow [.|.github/workflows/compile.yml:1-82]() and an automated library linter [.|.github/workflows/arduino-lint.yml:1-20]().

---

## 1. CI Pipeline Architecture and Triggers

Both CI workflows execute automatically whenever code is pushed to the repository or when a pull request is opened [.|.github/workflows/compile.yml:3-6](), [.|.github/workflows/arduino-lint.yml:3-6](). The pipeline splits validation into two parallel jobs: `compile-sketch` (hosted in `.github/workflows/compile.yml`) and `lint` (hosted in `.github/workflows/arduino-lint.yml`).

```mermaid
title "CI Workflow Execution Flow"
graph TD
    Trigger["Push or Pull Request"] --> CompileJob["compile-sketch Job (.github/workflows/compile.yml)"]
    Trigger --> LintJob["lint Job (.github/workflows/arduino-lint.yml)"]

    CompileJob --> SetupCLI["Setup Arduino CLI"]
    SetupCLI --> InstallCore["Install Platform Core"]
    InstallCore --> InstallDeps["Install VanBus & WebSockets Libraries"]
    InstallDeps --> CompileSketches["Compile Example Sketches"]

    LintJob --> Checkout["Checkout Repository"]
    Checkout --> RunLinter["arduino/arduino-lint-action@v2"]
    RunLinter --> StrictCheck["Strict Compliance Check"]
```
*Sources: [.github/workflows/compile.yml:1-81](), [.github/workflows/arduino-lint.yml:1-19]()*

---

## 2. Compilation Matrix and Build Pipeline (`compile.yml`)

The `compile-sketch` job runs on an `ubuntu-latest` runner [.|.github/workflows/compile.yml:9-10]() and evaluates a build matrix consisting of four distinct platform configurations [.|.github/workflows/compile.yml:14-19](). 

### Matrix Configurations

| Platform Identifier (`arduino-platform`) | Target FQBN (`fqbn`) | Board Options (`board-options`) | WebSockets Library Version |
| :--- | :--- | :--- | :--- |
| `esp8266:esp8266` [.|.github/workflows/compile.yml:28]() | `esp8266:esp8266:d1_mini` [.|.github/workflows/compile.yml:30]() | `xtal=160,ssl=basic,mmu=3232,non32xfer=fast,eesz=4M1M,ip=hb2n` [.|.github/workflows/compile.yml:31]() | `WebSockets` [.|.github/workflows/compile.yml:32]() |
| `esp32:esp32@1.0.6` [.|.github/workflows/compile.yml:33]() | `esp32:esp32:esp32` [.|.github/workflows/compile.yml:35]() | `CPUFreq=240,FlashFreq=80,FlashSize=4M,PartitionScheme=default,DebugLevel=none` [.|.github/workflows/compile.yml:36]() | `WebSockets@2.4.0` [.|.github/workflows/compile.yml:38]() |
| `esp32:esp32@2.0.17` [.|.github/workflows/compile.yml:39]() | `esp32:esp32:esp32` [.|.github/workflows/compile.yml:41]() | `CPUFreq=240,FlashFreq=80,FlashSize=4M,PartitionScheme=default,DebugLevel=none` [.|.github/workflows/compile.yml:42]() | `WebSockets` [.|.github/workflows/compile.yml:43]() |
| `esp32:esp32` [.|.github/workflows/compile.yml:44]() | `esp32:esp32:esp32` [.|.github/workflows/compile.yml:46]() | `CPUFreq=240,FlashFreq=80,FlashSize=4M,PartitionScheme=default,DebugLevel=none` [.|.github/workflows/compile.yml:47]() | `WebSockets` [.|.github/workflows/compile.yml:48]() |

```mermaid
title "Matrix Build Execution Space"
graph LR
    Matrix["Matrix Definition [.github/workflows/compile.yml:14-19]"] --> Target1["esp8266:esp8266 [.github/workflows/compile.yml:28]"]
    Matrix --> Target2["esp32:esp32@1.0.6 [.github/workflows/compile.yml:33]"]
    Matrix --> Target3["esp32:esp32@2.0.17 [.github/workflows/compile.yml:39]"]
    Matrix --> Target4["esp32:esp32 [.github/workflows/compile.yml:44]"]

    Target1 --> CLICompile["arduino-cli compile [.github/workflows/compile.yml:77-81]"]
    Target2 --> CLICompile
    Target3 --> CLICompile
    Target4 --> CLICompile
```
*Sources: [.github/workflows/compile.yml:14-49](), [.github/workflows/compile.yml:77-81]()*

### Setup and Compilation Steps
1. **Checkout & CLI Setup:** The repository is checked out via `actions/checkout@v4` [.|.github/workflows/compile.yml:52-53]() and configured using `arduino/setup-arduino-cli@v2` [.|.github/workflows/compile.yml:57-58]().
2. **Platform Installation:** The corresponding core index URL is installed via `arduino-cli core install` [.|.github/workflows/compile.yml:62-64]().
3. **Dependency Resolution:** Unsafe library installation is enabled, and both the VanBus library and the required WebSockets dependency version are installed [.|.github/workflows/compile.yml:67-71]().
4. **Sketch Compilation:** All primary example sketches are compiled with all compiler warnings enabled (`--warnings all`) [.|.github/workflows/compile.yml:75-82]():
   - `./examples/VanBusDump` [.|.github/workflows/compile.yml:77]()
   - `./examples/PacketParser` [.|.github/workflows/compile.yml:78]()
   - `./examples/LiveWebPage` [.|.github/workflows/compile.yml:79]()
   - `./examples/SendPacket` [.|.github/workflows/compile.yml:80]()
   - `./examples/DisplayNotifications` [.|.github/workflows/compile.yml:81]()

*Sources: [.github/workflows/compile.yml:50-82]*

---

## 3. Library Linting Pipeline (`arduino-lint.yml`)

The `lint` job enforces structural correctness and adherence to Arduino specification rules across the repository [.|.github/workflows/arduino-lint.yml:1-20]().

```mermaid
title "Arduino Linter Configuration"
graph TD
    LintJob["job: lint [.github/workflows/arduino-lint.yml:9]"] --> CheckoutAction["actions/checkout@v4 [.github/workflows/arduino-lint.yml:14]"]
    CheckoutAction --> LintAction["arduino/arduino-lint-action@v2 [.github/workflows/arduino-lint.yml:16]"]
    LintAction --> ConfigUpdate["library-manager: update [.github/workflows/arduino-lint.yml:18]"]
    LintAction --> ConfigStrict["compliance: strict [.github/workflows/arduino-lint.yml:19]"]
```
*Sources: [.github/workflows/arduino-lint.yml:1-20]*

Executing `arduino-lint` in `strict` compliance mode validates metadata files such as `library.properties` and `library.json`, checks header inclusion guards, verifies source tree layouts, and prevents publishing errors to the Arduino Library Manager index.

*Sources: [.github/workflows/arduino-lint.yml:1-20]*

---

# Page: IDE Environment Scripts and extras/

# IDE Environment Scripts and extras/

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/LiveWebPage/ESP32_IDE.bat](examples/LiveWebPage/ESP32_IDE.bat)
- [extras/Schematics/Schematic using MCP2551_bb.png](extras/Schematics/Schematic using MCP2551_bb.png)
- [extras/Schematics/Schematic using SN65HVD230_bb.png](extras/Schematics/Schematic using SN65HVD230_bb.png)
- [extras/Schematics/Schematic using voltage divider_bb.png](extras/Schematics/Schematic using voltage divider_bb.png)
- [extras/Scripts/ArduinoIdeEnv.bat](extras/Scripts/ArduinoIdeEnv.bat)
- [extras/Scripts/ArduinoIdeEnv.sh](extras/Scripts/ArduinoIdeEnv.sh)

</details>



The `extras/` directory houses utility scripts, schematic diagrams, and helper configurations designed to streamline the developer experience when building, testing, and deploying VanBus sketches. This page details the implementation of the IDE environment launcher scripts (`extras/Scripts/ArduinoIdeEnv.sh` and `extras/Scripts/ArduinoIdeEnv.bat`), per-example IDE launcher batch/shell files (e.g., `ESP32_IDE.bat`), and the hardware schematic options provided for connecting ESP8266 and ESP32 MCUs to the PSA VAN bus.

---

## 1. IDE Environment Launcher Scripts (`extras/Scripts/`)

Setting up complex board parameters, partition schemes, CPU frequencies, and COM ports manually in the Arduino IDE can lead to configuration errors. The VanBus library provides generic environment launcher scripts (`ArduinoIdeEnv.sh` for Unix/macOS and `ArduinoIdeEnv.bat` for Windows) that automate pre-setting board configurations via the Arduino CLI/IDE preferences before launching the target sketch.

### Unix/Linux/macOS Bash Implementation (`ArduinoIdeEnv.sh`)

The bash script dynamically infers the sketch folder name and its corresponding `.ino` file based on the calling directory path. It configures the board parameters defined in the `BOARDSPEC` environment variable and saves them using `--save-prefs` before starting the IDE.

```bash
# Script logic structure for ArduinoIdeEnv.sh
MYPATH=${MYPATH%/}  # Strip trailing slash (if any)
MYFOLDER=${MYPATH##*/}
MAIN_INO=${MYFOLDER}.ino

[[ -n $COMPORT ]] && COMPORT_PARAM="--port ${COMPORT}"

# Pre-set the board settings
arduino $COMPORT_PARAM --board $BOARDSPEC --save-prefs

# Now launch the IDE
arduino "${MYPATH}/${MAIN_INO}"
```

Sources: [extras/Scripts/ArduinoIdeEnv.sh:1-19]()

### Windows Batch Implementation (`ArduinoIdeEnv.bat`)

The Windows batch script performs equivalent path parsing, configures the Arduino installation directory (`IDE_PATH`), and invokes `arduino_debug.exe` to apply the `--board` and `--save-prefs` switches, followed by opening the main `.ino` sketch in `arduino.exe`.

```bat
rem Windows batch launcher workflow
set MYPATH1=%MYPATH:~0,-1%
for %%f in (%MYPATH1%) do set MYFOLDER=%%~nxf
set MAIN_INO=%MYFOLDER%.ino

if defined COMPORT set COMPORT_PARAM=--port %COMPORT%
set IDE_PATH=C:\Program Files (x86)\Arduino

"%IDE_PATH%\arduino_debug.exe" %COMPORT_PARAM% --board %BOARDSPEC% --save-prefs
"%IDE_PATH%\arduino.exe" \\"%MYPATH1%\%MAIN_INO%\\"
```

Sources: [extras/Scripts/ArduinoIdeEnv.bat:1-22]()

```mermaid
graph TD
    A["Caller Script (e.g., ESP32_IDE.bat)"] -->|"Sets BOARDSPEC & COMPORT"| B["ArduinoIdeEnv.bat / .sh"]
    B -->|"Extracts folder name & MAIN_INO"| C["Arduino CLI / Debug Executable"]
    C -->|"Executes --board and --save-prefs"| D["Arduino IDE Preferences"]
    C -->|"Launches target"| E["Arduino IDE Window"]
    E -->|"Opens sketch"| F["Main Sketch File (.ino)"]

    sub: "Sources: [extras/Scripts/ArduinoIdeEnv.sh:1-19](), [extras/Scripts/ArduinoIdeEnv.bat:1-22]()"
```

Sources: [extras/Scripts/ArduinoIdeEnv.sh:1-19](), [extras/Scripts/ArduinoIdeEnv.bat:1-22]()

---

## 2. Per-Example Environment Launchers

Individual examples (such as `LiveWebPage`) include pre-configured launcher scripts (e.g., `ESP32_IDE.bat`) that define target-specific `BOARDSPEC` strings and COM port assignments before delegating execution to the shared scripts in `extras/Scripts/`.

For instance, the Lilygo TTGO T7 V1.3 Mini32 target configuration sets the CPU frequency to 240MHz, 80MHz flash frequency, 4M flash size, default partition scheme, and disables debug logging:

```bat
set BOARDSPEC=esp32:esp32:esp32:CPUFreq=240,FlashFreq=80,FlashSize=4M,PartitionScheme=default,DebugLevel=none
set COMPORT=COM3
set MYPATH=%~dp0
call "%MYPATH%..\..\extras\Scripts\ArduinoIdeEnv.bat"
```

Sources: [examples/LiveWebPage/ESP32_IDE.bat:1-17]()

```mermaid
graph TD
    A["ESP32_IDE.bat"] -->|"Defines BOARDSPEC=esp32:esp32:esp32..."| B["Set COMPORT=COM3"]
    B -->|"Resolves %MYPATH%"| C["Call ArduinoIdeEnv.bat"]
    C -->|"Applies Environment"| D["Launch Arduino IDE"]

    sub: "Sources: [examples/LiveWebPage/ESP32_IDE.bat:1-17](), [extras/Scripts/ArduinoIdeEnv.bat:1-22]()"
```

Sources: [examples/LiveWebPage/ESP32_IDE.bat:1-17](), [extras/Scripts/ArduinoIdeEnv.bat:1-22]()

---

## 3. Hardware Schematics and Board Configuration

The `extras/Schematics/` directory provides breadboard and schematic layouts covering three primary hardware integration approaches for interfacing an ESP8266 or ESP32 microcontroller with the 12V automotive PSA VAN bus:

1. **Voltage Divider**: A low-cost resistor-divider network combined with clamping diodes to step down the 12V/0V VAN bus levels to safe 3.3V logic levels for the ESP RX pin.
2. **MCP2551 Transceiver**: Utilizes a high-speed CAN transceiver chip adapted for differential VAN physical signaling.
3. **SN65HVD230 Transceiver**: Utilizes a 3.3V CAN transceiver designed for differential signaling, offering robust noise immunity on automotive networks.

Sources: 
- `extras/Schematics/Schematic using voltage divider_bb.png`
- `extras/Schematics/Schematic using MCP2551_bb.png`
- `extras/Schematics/Schematic using SN65HVD230_bb.png`

---

# Page: Library Packaging and Distribution

# Library Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [keywords.txt](keywords.txt)
- [library.json](library.json)
- [library.properties](library.properties)
- [src/VanBusVersion.h](src/VanBusVersion.h)

</details>



## Purpose and Scope

This page documents the packaging, versioning, licensing, and distribution architecture of the `VanBus` library. To support both the official Arduino IDE ecosystem and the modern PlatformIO toolchain, the library utilizes a dual-manifest configuration strategy (`library.json` and `library.properties`), central versioning headers (`src/VanBusVersion.h`), syntax-highlighting maps (`keywords.txt`), and the permissive MIT License (`LICENSE`). 

---

## Dual Manifest Architecture

The repository provides two distinct manifest files at the root level to ensure seamless integration across different build systems and package managers without requiring build alterations.

### PlatformIO Manifest (`library.json`)

The PlatformIO package manager uses `library.json` to define dependency metadata, target platforms, build flags, excluded directories, and example paths. 

* **Name & Description**: Identifies the library as `VanBus` with a description targeted at PSA Vehicle Area Network (VAN) bus packet handling on Espressif hardware.
* **Platforms & Frameworks**: Explicitly targets `espressif8266` and `espressif32` platforms using the `arduino` framework `[library.json:18-22]()`.
* **Exclusions**: Excludes the `tests/` directory from packaging to reduce download sizes and eliminate non-target compilation units `[library.json:16-16]()`.
* **Examples**: Glob pattern `examples/*/*.ino` exposes all standard example sketches to PlatformIO `[library.json:17-17]()`.

### Arduino Library Manager Manifest (`library.properties`)

The Arduino IDE and CLI rely on `library.properties` for library indexing, categorization, and architecture filtering.

* **Architectures**: Specifies compatibility with `esp8266` and `esp32` architectures (`architectures=esp8266,esp32`) `[library.properties:9-9]()`.
* **Category**: Classified under `Communication` to help users locate network and bus protocols in the Library Manager GUI `[library.properties:7-7]()`.
* **Metadata**: Aligns version (`0.5.1`), author, and maintainer information (`Erik Tromp`) with the PlatformIO manifest `[library.properties:2-4]()`.

```mermaid
graph TD
    subgraph "Root Repository"
        LJ["library.json"]
        LP["library.properties"]
        V[SRC: "src/VanBusVersion.h"]
        LIC[LICENSE]
        KW[keywords.txt]
    end

    subgraph "Build Systems"
        PIO["PlatformIO Registry"]
        ALM["Arduino Library Manager"]
    end

    LJ -->|"Defines platforms & excludes tests"| PIO
    LP -->|"Defines architectures & category"| ALM
    V -->|"Provides VAN_BUS_VERSION 0.5.1"| PIO
    V -->|"Provides version macros"| ALM
    LIC -->|"Applies MIT License"| PIO
    LIC -->|"Applies MIT License"| ALM
    KW -->|"Syntax Highlighting"| ALM

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class LJ,LP,V,LIC,KW,PIO,ALM default;
```
*Sources: [library.json:1-24](), [library.properties:1-9](), [src/VanBusVersion.h:1-41](), [LICENSE:1-21](), [keywords.txt:1-40]()*

---

## Versioning and Release Synchronization

Library versioning is centrally maintained to ensure consistency across compile-time checks, runtime logs, and distribution manifests.

### Version Constants (`VanBusVersion.h`)

The version is defined as a semantic string and integer macros within `src/VanBusVersion.h`:

* `VAN_BUS_VERSION`: String literal `"0.5.1"` used for status dumps and runtime identification `[src/VanBusVersion.h:14-14]`.
* `VAN_BUS_VERSION_MAJOR`, `VAN_BUS_VERSION_MINOR`, `VAN_BUS_VERSION_PATCH`: Numeric components representing version `0.5.1` `[src/VanBusVersion.h:16-18]()`.
* `VAN_BUS_VERSION_INT`: Encoded integer representation (`000005001`) used for conditional compilation checks or backward-compatibility guards `[src/VanBusVersion.h:20-20]()`.
* `ESP_ARDUINO_VERSION`: Compatibility fallback macro for older ESP32 Arduino core versions lacking native version definitions `[src/VanBusVersion.h:26-39]()`.

*Sources: [src/VanBusVersion.h:1-41]()*

---

## Syntax Highlighting and IDE Integration (`keywords.txt`)

To improve developer experience within the legacy Arduino IDE and compatible text editors, `keywords.txt` maps library identifiers to syntax coloring groups:

* **KEYWORD1 (Datatypes)**: Highlights primary classes and queue structures such as `TVanBus`, `TVanPacketRxQueue`, and `TVanPacketRxDesc` `[keywords.txt:9-11]()`.
* **KEYWORD2 (Methods and Functions)**: Highlights core API calls including `Setup`, `Receive`, `SendPacket`, `SyncSendPacket`, `CheckCrc`, and diagnostic methods like `DumpStats` `[keywords.txt:17-36]()`.
* **LITERAL1 (Constants)**: Reserved for configuration literals (currently handled inline or via header definitions) `[keywords.txt:39-40]()`.

```mermaid
graph TD
    subgraph "IDE Integration"
        KW["keywords.txt"]
        KW1["KEYWORD1: TVanBus, TVanPacketRxQueue"]
        KW2["KEYWORD2: Setup, Receive, SendPacket, DumpStats"]
    end

    subgraph "Code Entity Space"
        TB["class TVanBus"]
        TR["class TVanPacketRxQueue"]
        FN1["TVanBus::Setup()"]
        FN2["TVanBus::Receive()"]
        FN3["TVanBus::SendPacket()"]
        FN4["TVanBus::DumpStats()"]
    end

    KW --> KW1
    KW --> KW2
    KW1 --> TB
    KW1 --> TR
    KW2 --> FN1
    KW2 --> FN2
    KW2 --> FN3
    KW2 --> FN4

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class KW,KW1,KW2,TB,TR,FN1,FN2,FN3,FN4 default;
```
*Sources: [keywords.txt:1-40]() [src/VanBus.h]*

---

## Licensing

The library is distributed under the terms of the MIT License, granting free use, modification, and redistribution subject to inclusion of the copyright notice and permission notice in all copies or substantial portions of the software `[LICENSE:1-21]()`.

* **Copyright Holder**: `0xCAFEDECAF` (spanning years 2020 through 2026) `[LICENSE:3-3]()`.
* **Compliance**: Both `library.json` and `library.properties` explicitly declare `"MIT"` to satisfy package registry validation rules.

*Sources: [LICENSE:1-21](), [library.json:23-23]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/PacketParser/PacketFilter.ino](examples/PacketParser/PacketFilter.ino)
- [examples/PacketParser/PacketParser.ino](examples/PacketParser/PacketParser.ino)
- [keywords.txt](keywords.txt)
- [src/VanBusRx.cpp](src/VanBusRx.cpp)
- [src/VanBusTx.cpp](src/VanBusTx.cpp)
- [src/VanBusTx.h](src/VanBusTx.h)

</details>



## Purpose and Scope
This section provides precise definitions of vehicle bus protocols, PSA vehicle modules, physical transceivers, and core codebase entities used throughout the `VanBus` library. Each term references its domain context and corresponding implementation artifacts within the source tree.

---

## Protocol and Bus Terminology

* **VAN (Vehicle Area Network)**: The 125 kbit/s multiplexed communication bus utilized by the PSA group (Peugeot, Citroën) for comfort-related electronic equipment [README.md:34].
* **IDEN**: The packet identifier field (typically 12 bits) used on the VAN bus to determine message type and priority. Handled in code via helper macros and parsed in example sketches [examples/PacketParser/PacketParser.ino:90-125].
* **SOF (Start of Frame)**: The unique starting byte (`0x0E`) that flags the beginning of a VAN packet, skipped during CRC computation [src/VanBusRx.cpp:116].
* **EOD (End of Data)**: The marker indicating the conclusion of the data payload and transition into CRC/ACK transmission phases [src/VanBusTx.cpp:107].
* **EOF (End of Frame)**: The final idle period concluding packet transmission [src/VanBusTx.cpp:80].
* **IFS (Inter-Frame Spacing)**: The mandatory idle bit time required between consecutive packets on the bus (`7` bits after `EOF`) to prevent bus contention [src/VanBusTx.cpp:80].
* **ACK / RAK (Acknowledge / Request AcK)**: Acknowledgement bit mechanics where `RAK` (`TVanPacketRxDesc::CommandFlags()`) indicates whether an acknowledging receiver should respond (`src/VanBusRx.cpp:138`).
* **RTR (Remote Transmission Request)**: A command flag bit indicating a request for an in-frame response, extracted via `TVanPacketRxDesc::CommandFlags()` [src/VanBusRx.cpp:140].
* **Enhanced Manchester**: The clock-embedded line coding scheme used on the VAN physical layer requiring specialized edge-timing measurements in the receiver ISR.
* **Bit Stuffing**: The insertion of complementary bits into the bitstream after a specific count of identical consecutive bits to maintain clock synchronization.
* **Dominant / Recessive**: The logical bus states. Dominant corresponds to an active low/grounded pin state (`VAN_BIT_DOMINANT`), while recessive represents a released/pulled-up state (`VAN_BIT_RECESSIVE`) [src/VanBusTx.cpp:117, src/VanBusTx.cpp:174].
* **PI/PTY codes**: Program Identification and Program Type codes transmitted within radio and head-unit data packets.

### Diagram 1: Protocol Entities to Code Space Mapping
```mermaid
graph TD
  subgraph NaturalLanguage["Natural Language Space"]
    NL_SOF["SOF Byte (0x0E)"]
    NL_IDEN["IDEN Field"]
    NL_CMD["Command Flags (RAK, RTR)"]
    NL_DATA["Data Payload"]
    NL_CRC["CRC Field"]
  end

  subgraph CodeSpace["Code Entity Space"]
    CP_CRC["_crc() / TVanPacketRxDesc::Crc()"]:::code
    CP_FLAG["TVanPacketRxDesc::CommandFlags()"]:::code
    CP_DATA["TVanPacketRxDesc::Data()"]:::code
    CP_LEN["TVanPacketRxDesc::DataLen()"]:::code
  end

  NL_SOF --> CP_CRC
  NL_IDEN --> CP_DATA
  NL_CMD --> CP_FLAG
  NL_DATA --> CP_DATA
  NL_DATA --> CP_LEN
  NL_CRC --> CP_CRC
```
Sources: [src/VanBusRx.cpp:113-161]()

---

## Vehicle Hardware and Modules

* **BSI (Built-in Systems Interface)**: The central body computer and master node of the vehicle multiplexed network.
* **MFD (Multi-Function Display)**: The dashboard screen displaying trip computer, audio, and climate status, often targeted by notification sketches [examples/DisplayNotifications/DisplayNotifications.ino:1-10].
* **COM2000**: The integrated steering column module containing stalk switches and lighting controls [examples/PacketParser/PacketParser.ino:119].
* **SatNav (Satellite Navigation)**: Integrated navigation systems (e.g., RT3/RT4) communicating via dedicated VAN IDENs [examples/PacketParser/PacketParser.ino:106-116].
* **MCP2551**: A high-speed 5V CAN transceiver utilized with a level converter to interface ESP8266/ESP32 boards to the VAN bus [README.md:52-56].
* **SN65HVD230**: A 3.3V CAN transceiver capable of direct connection to ESP8266/ESP32 GPIO pins without an external level shifter [README.md:82-85].

### Diagram 2: Hardware and Driver Entities to Code Space Mapping
```mermaid
graph TD
  subgraph HardwareSpace["Hardware & Transceiver Space"]
    HW_MCP["MCP2551 / SN65HVD230 Transceiver"]
    HW_GPIO["ESP8266 / ESP32 GPIO Pins"]
    HW_TIMER["Hardware Timer (ESP32/ESP8266)"]
  end

  subgraph DriverCodeSpace["Code Entity Space"]
    CD_RX["VanBusRx (RxPinChangeIsr)"]:::code
    CD_TX["TVanPacketTxQueue::Setup()"]:::code
    CD_ISR["SendBitIsr()"]:::code
  end

  HW_MCP --> HW_GPIO
  HW_GPIO --> CD_RX
  HW_GPIO --> CD_TX
  HW_TIMER --> CD_ISR
  CD_TX --> CD_ISR
```
Sources: [README.md:52-105](), [src/VanBusTx.cpp:69-190]()

---

## Library and Codebase Concepts

* **TVanPacketRxDesc / TVanPacketTxDesc**: Core data structures representing received and transmitting packet descriptors, managing byte buffers, sizes, and states [src/VanBusRx.h:1-50, src/VanBusTx.h:32-74].
* **Drop Policy**: The strategy employed by `TVanPacketRxQueue` when incoming traffic exceeds buffer capacity, customizable via callbacks [src/VanBusRx.cpp:1-50].
* **Jitter**: Microsecond-scale timing variations on the physical bus compensated via cycle-counting algorithms within the receiver interrupt service routines [src/VanBusRx.cpp:1-50].
* **IRAM_ATTR**: A compiler macro (`ICACHE_RAM_ATTR` on ESP8266) placing time-critical ISR functions into Instruction RAM to avoid flash-access latency penalties during high-speed bit-banging [src/VanBusTx.cpp:36].

Sources: [src/VanBusRx.h:1-50](), [src/VanBusTx.h:32-74](), [src/VanBusTx.cpp:36]()