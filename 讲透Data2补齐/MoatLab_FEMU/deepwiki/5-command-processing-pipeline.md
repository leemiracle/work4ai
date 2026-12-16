<!-- source: DeepWiki mcp.deepwiki.com · repo MoatLab/FEMU · page 5 Command Processing Pipeline · fetched 2026-11-22 -->

# Command Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/femu/dma.c](hw/femu/dma.c)
- [hw/femu/femu.c](hw/femu/femu.c)
- [hw/femu/nvme-io.c](hw/femu/nvme-io.c)
- [hw/femu/nvme-util.c](hw/femu/nvme-util.c)
- [hw/femu/nvme.h](hw/femu/nvme.h)
- [hw/femu/ocssd/oc12.c](hw/femu/ocssd/oc12.c)
- [hw/femu/ocssd/oc20.c](hw/femu/ocssd/oc20.c)

</details>



This document details the command processing pipeline of FEMU (Fast EMUlator), describing how NVMe commands flow through the system, from host submission to completion and notification. It covers the internal mechanisms FEMU uses to process commands, track their progress, and simulate the performance characteristics of real NVMe SSDs.

## Pipeline Overview

The FEMU command processing pipeline is designed to accurately emulate the behavior of NVMe devices while allowing fine-grained control over command processing latencies. The pipeline consists of several distinct stages, from command submission through doorbell registers to completion notification.

```mermaid
flowchart TD
    Host["Host System"] -->|"Writes Command to SQ"| SQ["NVMe Submission Queue (SQ)"]
    Host -->|"Rings Doorbell"| DB["NVMe Doorbell Register"]
    DB -->|"Notifies Controller"| Ctrl["FEMU Controller"]
    Ctrl -->|"Fetches Commands"| SQ
    Ctrl -->|"Processes Commands"| Mode["Mode-specific Processing"]
    
    subgraph "Mode Processing"
        Mode --> BB["BlackBox Mode"]
        Mode --> WB["WhiteBox Mode"]
        Mode --> ZNS["ZNS Mode"]
        Mode --> NO["NoSSD Mode"]
    end
    
    BB --> FTL["FTL Processing"]
    WB --> OCFTL["OC-SSD Processing"]
    ZNS --> ZFTL["Zone Management"]
    
    FTL --> Timing["Timing Simulation"]
    OCFTL --> Timing
    ZFTL --> Timing
    NO --> Timing
    
    Timing -->|"Post Completion"| CQ["NVMe Completion Queue (CQ)"]
    CQ -->|"Generate Interrupt"| Host
```

Sources: [hw/femu/femu.c:245-256](), [hw/femu/nvme-io.c:39-94](), [hw/femu/nvme-io.c:97-121]()

## Command Submission Flow

When the host submits a command to FEMU, it writes the command to a submission queue (SQ) in memory and rings a doorbell to notify the controller. FEMU then processes these commands based on their type (admin or I/O) and the configured SSD mode.

### Doorbell Processing

The doorbell mechanism is the primary way for the host to notify the controller that a new command has been placed in a submission queue. FEMU processes doorbell writes differently depending on whether the command is for an admin queue or an I/O queue.

```mermaid
sequenceDiagram
    participant Host as "Host System"
    participant MMIO as "MMIO Handler"
    participant Controller as "FEMU Controller"
    participant SQ as "Submission Queue"
    participant CmdProcessor as "Command Processor"
    
    Host->>MMIO: Write to Doorbell Register
    MMIO->>Controller: nvme_mmio_write()
    
    alt Admin Queue Doorbell
        Controller->>Controller: nvme_process_db_admin()
        Controller->>SQ: Get Queue & Update Tail Pointer
        Controller->>CmdProcessor: nvme_process_sq_admin()
    else I/O Queue Doorbell
        Controller->>Controller: nvme_process_db_io()
        Controller->>SQ: Get Queue & Update Tail Pointer
        Controller->>CmdProcessor: Process via nvme_poller thread
    end
    
    CmdProcessor->>CmdProcessor: Process Commands in SQ
```

