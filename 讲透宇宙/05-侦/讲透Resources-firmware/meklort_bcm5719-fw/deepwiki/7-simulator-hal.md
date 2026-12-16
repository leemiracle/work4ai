<!-- source: DeepWiki mcp.deepwiki.com · repo meklort/bcm5719-fw · page 7 Simulator / HAL · fetched 2026-11-16 -->

# Simulator / HAL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simulator/CMakeLists.txt](simulator/CMakeLists.txt)
- [simulator/HAL.cpp](simulator/HAL.cpp)
- [simulator/include/CXXRegister.h](simulator/include/CXXRegister.h)
- [simulator/pci_config.h](simulator/pci_config.h)

</details>



The Hardware Access Layer (`simulator/`) provides a C++ register simulation and hardware abstraction environment used by host-side tools (such as `bcmregtool` and `bcmflash`) to interact with physical BCM5719 hardware via PCI or emulate register blocks in software. 

This page serves as an overview of the HAL architecture. For detailed information, see the child pages:
- [CXXRegister and HAL Initialization](#7.1)
- [Generated Simulation Bindings](#7.2)

Sources: [simulator/HAL.cpp:1-173](), [simulator/CMakeLists.txt:1-84]()

---

## Architecture Overview

```mermaid
graph TD
    subgraph "Host Tools"
        A["bcmregtool / bcmflash"]
    end
    subgraph "Hardware Access Layer"
        B["HAL_init (simulator/HAL.cpp)"]
        C["HAL_probePCI (simulator/pci.cpp)"]
        D["CXXRegisterBase (simulator/include/CXXRegister.h)"]
    end
    subgraph "Simulation Bindings"
        E["init_bcm5719_DEVICE_sim"]
        F["init_bcm5719_APE_sim"]
        G["init_bcm5719_SHM_sim"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
```
*Diagram 1: HAL Initialization and Simulation Binding Flow*

Sources: [simulator/HAL.cpp:129-173](), [simulator/include/CXXRegister.h:54-72](), [simulator/CMakeLists.txt:11-75]()

---

## 7.1. CXXRegister and HAL Initialization

The HAL initialization routine (`HAL_init`) coordinates device discovery, PCI configuration mapping, and the instantiation of register wrapper objects [simulator/HAL.cpp:129-173](). It relies on `HAL_probePCI` to locate supported vendor and device IDs (such as `0x14e4` and `0x1657`) [simulator/HAL.cpp:80-96]().

Register fields are wrapped using the `CXXRegisterBase` class template (`simulator/include/CXXRegister.h`), which manages bit positions, masks, enum string mappings, and read/write callback execution [simulator/include/CXXRegister.h:54-218](). PCI configuration structures are defined via `pci_config_t` [simulator/pci_config.h:32-66]().

For detailed information on initialization sequences, PCI probing, and register wrapper templates, see [CXXRegister and HAL Initialization](#7.1).

Sources: [simulator/HAL.cpp:80-173](), [simulator/include/CXXRegister.h:54-218](), [simulator/pci_config.h:32-66]()

---

## 7.2. Generated Simulation Bindings

```mermaid
graph LR
    subgraph "Simulation Handlers"
        H["loader_read_mem"] --> I["SHM.LoaderCommand"]
        J["loader_write_mem"] --> K["SHM.LoaderArg1"]
    end
    subgraph "Block Initializers"
        L["init_bcm5719_DEVICE_sim"]
        M["init_bcm5719_APE_sim"]
        N["init_bcm5719_SHM_sim"]
    end
    
    I --> L
    K --> M
```
*Diagram 2: Memory-Mapped Simulation Handlers and Block Initializers*

The simulator relies on a collection of generated `*_sim.cpp` source files to register read and write callback hooks for each hardware component block [simulator/CMakeLists.txt:11-75](). These include DEVICE registers, APE management cores, shared memory (`SHM`), MII/PHY interfaces, NVM blocks, packet filters, and TX/RX port windows [simulator/HAL.cpp:142-171]().

Specialized helper functions like `loader_read_mem` and `loader_write_mem` use shared memory mailbox commands (`SHM.LoaderCommand`) to communicate with running firmware contexts [simulator/HAL.cpp:98-127]().

For detailed information on per-block simulation bindings and callback registration, see [Generated Simulation Bindings](#7.2).

Sources: [simulator/HAL.cpp:98-171](), [simulator/CMakeLists.txt:11-75]()

---

