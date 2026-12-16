<!-- source: DeepWiki mcp.deepwiki.com · repo meklort/bcm5719-fw · page 4 Support Libraries · fetched 2026-11-16 -->

# Support Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/headers.cmake](cmake/headers.cmake)
- [include/bcm5719-endian.h](include/bcm5719-endian.h)
- [libs/CMakeLists.txt](libs/CMakeLists.txt)
- [libs/Compress/CMakeLists.txt](libs/Compress/CMakeLists.txt)
- [libs/NCSI/CMakeLists.txt](libs/NCSI/CMakeLists.txt)
- [libs/NCSI/tests/CMakeLists.txt](libs/NCSI/tests/CMakeLists.txt)
- [libs/Timer/CMakeLists.txt](libs/Timer/CMakeLists.txt)
- [libs/VPD/CMakeLists.txt](libs/VPD/CMakeLists.txt)

</details>



## Purpose and Scope

The `libs/` directory contains shared functional modules, hardware abstractions, and utility routines used across the BCM5719 firmware components (Stage1 MIPS bootcode, APE Cortex-M3 firmware) as well as host-side utilities and simulation tests. These libraries abstract low-level peripheral access (such as MDIO/MII transactions, SPI non-volatile RAM programming, and APE shared memory handshakes) and provide common utilities like timers, compression algorithms, formatting functions, and command-line parsing.

As a parent page, this section provides a high-level overview of the library subsystems. Detailed technical specifications, register layouts, and API references are maintained in the respective child pages.

```mermaid
graph TD
    subgraph "Support Libraries libs/"
        MII["MII libs/MII"]
        NVRam["NVRam libs/NVRam"]
        APE["APE libs/APE"]
        Timer["Timer libs/Timer"]
        Compress["Compress libs/Compress"]
        OptParse["OptParse libs/OptParse"]
        elfio["elfio libs/elfio"]
    end
    
    subgraph "Consuming Components"
        Stage1["Stage1 MIPS Bootcode"]
        APEFW["APE Cortex-M3 Firmware"]
        HostTools["Host Tools utils/"]
    end

    MII --> Stage1
    NVRam --> Stage1
    NVRam --> HostTools
    APE --> APEFW
    Timer --> Stage1
    Timer --> APEFW
    Compress --> HostTools
    elfio --> HostTools
    OptParse --> HostTools
```
Sources: `[libs/CMakeLists.txt:46-63]()`

---

## 4.1 MII / PHY Library

The MII library provides foundational primitives for communicating with physical layer (PHY) transceivers connected to the BCM5719 ethernet controllers. It handles standard MDIO register reads and writes, PHY identification, and link negotiation helper routines.

For detailed information, see [MII / PHY Library](#4.1).

Sources: `[libs/CMakeLists.txt:48-48]()`

---

## 4.2 NVRam Library

The NVRam library implements non-volatile storage access, supporting direct SPI flash read/write operations, bitbang SPI signaling, and specialized support for the EM100 hardware emulator. It also includes checksum validation routines and robust unit tests for flash image integrity.

For detailed information, see [NVRam Library](#4.2).

Sources: `[libs/CMakeLists.txt:46-46]()`

---

## 4.3 APE Shared Memory & Console Libraries

The APE support libraries manage the shared memory (SHM) interface between the host, the BMC, and the APE microcontroller. This category also aggregates supporting runtime modules including printf formatting backends (`ape_putchar`, `em100_putchar`, `mips_putchar`), strict compilation guards (`banned.h`), high-resolution hardware timers, and firmware compression routines.

For detailed information, see [APE Shared Memory & Console Libraries](#4.3).

Sources: `[libs/CMakeLists.txt:47-51](), [libs/CMakeLists.txt:60-62]()`

---

## 4.4 Third-Party Libraries (elfio, OptParse, googletest)

To support host-side build tools, firmware packaging, and simulation testing, the repository embeds standard third-party utility libraries. These include `elfio` for parsing and modifying ELF binaries, `OptParse` for command-line option processing, and Google Test (`googletest`) for running unit tests within the simulation framework.

For detailed information, see [Third-Party Libraries (elfio, OptParse, googletest)](#4.4).

Sources: `[libs/CMakeLists.txt:56-56](), [libs/CMakeLists.txt:63-63]()`

---