Sources: [hw/femu/femu.c:155-193](), [hw/femu/femu.c:195-244](), [hw/femu/femu.c:246-256]()

## Command Processing Logic

Once FEMU detects a new command in a submission queue, it processes that command based on its opcode and the SSD emulation mode. The command processing involves fetching the command from the submission queue, validating parameters, performing the requested operation, and eventually posting a completion entry.

### Submission Queue Processing

```mermaid
flowchart TD
    Start["Start Processing"]
    FetchCmd["Fetch Command from SQ"]
    IncHead["Increment SQ Head"]
    GetReq["Allocate NvmeRequest"]
    ProcessCmd["Process Command Based on Opcode"]
    
    subgraph "Command Types"
        AdminCmd["Admin Command"]
        IOCmd["I/O Command"]
    end
    
    subgraph "I/O Command Types"
        Read["Read Command"]
        Write["Write Command"]
        Flush["Flush Command"]
        DSM["Dataset Management"]
        Erase["Erase Command (OC SSD)"]
    end
    
    QueueReq["Queue Request for Completion"]
    
    Start --> FetchCmd
    FetchCmd --> IncHead
    IncHead --> GetReq
    GetReq --> ProcessCmd
    
    ProcessCmd --> AdminCmd
    ProcessCmd --> IOCmd
    
    IOCmd --> Read
    IOCmd --> Write
    IOCmd --> Flush
    IOCmd --> DSM
    IOCmd --> Erase
    
    Read --> QueueReq
    Write --> QueueReq
    Flush --> QueueReq
    DSM --> QueueReq
    Erase --> QueueReq
```

Sources: [hw/femu/nvme-io.c:39-95](), [hw/femu/nvme-io.c:420-466]()

### NVMe Request Lifecycle

A request (`NvmeRequest`) is allocated for each command and follows a lifecycle from command fetch to completion notification:

```mermaid
stateDiagram-v2
    [*] --> Allocated
    Allocated --> Processing: Command fetched from SQ
    Processing --> ReadyForCompletion: Command execution complete
    Processing --> Delayed: Timing simulation needed
    Delayed --> ReadyForCompletion: Simulated delay expired
    ReadyForCompletion --> Completed: Posted to CQ
    Completed --> [*]: Notification sent to host
```

Sources: [hw/femu/nvme.h:963-996](), [hw/femu/nvme-io.c:97-121]()

## Different Processing Paths

FEMU handles different command types and supports multiple SSD emulation modes, each with its own processing path.

### Command Type Processing Paths

```mermaid
flowchart TD
    CMD["NVMe Command"]
    
    CMD --> AdminOp{"Admin Opcode?"}
    AdminOp -->|"Yes"| AdminCmd["Process Admin Command"]
    AdminOp -->|"No"| IOOp{"I/O Opcode?"}
    
    AdminCmd --> Identity["Identify"]
    AdminCmd --> Features["Set/Get Features"]
    AdminCmd --> CreateQ["Create Queue"]
    AdminCmd --> DeleteQ["Delete Queue"]
    AdminCmd --> ExtAdmin["Extension-specific Admin"]
    
    IOOp -->|"Yes"| IOCmd["Process I/O Command"]
    IOOp -->|"No"| OtherCmd["Other Command Types"]
    
    IOCmd --> Read["Read Command"]
    IOCmd --> Write["Write Command"]
    IOCmd --> Flush["Flush Command"]
    IOCmd --> Compare["Compare Command"]
    IOCmd --> DSM["Dataset Management"]
    IOCmd --> ExtIO["Extension-specific I/O"]
    
    ExtAdmin --> OC12Admin["OC 1.2 Admin Commands"]
    ExtAdmin --> OC20Admin["OC 2.0 Admin Commands"]
    ExtAdmin --> ZNSAdmin["ZNS Admin Commands"]
    
    ExtIO --> OC12IO["OC 1.2 I/O Commands"]
    ExtIO --> OC20IO["OC 2.0 I/O Commands"]
    ExtIO --> ZNSIO["ZNS I/O Commands"]
```

