<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/MQSim · page 5 SSD Device · fetched 2026-11-22 -->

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

