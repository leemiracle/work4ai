<!-- source: DeepWiki mcp.deepwiki.com · repo MoatLab/FEMU · page 3 System Architecture · fetched 2026-11-22 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hw/femu/femu.c](hw/femu/femu.c)
- [hw/femu/nvme.h](hw/femu/nvme.h)

</details>



This page describes the high-level architecture of FEMU (Fast EMUlator), a QEMU-based NVMe SSD emulator. It explains how FEMU integrates with QEMU, its core components, and the relationships between these components. For detailed information about the NVMe controller design, see [NVMe Controller Design](#3.1). For specifics about the Flash Translation Layer, see [Flash Translation Layer (FTL)](#3.2).

## High-Level Architecture

```mermaid
graph TD
    subgraph "Host System"
        QEMU["QEMU/KVM"] --- PCIe["PCI Express Bus"]
    end
    
    subgraph "Guest OS"
        App["Applications"] --> FS["File System"]
        FS --> BlockLayer["Block Layer"]
        BlockLayer --> NVMeDriver["NVMe Driver"]
    end
    
    NVMeDriver <-->|"NVMe Commands"| PCIe
    
    PCIe <--> FemuCtrl["FemuCtrl (NVMe Controller)"]
    
    subgraph "FEMU Core"
        FemuCtrl --> FTL["Flash Translation Layer"]
        FemuCtrl --> QP["NVMe Queue Pairs"]
        FemuCtrl --> IRQ["Interrupt Handling"]
        FemuCtrl --> NS["Namespaces"]
        
        QP --> SQ["Submission Queues"]
        QP --> CQ["Completion Queues"]
    end
    
    subgraph "SSD Modes"
        FTL --> BBSSD["BlackBox SSD Mode"]
        FTL --> OCSSD["WhiteBox SSD Mode (OCSSD)"]
        FTL --> ZNSSD["ZNS SSD Mode"]
        FTL --> NoSSD["NoSSD Mode"]
    end
    
    BBSSD --> NANDSim["NAND Flash Simulation"]
    OCSSD --> NANDSim
    ZNSSD --> NANDSim
```

FEMU is implemented as a PCIe device within QEMU, providing a full-fledged NVMe storage interface to the guest OS. The architecture above illustrates how FEMU fits into the larger virtualization stack and how its internal components interact. FEMU supports multiple SSD emulation modes, each with its own characteristics and use cases.

Sources: [README.md:67-87](), [hw/femu/femu.c:482-505]()

## QEMU Integration

FEMU is integrated into QEMU as a PCI Express device, inheriting from the PCIDevice class. It implements the necessary PCI configuration space, memory-mapped I/O (MMIO) regions, and interrupt handling mechanisms required for a standard NVMe device.

```mermaid
graph TD
    subgraph "PCI Device Initialization"
        Init["femu_realize()"] -->|"PCI Device Setup"| PCIInit["nvme_init_pci()"]
        PCIInit --> MRInit["Memory Region Init"]
        PCIInit --> MSIInit["MSI-X Initialization"]
        PCIInit --> CMBInit["Controller Memory Buffer"]
    end
    
    subgraph "Memory Mapped I/O"
        MMIO["nvme_mmio_ops"] -->|"Read"| MMIORead["nvme_mmio_read()"]
        MMIO -->|"Write"| MMIOWrite["nvme_mmio_write()"]
        MMIOWrite -->|"Register Write"| BarWrite["nvme_write_bar()"]
        MMIOWrite -->|"Doorbell Write"| DBAdmin["nvme_process_db_admin()"]
        MMIOWrite -->|"Doorbell Write"| DBIO["nvme_process_db_io()"]
    end
    
    subgraph "NVMe Controller"
        BarWrite --> CtrlInit["nvme_start_ctrl()"]
        BarWrite --> CtrlClear["nvme_clear_ctrl()"]
        DBAdmin --> AdminProc["nvme_process_sq_admin()"]
        DBIO --> IOProc["I/O Processing"]
    end
```

### Memory-Mapped I/O

FEMU implements memory-mapped I/O through the `nvme_mmio_ops` structure, which defines read and write handlers for the device's registers. The BAR (Base Address Register) space is divided into:

1. **Controller registers** (0x0000-0x0FFF): Contains the controller capabilities, status, and configuration registers
2. **Admin queue doorbells** (0x1000-0x1FFF): Used to signal command submission and completion for the admin queue
3. **I/O queue doorbells** (0x2000+): Used to signal command submission and completion for I/O queues

When the guest OS writes to a doorbell register, it triggers the appropriate command processing flow in FEMU.

Sources: [hw/femu/femu.c:142-256](), [hw/femu/femu.c:83-140]()

### PCI Device Initialization

The PCI device initialization is handled in `nvme_init_pci()`, which:

1. Sets up the PCI configuration space
2. Initializes memory regions for MMIO
3. Sets up MSI-X interrupts
4. Configures the Controller Memory Buffer (CMB) if enabled

Sources: [hw/femu/femu.c:481-505](), [hw/femu/femu.c:468-479]()

## Controller Architecture

The FEMU NVMe controller is represented by the `FemuCtrl` structure, which is the central component of the system. It contains all the state information required for the emulated NVMe device.

```mermaid
classDiagram
    class FemuCtrl {
        PCIDevice parent_obj
        MemoryRegion iomem
        NvmeBar bar
        NvmeSQueue** sq
        NvmeCQueue** cq
        NvmeNamespace* namespaces
        NvmeFeatureVal features
        NvmeIdCtrl id_ctrl
        uint8_t femu_mode
        struct ssd* ssd
    }
    
    class NvmeSQueue {
        FemuCtrl* ctrl
        uint16_t sqid
        uint16_t cqid
        uint32_t head
        uint32_t tail
        uint32_t size
        uint64_t dma_addr
        NvmeRequest* io_req
    }
    
    class NvmeCQueue {
        FemuCtrl* ctrl
        uint16_t cqid
        uint8_t phase
        uint32_t head
        uint32_t tail
        uint32_t size
        uint64_t dma_addr
        EventNotifier guest_notifier
    }
    
    class NvmeNamespace {
        FemuCtrl* ctrl
        NvmeIdNs id_ns
        uint32_t id
        uint64_t size
        uint64_t ns_blks
        uint64_t start_block
    }
    
    FemuCtrl "1" *-- "many" NvmeSQueue : contains
    FemuCtrl "1" *-- "many" NvmeCQueue : contains
    FemuCtrl "1" *-- "many" NvmeNamespace : contains
    NvmeSQueue "1" -- "1" NvmeCQueue : associated
```

### Key Controller Components

1. **NVMe Bar Registers**: Control and status registers accessible through MMIO
2. **Submission and Completion Queues**: Handle command submission and completion
3. **Namespaces**: Logical storage units exposed to the guest OS
4. **Features and Capabilities**: Define the capabilities of the emulated NVMe device
5. **SSD Mode-specific State**: Contains state specific to the selected SSD emulation mode

Sources: [hw/femu/nvme.h:1199-1363](), [hw/femu/femu.c:393-466]()

### Queue Management

FEMU implements the NVMe queue architecture, consisting of:

1. **Admin Submission Queue (ASQ)**: For submitting admin commands
2. **Admin Completion Queue (ACQ)**: For completing admin commands
3. **I/O Submission Queues (SQs)**: For submitting I/O commands 
4. **I/O Completion Queues (CQs)**: For completing I/O commands

The queues are implemented using host memory areas accessed through DMA. The controller accesses these queues using DMA operations and signals completion through MSI-X interrupts.

Sources: [hw/femu/nvme.h:1005-1054](), [hw/femu/femu.c:69-81]()

## SSD Emulation Modes

FEMU supports multiple SSD emulation modes, each with its own characteristics:

```mermaid
graph TD
    FemuCtrl["FemuCtrl"] -->|"Mode Selection"| Modes["SSD Modes"]
    
    Modes --> BBSSD["BlackBox SSD (Mode 1)"]
    Modes --> OCSSD["WhiteBox/OCSSD (Mode 0)"]
    Modes --> ZNSSD["ZNS SSD (Mode 3)"]
    Modes --> NoSSD["NoSSD (Mode 2)"]
    
    BBSSD -->|"Device-managed FTL"| BBFTL["FTL (ftl.c)"]
    OCSSD -->|"Host-managed FTL"| OCImpl["OCSSD (oc12.c/oc20.c)"]
    ZNSSD -->|"Zone Management"| ZNSImpl["ZNS (zns.c/zftl.c)"]
    
    BBFTL --> NANDSim["NAND Flash Simulation"]
    OCImpl --> NANDSim
    ZNSImpl --> NANDSim
    
    subgraph "BlackBox Features"
        BBFTL --> GC["Garbage Collection"]
        BBFTL --> WL["Wear Leveling"]
        BBFTL --> Map["Page Mapping"]
    end
    
    subgraph "WhiteBox Features"
        OCImpl --> OC12["OCSSD 1.2"]
        OCImpl --> OC20["OCSSD 2.0"]
        OCImpl --> RawIO["Direct Flash Access"]
    end
    
    subgraph "ZNS Features"
        ZNSImpl --> Zones["Zone Management"]
        ZNSImpl --> SeqWrite["Sequential Write"]
        ZNSImpl --> ZoneStates["Zone States"]
    end
```

### Mode Registration

FEMU initializes the appropriate SSD emulation mode based on the configuration in `nvme_register_extensions()`. Each mode has its own initialization function that sets up the necessary extension operations:

1. **BlackBox SSD**: Uses `nvme_register_bbssd()` - Device-managed FTL that handles all flash management internally
2. **WhiteBox SSD**: Uses `nvme_register_ocssd12()` or `nvme_register_ocssd20()` - Host-managed FTL exposing raw flash to the host
3. **ZNS SSD**: Uses `nvme_register_znssd()` - Zoned namespace SSD with sequential write constraints
4. **NoSSD**: Uses `nvme_register_nossd()` - Fast NVMe emulation without SSD-specific logic

Sources: [hw/femu/femu.c:507-531](), [README.md:74-86]()

## Command Processing Flow

The following sequence diagram illustrates the flow of commands through FEMU:

```mermaid
sequenceDiagram
    participant Guest as "Guest OS"
    participant SQ as "Submission Queue"
    participant Ctrl as "FemuCtrl"
    participant Mode as "SSD Mode Handler"
    participant NAND as "NAND Simulation"
    participant CQ as "Completion Queue"
    
    Guest->>SQ: Write command to SQ
    Guest->>Ctrl: Write to Doorbell Register
    
    alt Admin Command
        Ctrl->>SQ: nvme_process_db_admin()
        SQ->>Ctrl: nvme_process_sq_admin()
        Ctrl->>Ctrl: Process Admin Command
    else I/O Command
        Ctrl->>SQ: nvme_process_db_io()
        SQ->>Ctrl: Process I/O Command
        Ctrl->>Mode: Call mode-specific handler
        
        alt BlackBox SSD
            Mode->>NAND: ssd_read/ssd_write
        else WhiteBox SSD
            Mode->>NAND: ocssd_read/ocssd_write
        else ZNS SSD
            Mode->>NAND: zns_read/zns_write
        end
        
        NAND-->>Mode: Return with latency
        Mode-->>Ctrl: Return status
    end
    
    Ctrl->>CQ: Post completion entry
    Ctrl->>Guest: Trigger interrupt
    Guest->>CQ: Read completion entry
```

Commands flow from the guest OS to FEMU through the following steps:

1. Guest OS places a command in the submission queue
2. Guest OS rings the doorbell by writing to the appropriate register
3. FEMU processes the command based on its type and SSD mode
4. FEMU simulates the appropriate latency for the operation
5. FEMU posts a completion entry to the completion queue
6. FEMU triggers an interrupt to notify the guest OS
7. Guest OS reads the completion entry and processes the result

Sources: [hw/femu/femu.c:155-244]()

## Initialization and Runtime Flow

FEMU initialization and runtime flow are handled through the following steps:

```mermaid
graph TD
    Init["PCI Device Initialization<br/>femu_realize()"] --> CheckConstraints["Check Controller Constraints<br/>nvme_check_constraints()"]
    CheckConstraints --> InitPCI["Initialize PCI Device<br/>nvme_init_pci()"]
    InitPCI --> InitCtrl["Initialize Controller<br/>nvme_init_ctrl()"]
    InitCtrl --> InitNS["Initialize Namespaces<br/>nvme_init_namespaces()"]
    InitNS --> RegisterExt["Register Extensions<br/>nvme_register_extensions()"]
    
    RegisterExt --> Runtime["Runtime"]
    
    Runtime --> BarAccess["BAR Register Access<br/>nvme_mmio_read()/nvme_mmio_write()"]
    Runtime --> DbellAccess["Doorbell Access<br/>nvme_process_db_admin()/nvme_process_db_io()"]
    
    DbellAccess --> AdminProc["Admin Command Processing<br/>nvme_process_sq_admin()"]
    DbellAccess --> IOProc["I/O Command Processing<br/>Mode-specific handlers"]
    
    AdminProc --> CQPost["Post Completion<br/>nvme_post_cqe()"]
    IOProc --> CQPost
    
    CQPost --> IRQ["Trigger Interrupt<br/>nvme_isr_notify_admin()/nvme_isr_notify_io()"]
```

The initialization process involves setting up the PCI device, controller registers, queues, and namespaces. During runtime, FEMU handles register access, command processing, and interrupt generation.

Sources: [hw/femu/femu.c:533-570](), [hw/femu/femu.c:46-81]()

## Extension Points for SSD Modes

FEMU provides a structured way to extend its functionality through different SSD modes. Each mode registers a set of operation callbacks that are invoked during command processing:

| Operation | Purpose | Implemented by |
|-----------|---------|----------------|
| `init` | Initialize mode-specific state | All SSD modes |
| `exit` | Clean up mode-specific state | All SSD modes |
| `rw_check_req` | Validate read/write requests | All SSD modes |
| `start_ctrl` | Start controller-specific operations | Some SSD modes |
| `admin_cmd` | Process admin commands | Mode-specific handlers |
| `io_cmd` | Process I/O commands | Mode-specific handlers |
| `get_log` | Retrieve log pages | Mode-specific handlers |

These extension points allow FEMU to emulate different types of SSDs while maintaining a clean separation between the core NVMe functionality and the SSD-specific behavior.

Sources: [hw/femu/nvme.h:1187-1197](), [hw/femu/femu.c:507-531]()

## Conclusion

FEMU's architecture provides a flexible framework for emulating different types of NVMe SSDs. The modular design allows for the implementation of various SSD behaviors while maintaining compatibility with the NVMe specification and QEMU's virtualization infrastructure. By understanding this architecture, developers can extend FEMU to support new SSD features or modify existing behavior to match specific hardware characteristics.

For more detailed information on specific components, refer to the related pages [NVMe Controller Design](#3.1) and [Flash Translation Layer (FTL)](#3.2).

---

