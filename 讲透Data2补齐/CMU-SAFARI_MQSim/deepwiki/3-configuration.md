<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/MQSim · page 3 Configuration · fetched 2026-11-22 -->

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