Sources: [hw/femu/nvme-io.c:420-466](), [hw/femu/ocssd/oc12.c:723-741](), [hw/femu/ocssd/oc20.c:923-934]()

## SSD Mode-Specific Processing

FEMU supports different SSD emulation modes, each with its own command processing logic:

1. **BlackBox SSD Mode (BBSSD)**: Emulates a traditional NVMe SSD with device-managed FTL
2. **WhiteBox SSD Mode (OCSSD)**: Emulates Open-Channel SSDs (1.2 and 2.0) with host-managed FTL
3. **Zoned Namespace (ZNS) Mode**: Emulates a zoned namespace SSD
4. **NoSSD Mode**: Provides basic NVMe command emulation without SSD-specific behavior

Each mode registers its own command handlers through the `FemuExtCtrlOps` extension interface.

```mermaid
classDiagram
    class FemuCtrl {
        +FemuExtCtrlOps ext_ops
        +nvme_io_cmd()
        +nvme_admin_cmd()
    }
    
    class FemuExtCtrlOps {
        +void* state
        +init()
        +exit()
        +rw_check_req()
        +start_ctrl()
        +admin_cmd()
        +io_cmd()
        +get_log()
    }
    
    class Oc12Ops {
        +oc12_init()
        +oc12_exit()
        +oc12_rw_check_req()
        +oc12_admin_cmd()
        +oc12_io_cmd()
    }
    
    class Oc20Ops {
        +oc20_init()
        +oc20_exit()
        +oc20_rw_check_req()
        +oc20_admin_cmd()
        +oc20_io_cmd()
    }
    
    class ZNSOps {
        +zns_init()
        +zns_exit()
        +zns_rw_check_req()
        +zns_admin_cmd()
        +zns_io_cmd()
    }
    
    FemuCtrl -- FemuExtCtrlOps
    FemuExtCtrlOps <|-- Oc12Ops
    FemuExtCtrlOps <|-- Oc20Ops
    FemuExtCtrlOps <|-- ZNSOps
```

Sources: [hw/femu/nvme.h:1187-1197](), [hw/femu/femu.c:507-531]()

## Command Completion and Notification

After a command is processed, FEMU posts a completion entry to the associated completion queue (CQ) and notifies the host by generating an interrupt or updating a doorbell register.

### Completion Queue Processing

```mermaid
flowchart TD
    StartCQ["Completion Ready"]
    PostCQE["Post Completion Queue Entry (CQE)"]
    IncTail["Increment CQ Tail Pointer"]
    CheckPhase["Check/Update Phase Tag"]
    NotifyHost["Notify Host via Interrupt"]
    
    StartCQ --> PostCQE
    PostCQE --> IncTail
    IncTail --> CheckPhase
    CheckPhase --> NotifyHost
```

Sources: [hw/femu/nvme-io.c:97-121](), [hw/femu/nvme-io.c:468-498]()

## Performance Simulation

One of FEMU's key features is its ability to simulate realistic NVMe SSD performance characteristics. This is done through a timing model that introduces appropriate delays before completing commands.

### Latency Simulation Flow

```mermaid
sequenceDiagram
    participant Controller as "FEMU Controller"
    participant Timer as "Timing Model"
    participant PQ as "Priority Queue"
    participant Poller as "NVMe Poller Thread"
    participant CQ as "Completion Queue"
    
    Controller->>Timer: Calculate Operation Latency
    Timer->>Controller: Return Expiration Time
    Controller->>PQ: Insert Request with Expiration Time
    
    loop Poll Completions
        Poller->>PQ: Check for Expired Requests
        PQ->>Poller: Return Ready Requests
        Poller->>CQ: Post Completion Entries
        Poller->>Host: Generate Interrupt if Needed
    end
```

