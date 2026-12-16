# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MQSim.vcxproj](MQSim.vcxproj)
- [MQSim.vcxproj.filters](MQSim.vcxproj.filters)
- [MQSim.vcxproj.user](MQSim.vcxproj.user)
- [README.md](README.md)
- [src/main.cpp](src/main.cpp)

</details>



## Purpose and Scope

This document provides a high-level overview of MQSim's modular architecture, describing how the simulation engine orchestrates interactions between the host system and SSD device components. It covers the main architectural layers, key code entities, and data flow patterns that enable realistic SSD simulation.

For detailed configuration of workloads and device parameters, see [Configuration](#3). For implementation details of specific SSD subsystems, see [SSD Device](#5).

## Overall System Architecture

MQSim follows a layered architecture that separates configuration, simulation orchestration, host system modeling, and SSD device simulation into distinct but interconnected components.

### High-Level System Organization

```mermaid
graph TB
    subgraph "Configuration Layer"
        WL["workload.xml<br/>Workload Definitions"]
        SC["ssdconfig.xml<br/>SSD Configuration"]
    end
    
    subgraph "Simulation Orchestration"
        MAIN["main.cpp<br/>Main Controller"]
        ENG["sim/Engine<br/>Event-Driven Simulator"]
    end
    
    subgraph "Host System (src/exec/Host_System)"
        HS["Host_System"]
        IOF["IO_Flow_Base"]
        PCIE["PCIe_Root_Complex"]
        SATA["SATA_HBA"]
    end
    
    subgraph "SSD Device (src/exec/SSD_Device)"
        HI["Host_Interface_NVMe<br/>Host_Interface_SATA"]
        FTL["NVM_Firmware<br/>(Flash Translation Layer)"]
        CACHE["Data_Cache_Manager"]
        AMU["Address_Mapping_Unit"]
        GC["GC_and_WL_Unit"]
        PHY["NVM_PHY_ONFI_NVDDR2"]
        FLASH["Flash_Chip Array"]
    end
    
    WL --> MAIN
    SC --> MAIN
    MAIN --> ENG
    ENG --> HS
    ENG --> HI
    
    HS --> IOF
    HS --> PCIE
    HS --> SATA
    PCIE --> HI
    SATA --> HI
    
    HI --> FTL
    FTL --> CACHE
    FTL --> AMU
    FTL --> GC
    AMU --> PHY
    GC --> PHY
    PHY --> FLASH
```

Sources: [src/main.cpp:1-313](), [MQSim.vcxproj:1-306]()

## Key Code Entity Relationships

This diagram shows the primary classes and their interactions, bridging the conceptual architecture to actual code entities.

### Core Class Interactions

```mermaid
graph TB
    subgraph "Parameter Management (src/exec/)"
        EPS["Execution_Parameter_Set"]
        DPS["Device_Parameter_Set"]
        HPS["Host_Parameter_Set"]
        IPS["IO_Flow_Parameter_Set"]
    end
    
    subgraph "Main Orchestration"
        MAIN["main()"]
        SIM["Simulator (Engine)"]
    end
    
    subgraph "Host Components (src/host/)"
        HOST["Host_System"]
        IOBASE["IO_Flow_Base"]
        IOSYN["IO_Flow_Synthetic"]
        IOTRACE["IO_Flow_Trace_Based"]
        PCIERC["PCIe_Root_Complex"]
        SATAHBA["SATA_HBA"]
    end
    
    subgraph "SSD Components (src/ssd/)"
        SSDDEV["SSD_Device"]
        HINVME["Host_Interface_NVMe"]
        HISATA["Host_Interface_SATA"]
        NVMFW["NVM_Firmware"]
        DCMGR["Data_Cache_Manager_Flash_Advanced"]
        AMUPL["Address_Mapping_Unit_Page_Level"]
        GCWL["GC_and_WL_Unit_Page_Level"]
        NVMPHY["NVM_PHY_ONFI_NVDDR2"]
    end
    
    MAIN --> EPS
    EPS --> DPS
    EPS --> HPS
    HPS --> IPS
    
    MAIN --> HOST
    MAIN --> SSDDEV
    MAIN --> SIM
    
    HOST --> IOBASE
    IOBASE --> IOSYN
    IOBASE --> IOTRACE
    HOST --> PCIERC
    HOST --> SATAHBA
    
    SSDDEV --> HINVME
    SSDDEV --> HISATA
    SSDDEV --> NVMFW
    NVMFW --> DCMGR
    NVMFW --> AMUPL
    NVMFW --> GCWL
    NVMFW --> NVMPHY
    
    HOST --> HINVME
    HOST --> HISATA
```

Sources: [src/main.cpp:271-296](), [src/exec/SSD_Device.h:1-50](), [src/exec/Host_System.h:1-50]()

## Core Subsystems

### Configuration Management

MQSim uses XML-based configuration processed through parameter set classes that validate and distribute settings across the simulation.

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| Execution Parameters | Top-level simulation settings | `Execution_Parameter_Set` |
| Device Parameters | SSD hardware configuration | `Device_Parameter_Set` |
| Host Parameters | Host system and interface settings | `Host_Parameter_Set` |
| I/O Flow Parameters | Workload definitions | `IO_Flow_Parameter_Set_Synthetic`, `IO_Flow_Parameter_Set_Trace_Based` |

Sources: [src/exec/Execution_Parameter_Set.h](), [src/exec/Device_Parameter_Set.h](), [src/exec/Host_Parameter_Set.h](), [src/exec/IO_Flow_Parameter_Set.h]()

### Simulation Engine

The discrete event simulation engine in `src/sim/Engine` coordinates timing and event processing across all components. It maintains an event tree and provides the simulation clock that drives all component interactions.

Sources: [src/sim/Engine.h](), [src/sim/EventTree.h](), [src/sim/Sim_Event.h]()

### Host System Architecture

The host system simulates the complete I/O stack from request generation through host interface protocols.

```mermaid
graph TB
    subgraph "I/O Generation"
        SYNTH["IO_Flow_Synthetic<br/>Request Generator"]
        TRACE["IO_Flow_Trace_Based<br/>Trace Replay"]
    end
    
    subgraph "Host Interface Infrastructure"
        PCIERC["PCIe_Root_Complex"]
        PCIESW["PCIe_Switch"]
        PCIELINK["PCIe_Link"]
        SATAHBA["SATA_HBA"]
    end
    
    subgraph "Protocol Processing"
        NVMEQ["NVMe Queue Management"]
        SATANCQ["SATA NCQ Processing"]
    end
    
    SYNTH --> PCIERC
    TRACE --> PCIERC
    SYNTH --> SATAHBA
    TRACE --> SATAHBA
    
    PCIERC --> PCIESW
    PCIESW --> PCIELINK
    PCIELINK --> NVMEQ
    SATAHBA --> SATANCQ
```

Sources: [src/host/IO_Flow_Synthetic.h](), [src/host/IO_Flow_Trace_Based.h](), [src/host/PCIe_Root_Complex.h](), [src/host/SATA_HBA.h]()

### SSD Device Architecture

The SSD device implements a complete storage stack with realistic internal components and behaviors.

```mermaid
graph TB
    subgraph "Host Interface Layer"
        HINVME["Host_Interface_NVMe"]
        HISATA["Host_Interface_SATA"]
        RFU["Request Fetch Unit"]
        ISM["Input Stream Manager"]
    end
    
    subgraph "Firmware Layer (NVM_Firmware)"
        FTL["Flash Translation Layer"]
        CACHE["Data_Cache_Manager_Flash_Advanced"]
        AMU["Address_Mapping_Unit_Page_Level"]
        GC["GC_and_WL_Unit_Page_Level"]
        BLK["Flash_Block_Manager"]
    end
    
    subgraph "Transaction Layer"
        TSU["TSU_OutofOrder<br/>TSU_Priority_OutofOrder"]
        TXQ["Flash_Transaction_Queue"]
    end
    
    subgraph "Physical Layer"
        PHY["NVM_PHY_ONFI_NVDDR2"]
        CHAN["ONFI_Channel_NVDDR2"]
        CHIP["Flash_Chip"]
        DIE["Die"]
        PLANE["Plane"]
        BLOCK["Block"]
    end
    
    HINVME --> RFU
    HISATA --> RFU
    RFU --> ISM
    ISM --> FTL
    
    FTL --> CACHE
    FTL --> AMU
    FTL --> GC
    FTL --> BLK
    
    AMU --> TSU
    GC --> TSU
    BLK --> TSU
    TSU --> TXQ
    TXQ --> PHY
    
    PHY --> CHAN
    CHAN --> CHIP
    CHIP --> DIE
    DIE --> PLANE
    PLANE --> BLOCK
```

Sources: [src/ssd/Host_Interface_NVMe.h](), [src/ssd/NVM_Firmware.h](), [src/ssd/Address_Mapping_Unit_Page_Level.h](), [src/ssd/Data_Cache_Manager_Flash_Advanced.h](), [src/ssd/GC_and_WL_Unit_Page_Level.h](), [src/ssd/NVM_PHY_ONFI_NVDDR2.h]()

## Simulation Execution Flow

The simulation follows a structured initialization and execution pattern coordinated by the main controller.

### Initialization and Execution Sequence

```mermaid
sequenceDiagram
    participant main as "main()"
    participant config as "Execution_Parameter_Set"
    participant host as "Host_System"
    participant ssd as "SSD_Device"
    participant sim as "Simulator (Engine)"
    
    main->>config: "read_configuration_parameters()"
    main->>config: "read_workload_definitions()"
    
    main->>ssd: "new SSD_Device(device_config)"
    main->>host: "new Host_System(host_config)"
    main->>host: "Attach_ssd_device(&ssd)"
    
    main->>sim: "Reset()"
    main->>sim: "Start_simulation()"
    
    Note over sim: "Event-driven execution"
    sim->>host: "Generate I/O requests"
    host->>ssd: "Submit requests via PCIe/SATA"
    ssd->>ssd: "Process through FTL pipeline"
    ssd->>host: "Complete requests"
    
    sim->>main: "Simulation complete"
    main->>main: "collect_results()"
```

Sources: [src/main.cpp:260-312](), [src/main.cpp:231-251]()

### Key Execution Functions

The main execution flow centers around these critical functions:

- `main()` - Orchestrates the entire simulation lifecycle [src/main.cpp:260-312]()
- `read_configuration_parameters()` - Loads SSD device configuration [src/main.cpp:38-86]()
- `read_workload_definitions()` - Loads I/O scenario definitions [src/main.cpp:88-229]()
- `Simulator->Start_simulation()` - Begins event-driven execution [src/main.cpp:296]()
- `collect_results()` - Gathers simulation statistics [src/main.cpp:231-251]()

The simulation engine maintains precise timing through discrete event scheduling, ensuring that all component interactions follow realistic timing constraints and dependencies.

Sources: [src/main.cpp:260-312](), [src/sim/Engine.h](), [src/exec/SSD_Device.h](), [src/exec/Host_System.h]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main.cpp](src/main.cpp)

</details>



