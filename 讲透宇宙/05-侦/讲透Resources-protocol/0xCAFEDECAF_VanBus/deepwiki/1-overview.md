<!-- source: DeepWiki mcp.deepwiki.com · repo 0xCAFEDECAF/VanBus · page 1 Overview · fetched 2026-11-16 -->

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