Sources: [hw/femu/nvme-io.c:123-191](), [hw/femu/nvme-io.c:193-235]()

## Key Data Structures

### NVMe Request Structure

The `NvmeRequest` structure is central to the command processing pipeline, tracking a command throughout its lifecycle:

| Field | Description |
|-------|-------------|
| `sq` | Submission queue the command came from |
| `cq` | Completion queue to post completion to |
| `cmd` | The actual NVMe command |
| `cqe` | The completion queue entry to be posted |
| `qsg` | Scatter-gather list for DMA operations |
| `slba` | Starting logical block address |
| `nlb` | Number of logical blocks |
| `is_write` | Whether this is a write command |
| `stime` | Time when request started |
| `expire_time` | When the request should complete |
| `status` | Request status code |
| `pos` | Position in priority queue for delay emulation |

Sources: [hw/femu/nvme.h:963-996]()

### NVMe Queue Structure

FEMU uses two main queue structures:

1. **NvmeSQueue (Submission Queue)**:
   - `sqid`: Queue identifier
   - `cqid`: Associated completion queue ID
   - `head/tail`: Queue pointers
   - `size`: Queue size in entries
   - `dma_addr`: Host memory address
   - `req_list`: List of available requests
   - `out_req_list`: List of submitted requests

2. **NvmeCQueue (Completion Queue)**:
   - `cqid`: Queue identifier
   - `head/tail`: Queue pointers
   - `size`: Queue size in entries
   - `dma_addr`: Host memory address
   - `phase`: Current phase bit
   - `irq_enabled`: Whether interrupts are enabled
   - `vector`: Interrupt vector
   - `sq_list`: List of connected submission queues

Sources: [hw/femu/nvme.h:1005-1028](), [hw/femu/nvme.h:1030-1054]()

## Command Processing Implementation

The core command processing implementation is distributed across several files:

1. **nvme-io.c**: Contains the main I/O command processing logic
2. **femu.c**: Handles doorbell registers and command routing
3. **nvme-util.c**: Contains helper functions for queue management
4. **dma.c**: Implements DMA transfers between host and device
5. **Mode-specific files**: Implement specialized command processing (oc12.c, oc20.c, etc.)

The main command processing functions include:

- `nvme_process_sq_io()`: Process I/O commands from a submission queue
- `nvme_io_cmd()`: Dispatch I/O commands to appropriate handlers
- `nvme_post_cqe()`: Post completion entries to completion queues
- `nvme_process_cq_cpl()`: Process completions and notify the host

Sources: [hw/femu/nvme-io.c:39-95](), [hw/femu/nvme-io.c:97-121](), [hw/femu/nvme-io.c:420-466]()

## Multi-Threaded Processing

FEMU uses a multi-threaded architecture to process commands efficiently. The `nvme_poller` function runs in dedicated threads to process submission queues and post completions.

```mermaid
flowchart TD
    Main["Main Thread"]
    Poller1["Poller Thread 1"]
    Poller2["Poller Thread 2"]
    PollerN["Poller Thread N"]
    
    Main -->|"Initialize"| Poller1
    Main -->|"Initialize"| Poller2
    Main -->|"Initialize"| PollerN
    
    subgraph "Poller Thread Processing"
        ProcessSQ["Process Submission Queues"]
        CalculateLatency["Calculate Command Latency"]
        QueueForCompletion["Queue Request for Completion"]
        ProcessPQ["Process Priority Queue"]
        PostCQEs["Post Completions"]
        NotifyHost["Notify Host if Needed"]
    end
    
    Poller1 -.-> ProcessSQ
    ProcessSQ --> CalculateLatency
    CalculateLatency --> QueueForCompletion
    QueueForCompletion --> ProcessPQ
    ProcessPQ --> PostCQEs
    PostCQEs --> NotifyHost
    NotifyHost -.-> ProcessSQ
```

