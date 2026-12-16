<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/MQSim · page 2 Getting Started · fetched 2026-11-22 -->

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

