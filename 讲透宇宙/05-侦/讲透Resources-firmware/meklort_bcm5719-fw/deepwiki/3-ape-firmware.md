<!-- source: DeepWiki mcp.deepwiki.com · repo meklort/bcm5719-fw · page 3 APE Firmware · fetched 2026-11-16 -->

# APE Firmware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ape/CMakeLists.txt](ape/CMakeLists.txt)
- [ape/include/ape_main.h](ape/include/ape_main.h)
- [ape/main.c](ape/main.c)
- [ape/rmu.c](ape/rmu.c)
- [ape/vectors.c](ape/vectors.c)

</details>



The Alternate Processor Engine (APE) firmware is a management subsystem executing on an ARM Cortex-M3 core embedded within the BCM5719 controller. It operates independently of the host system, providing out-of-band network management, Baseboard Management Controller (BMC) communication via the Network Controller-Sideband Interface (NC-SI), and Remote Management Unit (RMU) packet processing. 

The APE firmware is structured into modular components handling system initialization, interrupt vectors, packet routing, and network port controls as defined in `ape/CMakeLists.txt` [ape/CMakeLists.txt:49-74]().

Sources: `ape/CMakeLists.txt` [ape/CMakeLists.txt:49-74]()

---

## Firmware Architecture Overview

```mermaid
graph TD
    subgraph "APE Core Architecture"
        Startup["APE Startup & Vectors<br/>vectors.c"] --> MainLoop["Main Event Loop & Commands<br/>main.c"]
        MainLoop --> RMU["RMU & BMC Packet Handler<br/>rmu.c"]
        MainLoop --> NCSI["NC-SI Protocol Stack<br/>NCSI.h"]
        MainLoop --> Ports["Network Port Library<br/>Network.h"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3.1: High-level architectural relationships among APE firmware subsystems.*

Sources: `ape/CMakeLists.txt` [ape/CMakeLists.txt:51-54](), `ape/vectors.c` [ape/vectors.c:76-129](), `ape/rmu.c` [ape/rmu.c:58-114]()

---

## 3.1. APE Startup, Vectors and Main Loop

The APE boot sequence begins when the processor jumps to the entry point defined by the linker script (`ape.ld`). The vector table (`gVectors`) configures the ARM Cortex-M3 exception and interrupt handlers, mapping hardware events such as timer ticks, RMU events, and packet arrivals to specific callback functions. 

The main loop (`loaderLoop` / `main`) processes incoming loader commands from shared memory (`SHM`), handles driver event notifications via `handleDriverEvent`, and coordinates CPU resets (`wait_for_rx`) as seen in `ape/main.c` [ape/main.c:84-191]().

For deep technical details on startup routines, linker scripts, and vector redirection, see [APE Startup, Vectors and Main Loop](#3.1).

Sources: `ape/vectors.c` [ape/vectors.c:76-129](), `ape/main.c` [ape/main.c:84-191]()

---

## 3.2. RMU and BMC Packet Handling

The Remote Management Unit (RMU) subsystem manages traffic between the BMC and the network controller. During initialization (`RMU_init`), the firmware configures mode registers, sets up memory error-correction coding (ECC), and enables the RMU transmit and receive state machines (`ape/rmu.c` [ape/rmu.c:58-114]()).

```mermaid
graph TD
    subgraph "RMU Packet Flow"
        Init["RMU_init()<br/>rmu.c"] --> CheckRx["BmcToNcRxStatus.New<br/>main.c"]
        CheckRx -->|"Bad Packet"| BadPkt["RMU_resetBadPacket()<br/>rmu.c"]
        CheckRx -->|"Valid Packet"| ProcPkt["handleBMCPacket()<br/>main.c"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3.2: RMU initialization and packet error-recovery workflow.*

If packet corruption or state-machine wedges occur, `RMU_resetBadPacket` asserts the `ResetBad` bit and polls until the controller recovers [ape/rmu.c:116-130](). 

For full details on packet buffers, flow control thresholds, and watchdog timers, see [RMU and BMC Packet Handling](#3.2).

Sources: `ape/rmu.c` [ape/rmu.c:58-130](), `ape/main.c` [ape/main.c:193-218]()

---

## 3.3. NC-SI Protocol Stack

The NC-SI (Network Controller-Sideband Interface) protocol stack processes management control frames received from the BMC. It dispatches commands through the `gNCSIHandlers` table, manages package and channel states, and generates Asynchronous Event Notifications (AEN) to report link status changes or hardware errors.

For implementation details on command parsing, response codes, and protocol unit tests, see [NC-SI Protocol Stack](#3.3).

Sources: `ape/main.c` [ape/main.c:57-57]()

---

## 3.4. Network Port Library

The Network Port Library abstracts physical network interfaces via the `NetworkPort_t` structure. It manages port initialization, hardware resets, link state polling, and allocates transmit/receive block pools for passthrough and management traffic.

For information regarding port-specific register windows and link management routines, see [Network Port Library](#3.4).

Sources: `ape/main.c` [ape/main.c:71-74]()

---

