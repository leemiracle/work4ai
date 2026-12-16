<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/MQSim · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MQSim.vcxproj](MQSim.vcxproj)
- [MQSim.vcxproj.filters](MQSim.vcxproj.filters)
- [MQSim.vcxproj.user](MQSim.vcxproj.user)
- [README.md](README.md)

</details>



This document provides a comprehensive overview of MQSim, a high-fidelity solid-state drive (SSD) simulation framework. It covers the system's purpose, architecture, core components, and capabilities. For detailed configuration information, see [Configuration](#3). For implementation specifics of individual subsystems, refer to [Host System](#4) and [SSD Device](#5).

## What is MQSim

MQSim is a discrete-event simulator designed to accurately model the behavior of modern NVMe and conventional SATA-based SSDs. The framework addresses critical gaps in existing SSD simulators by providing faithful modeling of:

- **Multi-queue host interface protocols** (NVMe with multiple submission/completion queues)
- **Steady-state SSD behavior** including garbage collection and wear leveling effects  
- **End-to-end I/O request latency** from host generation to completion
- **Detailed flash memory characteristics** including ONFI protocol compliance

The simulator can operate as a standalone tool or be integrated within larger full-system simulation environments. It supports both synthetic workload generation and trace-based replay for comprehensive performance analysis.

**Sources:** [README.md:1-10]()

## System Architecture

MQSim follows a modular, layered architecture that separates concerns between simulation orchestration, host system modeling, and SSD device simulation.

### High-Level System Organization

```mermaid
graph TB
    subgraph "Configuration Layer"
        WorkloadXML["workload.xml"]
        SSDConfigXML["ssdconfig.xml"]
    end
    
    subgraph "Simulation Control"
        MainCpp["main.cpp"]
        SimEngine["Engine"]
        HostSystem["Host_System"] 
        SSDDevice["SSD_Device"]
    end
    
    subgraph "Host Infrastructure"
        IOFlowBase["IO_Flow_Base"]
        IOFlowSynth["IO_Flow_Synthetic"]
        IOFlowTrace["IO_Flow_Trace_Based"]
        PCIeRC["PCIe_Root_Complex"]
        PCIeSwitch["PCIe_Switch"]
        SATAHBA["SATA_HBA"]
    end
    
    subgraph "SSD Internal Components"
        HostInterfaceNVMe["Host_Interface_NVMe"]
        HostInterfaceSATA["Host_Interface_SATA"]
        FTLFirmware["FTL"]
        DataCache["Data_Cache_Manager_Flash_Advanced"]
        AddressMapping["Address_Mapping_Unit_Page_Level"]
        GCUnit["GC_and_WL_Unit_Page_Level"]
        NVMPHY["NVM_PHY_ONFI_NVDDR2"]
    end
    
    WorkloadXML --> MainCpp
    SSDConfigXML --> MainCpp
    MainCpp --> SimEngine
    SimEngine --> HostSystem
    SimEngine --> SSDDevice
    
    HostSystem --> IOFlowBase
    IOFlowBase --> IOFlowSynth
    IOFlowBase --> IOFlowTrace
    HostSystem --> PCIeRC
    HostSystem --> SATAHBA
    PCIeRC --> PCIeSwitch
    
    SSDDevice --> HostInterfaceNVMe
    SSDDevice --> HostInterfaceSATA
    SSDDevice --> FTLFirmware
    FTLFirmware --> DataCache
    FTLFirmware --> AddressMapping
    FTLFirmware --> GCUnit
    SSDDevice --> NVMPHY
    
    PCIeSwitch --> HostInterfaceNVMe
    SATAHBA --> HostInterfaceSATA
```

**Sources:** [src/main.cpp:36](), [src/sim/Engine.cpp:42](), [src/exec/Host_System.cpp:46](), [src/exec/SSD_Device.cpp:52]()

## Core Components

### Simulation Engine and Orchestration

The simulation is orchestrated by the `Engine` class which implements discrete-event simulation using an event tree for efficient time-ordered event processing. The main entry point in `main.cpp` handles command-line argument parsing and coordinates between configuration loading and simulation execution.

