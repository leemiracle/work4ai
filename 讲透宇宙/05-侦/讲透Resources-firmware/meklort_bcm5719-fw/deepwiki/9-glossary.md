<!-- source: DeepWiki mcp.deepwiki.com · repo meklort/bcm5719-fw · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.jenkins.groovy](.jenkins.groovy)
- [README.md](README.md)
- [ape/CMakeLists.txt](ape/CMakeLists.txt)
- [ape/include/ape_main.h](ape/include/ape_main.h)
- [ape/main.c](ape/main.c)
- [ape/rmu.c](ape/rmu.c)
- [ape/vectors.c](ape/vectors.c)
- [build.sh](build.sh)
- [include/APE_APE.h](include/APE_APE.h)
- [include/APE_APE_PERI.h](include/APE_APE_PERI.h)
- [include/bcm5719_APE.h](include/bcm5719_APE.h)
- [include/bcm5719_APE_PERI.h](include/bcm5719_APE_PERI.h)
- [include/bcm5719_eeprom.h](include/bcm5719_eeprom.h)
- [include/types.h](include/types.h)
- [ipxact/APE_component.xml](ipxact/APE_component.xml)
- [libs/NCSI/include/Ethernet.h](libs/NCSI/include/Ethernet.h)
- [libs/NCSI/include/NCSI.h](libs/NCSI/include/NCSI.h)
- [libs/NCSI/ncsi.c](libs/NCSI/ncsi.c)
- [utils/bcmflash/main.cpp](utils/bcmflash/main.cpp)
- [utils/bcmregtool/main.cpp](utils/bcmregtool/main.cpp)

</details>



## Purpose and Scope

This wiki page provides formal technical definitions for domain-specific terms, hardware blocks, software subsystems, communication protocols, and host utilities used across the `bcm5719-fw` codebase. Each entry details its architectural role, implementation characteristics, and primary code pointers.

---

## Term Definitions

### AEN (Asynchronous Event Notification)
An NC-SI protocol feature that allows the BCM5719 network controller to spontaneously transmit unsolicited event messages (such as link status changes or media disconnects) to the BMC without an explicit preceding request command.
* **Code Pointers:** Implemented within the NC-SI protocol stack [libs/NCSI/ncsi.c:1]() and associated header definitions [libs/NCSI/include/NCSI.h:1]().

### APE (Alternate Processor Engine)
The internal 32-bit ARM Cortex-M3 management processor embedded within the BCM5719. It operates asynchronously from the host CPU and main network data paths, executing out-of-band management firmware such as NC-SI protocol handling and RMU packet processing.
* **Code Pointers:** Defined in register maps [include/bcm5719_APE.h:82](), [include/APE_APE.h:82](), and main execution loop [ape/main.c:7]().

### BMC (Baseboard Management Controller)
An external management controller on the motherboard that communicates with the BCM5719 via sideband interfaces (NC-SI) to perform out-of-band server monitoring and remote administration.
* **Code Pointers:** BMC packet processing and RX/TX handling logic [ape/main.c:193]().

### bcmflash
A host-side utility (`utils/bcmflash/`) responsible for parsing, backing up, restoring, and flashing BCM5719 NVRAM images, updating MAC addresses, and replacing Stage1, Stage2, or APE firmware binaries.
* **Code Pointers:** Main image parsing and storage backend definitions [utils/bcmflash/main.cpp:7]().

### CPMU (Clock Power Management Unit)
The hardware block responsible for managing internal system clocks, power states, and power-saving features across the BCM5719 device.

### CXXRegister
A C++ template wrapper class used by the host simulation and Hardware Access Layer (`utils/cxx-sim/`) to emulate memory-mapped registers, intercepting read and write operations to simulate hardware behavior on a host machine.
* **Code Pointers:** Register template wrapping [include/bcm5719_APE.h:58]().

### elf2ape
A build-time conversion utility that translates standard ELF executable files into specialized APE binary formats required for fast-boot mechanisms and RAM loading (`--apeboot`).

### EM100Pro
A hardware SPI flash emulator tool (LeCroy/Frontline) connected directly to the BCM5719's SPI bus during development. It streams debug printouts and allows rapid firmware iteration without repeatedly reprogramming physical flash chips.
* **Code Pointers:** Console logging support [README.md:173]().

### EMAC (Ethernet MAC)
The Media Access Control hardware blocks within the BCM5719 responsible for Ethernet framing, flow control, checksum offloading, and packet transmission/reception across multiple network ports.

### GRC (Global Register Control)
A centralized hardware control block managing global device resets, clock gating, and configuration registers across the BCM5719 chip.
* **Code Pointers:** Reset timeout definitions [ape/main.c:69]().

