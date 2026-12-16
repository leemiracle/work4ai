<!-- source: DeepWiki mcp.deepwiki.com · repo meklort/bcm5719-fw · page 5 Hardware Register Definitions & IP-XACT · fetched 2026-11-16 -->

# Hardware Register Definitions & IP-XACT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/bcm5719_GEN.h](include/bcm5719_GEN.h)
- [ipxact/APE.xml](ipxact/APE.xml)
- [ipxact/FILTERS.xml](ipxact/FILTERS.xml)
- [ipxact/bcm5719.xml](ipxact/bcm5719.xml)
- [ipxact/regen.sh](ipxact/regen.sh)
- [libs/bcm5719/APE_sym.s](libs/bcm5719/APE_sym.s)
- [simulator/bcm5719_GEN.cpp](simulator/bcm5719_GEN.cpp)
- [simulator/bcm5719_GEN_sim.cpp](simulator/bcm5719_GEN_sim.cpp)

</details>



## Purpose and Scope

This page provides a high-level overview of how the BCM5719 firmware codebase defines and interacts with hardware registers, peripheral memory maps, and shared communication structures. The single source of truth for all register layouts, bitfields, offsets, and enumerations is a collection of Accellera IP-XACT XML component files located in the `ipxact/` directory [ipxact/regen.sh:1-63](). Through a custom generation script, these XML definitions are translated into C headers for firmware, C++ register wrappers for the host simulator, assembly symbol definitions for linkers, and simulation binding files [ipxact/regen.sh:1-63]().

For deep technical details, memory offset calculations, and register bitfield breakdowns, please refer to the child pages:
- [DEVICE and GEN Register Blocks](#5.1)
- [APE, APE_PERI, NVIC and Filters Registers](#5.2)
- [Shared Memory (SHM) and Channels](#5.3)
- [Header Regeneration Pipeline](#5.4)

---

## 5.1 DEVICE and GEN Register Blocks

The `DEVICE` register blocks correspond to core PCI function control registers, MAC/EMAC configuration, and physical layer interface controls located across functional blocks (`DEVICE`, `DEVICE1`, `DEVICE2`, `DEVICE3`). The `GEN` (General Communication) block resides at base address `0xB50` and provides essential mailboxes, bootcode ready signatures, and driver state exchange fields [ipxact/bcm5719.xml:9-40](), [include/bcm5719_GEN.h:82-82]().

The GEN block defines key synchronization mailboxes such as `GEN_FW_MBOX` (firmware ready signature `0xB49A89AB`) and `GEN_DATA_SIG` (driver ready state `0x4B657654` and error codes like `0xBAD0000`) [ipxact/bcm5719.xml:21-68](), [include/bcm5719_GEN.h:85-141](). These registers allow Stage1 bootcode, APE management firmware, and host drivers to coordinate state transitions without race conditions.

For details, see [DEVICE and GEN Register Blocks](#5.1).

Sources: `ipxact/bcm5719.xml`, `include/bcm5719_GEN.h`, `simulator/bcm5719_GEN_sim.cpp`

---

## 5.2 APE, APE_PERI, NVIC and Filters Registers

The ARM Cortex-M3 APE (Alternate Processor Engine) core relies on a dedicated set of control, peripheral, and interrupt management registers. These include the ARM Nested Vectored Interrupt Controller (`NVIC` at `0xE000E000`), APE core configuration (`APE` at `0x60200000`), APE peripherals (`APE_PERI` at `0x60240000`), and hardware packet `FILTERS` blocks (`FILTERS0` through `FILTERS3`) [libs/bcm5719/APE_sym.s:45-143](), [ipxact/APE.xml:8-61]().

Additionally, network packet input and output window buffers (`RX_PORT0` through `RX_PORT3` at `0xA0000000`, and `TX_PORT0` through `TX_PORT3` at `0xA0020000`) provide memory-mapped windows through which frames are routed between physical ports and management firmware [libs/bcm5719/APE_sym.s:89-119](), [ipxact/APE.xml:62-125]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["NVIC"] --> B["ipxact/APE.xml"]
        C["APE"] --> B
        D["APE_PERI"] --> B
        E["FILTERS0"] --> F["ipxact/FILTERS.xml"]
        G["RX_PORT0"] --> B
        H["TX_PORT0"] --> B
    end
    
    subgraph "Natural Language Space"
        I["Interrupt Controller"] --> A
        J["APE Core Registers"] --> C
        K["Packet Filtering Rules"] --> E
        L["Network RX/TX Windows"] --> G
    end
```
*Figure 1: Mapping APE peripheral entities from IP-XACT XML specifications.*

Sources: `ipxact/APE.xml`, `ipxact/FILTERS.xml`, `libs/bcm5719/APE_sym.s`

For details, see [APE, APE_PERI, NVIC and Filters Registers](#5.2).

---

## 5.3 Shared Memory (SHM) and Channels

Shared memory (`SHM`) blocks facilitate inter-processor communication between the MIPS bootcode, the ARM APE processor, and the host driver. The main SHM regions (`SHM`, `SHM1`, `SHM2`, `SHM3`) are accompanied by per-channel communication blocks (`SHM_CHANNEL0` through `SHM_CHANNEL3`) located in the `0x60220000` memory window [libs/bcm5719/APE_sym.s:57-76](), [libs/bcm5719/APE_sym.s:145-155]().

These structures house handshake flags, configuration parameters, and status indicators that define driver-firmware interaction contracts.

For details, see [Shared Memory (SHM) and Channels](#5.3).

Sources: `libs/bcm5719/APE_sym.s`

---

## 5.4 Header Regeneration Pipeline

The build system relies on an automated regeneration pipeline managed by `ipxact/regen.sh`. This script invokes an external IP-XACT tool (`ipxact`) to process XML component files (`bcm5719.xml`, `APE_xml`, `DEVICE.xml`, `SHM.xml`, `NVM.xml`, `FILTERS.xml`, `NVIC.xml`) and produce output headers, simulator binding source files (`.cpp`), and assembly symbol tables (`bcm5719_sym.s`, `APE_sym.s`) [ipxact/regen.sh:1-63]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        S1["ipxact/regen.sh"] --> XML["ipxact/*.xml"]
        XML --> H["include/bcm5719_*.h"]
        XML --> CPP["simulator/*_sim.cpp"]
        XML --> ASM["libs/bcm5719/*_sym.s"]
    end

    subgraph "Natural Language Space"
        T1["Regeneration Pipeline"] --> S1
        T2["Register Component XMLs"] --> XML
        T3["C Header Outputs"] --> H
        T4["Simulator Bindings"] --> CPP
        T5["Assembly Symbol Stubs"] --> ASM
    end
```
*Figure 2: The IP-XACT header regeneration pipeline linking XML definitions to firmware headers and simulator code.*

Sources: `ipxact/regen.sh`, `ipxact/bcm5719.xml`, `ipxact/APE.xml`

For details, see [Header Regeneration Pipeline](#5.4).

---