| Component | Class | Purpose |
|-----------|-------|---------|
| Main Controller | `main.cpp` | Entry point, argument parsing, simulation orchestration |
| Simulation Engine | `Engine` | Discrete-event simulation management |
| Event Management | `EventTree` | Time-ordered event queue implementation |
| Configuration | `Parameter_Set_Base` hierarchy | XML-based parameter loading and validation |

**Sources:** [src/main.cpp:36](), [src/sim/Engine.cpp:42](), [src/sim/EventTree.cpp:43]()

### Host System Architecture

```mermaid
graph TB
    subgraph "Host System Core"
        HostSys["Host_System"]
        IOFlowMgr["I/O Flow Management"]
    end
    
    subgraph "I/O Flow Types"
        IOFlowBase["IO_Flow_Base"]
        IOFlowSynth["IO_Flow_Synthetic"]
        IOFlowTrace["IO_Flow_Trace_Based"]
    end
    
    subgraph "PCIe Infrastructure"
        PCIeRC["PCIe_Root_Complex"]
        PCIeSwitch["PCIe_Switch"] 
        PCIeLink["PCIe_Link"]
    end
    
    subgraph "Request Processing"
        HostIOReq["Host_IO_Request"]
        PCIeMsg["PCIe_Message"]
    end
    
    HostSys --> IOFlowMgr
    IOFlowMgr --> IOFlowBase
    IOFlowBase --> IOFlowSynth
    IOFlowBase --> IOFlowTrace
    
    HostSys --> PCIeRC
    PCIeRC --> PCIeSwitch
    PCIeSwitch --> PCIeLink
    
    IOFlowSynth --> HostIOReq
    IOFlowTrace --> HostIOReq
    HostIOReq --> PCIeMsg
    PCIeMsg --> PCIeLink
```

The host system provides sophisticated I/O generation and host interface infrastructure modeling. The `IO_Flow_Base` class serves as the foundation for both synthetic workload generation (`IO_Flow_Synthetic`) and trace-based replay (`IO_Flow_Trace_Based`).

**Sources:** [src/host/IO_Flow_Base.cpp:29](), [src/host/IO_Flow_Synthetic.cpp:30](), [src/host/IO_Flow_Trace_Based.cpp:31](), [src/host/PCIe_Root_Complex.cpp:33]()

### SSD Device Internal Architecture

```mermaid
graph TB
    subgraph "Host Interface Layer"
        HINVMe["Host_Interface_NVMe"]
        HISATA["Host_Interface_SATA"]
        ReqFetch["Request Fetch Unit"]
    end
    
    subgraph "Firmware and Translation"
        NVMFirmware["NVM_Firmware"]
        FTLCore["FTL"]
        AddrMapPage["Address_Mapping_Unit_Page_Level"]
        AddrMapHybrid["Address_Mapping_Unit_Hybrid"]
    end
    
    subgraph "Data Management"
        DataCacheAdv["Data_Cache_Manager_Flash_Advanced"]
        DataCacheSimple["Data_Cache_Manager_Flash_Simple"]
        DataCacheFlash["Data_Cache_Flash"]
    end
    
    subgraph "Background Operations"
        GCWLUnit["GC_and_WL_Unit_Page_Level"]
        FlashBlockMgr["Flash_Block_Manager"]
    end
    
    subgraph "Transaction Scheduling"
        TSUBase["TSU_Base"]
        TSUOutOrder["TSU_OutofOrder"]
        TSUPriority["TSU_Priority_OutofOrder"]
        FlashTxnQueue["Flash_Transaction_Queue"]
    end
    
    subgraph "Physical Layer"
        NVMPHY["NVM_PHY_ONFI_NVDDR2"]
        ONFIChannel["ONFI_Channel_NVDDR2"]
        FlashChip["Flash_Chip"]
        Die["Die"]
        Plane["Plane"]
        Block["Block"]
    end
    
    HINVMe --> ReqFetch
    HISATA --> ReqFetch
    ReqFetch --> NVMFirmware
    NVMFirmware --> FTLCore
    
    FTLCore --> AddrMapPage
    FTLCore --> AddrMapHybrid
    FTLCore --> DataCacheAdv
    FTLCore --> DataCacheSimple
    FTLCore --> GCWLUnit
    FTLCore --> FlashBlockMgr
    
    DataCacheAdv --> DataCacheFlash
    DataCacheSimple --> DataCacheFlash
    
    GCWLUnit --> TSUBase
    FlashBlockMgr --> TSUBase
    AddrMapPage --> TSUBase
    TSUBase --> TSUOutOrder
    TSUBase --> TSUPriority
    TSUOutOrder --> FlashTxnQueue
    TSUPriority --> FlashTxnQueue
    
    FlashTxnQueue --> NVMPHY
    NVMPHY --> ONFIChannel
    ONFIChannel --> FlashChip
    FlashChip --> Die
    Die --> Plane
    Plane --> Block
```