This document provides an overview of how to build, configure, and execute your first MQSim simulation. It covers the essential steps to get MQSim running and introduces the key concepts and workflow. For detailed platform-specific build instructions, see [Building and Installation](#2.1). For step-by-step guidance on executing simulations, see [Running Your First Simulation](#2.2).

## Overview

MQSim is a standalone SSD simulation framework that models both modern NVMe and conventional SATA-based SSDs. The simulator requires two input files: an SSD device configuration file and a workload definition file. It outputs detailed simulation results in XML format.

## Basic Workflow

The MQSim simulation process follows a straightforward workflow:

```mermaid
graph TB
    CONFIG["SSD Configuration File<br/>(ssdconfig.xml)"]
    WORKLOAD["Workload Definition File<br/>(workload.xml)"]
    BUILD["Build MQSim<br/>(make or Visual Studio)"]
    EXECUTE["Execute Simulation<br/>(./MQSim -i config -w workload)"]
    RESULTS["Simulation Results<br/>(workload_scenario_N.xml)"]
    
    CONFIG --> EXECUTE
    WORKLOAD --> EXECUTE
    BUILD --> EXECUTE
    EXECUTE --> RESULTS
```

**MQSim Simulation Workflow**

Sources: [README.md:27-46](), [src/main.cpp:260-312]()

## Key Components

MQSim's architecture consists of several core components that work together during simulation execution:

```mermaid
graph TB
    subgraph "Main Entry Point"
        MAIN["main()<br/>src/main.cpp"]
    end
    
    subgraph "Configuration Processing"
        EXEC_PARAMS["Execution_Parameter_Set"]
        CONFIG_READ["read_configuration_parameters()"]
        WORKLOAD_READ["read_workload_definitions()"]
    end
    
    subgraph "Simulation Components"
        SSD_DEV["SSD_Device"]
        HOST_SYS["Host_System"]
        SIMULATOR["Simulator"]
    end
    
    subgraph "Output Generation"
        COLLECT["collect_results()"]
        XML_OUT["XML Output Files"]
    end
    
    MAIN --> CONFIG_READ
    MAIN --> WORKLOAD_READ
    CONFIG_READ --> EXEC_PARAMS
    WORKLOAD_READ --> EXEC_PARAMS
    
    EXEC_PARAMS --> SSD_DEV
    EXEC_PARAMS --> HOST_SYS
    
    SSD_DEV --> SIMULATOR
    HOST_SYS --> SIMULATOR
    SIMULATOR --> COLLECT
    COLLECT --> XML_OUT
```

**MQSim Core Components and Execution Flow**

Sources: [src/main.cpp:260-312](), [src/main.cpp:38-86](), [src/main.cpp:88-229](), [src/main.cpp:231-251]()

## Build Process Overview

MQSim supports compilation on both Linux and Windows platforms:

| Platform | Build Method | Command |
|----------|--------------|---------|
| Linux | Makefile | `make` |
| Windows | Visual Studio | Open `MQSim.sln`, set to Release, compile |

The build process creates an executable that accepts command-line arguments for configuration and workload files.

Sources: [README.md:27-46]()

## Command Line Interface

MQSim uses a simple command-line interface with two required arguments:

```bash
./MQSim -i <SSD_Configuration_File> -w <Workload_Definition_File>
```

The command line argument parsing is handled by the `command_line_args()` function, which processes:
- `-i` flag: Path to SSD configuration file
- `-w` flag: Path to workload definition file

Sources: [src/main.cpp:16-36](), [README.md:32-46]()

## Configuration Files

MQSim requires two types of configuration files:

### SSD Configuration File
Defines device parameters including:
- Host interface type (NVMe/SATA)
- Flash memory characteristics  
- Cache configuration
- Garbage collection settings
- Address mapping policies

### Workload Definition File  
Defines I/O scenarios including:
- Synthetic workload generation parameters
- Trace-based workload file paths
- I/O flow characteristics
- Resource allocation settings

If either configuration file does not exist, MQSim automatically generates default configuration files with sample parameters.

Sources: [README.md:48-184](), [src/main.cpp:38-86](), [src/main.cpp:88-229]()

## Simulation Execution Flow

Each simulation scenario follows this execution pattern:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant ConfigReader as "Configuration Reader"
    participant SSDDevice as "SSD_Device"
    participant HostSystem as "Host_System" 
    participant Sim as "Simulator"
    participant Results as "Results Collector"
    
    Main->>ConfigReader: "Load configuration files"
    ConfigReader-->>Main: "Execution_Parameter_Set"
    
    Main->>SSDDevice: "Create device instance"
    Main->>HostSystem: "Create host instance"
    Main->>HostSystem: "Attach SSD device"
    
    Main->>Sim: "Start_simulation()"
    Sim->>HostSystem: "Execute I/O flows"
    HostSystem->>SSDDevice: "Submit I/O requests"
    SSDDevice-->>HostSystem: "Complete requests"
    
    Main->>Results: "collect_results()"
    Results->>Results: "Generate XML output"
```

**Simulation Execution Sequence**

Sources: [src/main.cpp:276-306]()

## Output Results

MQSim generates detailed simulation results in XML format, including:
- Host-side I/O flow statistics (IOPS, bandwidth, response times)
- SSD device internal metrics (transaction scheduling, flash operations)
- Performance analysis data for research studies

The output files are named using the pattern: `{workload_file}_scenario_{N}.xml`

Sources: [src/main.cpp:231-251](), [README.md:186-221]()

## Next Steps

- For detailed build instructions for your platform, see [Building and Installation](#2.1)
- For a complete walkthrough of executing your first simulation, see [Running Your First Simulation](#2.2)  
- For configuration file details, see [Configuration](#3)
- For understanding workload definitions, see [Workload Configuration](#3.1)

---

# Page: Building and Installation

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MQSim.vcxproj](MQSim.vcxproj)
- [MQSim.vcxproj.filters](MQSim.vcxproj.filters)
- [MQSim.vcxproj.user](MQSim.vcxproj.user)
- [Makefile](Makefile)
- [README.md](README.md)

</details>



This document provides comprehensive instructions for building and installing MQSim on both Linux and Windows platforms. It covers the compilation process, build system configuration, and command-line execution requirements.

For information about configuring simulation parameters after installation, see [Configuration](#3). For running your first simulation after building, see [Running Your First Simulation](#2.2).

## Prerequisites

MQSim requires a C++11 compatible compiler and standard build tools. The codebase is designed to compile on both Unix-like systems and Windows environments.

### Linux Requirements
- GCC with C++11 support (g++)
- GNU Make
- Standard C++ development libraries

### Windows Requirements  
- Microsoft Visual Studio 2017 or later
- Windows SDK 10.0 (specified in project configuration)

Sources: [README.md:27-46](), [MQSim.vcxproj:178]()

## Linux Build Process

### Build System Architecture

```mermaid
graph TB
    Makefile["Makefile"]
    SrcDir["src/ Directory"]
    BuildDir["build/ Directory"]
    
    subgraph "Source Modules"
        ModExec["exec/"]
        ModHost["host/"]
        ModNvm["nvm_chip/"]
        ModFlash["nvm_chip/flash_memory/"]
        ModSim["sim/"]
        ModSsd["ssd/"]
        ModUtils["utils/"]
        MainCpp["main.cpp"]
    end
    
    subgraph "Build Objects"
        ObjExec["build/exec/*.o"]
        ObjHost["build/host/*.o"]
        ObjNvm["build/nvm_chip/*.o"]
        ObjFlash["build/nvm_chip/flash_memory/*.o"]
        ObjSim["build/sim/*.o"]
        ObjSsd["build/ssd/*.o"]
        ObjUtils["build/utils/*.o"]
        MainObj["build/main.o"]
    end
    
    Executable["MQSim"]
    
    Makefile --> SrcDir
    SrcDir --> ModExec
    SrcDir --> ModHost
    SrcDir --> ModNvm
    SrcDir --> ModFlash
    SrcDir --> ModSim
    SrcDir --> ModSsd
    SrcDir --> ModUtils
    SrcDir --> MainCpp
    
    ModExec --> ObjExec
    ModHost --> ObjHost
    ModNvm --> ObjNvm
    ModFlash --> ObjFlash
    ModSim --> ObjSim
    ModSsd --> ObjSsd
    ModUtils --> ObjUtils
    MainCpp --> MainObj
    
    ObjExec --> Executable
    ObjHost --> Executable
    ObjNvm --> Executable
    ObjFlash --> Executable
    ObjSim --> Executable
    ObjSsd --> Executable
    ObjUtils --> Executable
    MainObj --> Executable
```

### Compilation Commands

The Linux build process uses a standard Makefile with the following targets:

```bash
# Build the complete project
make

# Create build directories if they don't exist
make checkdirs

# Clean build artifacts
make clean
```

The Makefile uses these compilation settings:
- **Compiler**: `g++` with C++11 standard
- **Optimization**: `-O3` for release optimization
- **Debug Info**: `-g` flag enabled
- **Include Paths**: All source module directories

Sources: [Makefile:1-37](), [README.md:28-33]()

### Build Directory Structure

The build system creates the following directory structure:

| Source Directory | Build Directory | Purpose |
|------------------|-----------------|---------|
| `src/exec/` | `build/exec/` | Execution parameter and system setup |
| `src/host/` | `build/host/` | Host system and I/O flow simulation |
| `src/nvm_chip/` | `build/nvm_chip/` | NVM chip abstraction |
| `src/nvm_chip/flash_memory/` | `build/nvm_chip/flash_memory/` | Flash memory implementation |
| `src/sim/` | `build/sim/` | Simulation engine core |
| `src/ssd/` | `build/ssd/` | SSD device implementation |
| `src/utils/` | `build/utils/` | Utility functions and XML processing |

Sources: [Makefile:5-11]()

## Windows Build Process

### Visual Studio Project Structure

```mermaid
graph TB
    Solution["MQSim.sln"]
    Project["MQSim.vcxproj"]
    Filters["MQSim.vcxproj.filters"]
    UserSettings["MQSim.vcxproj.user"]
    
    subgraph "Build Configurations"
        DebugWin32["Debug|Win32"]
        ReleaseWin32["Release|Win32"]
        DebugX64["Debug|x64"]
        ReleaseX64["Release|x64"]
    end
    
    subgraph "Compiler Settings"
        Toolset["PlatformToolset: v142"]
        CharSet["CharacterSet: Unicode"]
        WinSDK["WindowsTargetPlatformVersion: 10.0"]
    end
    
    subgraph "Source Organization"
        FilterExec["exec filter"]
        FilterHost["host filter"]
        FilterNvm["nvm_chip filter"]
        FilterSim["sim filter"]
        FilterSsd["ssd filter"]
        FilterUtils["utils filter"]
        FilterRapidXml["utils\\rapidxml filter"]
    end
    
    Executable["MQSim.exe"]
    
    Solution --> Project
    Project --> Filters
    Project --> UserSettings
    
    Project --> DebugWin32
    Project --> ReleaseWin32
    Project --> DebugX64
    Project --> ReleaseX64
    
    Project --> Toolset
    Project --> CharSet
    Project --> WinSDK
    
    Filters --> FilterExec
    Filters --> FilterHost
    Filters --> FilterNvm
    Filters --> FilterSim
    Filters --> FilterSsd
    Filters --> FilterUtils
    Filters --> FilterRapidXml
    
    ReleaseX64 --> Executable
```

### Compilation Steps

1. **Open Project**: Load `MQSim.sln` in Visual Studio 2017 or later
2. **Set Configuration**: Change from Debug to Release configuration
3. **Select Platform**: Choose x64 platform for optimal performance
4. **Build Solution**: Use Build → Build Solution or Ctrl+Shift+B

The Release configuration uses these optimizations:
- **Whole Program Optimization**: Enabled for maximum performance
- **Function Level Linking**: Enabled for smaller executable size
- **Intrinsic Functions**: Enabled for better performance

Sources: [README.md:36-40](), [MQSim.vcxproj:188-206](), [MQSim.vcxproj:285-302]()

### Project File Organization

The Visual Studio project organizes source files into logical filters matching the directory structure:

| Filter | Purpose | Key Files |
|--------|---------|-----------|
| `exec` | System execution and parameter management | `Device_Parameter_Set.cpp`, `Host_System.cpp` |
| `host` | Host interface and I/O simulation | `IO_Flow_*.cpp`, `PCIe_*.cpp`, `SATA_HBA.cpp` |
| `nvm_chip` | Flash memory chip simulation | `Flash_Chip.cpp`, `Die.cpp`, `Block.cpp` |
| `sim` | Discrete event simulation engine | `Engine.cpp`, `EventTree.cpp` |
| `ssd` | SSD device components | `FTL.cpp`, `Host_Interface_*.cpp`, `TSU_*.cpp` |
| `utils` | Utilities and XML processing | `XMLWriter.cpp`, `rapidxml/*.hpp` |

Sources: [MQSim.vcxproj.filters:3-30](), [MQSim.vcxproj:21-83]()

## Command Line Execution

### Execution Flow and Arguments

```mermaid
graph LR
    Start["Program Start"]
    MainCpp["main.cpp"]
    ArgParse["Argument Parsing"]
    
    subgraph "Required Arguments"
        SsdConfig["-i ssdconfig.xml"]
        WorkloadConfig["-w workload.xml"]
    end
    
    subgraph "Configuration Loading"
        DeviceParams["Device_Parameter_Set"]
        ExecParams["Execution_Parameter_Set"]
        FlashParams["Flash_Parameter_Set"]
        IOFlowParams["IO_Flow_Parameter_Set"]
    end
    
    subgraph "System Initialization"
        HostSystem["Host_System"]
        SsdDevice["SSD_Device"]
        SimEngine["MQSimEngine"]
    end
    
    Output["XML Results"]
    
    Start --> MainCpp
    MainCpp --> ArgParse
    ArgParse --> SsdConfig
    ArgParse --> WorkloadConfig
    
    SsdConfig --> DeviceParams
    SsdConfig --> ExecParams
    SsdConfig --> FlashParams
    WorkloadConfig --> IOFlowParams
    
    DeviceParams --> SsdDevice
    ExecParams --> HostSystem
    FlashParams --> SsdDevice
    IOFlowParams --> HostSystem
    
    HostSystem --> SimEngine
    SsdDevice --> SimEngine
    SimEngine --> Output
```

### Basic Execution Commands

**Linux**:
```bash
./MQSim -i ssdconfig.xml -w workload.xml
```

**Windows**:
```cmd
MQSim.exe -i ssdconfig.xml -w workload.xml
```

### Command Line Arguments

| Argument | Purpose | Required | Example |
|----------|---------|----------|---------|
| `-i` | SSD device configuration file path | Yes | `ssdconfig.xml` |
| `-w` | Workload definition file path | Yes | `workload.xml` |

The simulator expects both configuration files to exist. If they don't exist, MQSim will create sample configuration files with default parameters.

Sources: [README.md:32-46](), [MQSim.vcxproj.user:4-10]()

## Build Verification

### Successful Build Indicators

**Linux**:
- Executable `MQSim` created in project root
- No compilation errors or warnings
- Build directory structure created under `build/`

**Windows**:
- Executable `MQSim.exe` created in solution directory
- Successful compilation message in Visual Studio output
- No unresolved external symbol errors

### Test Execution

To verify the build works correctly, run with sample configuration files:

```bash
# This should create sample XML files if they don't exist
./MQSim -i test_ssd.xml -w test_workload.xml
```

Sources: [README.md:50-51]()

## Troubleshooting

### Common Linux Build Issues

**Missing C++11 Support**:
- Ensure GCC version supports C++11 (GCC 4.7+ recommended)
- Verify compiler flags include `-std=c++11`

**Permission Issues**:
- Ensure write permissions for build directory creation
- Run `make clean` before rebuilding if build directory is corrupted

### Common Windows Build Issues

**Platform Toolset Not Found**:
- Install Visual Studio 2017 or later with C++ development tools
- Verify Windows 10 SDK is installed

**Character Encoding Issues**:
- Ensure project uses Unicode character set as configured
- Check for proper handling of `_CRT_SECURE_NO_WARNINGS` preprocessor definition

Sources: [MQSim.vcxproj:245](), [MQSim.vcxproj:259](), [MQSim.vcxproj:293]()

---

# Page: Running Your First Simulation

# Running Your First Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main.cpp](src/main.cpp)
- [ssdconfig.xml](ssdconfig.xml)
- [workload.xml](workload.xml)

</details>



This page provides a step-by-step guide to execute your first MQSim simulation using the provided example configuration files. It covers the basic command line usage, configuration file requirements, and what to expect during simulation execution.

For information about building and installing MQSim, see [Building and Installation](#2.1). For detailed configuration options, see [Configuration](#3).

## Prerequisites

Before running a simulation, ensure that:
- MQSim has been successfully compiled (see [Building and Installation](#2.1))
- You have access to SSD configuration and workload definition files
- You understand the basic simulation parameters

## Basic Command Line Usage

MQSim requires two configuration files to run a simulation:

| Parameter | Description | File Type |
|-----------|-------------|-----------|
| `-i` | SSD configuration file path | XML file defining device parameters |
| `-w` | Workload definition file path | XML file defining I/O scenarios |

### Linux Execution
```bash
./MQSim -i ssdconfig.xml -w workload.xml
```

### Windows Execution
```cmd
MQSim.exe -i ssdconfig.xml -w workload.xml
```

Sources: [README.md:27-46](), [src/main.cpp:16-36]()

## Simulation Execution Flow

The following diagram shows how MQSim processes command line arguments and executes simulations:

**MQSim Execution Flow**
```mermaid
flowchart TD
    START["main()"] --> ARGS["command_line_args()"]
    ARGS --> CHECK_ARGS{"argc == 5?"}
    CHECK_ARGS -->|No| HELP["print_help()"]
    CHECK_ARGS -->|Yes| READ_CONFIG["read_configuration_parameters()"]
    
    READ_CONFIG --> CHECK_SSD_FILE{"SSD config file exists?"}
    CHECK_SSD_FILE -->|No| CREATE_DEFAULT["Create default ssdconfig.xml"]
    CHECK_SSD_FILE -->|Yes| PARSE_SSD["Parse SSD configuration"]
    CREATE_DEFAULT --> PARSE_SSD
    
    PARSE_SSD --> READ_WORKLOAD["read_workload_definitions()"]
    READ_WORKLOAD --> CHECK_WL_FILE{"Workload file exists?"}
    CHECK_WL_FILE -->|No| CREATE_WL_DEFAULT["Create default workload.xml"]
    CHECK_WL_FILE -->|Yes| PARSE_WL["Parse workload scenarios"]
    CREATE_WL_DEFAULT --> PARSE_WL
    
    PARSE_WL --> SCENARIO_LOOP["For each IO_Scenario"]
    SCENARIO_LOOP --> RESET["Simulator->Reset()"]
    RESET --> CREATE_SSD["SSD_Device ssd()"]
    CREATE_SSD --> CREATE_HOST["Host_System host()"]
    CREATE_HOST --> ATTACH["host.Attach_ssd_device()"]
    ATTACH --> START_SIM["Simulator->Start_simulation()"]
    START_SIM --> COLLECT["collect_results()"]
    COLLECT --> NEXT_SCENARIO{"More scenarios?"}
    NEXT_SCENARIO -->|Yes| SCENARIO_LOOP
    NEXT_SCENARIO -->|No| END["Simulation complete"]
    
    HELP --> EXIT["return 1"]
```

Sources: [src/main.cpp:260-313]()

## Configuration File Processing

MQSim uses two main configuration files that define the simulation parameters:

**Configuration File Processing Flow**
```mermaid
flowchart TD
    subgraph "SSD Configuration"
        SSD_FILE["ssdconfig.xml"] --> SSD_EXISTS{"File exists?"}
        SSD_EXISTS -->|No| SSD_DEFAULT["Use default Execution_Parameter_Set"]
        SSD_EXISTS -->|Yes| SSD_PARSE["XML_deserialize()"]
        SSD_DEFAULT --> SSD_WRITE["Write default to file"]
        SSD_PARSE --> EXEC_PARAMS["Execution_Parameter_Set"]
        SSD_WRITE --> EXEC_PARAMS
    end
    
    subgraph "Workload Configuration"
        WL_FILE["workload.xml"] --> WL_EXISTS{"File exists?"}
        WL_EXISTS -->|No| WL_DEFAULT["Create default IO flows"]
        WL_EXISTS -->|Yes| WL_PARSE["Parse MQSim_IO_Scenarios"]
        WL_DEFAULT --> IO_SCENARIOS["vector<IO_Flow_Parameter_Set*>"]
        WL_PARSE --> PARSE_FLOWS["Parse IO_Flow_Parameter_Set_Synthetic/Trace_Based"]
        PARSE_FLOWS --> IO_SCENARIOS
    end
    
    EXEC_PARAMS --> SSD_DEVICE["SSD_Device"]
    IO_SCENARIOS --> HOST_SYSTEM["Host_System"]
    SSD_DEVICE --> SIMULATION["Simulation Execution"]
    HOST_SYSTEM --> SIMULATION
```

Sources: [src/main.cpp:38-86](), [src/main.cpp:88-229]()

## Example Configuration Files

MQSim provides default configuration files that demonstrate typical simulation setups.

### SSD Configuration (ssdconfig.xml)

The SSD configuration file defines device characteristics:

| Parameter Category | Key Parameters | Example Values |
|-------------------|----------------|----------------|
| Host Interface | `HostInterface_Type`, `IO_Queue_Depth` | `NVME`, `65535` |
| Data Cache | `Data_Cache_Capacity`, `Caching_Mechanism` | `268435456`, `ADVANCED` |
| Flash Memory | `Flash_Channel_Count`, `Chip_No_Per_Channel` | `8`, `4` |
| Address Mapping | `Address_Mapping`, `CMT_Capacity` | `PAGE_LEVEL`, `2097152` |

Sources: [ssdconfig.xml:1-70]()

### Workload Configuration (workload.xml)

The workload file defines I/O scenarios with multiple flows:

| Flow Type | Key Parameters | Purpose |
|-----------|----------------|---------|
| `IO_Flow_Parameter_Set_Synthetic` | `Read_Percentage`, `Address_Distribution` | Generate synthetic I/O patterns |
| `IO_Flow_Parameter_Set_Trace_Based` | `File_Path`, `Time_Unit` | Replay recorded traces |

The example workload.xml includes three scenarios:
1. Two write-intensive synthetic flows
2. Two read-intensive synthetic flows  
3. One trace-based flow using `traces/tpcc-small.trace`

Sources: [workload.xml:1-119]()

## Running Your First Simulation

Follow these steps to execute your first simulation:

1. **Verify MQSim executable exists**
   ```bash
   ls -la MQSim  # Linux
   dir MQSim.exe  # Windows
   ```

2. **Run with default configurations**
   ```bash
   ./MQSim -i ssdconfig.xml -w workload.xml
   ```

3. **Monitor simulation progress**
   MQSim will display:
   - Simulation start time
   - Scenario execution status (`Executing scenario X out of Y`)
   - Simulation completion time
   - Total execution duration

4. **Check output files**
   For each scenario, MQSim generates:
   - `workload_scenario_1.xml`
   - `workload_scenario_2.xml`  
   - `workload_scenario_3.xml` (if using default workload.xml)

Sources: [src/main.cpp:275-307]()

## Understanding Simulation Output

During execution, MQSim provides real-time feedback:

**Console Output Flow**
```mermaid
flowchart TD
    START_MSG["MQSim started at <timestamp>"] --> SCENARIO_MSG["Executing scenario X out of Y"]
    SCENARIO_MSG --> SIM_RESET["Simulator->Reset()"]
    SIM_RESET --> SIM_START["Simulator->Start_simulation()"]
    SIM_START --> SIM_END["MQSim finished at <timestamp>"]
    SIM_END --> DURATION["Total simulation time: HH:MM:SS"]
    DURATION --> WRITE_RESULTS["Writing results to output file"]
    WRITE_RESULTS --> FLOW_STATS["Display per-flow statistics"]
    FLOW_STATS --> NEXT_SCENARIO{"More scenarios?"}
    NEXT_SCENARIO -->|Yes| SCENARIO_MSG
    NEXT_SCENARIO -->|No| COMPLETE["Simulation complete"]
```

### Per-Flow Statistics

For each I/O flow, MQSim reports:
- Total requests generated and serviced
- Device response time (microseconds)
- End-to-end request delay (microseconds)

Example output:
```
Flow 0 - total requests generated: 25000 total requests serviced: 25000
                   - device response time: 156.2 (us) end-to-end request delay: 156.2 (us)
```

Sources: [src/main.cpp:244-251](), [src/main.cpp:277-303]()

## Next Steps

After successfully running your first simulation:

1. **Analyze Results**: Use the generated XML output files to analyze performance metrics
2. **Modify Configurations**: Experiment with different SSD and workload parameters
3. **Create Custom Workloads**: Define your own I/O patterns and trace files

For detailed configuration options, see [Workload Configuration](#3.1) and [Device Configuration](#3.2).

Sources: [README.md:120-184](), [README.md:186-221]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exec/Device_Parameter_Set.cpp](src/exec/Device_Parameter_Set.cpp)
- [src/exec/Device_Parameter_Set.h](src/exec/Device_Parameter_Set.h)
- [src/exec/IO_Flow_Parameter_Set.cpp](src/exec/IO_Flow_Parameter_Set.cpp)
- [src/exec/IO_Flow_Parameter_Set.h](src/exec/IO_Flow_Parameter_Set.h)
- [src/utils/DistributionTypes.h](src/utils/DistributionTypes.h)
- [ssdconfig.xml](ssdconfig.xml)
- [workload.xml](workload.xml)

</details>



This document explains the configuration system in MQSim, which allows users to specify workload characteristics and SSD device parameters through XML-based configuration files. The configuration system controls all aspects of simulation setup including I/O flow generation, device behavior, and flash memory properties.

For information about specific workload definition, see [Workload Configuration](#3.1). For device-specific parameters, see [Device Configuration](#3.2).

## Configuration Architecture Overview

MQSim uses a two-file XML configuration approach that separates workload definitions from device specifications:

```mermaid
graph TB
    subgraph "Configuration Files"
        WL["workload.xml<br/>I/O Scenarios & Flows"]
        SSD["ssdconfig.xml<br/>Device & Host Parameters"]
    end
    
    subgraph "Parameter Set Classes"
        IOFLOW["IO_Flow_Parameter_Set"]
        IOSYN["IO_Flow_Parameter_Set_Synthetic"]
        IOTRACE["IO_Flow_Parameter_Set_Trace_Based"]
        DEV["Device_Parameter_Set"]
        FLASH["Flash_Parameter_Set"]
        HOST["Host_Parameter_Set"]
    end
    
    subgraph "Simulation Components"
        SIM["Simulation Engine"]
        HSYS["Host_System"]
        SSDDEV["SSD Device"]
        FLOWS["IO Flows"]
    end
    
    WL --> IOFLOW
    WL --> IOSYN
    WL --> IOTRACE
    
    SSD --> DEV
    SSD --> FLASH
    SSD --> HOST
    
    IOFLOW --> FLOWS
    IOSYN --> FLOWS
    IOTRACE --> FLOWS
    
    DEV --> SSDDEV
    FLASH --> SSDDEV
    HOST --> HSYS
    
    FLOWS --> SIM
    HSYS --> SIM
    SSDDEV --> SIM
```

**Sources:** [workload.xml:1-119](), [ssdconfig.xml:1-70](), [src/exec/IO_Flow_Parameter_Set.h:14-70](), [src/exec/Device_Parameter_Set.h:16-62]()

## Configuration File Structure

### XML Schema Overview

```mermaid
graph LR
    subgraph "workload.xml"
        MQSIM["MQSim_IO_Scenarios"]
        SCENARIO["IO_Scenario"]
        SYNTHETIC["IO_Flow_Parameter_Set_Synthetic"]
        TRACE["IO_Flow_Parameter_Set_Trace_Based"]
    end
    
    subgraph "ssdconfig.xml"
        EXEC["Execution_Parameter_Set"]
        HOST_P["Host_Parameter_Set"]
        DEVICE_P["Device_Parameter_Set"]
        FLASH_P["Flash_Parameter_Set"]
    end
    
    MQSIM --> SCENARIO
    SCENARIO --> SYNTHETIC
    SCENARIO --> TRACE
    
    EXEC --> HOST_P
    EXEC --> DEVICE_P
    DEVICE_P --> FLASH_P
```

**Sources:** [workload.xml:2-119](), [ssdconfig.xml:2-70]()

### Key Configuration Elements

| Configuration File | Root Element | Purpose |
|-------------------|--------------|---------|
| `workload.xml` | `MQSim_IO_Scenarios` | Defines I/O workload patterns and flows |
| `ssdconfig.xml` | `Execution_Parameter_Set` | Specifies SSD device and host parameters |

**Sources:** [workload.xml:2](), [ssdconfig.xml:2]()

## Parameter Set Classes

### Class Hierarchy

```mermaid
graph TB
    BASE["Parameter_Set_Base"]
    IOFLOW["IO_Flow_Parameter_Set"]
    SYNTHETIC["IO_Flow_Parameter_Set_Synthetic"]
    TRACE["IO_Flow_Parameter_Set_Trace_Based"]
    DEVICE["Device_Parameter_Set"]
    
    BASE --> IOFLOW
    BASE --> DEVICE
    IOFLOW --> SYNTHETIC
    IOFLOW --> TRACE
    
    IOFLOW -.->|"XML_serialize<br/>XML_deserialize"| METHODS1["Serialization Methods"]
    SYNTHETIC -.->|"XML_serialize<br/>XML_deserialize"| METHODS2["Serialization Methods"]
    TRACE -.->|"XML_serialize<br/>XML_deserialize"| METHODS3["Serialization Methods"]
    DEVICE -.->|"XML_serialize<br/>XML_deserialize"| METHODS4["Serialization Methods"]
```

**Sources:** [src/exec/IO_Flow_Parameter_Set.h:14-70](), [src/exec/Device_Parameter_Set.h:16-62]()

### Core Parameter Categories

| Parameter Class | Configuration Scope | Key Attributes |
|----------------|---------------------|----------------|
| `IO_Flow_Parameter_Set` | Base I/O flow properties | `Priority_Class`, `Device_Level_Data_Caching_Mode`, Resource IDs |
| `IO_Flow_Parameter_Set_Synthetic` | Synthetic workload generation | `Read_Percentage`, `Address_Distribution`, `Request_Size_Distribution` |
| `IO_Flow_Parameter_Set_Trace_Based` | Trace replay | `File_Path`, `Percentage_To_Be_Executed`, `Time_Unit` |
| `Device_Parameter_Set` | SSD device behavior | `HostInterface_Type`, `Caching_Mechanism`, `Address_Mapping` |

**Sources:** [src/exec/IO_Flow_Parameter_Set.h:17-68](), [src/exec/Device_Parameter_Set.h:19-57]()

## Workload Configuration Parameters

### I/O Flow Base Parameters

The `IO_Flow_Parameter_Set` class defines common parameters for all I/O flows:

| Parameter | Type | Purpose | Example Values |
|-----------|------|---------|----------------|
| `Priority_Class` | `IO_Flow_Priority_Class::Priority` | Request priority for NVMe interface | `URGENT`, `HIGH`, `MEDIUM`, `LOW` |
| `Device_Level_Data_Caching_Mode` | `SSD_Components::Caching_Mode` | Cache behavior for this flow | `WRITE_CACHE`, `READ_CACHE`, `WRITE_READ_CACHE` |
| `Channel_IDs` | `flash_channel_ID_type*` | Allocated flash channels | `0,1,2,3,4,5,6,7` |
| `Initial_Occupancy_Percentage` | `unsigned int` | Pre-fill percentage for preconditioning | `75` |

**Sources:** [src/exec/IO_Flow_Parameter_Set.h:17-25](), [src/exec/IO_Flow_Parameter_Set.cpp:93-219]()

### Synthetic Workload Parameters

The `IO_Flow_Parameter_Set_Synthetic` class extends base parameters with synthetic generation controls:

| Parameter | Type | Purpose | Valid Values |
|-----------|------|---------|--------------|
| `Synthetic_Generator_Type` | `Utils::Request_Generator_Type` | Generation strategy | `BANDWIDTH`, `QUEUE_DEPTH` |
| `Read_Percentage` | `char` | Read/write ratio | `0-100` |
| `Address_Distribution` | `Utils::Address_Distribution_Type` | Address pattern | `STREAMING`, `RANDOM_UNIFORM`, `RANDOM_HOTCOLD` |
| `Request_Size_Distribution` | `Utils::Request_Size_Distribution_Type` | Request size pattern | `FIXED`, `NORMAL` |
| `Average_Request_Size` | `unsigned int` | Mean request size in sectors | `8`, `16`, `32` |

**Sources:** [src/exec/IO_Flow_Parameter_Set.h:32-55](), [src/exec/IO_Flow_Parameter_Set.cpp:323-402]()

### Trace-Based Workload Parameters

The `IO_Flow_Parameter_Set_Trace_Based` class handles trace file replay:

| Parameter | Type | Purpose | Example |
|-----------|------|---------|---------|
| `File_Path` | `std::string` | Path to trace file | `traces/tpcc-small.trace` |
| `Percentage_To_Be_Executed` | `int` | Portion of trace to replay | `100` |
| `Relay_Count` | `int` | Number of trace repetitions | `1` |
| `Time_Unit` | `Trace_Time_Unit` | Trace timestamp unit | `NANOSECOND`, `MICROSECOND`, `PICOSECOND` |

**Sources:** [src/exec/IO_Flow_Parameter_Set.h:57-68](), [src/exec/IO_Flow_Parameter_Set.cpp:440-472]()

## Device Configuration Parameters

### Host Interface Configuration

Host-level parameters control the interface between host and SSD:

| Parameter | Type | Purpose | Default Value |
|-----------|------|---------|---------------|
| `PCIe_Lane_Bandwidth` | `double` | PCIe lane speed in GB/s | `1.0` |
| `PCIe_Lane_Count` | `int` | Number of PCIe lanes | `4` |
| `SATA_Processing_Delay` | `sim_time_type` | SATA command processing delay | `400000` ns |

**Sources:** [ssdconfig.xml:3-9]()

### SSD Device Configuration

Core device parameters from `Device_Parameter_Set`:

```mermaid
graph LR
    subgraph "Interface Parameters"
        HI["HostInterface_Type<br/>NVME/SATA"]
        QD["IO_Queue_Depth<br/>65535"]
        QF["Queue_Fetch_Size<br/>512"]
    end
    
    subgraph "Cache Parameters"
        CM["Caching_Mechanism<br/>ADVANCED/SIMPLE"]
        CSM["Data_Cache_Sharing_Mode<br/>SHARED/EQUAL_PARTITIONING"]
        CC["Data_Cache_Capacity<br/>268435456 bytes"]
    end
    
    subgraph "Mapping Parameters"
        AM["Address_Mapping<br/>PAGE_LEVEL/HYBRID"]
        CMT["CMT_Capacity<br/>2097152 bytes"]
        CMTS["CMT_Sharing_Mode<br/>SHARED"]
    end
    
    subgraph "GC Parameters"
        OP["Overprovisioning_Ratio<br/>0.07"]
        GCT["GC_Exec_Threshold<br/>0.05"]
        GCBS["GC_Block_Selection_Policy<br/>RGA"]
    end
```

**Sources:** [src/exec/Device_Parameter_Set.h:19-57](), [ssdconfig.xml:10-44]()

### Flash Memory Configuration

Flash-specific parameters control physical memory behavior:

| Parameter | Type | Purpose | Example Value |
|-----------|------|---------|---------------|
| `Flash_Channel_Count` | `unsigned int` | Number of flash channels | `8` |
| `Chip_No_Per_Channel` | `unsigned int` | Chips per channel | `4` |
| `Channel_Transfer_Rate` | `unsigned int` | Data rate in MT/s | `333` |
| `Flash_Technology` | Flash technology type | Memory cell type | `MLC`, `SLC`, `TLC` |
| `Page_Capacity` | `unsigned int` | Page size in bytes | `8192` |
| `Block_No_Per_Plane` | `unsigned int` | Blocks per plane | `2048` |

**Sources:** [ssdconfig.xml:44-68](), [src/exec/Device_Parameter_Set.cpp:608-632]()

## Configuration Loading Process

### XML Deserialization Flow

```mermaid
sequenceDiagram
    participant Main as "main.cpp"
    participant XML as "XML Parser"
    participant ParamSet as "Parameter_Set Classes"
    participant Components as "Simulation Components"
    
    Main->>XML: Load workload.xml
    XML->>ParamSet: IO_Flow_Parameter_Set::XML_deserialize()
    ParamSet->>ParamSet: Parse flow parameters
    
    Main->>XML: Load ssdconfig.xml  
    XML->>ParamSet: Device_Parameter_Set::XML_deserialize()
    ParamSet->>ParamSet: Parse device parameters
    
    Main->>Components: Initialize with parsed parameters
    Components->>Components: Configure simulation
```

**Sources:** [src/exec/IO_Flow_Parameter_Set.cpp:93-472](), [src/exec/Device_Parameter_Set.cpp:377-639]()

### Parameter Validation

Key validation steps during configuration loading:

| Parameter Category | Validation Logic | Error Handling |
|-------------------|------------------|----------------|
| Host Interface Type | Must be `NVME` or `SATA` | `PRINT_ERROR` with descriptive message |
| Address Distribution | Must be valid enum value | `PRINT_ERROR` for unknown types |
| Overprovisioning Ratio | Must be ≥ 0.05 | `PRINT_MESSAGE` warning for small values |
| Resource IDs | Must parse as valid integer lists | Exception handling with error reporting |

**Sources:** [src/exec/Device_Parameter_Set.cpp:395-404](), [src/exec/Device_Parameter_Set.cpp:552-556](), [src/exec/IO_Flow_Parameter_Set.cpp:127-147]()

---

# Page: Workload Configuration

# Workload Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exec/IO_Flow_Parameter_Set.cpp](src/exec/IO_Flow_Parameter_Set.cpp)
- [src/exec/IO_Flow_Parameter_Set.h](src/exec/IO_Flow_Parameter_Set.h)
- [src/utils/DistributionTypes.h](src/utils/DistributionTypes.h)
- [ssdconfig.xml](ssdconfig.xml)
- [workload.xml](workload.xml)

</details>



This page covers the configuration of I/O workloads and scenarios in MQSim. Workload configuration defines how I/O requests are generated and submitted to the simulated SSD device, including synthetic workload generation and trace file replay. For SSD device-specific parameters such as flash memory configuration and caching policies, see [Device Configuration](#3.2).

## Overview

MQSim workloads are configured through XML files that define one or more I/O scenarios. Each scenario contains multiple I/O flows that can be either synthetically generated or replayed from trace files. The workload configuration system maps to C++ classes that parse and manage these parameters during simulation execution.

```mermaid
graph TB
    XML["workload.xml"]
    MQSim["MQSim_IO_Scenarios"]
    Scenario["IO_Scenario"]
    SynthFlow["IO_Flow_Parameter_Set_Synthetic"]
    TraceFlow["IO_Flow_Parameter_Set_Trace_Based"]
    
    XML --> MQSim
    MQSim --> Scenario
    Scenario --> SynthFlow
    Scenario --> TraceFlow
    
    SynthClass["IO_Flow_Parameter_Set_Synthetic class"]
    TraceClass["IO_Flow_Parameter_Set_Trace_Based class"]
    BaseClass["IO_Flow_Parameter_Set base class"]
    
    SynthFlow -.-> SynthClass
    TraceFlow -.-> TraceClass
    SynthClass --> BaseClass
    TraceClass --> BaseClass
```

**Sources:** [workload.xml:1-119](), [src/exec/IO_Flow_Parameter_Set.h:14-29,31-55,57-68]()

## I/O Flow Types

MQSim supports two primary flow types defined by the `Flow_Type` enumeration: synthetic workload generation and trace-based replay. Each flow type has distinct configuration parameters and use cases.

### Flow Type Mapping

```mermaid
graph LR
    subgraph "XML Configuration"
        SynthXML["IO_Flow_Parameter_Set_Synthetic"]
        TraceXML["IO_Flow_Parameter_Set_Trace_Based"]
    end
    
    subgraph "C++ Classes"
        FlowType["Flow_Type enum"]
        SynthClass["IO_Flow_Parameter_Set_Synthetic"]
        TraceClass["IO_Flow_Parameter_Set_Trace_Based"]
        BaseClass["IO_Flow_Parameter_Set"]
    end
    
    SynthXML --> SynthClass
    TraceXML --> TraceClass
    
    SynthClass --> BaseClass
    TraceClass --> BaseClass
    
    FlowType --> SynthClass
    FlowType --> TraceClass
```

**Sources:** [src/exec/IO_Flow_Parameter_Set.h:13,18,34,60](), [workload.xml:4-27,105-117]()

## Synthetic Flow Configuration

Synthetic flows generate I/O requests algorithmically based on specified parameters. The `IO_Flow_Parameter_Set_Synthetic` class manages these parameters including request patterns, address distributions, and timing characteristics.

### Key Synthetic Parameters

| Parameter | Purpose | Values | Example |
|-----------|---------|---------|---------|
| `Synthetic_Generator_Type` | Request generation method | `BANDWIDTH`, `QUEUE_DEPTH` | `QUEUE_DEPTH` |
| `Read_Percentage` | Ratio of read to write requests | 0-100 | `0` (write-only), `100` (read-only) |
| `Address_Distribution` | Spatial access pattern | `STREAMING`, `RANDOM_UNIFORM`, `RANDOM_HOTCOLD` | `RANDOM_UNIFORM` |
| `Request_Size_Distribution` | I/O size pattern | `FIXED`, `NORMAL` | `FIXED` |
| `Average_Request_Size` | Request size in sectors | Integer | `8` sectors |

### Synthetic Flow Parameter Mapping

```mermaid
graph TB
    subgraph "XML Elements"
        GenType["Synthetic_Generator_Type"]
        ReadPct["Read_Percentage"]
        AddrDist["Address_Distribution"]
        ReqSizeDist["Request_Size_Distribution"]
        AvgReqSize["Average_Request_Size"]
    end
    
    subgraph "C++ Enums and Types"
        ReqGenType["Request_Generator_Type"]
        AddrDistType["Address_Distribution_Type"]
        ReqSizeDistType["Request_Size_Distribution_Type"]
    end
    
    subgraph "Enum Values"
        Bandwidth["BANDWIDTH"]
        QueueDepth["QUEUE_DEPTH"]
        Streaming["STREAMING"]
        RandomUniform["RANDOM_UNIFORM"]
        RandomHotCold["RANDOM_HOTCOLD"]
        Fixed["FIXED"]
        Normal["NORMAL"]
    end
    
    GenType --> ReqGenType
    AddrDist --> AddrDistType
    ReqSizeDist --> ReqSizeDistType
    
    ReqGenType --> Bandwidth
    ReqGenType --> QueueDepth
    AddrDistType --> Streaming
    AddrDistType --> RandomUniform
    AddrDistType --> RandomHotCold
    ReqSizeDistType --> Fixed
    ReqSizeDistType --> Normal
```

**Sources:** [src/exec/IO_Flow_Parameter_Set.cpp:232-241,248-260,275-284](), [src/utils/DistributionTypes.h:6-10](), [workload.xml:13-26]()

### Working Set and Address Alignment

Synthetic flows can specify the working set percentage and address alignment requirements:

- `Working_Set_Percentage`: Defines what portion of the available storage space is accessed
- `Generated_Aligned_Addresses`: Boolean flag for address alignment
- `Address_Alignment_Unit`: Alignment boundary in sectors

**Sources:** [src/exec/IO_Flow_Parameter_Set.cpp:328-330,359-365](), [workload.xml:12,17-18]()

## Trace-Based Flow Configuration

Trace-based flows replay I/O patterns from recorded trace files. The `IO_Flow_Parameter_Set_Trace_Based` class manages trace file path, execution parameters, and timing units.

### Trace Configuration Parameters

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `File_Path` | Path to trace file | `traces/tpcc-small.trace` |
| `Percentage_To_Be_Executed` | Portion of trace to replay | `100` |
| `Relay_Count` | Number of trace repetitions | `1` |
| `Time_Unit` | Trace timestamp unit | `NANOSECOND` |

### Trace Time Unit Mapping

```mermaid
graph LR
    subgraph "XML Values"
        Pico["PICOSECOND"]
        Nano["NANOSECOND"]
        Micro["MICROSECOND"]
    end
    
    subgraph "C++ Enum"
        TimeUnit["Trace_Time_Unit enum"]
        PicoEnum["PICOSECOND"]
        NanoEnum["NANOSECOND"]
        MicroEnum["MICROSECOND"]
    end
    
    Pico --> PicoEnum
    Nano --> NanoEnum
    Micro --> MicroEnum
    
    PicoEnum --> TimeUnit
    NanoEnum --> TimeUnit
    MicroEnum --> TimeUnit
```

**Sources:** [src/exec/IO_Flow_Parameter_Set.cpp:424-435,454-466](), [workload.xml:113-116]()

## Resource Allocation and Priority

All I/O flows include resource partitioning parameters that specify which flash memory components are accessible to each flow. This enables modeling of resource contention and isolation scenarios.

### Resource Allocation Parameters

Both synthetic and trace-based flows inherit resource allocation parameters from the base `IO_Flow_Parameter_Set` class:

- `Channel_IDs`: Comma-separated list of accessible flash channels
- `Chip_IDs`: Accessible flash chips within channels  
- `Die_IDs`: Accessible dies within chips
- `Plane_IDs`: Accessible planes within dies

### Priority and Caching Configuration

```mermaid
graph TB
    subgraph "Priority Classes"
        Urgent["URGENT"]
        High["HIGH"] 
        Medium["MEDIUM"]
        Low["LOW"]
    end
    
    subgraph "Caching Modes"
        TurnedOff["TURNED_OFF"]
        ReadCache["READ_CACHE"]
        WriteCache["WRITE_CACHE"]
        WriteReadCache["WRITE_READ_CACHE"]
    end
    
    subgraph "XML Configuration"
        PriorityClass["Priority_Class"]
        CachingMode["Device_Level_Data_Caching_Mode"]
    end
    
    PriorityClass --> Urgent
    PriorityClass --> High
    PriorityClass --> Medium
    PriorityClass --> Low
    
    CachingMode --> TurnedOff
    CachingMode --> ReadCache
    CachingMode --> WriteCache
    CachingMode --> WriteReadCache
```

**Sources:** [src/exec/IO_Flow_Parameter_Set.cpp:12-28,97-110,112-126](), [workload.xml:5-6,29-30]()

### Resource ID Parsing

The system parses comma-separated resource ID lists into arrays for runtime use:

```mermaid
sequenceDiagram
    participant XML as "XML Configuration"
    participant Parser as "ID Parser"
    participant Set as "std::set<int>"
    participant Array as "ID Arrays"
    
    XML->>Parser: "0,1,2,3,4,5,6,7"
    Parser->>Set: Parse and deduplicate
    Set->>Array: Convert to Channel_IDs[]
    Array->>Parser: Return ID count
```

**Sources:** [src/exec/IO_Flow_Parameter_Set.cpp:127-147,148-168,169-189,190-210]()

## Initial Occupancy and Preconditioning

The `Initial_Occupancy_Percentage` parameter controls the percentage of logical space that is pre-written when device preconditioning is performed. This simulates the state of an SSD that has been in use, affecting garbage collection behavior and performance characteristics.

**Sources:** [src/exec/IO_Flow_Parameter_Set.h:24](), [workload.xml:11,35]()

---

# Page: Device Configuration

# Device Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exec/Device_Parameter_Set.cpp](src/exec/Device_Parameter_Set.cpp)
- [src/exec/Device_Parameter_Set.h](src/exec/Device_Parameter_Set.h)
- [ssdconfig.xml](ssdconfig.xml)
- [workload.xml](workload.xml)

</details>



This document covers the configuration of SSD device parameters in MQSim through the `ssdconfig.xml` file. Device configuration defines the hardware characteristics and behavior of the simulated SSD, including host interface settings, caching mechanisms, address mapping schemes, garbage collection policies, and flash memory properties.

For information about workload and I/O flow configuration, see [Workload Configuration](#3.1). For details about how these parameters affect specific SSD subsystems during simulation, see [SSD Device](#5).

## Configuration File Structure

Device configuration is specified in the `ssdconfig.xml` file using a hierarchical XML structure. The configuration is processed by the `Device_Parameter_Set` class, which handles parameter parsing and validation.

```mermaid
graph TB
    XML["ssdconfig.xml"]
    EPS["Execution_Parameter_Set"]
    HPS["Host_Parameter_Set"]
    DPS["Device_Parameter_Set"]
    FPS["Flash_Parameter_Set"]
    
    XML --> EPS
    EPS --> HPS
    EPS --> DPS
    DPS --> FPS
    
    HPS --> PCIE["PCIe_Lane_Bandwidth<br/>PCIe_Lane_Count<br/>SATA_Processing_Delay"]
    DPS --> BASIC["Memory_Type<br/>HostInterface_Type<br/>Enabled_Preconditioning"]
    DPS --> CACHE["Data_Cache_Capacity<br/>Caching_Mechanism<br/>Data_Cache_Sharing_Mode"]
    DPS --> MAPPING["Address_Mapping<br/>CMT_Capacity<br/>Ideal_Mapping_Table"]
    DPS --> GC["GC_Exec_Threshold<br/>GC_Block_Selection_Policy<br/>Dynamic_Wearleveling_Enabled"]
    DPS --> FLASH_HW["Flash_Channel_Count<br/>Chip_No_Per_Channel<br/>Channel_Transfer_Rate"]
    
    FPS --> TIMING["Page_Read_Latency_LSB<br/>Page_Program_Latency_LSB<br/>Block_Erase_Latency"]
    FPS --> GEOMETRY["Die_No_Per_Chip<br/>Plane_No_Per_Die<br/>Page_Capacity"]
```

Sources: [ssdconfig.xml:1-70](), [src/exec/Device_Parameter_Set.h:16-62]()

## Parameter Categories and Code Mapping

The following diagram shows how XML configuration parameters map to `Device_Parameter_Set` class members and the SSD subsystems they control:

```mermaid
graph LR
    subgraph "XML Parameters"
        XML_HI["HostInterface_Type<br/>IO_Queue_Depth<br/>Queue_Fetch_Size"]
        XML_CACHE["Caching_Mechanism<br/>Data_Cache_Capacity<br/>Data_Cache_Sharing_Mode"]
        XML_ADDR["Address_Mapping<br/>CMT_Capacity<br/>Plane_Allocation_Scheme"]
        XML_GC["GC_Exec_Threshold<br/>GC_Block_Selection_Policy<br/>Overprovisioning_Ratio"]
        XML_FLASH["Flash_Channel_Count<br/>Flash_Technology<br/>Page_Capacity"]
    end
    
    subgraph "Device_Parameter_Set Members"
        DPS_HI["HostInterface_Type<br/>IO_Queue_Depth<br/>Queue_Fetch_Size"]
        DPS_CACHE["Caching_Mechanism<br/>Data_Cache_Capacity<br/>Data_Cache_Sharing_Mode"]
        DPS_ADDR["Address_Mapping<br/>CMT_Capacity<br/>Plane_Allocation_Scheme"]
        DPS_GC["GC_Exec_Threshold<br/>GC_Block_Selection_Policy<br/>Overprovisioning_Ratio"]
        DPS_FLASH["Flash_Channel_Count<br/>Flash_Parameters"]
    end
    
    subgraph "SSD Subsystems"
        HI_SYS["Host_Interface_NVMe<br/>Host_Interface_SATA"]
        CACHE_SYS["Data_Cache_Manager_Advanced<br/>Data_Cache_Manager_Simple"]
        ADDR_SYS["Address_Mapping_Unit_Page_Level"]
        GC_SYS["GC_and_WL_Unit_Page_Level"]
        FLASH_SYS["NVM_PHY_ONFI_NVDDR2"]
    end
    
    XML_HI --> DPS_HI --> HI_SYS
    XML_CACHE --> DPS_CACHE --> CACHE_SYS
    XML_ADDR --> DPS_ADDR --> ADDR_SYS
    XML_GC --> DPS_GC --> GC_SYS
    XML_FLASH --> DPS_FLASH --> FLASH_SYS
```

Sources: [src/exec/Device_Parameter_Set.cpp:377-639](), [src/exec/Device_Parameter_Set.h:19-57]()

## Host Interface Configuration

Host interface parameters control the communication protocol and performance characteristics between the host system and SSD device.

| Parameter | Type | Values | Description |
|-----------|------|---------|-------------|
| `HostInterface_Type` | Enum | `NVME`, `SATA` | Host interface protocol |
| `IO_Queue_Depth` | Integer | 1-65535 | Queue depth for NVMe/SATA NCQ |
| `Queue_Fetch_Size` | Integer | 1-4096 | NVMe queue fetch size in entries |

Example configuration:
```xml
<HostInterface_Type>NVME</HostInterface_Type>
<IO_Queue_Depth>65535</IO_Queue_Depth>
<Queue_Fetch_Size>512</Queue_Fetch_Size>
```

The `HostInterface_Type` parameter maps to the `Device_Parameter_Set::HostInterface_Type` static member and determines whether `Host_Interface_NVMe` or `Host_Interface_SATA` is instantiated during simulation.

Sources: [ssdconfig.xml:14-16](), [src/exec/Device_Parameter_Set.cpp:395-410]()

## Data Cache Configuration

Data cache parameters define the DRAM buffer characteristics used for caching host data within the SSD controller.

| Parameter | Type | Values | Description |
|-----------|------|---------|-------------|
| `Caching_Mechanism` | Enum | `SIMPLE`, `ADVANCED` | Cache management algorithm |
| `Data_Cache_Capacity` | Integer | Bytes | Total DRAM cache capacity |
| `Data_Cache_Sharing_Mode` | Enum | `SHARED`, `EQUAL_PARTITIONING` | Multi-flow cache sharing |
| `Data_Cache_DRAM_Row_Size` | Integer | Bytes | DRAM row size |
| `Data_Cache_DRAM_Data_Rate` | Integer | MT/s | DRAM data transfer rate |
| `Data_Cache_DRAM_tRCD` | Integer | Nanoseconds | DRAM timing parameter |
| `Data_Cache_DRAM_tCL` | Integer | Nanoseconds | DRAM timing parameter |
| `Data_Cache_DRAM_tRP` | Integer | Nanoseconds | DRAM timing parameter |

Example configuration:
```xml
<Caching_Mechanism>ADVANCED</Caching_Mechanism>
<Data_Cache_Capacity>268435456</Data_Cache_Capacity>
<Data_Cache_Sharing_Mode>SHARED</Data_Cache_Sharing_Mode>
<Data_Cache_DRAM_Row_Size>8192</Data_Cache_DRAM_Row_Size>
```

These parameters control the instantiation and behavior of `Data_Cache_Manager_Advanced` or `Data_Cache_Manager_Simple` classes.

Sources: [ssdconfig.xml:17-25](), [src/exec/Device_Parameter_Set.cpp:411-451]()

## Address Mapping Configuration

Address mapping parameters define how logical addresses from the host are translated to physical flash addresses.

| Parameter | Type | Values | Description |
|-----------|------|---------|-------------|
| `Address_Mapping` | Enum | `PAGE_LEVEL`, `HYBRID` | Mapping granularity |
| `Ideal_Mapping_Table` | Boolean | `true`, `false` | Perfect mapping table simulation |
| `CMT_Capacity` | Integer | Bytes | Cached Mapping Table capacity |
| `CMT_Sharing_Mode` | Enum | `SHARED`, `EQUAL_SIZE_PARTITIONING` | CMT sharing between flows |
| `Plane_Allocation_Scheme` | Enum | `CWDP`, `CDPW`, etc. | Physical allocation order |

The `Plane_Allocation_Scheme` supports 24 different allocation schemes that define the order of Channel, Way, Die, and Plane allocation:

```xml
<Address_Mapping>PAGE_LEVEL</Address_Mapping>
<Ideal_Mapping_Table>false</Ideal_Mapping_Table>
<CMT_Capacity>2097152</CMT_Capacity>
<CMT_Sharing_Mode>SHARED</CMT_Sharing_Mode>
<Plane_Allocation_Scheme>CWDP</Plane_Allocation_Scheme>
```

These parameters control the `Address_Mapping_Unit_Page_Level` behavior and mapping table management.

Sources: [ssdconfig.xml:26-30](), [src/exec/Device_Parameter_Set.cpp:452-533]()

## Garbage Collection and Wear Leveling

These parameters control flash memory management algorithms including garbage collection triggers and wear leveling policies.

| Parameter | Type | Values | Description |
|-----------|------|---------|-------------|
| `Overprovisioning_Ratio` | Double | 0.0-1.0 | Spare capacity ratio |
| `GC_Exec_Threshold` | Double | 0.0-1.0 | GC trigger threshold |
| `GC_Block_Selection_Policy` | Enum | `GREEDY`, `RGA`, `RANDOM`, `FIFO` | Block selection algorithm |
| `Use_Copyback_for_GC` | Boolean | `true`, `false` | Enable copyback during GC |
| `Preemptible_GC_Enabled` | Boolean | `true`, `false` | Allow GC preemption |
| `GC_Hard_Threshold` | Double | 0.0-1.0 | Hard GC threshold |
| `Dynamic_Wearleveling_Enabled` | Boolean | `true`, `false` | Enable dynamic wear leveling |
| `Static_Wearleveling_Enabled` | Boolean | `true`, `false` | Enable static wear leveling |

Example configuration:
```xml
<Overprovisioning_Ratio>0.07</Overprovisioning_Ratio>
<GC_Exec_Threshold>0.05000</GC_Exec_Threshold>
<GC_Block_Selection_Policy>RGA</GC_Block_Selection_Policy>
<Dynamic_Wearleveling_Enabled>true</Dynamic_Wearleveling_Enabled>
```

These parameters are used by the `GC_and_WL_Unit_Page_Level` class to manage flash memory blocks.

Sources: [ssdconfig.xml:32-40](), [src/exec/Device_Parameter_Set.cpp:550-598]()

## Flash Hardware Configuration

Flash hardware parameters define the physical organization and interface characteristics of the flash memory subsystem.

| Parameter | Type | Description |
|-----------|------|-------------|
| `Flash_Channel_Count` | Integer | Number of flash channels |
| `Flash_Channel_Width` | Integer | Channel width in bytes |
| `Channel_Transfer_Rate` | Integer | Transfer rate in MT/s |
| `Chip_No_Per_Channel` | Integer | Flash chips per channel |
| `Flash_Comm_Protocol` | Enum | Communication protocol (`NVDDR2`) |

```xml
<Flash_Channel_Count>8</Flash_Channel_Count>
<Flash_Channel_Width>1</Flash_Channel_Width>
<Channel_Transfer_Rate>333</Channel_Transfer_Rate>
<Chip_No_Per_Channel>4</Chip_No_Per_Channel>
<Flash_Comm_Protocol>NVDDR2</Flash_Comm_Protocol>
```

Sources: [ssdconfig.xml:44-48](), [src/exec/Device_Parameter_Set.cpp:608-627]()

## Flash Memory Parameters

Flash memory parameters are specified in the nested `Flash_Parameter_Set` section and define the detailed characteristics of individual flash memory chips.

| Parameter | Type | Description |
|-----------|------|-------------|
| `Flash_Technology` | Enum | Flash type (`MLC`, `SLC`, `TLC`) |
| `Die_No_Per_Chip` | Integer | Dies per chip |
| `Plane_No_Per_Die` | Integer | Planes per die |
| `Block_No_Per_Plane` | Integer | Blocks per plane |
| `Page_No_Per_Block` | Integer | Pages per block |
| `Page_Capacity` | Integer | Page size in bytes |
| `Page_Read_Latency_LSB` | Integer | Read latency in nanoseconds |
| `Page_Program_Latency_LSB` | Integer | Program latency in nanoseconds |
| `Block_Erase_Latency` | Integer | Erase latency in nanoseconds |

Example flash parameter configuration:
```xml
<Flash_Parameter_Set>
    <Flash_Technology>MLC</Flash_Technology>
    <Die_No_Per_Chip>2</Die_No_Per_Chip>
    <Plane_No_Per_Die>2</Plane_No_Per_Die>
    <Block_No_Per_Plane>2048</Block_No_Per_Plane>
    <Page_No_Per_Block>256</Page_No_Per_Block>
    <Page_Capacity>8192</Page_Capacity>
    <Page_Read_Latency_LSB>75000</Page_Read_Latency_LSB>
    <Page_Program_Latency_LSB>750000</Page_Program_Latency_LSB>
    <Block_Erase_Latency>3800000</Block_Erase_Latency>
</Flash_Parameter_Set>
```

These parameters are processed by the `Flash_Parameter_Set` class and used throughout the flash memory simulation layers.

Sources: [ssdconfig.xml:49-68](), [src/exec/Device_Parameter_Set.cpp:629-632]()

## Transaction Scheduling

Transaction scheduling parameters control how flash operations are ordered and prioritized within the SSD controller.

| Parameter | Type | Values | Description |
|-----------|------|---------|-------------|
| `Transaction_Scheduling_Policy` | Enum | `OUT_OF_ORDER`, `PRIORITY_OUT_OF_ORDER`, `FLIN` | Scheduling algorithm |

```xml
<Transaction_Scheduling_Policy>PRIORITY_OUT_OF_ORDER</Transaction_Scheduling_Policy>
```

This parameter controls the behavior of the `TSU_Base` (Transaction Scheduling Unit) and its derived classes.

Sources: [ssdconfig.xml:31](), [src/exec/Device_Parameter_Set.cpp:534-549]()

---

# Page: Host System

# Host System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exec/Host_System.cpp](src/exec/Host_System.cpp)
- [src/exec/Host_System.h](src/exec/Host_System.h)
- [src/host/IO_Flow_Base.cpp](src/host/IO_Flow_Base.cpp)

</details>



## Purpose and Scope

The Host System component in MQSim simulates the host-side behavior of an SSD storage system, including I/O request generation, host interface infrastructure, and request lifecycle management. This document covers the host system architecture, I/O flow management, and host interface protocols. For information about SSD device internals, see [SSD Device](#5). For details on I/O flow types and workload generation, see [I/O Flow Management](#4.1). For PCIe and SATA protocol implementation, see [Host Interface Infrastructure](#4.2).

## System Architecture

The Host System serves as the simulation orchestrator for host-side operations, managing I/O flows and facilitating communication with SSD devices through standardized interfaces.

### Host System Component Structure

```mermaid
graph TB
    subgraph "Host_System"
        HS["Host_System<br/>(exec/Host_System)"]
        IOF_MGR["IO Flow Manager"]
    end
    
    subgraph "IO_Flows"
        IOF_BASE["IO_Flow_Base"]
        IOF_SYNTH["IO_Flow_Synthetic"]
        IOF_TRACE["IO_Flow_Trace_Based"]
    end
    
    subgraph "Host_Interface_Infrastructure" 
        PCIE_RC["PCIe_Root_Complex"]
        PCIE_LNK["PCIe_Link"]
        PCIE_SW["PCIe_Switch"]
        SATA_HBA["SATA_HBA"]
    end
    
    subgraph "SSD_Connection"
        SSD_DEV["SSD_Device"]
        HI_BASE["Host_Interface_Base"]
    end
    
    HS --> IOF_MGR
    HS --> PCIE_RC
    HS --> PCIE_LNK
    HS --> PCIE_SW
    HS --> SATA_HBA
    
    IOF_MGR --> IOF_BASE
    IOF_BASE --> IOF_SYNTH
    IOF_BASE --> IOF_TRACE
    
    PCIE_RC --> PCIE_LNK
    PCIE_LNK --> PCIE_SW
    PCIE_SW --> SSD_DEV
    SSD_DEV --> HI_BASE
    
    IOF_BASE --> PCIE_RC
    IOF_BASE --> SATA_HBA
```

Sources: [src/exec/Host_System.h:18-41](), [src/exec/Host_System.cpp:11-87]()

## Core Components

The `Host_System` class manages several key subsystems that work together to simulate realistic host behavior.

### Host_System Class Structure

| Component | Type | Purpose |
|-----------|------|---------|
| `PCIe_root_complex` | `PCIe_Root_Complex*` | Manages PCIe protocol and device communication |
| `Link` | `PCIe_Link*` | Simulates PCIe link layer with bandwidth constraints |
| `PCIe_switch` | `PCIe_Switch*` | Routes PCIe traffic between host and SSD |
| `SATA_hba` | `SATA_HBA*` | Handles SATA protocol when applicable |
| `IO_flows` | `vector<IO_Flow_Base*>` | Collection of I/O workload generators |
| `ssd_device` | `SSD_Device*` | Reference to attached SSD device |

### Component Initialization Flow

```mermaid
sequenceDiagram
    participant MAIN as "Main"
    participant HS as "Host_System"
    participant PCIE as "PCIe_Root_Complex"
    participant LINK as "PCIe_Link"
    participant SW as "PCIe_Switch"
    participant IOF as "IO_Flow_Base"
    
    MAIN->>HS: "Host_System(parameters)"
    HS->>LINK: "new PCIe_Link()"
    HS->>PCIE: "new PCIe_Root_Complex(Link)"
    HS->>SW: "new PCIe_Switch(Link)"
    LINK->>PCIE: "Set_root_complex()"
    LINK->>SW: "Set_pcie_switch()"
    
    loop "for each flow_id"
        HS->>IOF: "new IO_Flow_Synthetic/Trace_Based()"
        HS->>IOF: "Add to IO_flows vector"
    end
    
    PCIE->>IOF: "Set_io_flows(&IO_flows)"
```

Sources: [src/exec/Host_System.cpp:16-87]()

## I/O Flow Management

The Host System creates and manages I/O flows based on configuration parameters, supporting both synthetic workload generation and trace-based replay.

### IO_Flow_Base Architecture

```mermaid
graph TB
    subgraph "IO_Flow_Base"
        IFB["IO_Flow_Base<br/>(host/IO_Flow_Base)"]
        REQ_GEN["Request Generation"]
        QUEUE_MGR["Queue Management"]
        STATS["Statistics Collection"]
    end
    
    subgraph "NVMe_Support"
        NVME_SQ["nvme_queue_pair.Submission_queue"]
        NVME_CQ["nvme_queue_pair.Completion_queue"]
        CMD_IDS["available_command_ids"]
        SW_QUEUE["nvme_software_request_queue"]
    end
    
    subgraph "SATA_Support"
        SATA_REQ["SATA Request Handling"]
        SATA_STATS["SATA Statistics"]
    end
    
    IFB --> REQ_GEN
    IFB --> QUEUE_MGR
    IFB --> STATS
    
    QUEUE_MGR --> NVME_SQ
    QUEUE_MGR --> NVME_CQ
    QUEUE_MGR --> CMD_IDS
    QUEUE_MGR --> SW_QUEUE
    
    IFB --> SATA_REQ
    IFB --> SATA_STATS
```

Sources: [src/host/IO_Flow_Base.cpp:8-112]()

### Flow Types and Configuration

The system supports two primary I/O flow types configured during initialization:

**Synthetic Flows**: Generated algorithmically with configurable parameters
- Address distribution patterns
- Request size distributions  
- Read/write ratios
- Bandwidth targets

**Trace-based Flows**: Replay from recorded I/O traces
- File-based trace input
- Configurable replay parameters
- Time scaling support

Sources: [src/exec/Host_System.cpp:45-81]()

## Request Submission and Processing

### NVMe Request Lifecycle

```mermaid
sequenceDiagram
    participant APP as "IO_Flow"
    participant IOF as "IO_Flow_Base"
    participant PCIE as "PCIe_Root_Complex" 
    participant SSD as "SSD_Device"
    
    APP->>IOF: "Submit_io_request(request)"
    
    alt "Queue Available"
        IOF->>IOF: "Assign command_id"
        IOF->>IOF: "Update submission queue tail"
        IOF->>PCIE: "Write_to_device(SQ_tail_register)"
        PCIE->>SSD: "PCIe write transaction"
    else "Queue Full"
        IOF->>IOF: "Add to waiting_requests"
    end
    
    SSD->>PCIE: "Completion queue entry"
    PCIE->>IOF: "NVMe_consume_io_request(cqe)"
    IOF->>IOF: "Update statistics"
    IOF->>IOF: "Process waiting_requests"
```

Sources: [src/host/IO_Flow_Base.cpp:405-431](), [src/host/IO_Flow_Base.cpp:247-374]()

### Queue Management Implementation

The `IO_Flow_Base` implements sophisticated queue management for both NVMe and SATA protocols:

**NVMe Queue Pair Management**:
- Submission queue: `nvme_queue_pair.Submission_queue_tail`
- Completion queue: `nvme_queue_pair.Completion_queue_head`  
- Command ID tracking: `available_command_ids` set
- Software queue: `nvme_software_request_queue` map

**Queue Full Handling**:
- Requests queued in `waiting_requests` deque
- Automatic dequeuing when space becomes available
- Command ID recycling on completion

Sources: [src/host/IO_Flow_Base.cpp:30-112](), [src/host/IO_Flow_Base.cpp:318-337]()

## Statistics and Monitoring

### Performance Metrics Collection

```mermaid
graph LR
    subgraph "Request_Timing"
        ARR_TIME["Arrival_time"]
        ENQ_TIME["Enqueue_time"] 
        COMP_TIME["Completion_time"]
    end
    
    subgraph "Computed_Metrics"
        DEV_RESP["Device Response Time<br/>(Completion - Enqueue)"]
        E2E_DELAY["End-to-End Delay<br/>(Completion - Arrival)"]
    end
    
    subgraph "Statistics_Tracking"
        TOTAL_STATS["STAT_serviced_request_count"]
        READ_STATS["STAT_serviced_read_request_count"]
        WRITE_STATS["STAT_serviced_write_request_count"]
        BW_STATS["STAT_transferred_bytes_total"]
    end
    
    ARR_TIME --> DEV_RESP
    ENQ_TIME --> DEV_RESP
    COMP_TIME --> DEV_RESP
    
    ARR_TIME --> E2E_DELAY
    COMP_TIME --> E2E_DELAY
    
    DEV_RESP --> TOTAL_STATS
    DEV_RESP --> READ_STATS
    DEV_RESP --> WRITE_STATS
    E2E_DELAY --> BW_STATS
```

### Key Statistics Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `Get_device_response_time()` | Average device response time | `STAT_sum_device_response_time / STAT_serviced_request_count` |
| `Get_end_to_end_request_delay()` | Average end-to-end delay | `STAT_sum_request_delay / STAT_serviced_request_count` |
| `Get_device_response_time_short_term()` | Short-term response time | Uses `_short_term` counters reset periodically |

Sources: [src/host/IO_Flow_Base.cpp:467-521](), [src/host/IO_Flow_Base.cpp:150-244]()

## Host Interface Infrastructure

The Host System implements both PCIe and SATA infrastructure to support different SSD interface types.

### PCIe Infrastructure Components

```mermaid
graph TB
    subgraph "PCIe_Hierarchy"
        RC["PCIe_Root_Complex<br/>- Handle device communication<br/>- Manage PCIe transactions"]
        LINK["PCIe_Link<br/>- Bandwidth simulation<br/>- Lane count modeling"]
        SW["PCIe_Switch<br/>- SSD device attachment<br/>- Transaction routing"]
    end
    
    subgraph "SATA_Support"
        HBA["SATA_HBA<br/>- NCQ depth management<br/>- SATA protocol handling"]
    end
    
    RC --> LINK
    LINK --> SW
    RC --> HBA
    SW --> SSD_DEVICE["SSD Host Interface"]
```

### Connection Establishment

The host system establishes connections to SSD devices through the `Attach_ssd_device()` method:

1. **Device Attachment**: `ssd_device->Attach_to_host(PCIe_switch)`
2. **Switch Configuration**: `PCIe_switch->Attach_ssd_device(ssd_device->Host_interface)`
3. **Stream Creation**: For NVMe devices, creates I/O streams with queue pair information

Sources: [src/exec/Host_System.cpp:102-107](), [src/exec/Host_System.cpp:114-139]()

## Validation and Error Handling

The Host System implements comprehensive validation during simulation startup:

### Configuration Validation

```mermaid
graph TD
    VALIDATE["Validate_simulation_config()"]
    
    VALIDATE --> CHECK_FLOWS["Check IO_flows.size() > 0"]
    VALIDATE --> CHECK_PCIE["Check PCIe_root_complex != NULL"]
    VALIDATE --> CHECK_LINK["Check Link != NULL"] 
    VALIDATE --> CHECK_SWITCH["Check PCIe_switch != NULL"]
    VALIDATE --> CHECK_SSD["Check PCIe_switch->Is_ssd_connected()"]
    
    CHECK_FLOWS -->|"Error"| ERROR1["PRINT_ERROR('No IO flow is set')"]
    CHECK_PCIE -->|"Error"| ERROR2["PRINT_ERROR('PCIe Root Complex not set')"]
    CHECK_LINK -->|"Error"| ERROR3["PRINT_ERROR('PCIe Link not set')"]
    CHECK_SWITCH -->|"Error"| ERROR4["PRINT_ERROR('PCIe Switch not set')"]
    CHECK_SSD -->|"Error"| ERROR5["PRINT_ERROR('No SSD connected')"]
```

Sources: [src/exec/Host_System.cpp:141-158]()

---

# Page: I/O Flow Management

# I/O Flow Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/host/IO_Flow_Base.cpp](src/host/IO_Flow_Base.cpp)
- [src/host/IO_Flow_Synthetic.cpp](src/host/IO_Flow_Synthetic.cpp)

</details>



## Purpose and Scope

I/O Flow Management handles the generation, submission, and tracking of I/O requests in MQSim's host system simulation. This system models how host applications generate workloads and submit them to the SSD device through various host interface protocols. It encompasses synthetic workload generation, trace-based replay, request queuing, and comprehensive performance statistics collection.

For information about the SSD device-side processing of these requests, see [Host Interface Layer](#5.1). For configuring I/O flow parameters, see [Workload Configuration](#3.1).

## Architecture Overview

The I/O Flow Management system is built around a hierarchical class structure that supports multiple types of workload generation and host interface protocols.

```mermaid
graph TB
    subgraph "Host System I/O Flow Management"
        IOF_MGR["IO Flow Manager"]
        IOF_BASE["IO_Flow_Base<br/>(Abstract Base Class)"]
        IOF_SYNTH["IO_Flow_Synthetic<br/>(Synthetic Workloads)"]
        IOF_TRACE["IO_Flow_Trace_Based<br/>(Trace Replay)"]
    end
    
    subgraph "Request Management"
        HOST_REQ["Host_IO_Request"]
        WAIT_Q["waiting_requests<br/>(std::deque)"]
        NVME_SW_Q["nvme_software_request_queue<br/>(std::unordered_map)"]
    end
    
    subgraph "Host Interface Integration"
        PCIE_RC["PCIe_Root_Complex"]
        SATA_HBA["SATA_HBA"]
        NVME_QP["nvme_queue_pair<br/>(NVMe_Queue_Pair)"]
    end
    
    subgraph "Statistics Collection"
        STATS["Performance Statistics"]
        LOG_FILE["Log Files"]
        XML_REPORT["XML Reports"]
    end
    
    IOF_MGR --> IOF_BASE
    IOF_BASE --> IOF_SYNTH
    IOF_BASE --> IOF_TRACE
    
    IOF_BASE --> HOST_REQ
    IOF_BASE --> WAIT_Q
    IOF_BASE --> NVME_SW_Q
    IOF_BASE --> NVME_QP
    
    IOF_BASE --> PCIE_RC
    IOF_BASE --> SATA_HBA
    
    IOF_BASE --> STATS
    IOF_BASE --> LOG_FILE
    IOF_BASE --> XML_REPORT
```

Sources: [src/host/IO_Flow_Base.cpp:1-25](), [src/host/IO_Flow_Synthetic.cpp:1-25]()

## I/O Flow Types

MQSim supports two primary types of I/O flows, both inheriting from the `IO_Flow_Base` class:

### Synthetic I/O Flows

Synthetic flows generate artificial workloads based on configurable parameters such as read/write ratios, address patterns, and request sizes.

```mermaid
graph TB
    subgraph "IO_Flow_Synthetic Components"
        GEN["Generate_next_request()"]
        REQ_TYPE["Request Type Generation<br/>(read_ratio)"]
        ADDR_GEN["Address Generation"]
        SIZE_GEN["Size Generation"]
    end
    
    subgraph "Address Distribution Types"
        STREAM["STREAMING<br/>(Sequential)"]
        UNIFORM["RANDOM_UNIFORM"]
        HOTCOLD["RANDOM_HOTCOLD<br/>(Hot/Cold Regions)"]
    end
    
    subgraph "Size Distribution Types"
        FIXED["FIXED<br/>(Constant Size)"]
        NORMAL["NORMAL<br/>(Gaussian Distribution)"]
    end
    
    subgraph "Generator Types"
        BANDWIDTH["BANDWIDTH<br/>(Time-based)"]
        QUEUE_DEPTH["QUEUE_DEPTH<br/>(Demand-based)"]
    end
    
    GEN --> REQ_TYPE
    GEN --> ADDR_GEN
    GEN --> SIZE_GEN
    
    ADDR_GEN --> STREAM
    ADDR_GEN --> UNIFORM
    ADDR_GEN --> HOTCOLD
    
    SIZE_GEN --> FIXED
    SIZE_GEN --> NORMAL
    
    GEN --> BANDWIDTH
    GEN --> QUEUE_DEPTH
```

Sources: [src/host/IO_Flow_Synthetic.cpp:74-167](), [src/host/IO_Flow_Synthetic.cpp:8-62]()

### Request Generation Parameters

| Parameter | Purpose | Implementation |
|-----------|---------|----------------|
| `read_ratio` | Percentage of read vs write requests | [src/host/IO_Flow_Synthetic.cpp:85-91]() |
| `address_distribution` | How LBAs are selected | [src/host/IO_Flow_Synthetic.cpp:110-157]() |
| `request_size_distribution` | How request sizes are determined | [src/host/IO_Flow_Synthetic.cpp:93-108]() |
| `generator_type` | Request generation timing | [src/host/IO_Flow_Synthetic.cpp:173-181]() |
| `working_set_ratio` | Portion of device address space used | [src/host/IO_Flow_Synthetic.cpp:16]() |

Sources: [src/host/IO_Flow_Synthetic.cpp:8-21]()

## Request Lifecycle Management

The lifecycle of an I/O request involves multiple stages from generation to completion:

### Request Generation and Submission Flow

```mermaid
sequenceDiagram
    participant GEN as "Generate_next_request()"
    participant REQ as "Host_IO_Request"
    participant SUBMIT as "Submit_io_request()"
    participant QUEUE as "Queue Management"
    participant DEVICE as "Device Interface"
    
    GEN->>REQ: "Create new request"
    REQ->>REQ: "Set Arrival_time"
    GEN->>SUBMIT: "Submit request"
    
    alt "NVMe Interface"
        SUBMIT->>QUEUE: "Check NVME_SQ_FULL()"
        alt "Queue Full"
            QUEUE->>QUEUE: "Add to waiting_requests"
        else "Queue Available"
            QUEUE->>QUEUE: "Assign command_id"
            QUEUE->>QUEUE: "Add to nvme_software_request_queue"
            QUEUE->>QUEUE: "Update submission queue tail"
            QUEUE->>DEVICE: "Write tail pointer to device"
        end
    else "SATA Interface"
        SUBMIT->>DEVICE: "Direct submission to SATA_HBA"
    end
```

Sources: [src/host/IO_Flow_Base.cpp:405-431](), [src/host/IO_Flow_Synthetic.cpp:74-82]()

### Request Completion Processing

```mermaid
graph TB
    subgraph "NVMe Completion Path"
        CQE["Completion_Queue_Entry"]
        NV_CONSUME["NVMe_consume_io_request()"]
        NV_STATS["Update NVMe Statistics"]
        NV_CLEANUP["Command ID Cleanup"]
        NV_DEQUEUE["Process waiting_requests"]
    end
    
    subgraph "SATA Completion Path"
        SATA_REQ["Host_IO_Request"]
        SATA_CONSUME["SATA_consume_io_request()"]
        SATA_STATS["Update SATA Statistics"]
        SATA_CLEANUP["Delete Request"]
    end
    
    subgraph "Common Statistics"
        RESPONSE_TIME["device_response_time<br/>(Enqueue_time to completion)"]
        REQUEST_DELAY["request_delay<br/>(Arrival_time to completion)"]
        THROUGHPUT["Bandwidth & IOPS"]
        PROGRESS["Progress Reporting"]
        LOGGING["Periodic Logging"]
    end
    
    CQE --> NV_CONSUME
    NV_CONSUME --> NV_STATS
    NV_STATS --> NV_CLEANUP
    NV_CLEANUP --> NV_DEQUEUE
    
    SATA_REQ --> SATA_CONSUME
    SATA_CONSUME --> SATA_STATS
    SATA_STATS --> SATA_CLEANUP
    
    NV_STATS --> RESPONSE_TIME
    NV_STATS --> REQUEST_DELAY
    SATA_STATS --> RESPONSE_TIME
    SATA_STATS --> REQUEST_DELAY
    
    RESPONSE_TIME --> THROUGHPUT
    REQUEST_DELAY --> THROUGHPUT
    THROUGHPUT --> PROGRESS
    PROGRESS --> LOGGING
```

Sources: [src/host/IO_Flow_Base.cpp:247-374](), [src/host/IO_Flow_Base.cpp:150-245]()

## Queue Management

I/O Flow Management handles different queuing mechanisms depending on the host interface type:

### NVMe Queue Management

```mermaid
graph TB
    subgraph "NVMe Queue Structures"
        SQ["Submission Queue<br/>(Hardware Queue)"]
        CQ["Completion Queue<br/>(Hardware Queue)"]
        SW_Q["Software Request Queue<br/>(nvme_software_request_queue)"]
        WAIT_Q["Waiting Queue<br/>(waiting_requests)"]
    end
    
    subgraph "Queue State Tracking"
        SQ_HEAD["Submission_queue_head"]
        SQ_TAIL["Submission_queue_tail"]
        CQ_HEAD["Completion_queue_head"]
        CQ_TAIL["Completion_queue_tail"]
    end
    
    subgraph "Command ID Management"
        AVAIL_IDS["available_command_ids<br/>(std::set)"]
        CMD_ASSIGN["Command ID Assignment"]
        CMD_RECLAIM["Command ID Reclamation"]
    end
    
    subgraph "Memory Regions"
        SQ_MEM["SUBMISSION_QUEUE_MEMORY_X"]
        CQ_MEM["COMPLETION_QUEUE_MEMORY_X"]
        SQ_REG["SUBMISSION_QUEUE_REGISTER_X"]
        CQ_REG["COMPLETION_QUEUE_REGISTER_X"]
    end
    
    WAIT_Q --> SW_Q
    SW_Q --> SQ
    SQ --> CQ
    
    SQ_HEAD --> SQ
    SQ_TAIL --> SQ
    CQ_HEAD --> CQ
    CQ_TAIL --> CQ
    
    AVAIL_IDS --> CMD_ASSIGN
    CMD_ASSIGN --> SW_Q
    SW_Q --> CMD_RECLAIM
    CMD_RECLAIM --> AVAIL_IDS
    
    SQ --> SQ_MEM
    CQ --> CQ_MEM
    SQ_TAIL --> SQ_REG
    CQ_HEAD --> CQ_REG
```

Sources: [src/host/IO_Flow_Base.cpp:30-107](), [src/host/IO_Flow_Base.cpp:318-337]()

### Queue Size Configuration

The system supports up to 8 I/O queue pairs (queue IDs 1-8), with queue ID 0 reserved for admin commands:

| Queue ID | Purpose | Memory Base | Register Address |
|----------|---------|-------------|------------------|
| 0 | Admin Queue (Reserved) | N/A | `COMPLETION_QUEUE_REGISTER_0` |
| 1-8 | I/O Queues | `SUBMISSION_QUEUE_MEMORY_X` | `SUBMISSION_QUEUE_REGISTER_X` |

Sources: [src/host/IO_Flow_Base.cpp:47-107]()

## Statistics and Performance Tracking

The I/O Flow Management system provides comprehensive performance monitoring:

### Core Performance Metrics

```mermaid
graph TB
    subgraph "Request Counting"
        GEN_COUNT["STAT_generated_request_count"]
        GEN_READ["STAT_generated_read_request_count"]
        GEN_WRITE["STAT_generated_write_request_count"]
        SERV_COUNT["STAT_serviced_request_count"]
        IGN_COUNT["STAT_ignored_request_count"]
    end
    
    subgraph "Timing Metrics"
        DEV_RESP["Device Response Time<br/>(Enqueue to Completion)"]
        REQ_DELAY["End-to-End Delay<br/>(Arrival to Completion)"]
        MIN_MAX["Min/Max Tracking"]
        SHORT_TERM["Short-term Averages"]
    end
    
    subgraph "Throughput Metrics"
        BYTES_TOTAL["STAT_transferred_bytes_total"]
        BYTES_READ["STAT_transferred_bytes_read"]
        BYTES_WRITE["STAT_transferred_bytes_write"]
        IOPS["Input/Output Operations Per Second"]
        BANDWIDTH["Bandwidth (Bytes/Second)"]
    end
    
    subgraph "Reporting"
        PROGRESS["Progress Bar Display"]
        PERIODIC_LOG["Periodic Log Files"]
        XML_STATS["XML Statistics Export"]
    end
    
    GEN_COUNT --> IOPS
    SERV_COUNT --> IOPS
    BYTES_TOTAL --> BANDWIDTH
    
    DEV_RESP --> MIN_MAX
    REQ_DELAY --> MIN_MAX
    DEV_RESP --> SHORT_TERM
    REQ_DELAY --> SHORT_TERM
    
    IOPS --> PROGRESS
    BANDWIDTH --> PROGRESS
    SHORT_TERM --> PERIODIC_LOG
    MIN_MAX --> XML_STATS
```

Sources: [src/host/IO_Flow_Base.cpp:14-24](), [src/host/IO_Flow_Base.cpp:467-521]()

### Statistics Calculation Methods

| Metric | Calculation | Implementation |
|--------|-------------|----------------|
| Average Response Time | `STAT_sum_device_response_time / STAT_serviced_request_count` | [src/host/IO_Flow_Base.cpp:473]() |
| Average Request Delay | `STAT_sum_request_delay / STAT_serviced_request_count` | [src/host/IO_Flow_Base.cpp:492]() |
| IOPS | `request_count / simulation_time_seconds` | [src/host/IO_Flow_Base.cpp:546]() |
| Bandwidth | `transferred_bytes / simulation_time_seconds` | [src/host/IO_Flow_Base.cpp:570]() |

Sources: [src/host/IO_Flow_Base.cpp:523-607]()

## Configuration and Initialization

### I/O Flow Parameters

The `IO_Flow_Base` constructor accepts numerous parameters for comprehensive flow configuration:

```mermaid
graph TB
    subgraph "Basic Flow Parameters"
        FLOW_ID["flow_id<br/>(uint16_t)"]
        START_LSA["start_lsa_on_device<br/>(LHA_type)"]
        END_LSA["end_lsa_on_device<br/>(LHA_type)"]
        PRIORITY["priority_class<br/>(IO_Flow_Priority_Class)"]
    end
    
    subgraph "Queue Configuration"
        IO_QUEUE_ID["io_queue_id<br/>(uint16_t)"]
        NVME_SQ_SIZE["nvme_submission_queue_size<br/>(uint16_t)"]
        NVME_CQ_SIZE["nvme_completion_queue_size<br/>(uint16_t)"]
    end
    
    subgraph "Simulation Control"
        STOP_TIME["stop_time<br/>(sim_time_type)"]
        TOTAL_REQS["total_requests_to_be_generated<br/>(unsigned int)"]
        INIT_OCCUPANCY["initial_occupancy_ratio<br/>(double)"]
    end
    
    subgraph "Interface Configuration"
        DEVICE_TYPE["SSD_device_type<br/>(HostInterface_Types)"]
        PCIE_RC["pcie_root_complex<br/>(PCIe_Root_Complex*)"]
        SATA_HBA["sata_hba<br/>(SATA_HBA*)"]
    end
    
    subgraph "Logging Configuration"
        ENABLE_LOG["enabled_logging<br/>(bool)"]
        LOG_PERIOD["logging_period<br/>(sim_time_type)"]
        LOG_PATH["logging_file_path<br/>(std::string)"]
    end
    
    FLOW_ID --> IO_QUEUE_ID
    START_LSA --> END_LSA
    NVME_SQ_SIZE --> NVME_CQ_SIZE
    STOP_TIME --> TOTAL_REQS
    DEVICE_TYPE --> PCIE_RC
    DEVICE_TYPE --> SATA_HBA
    ENABLE_LOG --> LOG_PERIOD
    LOG_PERIOD --> LOG_PATH
```

Sources: [src/host/IO_Flow_Base.cpp:8-13]()

### Host Interface Type Selection

The system automatically configures queue structures based on the selected host interface:

```mermaid
graph LR
    subgraph "Host Interface Selection"
        CONFIG["SSD_device_type"]
        NVME_PATH["HostInterface_Types::NVME"]
        SATA_PATH["HostInterface_Types::SATA"]
    end
    
    subgraph "NVMe Configuration"
        NVME_QUEUES["Queue Pair Setup"]
        CMD_IDS["Command ID Pool"]
        MEM_REGIONS["Memory Region Mapping"]
    end
    
    subgraph "SATA Configuration"
        SATA_SIMPLE["Direct HBA Submission"]
        SATA_FLOW_ID["flow_id Assignment"]
    end
    
    CONFIG --> NVME_PATH
    CONFIG --> SATA_PATH
    
    NVME_PATH --> NVME_QUEUES
    NVME_QUEUES --> CMD_IDS
    CMD_IDS --> MEM_REGIONS
    
    SATA_PATH --> SATA_SIMPLE
    SATA_SIMPLE --> SATA_FLOW_ID
```

Sources: [src/host/IO_Flow_Base.cpp:28-111](), [src/host/IO_Flow_Base.cpp:426-429]()

---

# Page: Host Interface Infrastructure

# Host Interface Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exec/Host_System.cpp](src/exec/Host_System.cpp)
- [src/exec/Host_System.h](src/exec/Host_System.h)

</details>



## Purpose and Scope

This document covers the host-side infrastructure components that handle communication between the host system and SSD devices in MQSim. The host interface infrastructure provides the physical and protocol layer connectivity through PCIe and SATA interfaces, managing data transfer and command processing between I/O flows and the SSD device.

For information about I/O flow generation and management, see [I/O Flow Management](#4.1). For details about the SSD-side host interface implementation, see [Host Interface Layer](#5.1).

## Architecture Overview

The host interface infrastructure consists of several key components that form a layered communication stack between the host system and SSD devices:

### Host Interface Infrastructure Architecture

```mermaid
graph TB
    subgraph "Host_System"
        HS["Host_System"]
    end
    
    subgraph "PCIe Infrastructure" 
        RC["PCIe_Root_Complex"]
        Link["PCIe_Link"]
        SW["PCIe_Switch"]
    end
    
    subgraph "Optional SATA Infrastructure"
        SATA["SATA_HBA"]
    end
    
    subgraph "I/O Flow Layer"
        IOF1["IO_Flow_Base"]
        IOF2["IO_Flow_Base"]
    end
    
    subgraph "SSD Device"
        SSD_HI["Host_Interface_Base"]
    end
    
    HS --> RC
    HS --> Link
    HS --> SW
    HS --> SATA
    
    IOF1 --> RC
    IOF2 --> RC
    IOF1 --> SATA
    IOF2 --> SATA
    
    RC --> Link
    Link --> SW
    SW --> SSD_HI
    
    SATA --> RC
    RC --> SATA
```

Sources: [src/exec/Host_System.cpp:11-87](), [src/exec/Host_System.h:31-34]()

The infrastructure is instantiated and configured in the `Host_System` constructor, which determines the appropriate interface type (NVMe or SATA) and creates the necessary components accordingly.

## PCIe Infrastructure Components

### PCIe Link Component

The `PCIe_Link` component represents the physical PCIe connection between the host and device. It is configured with specific bandwidth and lane count parameters:

```mermaid
graph LR
    HS["Host_System"] --> Link["PCIe_Link"]
    Link --> RC["PCIe_Root_Complex"]
    Link --> SW["PCIe_Switch"]
    
    subgraph "PCIe_Link Configuration"
        BW["PCIe_Lane_Bandwidth"]
        LC["PCIe_Lane_Count"]
    end
    
    BW --> Link
    LC --> Link
```

Sources: [src/exec/Host_System.cpp:22]()

The PCIe link is created with parameters from the host configuration and serves as the communication medium for both the root complex and switch components.

### PCIe Root Complex

The `PCIe_Root_Complex` manages the host-side PCIe communication and coordinates with I/O flows:

```mermaid
graph TB
    subgraph "PCIe_Root_Complex Responsibilities"
        RC["PCIe_Root_Complex"]
        
        RC --> IOF["Manage I/O Flows"]
        RC --> INTF["Interface Type Handling"]
        RC --> SATA_INT["SATA Integration"]
        RC --> LINK_MGMT["Link Management"]
    end
    
    subgraph "I/O Flow Integration"
        FLOWS["IO_flows vector"]
        FLOWS --> RC
    end
    
    subgraph "Interface Support"
        NVME["NVMe Interface"]
        SATA_IF["SATA Interface"]
        NVME --> RC
        SATA_IF --> RC
    end
```

Sources: [src/exec/Host_System.cpp:23](), [src/exec/Host_System.cpp:82]()

The root complex is initialized with the PCIe link, interface type, and optional SATA HBA. It receives the collection of I/O flows to manage their communication with the SSD device.

### PCIe Switch

The `PCIe_Switch` component provides the connection point between the host infrastructure and the SSD device:

```mermaid
graph TB
    SW["PCIe_Switch"] --> SSD["SSD Host Interface"]
    Link["PCIe_Link"] --> SW
    
    subgraph "Switch Operations"
        SW --> ATTACH["Attach SSD Device"]
        SW --> CONNECT["Connection Management"]
        SW --> VALID["Connection Validation"]
    end
```

Sources: [src/exec/Host_System.cpp:25](), [src/exec/Host_System.cpp:104-106]()

The switch is responsible for the physical attachment of SSD devices and provides validation of the connection status.

## SATA Infrastructure

When the SSD device uses a SATA interface instead of NVMe, the host system creates additional SATA-specific infrastructure:

### SATA HBA Component

```mermaid
graph TB
    subgraph "SATA Interface Mode"
        SATA_HBA["SATA_HBA"]
        
        SATA_HBA --> NCQ["NCQ Depth Management"]
        SATA_HBA --> DELAY["Processing Delay"]
        SATA_HBA --> FLOWS["I/O Flow Integration"]
        SATA_HBA --> RC_INT["Root Complex Integration"]
    end
    
    subgraph "SATA Configuration"
        NCQ_DEPTH["NCQ Depth from SSD"]
        PROC_DELAY["SATA_Processing_Delay"]
        
        NCQ_DEPTH --> SATA_HBA
        PROC_DELAY --> SATA_HBA
    end
```

Sources: [src/exec/Host_System.cpp:17-21](), [src/exec/Host_System.cpp:84-86]()

The SATA HBA is only created when the SSD host interface type is SATA. It manages NCQ (Native Command Queuing) operations and integrates with both the I/O flows and PCIe root complex.

## Component Initialization and Configuration

The host interface infrastructure follows a specific initialization sequence:

### Infrastructure Setup Sequence

```mermaid
sequenceDiagram
    participant HS as "Host_System"
    participant SATA as "SATA_HBA"
    participant Link as "PCIe_Link" 
    participant RC as "PCIe_Root_Complex"
    participant SW as "PCIe_Switch"
    participant SSD as "SSD_Device"
    
    HS->>HS: "Check Interface Type"
    
    alt SATA Interface
        HS->>SATA: "Create SATA_HBA"
    end
    
    HS->>Link: "Create PCIe_Link"
    HS->>RC: "Create PCIe_Root_Complex"
    HS->>SW: "Create PCIe_Switch"
    
    HS->>Link: "Set_root_complex(RC)"
    HS->>Link: "Set_pcie_switch(SW)"
    
    HS->>RC: "Set_io_flows(flows)"
    
    alt SATA Interface
        HS->>SATA: "Set_io_flows(flows)"
        HS->>SATA: "Set_root_complex(RC)"
    end
    
    HS->>SW: "Attach_ssd_device(SSD)"
```

Sources: [src/exec/Host_System.cpp:11-87]()

## Interface Type Detection and Stream Creation

The host system adapts its behavior based on the detected SSD interface type during simulation startup:

### Interface-Specific Initialization

```mermaid
graph TB
    subgraph "Start_simulation Process"
        START["Start_simulation()"]
        
        START --> CHECK["Check SSD Interface Type"]
        
        CHECK --> NVME_PATH["NVMe Path"]
        CHECK --> SATA_PATH["SATA Path"]
        
        NVME_PATH --> CREATE_STREAMS["Create NVMe Streams"]
        SATA_PATH --> SET_NCQ["Set SATA NCQ Address"]
        
        CREATE_STREAMS --> FLOW_ITER["For each IO_Flow"]
        FLOW_ITER --> STREAM_CREATE["Create_new_stream()"]
        
        SET_NCQ --> NCQ_ADDR["Set NCQ Memory Addresses"]
    end
```

Sources: [src/exec/Host_System.cpp:114-130]()

For NVMe interfaces, the system creates individual streams for each I/O flow with their respective queue pair information. For SATA interfaces, it configures the NCQ addresses for command queuing.

## Validation and Error Handling

The host interface infrastructure includes comprehensive validation to ensure proper configuration:

| Component | Validation Check | Error Condition |
|-----------|------------------|-----------------|
| I/O Flows | `IO_flows.size() == 0` | No I/O flows configured |
| PCIe Root Complex | `PCIe_root_complex == NULL` | Root complex not initialized |
| PCIe Link | `Link == NULL` | PCIe link not initialized |
| PCIe Switch | `PCIe_switch == NULL` | Switch not initialized |
| SSD Connection | `!PCIe_switch->Is_ssd_connected()` | No SSD device connected |

Sources: [src/exec/Host_System.cpp:141-158]()

The validation ensures that all critical infrastructure components are properly initialized and that at least one SSD device is connected to the system before simulation begins.

---

# Page: SSD Device

# SSD Device

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ssd/FTL.cpp](src/ssd/FTL.cpp)
- [src/ssd/Host_Interface_NVMe.cpp](src/ssd/Host_Interface_NVMe.cpp)
- [src/ssd/Host_Interface_SATA.cpp](src/ssd/Host_Interface_SATA.cpp)
- [src/utils/Workload_Statistics.h](src/utils/Workload_Statistics.h)

</details>



## Purpose and Scope

This document covers the SSD Device subsystem of MQSim, which simulates the internal architecture and operation of a Solid State Drive. The SSD Device handles all aspects of flash storage management from host interface protocols to physical flash memory operations.

The SSD Device encompasses host interface processing (NVMe/SATA), firmware-level operations including the Flash Translation Layer (FTL), data caching, address mapping, garbage collection, and physical flash memory simulation. For host system simulation and I/O workload generation, see [Host System](#4). For configuration of SSD parameters, see [Device Configuration](#3.2).

## Overall Architecture

The SSD Device implements a layered architecture that mirrors real SSD internal design, with each layer handling specific aspects of storage operations.

### SSD Device Component Architecture

```mermaid
graph TB
    subgraph "Host Interface Layer"
        HI_NVME["Host_Interface_NVMe"]
        HI_SATA["Host_Interface_SATA"]
        ISM_NVME["Input_Stream_Manager_NVMe"]
        ISM_SATA["Input_Stream_Manager_SATA"]
        RFU_NVME["Request_Fetch_Unit_NVMe"]
        RFU_SATA["Request_Fetch_Unit_SATA"]
    end
    
    subgraph "Firmware Layer"
        FTL["FTL (NVM_Firmware)"]
        CACHE["Data_Cache_Manager_Base"]
        AMU["Address_Mapping_Unit"]
        GC["GC_and_WL_Unit"]
        BM["BlockManager"]
    end
    
    subgraph "Transaction Layer"
        TSU["Transaction_Scheduling_Unit"]
        NVMTXN["NVM_Transaction_Flash_RD/WR"]
    end
    
    subgraph "Physical Layer"
        PHY["NVM_PHY_ONFI_NVDDR2"]
        FLASH["Flash Memory Array"]
    end
    
    HI_NVME --> ISM_NVME
    HI_NVME --> RFU_NVME
    HI_SATA --> ISM_SATA
    HI_SATA --> RFU_SATA
    
    ISM_NVME --> FTL
    ISM_SATA --> FTL
    RFU_NVME --> FTL
    RFU_SATA --> FTL
    
    FTL --> CACHE
    FTL --> AMU
    FTL --> GC
    FTL --> BM
    
    CACHE --> TSU
    AMU --> TSU
    GC --> TSU
    BM --> TSU
    
    TSU --> NVMTXN
    NVMTXN --> PHY
    PHY --> FLASH
```

Sources: [src/ssd/FTL.cpp:16-46](), [src/ssd/Host_Interface_NVMe.cpp:9-478](), [src/ssd/Host_Interface_SATA.cpp:1-362]()

### SSD Device Class Hierarchy

```mermaid
graph TB
    HIB["Host_Interface_Base"]
    NVMF["NVM_Firmware"]
    ISM_BASE["Input_Stream_Manager_Base"]
    RFU_BASE["Request_Fetch_Unit_Base"]
    
    HIB --> HI_NVME["Host_Interface_NVMe"]
    HIB --> HI_SATA["Host_Interface_SATA"]
    
    NVMF --> FTL_IMPL["FTL"]
    
    ISM_BASE --> ISM_NVME_IMPL["Input_Stream_Manager_NVMe"]
    ISM_BASE --> ISM_SATA_IMPL["Input_Stream_Manager_SATA"]
    
    RFU_BASE --> RFU_NVME_IMPL["Request_Fetch_Unit_NVMe"]
    RFU_BASE --> RFU_SATA_IMPL["Request_Fetch_Unit_SATA"]
    
    HI_NVME --> ISM_NVME_IMPL
    HI_NVME --> RFU_NVME_IMPL
    HI_SATA --> ISM_SATA_IMPL
    HI_SATA --> RFU_SATA_IMPL
    
    FTL_IMPL --> CACHE_MGR["Data_Cache_Manager_Base"]
    FTL_IMPL --> ADDR_MAP["Address_Mapping_Unit"]
    FTL_IMPL --> GC_WL["GC_and_WL_Unit"]
    FTL_IMPL --> BLK_MGR["BlockManager"]
```

Sources: [src/ssd/FTL.cpp:16-26](), [src/ssd/Host_Interface_NVMe.cpp:379-385](), [src/ssd/Host_Interface_SATA.cpp:286-292]()

## Host Interface Layer

The Host Interface Layer implements protocol-specific communication with the host system, supporting both NVMe and SATA interfaces. Each interface manages I/O streams, request processing, and data transfers.

### NVMe Interface Implementation

The `Host_Interface_NVMe` class provides NVMe 1.3 protocol support with multiple submission and completion queue management.

| Component | Class | Responsibility |
|-----------|-------|----------------|
| Host Interface | `Host_Interface_NVMe` | Main NVMe controller implementation |
| Stream Manager | `Input_Stream_Manager_NVMe` | Manages multiple I/O streams and queues |
| Request Processor | `Request_Fetch_Unit_NVMe` | Handles DMA operations and request fetching |
| Stream Context | `Input_Stream_NVMe` | Per-stream state and queue management |

Key parameters include `submission_queue_depth`, `completion_queue_depth`, and `queue_fetch_size` which control queue sizing and request batching behavior.

Sources: [src/ssd/Host_Interface_NVMe.cpp:379-421](), [src/ssd/Host_Interface_NVMe.cpp:17-168]()

### SATA Interface Implementation

The `Host_Interface_SATA` class implements SATA with NCQ (Native Command Queuing) support, providing a single-stream interface optimized for SATA workloads.

| Component | Class | Responsibility |
|-----------|-------|----------------|
| Host Interface | `Host_Interface_SATA` | Main SATA controller with NCQ |
| Stream Manager | `Input_Stream_Manager_SATA` | Single-stream SATA request management |
| Request Processor | `Request_Fetch_Unit_SATA` | SATA-specific DMA and queuing |

The SATA implementation uses a fixed `SATA_STREAM_ID` and `ncq_depth` parameter for queue management.

Sources: [src/ssd/Host_Interface_SATA.cpp:286-362](), [src/ssd/Host_Interface_SATA.cpp:15-126]()

### Request Segmentation Process

Both interfaces segment user requests into flash transactions based on page boundaries:

```mermaid
graph LR
    USER_REQ["User_Request<br/>(Start_LBA, SizeInSectors)"]
    SEG_PROC["segment_user_request()"]
    FLASH_TXN["NVM_Transaction_Flash_RD/WR<br/>(LPA, access_bitmap)"]
    
    USER_REQ --> SEG_PROC
    SEG_PROC --> FLASH_TXN
    
    subgraph "Segmentation Logic"
        PAGE_ALIGN["Page Alignment Check"]
        LPA_CALC["LPA = internal_lsa / sectors_per_page"]
        BITMAP_GEN["access_status_bitmap generation"]
    end
    
    SEG_PROC --> PAGE_ALIGN
    PAGE_ALIGN --> LPA_CALC
    LPA_CALC --> BITMAP_GEN
```

Sources: [src/ssd/Host_Interface_NVMe.cpp:170-216](), [src/ssd/Host_Interface_SATA.cpp:128-169]()

## Flash Translation Layer

The `FTL` class serves as the central firmware coordinator, inheriting from `NVM_Firmware` and managing all major SSD subsystems including caching, address mapping, garbage collection, and block management.

### FTL Architecture and Dependencies

```mermaid
graph TB
    FTL_CORE["FTL<br/>(NVM_Firmware)"]
    
    subgraph "Required Components"
        CACHE["Data_cache_manager<br/>(Data_Cache_Manager_Base*)"]
        AMU["Address_Mapping_Unit*"]
        BM["BlockManager*"]
        GCWL["GC_and_WL_Unit*"]
    end
    
    subgraph "Configuration Parameters"
        GEOMETRY["Flash Geometry<br/>(channels, chips, dies, planes)"]
        TIMING["Flash Timing<br/>(read_latency, program_latency)"]
        PROVISION["over_provisioning_ratio"]
        ENDURANCE["max_allowed_block_erase_count"]
    end
    
    FTL_CORE --> CACHE
    FTL_CORE --> AMU
    FTL_CORE --> BM
    FTL_CORE --> GCWL
    
    GEOMETRY --> FTL_CORE
    TIMING --> FTL_CORE
    PROVISION --> FTL_CORE
    ENDURANCE --> FTL_CORE
```

Sources: [src/ssd/FTL.cpp:16-33](), [src/ssd/FTL.cpp:35-46]()

### Preconditioning Process

The FTL implements sophisticated preconditioning to establish steady-state flash memory conditions before simulation begins. This process analyzes workload characteristics and pre-populates flash pages according to predicted access patterns.

| Phase | Function | Purpose |
|-------|----------|---------|
| Workload Analysis | `Perform_precondition()` | Analyzes access patterns and calculates occupancy |
| Address Distribution | Hot/Cold Detection | Determines if workload has hot/cold access patterns |
| Block State Modeling | Steady-state PDF | Calculates probability distribution of valid pages per block |
| LPA Allocation | `Allocate_address_for_preconditioning()` | Assigns physical addresses to logical pages |
| CMT Warming | `Bring_to_CMT_for_preconditioning()` | Pre-loads frequently accessed mappings |

The preconditioning logic supports multiple access patterns:
- `RANDOM_UNIFORM`: Uniform random access across address space
- `RANDOM_HOTCOLD`: Hot/cold access patterns with configurable ratios  
- `STREAMING`: Sequential access patterns

Sources: [src/ssd/FTL.cpp:47-753](), [src/utils/Workload_Statistics.h:26-69]()

### Statistics and Reporting

The FTL maintains comprehensive statistics through the `Stats` namespace, tracking flash command execution, cache performance, and garbage collection metrics:

```mermaid
graph LR
    subgraph "Flash Command Stats"
        READ_CMD["IssuedReadCMD"]
        PROG_CMD["IssuedProgramCMD"]
        ERASE_CMD["IssuedEraseCMD"]
        MULTIPLANE["Multiplane Operations"]
    end
    
    subgraph "Cache Stats"
        CMT_HITS["CMT_hits"]
        CMT_MISS["CMT_miss"]
        READ_HITS["readTR_CMT_hits"]
        WRITE_HITS["writeTR_CMT_hits"]
    end
    
    subgraph "GC Stats"
        GC_EXEC["Total_gc_executions"]
        GC_MOVES["Total_page_movements_for_gc"]
        WL_EXEC["Total_wl_executions"]
        WL_MOVES["Total_page_movements_for_wl"]
    end
    
    FTL_STATS["FTL Statistics<br/>Report_results_in_XML()"]
    
    READ_CMD --> FTL_STATS
    PROG_CMD --> FTL_STATS
    ERASE_CMD --> FTL_STATS
    CMT_HITS --> FTL_STATS
    GC_EXEC --> FTL_STATS
```

Sources: [src/ssd/FTL.cpp:755-889]()

## Transaction Processing

Flash transactions are the fundamental units of operation between the firmware layer and physical flash memory. The system creates specific transaction types for different operations.

### Transaction Types and Flow

```mermaid
graph TB
    USER_REQ["User_Request"]
    
    subgraph "Transaction Creation"
        READ_TXN["NVM_Transaction_Flash_RD"]
        WRITE_TXN["NVM_Transaction_Flash_WR"]
    end
    
    subgraph "Transaction Properties"
        SRC_TYPE["Transaction_Source_Type"]
        STREAM_ID["stream_id"]
        LPA["Logical Page Address"]
        PPA["Physical Page Address"]
        PRIORITY["Priority_class"]
        ACCESS_BITMAP["access_status_bitmap"]
    end
    
    subgraph "Scheduling"
        TSU["Transaction_Scheduling_Unit"]
        TXN_QUEUE["Transaction Queues"]
    end
    
    USER_REQ --> READ_TXN
    USER_REQ --> WRITE_TXN
    
    READ_TXN --> SRC_TYPE
    WRITE_TXN --> SRC_TYPE
    SRC_TYPE --> STREAM_ID
    STREAM_ID --> LPA
    LPA --> ACCESS_BITMAP
    
    READ_TXN --> TSU
    WRITE_TXN --> TSU
    TSU --> TXN_QUEUE
```

Transaction creation occurs during request segmentation, where each transaction represents a single page-aligned operation with specific access patterns encoded in the `access_status_bitmap`.

Sources: [src/ssd/Host_Interface_NVMe.cpp:200-211](), [src/ssd/Host_Interface_SATA.cpp:155-164]()

## Physical Layer Integration

The SSD Device interfaces with the physical layer through the Transaction Scheduling Unit (TSU), which manages the execution of flash operations on the underlying `NVM_PHY_ONFI_NVDDR2` implementation.

### Flash Memory Hierarchy

The physical flash organization follows standard NAND flash hierarchy:

| Level | Parameter | Description |
|-------|-----------|-------------|
| Channel | `channel_no` | Independent flash channels |
| Chip | `chip_no_per_channel` | Flash chips per channel |
| Die | `die_no_per_chip` | Dies per chip |
| Plane | `plane_no_per_die` | Planes per die |
| Block | `block_no_per_plane` | Erasable blocks per plane |
| Page | `page_no_per_block` | Programmable pages per block |

This hierarchy is configured during FTL initialization and used throughout the system for address translation and resource management.

Sources: [src/ssd/FTL.cpp:16-28]()

## Data Flow Summary

The complete data flow through the SSD Device follows this path:

1. **Host Interface**: Receives user requests via NVMe/SATA protocols
2. **Request Processing**: Segments requests into page-aligned transactions
3. **FTL Coordination**: Routes transactions through cache, mapping, and scheduling
4. **Transaction Execution**: Executes flash operations via physical layer
5. **Completion**: Returns results through completion queues to host

This architecture provides accurate simulation of real SSD behavior including protocol overhead, firmware complexity, and flash memory characteristics.

Sources: [src/ssd/FTL.cpp:1-909](), [src/ssd/Host_Interface_NVMe.cpp:1-478](), [src/ssd/Host_Interface_SATA.cpp:1-362]()

---

# Page: Host Interface Layer

# Host Interface Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ssd/Host_Interface_NVMe.cpp](src/ssd/Host_Interface_NVMe.cpp)
- [src/ssd/Host_Interface_SATA.cpp](src/ssd/Host_Interface_SATA.cpp)
- [src/utils/Workload_Statistics.h](src/utils/Workload_Statistics.h)

</details>



The Host Interface Layer implements the communication protocols between the host system and SSD device, providing both NVMe and SATA protocol support. This layer handles command parsing, queue management, DMA operations, and completion notification according to storage protocol specifications.

For physical host-to-device communication infrastructure, see [Host Interface Infrastructure](#4.2). For I/O flow generation and management on the host side, see [I/O Flow Management](#4.1).

## Architecture Overview

The Host Interface Layer follows a modular design with protocol-specific implementations sharing common abstractions. Each protocol implementation consists of three main components: stream management, request fetching, and the main interface controller.

```mermaid
graph TB
    subgraph "Host Interface Layer"
        HIB["Host_Interface_Base<br/>(Abstract Base)"]
        
        subgraph "NVMe Implementation"
            HIN["Host_Interface_NVMe"]
            ISMN["Input_Stream_Manager_NVMe"]
            RFUN["Request_Fetch_Unit_NVMe"]
            ISN["Input_Stream_NVMe[]"]
        end
        
        subgraph "SATA Implementation"
            HIS["Host_Interface_SATA"]
            ISMS["Input_Stream_Manager_SATA"]
            RFUS["Request_Fetch_Unit_SATA"]
            ISS["Input_Stream_SATA"]
        end
    end
    
    subgraph "External Dependencies"
        CACHE["Data_Cache_Manager_Base"]
        FTL["Flash Translation Layer"]
        HOST["Host System"]
    end
    
    HIB --> HIN
    HIB --> HIS
    HIN --> ISMN
    HIN --> RFUN
    ISMN --> ISN
    HIS --> ISMS
    HIS --> RFUS
    ISMS --> ISS
    
    HIN --> CACHE
    HIS --> CACHE
    CACHE --> FTL
    HOST --> HIN
    HOST --> HIS
```

Sources: [src/ssd/Host_Interface_NVMe.cpp:379-386](), [src/ssd/Host_Interface_SATA.cpp:286-292]()

## Protocol-Specific Components

### NVMe Implementation

The NVMe implementation supports multiple I/O streams with independent submission and completion queues, implementing the NVMe specification's queue-based architecture.

```mermaid
graph TB
    subgraph "NVMe Host Interface Components"
        HIN["Host_Interface_NVMe"]
        ISMN["Input_Stream_Manager_NVMe"]
        RFUN["Request_Fetch_Unit_NVMe"]
        
        subgraph "Per-Stream Components"
            ISN1["Input_Stream_NVMe[0]"]
            ISN2["Input_Stream_NVMe[1]"]
            ISNn["Input_Stream_NVMe[n]"]
        end
        
        subgraph "Queue Management"
            SQ["Submission Queues"]
            CQ["Completion Queues"]
        end
        
        subgraph "DMA Operations"
            DMA_REQ["DMA_Req_Item[]"]
            PCIe_MSG["PCIe Messages"]
        end
    end
    
    HIN --> ISMN
    HIN --> RFUN
    ISMN --> ISN1
    ISMN --> ISN2
    ISMN --> ISNn
    
    ISN1 --> SQ
    ISN2 --> SQ
    ISNn --> SQ
    
    RFUN --> CQ
    RFUN --> DMA_REQ
    DMA_REQ --> PCIe_MSG
```

#### Key NVMe Classes

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `Host_Interface_NVMe` | Main NVMe controller | `Create_new_stream()`, `Validate_simulation_config()` |
| `Input_Stream_Manager_NVMe` | Manages multiple I/O streams | `Handle_new_arrived_request()`, `Handle_serviced_request()` |
| `Request_Fetch_Unit_NVMe` | Handles DMA and completions | `Fetch_next_request()`, `Send_completion_queue_element()` |
| `Input_Stream_NVMe` | Individual stream state | Queue pointers, request lists, statistics |

Sources: [src/ssd/Host_Interface_NVMe.cpp:17-19](), [src/ssd/Host_Interface_NVMe.cpp:379-386](), [src/ssd/Host_Interface_NVMe.cpp:218]()

### SATA Implementation

The SATA implementation provides a single-stream interface with NCQ (Native Command Queuing) support, following SATA protocol specifications.

```mermaid
graph TB
    subgraph "SATA Host Interface Components"
        HIS["Host_Interface_SATA"]
        ISMS["Input_Stream_Manager_SATA"]
        RFUS["Request_Fetch_Unit_SATA"]
        
        subgraph "Single Stream"
            ISS["Input_Stream_SATA<br/>(SATA_STREAM_ID=0)"]
        end
        
        subgraph "NCQ Management"
            NCQ_SQ["NCQ Submission Queue"]
            NCQ_CQ["NCQ Completion Queue"]
            NCQ_DEPTH["NCQ Depth Limit"]
        end
    end
    
    HIS --> ISMS
    HIS --> RFUS
    ISMS --> ISS
    
    ISS --> NCQ_SQ
    ISS --> NCQ_CQ
    NCQ_DEPTH --> NCQ_SQ
    NCQ_DEPTH --> NCQ_CQ
```

#### Key SATA Classes

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `Host_Interface_SATA` | Main SATA controller | `Set_ncq_address()`, `Get_ncq_depth()` |
| `Input_Stream_Manager_SATA` | Single stream management | `Handle_new_arrived_request()`, `segment_user_request()` |
| `Request_Fetch_Unit_SATA` | NCQ request handling | `Fetch_next_request()`, `Send_completion_queue_element()` |
| `Input_Stream_SATA` | SATA stream state | NCQ queue management, address ranges |

Sources: [src/ssd/Host_Interface_SATA.cpp:286-292](), [src/ssd/Host_Interface_SATA.cpp:15-24](), [src/ssd/Host_Interface_SATA.cpp:171-172]()

## Request Processing Pipeline

The host interface implements a consistent request processing pipeline across both protocols, handling the complete lifecycle from command arrival to completion notification.

```mermaid
sequenceDiagram
    participant Host as "Host System"
    participant HI as "Host_Interface"
    participant RFU as "Request_Fetch_Unit"
    participant ISM as "Input_Stream_Manager"
    participant Cache as "Data_Cache_Manager"
    
    Host->>HI: "Queue tail pointer update"
    HI->>RFU: "Fetch_next_request(stream_id)"
    RFU->>Host: "DMA read (queue entry)"
    Host-->>RFU: "Command data"
    
    RFU->>RFU: "Parse command (READ/WRITE)"
    RFU->>ISM: "Handle_new_arrived_request()"
    
    alt Write Request
        ISM->>RFU: "Fetch_write_data()"
        RFU->>Host: "DMA read (data)"
        Host-->>RFU: "Write data payload"
        RFU->>ISM: "Handle_arrived_write_data()"
    end
    
    ISM->>ISM: "segment_user_request()"
    ISM->>Cache: "broadcast_user_request_arrival_signal()"
    
    Note over Cache: Process request through cache and FTL
    
    Cache-->>ISM: "Request completed"
    ISM->>ISM: "Handle_serviced_request()"
    
    alt Read Request
        ISM->>RFU: "Send_read_data()"
        RFU->>Host: "DMA write (read data)"
    end
    
    ISM->>RFU: "Send_completion_queue_element()"
    RFU->>Host: "DMA write (completion)"
```

### Request Segmentation

Both protocols implement request segmentation to align user requests with page boundaries in the flash memory system.

```mermaid
graph LR
    subgraph "User Request"
        USER_REQ["User_Request<br/>Start_LBA: 1000<br/>Size: 12 sectors"]
    end
    
    subgraph "Segmentation Process"
        SEG_FUNC["segment_user_request()"]
        PAGE_ALIGN["Align to sectors_per_page"]
    end
    
    subgraph "Flash Transactions"
        TXN1["NVM_Transaction_Flash_RD/WR<br/>LPA: 125, Size: 4 sectors"]
        TXN2["NVM_Transaction_Flash_RD/WR<br/>LPA: 126, Size: 8 sectors"]
    end
    
    USER_REQ --> SEG_FUNC
    SEG_FUNC --> PAGE_ALIGN
    PAGE_ALIGN --> TXN1
    PAGE_ALIGN --> TXN2
```

Sources: [src/ssd/Host_Interface_NVMe.cpp:170-216](), [src/ssd/Host_Interface_SATA.cpp:128-169]()

## Queue Management

### NVMe Queue Operations

NVMe implements separate submission and completion queues for each stream with circular buffer management and configurable depth.

| Register Address | Purpose | Handler Method |
|------------------|---------|----------------|
| `SUBMISSION_QUEUE_REGISTER_1` | Stream 0 SQ tail | `Submission_queue_tail_pointer_update()` |
| `COMPLETION_QUEUE_REGISTER_1` | Stream 0 CQ head | `Completion_queue_head_pointer_update()` |
| `SUBMISSION_QUEUE_REGISTER_2-8` | Streams 1-7 SQ | Same pattern for multiple streams |

The queue fetch mechanism limits outstanding requests per stream using the `Queue_fetch_size` parameter:

```mermaid
graph TD
    subgraph "Queue Fetch Logic"
        TAIL_UPDATE["Submission tail pointer update"]
        CHECK_LIMIT["On_the_fly_requests < Queue_fetch_size?"]
        FETCH_REQ["Fetch_next_request()"]
        UPDATE_HEAD["Increment submission_head"]
        CIRCULAR["Wrap if head == queue_size"]
    end
    
    TAIL_UPDATE --> CHECK_LIMIT
    CHECK_LIMIT -->|Yes| FETCH_REQ
    CHECK_LIMIT -->|No| END_WAIT["Wait for completion"]
    FETCH_REQ --> UPDATE_HEAD
    UPDATE_HEAD --> CIRCULAR
```

Sources: [src/ssd/Host_Interface_NVMe.cpp:40-54](), [src/ssd/Host_Interface_NVMe.cpp:220-277]()

### SATA NCQ Management

SATA uses a single queue pair with NCQ depth limiting, implementing the SATA NCQ protocol.

| Register Address | Purpose |
|------------------|---------|
| `NCQ_SUBMISSION_REGISTER` | NCQ submission queue tail |
| `NCQ_COMPLETION_REGISTER` | NCQ completion queue head |

Sources: [src/ssd/Host_Interface_SATA.cpp:174-189](), [src/ssd/Host_Interface_SATA.cpp:32-41]()

## DMA Operations and Protocol Handling

The request fetch units handle DMA operations and protocol-specific message processing through a unified interface.

### DMA Request Types

```mermaid
graph TB
    subgraph "DMA Request Processing"
        DMA_ITEM["DMA_Req_Item"]
        REQ_INFO["DMA_Req_Type::REQUEST_INFO"]
        WRITE_DATA["DMA_Req_Type::WRITE_DATA"]
        
        subgraph "NVMe Command Processing"
            NVME_READ["NVME_READ_OPCODE"]
            NVME_WRITE["NVME_WRITE_OPCODE"]
            SQE["Submission_Queue_Entry"]
        end
        
        subgraph "SATA Command Processing"
            SATA_READ["SATA_READ_OPCODE"]
            SATA_WRITE["SATA_WRITE_OPCODE"]
        end
    end
    
    DMA_ITEM --> REQ_INFO
    DMA_ITEM --> WRITE_DATA
    
    REQ_INFO --> SQE
    SQE --> NVME_READ
    SQE --> NVME_WRITE
    SQE --> SATA_READ
    SQE --> SATA_WRITE
```

### Completion Processing

Both protocols implement phase tag management for completion queue entries:

```cpp
// Phase tag inversion logic
if (number_of_sent_cqe % completion_queue_size == 0) {
    if (current_phase == 0xffff) {
        current_phase = 0xfffe;
    } else {
        current_phase = 0xffff;
    }
}
```

Sources: [src/ssd/Host_Interface_NVMe.cpp:279-323](), [src/ssd/Host_Interface_NVMe.cpp:348-371](), [src/ssd/Host_Interface_SATA.cpp:191-235]()

## Statistics Collection

The host interface collects detailed performance statistics per stream, tracking transaction timing and throughput metrics.

### Available Metrics

| Metric Category | NVMe Streams | SATA Stream |
|----------------|--------------|-------------|
| Read Transaction Turnaround Time | Per stream (0-n) | Single stream |
| Write Transaction Turnaround Time | Per stream (0-n) | Single stream |
| Transaction Execution Time | Per stream (0-n) | Single stream |
| Transaction Transfer Time | Per stream (0-n) | Single stream |
| Transaction Waiting Time | Per stream (0-n) | Single stream |

The statistics are reported in XML format through the `Report_results_in_XML()` method, providing detailed performance analysis capabilities for research and optimization studies.

Sources: [src/ssd/Host_Interface_NVMe.cpp:423-477](), [src/ssd/Host_Interface_SATA.cpp:314-356]()

---

# Page: Flash Translation Layer

# Flash Translation Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ssd/FTL.cpp](src/ssd/FTL.cpp)

</details>



The Flash Translation Layer (FTL) serves as the central firmware coordinator in MQSim's SSD simulation, managing the translation between host logical addresses and physical flash addresses while coordinating preconditioning, caching, garbage collection, and wear leveling operations. For details about specific address mapping algorithms, see [Address Mapping](#5.3). For cache management policies, see [Data Cache Management](#5.4). For garbage collection strategies, see [Garbage Collection and Wear Leveling](#5.5).

## FTL Architecture and Coordination

The `FTL` class acts as the main orchestrator that coordinates between multiple SSD subsystems. It inherits from `NVM_Firmware` and manages the interaction between caching, address mapping, garbage collection, and block management units.

```mermaid
graph TB
    subgraph "FTL Core"
        FTL["FTL<br/>(NVM_Firmware)"]
    end
    
    subgraph "Managed Components"
        DCM["Data_Cache_Manager_Base<br/>data_cache_manager"]
        AMU["Address_Mapping_Unit"]
        BM["BlockManager"]
        GCWL["GC_and_WL_Unit"]
    end
    
    subgraph "FTL Operations"
        PRECOND["Perform_precondition()"]
        VALIDATE["Validate_simulation_config()"]
        CONVERT["Convert_host_logical_address_to_device_address()"]
        BITMAP["Find_NVM_subunit_access_bitmap()"]
    end
    
    FTL --> DCM
    FTL --> AMU
    FTL --> BM
    FTL --> GCWL
    
    FTL --> PRECOND
    FTL --> VALIDATE
    FTL --> CONVERT
    FTL --> BITMAP
    
    PRECOND --> AMU
    PRECOND --> GCWL
```

Sources: [src/ssd/FTL.cpp:16-28](), [src/ssd/FTL.cpp:35-46]()

The FTL constructor initializes all flash memory parameters including channel count, chip organization, timing parameters, and over-provisioning ratio. It also initializes the statistics collection system for tracking flash operations.

| Parameter | Description | Code Reference |
|-----------|-------------|----------------|
| `channel_no` | Number of flash channels | [src/ssd/FTL.cpp:17]() |
| `chip_no_per_channel` | Chips per channel | [src/ssd/FTL.cpp:17]() |
| `die_no_per_chip` | Dies per chip | [src/ssd/FTL.cpp:17]() |
| `plane_no_per_die` | Planes per die | [src/ssd/FTL.cpp:17]() |
| `block_no_per_plane` | Blocks per plane | [src/ssd/FTL.cpp:18]() |
| `page_no_per_block` | Pages per block | [src/ssd/FTL.cpp:18]() |
| `over_provisioning_ratio` | Over-provisioning ratio | [src/ssd/FTL.cpp:20]() |

Sources: [src/ssd/FTL.cpp:16-28]()

## Component Validation

The FTL validates that all required subsystem components are properly initialized before simulation begins:

```mermaid
graph LR
    VALIDATE["Validate_simulation_config()"] --> DCM_CHECK{"Data_cache_manager<br/>!= NULL?"}
    DCM_CHECK -->|No| ERROR1["logic_error:<br/>cache manager not set"]
    DCM_CHECK -->|Yes| AMU_CHECK{"Address_Mapping_Unit<br/>!= NULL?"}
    AMU_CHECK -->|No| ERROR2["logic_error:<br/>mapping module not set"]
    AMU_CHECK -->|Yes| BM_CHECK{"BlockManager<br/>!= NULL?"}
    BM_CHECK -->|No| ERROR3["logic_error:<br/>block manager not set"]
    BM_CHECK -->|Yes| GC_CHECK{"GC_and_WL_Unit<br/>!= NULL?"}
    GC_CHECK -->|No| ERROR4["logic_error:<br/>garbage collector not set"]
    GC_CHECK -->|Yes| SUCCESS["Validation Complete"]
```

Sources: [src/ssd/FTL.cpp:35-46]()

## Preconditioning System

The FTL's preconditioning system establishes steady-state conditions before simulation begins by analyzing workload patterns and distributing logical page addresses (LPAs) across the flash memory according to predicted access patterns.

```mermaid
graph TB
    START["Perform_precondition()"] --> STORE["Address_Mapping_Unit-><br/>Store_mapping_table_on_flash_at_start()"]
    STORE --> ANALYZE["Analyze Workload Statistics"]
    
    ANALYZE --> WORKLOAD_TYPE{"Workload Type?"}
    WORKLOAD_TYPE -->|SYNTHETIC| SYNTH_FLOW["Synthetic Workload Processing"]
    WORKLOAD_TYPE -->|TRACE_BASED| TRACE_FLOW["Trace-based Workload Processing"]
    
    SYNTH_FLOW --> ADDR_DIST["Determine Address Distribution:<br/>RANDOM_UNIFORM, RANDOM_HOTCOLD, STREAMING"]
    TRACE_FLOW --> TRACE_ANALYSIS["Analyze Read/Write Patterns<br/>Detect Hot/Cold Regions"]
    
    ADDR_DIST --> GEN_LPAS["Generate LPA Set for Preconditioning"]
    TRACE_ANALYSIS --> GEN_LPAS
    
    GEN_LPAS --> STEADY_STATE["Calculate Steady-state Block<br/>Status Probability Distribution"]
    STEADY_STATE --> ALLOCATE["Address_Mapping_Unit-><br/>Allocate_address_for_preconditioning()"]
    ALLOCATE --> CMT_WARMUP["Warm up CMT Based on<br/>Access Patterns"]
```

Sources: [src/ssd/FTL.cpp:47-753]()

### Workload Analysis and LPA Generation

For synthetic workloads, the FTL generates LPAs based on configured address distribution patterns:

- **Random Uniform**: Uniformly distributed addresses across the working set [src/ssd/FTL.cpp:168-186]()
- **Random Hot/Cold**: Concentrated access on a small hot region [src/ssd/FTL.cpp:127-147]()
- **Streaming**: Sequential access patterns [src/ssd/FTL.cpp:149-166]()

For trace-based workloads, the system analyzes actual access patterns to determine if the workload exhibits hot/cold characteristics [src/ssd/FTL.cpp:354-393]().

### Steady-State Block Distribution

The FTL calculates the probability distribution of valid pages per block in steady-state based on the garbage collection policy and access patterns. This uses mathematical models from research literature:

| GC Policy | Model Source | Code Reference |
|-----------|--------------|----------------|
| `GREEDY`, `FIFO` | Van Houdt SIGMETRICS 2013 | [src/ssd/FTL.cpp:440-447]() |
| `RGA` | Van Houdt SIGMETRICS 2013 | [src/ssd/FTL.cpp:449-455]() |
| `RANDOM`, `RANDOM_P` | Van Houdt SIGMETRICS 2013 | [src/ssd/FTL.cpp:457-469]() |
| `RANDOM_PP` | Van Houdt SIGMETRICS 2013 | [src/ssd/FTL.cpp:471-498]() |

Sources: [src/ssd/FTL.cpp:431-616]()

## Address Translation

The FTL provides fundamental address translation between host logical addresses (LHA) and device logical page addresses (LPA):

```mermaid
graph LR
    LHA["Host Logical Address<br/>(LHA)"] --> CONVERT["Convert_host_logical_address_to_device_address()"]
    CONVERT --> LPA["Logical Page Address<br/>(LPA)"]
    
    LHA2["Host Logical Address<br/>(LHA)"] --> BITMAP["Find_NVM_subunit_access_bitmap()"]
    BITMAP --> PAGE_BITMAP["page_status_type<br/>(access bitmap)"]
    
    subgraph "Conversion Logic"
        CONVERT --> DIVIDE["lha / page_size_in_sectors"]
        BITMAP --> SHIFT["Bit shift based on<br/>lha % page_size_in_sectors"]
    end
```

Sources: [src/ssd/FTL.cpp:899-907]()

The conversion from LHA to LPA divides the host address by the page size in sectors, while the access bitmap function creates a bitmask indicating which sectors within a page are accessed.

## Statistics and Reporting

The FTL tracks comprehensive statistics about flash operations and reports them in XML format:

| Statistic Category | Examples | Code Reference |
|-------------------|----------|----------------|
| Flash Commands | `IssuedReadCMD`, `IssuedProgramCMD`, `IssuedEraseCMD` | [src/ssd/FTL.cpp:760-818]() |
| Address Mapping | `CMT_hits`, `CMT_miss`, `Total_flash_reads_for_mapping` | [src/ssd/FTL.cpp:836-870]() |
| Garbage Collection | `Total_gc_executions`, `Average_Page_Movement_For_GC` | [src/ssd/FTL.cpp:872-878]() |
| Wear Leveling | `Total_wl_executions`, `Average_Page_Movement_For_WL` | [src/ssd/FTL.cpp:880-886]() |

Sources: [src/ssd/FTL.cpp:755-889]()

The statistics are initialized during FTL construction and cleared during destruction using the `Stats` namespace functions.

Sources: [src/ssd/FTL.cpp:27](), [src/ssd/FTL.cpp:32]()

---

# Page: Address Mapping

# Address Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ssd/Address_Mapping_Unit_Page_Level.cpp](src/ssd/Address_Mapping_Unit_Page_Level.cpp)
- [src/ssd/Address_Mapping_Unit_Page_Level.h](src/ssd/Address_Mapping_Unit_Page_Level.h)

</details>



## Purpose and Scope

The Address Mapping subsystem implements logical-to-physical address translation for SSD simulation in MQSim. It provides page-level mapping functionality that translates Logical Page Addresses (LPAs) from host I/O requests into Physical Page Addresses (PPAs) in the flash memory array. The system implements a cached mapping table approach based on the DFTL (Demand-based Flash Translation Layer) algorithm, storing the complete mapping table on flash memory while caching frequently accessed entries in DRAM.

For information about flash block management and page allocation within blocks, see [Flash Block Management](#5.6). For garbage collection operations that interact with address mapping, see [Garbage Collection and Wear Leveling](#5.5).

## System Architecture

The Address Mapping subsystem operates as a critical component within the Flash Translation Layer, coordinating between the host interface and physical flash operations. The system supports multiple concurrent I/O streams, each with isolated address mapping domains to prevent interference.

```mermaid
graph TB
    subgraph "Host Interface Layer"
        HIL["Host Interface Layer"]
    end
    
    subgraph "Address Mapping Subsystem"
        AMU["Address_Mapping_Unit_Page_Level"]
        
        subgraph "Per-Stream Domains"
            AMD1["AddressMappingDomain[0]"]
            AMD2["AddressMappingDomain[1]"]
            AMDN["AddressMappingDomain[n]"]
        end
        
        subgraph "Shared CMT"
            CMT["Cached_Mapping_Table"]
        end
        
        subgraph "Flash-Based Storage"
            GMT["GlobalMappingTable[]"]
            GTD["GlobalTranslationDirectory[]"]
        end
    end
    
    subgraph "Physical Layer"
        FBM["Flash_Block_Manager_Base"]
        PHY["NVM_PHY_ONFI"]
    end
    
    HIL --> AMU
    AMU --> AMD1
    AMU --> AMD2
    AMU --> AMDN
    AMD1 --> CMT
    AMD2 --> CMT
    AMDN --> CMT
    AMD1 --> GMT
    AMD1 --> GTD
    AMU --> FBM
    AMU --> PHY
```

**Address Mapping Architecture Overview**

Sources: [src/ssd/Address_Mapping_Unit_Page_Level.h:131-143](), [src/ssd/Address_Mapping_Unit_Page_Level.cpp:291-394]()

## Core Components

### Address_Mapping_Unit_Page_Level Class

The `Address_Mapping_Unit_Page_Level` class serves as the main coordinator for address mapping operations. It inherits from `Address_Mapping_Unit_Base` and manages multiple address mapping domains, each corresponding to a concurrent I/O stream.

| Component | Type | Description |
|-----------|------|-------------|
| `domains` | `AddressMappingDomain**` | Array of address mapping domains, one per stream |
| `cmt_capacity` | `unsigned int` | Total capacity of the cached mapping table |
| `CMT_entry_size` | `unsigned int` | Size in bytes of each CMT entry |
| `GTD_entry_size` | `unsigned int` | Size in bytes of each GTD entry |
| `no_of_translation_entries_per_page` | `unsigned int` | Number of mapping entries per translation page |

Sources: [src/ssd/Address_Mapping_Unit_Page_Level.h:171-188]()

### AddressMappingDomain Class

Each `AddressMappingDomain` represents an isolated address mapping space for a specific I/O stream. This isolation prevents garbage collection interference between streams and enables multi-stream SSD operation.

```mermaid
graph LR
    subgraph "AddressMappingDomain Structure"
        CMT["Cached_Mapping_Table* CMT"]
        GMT["GMTEntryType* GlobalMappingTable"]
        GTD["GTDEntryType* GlobalTranslationDirectory"]
        
        subgraph "Transaction Queues"
            UR["Waiting_unmapped_read_transactions"]
            UW["Waiting_unmapped_program_transactions"]
            AR["ArrivingMappingEntries"]
            DE["DepartingMappingEntries"]
        end
        
        subgraph "Barrier Management"
            LLPA["Locked_LPAs"]
            LMVPN["Locked_MVPNs"]
            RB["Read_transactions_behind_LPA_barrier"]
            WB["Write_transactions_behind_LPA_barrier"]
        end
        
        subgraph "Physical Layout"
            PAS["PlaneAllocationScheme"]
            CID["Channel_ids[]"]
            CHID["Chip_ids[]"]
            DID["Die_ids[]"]
            PID["Plane_ids[]"]
        end
    end
    
    GMT --> CMT
    GTD --> CMT
    CMT --> UR
    CMT --> UW
```

**AddressMappingDomain Internal Structure**

Sources: [src/ssd/Address_Mapping_Unit_Page_Level.h:73-129](), [src/ssd/Address_Mapping_Unit_Page_Level.cpp:167-222]()

### Data Structures

#### CMTSlotType
Represents an entry in the Cached Mapping Table with LRU management support:

```cpp
struct CMTSlotType {
    PPA_type PPA;                    // Physical page address
    unsigned long long WrittenStateBitmap;  // Sector write status
    bool Dirty;                      // Needs writeback to flash
    CMTEntryStatus Status;           // FREE, WAITING, or VALID
    std::list<...>::iterator listPtr; // LRU list pointer
    stream_id_type Stream_id;        // Owning stream identifier
};
```

#### GMTEntryType
Represents an entry in the Global Mapping Table stored on flash:

```cpp
struct GMTEntryType {
    PPA_type PPA;                    // Physical page address
    uint64_t WrittenStateBitmap;     // Sector write status
    data_timestamp_type TimeStamp;   // Last update timestamp
};
```

#### GTDEntryType
Maps Virtual Translation Page Numbers to Physical Translation Page Numbers:

```cpp
struct GTDEntryType {
    MPPN_type MPPN;                  // Meta-Physical Page Number
    data_timestamp_type TimeStamp;   // Last update timestamp
};
```

Sources: [src/ssd/Address_Mapping_Unit_Page_Level.h:19-42]()

## Address Translation Process

The address translation process converts logical page addresses (LPAs) from host requests into physical page addresses (PPAs) for flash operations. The system implements a demand-paged approach where mapping entries are loaded into the CMT as needed.

```mermaid
sequenceDiagram
    participant "Host Request" as HR
    participant "Address_Mapping_Unit_Page_Level" as AMU
    participant "AddressMappingDomain" as AMD
    participant "Cached_Mapping_Table" as CMT
    participant "Flash Storage" as FS
    
    HR->>AMU: "Translate_lpa_to_ppa_and_dispatch()"
    AMU->>AMU: "query_cmt(transaction)"
    AMU->>AMD: "Mapping_entry_accessible()"
    AMD->>CMT: "Exists(stream_id, lpa)"
    
    alt "CMT Hit"
        CMT-->>AMD: "true"
        AMD->>CMT: "Retrieve_ppa(stream_id, lpa)"
        CMT-->>AMD: "ppa"
        AMU->>AMU: "translate_lpa_to_ppa()"
    else "CMT Miss"
        CMT-->>AMD: "false"
        AMU->>AMU: "request_mapping_entry()"
        AMU->>FS: "generate_flash_read_request_for_mapping_data()"
        FS-->>AMU: "Translation data retrieved"
        AMU->>CMT: "Insert_new_mapping_info()"
    end
    
    AMU->>HR: "Physical address determined"
```

**Address Translation Sequence**

Sources: [src/ssd/Address_Mapping_Unit_Page_Level.cpp:480-508](), [src/ssd/Address_Mapping_Unit_Page_Level.cpp:510-579]()

### CMT Query Process

The `query_cmt()` function implements the core address translation logic:

1. **Cache Lookup**: Check if the LPA exists in the CMT
2. **Hit Processing**: If found, retrieve PPA and update LRU
3. **Miss Handling**: If not found, initiate flash read for mapping data
4. **Statistics Update**: Track hit/miss ratios per stream

Sources: [src/ssd/Address_Mapping_Unit_Page_Level.cpp:510-579]()

### Physical Address Determination

For write operations, the system must allocate new physical pages:

1. **Plane Selection**: Use configured plane allocation scheme
2. **Page Allocation**: Request new page from block manager
3. **Mapping Update**: Update both CMT and eventually GMT
4. **Old Page Invalidation**: Mark previous page as invalid if updating

Sources: [src/ssd/Address_Mapping_Unit_Page_Level.cpp:1146-1196]()

## Cache Management

The Cached Mapping Table (CMT) implements an LRU-based caching strategy for mapping entries. The cache can be configured in two sharing modes: shared across all streams or partitioned equally among streams.

### CMT Operations

| Operation | Function | Description |
|-----------|----------|-------------|
| Lookup | `Exists()` | Check if mapping entry exists in cache |
| Retrieval | `Retrieve_ppa()` | Get PPA and update LRU position |
| Update | `Update_mapping_info()` | Modify existing mapping entry |
| Insertion | `Insert_new_mapping_info()` | Add new mapping entry |
| Eviction | `Evict_one_slot()` | Remove LRU entry when cache full |

### LRU Implementation

The CMT uses a combination of hash map and doubly-linked list for O(1) operations:

- `std::unordered_map<LPA_type, CMTSlotType*> addressMap`: Fast lookup
- `std::list<std::pair<LPA_type, CMTSlotType*>> lruList`: LRU ordering
- Each `CMTSlotType` contains an iterator to its position in the LRU list

Sources: [src/ssd/Address_Mapping_Unit_Page_Level.cpp:44-164](), [src/ssd/Address_Mapping_Unit_Page_Level.h:44-66]()

### Dirty Entry Management

When CMT entries are modified, they are marked as dirty and must be written back to flash storage:

1. **Dirty Marking**: Updates set the `Dirty` flag in `CMTSlotType`
2. **Writeback Triggering**: Eviction of dirty entries triggers flash write
3. **Race Condition Prevention**: GMT is updated immediately upon eviction
4. **Translation Page Batching**: Multiple entries in same translation page are batched

Sources: [src/ssd/Address_Mapping_Unit_Page_Level.cpp:1573-1628]()

## Flash-Based Mapping Storage

The complete logical-to-physical mapping is stored on flash memory using a two-level approach: the Global Mapping Table (GMT) contains individual page mappings, while the Global Translation Directory (GTD) maps virtual translation pages to their physical storage locations.

### Translation Page Management

Mapping entries are grouped into translation pages for efficient flash storage:

- **Virtual Translation Page (MVPN)**: Logical grouping of mapping entries
- **Physical Translation Page (MPPN)**: Actual flash location of translation data
- **Translation Entries per Page**: Configurable based on flash page size and entry size

### Read Request Generation

When a mapping entry is not in CMT, the system generates flash read requests:

```cpp
// Key function: generate_flash_read_request_for_mapping_data()
MVPN_type mvpn = get_MVPN(lpn, stream_id);
PPA_type ppn = domains[stream_id]->GlobalTranslationDirectory[mvpn].MPPN;
NVM_Transaction_Flash_RD* readTR = new NVM_Transaction_Flash_RD(...);
```

### Writeback Request Generation

Dirty CMT entries are written back to flash in translation page granularity:

1. **Collect Dirty Entries**: Gather all dirty entries in same MVPN
2. **Read-Modify-Write**: Read unchanged portions of translation page
3. **Merge and Write**: Combine dirty entries with unchanged data
4. **Update GTD**: Point to new physical translation page location

Sources: [src/ssd/Address_Mapping_Unit_Page_Level.cpp:1630-1663](), [src/ssd/Address_Mapping_Unit_Page_Level.cpp:1573-1628]()

## Plane Allocation Schemes

The address mapping system supports multiple plane allocation schemes that determine how logical addresses are distributed across the physical flash hierarchy (channels, chips, dies, planes). These schemes affect parallelism and wear leveling characteristics.

### Supported Allocation Schemes

The system implements 24 different plane allocation schemes, categorized by the primary distribution dimension:

| Category | Schemes | Description |
|----------|---------|-------------|
| Channel-first | CWDP, CWPD, CDWP, CDPW, CPWD, CPDW | Distribute across channels first |
| Way-first | WCDP, WCPD, WDCP, WDPC, WPCD, WPDC | Distribute across chips (ways) first |
| Die-first | DCWP, DCPW, DWCP, DWPC, DPCW, DPWC | Distribute across dies first |
| Plane-first | PCWD, PCDW, PWCD, PWDC, PDCW, PDWC | Distribute across planes first |

### Implementation Example

The plane allocation logic uses modular arithmetic to distribute consecutive LPAs:

```cpp
// Example for CWDP scheme
targetAddress.ChannelID = domain->Channel_ids[lpn % domain->Channel_no];
targetAddress.ChipID = domain->Chip_ids[(lpn / domain->Channel_no) % domain->Chip_no];
targetAddress.DieID = domain->Die_ids[(lpn / (domain->Channel_no * domain->Chip_no)) % domain->Die_no];
targetAddress.PlaneID = domain->Plane_ids[(lpn / (domain->Channel_no * domain->Chip_no * domain->Die_no)) % domain->Plane_no];
```

Sources: [src/ssd/Address_Mapping_Unit_Page_Level.cpp:830-985](), [src/ssd/Address_Mapping_Unit_Page_Level.cpp:987-1144]()

## Integration with Other Subsystems

### Flash Block Manager Integration

The address mapping unit coordinates with the Flash Block Manager for:

- **Page Allocation**: Request new pages for write operations
- **Page Invalidation**: Mark old pages as invalid during updates
- **Block Status Tracking**: Monitor block usage for wear leveling

### Garbage Collection Integration

The address mapping system provides special support for garbage collection:

- **Mapping Info Retrieval**: `Get_data_mapping_info_for_gc()` provides current mappings
- **GC Write Allocation**: `Allocate_new_page_for_gc()` handles GC-initiated writes
- **Barrier Management**: Coordinates access during GC operations to prevent race conditions

### Transaction Scheduling Integration

Address mapping coordinates with the Transaction Scheduling Unit (TSU):

- **Transaction Preparation**: `TSU->Prepare_for_transaction_submit()`
- **Transaction Submission**: `TSU->Submit_transaction()`
- **Scheduling**: `TSU->Schedule()` for batch processing

Sources: [src/ssd/Address_Mapping_Unit_Page_Level.cpp:1388-1397](), [src/ssd/Address_Mapping_Unit_Page_Level.cpp:757-828](), [src/ssd/Address_Mapping_Unit_Page_Level.cpp:492-507]()

---

# Page: Data Cache Management

# Data Cache Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ssd/Data_Cache_Manager_Flash_Advanced.cpp](src/ssd/Data_Cache_Manager_Flash_Advanced.cpp)
- [src/ssd/Data_Cache_Manager_Flash_Simple.cpp](src/ssd/Data_Cache_Manager_Flash_Simple.cpp)

</details>



This document covers the data cache management subsystem in MQSim, which simulates DRAM buffer functionality in SSD devices. The data cache acts as a high-speed buffer between the host interface and flash memory, improving performance through caching frequently accessed data and buffering write operations.

For information about address translation caching, see [Address Mapping](#5.3). For flash memory management, see [Flash Block Management](#5.6).

## Overview

The data cache management system provides two implementations: an advanced cache manager with sophisticated sharing modes and a simple cache manager for basic write buffering. Both implementations simulate DRAM access timing, cache eviction policies, and hot/cold data separation to accurately model real SSD behavior.

## Architecture

### Class Hierarchy

```mermaid
classDiagram
    class Data_Cache_Manager_Base {
        +caching_mode_per_input_stream
        +sharing_mode
        +stream_count
        +setup_triggers()
        +process_new_user_request()
    }
    
    class Data_Cache_Manager_Flash_Advanced {
        +per_stream_cache
        +bloom_filter
        +back_pressure_buffer_depth
        +dram_execution_queue
        +write_to_destage_buffer()
        +service_dram_access_request()
    }
    
    class Data_Cache_Manager_Flash_Simple {
        +data_cache
        +back_pressure_buffer_depth
        +bloom_filter
        +write_to_destage_buffer()
        +service_dram_access_request()
    }
    
    class Data_Cache_Flash {
        +Exists()
        +Get_slot()
        +Insert_write_data()
        +Insert_read_data()
        +Evict_one_slot_lru()
    }
    
    Data_Cache_Manager_Base <|-- Data_Cache_Manager_Flash_Advanced
    Data_Cache_Manager_Base <|-- Data_Cache_Manager_Flash_Simple
    Data_Cache_Manager_Flash_Advanced --> Data_Cache_Flash
    Data_Cache_Manager_Flash_Simple --> Data_Cache_Flash
```

Sources: [src/ssd/Data_Cache_Manager_Flash_Advanced.cpp:8-94](), [src/ssd/Data_Cache_Manager_Flash_Simple.cpp:8-41]()

### System Integration

```mermaid
graph TB
    subgraph "Host Interface Layer"
        HI["Host_Interface_Base"]
        UR["User_Request"]
    end
    
    subgraph "Data Cache Management"
        DCM_ADV["Data_Cache_Manager_Flash_Advanced"]
        DCM_SIM["Data_Cache_Manager_Flash_Simple"]
        DC["Data_Cache_Flash"]
        BF["bloom_filter"]
        DRAM_Q["dram_execution_queue"]
    end
    
    subgraph "Flash Translation Layer"
        FTL["FTL"]
        AMU["Address_Mapping_Unit"]
    end
    
    subgraph "Physical Layer"
        PHY["NVM_PHY_ONFI"]
        FLASH["Flash Memory"]
    end
    
    HI --> UR
    UR --> DCM_ADV
    UR --> DCM_SIM
    DCM_ADV --> DC
    DCM_SIM --> DC
    DCM_ADV --> BF
    DCM_SIM --> BF
    DCM_ADV --> DRAM_Q
    DCM_ADV --> FTL
    DCM_SIM --> FTL
    FTL --> AMU
    AMU --> PHY
    PHY --> FLASH
    
    DCM_ADV -.-> PHY
    DCM_SIM -.-> PHY
```

Sources: [src/ssd/Data_Cache_Manager_Flash_Advanced.cpp:10-17](), [src/ssd/Data_Cache_Manager_Flash_Simple.cpp:10-15]()

## Cache Sharing Modes

The advanced cache manager supports two cache sharing modes controlled by the `Cache_Sharing_Mode` enumeration:

### SHARED Mode
All I/O streams share a single cache instance with unified DRAM request queues:

```mermaid
graph LR
    subgraph "Multiple Streams"
        S0["Stream 0"]
        S1["Stream 1"]
        SN["Stream N"]
    end
    
    subgraph "Shared Cache"
        SC["Data_Cache_Flash"]
        DQ["dram_execution_queue[0]"]
        WQ["waiting_requests_queue[0]"]
    end
    
    S0 --> SC
    S1 --> SC
    SN --> SC
    SC --> DQ
    SC --> WQ
```

Sources: [src/ssd/Data_Cache_Manager_Flash_Advanced.cpp:22-35]()

### EQUAL_PARTITIONING Mode
Each stream gets an equal partition of the cache with separate request queues:

```mermaid
graph LR
    subgraph "Stream Partitioning"
        S0["Stream 0"] --> C0["Cache Partition 0"]
        S1["Stream 1"] --> C1["Cache Partition 1"]
        SN["Stream N"] --> CN["Cache Partition N"]
    end
    
    subgraph "Per-Stream Queues"
        C0 --> DQ0["dram_execution_queue[0]"]
        C1 --> DQ1["dram_execution_queue[1]"]
        CN --> DQN["dram_execution_queue[N]"]
    end
```

Sources: [src/ssd/Data_Cache_Manager_Flash_Advanced.cpp:36-48]()

## Caching Modes

The system supports four caching modes per input stream:

| Mode | Description | Read Behavior | Write Behavior |
|------|-------------|---------------|----------------|
| `TURNED_OFF` | No caching | Direct to flash | Direct to flash |
| `READ_CACHE` | Read-only cache | Cache on miss | Direct to flash |
| `WRITE_CACHE` | Write buffer | Check cache first | Buffer in DRAM |
| `WRITE_READ_CACHE` | Full caching | Cache on miss | Buffer in DRAM |

Sources: [src/ssd/Data_Cache_Manager_Flash_Advanced.cpp:195-263](), [src/ssd/Data_Cache_Manager_Flash_Simple.cpp:60-124]()

## Data Flow Operations

### Read Request Processing

```mermaid
sequenceDiagram
    participant UR as "User_Request"
    participant DCM as "Data_Cache_Manager"
    participant DC as "Data_Cache_Flash"
    participant DRAM as "DRAM Transfer"
    participant FTL as "FTL"
    
    UR->>DCM: "process_new_user_request(read)"
    DCM->>DC: "Exists(stream_id, lpa)"
    
    alt Cache Hit
        DC-->>DCM: "Cache slot found"
        DCM->>DRAM: "service_dram_access_request()"
        DRAM-->>DCM: "MEMORY_READ_FOR_USERIO_FINISHED"
        DCM-->>UR: "Request completed"
    else Cache Miss
        DC-->>DCM: "Cache miss"
        DCM->>FTL: "Translate_lpa_to_ppa_and_dispatch()"
        FTL-->>DCM: "Transaction completed"
        DCM->>DC: "Insert_read_data()"
        DCM-->>UR: "Request completed"
    end
```

Sources: [src/ssd/Data_Cache_Manager_Flash_Advanced.cpp:203-237](), [src/ssd/Data_Cache_Manager_Flash_Simple.cpp:68-101]()

### Write Request Processing

```mermaid
sequenceDiagram
    participant UR as "User_Request"
    participant DCM as "Data_Cache_Manager"
    participant DC as "Data_Cache_Flash"
    participant BF as "bloom_filter"
    participant FTL as "FTL"
    
    UR->>DCM: "process_new_user_request(write)"
    DCM->>DCM: "write_to_destage_buffer()"
    DCM->>DC: "Exists(stream_id, lpa)"
    
    alt Cache Hit
        DC-->>DCM: "Update existing slot"
        DCM->>DC: "Update_data()"
    else Cache Miss
        DC-->>DCM: "Need new slot"
        alt No Free Slots
            DCM->>DC: "Evict_one_slot_lru()"
            DCM->>FTL: "Writeback evicted data"
        end
        DCM->>DC: "Insert_write_data()"
    end
    
    DCM->>BF: "find(lpa)"
    alt Cold Data (First Access)
        BF-->>DCM: "Not found"
        DCM->>DC: "Change_slot_status_to_writeback()"
        DCM->>FTL: "Translate_lpa_to_ppa_and_dispatch()"
        DCM->>BF: "insert(lpa)"
    end
```

Sources: [src/ssd/Data_Cache_Manager_Flash_Advanced.cpp:266-353](), [src/ssd/Data_Cache_Manager_Flash_Simple.cpp:127-210]()

## Memory Management

### DRAM Access Simulation

The cache managers simulate realistic DRAM access timing using configurable parameters:

- `dram_row_size`: DRAM row size in bytes
- `dram_data_rate`: Data transfer rate  
- `dram_busrt_size`: Burst transfer size
- `dram_tRCD`: Row-to-Column Delay
- `dram_tCL`: Column Access Strobe Latency
- `dram_tRP`: Row Precharge time

```mermaid
graph TB
    subgraph "DRAM Access Pipeline"
        REQ["Memory_Transfer_Info"]
        EST["estimate_dram_access_time()"]
        SIM["Simulator Event"]
        EXEC["Execute_simulator_event()"]
    end
    
    subgraph "Event Types"
        E1["MEMORY_READ_FOR_USERIO_FINISHED"]
        E2["MEMORY_WRITE_FOR_USERIO_FINISHED"] 
        E3["MEMORY_READ_FOR_CACHE_EVICTION_FINISHED"]
        E4["MEMORY_WRITE_FOR_CACHE_FINISHED"]
    end
    
    REQ --> EST
    EST --> SIM
    SIM --> EXEC
    EXEC --> E1
    EXEC --> E2
    EXEC --> E3
    EXEC --> E4
```

Sources: [src/ssd/Data_Cache_Manager_Flash_Advanced.cpp:517-581](), [src/ssd/Data_Cache_Manager_Flash_Simple.cpp:285-326]()

### Back Pressure Management

Both implementations include back pressure buffer management to prevent memory overflow:

- `back_pressure_buffer_max_depth`: Maximum buffer depth in sectors
- `back_pressure_buffer_depth`: Current buffer utilization
- `waiting_user_requests_queue_for_dram_free_slot`: Queue for blocked requests

Sources: [src/ssd/Data_Cache_Manager_Flash_Advanced.cpp:281-282](), [src/ssd/Data_Cache_Manager_Flash_Simple.cpp:137-138]()

## Hot/Cold Data Separation

### Bloom Filter Implementation

The system uses bloom filters to distinguish between hot (frequently accessed) and cold (infrequently accessed) data:

```mermaid
graph LR
    subgraph "Write Processing"
        WR["Write Request"]
        LPA["Logical Page Address"]
        BF["bloom_filter.find(lpa)"]
    end
    
    subgraph "Data Classification"
        COLD["Cold Data<br/>(Not in filter)"]
        HOT["Hot Data<br/>(In filter)"]
    end
    
    subgraph "Actions"
        EAGER["Eager Writeback<br/>Change_slot_status_to_writeback()"]
        LAZY["Lazy Writeback<br/>Keep in cache"]
    end
    
    WR --> LPA
    LPA --> BF
    BF --> COLD
    BF --> HOT
    COLD --> EAGER
    HOT --> LAZY
```

Cold data is eagerly written back to flash while hot data remains cached longer for potential reuse.

Sources: [src/ssd/Data_Cache_Manager_Flash_Advanced.cpp:310-316](), [src/ssd/Data_Cache_Manager_Flash_Simple.cpp:167-173]()

### Filter Reset Mechanism

Bloom filters are periodically reset to adapt to changing access patterns:

- `next_bloom_filter_reset_milestone`: Next reset time
- `bloom_filter_reset_step`: Reset interval

Sources: [src/ssd/Data_Cache_Manager_Flash_Advanced.cpp:349-352](), [src/ssd/Data_Cache_Manager_Flash_Simple.cpp:206-209]()

## Transaction Handling

### PHY Transaction Processing

The cache managers handle completed transactions from the physical layer through the `handle_transaction_serviced_signal_from_PHY` callback:

```mermaid
flowchart TD
    PHY["NVM_PHY_ONFI"] --> SIGNAL["handle_transaction_serviced_signal_from_PHY()"]
    SIGNAL --> CHECK{"Check transaction source"}
    
    CHECK -->|USERIO| USER_TXN["User transaction"]
    CHECK -->|CACHE| CACHE_TXN["Cache transaction"]
    CHECK -->|OTHER| IGNORE["Ignore"]
    
    USER_TXN --> TYPE{"Transaction type"}
    TYPE -->|READ| READ_HANDLE["Handle read completion"]
    TYPE -->|WRITE| WRITE_HANDLE["Handle write completion"]
    
    READ_HANDLE --> UPDATE_CACHE["Update cache if needed"]
    WRITE_HANDLE --> UPDATE_BUFFER["Update back pressure buffer"]
    
    UPDATE_CACHE --> COMPLETE["Complete user request"]
    UPDATE_BUFFER --> PROCESS_WAITING["Process waiting requests"]
    PROCESS_WAITING --> COMPLETE
```

Sources: [src/ssd/Data_Cache_Manager_Flash_Advanced.cpp:355-515](), [src/ssd/Data_Cache_Manager_Flash_Simple.cpp:212-283]()

## Implementation Differences

### Advanced vs Simple Cache Manager

| Feature | Advanced | Simple |
|---------|----------|--------|
| Cache sharing modes | SHARED, EQUAL_PARTITIONING | SHARED only |
| Supported caching modes | All four modes | WRITE_CACHE only |
| DRAM queue management | Per-mode queuing | Per-stream queues |
| Memory channel simulation | Single shared channel | Per-stream channels |
| Complexity | Higher | Lower |

The advanced implementation provides more sophisticated resource management and sharing policies, while the simple implementation focuses on basic write buffering functionality.

Sources: [src/ssd/Data_Cache_Manager_Flash_Advanced.cpp:10-582](), [src/ssd/Data_Cache_Manager_Flash_Simple.cpp:10-327]()

---

# Page: Garbage Collection and Wear Leveling

# Garbage Collection and Wear Leveling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ssd/GC_and_WL_Unit_Base.cpp](src/ssd/GC_and_WL_Unit_Base.cpp)
- [src/ssd/GC_and_WL_Unit_Base.h](src/ssd/GC_and_WL_Unit_Base.h)
- [src/ssd/GC_and_WL_Unit_Page_Level.cpp](src/ssd/GC_and_WL_Unit_Page_Level.cpp)
- [src/ssd/SSD_Defs.h](src/ssd/SSD_Defs.h)
- [src/ssd/User_Request.h](src/ssd/User_Request.h)

</details>



This document covers the garbage collection (GC) and wear leveling (WL) subsystem in MQSim, which manages flash memory block lifecycle, reclaims invalid pages, and balances wear across flash blocks to extend SSD lifetime. The GC and WL unit coordinates with the address mapping unit and block manager to maintain available storage capacity and ensure even flash memory usage.

For information about flash block management and allocation, see [Flash Block Management](#5.6). For details about address translation and mapping tables, see [Address Mapping](#5.3).

## Architecture Overview

The GC and WL subsystem is implemented through a hierarchy of classes with `GC_and_WL_Unit_Base` as the abstract base class and `GC_and_WL_Unit_Page_Level` as the concrete implementation for page-level address mapping.

```mermaid
graph TB
    subgraph "GC and WL Unit"
        GCWL_BASE["GC_and_WL_Unit_Base<br/>(Abstract Base)"]
        GCWL_PAGE["GC_and_WL_Unit_Page_Level<br/>(Page Level Implementation)"]
    end
    
    subgraph "Core Dependencies"
        AMU["Address_Mapping_Unit_Base<br/>(Address Translation)"]
        FBM["Flash_Block_Manager_Base<br/>(Block Allocation)"]
        TSU["TSU_Base<br/>(Transaction Scheduling)"]
        PHY["NVM_PHY_ONFI<br/>(Physical Layer)"]
    end
    
    subgraph "Transaction Processing"
        TXN_RD["NVM_Transaction_Flash_RD"]
        TXN_WR["NVM_Transaction_Flash_WR"] 
        TXN_ER["NVM_Transaction_Flash_ER"]
    end
    
    GCWL_BASE --> GCWL_PAGE
    GCWL_PAGE --> AMU
    GCWL_PAGE --> FBM
    GCWL_PAGE --> TSU
    GCWL_PAGE --> PHY
    
    PHY --> TXN_RD
    PHY --> TXN_WR
    PHY --> TXN_ER
    
    TSU --> TXN_RD
    TSU --> TXN_WR
    TSU --> TXN_ER
```

**Sources:** [src/ssd/GC_and_WL_Unit_Base.h:38-99](), [src/ssd/GC_and_WL_Unit_Page_Level.cpp:11-22]()

## Garbage Collection Policies

The system supports multiple block selection policies for garbage collection, defined in the `GC_Block_Selection_Policy_Type` enumeration. Each policy uses different criteria to select victim blocks for erasure.

### Block Selection Algorithms

| Policy | Description | Implementation |
|--------|-------------|----------------|
| `GREEDY` | Selects block with maximum invalid pages | Find block with highest `Invalid_page_count` |
| `RGA` | Randomized Greedy Algorithm | Random subset selection, then greedy within subset |
| `RANDOM` | Pure random selection | Uniform random block selection |
| `RANDOM_P` | Random with full blocks only | Random among blocks with no free pages |
| `RANDOM_PP` | Random with threshold | Random among blocks exceeding invalid page threshold |
| `FIFO` | First-in-first-out order | Based on block usage history queue |

**Sources:** [src/ssd/GC_and_WL_Unit_Base.h:15-26](), [src/ssd/GC_and_WL_Unit_Page_Level.cpp:53-131]()

### Block Selection Implementation

```mermaid
flowchart TD
    START["Check_gc_required()"] --> THRESH{"free_block_pool_size < block_pool_gc_threshold?"}
    THRESH -->|No| END["Return"]
    THRESH -->|Yes| POLICY{"Block Selection Policy"}
    
    POLICY --> GREEDY["GREEDY: Find max Invalid_page_count"]
    POLICY --> RGA["RGA: Random subset + greedy"]
    POLICY --> RANDOM["RANDOM: Uniform random"]
    POLICY --> RANDOM_P["RANDOM_P: Random full blocks"]
    POLICY --> RANDOM_PP["RANDOM_PP: Random above threshold"]
    POLICY --> FIFO["FIFO: Block_usage_history.front()"]
    
    GREEDY --> SAFE{"is_safe_gc_wl_candidate()?"}
    RGA --> SAFE
    RANDOM --> SAFE
    RANDOM_P --> SAFE
    RANDOM_PP --> SAFE
    FIFO --> SAFE
    
    SAFE -->|No| END
    SAFE -->|Yes| EXECUTE["Execute GC on selected block"]
    EXECUTE --> END
```

**Sources:** [src/ssd/GC_and_WL_Unit_Page_Level.cpp:43-191]()

## Wear Leveling Mechanisms

The system implements both dynamic and static wear leveling to ensure uniform flash memory usage across all blocks.

### Dynamic Wear Leveling

Dynamic wear leveling occurs naturally through the garbage collection process by redistributing valid pages from worn blocks to fresh blocks. This is enabled through the `dynamic_wearleveling_enabled` configuration parameter.

### Static Wear Leveling

Static wear leveling specifically targets cold data blocks that have low erase counts but contain long-lived data. The process triggers when the difference between minimum and maximum erase counts exceeds the `static_wearleveling_threshold`.

```mermaid
graph TD
    TRIGGER["Transaction completion"] --> CHECK{"static_wearleveling_enabled &&<br/>erase_count_difference >= threshold?"}
    CHECK -->|No| END["Continue normal operation"]
    CHECK -->|Yes| FIND["Get_coldest_block_id()"]
    FIND --> SAFE{"is_safe_gc_wl_candidate()?"}
    SAFE -->|No| END
    SAFE -->|Yes| WL["run_static_wearleveling()"]
    WL --> MOVE["Move valid pages to new location"]
    MOVE --> ERASE["Erase cold block"]
    ERASE --> POOL["Add_erased_block_to_pool()"]
    POOL --> END
```

**Sources:** [src/ssd/GC_and_WL_Unit_Base.cpp:245-302](), [src/ssd/GC_and_WL_Unit_Base.h:76-78]()

## Execution Flow and Transaction Handling

The GC and WL unit operates reactively, triggered by completed flash transactions through the `handle_transaction_serviced_signal_from_PHY` callback mechanism.

### Transaction Processing Pipeline

```mermaid
sequenceDiagram
    participant PHY as "NVM_PHY_ONFI"
    participant GC as "GC_and_WL_Unit_Base"
    participant FBM as "Flash_Block_Manager_Base"
    participant AMU as "Address_Mapping_Unit_Base"
    participant TSU as "TSU_Base"
    
    PHY->>GC: "handle_transaction_serviced_signal_from_PHY()"
    GC->>FBM: "Read/Program_transaction_serviced()"
    
    alt Block has ongoing GC/WL
        GC->>FBM: "Can_execute_gc_wl()?"
        FBM-->>GC: "Yes"
        GC->>GC: "Create NVM_Transaction_Flash_ER"
        loop For each valid page
            GC->>GC: "Create NVM_Transaction_Flash_RD/WR"
            GC->>TSU: "Submit_transaction()"
        end
        GC->>TSU: "Schedule()"
    end
    
    alt Static WL required
        GC->>GC: "check_static_wl_required()"
        GC->>GC: "run_static_wearleveling()"
    end
```

**Sources:** [src/ssd/GC_and_WL_Unit_Base.cpp:42-167]()

### Page Movement Operations

The system supports two execution modes for moving valid pages during GC:

1. **Copyback Mode** (`use_copyback = true`): Direct page copying within the flash chip without data transfer to the controller
2. **Normal Mode** (`use_copyback = false`): Read-modify-write sequence through the controller

```mermaid
graph TD
    START["Valid page found"] --> MODE{"use_copyback?"}
    
    MODE -->|Yes| CB["Create NVM_Transaction_Flash_WR<br/>ExecutionMode = COPYBACK"]
    MODE -->|No| NORMAL["Create NVM_Transaction_Flash_RD<br/>+ NVM_Transaction_Flash_WR pair"]
    
    CB --> SUBMIT_CB["Submit copyback write"]
    NORMAL --> SUBMIT_RD["Submit read transaction"]
    SUBMIT_RD --> COMPLETE["Read completion triggers write"]
    
    SUBMIT_CB --> TSU["TSU.Submit_transaction()"]
    COMPLETE --> TSU
    TSU --> SCHEDULE["TSU.Schedule()"]
```

**Sources:** [src/ssd/GC_and_WL_Unit_Base.cpp:78-94](), [src/ssd/GC_and_WL_Unit_Page_Level.cpp:166-180]()

## Configuration Parameters and Thresholds

The GC and WL unit operates based on several configurable thresholds and parameters that control when and how operations are triggered.

### Key Configuration Parameters

| Parameter | Purpose | Type |
|-----------|---------|------|
| `gc_threshold` | Ratio of free blocks to trigger GC | `double` (0.0-1.0) |
| `gc_hard_threshold` | Urgent GC threshold for preemptible mode | `double` (0.0-1.0) |
| `static_wearleveling_threshold` | Erase count difference for static WL | `unsigned int` |
| `max_ongoing_gc_reqs_per_plane` | Concurrent GC operations limit | `unsigned int` |
| `preemptible_gc_enabled` | Enable GC preemption by user I/O | `bool` |
| `rho` | Random++ threshold as page ratio | `double` (0.0-1.0) |

### Threshold Calculations

The system converts ratio-based thresholds to absolute block counts during initialization:

```
block_pool_gc_threshold = (unsigned int)(gc_threshold * block_no_per_plane)
block_pool_gc_hard_threshold = (unsigned int)(gc_hard_threshold * block_no_per_plane)  
random_pp_threshold = (unsigned int)(rho * pages_no_per_block)
```

**Sources:** [src/ssd/GC_and_WL_Unit_Base.cpp:22-33](), [src/ssd/GC_and_WL_Unit_Base.h:69-91]()

## Integration with Other Components

The GC and WL unit maintains close coordination with several other SSD components to ensure proper operation and data consistency.

### Component Interactions

```mermaid
graph TB
    subgraph "GC and WL Operations"
        GC["GC_and_WL_Unit_Page_Level"]
        HANDLE["handle_transaction_serviced_signal_from_PHY"]
        CHECK["Check_gc_required"]
        STATIC["run_static_wearleveling"]
    end
    
    subgraph "Address Management"
        AMU["Address_Mapping_Unit_Base"]
        BARRIER["Set_barrier_for_accessing_physical_block"]
        ALLOC["Allocate_new_page_for_gc"]
    end
    
    subgraph "Block Management" 
        FBM["Flash_Block_Manager_Base"]
        POOL["Get_pool_size / Add_erased_block_to_pool"]
        VALID["Is_page_valid"]
        COLD["Get_coldest_block_id"]
    end
    
    subgraph "Transaction Scheduling"
        TSU["TSU_Base"]
        SUBMIT["Submit_transaction"]
        SCHED["Schedule"]
    end
    
    GC --> HANDLE
    GC --> CHECK
    GC --> STATIC
    
    HANDLE --> BARRIER
    HANDLE --> ALLOC
    CHECK --> POOL
    CHECK --> VALID
    STATIC --> COLD
    
    HANDLE --> SUBMIT
    CHECK --> SUBMIT
    STATIC --> SUBMIT
    SUBMIT --> SCHED
```

**Sources:** [src/ssd/GC_and_WL_Unit_Base.cpp:7-13](), [src/ssd/GC_and_WL_Unit_Base.cpp:148-165]()

The GC and WL unit operates as a central coordinator in the SSD firmware stack, responding to completed transactions while managing the complex interplay between block allocation, address translation, and transaction scheduling to maintain optimal flash memory utilization and lifetime.

---

# Page: Flash Block Management

# Flash Block Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ssd/Flash_Block_Manager.cpp](src/ssd/Flash_Block_Manager.cpp)
- [src/ssd/Flash_Block_Manager_Base.cpp](src/ssd/Flash_Block_Manager_Base.cpp)
- [src/ssd/Flash_Block_Manager_Base.h](src/ssd/Flash_Block_Manager_Base.h)

</details>



## Purpose and Scope

The Flash Block Management system handles the allocation, tracking, and lifecycle management of physical flash blocks and pages within the SSD simulation. This component manages the free block pools, coordinates block allocation for different write types (user data, garbage collection, and address translation), and maintains detailed bookkeeping for each block's status and page validity.

For information about garbage collection algorithms that work with this block manager, see [Garbage Collection and Wear Leveling](#5.5). For details about the physical flash memory operations, see [Physical Layer](#5.7).

## System Architecture

The Flash Block Management system operates at the intersection between the Flash Translation Layer and the physical flash memory, managing block allocation and page tracking across the entire flash memory hierarchy.

```mermaid
graph TB
    subgraph "Higher Level Components"
        AMU["Address_Mapping_Unit_Page_Level"]
        GC["GC_and_WL_Unit_Base"] 
        FTL["Flash Translation Layer"]
    end
    
    subgraph "Flash Block Management Layer"
        FBM_BASE["Flash_Block_Manager_Base"]
        FBM["Flash_Block_Manager"]
        PLANE_MGR["PlaneBookKeepingType"]
        BLOCK_SLOT["Block_Pool_Slot_Type"]
    end
    
    subgraph "Physical Memory Hierarchy"
        CHANNEL["Flash Channels"]
        CHIP["Flash Chips"] 
        DIE["Flash Dies"]
        PLANE["Flash Planes"]
        BLOCK["Flash Blocks"]
        PAGE["Flash Pages"]
    end
    
    AMU --> FBM_BASE
    GC --> FBM_BASE
    FTL --> FBM_BASE
    
    FBM_BASE --> FBM
    FBM --> PLANE_MGR
    PLANE_MGR --> BLOCK_SLOT
    
    PLANE_MGR --> PLANE
    BLOCK_SLOT --> BLOCK
    BLOCK --> PAGE
    
    CHANNEL --> CHIP
    CHIP --> DIE
    DIE --> PLANE
```

**Flash Block Manager System Architecture**

Sources: [src/ssd/Flash_Block_Manager_Base.h:68-112](), [src/ssd/Flash_Block_Manager.cpp:6-14]()

## Core Data Structures

### Block Pool Slot Type

The `Block_Pool_Slot_Type` class represents individual flash blocks and tracks their state throughout their lifecycle.

| Field | Type | Purpose |
|-------|------|---------|
| `BlockID` | `flash_block_ID_type` | Unique identifier within plane |
| `Current_page_write_index` | `flash_page_ID_type` | Next page to write in block |
| `Current_status` | `Block_Service_Status` | State machine status |
| `Invalid_page_count` | `unsigned int` | Number of invalid pages |
| `Erase_count` | `unsigned int` | Total erase operations |
| `Invalid_page_bitmap` | `uint64_t*` | Bit array tracking page validity |
| `Stream_id` | `stream_id_type` | Associated I/O stream |
| `Holds_mapping_data` | `bool` | Contains address mapping pages |

Sources: [src/ssd/Flash_Block_Manager_Base.h:29-47]()

### Plane Bookkeeping Type

The `PlaneBookKeepingType` class manages all blocks within a single flash plane and maintains allocation state.

```mermaid
graph LR
    subgraph "PlaneBookKeepingType Structure"
        COUNTS["Page Counts<br/>Total_pages_count<br/>Free_pages_count<br/>Valid_pages_count<br/>Invalid_pages_count"]
        
        BLOCKS["Block Array<br/>Block_Pool_Slot_Type* Blocks"]
        
        POOL["Free Block Pool<br/>multimap&lt;erase_count, block*&gt;<br/>Free_block_pool"]
        
        WF["Write Frontiers<br/>Data_wf[]<br/>GC_wf[]<br/>Translation_wf[]"]
        
        HISTORY["Usage Tracking<br/>Block_usage_history<br/>Ongoing_erase_operations"]
    end
    
    COUNTS --> BLOCKS
    BLOCKS --> POOL
    POOL --> WF
    WF --> HISTORY
```

**Plane Bookkeeping Data Structure Organization**

Sources: [src/ssd/Flash_Block_Manager_Base.h:49-66](), [src/ssd/Flash_Block_Manager_Base.cpp:22-58]()

## Block Allocation Mechanisms

### Write Frontier Management

The system implements a "Double Write Frontier" approach with separate write frontiers for different data types to minimize write amplification.

```mermaid
stateDiagram-v2
    [*] --> FreePool: "Get_a_free_block()"
    
    state "Free Block Pool" as FreePool {
        [*] --> Available
        Available --> Allocated: "stream assignment"
    }
    
    state "Active Write Frontiers" as WriteFrontiers {
        DataWF: "Data_wf[stream_id]"
        GCWF: "GC_wf[stream_id]" 
        TransWF: "Translation_wf[stream_id]"
        
        DataWF --> DataWF: "user writes"
        GCWF --> GCWF: "GC writes"
        TransWF --> TransWF: "mapping writes"
    }
    
    Allocated --> WriteFrontiers: "assign to frontier"
    WriteFrontiers --> BlockFull: "Current_page_write_index == pages_no_per_block"
    BlockFull --> FreePool: "get new block"
    BlockFull --> ErasePool: "old block to GC"
    
    ErasePool --> FreePool: "Add_erased_block_to_pool()"
```

**Block Lifecycle State Machine**

Sources: [src/ssd/Flash_Block_Manager_Base.cpp:105-118](), [src/ssd/Flash_Block_Manager.cpp:20-34]()

### Allocation Functions

The Flash Block Manager provides specialized allocation functions for different write types:

| Function | Purpose | Write Frontier Used |
|----------|---------|-------------------|
| `Allocate_block_and_page_in_plane_for_user_write()` | User data writes | `Data_wf[stream_id]` |
| `Allocate_block_and_page_in_plane_for_gc_write()` | Garbage collection writes | `GC_wf[stream_id]` |
| `Allocate_block_and_page_in_plane_for_translation_write()` | Address mapping writes | `Translation_wf[stream_id]` |

Sources: [src/ssd/Flash_Block_Manager_Base.h:78-81](), [src/ssd/Flash_Block_Manager.cpp:20-109]()

## Page Management and Validity Tracking

### Page Validity Bitmap

Each block maintains a bitmap to track the validity status of individual pages using 64-bit integers for efficient storage and manipulation.

```mermaid
graph TB
    subgraph "Block_Pool_Slot_Type"
        BITMAP["Invalid_page_bitmap[]<br/>uint64_t array"]
        SIZE["Page_vector_size<br/>static unsigned int"]
    end
    
    subgraph "Bitmap Implementation"
        CALC["Size = pages_no_per_block / 64<br/>+ (remainder ? 1 : 0)"]
        BITS["Bit 0 = Valid Page<br/>Bit 1 = Invalid Page"]
        ACCESS["bitmap[page_id/64] |= 1 << (page_id%64)"]
    end
    
    SIZE --> CALC
    BITMAP --> BITS
    BITS --> ACCESS
```

**Page Validity Bitmap Structure**

Sources: [src/ssd/Flash_Block_Manager_Base.cpp:43-47](), [src/ssd/Flash_Block_Manager.cpp:120-121]()

### Page Invalidation Process

```mermaid
sequenceDiagram
    participant FTL as "Flash Translation Layer"
    participant FBM as "Flash_Block_Manager"  
    participant PLANE as "PlaneBookKeepingType"
    participant BLOCK as "Block_Pool_Slot_Type"
    
    FTL->>FBM: "Invalidate_page_in_block(stream_id, page_address)"
    FBM->>PLANE: "Get plane record"
    FBM->>PLANE: "Invalid_pages_count++"
    FBM->>PLANE: "Valid_pages_count--"
    FBM->>BLOCK: "Invalid_page_count++"
    FBM->>BLOCK: "Set bit in Invalid_page_bitmap"
    FBM->>PLANE: "Check_bookkeeping_correctness()"
```

**Page Invalidation Sequence**

Sources: [src/ssd/Flash_Block_Manager.cpp:111-121](), [src/ssd/Flash_Block_Manager_Base.cpp:120-128]()

## Flash Memory Hierarchy Management

The block manager maintains a 4-dimensional array structure that mirrors the physical flash memory hierarchy:

```mermaid
graph TB
    subgraph "plane_manager Structure"
        PM["PlaneBookKeepingType****<br/>plane_manager"]
        
        subgraph "Dimension Hierarchy"
            CH["[channel_count]"]
            CHIP["[chip_no_per_channel]"] 
            DIE["[die_no_per_chip]"]
            PLANE["[plane_no_per_die]"]
        end
        
        PM --> CH
        CH --> CHIP  
        CHIP --> DIE
        DIE --> PLANE
        
        PLANE --> PBKT["PlaneBookKeepingType instance"]
    end
    
    subgraph "Physical Address Mapping"
        ADDR["Physical_Page_Address"]
        CID["ChannelID"]
        CHID["ChipID"] 
        DID["DieID"]
        PID["PlaneID"]
        
        ADDR --> CID
        ADDR --> CHID
        ADDR --> DID  
        ADDR --> PID
    end
    
    PBKT --> ADDR
```

**Flash Memory Hierarchy and Address Mapping**

Sources: [src/ssd/Flash_Block_Manager_Base.cpp:14-21](), [src/ssd/Flash_Block_Manager_Base.h:100]()

## Free Block Pool Management

### Dynamic Wear Leveling Integration

The free block pool uses a multimap structure that can optionally consider erase counts for wear leveling:

```mermaid
graph LR
    subgraph "Free Block Pool Operations"
        ADD["Add_to_free_block_pool()"]
        GET["Get_a_free_block()"]
        
        subgraph "Pool Structure"
            MAP["multimap&lt;key, Block_Pool_Slot_Type*&gt;"]
            KEY_WL["key = Erase_count<br/>(if dynamic WL enabled)"]
            KEY_NO["key = 0<br/>(if dynamic WL disabled)"]
        end
        
        ADD --> MAP
        GET --> MAP
        MAP --> KEY_WL
        MAP --> KEY_NO
    end
    
    subgraph "Selection Strategy"
        FIRST["begin()->second<br/>(lowest erase count first)"]
        REMOVE["erase(begin())"]
    end
    
    GET --> FIRST
    FIRST --> REMOVE
```

**Free Block Pool Management Strategy**

Sources: [src/ssd/Flash_Block_Manager_Base.cpp:135-144](), [src/ssd/Flash_Block_Manager_Base.cpp:105-118]()

## Integration with Garbage Collection

The Flash Block Manager closely coordinates with the garbage collection system to maintain adequate free space and trigger GC operations when needed.

| Integration Point | Function | Purpose |
|------------------|----------|---------|
| GC Trigger Check | `gc_and_wl_unit->Check_gc_required()` | Called after block allocation |
| Block Status Tracking | `Block_has_ongoing_gc_wl()` | Prevents conflicts during GC |
| GC State Management | `GC_WL_started()` / `GC_WL_finished()` | Coordinates GC operations |
| Conflict Resolution | `Can_execute_gc_wl()` | Ensures safe GC execution |

Sources: [src/ssd/Flash_Block_Manager.cpp:33](), [src/ssd/Flash_Block_Manager_Base.cpp:183-235]()

## Statistics and Monitoring

The block manager integrates with the statistics collection system to track block erase patterns and wear distribution:

```mermaid
graph TB
    subgraph "Statistics Integration"
        HIST["Stats::Block_erase_histogram"]
        ADDR["[ChannelID][ChipID][DieID][PlaneID]"]
        COUNT["[Erase_count]"]
        
        HIST --> ADDR
        ADDR --> COUNT
    end
    
    subgraph "Update Operations" 
        BEFORE["histogram[old_count]--"]
        ERASE["block->Erase()"]
        AFTER["histogram[new_count]++"]
        
        BEFORE --> ERASE
        ERASE --> AFTER
    end
```

**Block Erase Statistics Tracking**

Sources: [src/ssd/Flash_Block_Manager.cpp:141-143]()

---

# Page: Physical Layer

# Physical Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ssd/Address_Mapping_Unit_Base.cpp](src/ssd/Address_Mapping_Unit_Base.cpp)
- [src/ssd/Data_Cache_Manager_Base.cpp](src/ssd/Data_Cache_Manager_Base.cpp)
- [src/ssd/NVM_PHY_ONFI_NVDDR2.cpp](src/ssd/NVM_PHY_ONFI_NVDDR2.cpp)

</details>



The Physical Layer implements the lowest level of the SSD simulation stack, providing detailed modeling of ONFI (Open NAND Flash Interface) protocol communication and flash memory chip operations. This layer handles the physical timing characteristics, command execution, and data transfer operations between the flash controller and individual NAND flash memory chips.

For information about higher-level flash memory management, see [Flash Block Management](#5.6). For details about the transaction scheduling that feeds into this layer, see [Flash Translation Layer](#5.2).

## Architecture Overview

The Physical Layer implements a hierarchical flash memory structure following the ONFI standard, with precise timing models for NVDDR2 data rate communication.

```mermaid
graph TB
    subgraph "Physical Layer Controller"
        PHY["NVM_PHY_ONFI_NVDDR2"]
        BKT["bookKeepingTable[][]"]
        WAIT_Q["WaitingReadTX[]<br/>WaitingGCRead_TX[]<br/>WaitingMappingRead_TX[]<br/>WaitingCopybackWrites[]"]
    end
    
    subgraph "Channel Level"
        CH0["ONFI_Channel_NVDDR2[0]"]
        CH1["ONFI_Channel_NVDDR2[1]"]
        CHN["ONFI_Channel_NVDDR2[n]"]
    end
    
    subgraph "Chip Level"
        CHIP0["Flash_Chip[0]"]
        CHIP1["Flash_Chip[1]"]
        CHIPN["Flash_Chip[n]"]
    end
    
    subgraph "Die/Plane Level"
        DIE0["Die[0]"]
        DIE1["Die[1]"]
        PLANE0["Plane[0]"]
        PLANE1["Plane[1]"]
    end
    
    subgraph "Block/Page Level"
        BLOCK["Block"]
        PAGE["Page"]
    end
    
    PHY --> BKT
    PHY --> WAIT_Q
    PHY --> CH0
    PHY --> CH1
    PHY --> CHN
    
    CH0 --> CHIP0
    CH1 --> CHIP1
    CHN --> CHIPN
    
    CHIP0 --> DIE0
    CHIP0 --> DIE1
    CHIP1 --> PLANE0
    CHIP1 --> PLANE1
    
    DIE0 --> BLOCK
    PLANE0 --> BLOCK
    BLOCK --> PAGE
```

Sources: [src/ssd/NVM_PHY_ONFI_NVDDR2.cpp:10-42]()

## Core Classes and Data Structures

The Physical Layer is built around several key classes that manage the flash memory hierarchy and state tracking:

| Class | Purpose | Key Responsibilities |
|-------|---------|---------------------|
| `NVM_PHY_ONFI_NVDDR2` | Main controller | Command routing, timing coordination, transaction management |
| `ONFI_Channel_NVDDR2` | Channel communication | Bus status management, timing calculations |
| `ChipBookKeepingEntry` | Chip state tracking | Status, command execution timing, die management |
| `DieBookKeepingEntry` | Die state tracking | Active commands, transaction queues, suspend state |
| `Flash_Command` | Command representation | Command codes, addresses, metadata |

### Bookkeeping Structure

```mermaid
graph LR
    subgraph "ChipBookKeepingEntry"
        CHIP_STATUS["Status: ChipStatus"]
        EXEC_TIME["Expected_command_exec_finish_time"]
        TRANSFER_TIME["Last_transfer_finish_time"]
        DIE_RECORDS["Die_book_keeping_records[]"]
        ONGOING["OngoingDieCMDTransfers"]
        SUSPEND["HasSuspend"]
    end
    
    subgraph "DieBookKeepingEntry"
        ACTIVE_CMD["ActiveCommand: Flash_Command*"]
        ACTIVE_TXN["ActiveTransactions: list"]
        SUSPENDED_CMD["SuspendedCommand"]
        FREE_STATUS["Free: bool"]
        EXPECTED_FINISH["Expected_finish_time"]
        INTERLEAVED["DieInterleavedTime"]
    end
    
    DIE_RECORDS --> ACTIVE_CMD
    DIE_RECORDS --> ACTIVE_TXN
    DIE_RECORDS --> SUSPENDED_CMD
```

Sources: [src/ssd/NVM_PHY_ONFI_NVDDR2.cpp:18-41]()

## Command Processing Flow

The Physical Layer processes commands through a multi-stage pipeline that handles command transfer, execution, and data movement:

```mermaid
sequenceDiagram
    participant TSU as "Transaction Scheduling Unit"
    participant PHY as "NVM_PHY_ONFI_NVDDR2"
    participant CHAN as "ONFI_Channel_NVDDR2"
    participant CHIP as "Flash_Chip"
    
    TSU->>PHY: "Send_command_to_chip(transaction_list)"
    PHY->>PHY: "Check die availability & suspend if needed"
    PHY->>CHAN: "SetStatus(BusChannelStatus::BUSY)"
    
    alt Read Command
        PHY->>CHIP: "StartCMDXfer()"
        PHY->>PHY: "Register read_CMD_ADDR_TRANSFERRED event"
        Note over PHY: "Status: CMD_IN"
        PHY-->>CHIP: "Command execution"
        CHIP->>PHY: "handle_ready_signal_from_chip()"
        PHY->>CHIP: "StartDataOutXfer()"
        PHY->>PHY: "Register read_DATA_TRANSFERRED event"
        Note over PHY: "Status: DATA_OUT"
    else Write Command
        PHY->>CHIP: "StartCMDDataInXfer()"
        PHY->>PHY: "Register PROGRAM_CMD_ADDR_DATA_TRANSFERRED event"
        Note over PHY: "Status: CMD_DATA_IN"
        PHY-->>CHIP: "Program execution"
        CHIP->>PHY: "handle_ready_signal_from_chip()"
    end
    
    PHY->>CHAN: "SetStatus(BusChannelStatus::IDLE)"
    PHY->>TSU: "broadcastTransactionServicedSignal()"
```

Sources: [src/ssd/NVM_PHY_ONFI_NVDDR2.cpp:131-318](), [src/ssd/NVM_PHY_ONFI_NVDDR2.cpp:492-623]()

## Transaction Types and Command Mapping

The Physical Layer supports multiple transaction types, each mapped to specific ONFI command codes:

| Transaction Type | Single-Plane Command | Multi-Plane Command | Function |
|------------------|---------------------|---------------------|----------|
| `Transaction_Type::read` | `CMD_READ_PAGE` | `CMD_READ_PAGE_MULTIPLANE` | Page read operations |
| `Transaction_Type::WRITE` (Simple) | `CMD_PROGRAM_PAGE` | `CMD_PROGRAM_PAGE_MULTIPLANE` | Page program operations |
| `Transaction_Type::WRITE` (Copyback) | `CMD_READ_PAGE_COPYBACK` | `CMD_READ_PAGE_COPYBACK_MULTIPLANE` | GC copyback operations |
| `Transaction_Type::ERASE` | `CMD_ERASE_BLOCK` | `CMD_ERASE_BLOCK_MULTIPLANE` | Block erase operations |

### Command Execution State Machine

```mermaid
stateDiagram-v2
    [*] --> IDLE: "Initial state"
    
    IDLE --> CMD_IN: "Send_command_to_chip()"
    CMD_IN --> READING: "read_CMD_ADDR_TRANSFERRED"
    CMD_IN --> WRITING: "PROGRAM_CMD_ADDR_DATA_TRANSFERRED"
    CMD_IN --> ERASING: "ERASE_SETUP_COMPLETED"
    CMD_IN --> CMD_DATA_IN: "Program with data transfer"
    
    CMD_DATA_IN --> WRITING: "PROGRAM_CMD_ADDR_DATA_TRANSFERRED"
    
    READING --> WAIT_FOR_DATA_OUT: "handle_ready_signal_from_chip()"
    WAIT_FOR_DATA_OUT --> DATA_OUT: "transfer_read_data_from_chip()"
    DATA_OUT --> IDLE: "read_DATA_TRANSFERRED"
    
    WRITING --> IDLE: "handle_ready_signal_from_chip()"
    ERASING --> IDLE: "handle_ready_signal_from_chip()"
    
    IDLE --> WAIT_FOR_COPYBACK_CMD: "Copyback operation ready"
    WAIT_FOR_COPYBACK_CMD --> CMD_IN: "Issue copyback program"
```

Sources: [src/ssd/NVM_PHY_ONFI_NVDDR2.cpp:181-315](), [src/ssd/NVM_PHY_ONFI_NVDDR2.cpp:497-617]()

## Timing Models and Data Transfer

The Physical Layer implements detailed timing models for ONFI NVDDR2 protocol, including command transfer times and data transfer calculations:

### Timing Components

```mermaid
graph TB
    subgraph "Command Timing"
        READ_CMD["ReadCommandTime[plane_count]"]
        PROG_CMD["ProgramCommandTime[plane_count]"]
        ERASE_CMD["EraseCommandTime[plane_count]"]
    end
    
    subgraph "Data Transfer Timing"
        DATA_IN["NVDDR2DataInTransferTime()"]
        DATA_OUT["NVDDR2DataOutTransferTime()"]
        BURST["dram_burst_transfer_time_ddr"]
    end
    
    subgraph "Execution Timing"
        CHIP_EXEC["Get_command_execution_latency()"]
        SUSPEND_TIME["GetSuspendProgramTime()<br/>GetSuspendEraseTime()"]
    end
    
    READ_CMD --> DATA_OUT
    PROG_CMD --> DATA_IN
    CHIP_EXEC --> SUSPEND_TIME
```

### Transfer Time Calculations

The Physical Layer calculates transfer times based on data size and channel characteristics:

- **Data Input Transfer**: `NVDDR2DataInTransferTime(data_size, channel)` [src/ssd/NVM_PHY_ONFI_NVDDR2.cpp:230-231]()
- **Data Output Transfer**: `NVDDR2DataOutTransferTime(data_size, channel)` [src/ssd/NVM_PHY_ONFI_NVDDR2.cpp:631-634]()
- **Command Transfer**: Based on command type and plane count [src/ssd/NVM_PHY_ONFI_NVDDR2.cpp:195-205]()

Sources: [src/ssd/NVM_PHY_ONFI_NVDDR2.cpp:99-102](), [src/ssd/NVM_PHY_ONFI_NVDDR2.cpp:225-232]()

## Suspend and Resume Operations

The Physical Layer supports command suspension for QoS management, allowing high-priority operations to interrupt lower-priority ones:

```mermaid
graph LR
    subgraph "Suspend Process"
        SUSPEND_REQ["SuspendRequired = true"]
        SUSPEND_CMD["Issue suspend command"]
        SUSPEND_TIME["Calculate suspend time"]
        STORE_STATE["Store suspended state"]
    end
    
    subgraph "Resume Process"
        CHIP_IDLE["Chip becomes idle"]
        RESUME_CMD["send_resume_command_to_chip()"]
        RESTORE_STATE["Restore suspended state"]
        CONTINUE_EXEC["Continue execution"]
    end
    
    SUSPEND_REQ --> SUSPEND_CMD
    SUSPEND_CMD --> SUSPEND_TIME
    SUSPEND_TIME --> STORE_STATE
    
    CHIP_IDLE --> RESUME_CMD
    RESUME_CMD --> RESTORE_STATE
    RESTORE_STATE --> CONTINUE_EXEC
```

The suspend mechanism handles program and erase operations but explicitly does not support read suspension, as noted in the error handling code [src/ssd/NVM_PHY_ONFI_NVDDR2.cpp:158-167]().

Sources: [src/ssd/NVM_PHY_ONFI_NVDDR2.cpp:145-168](), [src/ssd/NVM_PHY_ONFI_NVDDR2.cpp:677-706]()

## Queue Management and Prioritization

The Physical Layer maintains separate queues for different transaction types to implement proper prioritization:

1. **Copyback Operations** (`WaitingCopybackWrites`) - Highest priority for GC operations
2. **Mapping Reads** (`WaitingMappingRead_TX`) - Second priority for address translation
3. **Regular Reads** (`WaitingReadTX`) - Third priority for user/cache reads  
4. **GC Reads** (`WaitingGCRead_TX`) - Lowest priority for garbage collection

The `Execute_simulator_event()` method processes these queues in priority order [src/ssd/NVM_PHY_ONFI_NVDDR2.cpp:438-486]().

Sources: [src/ssd/NVM_PHY_ONFI_NVDDR2.cpp:14-17](), [src/ssd/NVM_PHY_ONFI_NVDDR2.cpp:438-489]()

---

# Page: Examples and Use Cases

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fast18/data-cache-contention/workload-datacache-contention-flow-1.xml](fast18/data-cache-contention/workload-datacache-contention-flow-1.xml)
- [fast18/queue-fetch-size/ssdconfig-queue-fetch-size=1024.xml](fast18/queue-fetch-size/ssdconfig-queue-fetch-size=1024.xml)
- [fast18/queue-fetch-size/ssdconfig-queue-fetch-size=16.xml](fast18/queue-fetch-size/ssdconfig-queue-fetch-size=16.xml)
- [fast18/queue-fetch-size/workload-queue-fetch-size-flow-1-flow-2.xml](fast18/queue-fetch-size/workload-queue-fetch-size-flow-1-flow-2.xml)
- [fast18/queue-fetch-size/workload-queue-fetch-size-flow-1.xml](fast18/queue-fetch-size/workload-queue-fetch-size-flow-1.xml)
- [fast18/queue-fetch-size/workload-queue-fetch-size-flow-2.xml](fast18/queue-fetch-size/workload-queue-fetch-size-flow-2.xml)

</details>



This document presents practical examples demonstrating how to configure MQSim for specific research scenarios. These examples illustrate common SSD performance studies and show how to structure workload and device configurations to investigate particular aspects of SSD behavior.

For general configuration information, see [Configuration](#3). For details on running simulations, see [Running Your First Simulation](#2.2).

## Research Study Categories

MQSim includes several pre-configured research examples that demonstrate different types of SSD performance analysis. These examples are located in the `fast18/` directory and showcase systematic parameter studies commonly performed in SSD research.

### Queue Fetch Size Impact Study

The queue fetch size study examines how the `Queue_Fetch_Size` parameter affects SSD performance under varying I/O queue depths. This study demonstrates the interaction between host-side queue management and device-side fetch behavior.

```mermaid
graph TB
    subgraph "Queue Fetch Size Study Configuration"
        WL["Workload Files<br/>workload-queue-fetch-size-*.xml"]
        DEV["Device Config Files<br/>ssdconfig-queue-fetch-size=*.xml"]
    end
    
    subgraph "Parameter Variations"
        QFS["Queue_Fetch_Size<br/>16, 32, 64, 128, 256, 512, 1024"]
        QD["Average_No_of_Reqs_in_Queue<br/>8, 16, 32, 64, 128, 256"]
    end
    
    subgraph "Workload Characteristics"
        RT["Read_Percentage: 100"]
        AD["Address_Distribution: RANDOM_UNIFORM"]
        WS["Working_Set_Percentage: 50"]
        GT["Synthetic_Generator_Type: QUEUE_DEPTH"]
    end
    
    WL --> QD
    DEV --> QFS
    WL --> RT
    WL --> AD
    WL --> WS
    WL --> GT
    
    QFS -.-> QD
```

The study systematically varies two key parameters:
- **Queue Fetch Size**: Controls how many requests the device fetches from host queues at once
- **Queue Depth**: Controls the average number of outstanding requests in the I/O queue

| Configuration File | Queue Fetch Size | Purpose |
|-------------------|------------------|---------|
| `ssdconfig-queue-fetch-size=16.xml` | 16 | Low fetch size baseline |
| `ssdconfig-queue-fetch-size=1024.xml` | 1024 | High fetch size comparison |

Sources: [fast18/queue-fetch-size/ssdconfig-queue-fetch-size=16.xml:16](), [fast18/queue-fetch-size/ssdconfig-queue-fetch-size=1024.xml:16](), [fast18/queue-fetch-size/workload-queue-fetch-size-flow-1.xml:23]()

### Data Cache Contention Study

The data cache contention study demonstrates how multiple concurrent I/O flows compete for shared cache resources. This example shows the impact of cache sharing on performance when multiple applications access the same SSD simultaneously.

```mermaid
graph TB
    subgraph "Data Cache Contention Configuration"
        WL_DC["workload-datacache-contention-flow-1.xml"]
        FLOWS["6 Concurrent IO_Flow_Parameter_Set_Synthetic"]
    end
    
    subgraph "Shared Resources"
        CACHE["Device_Level_Data_Caching_Mode<br/>WRITE_CACHE"]
        CHANNELS["Channel_IDs: 0,1,2,3"]
        CHIPS["Chip_IDs: 0,1,2,3"]
    end
    
    subgraph "Contention Characteristics"
        WP["Read_Percentage: 0<br/>(Write-only workload)"]
        AD_HC["Address_Distribution<br/>RANDOM_HOTCOLD"]
        HR["Percentage_of_Hot_Region: 1"]
        IOO["Initial_Occupancy_Percentage: 75"]
    end
    
    WL_DC --> FLOWS
    FLOWS --> CACHE
    FLOWS --> CHANNELS
    FLOWS --> CHIPS
    FLOWS --> WP
    FLOWS --> AD_HC
    FLOWS --> HR
    FLOWS --> IOO
```

The contention study uses multiple identical flows that:
- Generate write-only traffic (`Read_Percentage: 0`)
- Target the same physical resources (channels, chips, dies, planes)
- Use hot/cold address distribution to create hotspots
- Share the same data cache through `WRITE_CACHE` mode

Sources: [fast18/data-cache-contention/workload-datacache-contention-flow-1.xml:6](), [fast18/data-cache-contention/workload-datacache-contention-flow-1.xml:14](), [fast18/data-cache-contention/workload-datacache-contention-flow-1.xml:15]()

## Configuration Pattern Analysis

### Synthetic Workload Parameter Structure

Both example studies use `IO_Flow_Parameter_Set_Synthetic` configurations with systematic parameter variations. The key configuration pattern involves:

```mermaid
graph LR
    subgraph "Core Parameters"
        PC["Priority_Class"]
        DCM["Device_Level_Data_Caching_Mode"]
        SGT["Synthetic_Generator_Type"]
    end
    
    subgraph "Resource Targeting"
        CID["Channel_IDs"]
        CHIP["Chip_IDs"] 
        DIE["Die_IDs"]
        PLANE["Plane_IDs"]
    end
    
    subgraph "Workload Characteristics"
        RP["Read_Percentage"]
        AD["Address_Distribution"]
        RS["Average_Request_Size"]
        QD["Average_No_of_Reqs_in_Queue"]
    end
    
    subgraph "Address Space Control"
        IOP["Initial_Occupancy_Percentage"]
        WSP["Working_Set_Percentage"]
        PHR["Percentage_of_Hot_Region"]
    end
    
    PC --> DCM
    DCM --> SGT
    CID --> CHIP
    CHIP --> DIE
    DIE --> PLANE
    RP --> AD
    AD --> RS
    RS --> QD
    IOP --> WSP
    WSP --> PHR
```

### Device Configuration Patterns

The device configurations demonstrate how to isolate specific subsystem behaviors:

| Parameter Category | Key Settings | Purpose |
|-------------------|--------------|---------|
| Host Interface | `HostInterface_Type: NVME`, `IO_Queue_Depth: 65535` | Enable high-performance host interface |
| Cache Management | `Caching_Mechanism: ADVANCED`, `Data_Cache_Sharing_Mode: SHARED` | Enable sophisticated caching behavior |
| Address Mapping | `Address_Mapping: PAGE_LEVEL`, `Ideal_Mapping_Table: true` | Focus on cache/queue effects, not mapping overhead |
| Flash Configuration | `Flash_Channel_Count: 8`, `Chip_No_Per_Channel: 4` | Provide sufficient backend parallelism |

Sources: [fast18/queue-fetch-size/ssdconfig-queue-fetch-size=16.xml:14](), [fast18/queue-fetch-size/ssdconfig-queue-fetch-size=16.xml:17](), [fast18/queue-fetch-size/ssdconfig-queue-fetch-size=16.xml:26]()

## Multi-Scenario Experimental Design

### Queue Depth Progression Study

The queue fetch size examples demonstrate a systematic experimental approach by varying `Average_No_of_Reqs_in_Queue` across multiple scenarios within the same workload file:

```mermaid
graph TB
    subgraph "Experimental Matrix"
        S1["IO_Scenario 1<br/>QD=8, QFS=8"]
        S2["IO_Scenario 2<br/>QD=8, QFS=16"] 
        S3["IO_Scenario 3<br/>QD=8, QFS=32"]
        S4["IO_Scenario 4<br/>QD=8, QFS=64"]
        S5["IO_Scenario 5<br/>QD=8, QFS=128"]
        S6["IO_Scenario 6<br/>QD=8, QFS=256"]
    end
    
    subgraph "Control Variables"
        CV1["Read_Percentage: 100"]
        CV2["Address_Distribution: RANDOM_UNIFORM"]
        CV3["Working_Set_Percentage: 50"]
        CV4["Same Seeds: 798, 6533"]
    end
    
    subgraph "Analysis Dimensions" 
        LAT["Latency Impact"]
        THRU["Throughput Impact"]
        UTIL["Resource Utilization"]
    end
    
    S1 --> LAT
    S2 --> LAT
    S3 --> THRU
    S4 --> THRU
    S5 --> UTIL
    S6 --> UTIL
    
    CV1 --> S1
    CV2 --> S2
    CV3 --> S3
    CV4 --> S4
```

This design enables researchers to isolate the impact of queue fetch size while holding other variables constant across scenarios.

Sources: [fast18/queue-fetch-size/workload-queue-fetch-size-flow-1-flow-2.xml:94](), [fast18/queue-fetch-size/workload-queue-fetch-size-flow-1-flow-2.xml:142](), [fast18/queue-fetch-size/workload-queue-fetch-size-flow-1-flow-2.xml:190]()

### Multi-Flow Contention Analysis

The data cache contention study uses multiple identical `IO_Flow_Parameter_Set_Synthetic` blocks within a single scenario to create controlled contention:

```mermaid
graph TB
    subgraph "Single IO_Scenario with 6 Flows"
        F1["Flow 1<br/>Seed: 798"]
        F2["Flow 2<br/>Seed: 798"]
        F3["Flow 3<br/>Seed: 798"] 
        F4["Flow 4<br/>Seed: 798"]
        F5["Flow 5<br/>Seed: 798"]
        F6["Flow 6<br/>Seed: 798"]
    end
    
    subgraph "Shared Cache Resource"
        DC["Data_Cache_Manager<br/>WRITE_CACHE mode"]
    end
    
    subgraph "Physical Resource Overlap"
        CH["Channels 0,1,2,3"]
        CHIP["Chips 0,1,2,3"]
        DIE["Dies 0,1"]
        PL["Planes 0,1"]
    end
    
    F1 --> DC
    F2 --> DC
    F3 --> DC
    F4 --> DC
    F5 --> DC
    F6 --> DC
    
    F1 --> CH
    F2 --> CH
    F3 --> CH
    
    CH --> CHIP
    CHIP --> DIE
    DIE --> PL
```

This configuration creates intentional resource contention to study cache performance under concurrent load.

Sources: [fast18/data-cache-contention/workload-datacache-contention-flow-1.xml:4-26](), [fast18/data-cache-contention/workload-datacache-contention-flow-1.xml:28-51](), [fast18/data-cache-contention/workload-datacache-contention-flow-1.xml:7]()

---

# Page: Queue Fetch Size Study

# Queue Fetch Size Study

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fast18/queue-fetch-size/ssdconfig-queue-fetch-size=1024.xml](fast18/queue-fetch-size/ssdconfig-queue-fetch-size=1024.xml)
- [fast18/queue-fetch-size/ssdconfig-queue-fetch-size=16.xml](fast18/queue-fetch-size/ssdconfig-queue-fetch-size=16.xml)
- [fast18/queue-fetch-size/workload-queue-fetch-size-flow-1-flow-2.xml](fast18/queue-fetch-size/workload-queue-fetch-size-flow-1-flow-2.xml)
- [fast18/queue-fetch-size/workload-queue-fetch-size-flow-1.xml](fast18/queue-fetch-size/workload-queue-fetch-size-flow-1.xml)
- [fast18/queue-fetch-size/workload-queue-fetch-size-flow-2.xml](fast18/queue-fetch-size/workload-queue-fetch-size-flow-2.xml)

</details>



## Purpose and Scope

This document describes an example research study that examines the impact of the queue fetch size parameter on SSD performance using MQSim. The study demonstrates how to configure and execute systematic parameter sweeps to analyze the interaction between host-side queue depth and device-side queue fetch size settings. 

For general workload configuration principles, see [Workload Configuration](#3.1). For device parameter configuration, see [Device Configuration](#3.2). For host interface implementation details, see [Host Interface Layer](#5.1).

## Study Overview

The queue fetch size study investigates how the `Queue_Fetch_Size` parameter affects SSD performance under varying queue depth conditions. This parameter controls how many I/O requests the SSD device fetches from the host interface queues in a single operation, which can significantly impact both latency and throughput characteristics.

The study explores two main dimensions:
- **Queue Fetch Size**: Device-side parameter controlling batch fetching behavior
- **Queue Depth**: Host-side parameter controlling the number of outstanding requests

```mermaid
graph TB
    subgraph "Host System"
        APP["Application"]
        IOQ["I/O Queue"]
        HI_HOST["Host Interface"]
    end
    
    subgraph "SSD Device"
        HI_DEV["Host_Interface_NVMe"]
        RFU["Request Fetch Unit"]
        QFS["Queue_Fetch_Size Parameter"]
        ISM["Input Stream Manager"]
        FTL["Flash Translation Layer"]
    end
    
    APP --> IOQ
    IOQ --> HI_HOST
    HI_HOST --> HI_DEV
    HI_DEV --> RFU
    QFS --> RFU
    RFU --> ISM
    ISM --> FTL
    
    IOQ -.-> |"Average_No_of_Reqs_in_Queue"| IOQ
    RFU -.-> |"Queue_Fetch_Size"| RFU
```

**Sources:** [fast18/queue-fetch-size/ssdconfig-queue-fetch-size=16.xml:16](), [fast18/queue-fetch-size/workload-queue-fetch-size-flow-2.xml:23-48]()

## Configuration Structure

The study uses a systematic configuration approach with separate files for workload scenarios and device parameters. Each configuration combination tests different queue depth values against specific queue fetch size settings.

```mermaid
graph LR
    subgraph "Workload Configurations"
        WL1["workload-queue-fetch-size-flow-1.xml"]
        WL2["workload-queue-fetch-size-flow-2.xml"] 
        WL12["workload-queue-fetch-size-flow-1-flow-2.xml"]
    end
    
    subgraph "Device Configurations"
        DEV16["ssdconfig-queue-fetch-size=16.xml"]
        DEV1024["ssdconfig-queue-fetch-size=1024.xml"]
    end
    
    subgraph "Parameter Matrix"
        QD["Queue Depths: 8,16,32,64,128,256"]
        QFS["Queue Fetch Sizes: 16,1024"]
    end
    
    WL1 --> QD
    WL2 --> QD  
    WL12 --> QD
    DEV16 --> QFS
    DEV1024 --> QFS
```

**Sources:** [fast18/queue-fetch-size/workload-queue-fetch-size-flow-1.xml](), [fast18/queue-fetch-size/ssdconfig-queue-fetch-size=16.xml](), [fast18/queue-fetch-size/ssdconfig-queue-fetch-size=1024.xml]()

## Workload Configuration Parameters

The study uses synthetic workload generation with `QUEUE_DEPTH` type generators. Each scenario varies the queue depth while maintaining consistent workload characteristics.

### Key Workload Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `Synthetic_Generator_Type` | `QUEUE_DEPTH` | Maintains constant queue depth |
| `Read_Percentage` | `100` | Pure read workload |
| `Address_Distribution` | `RANDOM_UNIFORM` | Uniform random access pattern |
| `Average_Request_Size` | `8` | 8KB requests |
| `Working_Set_Percentage` | `50` | 50% of device capacity |
| `Initial_Occupancy_Percentage` | `75` | Pre-filled device state |

### Queue Depth Variations

The study tests queue depths across multiple scenarios:

```mermaid
graph TD
    subgraph "IO_Scenario Progression"
        S1["Scenario 1: QD=8"]
        S2["Scenario 2: QD=16"] 
        S3["Scenario 3: QD=32"]
        S4["Scenario 4: QD=64"]
        S5["Scenario 5: QD=128"]
        S6["Scenario 6: QD=256"]
    end
    
    S1 --> S2 --> S3 --> S4 --> S5 --> S6
    
    subgraph "Flow Configurations"
        F1["Single Flow Studies"]
        F2["Dual Flow Studies"]
    end
    
    S1 -.-> F1
    S1 -.-> F2
```

**Sources:** [fast18/queue-fetch-size/workload-queue-fetch-size-flow-2.xml:23-149](), [fast18/queue-fetch-size/workload-queue-fetch-size-flow-1-flow-2.xml:46-94]()

## Device Configuration Parameters

The device configuration files specify the `Queue_Fetch_Size` parameter within the `Device_Parameter_Set` section, along with comprehensive SSD device settings.

### Queue Fetch Size Settings

| Configuration File | Queue Fetch Size | Purpose |
|-------------------|------------------|---------|
| `ssdconfig-queue-fetch-size=16.xml` | 16 | Small batch fetching |
| `ssdconfig-queue-fetch-size=1024.xml` | 1024 | Large batch fetching |

### Device Architecture Parameters

The study uses a consistent device configuration across all tests:

```mermaid
graph TB
    subgraph "Host Interface"
        HIT["HostInterface_Type: NVME"]
        QD["IO_Queue_Depth: 65535"]
        QFS["Queue_Fetch_Size: 16/1024"]
    end
    
    subgraph "Cache Configuration"
        CM["Caching_Mechanism: ADVANCED"]
        CSM["Data_Cache_Sharing_Mode: SHARED"]
        CC["Data_Cache_Capacity: 268MB"]
    end
    
    subgraph "Flash Configuration"
        FCC["Flash_Channel_Count: 8"]
        CPC["Chip_No_Per_Channel: 4"]
        DPC["Die_No_Per_Chip: 2"]
        PPD["Plane_No_Per_Die: 2"]
    end
    
    HIT --> CM
    QFS --> CM
    CM --> FCC
```

**Sources:** [fast18/queue-fetch-size/ssdconfig-queue-fetch-size=16.xml:14-48](), [fast18/queue-fetch-size/ssdconfig-queue-fetch-size=1024.xml:14-48]()

## Multi-Flow Study Configurations

The study includes scenarios with multiple concurrent I/O flows to examine contention effects. The dual-flow configuration uses different random seeds to create independent access patterns.

### Flow Parameter Differences

| Flow | Seed | Queue Depth Variation |
|------|------|----------------------|
| Flow 1 | 798 | Constant at 8 |
| Flow 2 | 6533 | Variable (8,16,32,64,128,256) |

```mermaid
sequenceDiagram
    participant Host as "Host System"
    participant Flow1 as "IO_Flow_1 (Seed:798)"
    participant Flow2 as "IO_Flow_2 (Seed:6533)" 
    participant SSD as "SSD Device"
    
    Host->>Flow1: Generate requests (QD=8)
    Host->>Flow2: Generate requests (QD=variable)
    
    Flow1->>SSD: Submit I/O requests
    Flow2->>SSD: Submit I/O requests
    
    Note over SSD: Queue_Fetch_Size determines<br/>batch processing behavior
    
    SSD->>Flow1: Complete requests
    SSD->>Flow2: Complete requests
```

**Sources:** [fast18/queue-fetch-size/workload-queue-fetch-size-flow-1-flow-2.xml:22-45](), [fast18/queue-fetch-size/workload-queue-fetch-size-flow-1-flow-2.xml:70-93]()

## Running the Study

To execute this queue fetch size study, run MQSim with the appropriate configuration file combinations:

### Single Flow Experiments
```bash
# Low queue fetch size with varying queue depths
./MQSim -i workload-queue-fetch-size-flow-2.xml -d ssdconfig-queue-fetch-size=16.xml

# High queue fetch size with varying queue depths  
./MQSim -i workload-queue-fetch-size-flow-2.xml -d ssdconfig-queue-fetch-size=1024.xml
```

### Dual Flow Experiments
```bash
# Multi-flow contention with small fetch size
./MQSim -i workload-queue-fetch-size-flow-1-flow-2.xml -d ssdconfig-queue-fetch-size=16.xml

# Multi-flow contention with large fetch size
./MQSim -i workload-queue-fetch-size-flow-1-flow-2.xml -d ssdconfig-queue-fetch-size=1024.xml
```

The simulation will automatically execute all scenarios defined in the workload file, producing performance results for each queue depth configuration.

**Sources:** [fast18/queue-fetch-size/workload-queue-fetch-size-flow-2.xml](), [fast18/queue-fetch-size/ssdconfig-queue-fetch-size=16.xml]()

## Key Study Parameters

This table summarizes the primary parameters being studied and their impact on SSD behavior:

| Parameter Category | Parameter Name | Values Tested | Impact |
|-------------------|----------------|---------------|---------|
| Host Interface | `Average_No_of_Reqs_in_Queue` | 8, 16, 32, 64, 128, 256 | Controls outstanding request count |
| Device Interface | `Queue_Fetch_Size` | 16, 1024 | Controls batch processing efficiency |
| Workload | `Read_Percentage` | 100 | Eliminates write complexity |
| Workload | `Address_Distribution` | `RANDOM_UNIFORM` | Tests worst-case access patterns |
| Device | `IO_Queue_Depth` | 65535 | Ensures queue depth is not limiting factor |

The study demonstrates how to systematically vary these parameters to understand their performance implications and identify optimal configurations for different workload scenarios.

**Sources:** [fast18/queue-fetch-size/workload-queue-fetch-size-flow-2.xml:13-25](), [fast18/queue-fetch-size/ssdconfig-queue-fetch-size=16.xml:15-16]()

---

# Page: Data Cache Contention Study

# Data Cache Contention Study

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fast18/data-cache-contention/workload-datacache-contention-flow-1.xml](fast18/data-cache-contention/workload-datacache-contention-flow-1.xml)

</details>



## Purpose and Scope

This document demonstrates how to configure and execute a data cache contention study using MQSim. The study examines the performance impact when multiple concurrent I/O flows compete for shared data cache resources in the SSD device. This example shows how to set up synthetic workloads that intentionally create cache contention scenarios to evaluate cache management effectiveness and identify performance bottlenecks.

For detailed information about the data cache management implementation, see [Data Cache Management](#5.4). For general workload configuration principles, see [Workload Configuration](#3.1).

## Data Cache Contention Overview

Data cache contention occurs when multiple I/O flows simultaneously attempt to access the SSD's DRAM cache, leading to resource conflicts and potential performance degradation. In MQSim, the `Data_Cache_Manager` component handles cache allocation, eviction policies, and sharing strategies across concurrent flows.

### Cache Contention Scenarios

The following diagram illustrates the typical data cache contention scenario:

**Data Cache Contention Architecture**
```mermaid
graph TB
    subgraph "Host System"
        Flow1["IO_Flow_1<br/>Write-Heavy"]
        Flow2["IO_Flow_2<br/>Write-Heavy"]
        Flow3["IO_Flow_3<br/>Write-Heavy"]
        Flow4["IO_Flow_4<br/>Write-Heavy"]
        Flow5["IO_Flow_5<br/>Write-Heavy"]
        Flow6["IO_Flow_6<br/>Write-Heavy"]
    end
    
    subgraph "SSD Device"
        HI["Host_Interface_NVMe<br/>Request Processing"]
        DCM["Data_Cache_Manager<br/>WRITE_CACHE Mode"]
        CachePool["DRAM Cache Pool<br/>Shared Resource"]
        FTL["Flash_Translation_Layer"]
    end
    
    subgraph "Cache Management"
        Alloc["Cache Allocation"]
        Evict["Cache Eviction"]
        Share["Cache Sharing Policy"]
    end
    
    Flow1 --> HI
    Flow2 --> HI
    Flow3 --> HI
    Flow4 --> HI
    Flow5 --> HI
    Flow6 --> HI
    
    HI --> DCM
    DCM --> Alloc
    DCM --> Evict
    DCM --> Share
    
    Alloc --> CachePool
    Evict --> CachePool
    Share --> CachePool
    
    CachePool --> FTL
```

Sources: [fast18/data-cache-contention/workload-datacache-contention-flow-1.xml:1-153]()

## Example Configuration

The data cache contention study uses a specific workload configuration that creates multiple concurrent I/O flows competing for cache resources. The example configuration demonstrates write-heavy workloads with identical characteristics to maximize contention.

### Workload Parameters

The contention study workload includes six identical I/O flows with the following key parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `Priority_Class` | HIGH | Ensures flows compete at same priority level |
| `Device_Level_Data_Caching_Mode` | WRITE_CACHE | Enables write caching for contention |
| `Read_Percentage` | 0 | Pure write workload maximizes cache pressure |
| `Address_Distribution` | RANDOM_HOTCOLD | Creates realistic access patterns |
| `Average_Request_Size` | 8 | Fixed size for consistent cache utilization |
| `Average_No_of_Reqs_in_Queue` | 8 | Maintains steady queue depth |
| `Working_Set_Percentage` | 1 | Small working set increases contention |

**I/O Flow Configuration Details**
```mermaid
graph LR
    subgraph "Flow Configuration"
        Gen["Synthetic_Generator_Type<br/>QUEUE_DEPTH"]
        Addr["Address_Distribution<br/>RANDOM_HOTCOLD"]
        Size["Request_Size_Distribution<br/>FIXED = 8"]
        Cache["Device_Level_Data_Caching_Mode<br/>WRITE_CACHE"]
    end
    
    subgraph "Target Resources"
        Chan["Channel_IDs<br/>0,1,2,3"]
        Chip["Chip_IDs<br/>0,1,2,3"]
        Die["Die_IDs<br/>0,1"]
        Plane["Plane_IDs<br/>0,1"]
    end
    
    subgraph "Contention Parameters"
        Occ["Initial_Occupancy_Percentage<br/>75%"]
        Work["Working_Set_Percentage<br/>1%"]
        Hot["Percentage_of_Hot_Region<br/>1%"]
    end
    
    Gen --> Chan
    Addr --> Chip
    Size --> Die
    Cache --> Plane
    
    Chan --> Occ
    Chip --> Work
    Die --> Hot
```

Sources: [fast18/data-cache-contention/workload-datacache-contention-flow-1.xml:4-26](), [fast18/data-cache-contention/workload-datacache-contention-flow-1.xml:29-51]()

### Flow Multiplication Strategy

The configuration file defines six identical `IO_Scenario` blocks, each containing an `IO_Flow_Parameter_Set_Synthetic` with identical parameters. This approach creates multiple concurrent flows that:

1. **Share Target Resources**: All flows target the same channels (0-3), chips (0-3), dies (0-1), and planes (0-1)
2. **Use Same Cache Mode**: All flows use `WRITE_CACHE` mode, forcing competition for write cache space
3. **Generate Similar Patterns**: Identical seeds and parameters ensure predictable contention patterns
4. **Maintain High Load**: Queue depth of 8 requests per flow creates sustained pressure

Sources: [fast18/data-cache-contention/workload-datacache-contention-flow-1.xml:28-52](), [fast18/data-cache-contention/workload-datacache-contention-flow-1.xml:53-77](), [fast18/data-cache-contention/workload-datacache-contention-flow-1.xml:78-102]()

## Setting Up the Contention Study

### Configuration Files Required

To execute the data cache contention study, you need two primary configuration files:

1. **Workload Configuration**: Defines the I/O flows that create contention
2. **Device Configuration**: Specifies SSD parameters including cache size and policies

### Workload Configuration Structure

The workload file structure follows this pattern:

```xml
<MQSim_IO_Scenarios>
    <IO_Scenario>
        <IO_Flow_Parameter_Set_Synthetic>
            <Device_Level_Data_Caching_Mode>WRITE_CACHE</Device_Level_Data_Caching_Mode>
            <Read_Percentage>0</Read_Percentage>
            <Address_Distribution>RANDOM_HOTCOLD</Address_Distribution>
            <Average_No_of_Reqs_in_Queue>8</Average_No_of_Reqs_in_Queue>
        </IO_Flow_Parameter_Set_Synthetic>
    </IO_Scenario>
    <!-- Repeat for additional flows -->
</MQSim_IO_Scenarios>
```

### Key Contention Parameters

The following parameters control the intensity and characteristics of cache contention:

**Cache Pressure Parameters:**
- `Device_Level_Data_Caching_Mode`: Set to `WRITE_CACHE` to enable write caching
- `Working_Set_Percentage`: Lower values (1%) increase cache pressure
- `Initial_Occupancy_Percentage`: Higher values (75%) reduce available free space

**Flow Coordination Parameters:**
- `Priority_Class`: Set to `HIGH` for all flows to ensure equal competition
- `Seed`: Use identical seeds (798) for reproducible contention patterns
- `Channel_IDs`, `Chip_IDs`: Target same physical resources across flows

Sources: [fast18/data-cache-contention/workload-datacache-contention-flow-1.xml:6-11](), [fast18/data-cache-contention/workload-datacache-contention-flow-1.xml:22-24]()

## Execution and Analysis

### Running the Contention Study

Execute the simulation using the contention workload configuration:

```bash
./MQSim -i ssdconfig.xml -w workload-datacache-contention-flow-1.xml
```

### Key Metrics to Monitor

The data cache contention study should focus on the following performance indicators:

| Metric Category | Specific Metrics | Relevance |
|----------------|------------------|-----------|
| Cache Performance | Cache hit ratio, Cache utilization | Direct contention impact |
| Flow Performance | Per-flow latency, Per-flow throughput | Fairness and degradation |
| Queue Behavior | Queue depth distribution, Wait times | Bottleneck identification |
| Resource Utilization | Channel utilization, Bandwidth usage | Backend impact |

### Cache Contention Flow Diagram

The following diagram shows how requests flow through the cache management system during contention:

**Cache Request Processing During Contention**
```mermaid
sequenceDiagram
    participant F1 as "IO_Flow_1"
    participant F2 as "IO_Flow_2"
    participant F6 as "IO_Flow_6"
    participant HI as "Host_Interface_NVMe"
    participant DCM as "Data_Cache_Manager"
    participant Cache as "DRAM_Cache_Pool"
    participant FTL as "Flash_Translation_Layer"
    
    F1->>HI: "Write Request 1"
    F2->>HI: "Write Request 2"
    F6->>HI: "Write Request 6"
    
    HI->>DCM: "Cache Allocation Request"
    HI->>DCM: "Cache Allocation Request"
    HI->>DCM: "Cache Allocation Request"
    
    DCM->>Cache: "Check Available Space"
    Cache-->>DCM: "Limited Space Available"
    
    DCM->>DCM: "Apply Eviction Policy"
    DCM->>Cache: "Allocate Cache Entries"
    Cache-->>DCM: "Allocation Status"
    
    DCM-->>HI: "Cache Ready/Busy"
    HI-->>F1: "Request Queued/Processed"
    HI-->>F2: "Request Queued/Processed"
    HI-->>F6: "Request Queued/Processed"
    
    Note over DCM,Cache: "Cache Contention<br/>Multiple flows compete"
    
    DCM->>FTL: "Flush to Flash"
    FTL-->>DCM: "Flush Complete"
```

Sources: [fast18/data-cache-contention/workload-datacache-contention-flow-1.xml:4-26](), [fast18/data-cache-contention/workload-datacache-contention-flow-1.xml:104-126]()

### Expected Contention Behaviors

During the cache contention study, expect to observe:

1. **Cache Thrashing**: Frequent evictions due to multiple flows competing for limited cache space
2. **Flow Interference**: Performance degradation in individual flows due to shared resource competition  
3. **Queue Buildup**: Increased queue depths as cache allocation becomes a bottleneck
4. **Uneven Performance**: Potential unfairness between flows depending on cache sharing policies

### Analysis Recommendations

To effectively analyze cache contention results:

1. **Compare Single vs. Multiple Flows**: Run identical single-flow configurations to establish baseline performance
2. **Vary Cache Sizes**: Test different cache configurations to identify optimal sizing
3. **Monitor Cache Policies**: Evaluate different eviction and sharing strategies
4. **Examine Temporal Patterns**: Analyze how contention evolves over simulation time

Sources: [fast18/data-cache-contention/workload-datacache-contention-flow-1.xml:1-153]()

---

# Page: Backend Contention Study

# Backend Contention Study

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fast18/backend-contention/workload-backend-contention-flow-1-flow-2.xml](fast18/backend-contention/workload-backend-contention-flow-1-flow-2.xml)
- [fast18/backend-contention/workload-backend-contention-flow-1.xml](fast18/backend-contention/workload-backend-contention-flow-1.xml)

</details>



This document demonstrates how to configure and conduct backend contention studies using MQSim. Backend contention occurs when multiple I/O flows compete for shared flash memory resources including channels, chips, dies, and planes in the SSD's physical backend.

For information about I/O flow configuration, see [I/O Flow Management](#4.1). For details about the physical flash memory hierarchy, see [Physical Layer](#5.7). For general workload configuration principles, see [Workload Configuration](#3.1).

## Study Overview

Backend contention analysis examines how concurrent I/O flows interfere with each other when accessing the same physical flash memory resources. This study compares single-flow scenarios against dual-flow scenarios with varying queue depths to measure the performance impact of resource contention.

The study uses two primary configuration files:
- Single-flow baseline: [fast18/backend-contention/workload-backend-contention-flow-1.xml:1-216]()
- Dual-flow contention: [fast18/backend-contention/workload-backend-contention-flow-1-flow-2.xml:1-388]()

## Backend Contention Architecture

```mermaid
graph TB
    subgraph "Host Layer"
        F1["Flow 1<br/>(Seed: 798)"]
        F2["Flow 2<br/>(Seed: 6533)"]
    end
    
    subgraph "SSD Backend Resources"
        subgraph "Channel 0"
            C0_CHIP0["Chip 0"]
            C0_CHIP1["Chip 1"]
        end
        subgraph "Channel 1"
            C1_CHIP0["Chip 0"]
            C1_CHIP1["Chip 1"]
        end
        subgraph "..."
            DOTS["..."]
        end
        subgraph "Channel 7"
            C7_CHIP0["Chip 0"]
            C7_CHIP1["Chip 1"]
        end
    end
    
    subgraph "Physical Resources per Chip"
        subgraph "Dies"
            DIE0["Die 0"]
            DIE1["Die 1"]
        end
        subgraph "Planes per Die"
            PLANE0["Plane 0"]
            PLANE1["Plane 1"]
        end
    end
    
    F1 --> C0_CHIP0
    F1 --> C1_CHIP0
    F1 --> C7_CHIP0
    F2 --> C0_CHIP1
    F2 --> C1_CHIP1
    F2 --> C7_CHIP1
    
    C0_CHIP0 --> DIE0
    C0_CHIP1 --> DIE1
    DIE0 --> PLANE0
    DIE1 --> PLANE1
    
    style F1 fill:#f9f9f9
    style F2 fill:#f9f9f9
```

Sources: [fast18/backend-contention/workload-backend-contention-flow-1-flow-2.xml:7-10](), [fast18/backend-contention/workload-backend-contention-flow-1-flow-2.xml:31-34]()

## Experimental Configuration

### Physical Resource Allocation

Both workloads access the same physical resource space, creating contention for backend resources:

| Resource Type | Configuration | Total Resources |
|---------------|---------------|-----------------|
| Channels | 0,1,2,3,4,5,6,7 | 8 channels |
| Chips per Channel | 0,1 | 2 chips |
| Dies per Chip | 0,1 | 2 dies |
| Planes per Die | 0,1 | 2 planes |

Sources: [fast18/backend-contention/workload-backend-contention-flow-1-flow-2.xml:7-10](), [fast18/backend-contention/workload-backend-contention-flow-1-flow-2.xml:31-34]()

### Workload Characteristics

```mermaid
graph LR
    subgraph "IO_Flow_Parameter_Set_Synthetic"
        PRIO["Priority_Class: HIGH"]
        CACHE["Device_Level_Data_Caching_Mode: WRITE_CACHE"]
        GEN["Synthetic_Generator_Type: QUEUE_DEPTH"]
        READ["Read_Percentage: 100"]
        ADDR["Address_Distribution: RANDOM_UNIFORM"]
        SIZE["Average_Request_Size: 8 pages"]
        ALIGN["Address_Alignment_Unit: 16"]
    end
    
    subgraph "Flow Differentiation"
        SEED1["Flow 1 Seed: 798"]
        SEED2["Flow 2 Seed: 6533"]
        QD_VAR["Queue Depth: Variable"]
    end
    
    PRIO --> SEED1
    CACHE --> SEED2
    GEN --> QD_VAR
```

Sources: [fast18/backend-contention/workload-backend-contention-flow-1-flow-2.xml:5-25](), [fast18/backend-contention/workload-backend-contention-flow-1-flow-2.xml:29-50]()

## Study Structure

### Single-Flow Baseline

The baseline configuration uses identical flows across multiple scenarios to establish performance without contention:

```mermaid
graph TD
    subgraph "Baseline Scenarios"
        S1["Scenario 1<br/>Single Flow<br/>Queue Depth: 2"]
        S2["Scenario 2<br/>Single Flow<br/>Queue Depth: 2"]
        S3["Scenario 3<br/>Single Flow<br/>Queue Depth: 2"]
        SDOTS["..."]
        S8["Scenario 8<br/>Single Flow<br/>Queue Depth: 2"]
    end
    
    subgraph "Common Parameters"
        SEED["Seed: 798"]
        INTENSITY["Intensity: 32768"]
        QUEUE["Average_No_of_Reqs_in_Queue: 2"]
    end
    
    SEED --> S1
    SEED --> S2
    SEED --> S3
    SEED --> S8
    
    INTENSITY --> S1
    INTENSITY --> S2
    INTENSITY --> S3
    INTENSITY --> S8
```

Sources: [fast18/backend-contention/workload-backend-contention-flow-1.xml:4-27](), [fast18/backend-contention/workload-backend-contention-flow-1.xml:30-53]()

### Dual-Flow Contention Analysis

The contention study introduces a second flow with progressively increasing queue depths:

```mermaid
graph TD
    subgraph "Contention Scenarios"
        SC1["Scenario 1<br/>Flow 1: QD=2<br/>Flow 2: QD=2"]
        SC2["Scenario 2<br/>Flow 1: QD=2<br/>Flow 2: QD=4"]
        SC3["Scenario 3<br/>Flow 1: QD=2<br/>Flow 2: QD=8"]
        SC4["Scenario 4<br/>Flow 1: QD=2<br/>Flow 2: QD=16"]
        SC5["Scenario 5<br/>Flow 1: QD=2<br/>Flow 2: QD=32"]
        SC6["Scenario 6<br/>Flow 1: QD=2<br/>Flow 2: QD=64"]
        SC7["Scenario 7<br/>Flow 1: QD=2<br/>Flow 2: QD=128"]
        SC8["Scenario 8<br/>Flow 1: QD=2<br/>Flow 2: QD=256"]
    end
    
    subgraph "Flow Characteristics"
        F1_CONST["Flow 1 (Seed 798)<br/>Constant: QD=2"]
        F2_VAR["Flow 2 (Seed 6533)<br/>Variable Queue Depth"]
    end
    
    F1_CONST --> SC1
    F1_CONST --> SC2
    F1_CONST --> SC3
    F1_CONST --> SC4
    F1_CONST --> SC5
    F1_CONST --> SC6
    F1_CONST --> SC7
    F1_CONST --> SC8
    
    F2_VAR --> SC1
    F2_VAR --> SC2
    F2_VAR --> SC3
    F2_VAR --> SC4
    F2_VAR --> SC5
    F2_VAR --> SC6
    F2_VAR --> SC7
    F2_VAR --> SC8
```

Sources: [fast18/backend-contention/workload-backend-contention-flow-1-flow-2.xml:23-50](), [fast18/backend-contention/workload-backend-contention-flow-1-flow-2.xml:95-98](), [fast18/backend-contention/workload-backend-contention-flow-1-flow-2.xml:143-146](), [fast18/backend-contention/workload-backend-contention-flow-1-flow-2.xml:191-194](), [fast18/backend-contention/workload-backend-contention-flow-1-flow-2.xml:239-242](), [fast18/backend-contention/workload-backend-contention-flow-1-flow-2.xml:287-290](), [fast18/backend-contention/workload-backend-contention-flow-1-flow-2.xml:335-338](), [fast18/backend-contention/workload-backend-contention-flow-1-flow-2.xml:383-386]()

## Key Configuration Parameters

### Resource Targeting

Both flows target the complete physical resource space, ensuring maximum contention potential:

- `Channel_IDs`: "0,1,2,3,4,5,6,7" - All 8 channels
- `Chip_IDs`: "0,1" - Both chips per channel  
- `Die_IDs`: "0,1" - Both dies per chip
- `Plane_IDs`: "0,1" - Both planes per die

Sources: [fast18/backend-contention/workload-backend-contention-flow-1-flow-2.xml:7-10]()

### Workload Generation

- `Synthetic_Generator_Type`: "QUEUE_DEPTH" - Queue depth-based generation
- `Read_Percentage`: 100 - Read-only workload
- `Address_Distribution`: "RANDOM_UNIFORM" - Random address access
- `Average_Request_Size`: 8 - Fixed 8-page requests
- `Generated_Aligned_Addresses`: true - Address alignment enabled

Sources: [fast18/backend-contention/workload-backend-contention-flow-1-flow-2.xml:13-20]()

### Flow Differentiation

The two flows are differentiated by random seeds to ensure different access patterns while maintaining identical other characteristics:

- Flow 1: `Seed`: 798, `Average_No_of_Reqs_in_Queue`: 2 (constant)
- Flow 2: `Seed`: 6533, `Average_No_of_Reqs_in_Queue`: varies (2, 4, 8, 16, 32, 64, 128, 256)

Sources: [fast18/backend-contention/workload-backend-contention-flow-1-flow-2.xml:22-23](), [fast18/backend-contention/workload-backend-contention-flow-1-flow-2.xml:46-47]()

## Running the Study

To execute this backend contention study:

1. Use the single-flow configuration for baseline measurements
2. Run the dual-flow configuration to measure contention effects
3. Compare performance metrics between scenarios to quantify contention impact
4. Analyze how increasing queue depth in Flow 2 affects both flows' performance

The study will demonstrate how resource contention in the SSD backend affects overall system performance as competing workloads increase their demands on shared physical resources.

Sources: [fast18/backend-contention/workload-backend-contention-flow-1.xml:1-216](), [fast18/backend-contention/workload-backend-contention-flow-1-flow-2.xml:1-388]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MQSim.vcxproj](MQSim.vcxproj)
- [MQSim.vcxproj.filters](MQSim.vcxproj.filters)
- [MQSim.vcxproj.user](MQSim.vcxproj.user)
- [Makefile](Makefile)

</details>



This document provides guidance for developers who want to extend, modify, or contribute to the MQSim SSD simulation framework. It covers the codebase structure, architectural patterns, key extension points, and development practices.

For information about configuring and running simulations, see [Configuration](#3). For detailed documentation of individual subsystems, see [SSD Device](#5) and [Host System](#4).

## Code Organization

MQSim is organized into a modular hierarchy of directories, each containing related functionality. The codebase follows a clear separation between simulation orchestration, host-side modeling, and device-side modeling.

### Directory Structure

```mermaid
graph TD
    ROOT["MQSim Root"]
    SRC["src/"]
    
    EXEC["exec/"]
    HOST["host/"] 
    NVMCHIP["nvm_chip/"]
    FLASH["flash_memory/"]
    SIM["sim/"]
    SSD["ssd/"]
    UTILS["utils/"]
    RAPIDXML["rapidxml/"]
    
    ROOT --> SRC
    SRC --> EXEC
    SRC --> HOST
    SRC --> NVMCHIP
    SRC --> SIM
    SRC --> SSD
    SRC --> UTILS
    
    NVMCHIP --> FLASH
    UTILS --> RAPIDXML
    
    EXEC -.-> |"Parameter_Set_Base<br/>Execution_Parameter_Set<br/>Device_Parameter_Set"| CLASSES1["Configuration Classes"]
    HOST -.-> |"IO_Flow_Base<br/>PCIe_Root_Complex<br/>SATA_HBA"| CLASSES2["Host Infrastructure"]
    SSD -.-> |"Host_Interface_Base<br/>FTL<br/>Address_Mapping_Unit_Base"| CLASSES3["SSD Components"]
    SIM -.-> |"Engine<br/>Sim_Object<br/>EventTree"| CLASSES4["Simulation Framework"]
```

**Sources:** [MQSim.vcxproj.filters:1-478]()

### Key Modules

| Module | Purpose | Key Classes |
|--------|---------|-------------|
| `exec/` | Configuration management and top-level orchestration | `Host_System`, `SSD_Device`, parameter set classes |
| `host/` | Host system simulation including I/O flows and PCIe/SATA | `IO_Flow_Base`, `PCIe_Root_Complex`, `SATA_HBA` |
| `ssd/` | SSD device internal components | `Host_Interface_NVMe`, `FTL`, `Address_Mapping_Unit_Page_Level` |
| `sim/` | Discrete event simulation engine | `Engine`, `Sim_Object`, `EventTree` |
| `nvm_chip/` | Flash memory physical layer | `Flash_Chip`, `Die`, `Block`, `Page` |
| `utils/` | Shared utilities and XML processing | `RandomGenerator`, `XMLWriter`, `Helper_Functions` |

**Sources:** [MQSim.vcxproj:21-83]()

## Build System

MQSim supports both Linux (via Makefile) and Windows (via Visual Studio) build systems.

### Linux Build

The Makefile uses a modular approach that automatically discovers source files in each directory:

```mermaid
graph LR
    MODULES["MODULES = exec host nvm_chip<br/>nvm_chip/flash_memory sim ssd utils"]
    SRCDIR["SRC_DIR = src/exec src/host<br/>src/nvm_chip etc."]
    BUILDDIR["BUILD_DIR = build/exec<br/>build/host etc."]
    OBJ["Object Files<br/>build/*.o"]
    BINARY["MQSim Executable"]
    
    MODULES --> SRCDIR
    SRCDIR --> BUILDDIR
    SRCDIR --> OBJ
    OBJ --> BINARY
```

Key build settings:
- Compiler: `g++` with C++11 standard
- Optimization: `-O3` for release builds
- Debug symbols: `-g` included

**Sources:** [Makefile:1-38]()

### Windows Build

Visual Studio project configuration supports multiple platforms and configurations:

| Configuration | Platform | Optimization | Debug Info |
|---------------|----------|--------------|------------|
| Debug | Win32/x64 | Disabled | Full |
| Release | Win32/x64 | MaxSpeed | Minimal |

**Sources:** [MQSim.vcxproj:182-207](), [MQSim.vcxproj:267-302]()

## Core Architectural Patterns

### Simulation Object Hierarchy

MQSim uses a discrete event simulation framework where all major components inherit from `Sim_Object`:

```mermaid
classDiagram
    class Sim_Object {
        +ID() string
        +Type() Sim_Object_Type
        +Execute_simulator_event()
        +Validate_simulator_events()
    }
    
    class Host_System {
        +Generate_next_request()
        +Submit_io_request()
        +Handle_response()
    }
    
    class SSD_Device {
        +Host_interface Host_Interface_Base*
        +Firmware NVM_Firmware*
        +Setup_triggers()
    }
    
    class Host_Interface_Base {
        +Fetch_next_request()
        +Send_read_message_to_backend()
        +Send_write_message_to_backend()
    }
    
    class NVM_Firmware {
        +Address_mapping_unit Address_Mapping_Unit_Base*
        +BlockManager Flash_Block_Manager*
        +GC_and_WL_unit GC_and_WL_Unit_Base*
        +TSU TSU_Base*
    }
    
    Sim_Object <|-- Host_System
    Sim_Object <|-- SSD_Device
    Sim_Object <|-- Host_Interface_Base
    Sim_Object <|-- NVM_Firmware
```

**Sources:** [src/sim/Sim_Object.h](), [src/exec/Host_System.h](), [src/exec/SSD_Device.h](), [src/ssd/Host_Interface_Base.h](), [src/ssd/NVM_Firmware.h]()

### Parameter Set Pattern

Configuration is managed through a hierarchy of parameter set classes that handle XML parsing and validation:

```mermaid
classDiagram
    class Parameter_Set_Base {
        +XML_serialize()
        +XML_deserialize()
        +Validate_parameters()
    }
    
    class Execution_Parameter_Set {
        +Host_Configuration Host_Parameter_Set
        +SSD_Device_Configuration Device_Parameter_Set
        +Load_from_XML()
    }
    
    class IO_Flow_Parameter_Set {
        +Type IO_Flow_Type
        +Priority_Class IO_Flow_Priority_Class
        +Working_Set_Percentage double
    }
    
    class Device_Parameter_Set {
        +Enabled_Host_Interfaces set~Host_Interface_Type~
        +IO_Queue_Depth unsigned int
        +Queue_Fetch_Size unsigned int
    }
    
    Parameter_Set_Base <|-- Execution_Parameter_Set
    Parameter_Set_Base <|-- IO_Flow_Parameter_Set  
    Parameter_Set_Base <|-- Device_Parameter_Set
```

**Sources:** [src/exec/Parameter_Set_Base.h](), [src/exec/Execution_Parameter_Set.h](), [src/exec/IO_Flow_Parameter_Set.h](), [src/exec/Device_Parameter_Set.h]()

## Key Extension Points

### Adding New I/O Flow Types

To implement custom workload generation, extend `IO_Flow_Base`:

```mermaid
classDiagram
    class IO_Flow_Base {
        +Generate_next_request()
        +NVMe_consume_io_request()
        +SATA_consume_io_request()
        +Get_generated_request_count()
        +Progress_status double
    }
    
    class IO_Flow_Synthetic {
        +Generate_synthetic_address()
        +Generate_request_size()
        +Update_statistics()
    }
    
    class IO_Flow_Trace_Based {
        +Read_next_trace_line()
        +Parse_trace_line()
        +Replay_trace_line()
    }
    
    class Custom_IO_Flow {
        +Custom_generation_logic()
        +Custom_address_pattern()
        +Custom_timing_model()
    }
    
    IO_Flow_Base <|-- IO_Flow_Synthetic
    IO_Flow_Base <|-- IO_Flow_Trace_Based
    IO_Flow_Base <|-- Custom_IO_Flow
```

Key methods to implement:
- `Generate_next_request()`: Create next I/O request
- `NVMe_consume_io_request()`: Handle request submission via NVMe
- `SATA_consume_io_request()`: Handle request submission via SATA

**Sources:** [src/host/IO_Flow_Base.h](), [src/host/IO_Flow_Synthetic.h](), [src/host/IO_Flow_Trace_Based.h]()

### Adding New Address Mapping Schemes

Extend `Address_Mapping_Unit_Base` to implement custom logical-to-physical address translation:

```mermaid
classDiagram
    class Address_Mapping_Unit_Base {
        +Translate_lpa_to_ppa()
        +Allocate_new_page_for_gc()
        +Allocate_pages_in_block()
        +Is_lpa_locked_for_gc()
    }
    
    class Address_Mapping_Unit_Page_Level {
        +CMT Cached_Mapping_Table
        +GTD Global_Translation_Directory
        +Store_mapping_table_on_flash()
        +Load_mapping_table_from_flash()
    }
    
    class Address_Mapping_Unit_Hybrid {
        +Log_pages_per_block unsigned int
        +Data_pages_per_block unsigned int  
        +Handle_log_block_merge()
    }
    
    class Custom_Address_Mapping {
        +Custom_translation_algorithm()
        +Custom_caching_strategy()
        +Custom_gc_coordination()
    }
    
    Address_Mapping_Unit_Base <|-- Address_Mapping_Unit_Page_Level
    Address_Mapping_Unit_Base <|-- Address_Mapping_Unit_Hybrid
    Address_Mapping_Unit_Base <|-- Custom_Address_Mapping
```

**Sources:** [src/ssd/Address_Mapping_Unit_Base.h](), [src/ssd/Address_Mapping_Unit_Page_Level.h](), [src/ssd/Address_Mapping_Unit_Hybrid.h]()

### Adding New Transaction Scheduling Policies

Extend `TSU_Base` to implement custom flash transaction scheduling:

```mermaid
classDiagram
    class TSU_Base {
        +Submit_transaction()
        +Schedule_transaction()
        +Handle_transaction_completion()
        +FLIN Flash_Transaction_Queue*
    }
    
    class TSU_FLIN {
        +Process_first_level_queue()
        +Process_second_level_queue()
        +Round_robin_resource_allocation()
    }
    
    class TSU_OutofOrder {
        +Reorder_for_efficiency()
        +Check_resource_availability()
        +Priority_based_scheduling()
    }
    
    class TSU_Priority_OutofOrder {
        +User_request_priority_levels()
        +GC_request_handling()
        +Preemption_mechanisms()
    }
    
    TSU_Base <|-- TSU_FLIN
    TSU_Base <|-- TSU_OutofOrder
    TSU_Base <|-- TSU_Priority_OutofOrder
```

**Sources:** [src/ssd/TSU_Base.h](), [src/ssd/TSU_FLIN.h](), [src/ssd/TSU_OutofOrder.h](), [src/ssd/TSU_Priority_OutofOrder.h]()

## Development Workflow

### Debug Configuration

The Visual Studio project includes pre-configured debug settings for rapid development:

```mermaid
graph LR
    CONFIG["Debug Configuration"]
    ARGS["Command Line Args<br/>-i ssdconfig.xml -w workload.xml"]
    DEBUGGER["WindowsLocalDebugger"]
    
    CONFIG --> ARGS
    CONFIG --> DEBUGGER
```

**Sources:** [MQSim.vcxproj.user:3-10]()

### Adding New Components

1. **Create base interface**: Define abstract base class with pure virtual methods
2. **Implement concrete classes**: Inherit from base and implement functionality
3. **Update parameter sets**: Add configuration options for new component
4. **Register with factory**: Enable instantiation through configuration
5. **Add to build system**: Update Makefile modules or Visual Studio project

### Testing Strategy

- **Unit testing**: Test individual components in isolation
- **Integration testing**: Verify component interactions
- **Regression testing**: Compare against known baselines
- **Performance testing**: Validate simulation accuracy against real hardware

### Code Style Guidelines

- Use descriptive class and method names that indicate functionality
- Follow the existing naming convention (e.g., `Address_Mapping_Unit_Page_Level`)
- Implement proper inheritance hierarchies with virtual destructors
- Use const correctness and appropriate parameter passing
- Include comprehensive parameter validation in constructors

**Sources:** [MQSim.vcxproj:21-172](), [Makefile:5-37]()