### IP-XACT
An IEEE 1685 standard XML-based metadata format used as the single source of truth for BCM5719 hardware register definitions. It drives the automated header regeneration pipeline.
* **Code Pointers:** Component XML structure [ipxact/APE_component.xml:1]().

### MII (Media Independent Interface)
A support library (`libs/MII/`) providing register read/write abstractions (`MII_readRegister`/`MII_writeRegister`) to configure physical layer (PHY) transceivers and manage link auto-negotiation.

### NC-SI (Network Controller Sideband Interface)
An industry-standard management protocol stack implemented in `libs/NCSI/` that handles out-of-band communication between the BMC and the BCM5719 network controller via control command handlers (`gNCSIHandlers`).
* **Code Pointers:** Protocol stack core implementation [libs/NCSI/ncsi.c:67]().

### NVRAM (Non-Volatile RAM)
Serial flash memory attached to the BCM5719 storing persistent configuration parameters, VPD data, code directories, Stage1, Stage2, and APE firmware images.
* **Code Pointers:** EEPROM/NVRAM layout definitions [include/bcm5719_eeprom.h:45]().

### RMU (Remote Management Unit)
The APE subsystem responsible for routing and managing network traffic between the BMC and the external network interface via NC-SI. It includes mechanisms for bad packet recovery and watchdog timers.
* **Code Pointers:** Initialization and control routines [ape/rmu.c:58]().

### RX RISC
MIPS-based receive processor cores embedded in each BCM5719 network function channel. They handle packet receive pre-processing and are initialized, monitored, and synchronized by the APE firmware.
* **Code Pointers:** RX CPU status polling and wait routines [ape/main.c:158]().

### SHM (Shared Memory)
A dual-port shared memory region (`bcm5719_SHM.h`) located within the APE address space that facilitates inter-processor communication, event notifications, command handshakes, and status reporting between the host driver, APE, and MIPS cores.
* **Code Pointers:** Shared memory event handling [ape/main.c:84]().

### Stage1 / Stage2
The multi-phase bootloader architecture of the BCM5719. Stage1 consists of the MIPS-side primary bootcode (`crt.s`, `early_init_hw`) executed immediately out of reset, while Stage2 represents secondary boot images and auxiliary configuration data loaded from NVRAM code directories.
* **Code Pointers:** Image dumping and verification logic [utils/bcmflash/main.cpp:124]().

### uSWID (Micro Software Identification Tag)
Standardized software identification tags embedded into compiled firmware binaries at build time using configuration templates (`uswid.ini.in`) and Python scripts to track software provenance.
* **Code Pointers:** Firmware tagging rules [ape/CMakeLists.txt:76]().

### VPD (Vital Product Data)
Manufacturer-specific configuration and identification data stored within NVRAM (including device serial numbers, assigned MAC addresses, and board layout specifications).
* **Code Pointers:** Data structures and parsing helpers [include/bcm5719_eeprom.h:61]().

---

## Architectural Mapping Diagrams

### Diagram: Domain Subsystems to Code Entities (APE & RMU)

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        APE["Alternate Processor Engine (APE)"]
        RMU["Remote Management Unit (RMU)"]
        NCSI["NC-SI Protocol Stack"]
    end

    subgraph CodeSpace["Code Entity Space"]
        ApeMain["ape/main.c"]
        RmuCode["ape/rmu.c"]
        NcsiCode["libs/NCSI/ncsi.c"]
        ApeHeader["include/bcm5719_APE.h"]
    end

    APE -->|"Initialized by"| ApeMain
    APE -->|"Controlled via"| ApeHeader
    RMU -->|"Configured in"| RmuCode
    NCSI -->|"Processed by"| NcsiCode
```
*Sources: [ape/main.c:7](), [ape/rmu.c:58](), [libs/NCSI/ncsi.c:67](), [include/bcm5719_APE.h:82]()*

### Diagram: Bootloader Phases to Code Entities (Stage1, Stage2, NVRAM)

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        Stage1["Stage1 Bootcode (MIPS RX RISC)"]
        Stage2["Stage2 Bootcode Directory"]
        NVRAM["NVRAM Flash Storage"]
    end

    subgraph CodeSpace["Code Entity Space"]
        BcmFlash["utils/bcmflash/main.cpp"]
        EepromHeader["include/bcm5719_eeprom.h"]
        CrtFile["Stage1 Entry (crt.s)"]
    end

    Stage1 -->|"Initialized via"| CrtFile
    Stage2 -->|"Parsed by"| BcmFlash
    NVRAM -->|"Layout defined in"| EepromHeader
```
*Sources: [utils/bcmflash/main.cpp:124](), [include/bcm5719_eeprom.h:45]()*