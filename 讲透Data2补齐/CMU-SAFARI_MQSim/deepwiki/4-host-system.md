<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/MQSim · page 4 Host System · fetched 2026-11-22 -->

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