The SSD device simulation encompasses multiple layers from host interface protocols down to individual flash memory operations. Key components include:

- **Host Interface Layer**: `Host_Interface_NVMe` and `Host_Interface_SATA` handle protocol-specific request processing
- **Translation Layer**: `FTL` coordinates between multiple subsystems for address translation and data management
- **Cache Management**: Advanced (`Data_Cache_Manager_Flash_Advanced`) and simple (`Data_Cache_Manager_Flash_Simple`) caching policies
- **Background Operations**: `GC_and_WL_Unit_Page_Level` manages garbage collection and wear leveling
- **Transaction Scheduling**: `TSU_Base` hierarchy provides different scheduling policies including out-of-order execution

**Sources:** [src/ssd/Host_Interface_NVMe.cpp:58](), [src/ssd/FTL.cpp:54](), [src/ssd/Address_Mapping_Unit_Page_Level.cpp:46](), [src/ssd/Data_Cache_Manager_Flash_Advanced.cpp:49](), [src/ssd/GC_and_WL_Unit_Page_Level.cpp:56]()

## Key Capabilities

### Multi-Queue Support
MQSim provides native support for NVMe's multi-queue architecture through the `Host_Interface_NVMe` class, which models submission and completion queues with configurable queue depths and fetch sizes.

### Flash Memory Modeling
The framework includes detailed flash memory simulation down to the page level, with support for:
- **Flash Technologies**: SLC, MLC, TLC via `Flash_Parameter_Set`
- **ONFI Protocol**: Compliant timing models in `NVM_PHY_ONFI_NVDDR2`
- **Command Suspension**: Configurable suspend/resume support for program and erase operations

### Address Translation
Multiple address mapping strategies are supported:
- **Page-Level Mapping**: `Address_Mapping_Unit_Page_Level` for fine-grained translation
- **Hybrid Mapping**: `Address_Mapping_Unit_Hybrid` for mixed block/page approaches
- **Cached Mapping Tables**: Configurable CMT size and sharing modes

### Workload Generation
Flexible workload specification through:
- **Synthetic Generation**: `IO_Flow_Synthetic` with configurable patterns, sizes, and arrival rates
- **Trace Replay**: `IO_Flow_Trace_Based` supporting ASCII trace formats
- **Multiple Flows**: Up to 8 concurrent I/O flows per scenario

**Sources:** [src/ssd/Host_Interface_NVMe.cpp:58](), [src/nvm_chip/flash_memory/Flash_Chip.cpp:39](), [src/ssd/Address_Mapping_Unit_Page_Level.cpp:46](), [src/host/IO_Flow_Synthetic.cpp:30](), [README.md:120-184]()

## Configuration and Execution

MQSim uses XML-based configuration files for both SSD device parameters and workload definitions. The simulation accepts two primary input files:

```bash
$ ./MQSim -i <SSD Configuration File> -w <Workload Definition File>
```

Configuration is handled through a hierarchy of parameter set classes (`Device_Parameter_Set`, `Flash_Parameter_Set`, `IO_Flow_Parameter_Set`) that parse and validate XML input files. If configuration files don't exist, MQSim generates sample templates automatically.

**Sources:** [README.md:27-47](), [src/exec/Device_Parameter_Set.cpp:22](), [src/exec/Flash_Parameter_Set.cpp:24](), [src/exec/IO_Flow_Parameter_Set.cpp:27]()

---

