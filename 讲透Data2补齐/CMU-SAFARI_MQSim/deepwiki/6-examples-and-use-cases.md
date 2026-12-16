<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/MQSim · page 6 Examples and Use Cases · fetched 2026-11-22 -->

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