Sources: [hw/femu/nvme-io.c:193-235](), [hw/femu/femu.c:573-589]()

## Advanced Processing: Latency Emulation

FEMU uses a priority queue-based approach to simulate realistic command completion latencies. Each command's completion is scheduled based on:

1. **Channel contention**: Simulates the shared communication channel between controller and NAND chips
2. **Chip/LUN busy time**: Simulates the time it takes for a NAND operation to complete
3. **Command type**: Different operations (read/write/erase) have different latencies
4. **Flash page type**: For MLC/TLC/QLC NAND simulation, different pages may have different latencies

```mermaid
sequenceDiagram
    participant Req as "NvmeRequest"
    participant Proc as "Command Processor"
    participant Timing as "Timing Model"
    participant PQ as "Priority Queue"
    participant Poller as "Completion Poller"
    
    Req->>Proc: Process I/O Command
    Proc->>Timing: Calculate Realistic Latency
    Timing->>Proc: Return Expiration Time
    Proc->>PQ: Insert Request with Priority = Expiration Time
    
    loop Until Request Expires
        Poller->>PQ: Check for Expired Requests
    end
    
    PQ->>Poller: Request Ready for Completion
    Poller->>Req: Post Completion
```

Sources: [hw/femu/nvme-io.c:123-191](), [hw/femu/ocssd/oc12.c:349-422](), [hw/femu/ocssd/oc20.c:171-249]()

## Command Types and Processing

FEMU supports the standard NVMe command set plus extensions for Open-Channel SSD (OCSSD) and Zoned Namespace (ZNS).

### Standard NVMe Commands

| Command | Opcode | Function | Source |
|---------|--------|----------|--------|
| Read | 0x02 | `nvme_rw()` | [hw/femu/nvme-io.c:237-280]() |
| Write | 0x01 | `nvme_rw()` | [hw/femu/nvme-io.c:237-280]() |
| Flush | 0x00 | `nvme_flush()` | [hw/femu/nvme-io.c:380-384]() |
| Dataset Management | 0x09 | `nvme_dsm()` | [hw/femu/nvme-io.c:282-321]() |
| Compare | 0x05 | `nvme_compare()` | [hw/femu/nvme-io.c:323-378]() |
| Write Zeroes | 0x08 | `nvme_write_zeros()` | [hw/femu/nvme-io.c:386-400]() |
| Write Uncorrectable | 0x04 | `nvme_write_uncor()` | [hw/femu/nvme-io.c:402-418]() |

### OCSSD 1.2 Commands

| Command | Opcode | Function | Source |
|---------|--------|----------|--------|
| Vector Read | 0x92 | `oc12_read()` | [hw/femu/ocssd/oc12.c:424-497]() |
| Vector Write | 0x91 | `oc12_write()` | [hw/femu/ocssd/oc12.c:499-576]() |
| Vector Erase | 0x90 | `oc12_erase_async()` | [hw/femu/ocssd/oc12.c:744-760]() |

### OCSSD 2.0 Commands

| Command | Opcode | Function | Source |
|---------|--------|----------|--------|
| Vector Read | 0x7A | `oc20_rw()` | [hw/femu/ocssd/oc20.c:704-769]() |
| Vector Write | 0x7D | `oc20_rw()` | [hw/femu/ocssd/oc20.c:704-769]() |
| Vector Erase | 0x79 | `oc20_erase()` | [hw/femu/ocssd/oc20.c:790-826]() |

## Conclusion

The FEMU command processing pipeline provides a realistic simulation of NVMe SSD behavior by accurately modeling the flow of commands from the host to the device and back. By incorporating timing models and realistic performance characteristics, FEMU enables researchers and developers to evaluate SSD designs and interactions without physical hardware.

The pipeline's modularity allows different SSD modes to be implemented with custom command processing logic while maintaining the core NVMe interface. This flexibility makes FEMU a valuable tool for exploring new SSD designs and optimizations.

---

