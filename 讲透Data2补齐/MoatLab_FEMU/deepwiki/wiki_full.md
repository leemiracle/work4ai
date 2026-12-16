# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



FEMU (Fast EMUlator) is a QEMU-based and DRAM-backed NVMe SSD Emulator designed to be fast, accurate, scalable, and extensible. This document provides a high-level overview of FEMU's architecture, features, and capabilities. For detailed installation instructions, see [Installation and Setup](#2), and for in-depth technical information, refer to [System Architecture](#3).

## Purpose and Scope

FEMU serves as a research and development platform that enables the emulation of various types of NVMe-based storage devices without requiring physical hardware. Its primary purpose is to provide a flexible environment for storage systems research, allowing experimentation with different SSD architectures, Flash Translation Layer (FTL) algorithms, and interface designs.

Sources: [README.md:49-98]()

## System Architecture

### High-Level Architecture

```mermaid
graph TD
    Host["Host System"] -->|"KVM"| QEMU["QEMU VM"]
    QEMU -->|"PCI"| FemuCtrl["FemuCtrl"]
    
    subgraph "SSD Emulation Modes"
        FemuCtrl --> BBSSD["BlackBox SSD Mode"]
        FemuCtrl --> OCSSD["WhiteBox SSD Mode/OCSSD"]
        FemuCtrl --> ZNSSD["Zoned Namespace SSD Mode"]
        FemuCtrl --> NoSSD["NoSSD Mode"]
    end
    
    BBSSD -->|"Device-managed FTL"| FTL["ssd_read/ssd_write"]
    OCSSD -->|"Host-managed FTL"| OCFTL["ocssd_read/ocssd_write"]
    ZNSSD -->|"Zone Management"| ZFTL["zns_read/zns_write"]
    
    FTL --> NAND["NAND Flash Simulation"]
    OCFTL --> NAND
    ZFTL --> NAND
    
    GuestOS["Guest OS"] -->|"NVMe Commands"| FemuCtrl
```

FEMU is integrated into QEMU as an NVMe controller device (`FemuCtrl`). When a virtual machine starts with FEMU, it appears as an NVMe SSD to the guest operating system. The emulator intercepts NVMe commands from the guest and processes them according to the configured SSD mode.

Sources: [README.md:52-68]()

### Code Structure Relationships

```mermaid
graph LR
    FemuCtrl["FemuCtrl (nvme.h)"] --> Modes["SSD Modes"]
    
    Modes --> BB["BlackBox (BBSSD)"]
    Modes --> WB["WhiteBox (OCSSD)"]
    Modes --> ZN["Zoned Namespaces (ZNSSD)"]
    Modes --> NO["NoSSD"]
    
    BB --> FTL["FTL (ftl.c)"]
    BB --> BBCMD["BB Commands (nvme-io.c)"]
    
    WB --> OC12["OC 1.2 (oc12.c)"]
    WB --> OC20["OC 2.0 (oc20.c)"]
    WB --> OCCMD["OC Commands (nvme-io.c)"]
    
    ZN --> ZNS["ZNS (zns.c)"]
    ZN --> ZFTL["ZFTL (zftl.c)"]
    ZN --> ZNCMD["ZNS Commands (nvme-io.c)"]
    
    FTL --> NAND["NAND Simulation"]
    OC12 --> NAND
    OC20 --> NAND
    ZFTL --> NAND
```

This diagram shows how the different components of FEMU are organized in the codebase. The core `FemuCtrl` structure (defined in `nvme.h`) manages different SSD modes, each with their own implementation files and command processing logic.

Sources: [README.md:70-86]()

## Operating Modes

FEMU supports four main operating modes:

1. **BlackBox SSD Mode (BBSSD)**: Emulates a traditional SSD with device-managed FTL, similar to most commercial SSDs. It includes a page-level mapping based FTL implementation.

2. **WhiteBox SSD Mode (OCSSD)**: Implements the OpenChannel SSD specification (both 1.2 and 2.0 versions supported), where the FTL is managed by the host. This is also known as Software-Defined Flash (SDF).

3. **ZNS SSD Mode (ZNSSD)**: Exposes the NVMe Zone interface, allowing the host to directly read/write/append to the device following sequential write constraints within zones.

4. **NoSSD Mode**: Provides fast NVMe emulation without SSD-specific logic, targeting storage-class memory (SCM) devices like Intel Optane or Samsung Z-NAND SSDs with sub-10 microsecond latency.

For detailed information about each mode, refer to [BlackBox SSD Mode](#4.1), [WhiteBox SSD Mode](#4.2), [ZNS SSD Mode](#4.3), and [NoSSD Mode](#4.4).

Sources: [README.md:70-87]()

## Command Processing Pipeline

### NVMe Command Flow

```mermaid
sequenceDiagram
    participant Guest as "Guest OS"
    participant SQ as "Submission Queue"
    participant FemuCtrl as "FemuCtrl"
    participant FTL as "FTL"
    participant NAND as "NAND Simulation"
    participant CQ as "Completion Queue"
    
    Guest->>SQ: Submit NVMe Command
    Guest->>FemuCtrl: Ring Doorbell
    FemuCtrl->>SQ: nvme_process_sq
    SQ->>FemuCtrl: Fetch Command
    
    alt BlackBox Mode
        FemuCtrl->>FTL: ssd_read/ssd_write
        FTL->>FTL: LPN to PPA mapping
        FTL->>NAND: Access flash
        NAND->>FTL: Simulate latency
        FTL->>FemuCtrl: Return result
    else WhiteBox Mode
        FemuCtrl->>FTL: ocssd_read/ocssd_write
        FTL->>NAND: Direct flash access
        NAND->>FTL: Simulate latency
        FTL->>FemuCtrl: Return result
    else ZNS Mode
        FemuCtrl->>FTL: zns_read/zns_write
        FTL->>FTL: Zone checks
        FTL->>NAND: Zone-aware access
        NAND->>FTL: Simulate latency
        FTL->>FemuCtrl: Return result
    end
    
    FemuCtrl->>CQ: nvme_post_cqe
    FemuCtrl->>Guest: Trigger Interrupt
    Guest->>CQ: Process Completion
```

The command processing flow begins when the guest OS submits an NVMe command to a submission queue and rings the doorbell to notify the controller. The `nvme_process_sq` function processes the command according to the current SSD mode. After the operation completes, `nvme_post_cqe` posts a completion entry to the completion queue, and an interrupt notifies the guest OS of completion.

For more detailed information about the command processing pipeline, see [Command Processing Pipeline](#5).

Sources: [README.md:70-87]()

## Key Features and Benefits

FEMU combines the advantages of both hardware platforms and software simulators:

| Feature | Description |
|---------|-------------|
| **Fast** | Optimized for performance with DRAM backing, suitable for realistic workload testing |
| **Accurate** | Provides detailed emulation of SSD behavior, including latency modeling based on NAND flash characteristics |
| **Scalable** | Can emulate SSDs with different capacities and performance characteristics |
| **Extensible** | Modular design makes it easy to add new features or modify existing ones |

Like hardware platforms, FEMU supports running a full system stack (Applications + OS + NVMe interface), enabling research with modifications at multiple levels. Like SSD simulators, it allows experimentation with new FTL algorithms and SSD performance models, but with the advantage of being able to test with real applications rather than trace files.

Sources: [README.md:89-98]()

## Target Audience and Use Cases

FEMU is designed for:

- **Researchers**: Experiment with new SSD architectures, FTL algorithms, and interface designs
- **Developers**: Test and benchmark applications against different types of SSDs without physical hardware
- **Educators**: Teach SSD internals and storage systems design

Common use cases include:

- Developing and testing new FTL algorithms
- Benchmarking applications against different SSD types
- Prototyping new storage interfaces and abstractions
- Research on end-to-end storage system performance

For performance optimization techniques, see [Performance Optimization](#6).

Sources: [README.md:42-46](), [README.md:89-98]()

## Summary

FEMU provides a flexible and powerful platform for researching and developing storage systems based on modern SSD technologies. Its various operating modes cover a wide range of use cases, from traditional SSDs with device-managed FTL to more advanced interfaces like OpenChannel and Zoned Namespaces. The emulator's performance, accuracy, scalability, and extensibility make it an ideal tool for both academic research and industry development.

Sources: [README.md:1-14](), [README.md:307-314]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [femu-scripts/femu-compile.sh](femu-scripts/femu-compile.sh)
- [femu-scripts/femu-copy-scripts.sh](femu-scripts/femu-copy-scripts.sh)
- [femu-scripts/pin.sh](femu-scripts/pin.sh)

</details>



This page provides detailed instructions for setting up FEMU (Fast EMUlator), including how to install dependencies, compile the source code, prepare the virtual machine environment, and get it running. For information about FEMU's architecture and internals, please see [System Architecture](#3).

## 1. Overview of Installation Process

The FEMU installation process consists of four main steps:

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Compile FEMU"]
    C --> D["Prepare VM Image"]
    D --> E["Run FEMU"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```

Sources: [README.md:100-224]()

## 2. System Requirements

Before proceeding with installation, ensure your system meets these requirements:

| Component | Minimum Requirement |
|-----------|---------------------|
| CPU       | 8 cores (physical machine, not VM) |
| Memory    | 12GB RAM |
| Storage   | 10GB for FEMU + 80GB for VM image |
| OS        | Linux (Ubuntu preferred) |
| Software  | Git, GCC/G++, Make, Python 3 |

FEMU is designed to run on a physical machine. Running it inside a VM with nested virtualization is possible but not recommended due to performance degradation.

Sources: [README.md:228-240]()

## 3. Installation Steps

### 3.1 Cloning the Repository

First, clone the FEMU repository from GitHub:

```bash
git clone https://github.com/vtess/femu.git
cd femu
```

Sources: [README.md:108-109]()

### 3.2 Setting Up the Build Environment

Create and prepare the build directory:

```mermaid
flowchart TD
    A["Create build-femu/ directory"] --> B["Copy build scripts"]
    B --> C["Install dependencies"]
    C --> D["Configure FEMU"]
    D --> E["Compile FEMU"]
    
    subgraph "Scripts Used"
    F["femu-copy-scripts.sh"]
    G["pkgdep.sh"]
    H["femu-compile.sh"]
    end
    
    F -.-> B
    G -.-> C
    H -.-> D
    H -.-> E
```

Execute the following commands:

```bash
mkdir build-femu
cd build-femu
cp ../femu-scripts/femu-copy-scripts.sh .
./femu-copy-scripts.sh .
sudo ./pkgdep.sh
```

The `femu-copy-scripts.sh` script copies essential run scripts to your build directory.

Sources: [README.md:110-117](), [femu-scripts/femu-copy-scripts.sh:7-18]()

### 3.3 Compiling FEMU

Compile FEMU using the provided script:

```bash
./femu-compile.sh
```

This script:
1. Detects the number of CPU cores on your system
2. Cleans any previous build
3. Configures QEMU with KVM support, x86_64 target, and network support
4. Compiles FEMU using multiple cores for faster build

After successful compilation, the FEMU binary will be available at `x86_64-softmmu/qemu-system-x86_64`.

Sources: [README.md:122-125](), [femu-scripts/femu-compile.sh:1-13]()

## 4. Preparing a VM Image

FEMU runs as a virtual machine, so you need a VM image. There are two options:

### 4.1 Option 1: Using Pre-built VM Image (Recommended)

The FEMU project provides a pre-built VM image:

1. Fill in the form at the FEMU-VM-image-site: https://forms.gle/nEZaEe2fkj5B1bxt9
2. Download instructions will be sent to your email

This is the quickest way to get started with FEMU.

Sources: [README.md:153-158]()

### 4.2 Option 2: Building Your Own VM Image

```mermaid
flowchart TD
    A["Download Ubuntu Server ISO"] --> B["Create QCOW2 disk image"]
    B --> C["Install OS to disk image"]
    C --> D["Configure GRUB for serial console"]
    D --> E["Update GRUB and shutdown VM"]
    
    subgraph "GRUB Configuration"
    F["Edit /etc/default/grub:<br/>- Set console to ttyS0<br/>- Enable serial terminal<br/>- Configure serial params"]
    end
    
    C --> F
    F --> D
```

If you prefer to build your own VM image:

1. Download a Ubuntu server ISO:
```bash
mkdir -p ~/images/
cd ~/images
wget http://releases.ubuntu.com/20.04/ubuntu-20.04.3-live-server-amd64.iso
```

2. Create a QCOW2 disk image:
```bash
qemu-img create -f qcow2 femu.qcow2 80G
```

3. Install the guest OS to the disk image:
```bash
qemu-system-x86_64 -cdrom ubuntu-20.04.3-live-server-amd64.iso -hda femu.qcow2 -boot d -net nic -net user -m 8192 -localtime -smp 8 -cpu host -enable-kvm
```

4. After installation, boot the VM:
```bash
qemu-system-x86_64 -hda femu.qcow2 -net nic -net user -m 8192 -localtime -smp 8 -cpu host -enable-kvm
```

5. Inside the VM, configure GRUB for serial console:
   - Edit `/etc/default/grub`
   - Add or modify these lines:
     ```
     GRUB_CMDLINE_LINUX="ip=dhcp console=ttyS0,115200 console=tty console=ttyS0"
     GRUB_TERMINAL=serial
     GRUB_SERIAL_COMMAND="serial --unit=0 --speed=115200 --word=8 --parity=no --stop=1"
     ```

6. Update GRUB and shutdown:
```bash
sudo update-grub
sudo shutdown -h now
```

Sources: [README.md:159-203]()

## 5. Running FEMU

FEMU supports multiple operating modes. Select the appropriate script based on your needs:

```mermaid
flowchart LR
    FEMU["FEMU Executable<br/>(qemu-system-x86_64)"]
    
    subgraph "Mode Selection Scripts"
    BB["run-blackbox.sh"]
    WB["run-whitebox.sh"]
    NS["run-nossd.sh"]
    ZN["run-zns.sh"]
    end
    
    subgraph "Operating Modes"
    BBSSD["BlackBox SSD Mode<br/>(Device-managed FTL)"]
    OCSSD["WhiteBox SSD Mode<br/>(OpenChannel SSD)"]
    NOSSD["NoSSD Mode<br/>(Fast NVMe)"]
    ZNSSSD["ZNS SSD Mode<br/>(Zoned Namespace)"]
    end
    
    BB --> FEMU
    WB --> FEMU
    NS --> FEMU
    ZN --> FEMU
    
    FEMU --> BBSSD
    FEMU --> OCSSD
    FEMU --> NOSSD
    FEMU --> ZNSSSD
```

### 5.1 BlackBox SSD Mode

Emulates a traditional SSD with device-managed FTL:

```bash
./run-blackbox.sh
```

Note: BlackBox SSD parameters are currently hard-coded in `hw/femu/ftl/ftl.c`. You may need to modify them according to your requirements and recompile.

Sources: [README.md:242-252]()

### 5.2 WhiteBox SSD Mode (OpenChannel SSD)

Emulates an OpenChannel SSD that exposes internal flash management to the host:

```bash
./run-whitebox.sh
```

By default, this runs in OCSSD 2.0 mode. To use OCSSD 1.2, edit `run-whitebox.sh` and set `OCVER=1`.

Sources: [README.md:254-272]()

### 5.3 NoSSD Mode

Provides fast NVMe emulation without SSD-specific logic:

```bash
./run-nossd.sh
```

This mode is useful for basic performance benchmarking or emulating storage-class memory (SCM) like Intel Optane.

Sources: [README.md:274-284]()

### 5.4 ZNS SSD Mode

Emulates a Zoned Namespace SSD:

```bash
./run-zns.sh
```

Sources: [README.md:286-290]()

## 6. Accessing the FEMU VM

### 6.1 Console Access

If you configured your VM correctly, you should see a text-based login prompt in the terminal where you launched FEMU.

### 6.2 SSH Access

FEMU's run scripts map host port 8080 to guest port 22, allowing SSH access:

1. Install OpenSSH server in the VM:
```bash
sudo apt-get install openssh-server
```

2. From your host machine, connect via SSH:
```bash
ssh -p8080 username@localhost
```

Sources: [README.md:210-222]()

## 7. Performance Optimization

For optimal performance, you can use CPU pinning to assign specific CPU cores to the VM:

```bash
./pin.sh
```

The `pin.sh` script:
1. Pins virtual CPUs to specific physical CPUs
2. Pins the QEMU main thread to the remaining CPUs

This improves performance by reducing CPU contention and context switching.

Sources: [README.md:228-240](), [femu-scripts/pin.sh:1-14]()

## 8. Tested Environment Compatibility

### 8.1 Host Environment

FEMU has been successfully compiled and tested on:

| Linux Distribution | Kernel | GCC    | Ninja  | Python |
| :---------------- | :----- | :----- | :----- | :----- |
| Gentoo           | 5.10   | 9.3.0  | 1.10.1 | 3.7.9  |
| Ubuntu 16.04.5   | 4.15.0 | 5.4.0  | 1.8.2  | 3.6.0  |
| Ubuntu 20.04.1   | 5.4.0  | 9.3.0  | 1.10.0 | 3.8.2  |
| Ubuntu 22.04.2   | 5.15.0 | 11.3.0 | 1.10.1 | 3.10.6 |

### 8.2 Guest Environment

Compatibility of FEMU modes with different guest kernel versions:

| Mode \ Guest Kernel | 4.16 | 4.20 | 5.4 | 5.10 | 6.1 | 6.9 |
| :----------------- | :--: | :--: | :--: | :--: | :--: | :--: |
| NoSSD              | ✓    | ✓    | ✓    | ✓    | ✓    | ✓    |
| BlackBox SSD       | ✓    | ✓    | ✓    | ✓    | ✓    | ✓    |
| OpenChannel-SSD v1.2 | ✓  | ✓    | ✓    | ✓    | ✗    | ✗    |
| OpenChannel-SSD v2.0 | ✗  | ✓    | ✓    | ✓    | ✗    | ✗    |
| Zoned-Namespace (ZNS) SSD | ✗ | ✗  | ✗    | ✓    | ✓    | ✓    |

Sources: [README.md:128-146]()

## 9. Troubleshooting

### 9.1 Common Issues

1. **Compilation Failures**:
   - Ensure all dependencies are installed (`pkgdep.sh`)
   - Check host system compatibility (see Section 8.1)

2. **VM Won't Boot**:
   - Verify KVM is enabled and functioning
   - Ensure your CPU supports virtualization and it's enabled in BIOS
   - Check you have sufficient memory (at least 12GB recommended)

3. **Poor Performance**:
   - Use CPU pinning (`pin.sh`)
   - Ensure you're running on a physical machine, not inside another VM
   - Allocate sufficient memory to the VM

For additional assistance, refer to the [FEMU GitHub page](https://github.com/vtess/FEMU) or submit an issue.

---

# Page: System Architecture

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

# Page: NVMe Controller Design

# NVMe Controller Design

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



## Purpose and Scope

This document details the design and implementation of the NVMe (Non-Volatile Memory Express) controller in FEMU (Fast EMUlator). It covers the controller's architecture, initialization, command processing pipeline, and interaction with other FEMU components. The document focuses on the core NVMe functionality that is common across all FEMU operating modes. For mode-specific details, see [Flash Translation Layer (FTL)](#3.2) and individual mode documentation ([BlackBox SSD Mode](#4.1), [WhiteBox SSD Mode](#4.2), [ZNS SSD Mode](#4.3), and [NoSSD Mode](#4.4)).

## Controller Architecture Overview

The NVMe controller in FEMU implements a PCIe-based interface following the NVMe specification. It translates NVMe commands from the host into internal operations for the emulated SSD.

```mermaid
flowchart TD
    Host["Host System"] -->|"PCIe/NVMe Commands"| MMIO["NVMe MMIO Interface<br/>(Bar Registers)"]
    MMIO --> CC["Controller Configuration"]
    MMIO --> DB["Doorbell Registers"]

    DB -->|"Tail Updates"| SQs["Submission Queues (SQs)"]
    SQs -->|"Command Fetch"| CmdProc["Command Processor"]
    
    CmdProc -->|"Admin Commands"| AdminProc["Admin Command<br/>Processing"]
    CmdProc -->|"I/O Commands"| IOProc["I/O Command<br/>Processing"]
    
    AdminProc --> AdminFuncs["Admin Functions<br/>(Identify, Create/Delete Queues, etc.)"]
    IOProc --> IOFuncs["I/O Functions<br/>(Read, Write, Flush, etc.)"]
    
    IOFuncs -->|"Mode-Specific<br/>Implementation"| FTL["Flash Translation Layer"]
    FTL --> Backend["DRAM Backend Storage"]
    
    IOProc -->|"Completion"| CQs["Completion Queues (CQs)"]
    AdminProc -->|"Completion"| CQs
    
    CQs -->|"Interrupt"| Host
```

Sources: [hw/femu/nvme.h:34-48](), [hw/femu/femu.c:82-140](), [hw/femu/nvme-io.c:1-95]()

## Controller Data Structures

The primary structure representing the NVMe controller is `FemuCtrl`, which contains all state information and interfaces to manage the controller.

```mermaid
classDiagram
    class FemuCtrl {
        +NvmeBar bar
        +NvmeFeatureVal features
        +NvmeSQueue *sq[]
        +NvmeCQueue *cq[]
        +NvmeNamespace namespaces[]
        +NvmeIdCtrl id_ctrl
        +uint8_t *cmbuf
        +MemoryRegion iomem
        +MemoryRegion ctrl_mem
        +void* ext_ops
    }
    
    class NvmeBar {
        +uint64_t cap
        +uint32_t vs
        +uint32_t intms
        +uint32_t intmc
        +uint32_t cc
        +uint32_t csts
        +uint32_t aqa
        +uint64_t asq
        +uint64_t acq
    }
    
    class NvmeSQueue {
        +uint16_t sqid
        +uint16_t cqid
        +uint32_t head
        +uint32_t tail
        +uint32_t size
        +uint64_t dma_addr
        +uint64_t dma_addr_hva
        +NvmeRequest *io_req
        +QTAILQ_HEAD req_list
        +QTAILQ_HEAD out_req_list
    }
    
    class NvmeCQueue {
        +uint16_t cqid
        +uint8_t phase
        +uint32_t head
        +uint32_t tail
        +uint32_t size
        +uint64_t dma_addr
        +uint64_t dma_addr_hva
        +QTAILQ_HEAD req_list
        +QTAILQ_HEAD sq_list
    }
    
    class NvmeNamespace {
        +uint32_t id
        +uint64_t size
        +uint64_t ns_blks
        +NvmeIdNs id_ns
        +void *state
    }
    
    class NvmeRequest {
        +NvmeSQueue *sq
        +NvmeCQueue *cq
        +NvmeNamespace *ns
        +uint16_t status
        +uint64_t slba
        +uint16_t is_write
        +NvmeCmd cmd
        +NvmeCqe cqe
        +QEMUSGList qsg
        +QEMUIOVector iov
    }

    FemuCtrl --> NvmeBar
    FemuCtrl --> NvmeSQueue: contains
    FemuCtrl --> NvmeCQueue: contains
    FemuCtrl --> NvmeNamespace: contains
    NvmeSQueue --> NvmeRequest: processes
    NvmeCQueue --> NvmeSQueue: associated with
```

Sources: [hw/femu/nvme.h:1199-2573]()

## Controller Initialization

Controller initialization involves multiple steps to set up the PCIe device, register spaces, controller capabilities, and internal data structures.

### Initialization Flow

```mermaid
sequenceDiagram
    participant Host as Host System
    participant QEMU as QEMU/FEMU
    participant FemuCtrl as NVMe Controller
    participant PCIe as PCIe Interface
    
    Host->>QEMU: Initialize FEMU Device
    QEMU->>FemuCtrl: femu_realize()
    FemuCtrl->>FemuCtrl: nvme_check_constraints()
    FemuCtrl->>FemuCtrl: init_dram_backend()
    FemuCtrl->>FemuCtrl: nvme_init_pci()
    FemuCtrl->>PCIe: pci_register_bar()
    FemuCtrl->>PCIe: msix_init_exclusive_bar()
    FemuCtrl->>FemuCtrl: nvme_init_ctrl()
    FemuCtrl->>FemuCtrl: nvme_init_namespaces()
    FemuCtrl->>FemuCtrl: nvme_register_extensions()
    
    Host->>FemuCtrl: Enable Controller (Set CC.EN)
    FemuCtrl->>FemuCtrl: nvme_start_ctrl()
    FemuCtrl->>FemuCtrl: nvme_init_cq(admin_cq)
    FemuCtrl->>FemuCtrl: nvme_init_sq(admin_sq)
    FemuCtrl->>FemuCtrl: Start I/O processing
```

The initialization process consists of these key steps:

1. PCIe device setup with BAR regions
2. Controller register initialization
3. Controller features configuration
4. Namespace initialization
5. Queue infrastructure setup
6. Extension registration for specific modes (BlackBox, WhiteBox, ZNS)

The controller isn't fully operational until the host sets the Enable bit in the Controller Configuration (CC) register.

Sources: [hw/femu/femu.c:533-571](), [hw/femu/femu.c:393-466](), [hw/femu/femu.c:46-81]()

## Command Queue System

The NVMe controller's command queue system is the foundation for processing all commands. It consists of paired Submission Queues (SQs) and Completion Queues (CQs).

```mermaid
flowchart TB
    subgraph "Host Memory"
        ASQ["Admin Submission<br/>Queue (ID=0)"]
        ACQ["Admin Completion<br/>Queue (ID=0)"]
        SQ1["I/O Submission<br/>Queue (ID=1)"]
        CQ1["I/O Completion<br/>Queue (ID=1)"]
        SQn["I/O Submission<br/>Queue (ID=n)"]
        CQn["I/O Completion<br/>Queue (ID=n)"]
    end
    
    subgraph "NVMe Controller"
        DB["Doorbell<br/>Registers"]
        CP["Command<br/>Processor"]
        INT["Interrupt<br/>Management"]
    end
    
    ASQ -->|"Fetch Commands"| CP
    CP -->|"Post Completions"| ACQ
    SQ1 -->|"Fetch Commands"| CP
    CP -->|"Post Completions"| CQ1
    SQn -->|"Fetch Commands"| CP
    CP -->|"Post Completions"| CQn
    
    DB -->|"Update<br/>SQ Tail"| ASQ
    DB -->|"Update<br/>SQ Tail"| SQ1
    DB -->|"Update<br/>SQ Tail"| SQn
    
    ACQ -->|"Trigger<br/>Interrupt"| INT
    CQ1 -->|"Trigger<br/>Interrupt"| INT
    CQn -->|"Trigger<br/>Interrupt"| INT
```

### Queue Initialization

Queues are created through a two-step process:
1. The host creates a Completion Queue (CQ) using the `Create I/O Completion Queue` command
2. The host then creates a Submission Queue (SQ) using the `Create I/O Submission Queue` command, associating it with a CQ

The controller uses the following functions for queue management:
- `nvme_init_cq()`: Initialize a completion queue
- `nvme_init_sq()`: Initialize a submission queue
- `nvme_free_cq()`: Clean up a completion queue
- `nvme_free_sq()`: Clean up a submission queue

Sources: [hw/femu/nvme-util.c:162-283]()

## Command Processing Pipeline

The command processing pipeline handles the entire lifecycle of NVMe commands from submission to completion.

```mermaid
sequenceDiagram
    participant Host as Host System
    participant SQ as Submission Queue
    participant CP as Command Processor
    participant BK as Backend Storage
    participant CQ as Completion Queue
    
    Host->>SQ: Submit Command
    Host->>CP: Ring Doorbell
    CP->>SQ: nvme_update_sq_tail() 
    CP->>SQ: Check for new commands
    SQ-->>CP: Return Command
    
    alt Admin Command
        CP->>CP: nvme_process_sq_admin()
        CP->>CP: Process in admin command handler
    else I/O Command
        CP->>CP: nvme_process_sq_io()
        CP->>CP: Parse command (nvme_io_cmd)
        CP->>BK: Execute command (e.g., nvme_rw)
        BK-->>CP: Command completed
    end
    
    CP->>CP: Create completion entry
    CP->>CQ: nvme_post_cqe()
    CP->>Host: Trigger interrupt (nvme_isr_notify)
    Host->>CQ: Process completion entry
    Host->>CQ: Update CQ head pointer
```

### Key Processing Functions

- **Admin Command Processing**: `nvme_process_sq_admin()`
- **I/O Command Processing**: `nvme_process_sq_io()`
- **Command Execution**: `nvme_io_cmd()` which dispatches to specific handlers like `nvme_rw()`, `nvme_dsm()`, etc.
- **Completion Handling**: `nvme_post_cqe()` and `nvme_process_cq_cpl()`

Sources: [hw/femu/nvme-io.c:39-95](), [hw/femu/nvme-io.c:420-466](), [hw/femu/nvme-io.c:468-498]()

## I/O Command Execution

The I/O command execution path is responsible for processing read, write, and other data-related commands.

```mermaid
flowchart TD
    IOCmd["I/O Command<br/>(from SQ)"] --> CheckType["Check Opcode"]
    
    CheckType -->|"READ"| Read["nvme_rw()<br/>(is_write=false)"]
    CheckType -->|"WRITE"| Write["nvme_rw()<br/>(is_write=true)"]
    CheckType -->|"FLUSH"| Flush["nvme_flush()"]
    CheckType -->|"DSM"| DSM["nvme_dsm()"]
    CheckType -->|"COMPARE"| Compare["nvme_compare()"]
    CheckType -->|"Other"| Other["Other I/O Commands<br/>(e.g., WRITE_ZEROES)"]
    
    Read --> Map["Map PRPs<br/>(nvme_map_prp)"]
    Write --> Map
    Map --> DataTransfer["Transfer Data<br/>(backend_rw)"]
    DataTransfer --> TimeModel["Apply Timing Model<br/>(For Latency Emulation)"]
    TimeModel --> CplEntry["Create Completion Entry<br/>(nvme_post_cqe)"]
    
    DSM --> Update["Update Namespace Metadata"]
    Flush --> DoNothing["No-Op (Most Implementations)"]
    Compare --> DoCompare["Compare Data with Backend"]
    Other --> ProcessOther["Mode-Specific Processing"]
    
    Update --> CplEntry
    DoNothing --> CplEntry
    DoCompare --> CplEntry
    ProcessOther --> CplEntry
    
    CplEntry --> PostCQ["Post to Completion Queue"]
```

Each I/O command follows these steps:
1. Command validation (checking parameters, capacity, etc.)
2. PRP/SGL processing to set up data transfer
3. Execution of the specific command functionality
4. Optional timing emulation to model real SSD behavior
5. Completion entry generation and notification

Sources: [hw/femu/nvme-io.c:237-280](), [hw/femu/nvme-io.c:322-418]()

## DMA Operations

NVMe commands often involve data transfer between host memory and the controller, which is handled through DMA operations.

```mermaid
flowchart TB
    subgraph "Host Memory"
        PRP1["PRP1<br/>(First Page)"]
        PRP2["PRP2<br/>(Second Page<br/>or PRP List)"]
        PRPList["PRP List<br/>(Multiple Pages)"]
    end
    
    subgraph "NVMe Controller"
        NVMeCmd["NVMe Command<br/>with DMA Pointers"]
        MapPRP["nvme_map_prp()"]
        SGList["SG List or IOVector"]
        DMAOp["DMA Read/Write<br/>Operations"]
    end
    
    NVMeCmd -->|"Extract PRP1/PRP2"| MapPRP
    MapPRP -->|"Access"| PRP1
    MapPRP -->|"Access if needed"| PRP2
    PRP2 -->|"Points to<br/>(if multiple pages)"| PRPList
    MapPRP -->|"Access if needed"| PRPList
    MapPRP -->|"Build"| SGList
    SGList -->|"Use for transfer"| DMAOp
```

The key DMA functions are:
- `nvme_map_prp()`: Handles Physical Region Page (PRP) mapping
- `dma_read_prp()`: Reads data from host to controller using PRPs
- `dma_write_prp()`: Writes data from controller to host using PRPs

Sources: [hw/femu/dma.c:23-162]()

## Controller Registers and Interface

The NVMe controller exposes a register interface through the PCI BAR region. These registers control the controller's operation and provide status information.

### Key Controller Registers

| Register | Offset | Description |
|----------|--------|-------------|
| CAP      | 0x00   | Controller Capabilities |
| VS       | 0x08   | Version |
| INTMS    | 0x0C   | Interrupt Mask Set |
| INTMC    | 0x10   | Interrupt Mask Clear |
| CC       | 0x14   | Controller Configuration |
| CSTS     | 0x1C   | Controller Status |
| AQA      | 0x24   | Admin Queue Attributes |
| ASQ      | 0x28   | Admin Submission Queue Base Address |
| ACQ      | 0x30   | Admin Completion Queue Base Address |
| Doorbells| 0x1000+| Queue Doorbells |

The controller register handling is implemented in:
- `nvme_mmio_read()`: Reads controller registers
- `nvme_mmio_write()`: Writes to controller registers
- `nvme_write_bar()`: Updates specific register fields
- `nvme_process_db_admin()`: Processes admin queue doorbell writes
- `nvme_process_db_io()`: Processes I/O queue doorbell writes

Sources: [hw/femu/femu.c:83-140](), [hw/femu/femu.c:142-273]()

## Controller State Management

The NVMe controller goes through several states during its lifecycle, controlled by the CC.EN (Enable) and CC.SHN (Shutdown) bits in the Controller Configuration register.

```mermaid
stateDiagram-v2
    [*] --> NotReady: Power On
    NotReady --> Ready: "Set CC.EN=1<br/>nvme_start_ctrl()"
    Ready --> NotReady: "Set CC.EN=0<br/>nvme_clear_ctrl()"
    
    Ready --> ShuttingDown: "Set CC.SHN!=0"
    ShuttingDown --> ShutDown: "Controller Completes<br/>Shutdown Process"
    ShutDown --> NotReady: "Set CC.SHN=0"
    
    NotReady --> [*]: Power Off
    ShutDown --> [*]: Power Off
```

The state transition logic is implemented in `nvme_write_bar()` when processing writes to the CC register.

Sources: [hw/femu/femu.c:8-44](), [hw/femu/femu.c:94-120]()

## Multi-Queue Support

NVMe's multi-queue architecture allows parallel command processing. FEMU implements this with a configurable number of submission and completion queues.

```mermaid
flowchart TB
    Host["Host System"]
    
    subgraph "NVMe Controller"
        ASQ["Admin Submission Queue<br/>(ID=0)"]
        ACQ["Admin Completion Queue<br/>(ID=0)"]
        
        subgraph "I/O Queue Pairs"
            SQ1["Submission Queue 1"]
            CQ1["Completion Queue 1"]
            SQ2["Submission Queue 2"]
            CQ2["Completion Queue 2"]
            SQn["..."]
            CQn["..."]
        end
        
        Poller1["NVMe Poller<br/>Thread 1"]
        Poller2["NVMe Poller<br/>Thread 2"]
    end
    
    Host -->|"Admin Commands"| ASQ
    Host -->|"I/O Commands"| SQ1
    Host -->|"I/O Commands"| SQ2
    Host -->|"I/O Commands"| SQn
    
    ASQ --> ACQ
    SQ1 --> Poller1
    SQ2 --> Poller1
    Poller1 --> CQ1
    Poller1 --> CQ2
    
    SQn --> Poller2
    Poller2 --> CQn
    
    ACQ -->|"Completions"| Host
    CQ1 -->|"Completions"| Host
    CQ2 -->|"Completions"| Host
    CQn -->|"Completions"| Host
```

Key aspects of multi-queue implementation:
- Queue creation through Admin command interface
- Mapping of queues to MSI-X interrupts
- Queue processing by NVMe poller threads
- Optional multi-poller mode for increased parallelism

Sources: [hw/femu/nvme-io.c:193-235](), [hw/femu/nvme-util.c:162-194](), [hw/femu/nvme-util.c:229-271]()

## Integration with SSD Emulation Backends

The NVMe controller interfaces with different SSD emulation backends based on the FEMU operating mode.

```mermaid
flowchart LR
    Host["Host System"] -->|"NVMe Commands"| Ctrl["NVMe Controller<br/>(FemuCtrl)"]
    
    Ctrl -->|"Mode Selection"| Modes
    
    subgraph Modes["SSD Emulation Modes"]
        BB["BlackBox SSD<br/>(Device-managed FTL)"]
        WB["WhiteBox SSD<br/>(OCSSD/Host-managed)"]
        ZNS["Zoned Namespace<br/>SSD"]
        NO["NoSSD<br/>(Raw NVMe)"]
    end
    
    BB -->|"ext_ops.io_cmd"| BBFTL["BlackBox FTL<br/>Implementation"]
    WB -->|"ext_ops.io_cmd"| OC["OpenChannel<br/>Implementation<br/>(OC1.2/OC2.0)"]
    ZNS -->|"ext_ops.io_cmd"| ZFTL["Zone-Based<br/>FTL Implementation"]
    
    BBFTL --> Backend["DRAM Backend<br/>Storage"]
    OC --> Backend
    ZFTL --> Backend
    NO --> Backend
```

The integration is implemented through:
- `FemuExtCtrlOps` structure with mode-specific function pointers
- Extension registration in `nvme_register_extensions()`
- Mode-specific initialization and command handling
- Backend storage access via `backend_rw()`

Sources: [hw/femu/femu.c:507-531](), [hw/femu/nvme-io.c:420-466]()

## Summary

The NVMe controller design in FEMU provides a complete implementation of the NVMe specification for SSD emulation. It supports:

- Full NVMe register interface
- Admin and I/O command processing
- Multi-queue architecture
- DMA operations for data transfer
- Different SSD emulation backends
- Configurable timing models for realistic performance

This design enables FEMU to accurately emulate various types of SSDs, supporting both research and development of storage systems and software.

---

# Page: Flash Translation Layer (FTL)

# Flash Translation Layer (FTL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [femu-scripts/pkgdep.sh](femu-scripts/pkgdep.sh)
- [hw/femu/bbssd/ftl.c](hw/femu/bbssd/ftl.c)
- [hw/femu/intr.c](hw/femu/intr.c)
- [hw/femu/nvme-admin.c](hw/femu/nvme-admin.c)
- [hw/femu/zns/zftl.c](hw/femu/zns/zftl.c)

</details>



The Flash Translation Layer (FTL) is a critical component in Solid State Drive (SSD) architecture that manages the translation between logical addresses used by the host system and physical addresses in NAND flash memory. This page explains how the FTL is implemented in FEMU, its key components, and how it manages various flash operations.

For information about specific SSD operating modes that use the FTL, see [BlackBox SSD Mode](#4.1), [WhiteBox SSD Mode](#4.2), or [ZNS SSD Mode](#4.3).

## FTL Architecture in FEMU

In FEMU, the FTL is implemented differently depending on the SSD emulation mode. This page focuses primarily on the generic concepts that apply across all modes, with particular attention to the BlackBox SSD mode which has the most complete FTL implementation.

### Key Components

The FEMU FTL consists of several key components:

1. **Mapping Tables**: Translates between logical addresses (LPNs) and physical addresses (PPAs)
2. **Garbage Collection**: Reclaims space by cleaning blocks with invalid pages
3. **Write Pointer**: Manages the allocation of new pages for writes
4. **Line Management**: Groups blocks across channels and LUNs for more efficient management
5. **FTL Thread**: Processes I/O requests and interacts with the emulated NAND flash

### FTL Architecture Diagram

```mermaid
graph TD
    Host["Host System"] -->|"Read/Write Commands"| IO["NVMe I/O Path"]
    IO --> FTL["Flash Translation Layer (FTL)"]
    
    subgraph "FTL Components"
        FTL --> MapTbl["Mapping Table<br/>LPN → PPA"]
        FTL --> RMap["Reverse Mapping<br/>PPA → LPN"]
        FTL --> WP["Write Pointer"]
        FTL --> LM["Line Management"]
        LM --> FL["Free Lines"]
        LM --> VL["Victim Lines"]
        LM --> FL2["Full Lines"]
        FTL --> GC["Garbage Collection"]
    end
    
    FTL --> NAND["NAND Flash Array"]
    
    subgraph "NAND Structure"
        NAND --> Channels["Channels"]
        Channels --> LUNs["LUNs"]
        LUNs --> Planes["Planes"]
        Planes --> Blocks["Blocks"]
        Blocks --> Pages["Pages"]
    end
    
    GC -->|"Reclaim Space"| Blocks
    WP -->|"Allocate New Pages"| Pages
    MapTbl -.->|"Address Translation"| Host
```

Sources: [hw/femu/bbssd/ftl.c:1-921]()

## Logical to Physical Address Mapping

The core function of the FTL is to maintain a mapping between logical page numbers (LPNs) and physical page addresses (PPAs). This mapping is necessary because NAND flash memory cannot be directly overwritten without first erasing an entire block, which affects many pages at once.

### Mapping Table Structure

In FEMU, the mapping table is implemented as an array where each entry maps a logical page number to its physical location:

```mermaid
graph LR
    subgraph "Mapping Table"
        LPN0["LPN 0"] --> PPA0["PPA {ch:0, lun:0, pl:0, blk:5, pg:3}"]
        LPN1["LPN 1"] --> PPA1["PPA {ch:1, lun:2, pl:0, blk:1, pg:7}"] 
        LPN2["LPN 2"] --> PPA2["PPA {ch:0, lun:1, pl:0, blk:3, pg:2}"]
        LPNn["LPN n"] --> PPAn["PPA {ch:7, lun:7, pl:0, blk:4, pg:1}"]
    end
    
    subgraph "Reverse Mapping"
        PPA0r["PPA Index"] --> LPN0r["LPN"]
        PPA1r["PPA Index"] --> LPN1r["LPN"]
        PPA2r["PPA Index"] --> LPN2r["LPN"]
        PPAnr["PPA Index"] --> LPNnr["LPN"]
    end
```

Sources: [hw/femu/bbssd/ftl.c:17-26](), [hw/femu/bbssd/ftl.c:44-57](), [hw/femu/bbssd/ftl.c:343-351](), [hw/femu/bbssd/ftl.c:353-361]()

### Physical Page Address Structure

Each physical page address (PPA) in FEMU has a hierarchical structure that maps to the physical organization of NAND flash:

```mermaid
graph TD
    PPA["Physical Page Address (PPA)"] --> CH["Channel (ch)"]
    PPA --> LUN["LUN (lun)"]
    PPA --> PL["Plane (pl)"]
    PPA --> BLK["Block (blk)"]
    PPA --> PG["Page (pg)"]
    PPA --> SEC["Sector (sec)"]
```

The translation from a logical address to a physical address is handled by the functions `get_maptbl_ent` and `set_maptbl_ent`:

Sources: [hw/femu/bbssd/ftl.c:17-26](), [hw/femu/zns/zftl.c:7-16]()

## Page Allocation and Write Operations

### Write Pointer Management

FEMU uses a write pointer to track the next available page for writes. This write pointer advances through the NAND structure in a specific pattern:

```mermaid
graph TD
    Write["Write Request"] --> Allocate["Allocate New PPA"]
    Allocate --> GetWP["Get Write Pointer"]
    GetWP --> NewPPA["Generate New PPA"]
    NewPPA --> UpdateMap["Update Mapping Table"]
    UpdateMap --> MarkValid["Mark Page as Valid"]
    MarkValid --> AdvanceWP["Advance Write Pointer"]
    
    subgraph "Write Pointer Advancement"
        AdvanceWP --> IncCH["Increment Channel"]
        IncCH -- "If ch == max_ch" --> ResetCH["Reset Channel, Increment LUN"]
        ResetCH -- "If lun == max_lun" --> ResetLUN["Reset LUN, Increment Page"]
        ResetLUN -- "If pg == max_pg" --> ResetPG["Reset Page, Move to New Line"]
    end
```

Sources: [hw/femu/bbssd/ftl.c:117-134](), [hw/femu/bbssd/ftl.c:157-209](), [hw/femu/bbssd/ftl.c:211-224]()

### Write Process

When a write request arrives at the FTL, the following steps occur:

1. Check if garbage collection is needed
2. For each logical page in the write request:
   - Check if it's already mapped to a physical page
   - If mapped, mark the old physical page as invalid
   - Allocate a new physical page using the write pointer
   - Update the mapping table
   - Mark the new page as valid
   - Advance the write pointer
   - Emulate NAND write latency

Sources: [hw/femu/bbssd/ftl.c:806-859](), [hw/femu/zns/zftl.c:260-310]()

## Garbage Collection

Garbage collection (GC) is a critical operation in SSDs that reclaims space from blocks containing invalid pages. In FEMU, this is implemented through several components:

### Line Management

FEMU manages NAND blocks using "lines", which group blocks across channels and LUNs. Lines are categorized as:

- **Free Lines**: Lines available for new writes
- **Victim Lines**: Lines with some invalid pages that can be reclaimed
- **Full Lines**: Lines with all valid pages

```mermaid
graph TD
    GC["Garbage Collection"] --> Check["Check GC Threshold"]
    Check -- "Should GC" --> Select["Select Victim Line"]
    Select --> Valid{Has Valid Pages?}
    Valid -- Yes --> ReadValid["Read Valid Pages"]
    ReadValid --> RelocateData["Relocate Data to New Pages"]
    Valid -- No --> EraseBlocks["Erase Blocks"]
    RelocateData --> EraseBlocks
    EraseBlocks --> MarkFree["Mark Line as Free"]
    MarkFree --> Return["Return to Free Line List"]
```

Sources: [hw/femu/bbssd/ftl.c:7-15](), [hw/femu/bbssd/ftl.c:668-688](), [hw/femu/bbssd/ftl.c:724-768]()

### GC Thresholds

FEMU implements two garbage collection thresholds:

1. **Regular GC Threshold**: Triggers normal-priority garbage collection
2. **High GC Threshold**: Triggers urgent garbage collection (typically during high write pressure)

The thresholds are based on the number of free lines available:

```
gc_thres_lines = (1 - gc_thres_pcent) * tt_lines
gc_thres_lines_high = (1 - gc_thres_pcent_high) * tt_lines
```

Sources: [hw/femu/bbssd/ftl.c:278-283]()

## FTL Command Processing

The FTL processes commands through a dedicated thread that handles I/O requests from the NVMe submission queues:

```mermaid
sequenceDiagram
    participant Host as Host System
    participant NVMe as NVMe Queue
    participant FTL as FTL Thread
    participant NAND as NAND Flash Emulation
    
    Host->>NVMe: Submit I/O Request
    NVMe->>FTL: Enqueue Request
    
    alt Write Request
        FTL->>FTL: Check GC Threshold
        FTL->>FTL: Update Mapping Table
        FTL->>NAND: Write to Flash
        NAND-->>FTL: Calculate Write Latency
    else Read Request
        FTL->>FTL: Translate LPN to PPA
        FTL->>NAND: Read from Flash
        NAND-->>FTL: Calculate Read Latency
    end
    
    FTL->>NVMe: Enqueue Completion
    NVMe->>Host: Post Completion
    
    opt Background GC
        FTL->>FTL: Check GC Threshold
        FTL->>FTL: Perform Garbage Collection
    end
```

Sources: [hw/femu/bbssd/ftl.c:861-920](), [hw/femu/zns/zftl.c:312-367]()

### Request Handling

The FTL thread dequeues requests from the NVMe submission queues and processes them according to their type:

1. **Read Requests**: Lookup the physical address in the mapping table and read from NAND
2. **Write Requests**: Allocate new physical pages, update the mapping table, and write to NAND
3. **DSM (Data Set Management) Requests**: Handle TRIM/DEALLOCATE commands

After processing, the request is placed in the completion queue with the calculated latency.

Sources: [hw/femu/bbssd/ftl.c:770-804](), [hw/femu/bbssd/ftl.c:806-859](), [hw/femu/zns/zftl.c:170-200](), [hw/femu/zns/zftl.c:260-310]()

## Latency Emulation

FEMU provides accurate SSD performance emulation by modeling the latencies associated with NAND flash operations:

1. **Read Latency**: Time to read a page from NAND flash
2. **Write Latency**: Time to program a page in NAND flash
3. **Erase Latency**: Time to erase a block
4. **Channel Transfer Latency**: Time to transfer data through the flash channel

These latencies are configurable and are applied to each I/O operation to provide realistic timing behavior.

```mermaid
graph TD
    Req["I/O Request"] --> Type{Operation Type}
    Type -- "Read" --> ReadLat["Apply Read Latency"]
    Type -- "Write" --> WriteLat["Apply Write Latency"]
    Type -- "Erase" --> EraseLat["Apply Erase Latency"]
    
    ReadLat --> Channel["Apply Channel Transfer Latency"]
    WriteLat --> Channel
    EraseLat --> Result["Return Completion with Latency"]
    Channel --> Result
```

Sources: [hw/femu/bbssd/ftl.c:456-525](), [hw/femu/zns/zftl.c:71-117]()

## Differences Between FTL Implementations

While the core concepts remain the same, FEMU implements different FTL variants depending on the SSD mode:

1. **BlackBox FTL** (`hw/femu/bbssd/ftl.c`): A full-featured FTL with device-managed mapping and garbage collection.
2. **Zoned FTL** (`hw/femu/zns/zftl.c`): An FTL implementation for Zoned Namespaces (ZNS) that enforces sequential write constraints.

Each implementation shares the fundamental FTL operations but adapts them to their specific requirements and constraints.

Sources: [hw/femu/bbssd/ftl.c:1-921](), [hw/femu/zns/zftl.c:1-368]()

---

# Page: FEMU Operating Modes

# FEMU Operating Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [femu-scripts/run-blackbox.sh](femu-scripts/run-blackbox.sh)
- [femu-scripts/run-nossd.sh](femu-scripts/run-nossd.sh)
- [femu-scripts/run-whitebox.sh](femu-scripts/run-whitebox.sh)

</details>



## Purpose and Scope

This document provides a comprehensive explanation of the different SSD emulation modes available in FEMU (Fast EMUlator). It details each mode's characteristics, configuration parameters, and appropriate use cases. For information about installing FEMU and setting up the VM environment, see [Installation and Setup](#2). For details on the overall system architecture, see [System Architecture](#3).

## Overview of FEMU Operating Modes

FEMU supports multiple SSD emulation modes to accommodate different research and development needs. Each mode represents a distinct SSD architecture or interface paradigm.

```mermaid
flowchart TD
    FEMU["FEMU NVMe Controller"] --> BB["BlackBox SSD Mode (BBSSD)
    Device-managed FTL
    femu_mode=1"]
    
    FEMU --> WB["WhiteBox SSD Mode (OCSSD)
    Host-managed FTL
    femu_mode=0"]
    
    FEMU --> ZNS["Zoned Namespace SSD Mode (ZNSSD)
    Zone-based interface
    femu_mode=3"]
    
    FEMU --> NO["NoSSD Mode
    Fast NVMe device
    femu_mode=2"]
    
    BB --> BB_FTL["Page-level mapping FTL
    Garbage collection
    Wear leveling"]
    
    WB --> OC_SPEC["OpenChannel SSD
    Spec 1.2/2.0 support
    Raw flash access"]
    
    ZNS --> ZONES["Zone management
    Sequential write constraints
    Zone states"]
    
    NO --> SCM["Storage Class Memory emulation
    Low latency
    No flash management"]
    
    BB_FTL --> NAND["NAND Flash Simulation"]
    OC_SPEC --> NAND
    ZONES --> NAND
```

Sources: [README.md:71-86](), [femu-scripts/run-blackbox.sh:36](), [femu-scripts/run-whitebox.sh:73]()

## Mode Selection

FEMU operating modes are selected at runtime using the `femu_mode` parameter passed to the device. Each mode has a designated script to simplify configuration:

| Mode | femu_mode | Run Script | Description |
|------|-----------|------------|-------------|
| WhiteBox (OCSSD) | 0 | run-whitebox.sh | Host-managed FTL with OpenChannel SSD interface |
| BlackBox (BBSSD) | 1 | run-blackbox.sh | Device-managed FTL with traditional NVMe interface |
| NoSSD | 2 | run-nossd.sh | Fast NVMe device without SSD-specific logic |
| ZNS | 3 | run-zns.sh | Zone-based interface with sequential write constraints |

Sources: [README.md:242-289](), [femu-scripts/run-whitebox.sh:73](), [femu-scripts/run-blackbox.sh:36]()

## BlackBox SSD Mode (BBSSD)

BlackBox SSD mode emulates a conventional SSD where the Flash Translation Layer (FTL) is managed by the device itself, similar to most commercial SSDs. This mode uses a page-level mapping FTL implementation.

### Configuration Parameters

BlackBox mode offers extensive configurability for SSD controller layout and operation timing:

```mermaid
graph TD
    subgraph "BlackBox SSD Layout Hierarchy"
        SSD["SSD (ssd_size MB)"] --> CH["Channels (nchs)"]
        CH --> LUN["LUNs/Chips (luns_per_ch)"]
        LUN --> PL["Planes (pls_per_lun)"]
        PL --> BLK["Blocks (blks_per_pl)"]
        BLK --> PG["Pages (pgs_per_blk)"]
        PG --> SEC["Sectors (secs_per_pg)"]
    end
    
    subgraph "Timing Parameters"
        LAT["Latency Configuration"] --> RD["Page Read (pg_rd_lat)"]
        LAT --> WR["Page Write (pg_wr_lat)"]
        LAT --> ER["Block Erase (blk_er_lat)"]
        LAT --> TR["Channel Transfer (ch_xfer_lat)"]
    end
    
    subgraph "GC Parameters"
        GC["Garbage Collection"] --> TH["Normal Threshold
        (gc_thres_pcent)"]
        GC --> THH["High Threshold
        (gc_thres_pcent_high)"]
    end
```

The BlackBox SSD mode parameters include:

| Parameter Category | Parameter | Description | Default |
|-------------------|-----------|-------------|---------|
| Layout | secsz | Sector size in bytes | 512 |
| Layout | secs_per_pg | Sectors per flash page | 8 |
| Layout | pgs_per_blk | Pages per flash block | 256 |
| Layout | blks_per_pl | Blocks per plane | 256 |
| Layout | pls_per_lun | Planes per LUN | 1 |
| Layout | luns_per_ch | LUNs/chips per channel | 8 |
| Layout | nchs | Number of channels | 8 |
| Layout | ssd_size | SSD size in MB | 12288 |
| Timing | pg_rd_lat | Page read latency (ns) | 40000 |
| Timing | pg_wr_lat | Page write latency (ns) | 200000 |
| Timing | blk_er_lat | Block erase latency (ns) | 2000000 |
| Timing | ch_xfer_lat | Channel transfer time (ns) | 0 |
| GC | gc_thres_pcent | GC threshold (1-100) | 75 |
| GC | gc_thres_pcent_high | High GC threshold (1-100) | 95 |

Sources: [femu-scripts/run-blackbox.sh:10-49]()

### Use Cases

BlackBox SSD mode is ideal for:
- Conventional SSD workload analysis
- FTL algorithm development and testing
- Garbage collection strategy research
- Performance modeling of commercial SSDs

## WhiteBox SSD Mode (OCSSD)

WhiteBox SSD mode (also known as OpenChannel-SSD or OCSSD) implements a host-managed flash interface where the FTL functionality is moved from the device to the host. This enables more direct control over the underlying flash memory.

### OpenChannel Specification Support

FEMU supports both OpenChannel SSD specification versions:
- **Specification 1.2**: Older specification with a different addressing scheme
- **Specification 2.0**: Newer specification with improved addressing and capabilities

The OCSSD version is selectable via the `OCVER` parameter in the run script (1 for Spec 1.2, 2 for Spec 2.0).

### Configuration Parameters

WhiteBox mode provides configuration for the OCSSD geometry and characteristics:

```mermaid
graph TD
    subgraph "WhiteBox SSD Configuration"
        CONFIG["OCSSD Configuration"] --> SPEC["Specification Version (OCVER)"]
        CONFIG --> SIZE["SSD Size (ssd_size MB)"]
        CONFIG --> CH["Channels (num_channels)"]
        CONFIG --> LUN["LUNs/Chips per Channel (num_chips_per_channel)"]
        CONFIG --> PLN["Planes per Chip (num_planes_per_chip)"]
        CONFIG --> PG["Pages per Block (num_pages_per_block)"]
        CONFIG --> SEC["Sectors per Page (num_sectors_per_page)"]
        CONFIG --> SECT["HW Sector Size (hw_sector_size bytes)"]
        CONFIG --> OOB["OOB Size (oob_size bytes)"]
    end
```

Key parameters for WhiteBox SSD mode:

| Parameter | Description | Default |
|-----------|-------------|---------|
| OCVER | OCSSD Specification version (1 or 2) | 2 |
| ssd_size | Emulated SSD size in MB | 4096 |
| num_channels | Number of channels | 2 |
| num_chips_per_channel | Number of chips/dies per channel | 4 |
| num_planes_per_chip | Number of planes per chip | 2 |
| num_pages_per_block | Number of pages per block | 512 |
| num_sectors_per_page | Number of sectors per page | 4 |
| hw_sector_size | Hardware sector size in bytes | 4096 |
| oob_size | Out-of-band area size in bytes | 16 |

Sources: [femu-scripts/run-whitebox.sh:15-58]()

### Use Cases

WhiteBox SSD mode is suitable for:
- Host-side FTL development (using LightNVM or SPDK)
- Custom flash management algorithms
- Applications requiring direct flash access
- Academic research on novel flash management techniques
- Testing OpenChannel SSD compatibility

## ZNS SSD Mode (ZNSSD)

Zoned Namespace SSD mode implements the NVMe Zoned Namespace interface, where storage is divided into zones that must be written sequentially.

### Key Characteristics

- Storage divided into fixed-size zones
- Sequential write constraint within zones
- Zone management commands (open, close, reset, finish)
- Zone states (empty, open, closed, full, offline)
- Write pointer tracking per zone

### Use Cases

ZNS SSD mode is appropriate for:
- Zone-aware application development
- F2FS, ZNS-aware file system testing
- Host-managed SMR (Shingled Magnetic Recording) application testing
- Research on zone-based storage systems

Sources: [README.md:83-86](), [README.md:286-289]()

## NoSSD Mode

NoSSD mode provides a simple, high-performance NVMe device without any SSD-specific emulation logic.

### Configuration

NoSSD mode has minimal configuration, with the primary parameter being the device size:

```mermaid
graph TD
    subgraph "NoSSD Configuration"
        CONFIG["NoSSD Configuration"] --> SIZE["Device Size (devsz_mb)"]
        CONFIG --> ID["Device ID (id)"]
    end
```

Sources: [femu-scripts/run-nossd.sh:20-33]()

### Use Cases

NoSSD mode is ideal for:
- Storage Class Memory (SCM) emulation
- Intel Optane SSD or Z-NAND SSD emulation
- Basic NVMe performance benchmarking
- Applications requiring very low latency storage
- Testing without SSD-specific constraints

## Command Processing Flow Across Modes

The following diagram illustrates how NVMe commands are processed differently in each FEMU operating mode:

```mermaid
sequenceDiagram
    participant Host as "Host System"
    participant NVMe as "NVMe Interface"
    participant FEMU as "FEMU Controller"
    participant BB as "BlackBox Mode (femu_mode=1)"
    participant WB as "WhiteBox Mode (femu_mode=0)"
    participant ZNS as "ZNS Mode (femu_mode=3)"
    participant NO as "NoSSD Mode (femu_mode=2)"
    participant NAND as "NAND Flash Simulation"
    
    Host->>NVMe: Submit NVMe Command
    NVMe->>FEMU: Process Command
    
    alt BlackBox Mode
        FEMU->>BB: Route to BlackBox
        BB->>BB: Perform Page-level FTL mapping
        BB->>NAND: Simulate flash operation
        NAND-->>BB: Apply latency model
        BB-->>FEMU: Return result
    else WhiteBox Mode
        FEMU->>WB: Route to WhiteBox
        WB->>WB: Translate OCSSD address
        WB->>NAND: Direct flash access
        NAND-->>WB: Apply latency model
        WB-->>FEMU: Return result
    else ZNS Mode
        FEMU->>ZNS: Route to ZNS
        ZNS->>ZNS: Validate zone state & constraints
        ZNS->>NAND: Sequential zone access
        NAND-->>ZNS: Apply latency model
        ZNS-->>FEMU: Return result
    else NoSSD Mode
        FEMU->>NO: Route to NoSSD
        NO->>NO: Process command (no SSD logic)
        NO-->>FEMU: Return result (minimal latency)
    end
    
    FEMU->>NVMe: Complete Command
    NVMe->>Host: Return Result
```

Sources: [README.md:71-86]()

## Compatibility Considerations

Different FEMU modes have different compatibility requirements with guest kernel versions:

| Mode \ Guest Kernel | 4.16 | 4.20 | 5.4 | 5.10 | 6.1 | 6.9 |
|---------------------|------|------|-----|------|-----|-----|
| NoSSD               | ✓    | ✓    | ✓   | ✓    | ✓   | ✓   |
| BlackBox SSD        | ✓    | ✓    | ✓   | ✓    | ✓   | ✓   |
| OpenChannel-SSD v1.2| ✓    | ✓    | ✓   | ✓    | ✗   | ✗   |
| OpenChannel-SSD v2.0| ✗    | ✓    | ✓   | ✓    | ✗   | ✗   |
| Zoned-Namespace SSD | ✗    | ✗    | ✗   | ✓    | ✓   | ✓   |

Sources: [README.md:136-146]()

## Mode Selection Guide

To help users choose the most appropriate FEMU mode for their needs:

| If you want to... | Use this mode |
|-------------------|---------------|
| Emulate a conventional SSD with device-managed FTL | BlackBox (BBSSD) |
| Develop host-side FTL or custom flash management | WhiteBox (OCSSD) |
| Work with sequential write constraints and zones | ZNS |
| Benchmark with minimal storage overhead | NoSSD |
| Test compatibility with NVMe standard | Any mode |
| Emulate SCM/Optane-like performance | NoSSD |
| Perform FTL algorithm research | BlackBox (BBSSD) |
| Test OpenChannel SSD specifications | WhiteBox (OCSSD) |

Sources: [README.md:71-86](), [README.md:242-289]()

## Running Different Modes

To run FEMU in a specific mode, use the corresponding script:

- BlackBox SSD mode: `./run-blackbox.sh`
- WhiteBox SSD mode: `./run-whitebox.sh`
- NoSSD mode: `./run-nossd.sh`
- ZNS SSD mode: `./run-zns.sh`

Each script sets up the appropriate parameters for that specific mode.

Sources: [README.md:242-289](), [femu-scripts/run-blackbox.sh](), [femu-scripts/run-whitebox.sh](), [femu-scripts/run-nossd.sh]()

---

# Page: BlackBox SSD Mode

# BlackBox SSD Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [femu-scripts/run-blackbox.sh](femu-scripts/run-blackbox.sh)
- [femu-scripts/run-nossd.sh](femu-scripts/run-nossd.sh)
- [femu-scripts/run-whitebox.sh](femu-scripts/run-whitebox.sh)
- [hw/femu/bbssd/ftl.c](hw/femu/bbssd/ftl.c)
- [hw/femu/intr.c](hw/femu/intr.c)
- [hw/femu/nvme-admin.c](hw/femu/nvme-admin.c)

</details>



This document describes the BlackBox SSD Mode in FEMU, a configuration where the Flash Translation Layer (FTL) is managed by the emulated device itself rather than by the host. This approach mimics commercial SSDs where FTL operations are handled in firmware. For alternative approaches with host-managed FTL, see [WhiteBox SSD Mode](#4.2).

## Overview

BlackBox SSD mode provides a comprehensive SSD emulation with device-managed page-level mapping. It simulates the internal components of an SSD including channels, LUNs, planes, blocks, and pages. The emulated SSD handles logical-to-physical address translation, garbage collection, wear leveling, and other flash management tasks transparently from the host.

Applications running in the guest OS interact with the SSD using standard NVMe commands, with all internal management operations hidden from the host. This mode is useful for:

- Evaluating application performance on realistic SSD storage
- Testing software without exposing low-level SSD implementation details
- Emulating commercial SSD behavior with configurable performance characteristics 

## Architecture

The BlackBox SSD mode consists of several key components working together to simulate a complete SSD system.

**BlackBox SSD Architecture**

```mermaid
graph TD
    Host["Guest OS"] -->|"NVMe Commands"| FEMU["FEMU Controller"]
    FEMU -->|"I/O Requests"| BBSSD["BlackBox SSD Mode"]
    
    subgraph "BlackBox SSD Components"
        BBSSD --> FTL["Flash Translation Layer (ftl_thread)"]
        FTL --> MappingTable["Mapping Table (maptbl)"]
        FTL --> ReverseMap["Reverse Mapping (rmap)"]
        FTL --> GC["Garbage Collection"]
        FTL --> WritePointer["Write Pointer (wp)"]
        FTL --> LineManagement["Line Management (lm)"]
    end
    
    subgraph "NAND Flash Simulation"
        FTL --> Channels["Channels (ch)"]
        Channels --> LUNs["LUNs (lun)"]
        LUNs --> Planes["Planes (pl)"]
        Planes --> Blocks["Blocks (blk)"]
        Blocks --> Pages["Pages (pg)"]
        Pages --> Sectors["Sectors (sec)"]
    end
```

Sources: [hw/femu/bbssd/ftl.c](), [README.md:78-79]()

### Key Components

1. **FTL Thread**: A dedicated thread that processes I/O requests and performs FTL operations
2. **Mapping Table**: Maps Logical Page Numbers (LPNs) to Physical Page Addresses (PPAs)
3. **Reverse Mapping**: Maps PPAs back to LPNs for garbage collection purposes
4. **Write Pointer**: Manages the allocation of new pages for writes
5. **Line Management**: Organizes blocks for efficient garbage collection
6. **NAND Flash Simulation**: Models the physical structure and timing characteristics of NAND flash

## Data Structures

The BlackBox SSD mode uses several key data structures to manage the SSD simulation.

**FTL Data Structures**

```mermaid
classDiagram
    class FemuCtrl {
        +ssd *ssd
        +to_ftl
        +to_poller
    }
    
    class SSD {
        +ssdparams sp
        +struct ppa *maptbl
        +uint64_t *rmap
        +struct line_mgmt lm
        +struct write_pointer wp
        +struct ssd_channel *ch
    }
    
    class SSDParams {
        +int secsz
        +int secs_per_pg
        +int pgs_per_blk
        +int blks_per_pl
        +int pls_per_lun
        +int luns_per_ch
        +int nchs
        +int pg_rd_lat
        +int pg_wr_lat
        +int blk_er_lat
        +int gc_thres_lines
        +int gc_thres_lines_high
    }
    
    class PPA {
        +int ch
        +int lun
        +int pl
        +int blk
        +int pg
        +int sec
    }
    
    class WritePointer {
        +struct line *curline
        +int ch
        +int lun
        +int pl
        +int blk
        +int pg
    }
    
    class LineManagement {
        +struct line *lines
        +queue free_line_list
        +pqueue victim_line_pq
        +queue full_line_list
        +int free_line_cnt
        +int victim_line_cnt
        +int full_line_cnt
    }
    
    FemuCtrl "1" -- "1" SSD: contains
    SSD "1" -- "1" SSDParams: contains
    SSD "1" -- "*" PPA: maptbl
    SSD "1" -- "1" WritePointer: contains
    SSD "1" -- "1" LineManagement: contains
```

Sources: [hw/femu/bbssd/ftl.c:7-465]()

### Physical Address Structure

The Physical Page Address (PPA) structure maps the logical organization of the SSD to the physical organization:

```
struct ppa {
    union {
        struct {
            uint64_t sec    : 8;  // Sector within a page
            uint64_t pg     : 16; // Page within a block
            uint64_t blk    : 16; // Block within a plane
            uint64_t pl     : 8;  // Plane within a LUN
            uint64_t lun    : 8;  // LUN within a channel
            uint64_t ch     : 8;  // Channel within the SSD
        } g;  // Grouped fields
        
        uint64_t ppa;  // Raw PPA value
    };
};
```

This structure allows addressing any sector within the SSD by specifying its channel, LUN, plane, block, page, and sector coordinates.

Sources: [hw/femu/bbssd/ftl.c:211-223]()

## Configuration Parameters

The BlackBox SSD mode can be configured with various parameters to tailor the SSD characteristics:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| secsz | Sector size in bytes | 512 |
| secs_per_pg | Number of sectors per page | 8 |
| pgs_per_blk | Number of pages per block | 256 |
| blks_per_pl | Number of blocks per plane | 256 |
| pls_per_lun | Number of planes per LUN | 1 |
| luns_per_ch | Number of LUNs per channel | 8 |
| nchs | Number of channels | 8 |
| ssd_size | Total SSD size in MB | 12288 |
| pg_rd_lat | Page read latency (ns) | 40000 |
| pg_wr_lat | Page write latency (ns) | 200000 |
| blk_er_lat | Block erase latency (ns) | 2000000 |
| gc_thres_pcent | GC threshold percentage | 75 |
| gc_thres_pcent_high | High GC threshold percentage | 95 |

These parameters are defined in the run script and passed to FEMU when starting the BlackBox SSD mode.

Sources: [femu-scripts/run-blackbox.sh:10-29]()

## I/O Processing Pipeline

The BlackBox SSD mode processes read and write commands through a pipeline that simulates the behavior of a real SSD.

**I/O Processing Flow**

```mermaid
sequenceDiagram
    participant Guest as "Guest OS"
    participant NVMe as "FEMU NVMe Interface"
    participant FTL as "FTL Thread"
    participant MT as "Mapping Table"
    participant NAND as "NAND Flash Simulation"

    Guest->>NVMe: "Issue NVMe Command"
    NVMe->>FTL: "Enqueue Request to to_ftl Queue"
    
    alt "Read Operation"
        FTL->>MT: "ssd_read(): Look up LPN in maptbl"
        MT-->>FTL: "Return PPA"
        FTL->>NAND: "Simulate read latency"
        NAND-->>FTL: "Return completion with latency"
    else "Write Operation"
        FTL->>MT: "ssd_write(): Check if LPN mapped"
        alt "LPN already mapped"
            FTL->>NAND: "Mark old page invalid"
            FTL->>MT: "Set rmap entry to INVALID_LPN"
        end
        FTL->>FTL: "get_new_page(): Get new PPA"
        FTL->>MT: "Update maptbl (LPN->PPA)"
        FTL->>MT: "Update rmap (PPA->LPN)"
        FTL->>NAND: "mark_page_valid(): Update page status"
        FTL->>FTL: "ssd_advance_write_pointer()"
        FTL->>NAND: "Simulate write latency"
        NAND-->>FTL: "Return completion with latency"
    end
    
    FTL->>FTL: "Apply latency to request"
    FTL->>NVMe: "Enqueue completion to to_poller Queue"
    NVMe->>Guest: "Complete NVMe Command"
    
    opt "Garbage Collection (if needed)"
        FTL->>FTL: "should_gc(): Check free lines threshold"
        FTL->>FTL: "do_gc(): Perform garbage collection"
    end
```

Sources: [hw/femu/bbssd/ftl.c:770-917]()

### Read Operation

The read operation (`ssd_read()` function) involves:

1. Converting the logical block address (LBA) to logical page number (LPN)
2. Looking up the LPN in the mapping table to find the corresponding PPA
3. If the PPA is valid, simulating the NAND read latency
4. Returning the maximum latency of all pages read in the request

Sources: [hw/femu/bbssd/ftl.c:770-804]()

### Write Operation

The write operation (`ssd_write()` function) involves:

1. Converting the logical block address (LBA) to logical page number (LPN)
2. Checking if high-priority garbage collection is needed
3. For each LPN:
   - Checking if the LPN is already mapped to a PPA
   - If mapped, marking the old page as invalid and updating the reverse mapping
   - Allocating a new page using the write pointer
   - Updating the mapping table and reverse mapping
   - Marking the new page as valid
   - Advancing the write pointer
   - Simulating the NAND write latency

Sources: [hw/femu/bbssd/ftl.c:806-859]()

## Garbage Collection

The BlackBox SSD mode implements garbage collection to reclaim space occupied by invalid pages. Garbage collection is triggered when the number of free lines falls below a threshold.

**Garbage Collection Process**

```mermaid
flowchart TD
    A["should_gc(): Check free line count"] -->|"< threshold"| B["do_gc(): GC needed"]
    A -->|">= threshold"| Z["No GC needed"]
    B --> C["select_victim_line(): Pick line with fewest valid pages"]
    C --> D["For each block in victim line"]
    D --> E["For each page in block"]
    E -->|"Page is valid"| F["gc_read_page(): Read page"]
    E -->|"Page is invalid"| H["Skip page"]
    E -->|"All pages processed"| I["mark_block_free(): Reset block status"]
    F --> G["gc_write_page(): Write to new location"]
    G --> H
    H --> E
    I --> J["NAND Erase: Simulate erase latency"]
    J --> D
    D -->|"All blocks processed"| K["mark_line_free(): Update line status"]
    K --> L["Add line to free line list"]
    L --> Z
```

Sources: [hw/femu/bbssd/ftl.c:617-768]()

### Garbage Collection Algorithm

1. **Threshold Check**: GC is triggered when free lines fall below the threshold
2. **Victim Selection**: A line with the fewest valid pages is selected as victim
3. **Valid Data Copying**: Valid pages from the victim line are read and written to new locations
4. **Mapping Update**: The mapping table is updated to reflect the new locations
5. **Block Erasure**: Blocks in the victim line are erased
6. **Line Reclamation**: The line is marked as free and added to the free line list

There are two GC thresholds:
- Regular GC threshold: Triggered during normal operation
- High priority threshold: Triggered during writes when free space is critically low

Sources: [hw/femu/bbssd/ftl.c:7-10](), [hw/femu/bbssd/ftl.c:668-768]()

## Line Management

The BlackBox SSD mode organizes flash blocks into "lines" for garbage collection. A line typically consists of one block from each LUN across all channels. This organization enables efficient garbage collection.

```mermaid
graph TD
    LM["Line Management (lm)"] --> FLL["Free Line List"]
    LM --> VLP["Victim Line Priority Queue"]
    LM --> FULL["Full Line List"]
    
    subgraph "Line States"
        FLL -->|"Line becomes current"| CUR["Current Write Line"]
        CUR -->|"Line filled"| VLP
        CUR -->|"All pages valid"| FULL
        VLP -->|"After garbage collection"| FLL
    end
```

Lines move between different states:
- **Free Lines**: Available for new writes
- **Current Line**: Currently being written to
- **Victim Lines**: Partially invalid, candidates for garbage collection
- **Full Lines**: All pages are valid, not candidates for garbage collection

Sources: [hw/femu/bbssd/ftl.c:84-115](), [hw/femu/bbssd/ftl.c:157-209]()

## Usage

To run FEMU in BlackBox SSD mode, use the following script:

```bash
./run-blackbox.sh
```

This script configures FEMU with the BlackBox SSD parameters and launches the virtual machine. Inside the VM, the emulated SSD appears as an NVMe device at `/dev/nvme0n1`.

Sources: [femu-scripts/run-blackbox.sh](), [README.md:251-252]()

## Limitations

Current limitations of the BlackBox SSD mode include:

1. Multi-plane operations are not supported (pls_per_lun is fixed at 1)
2. Channel transfer latency is not modeled (ch_xfer_lat is set to 0)
3. SSD parameters require recompilation to change
4. Wear leveling is simplified

Sources: [femu-scripts/run-blackbox.sh:15](), [femu-scripts/run-blackbox.sh:24]()

## Implementation Details

The BlackBox SSD mode is implemented primarily in the following files:

- `hw/femu/bbssd/ftl.c`: Core implementation of the FTL and NAND simulation
- `femu-scripts/run-blackbox.sh`: Configuration script for BlackBox SSD mode

The core of the BlackBox SSD operation happens in the `ftl_thread` function, which continuously:
1. Dequeues requests from the input queue
2. Processes read and write operations
3. Simulates appropriate SSD latencies
4. Enqueues completions to the output queue
5. Performs garbage collection when needed

Sources: [hw/femu/bbssd/ftl.c:861-920]()

---

# Page: WhiteBox SSD Mode (OCSSD)

# WhiteBox SSD Mode (OCSSD)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [femu-scripts/run-blackbox.sh](femu-scripts/run-blackbox.sh)
- [femu-scripts/run-nossd.sh](femu-scripts/run-nossd.sh)
- [femu-scripts/run-whitebox.sh](femu-scripts/run-whitebox.sh)
- [hw/femu/dma.c](hw/femu/dma.c)
- [hw/femu/nvme-io.c](hw/femu/nvme-io.c)
- [hw/femu/nvme-util.c](hw/femu/nvme-util.c)
- [hw/femu/ocssd/oc12.c](hw/femu/ocssd/oc12.c)
- [hw/femu/ocssd/oc20.c](hw/femu/ocssd/oc20.c)

</details>



## Purpose and Scope

This document explains the WhiteBox SSD mode (also known as OpenChannel SSD or OCSSD) in FEMU. Unlike the [BlackBox SSD Mode](#4.1) where the Flash Translation Layer (FTL) is managed by the device, WhiteBox mode exposes the internal geometry of the flash storage to allow host-managed FTL implementations. This mode is essential for research in Software-Defined Flash (SDF) and applications that need direct control over NAND flash resources.

FEMU supports both OpenChannel SSD specification versions 1.2 and 2.0, enabling researchers to experiment with different OCSSD implementations and compare their performance characteristics.

For other SSD emulation approaches in FEMU, see [ZNS SSD Mode](#4.3) or [NoSSD Mode](#4.4).

## OpenChannel SSD Overview

OpenChannel SSDs expose the internal parallelism and operational characteristics of NAND flash to the host system, allowing applications to directly manage data placement, wear leveling, and garbage collection. This level of control enables workload-specific optimizations that aren't possible with traditional block devices.

### OCSSD Specification Differences

| Feature | OCSSD 1.2 | OCSSD 2.0 |
|---------|-----------|-----------|
| Address Components | Channel, LUN, Block, Page, Plane, Sector | Group, PUnit, Chunk, Sector |
| Addressing Model | Physical Page Address (PPA) | Logical Block Address (LBA) |
| Command Interface | Custom NVMe commands | Vector I/O commands |
| Architecture | PPA-based addressing | Chunk-based addressing |
| Wear-leveling | Host managed | Host managed |
| Data Placement | Host managed | Host managed |

## Architecture

### WhiteBox SSD Mode Architecture

```mermaid
graph TD
    subgraph "Host System"
        HostOS["Guest OS"]
        HostFTL["Host-side FTL<br/>(LightNVM/SPDK)"]
    end

    subgraph "FEMU"
        FemuCtrl["FemuCtrl<br/>(NVMe Controller)"]
        
        subgraph "WhiteBox SSD Implementation"
            OC12["OCSSD 1.2 (oc12.c)"]
            OC20["OCSSD 2.0 (oc20.c)"]
            
            OC12 --> Address12["PPA Address Translation"]
            OC12 --> Commands12["Command Processing<br/>(read/write/erase)"]
            OC12 --> Timing12["Timing Model"]
            
            OC20 --> Address20["LBA Address Translation"]
            OC20 --> Commands20["Vector I/O Commands"]
            OC20 --> Timing20["Timing Model"]
        end
        
        NANDFlash["NAND Flash Emulation"]
    end
    
    HostOS -->|"NVMe Commands"| FemuCtrl
    HostFTL -->|"Data Placement"| HostOS
    FemuCtrl -->|"Mode 0<br/>femu_mode=0"| OC12
    FemuCtrl -->|"Mode 0<br/>lver=2"| OC20
    
    Address12 --> NANDFlash
    Commands12 --> NANDFlash
    Timing12 --> NANDFlash
    
    Address20 --> NANDFlash
    Commands20 --> NANDFlash
    Timing20 --> NANDFlash
```

Sources: [hw/femu/ocssd/oc12.c](), [hw/femu/ocssd/oc20.c](), [README.md:74-76]()

### OCSSD Address Formats

```mermaid
graph LR
    subgraph "OCSSD 1.2 Physical Page Address (PPA)"
        PPA["PPA"] --> CH["Channel"]
        PPA --> LUN["LUN"]
        PPA --> BLK["Block"]
        PPA --> PG["Page"]
        PPA --> PLN["Plane"]
        PPA --> SEC["Sector"]
    end
    
    subgraph "OCSSD 2.0 Logical Block Address (LBA)"
        LBA["LBA"] --> GRP["Group"]
        LBA --> PU["PUnit"]
        LBA --> CHK["Chunk"]
        LBA --> SECTR["Sector"]
    end
```

Sources: [hw/femu/ocssd/oc12.c:26-54](), [hw/femu/ocssd/oc20.c:27-60]()

## Configuration Parameters

WhiteBox SSD mode can be configured using the `run-whitebox.sh` script with the following parameters:

### General Configuration

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `OCVER` | OCSSD Specification Version (1 or 2) | 2 |
| `ssd_size` | Emulated SSD size (MB) | 4096 |
| `num_channels` | Number of flash channels | 2 |
| `num_chips_per_channel` | NAND chips per channel | 4 |

### NAND Flash Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `num_planes_per_chip` | Planes per NAND chip | 2 |
| `num_pages_per_block` | Pages per NAND block | 512 |
| `num_sectors_per_page` | Sectors per NAND page | 4 |
| `hw_sector_size` | Sector size (bytes) | 4096 |
| `oob_size` | Out-of-band metadata size (bytes) | 16 |

Sources: [femu-scripts/run-whitebox.sh:16-22](), [femu-scripts/run-whitebox.sh:53-57]()

## Command Processing Flow

```mermaid
sequenceDiagram
    participant GuestOS as Guest OS
    participant NVMeCtrl as NVMe Controller (FemuCtrl)
    participant OCMode as OCSSD Mode Handler
    participant NAND as NAND Flash Emulation

    GuestOS->>NVMeCtrl: Submit NVMe Command
    NVMeCtrl->>OCMode: Process Command (nvme_io_cmd)
    
    alt OCSSD 1.2
        OCMode->>OCMode: Decode PPA
        OCMode->>NAND: oc12_read/oc12_write/oc12_erase
    else OCSSD 2.0
        OCMode->>OCMode: Decode LBA
        OCMode->>NAND: oc20_rw/oc20_erase
    end
    
    NAND->>OCMode: Apply Latency Model (oc12/20_advance_status)
    OCMode->>NVMeCtrl: Return Result
    NVMeCtrl->>GuestOS: Send Completion
```

Sources: [hw/femu/nvme-io.c:419-466](), [hw/femu/ocssd/oc12.c:424-497](), [hw/femu/ocssd/oc20.c:704-776]()

## Implementation Details

### OCSSD 1.2 Implementation

The OCSSD 1.2 implementation in FEMU (`oc12.c`) provides:

1. **Address Format and Translation**:
   - Physical Page Address (PPA) structure with Channel, LUN, Block, Page, Plane, and Sector components
   - Address extraction macros (PPA_CH, PPA_LUN, etc.)
   - Address translation functions (`ppa2secidx`)

2. **Command Processing**:
   - Read command (`oc12_read`) - Processes read requests with PPA addressing
   - Write command (`oc12_write`) - Handles write operations with PPA addressing
   - Erase command (`oc12_erase_async`) - Handles block erase operations
   - Admin commands (`oc12_identity`, `oc12_get_l2p_tbl`, `oc12_bbt_get`, `oc12_bbt_set`)

3. **Metadata Management**:
   - Sector state tracking (`oc12_meta_state_get`, `oc12_meta_state_set_written`)
   - Block erase state management (`oc12_meta_blk_set_erased`)
   - Out-of-band data handling (`oc12_read_oob_meta`, `oc12_write_oob_meta`)

4. **Timing Emulation**:
   - Latency modeling (`oc12_advance_status`)
   - Channel and chip timing calculations

Sources: [hw/femu/ocssd/oc12.c]()

### OCSSD 2.0 Implementation

The OCSSD 2.0 implementation (`oc20.c`) provides:

1. **Address Format and Translation**:
   - Logical Block Address (LBA) format with Group, PUnit, Chunk, and Sector components
   - Address extraction macros (OC20_LBA_GET_GROUP, etc.)
   - Chunk and sector indexing functions (`oc20_lba_to_chunk_index`, `oc20_lba_to_sector_index`)

2. **Command Processing**:
   - Vector I/O (`oc20_rw`) - Handles both reads and writes with vector commands
   - Erase command (`oc20_erase`) - Handles chunk reset operations
   - Admin commands (`oc20_identify`, `oc20_chunk_info`)

3. **Chunk State Management**:
   - Chunk state tracking (`oc20_chunk_get_state`) 
   - Write pointer management (`oc20_advance_wp`)
   - Chunk reset handling (`oc20_chunk_set_free`)
   - State transitions (FREE → OPEN → CLOSED)

4. **Timing Emulation**:
   - Latency modeling (`oc20_advance_status`)
   - Channel and chip timing calculations

Sources: [hw/femu/ocssd/oc20.c]()

## Usage

### Running FEMU in WhiteBox SSD Mode

To launch FEMU in WhiteBox SSD mode:

1. Ensure you have a working VM image set up
2. Adjust configurations in `run-whitebox.sh` if needed
3. Execute the script:

```bash
./run-whitebox.sh
```

This runs FEMU with the WhiteBox SSD mode enabled. The script sets the `femu_mode=0` parameter to specify WhiteBox mode and uses the `OCVER` variable to determine which OCSSD specification to emulate.

Sources: [femu-scripts/run-whitebox.sh:73](), [README.md:254-267]()

### Working with WhiteBox SSD in the Guest OS

Inside the VM, you can use the following tools to interact with the OCSSD device:

1. **LightNVM** - For OCSSD 1.2 devices
   - Provides a host-side FTL implementation
   - Manages sector mapping and bad blocks

2. **SPDK** - For OCSSD 2.0 devices
   - Provides high-performance, user-space access to NVMe devices
   - Supports OCSSD 2.0 with FTL implementation

Sources: [README.md:270-272]()

### Example WhiteBox SSD Configuration

Here's an example configuration that creates an OCSSD 2.0 device with 2 channels, 4 chips per channel, and 4GB capacity:

```bash
# OCSSD Spec version (1 for Spec 1.2, and 2 for Spec 2.0)
OCVER=2

# Configurable SSD controller layout parameters
ssd_size=4096             # Emulated SSD size in MegaBytes (MB)
num_channels=2            # Number of channels
num_chips_per_channel=4   # Number of NAND flash chips/dies per channel
```

Sources: [femu-scripts/run-whitebox.sh:16-22]()

## Host Compatibility

The WhiteBox SSD mode in FEMU is compatible with the following guest kernel versions:

| OCSSD Version | Linux 4.16 | Linux 4.20 | Linux 5.4 | Linux 5.10 | Linux 6.1+ |
|---------------|------------|------------|-----------|------------|------------|
| OCSSD 1.2     | ✓          | ✓          | ✓         | ✓          | ✗          |
| OCSSD 2.0     | ✗          | ✓          | ✓         | ✓          | ✗          |

Sources: [README.md:136-145]()

---

# Page: ZNS SSD Mode

# ZNS SSD Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [femu-scripts/pkgdep.sh](femu-scripts/pkgdep.sh)
- [femu-scripts/run-zns.sh](femu-scripts/run-zns.sh)
- [hw/femu/meson.build](hw/femu/meson.build)
- [hw/femu/zns/zftl.c](hw/femu/zns/zftl.c)
- [hw/femu/zns/zftl.h](hw/femu/zns/zftl.h)
- [hw/femu/zns/zns.c](hw/femu/zns/zns.c)
- [hw/femu/zns/zns.h](hw/femu/zns/zns.h)

</details>



This page documents the Zoned Namespace (ZNS) SSD mode in FEMU, which provides emulation of NVMe Zoned Namespace SSDs according to the NVMe ZNS specification. Unlike conventional SSDs, ZNS SSDs expose the internal zone abstraction to the host, requiring sequential writes within zones. This design aligns better with the underlying flash memory characteristics, potentially improving performance, endurance, and predictability.

For information about other SSD modes in FEMU, see [FEMU Operating Modes](#4) or the specific pages for [BlackBox SSD Mode](#4.1), [WhiteBox SSD Mode](#4.2), or [NoSSD Mode](#4.4).

## Architecture Overview

ZNS SSDs divide storage into fixed-size zones, each with a write pointer that advances as data is written sequentially. The host must adhere to these sequential write constraints while having direct control over data placement. FEMU's ZNS implementation accurately models this behavior.

```mermaid
graph TD
    subgraph "Host System"
        App["Applications"]
        FS["Filesystem (e.g., F2FS, ZBD)"]
        ZBD["ZBD/ZNS-aware software"]
        App --> FS
        App --> ZBD
        FS --> Driver["NVMe Driver"]
        ZBD --> Driver
    end

    subgraph "FEMU ZNS Implementation"
        Driver --> NVMeIF["NVMe Interface"]
        NVMeIF --> ZNSCtrl["ZNS Controller<br/>(FemuCtrl)"]
        ZNSCtrl --> ZoneMgmt["Zone Management<br/>(zns_open_zone, zns_close_zone, etc.)"]
        ZNSCtrl --> RWOps["Read/Write Operations<br/>(zns_nvme_rw)"]
        ZoneMgmt --> ZoneStates["Zone States & Tracking<br/>(NvmeZone structures)"]
        RWOps --> ZoneCheck["Zone State Checks<br/>(zns_check_zone_write, zns_check_zone_read)"]
        ZoneCheck --> FTL["ZNS Flash Translation Layer<br/>(zftl.c)"]
        FTL --> NANDSim["NAND Flash Simulation<br/>(Timing emulation)"]
    end
```

Sources: [hw/femu/zns/zns.c](https://github.com/MoatLab/FEMU/blob/main/hw/femu/zns/zns.c), [hw/femu/zns/zns.h](https://github.com/MoatLab/FEMU/blob/main/hw/femu/zns/zns.h), [hw/femu/zns/zftl.c](https://github.com/MoatLab/FEMU/blob/main/hw/femu/zns/zftl.c)

## Zone States and Transitions

Each zone in a ZNS SSD can be in one of several states that dictate the allowed operations. The FEMU implementation accurately models these states and the transitions between them.

```mermaid
stateDiagram-v2
    EMPTY: Empty
    IMP_OPEN: Implicitly Open
    EXP_OPEN: Explicitly Open
    CLOSED: Closed
    FULL: Full
    RO: Read Only
    OFFLINE: Offline

    EMPTY --> IMP_OPEN: Write
    EMPTY --> EXP_OPEN: Open Command
    EMPTY --> FULL: Finish Command
    EMPTY --> CLOSED: Set ZD Ext

    IMP_OPEN --> CLOSED: Close Command
    IMP_OPEN --> FULL: Write to Capacity
    
    EXP_OPEN --> CLOSED: Close Command
    EXP_OPEN --> FULL: Write to Capacity
    
    CLOSED --> EXP_OPEN: Open Command
    CLOSED --> FULL: Finish Command
    
    RO --> OFFLINE: Offline Command
```

A zone's state determines what operations are permitted:
- **Empty**: Initial state where write pointer is at the beginning
- **Implicitly Open**: Zone opened automatically by writing to it
- **Explicitly Open**: Zone opened by explicit command
- **Closed**: Temporarily not writable but can be reopened
- **Full**: Zone completely written, no more writes allowed
- **Read Only**: Only read operations permitted
- **Offline**: Zone inaccessible

FEMU enforces limits on the number of active and open zones as specified in the NVMe ZNS standard.

Sources: [hw/femu/zns/zns.c:226-266](https://github.com/MoatLab/FEMU/blob/main/hw/femu/zns/zns.c), [hw/femu/zns/zns.h:220-229](https://github.com/MoatLab/FEMU/blob/main/hw/femu/zns/zns.h)

## Zone Management Commands

FEMU implements the full set of ZNS-specific NVMe commands for zone management.

| Command | Description | Implementation |
|---------|-------------|----------------|
| Zone Management Send | Manipulates zone states (open, close, reset, finish) | `zns_zone_mgmt_send` |
| Zone Management Receive | Reports zone information to the host | `zns_zone_mgmt_recv` |
| Zone Append | Writes data at the current write pointer position | Special case of write command |
| Read/Write | Standard operations with zone-specific checks | `zns_nvme_rw` |

The command processing flow in FEMU's ZNS implementation:

```mermaid
sequenceDiagram
    participant Host as "Host System"
    participant NVMe as "NVMe Controller"
    participant ZNS as "ZNS Module"
    participant FTL as "Flash Translation Layer"
    participant NAND as "NAND Simulation"
    
    Host->>NVMe: Submit Command
    
    alt Zone Management Send
        NVMe->>ZNS: zns_zone_mgmt_send()
        
        alt Open Zone
            ZNS->>ZNS: zns_open_zone()
            ZNS->>ZNS: zns_aor_check()
            ZNS->>ZNS: zns_assign_zone_state(EXPLICITLY_OPEN)
        else Close Zone
            ZNS->>ZNS: zns_close_zone()
            ZNS->>ZNS: zns_assign_zone_state(CLOSED)
        else Reset Zone
            ZNS->>ZNS: zns_reset_zone()
            ZNS->>ZNS: zns_aio_zone_reset_cb()
        else Finish Zone
            ZNS->>ZNS: zns_finish_zone()
            ZNS->>ZNS: zns_assign_zone_state(FULL)
        end
        
    else Zone Management Receive
        NVMe->>ZNS: zns_zone_mgmt_recv()
        ZNS->>ZNS: Collect zone information
        ZNS->>Host: Return zone report
        
    else Write Operation
        NVMe->>ZNS: zns_nvme_rw(write=true)
        ZNS->>ZNS: zns_check_zone_write()
        ZNS->>ZNS: zns_auto_open_zone()
        ZNS->>ZNS: zns_advance_zone_wp()
        ZNS->>FTL: zns_write()
        FTL->>NAND: Simulate write timing
        FTL-->>ZNS: Return status
        ZNS->>ZNS: zns_finalize_zoned_write()
        
    else Read Operation
        NVMe->>ZNS: zns_nvme_rw(write=false)
        ZNS->>ZNS: zns_check_zone_read()
        ZNS->>FTL: zns_read()
        FTL->>NAND: Simulate read timing
        FTL-->>ZNS: Return data and status
    end
    
    ZNS-->>NVMe: Complete command
    NVMe-->>Host: Send completion
```

Sources: [hw/femu/zns/zns.c:834-917](https://github.com/MoatLab/FEMU/blob/main/hw/femu/zns/zns.c), [hw/femu/zns/zns.c:919-1013](https://github.com/MoatLab/FEMU/blob/main/hw/femu/zns/zns.c), [hw/femu/zns/zns.c:1041-1147](https://github.com/MoatLab/FEMU/blob/main/hw/femu/zns/zns.c)

## Flash Translation Layer

The ZNS Flash Translation Layer (ZFTL) in FEMU manages the translation between logical block addresses and physical flash locations while respecting zone boundaries and sequential write constraints.

```mermaid
graph TB
    subgraph "ZNS Flash Translation Layer"
        LPN["Logical Page Number (LPN)"]
        MAP["Mapping Table<br/>(zns->maptbl)"]
        WC["Write Cache<br/>(zns->cache.write_cache)"]
        PPA["Physical Page Address<br/>(struct ppa)"]
        
        LPN --> MAP
        MAP --> PPA
        LPN --> WC
        WC --> Flush["Cache Flush<br/>(zns_wc_flush)"]
        Flush --> PPA
        
        PPA --> CH["Channel"]
        PPA --> FC["Flash Chip"]
        PPA --> PL["Plane"]
        PPA --> BLK["Block"]
        PPA --> PG["Page"]
        PPA --> SPG["Subpage"]
        
        CH --> Timing["Timing Simulation<br/>(zns_advance_status)"]
        FC --> Timing
        PL --> Timing
    end
```

Key features of the ZFTL:

1. **Mapping Table**: Translates logical page numbers to physical addresses
   ```
   struct ppa get_maptbl_ent(struct zns_ssd *zns, uint64_t lpn)
   ```

2. **Write Caching**: Buffers writes before committing to flash
   ```
   static uint64_t zns_write(struct zns_ssd *zns, NvmeRequest *req)
   ```

3. **Sequential Write Enforcement**: Ensures writes follow zone requirements
   ```
   static uint16_t zns_check_zone_write(FemuCtrl *n, NvmeNamespace *ns,
                                        NvmeZone *zone, uint64_t slba,
                                        uint32_t nlb, bool append)
   ```

4. **Realistic Timing Simulation**: Models the latency of flash operations
   ```
   static uint64_t zns_advance_status(struct zns_ssd *zns, struct ppa *ppa, struct nand_cmd *ncmd)
   ```

Sources: [hw/femu/zns/zftl.c:7-16](https://github.com/MoatLab/FEMU/blob/main/hw/femu/zns/zftl.c), [hw/femu/zns/zftl.c:170-200](https://github.com/MoatLab/FEMU/blob/main/hw/femu/zns/zftl.c), [hw/femu/zns/zftl.c:260-310](https://github.com/MoatLab/FEMU/blob/main/hw/femu/zns/zftl.c), [hw/femu/zns/zns.c:314-342](https://github.com/MoatLab/FEMU/blob/main/hw/femu/zns/zns.c)

## Physical Architecture and Configuration

FEMU's ZNS implementation models a realistic flash memory organization with configurable parameters:

```mermaid
graph TD
    SSD["ZNS SSD<br/>(struct zns_ssd)"]
    CH["Channels<br/>(NUM_CHANNELS=8)"]
    LUN["Chips per Channel<br/>(NUM_CHIPS_PER_CHANNEL=4)"]
    PL["Planes per Chip<br/>(NUM_PLANES_PER_CHIP=2)"]
    BLK["Blocks per Chip<br/>(NUM_BLOCKS_PER_CHIP=32)"]
    PG["Pages per Block<br/>(Configurable)"]
    
    SSD --> CH
    CH --> LUN
    LUN --> PL
    PL --> BLK
    BLK --> PG
    
    subgraph "Timing Parameters"
        SLCR["SLC Read: 4μs"]
        SLCW["SLC Program: 75μs"]
        TLCR["TLC Read: 32μs"]
        TLCW["TLC Program: 937.5μs"]
        QLCR["QLC Read: 85μs"]
        QLCW["QLC Program: 12.2ms"]
    end
```

These parameters can be configured in the run script:

| Parameter | Description | Default |
|-----------|-------------|---------|
| SSD_SIZE_MB | Total size of the ZNS SSD | 4096 MB |
| NUM_CHANNELS | Number of flash channels | 8 |
| NUM_CHIPS_PER_CHANNEL | Chips per channel | 4 |
| NUM_PLANES_PER_CHIP | Planes per chip | 2 |
| NUM_BLOCKS_PER_CHIP | Blocks per chip | 32 |
| FLASH_TYPE | Flash cell type (1=SLC, 3=TLC, 4=QLC) | 4 (QLC) |

Sources: [femu-scripts/run-zns.sh:21-38](https://github.com/MoatLab/FEMU/blob/main/femu-scripts/run-zns.sh), [hw/femu/zns/zns.h:33-39](https://github.com/MoatLab/FEMU/blob/main/hw/femu/zns/zns.h), [hw/femu/zns/zns.h:136-164](https://github.com/MoatLab/FEMU/blob/main/hw/femu/zns/zns.h)

## Running ZNS Mode

To run FEMU in ZNS mode, use the provided script:

```bash
./run-zns.sh
```

The script sets up the FEMU virtual machine with a ZNS SSD device exposed to the guest OS. Inside the guest, the NVMe ZNS device will appear as a zoned block device (e.g., `/dev/nvme0n1`).

Example of checking zone information inside the guest:

```bash
# List the ZNS device
lsblk -t

# Report zone information
blkzone report /dev/nvme0n1

# Reset a specific zone
blkzone reset -o <offset> /dev/nvme0n1

# Write to a zone
dd if=/dev/zero of=/dev/nvme0n1 bs=4k count=1 seek=<zone_start_lba>
```

Note that the guest OS kernel needs to support NVMe ZNS for proper operation (Linux kernel 5.10 or newer is recommended).

Sources: [femu-scripts/run-zns.sh:1-54](https://github.com/MoatLab/FEMU/blob/main/femu-scripts/run-zns.sh), [README.md:286-290](https://github.com/MoatLab/FEMU/blob/main/README.md)

## Zone Constraints and Resource Limits

FEMU's ZNS implementation enforces several constraints that align with the NVMe ZNS specification:

1. **Sequential Write Requirement**: Writes must occur at the current write pointer position
   ```
   if (unlikely(slba != zone->w_ptr)) {
       status = NVME_ZONE_INVALID_WRITE;
   }
   ```

2. **Active and Open Zone Limits**: Configurable limits on the number of zones that can be active or open simultaneously
   ```
   if (n->max_active_zones != 0 &&
       n->nr_active_zones + act > n->max_active_zones) {
       return NVME_ZONE_TOO_MANY_ACTIVE | NVME_DNR;
   }
   ```

3. **Zone Boundary Checks**: Prevents operations from crossing zone boundaries
   ```
   if (unlikely((slba + nlb) > zns_zone_wr_boundary(zone))) {
       status = NVME_ZONE_BOUNDARY_ERROR;
   }
   ```

4. **Automatic Zone State Transitions**: Implements automatic transitions between zone states
   ```
   static void zns_auto_transition_zone(NvmeNamespace *ns)
   ```

Sources: [hw/femu/zns/zns.c:336-337](https://github.com/MoatLab/FEMU/blob/main/hw/femu/zns/zns.c), [hw/femu/zns/zns.c:275-277](https://github.com/MoatLab/FEMU/blob/main/hw/femu/zns/zns.c), [hw/femu/zns/zns.c:320-321](https://github.com/MoatLab/FEMU/blob/main/hw/femu/zns/zns.c), [hw/femu/zns/zns.c:399-414](https://github.com/MoatLab/FEMU/blob/main/hw/femu/zns/zns.c)

## Performance Characteristics

FEMU's ZNS implementation models realistic performance characteristics of different flash memory types:

| Flash Type | Read Latency | Program Latency | Description |
|------------|--------------|-----------------|-------------|
| SLC (1 bit/cell) | 4 μs | 75 μs | Fastest, highest endurance |
| TLC (3 bits/cell) | 32 μs | 937.5 μs | Balance of capacity/speed |
| QLC (4 bits/cell) | 85 μs | 12.2 ms | Highest capacity, slowest |

These timing parameters are based on real flash memory specifications and provide realistic performance emulation for evaluating ZNS systems.

Sources: [hw/femu/zns/zns.h:33-39](https://github.com/MoatLab/FEMU/blob/main/hw/femu/zns/zns.h), [hw/femu/zns/zftl.c:71-117](https://github.com/MoatLab/FEMU/blob/main/hw/femu/zns/zftl.c)

---

# Page: NoSSD Mode

# NoSSD Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [femu-scripts/run-blackbox.sh](femu-scripts/run-blackbox.sh)
- [femu-scripts/run-nossd.sh](femu-scripts/run-nossd.sh)
- [femu-scripts/run-whitebox.sh](femu-scripts/run-whitebox.sh)

</details>



## Purpose and Overview

NoSSD mode in FEMU provides a fast NVMe emulation environment without complex SSD-specific logic. This mode is designed to emulate Storage Class Memory (SCM) devices like Intel Optane SSDs or Samsung Z-NAND SSDs, achieving sub-10 microsecond latency. Unlike other FEMU modes (see [BlackBox SSD Mode](#4.1), [WhiteBox SSD Mode](#4.2), and [ZNS SSD Mode](#4.3)), NoSSD bypasses all Flash Translation Layer (FTL) logic and NAND simulation to provide the fastest possible I/O operations.

Sources: [README.md:84-86]()

## Architecture and Design

NoSSD mode simplifies the FEMU architecture by eliminating the SSD-specific components while retaining the core NVMe protocol support. This allows the device to process I/O commands with minimal overhead.

### NoSSD in FEMU Architecture

```mermaid
graph TD
    subgraph "Host System"
        QEMU["QEMU VM"]
    end
    
    subgraph "FEMU NVMe Controller"
        NVMeCtrl["NVMe Controller Logic"]
        CmdProc["Command Processor"]
        NoSSD["NoSSD Mode<br/>(Mode 2)"]
    end
    
    QEMU -->|"PCIe/NVMe"| NVMeCtrl
    NVMeCtrl --> CmdProc
    CmdProc --> NoSSD
    
    subgraph "Guest OS"
        NVMeDrv["NVMe Driver"]
        BlockLayer["Block Layer"]
        FS["File Systems"]
        Apps["Applications"]
    end
    
    Apps --> FS
    FS --> BlockLayer
    BlockLayer --> NVMeDrv
    NVMeDrv -->|"NVMe Commands"| NVMeCtrl
```

Sources: [README.md:69-74](), [README.md:80-86]()

### Command Processing in NoSSD Mode

```mermaid
sequenceDiagram
    participant Guest as Guest OS
    participant SQ as Submission Queue
    participant FEMU as FEMU Controller
    participant CQ as Completion Queue
    
    Guest->>SQ: Submit NVMe Command
    Guest->>FEMU: Ring Doorbell
    FEMU->>SQ: Process SQ Entry
    SQ->>FEMU: Fetch Command
    
    Note over FEMU: No SSD-specific logic<br/>No FTL processing<br/>No NAND simulation
    
    FEMU->>CQ: Post Completion
    FEMU->>Guest: Trigger Interrupt
    Guest->>CQ: Process Completion
```

Sources: [README.md:280-284]()

## Configuration and Setup

### Required Components

To run FEMU in NoSSD mode, you need:

1. A physical machine (not a VM) with at least 8 cores and 12GB DRAM
2. A VM image (typically Ubuntu Server) configured for FEMU

### Running NoSSD Mode

FEMU provides a dedicated script to run the system in NoSSD mode:

```bash
./run-nossd.sh
```

This script configures FEMU with the following default settings:

| Parameter | Value | Description |
|-----------|-------|-------------|
| VM Name | FEMU-NoSSD-VM | Identifier for the VM |
| vCPU | 4 | Number of virtual CPUs |
| Memory | 4GB | VM memory allocation |
| Device Size | 4096MB | Size of emulated NVMe device |
| Port Forwarding | 8080→22 | SSH access to VM |

Sources: [femu-scripts/run-nossd.sh:20-33]()

### NoSSD Mode Configuration Options

The NoSSD mode is enabled through the device parameter in QEMU:

```
-device femu,devsz_mb=4096,id=nvme0
```

Key parameters:
- `devsz_mb`: Emulated device size in megabytes
- `id`: Device identifier in QEMU

Unlike other FEMU modes, NoSSD doesn't require additional parameters for FTL configuration, flash layout, or timing settings.

Sources: [femu-scripts/run-nossd.sh:29]()

## Performance Characteristics

NoSSD mode is optimized for:

- Minimal latency (sub-10 microseconds)
- High throughput
- Direct mapping of I/O operations without translation overhead

This makes it ideal for emulating Storage Class Memory (SCM) devices like Intel Optane or Samsung Z-NAND SSDs, which offer performance characteristics between traditional NAND flash and DRAM.

Sources: [README.md:84-86]()

## Comparison with Other FEMU Modes

| Feature | NoSSD Mode | BlackBox Mode | WhiteBox Mode | ZNS Mode |
|---------|------------|---------------|---------------|----------|
| Primary Purpose | SCM/Optane emulation | Traditional SSD emulation | Open-Channel SSD emulation | Zoned Namespace SSD emulation |
| FTL Logic | None | Device-managed | Host-managed | Zone-based |
| NAND Simulation | No | Yes | Yes | Yes |
| Latency | Sub-10μs | ~100μs-ms | ~100μs-ms | ~100μs-ms |
| Configuration Complexity | Low | Medium | High | Medium |
| Emulated Device Type | SCM/Optane | NAND Flash SSD | Open-Channel SSD | Zoned Namespace SSD |

Sources: [README.md:69-86]()

## Implementation Details

The NoSSD mode is implemented in FEMU by setting `femu_mode=2` when initializing the device. This mode bypasses all the SSD-specific logic, including:

1. Flash Translation Layer (FTL) management
2. NAND flash simulation
3. Wear-leveling algorithms
4. Garbage collection
5. Page/block management

Instead, it provides a direct path for I/O commands through the NVMe protocol layer, achieving the lowest possible latency.

Sources: [README.md:280-284]()

## Use Cases

NoSSD mode is particularly useful for:

1. **Performance Benchmarking**: Testing applications with near-instantaneous storage I/O
2. **SCM Device Emulation**: Simulating Optane or Z-NAND behavior
3. **Application Testing**: Evaluating how applications perform with ultra-low latency storage
4. **Storage Stack Analysis**: Investigating OS storage stack overheads with minimal device-side latency

Sources: [README.md:84-86](), [README.md:280-284]()

## Limitations

While NoSSD mode provides high-performance NVMe emulation, it has some limitations:

1. Does not accurately model the behavior of NAND-based SSDs
2. Cannot be used for FTL algorithm research or development
3. Does not support SSD-specific features like garbage collection or wear leveling
4. May not accurately represent the power characteristics of real storage devices

These limitations are by design, as the mode is specifically intended for high-performance scenarios where SSD-specific behavior is not required.

Sources: [README.md:280-284]()

---

# Page: Command Processing Pipeline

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

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [femu-scripts/femu-copy-scripts.sh](femu-scripts/femu-copy-scripts.sh)
- [femu-scripts/ftk/qmp-vcpu-pin](femu-scripts/ftk/qmp-vcpu-pin)
- [femu-scripts/ftk/qmp.py](femu-scripts/ftk/qmp.py)
- [femu-scripts/pin.sh](femu-scripts/pin.sh)

</details>



This page documents techniques and configurations for optimizing the performance of FEMU. The goal is to achieve the highest possible I/O throughput and lowest latency for accurate SSD emulation. For information about the overall system architecture, see [System Architecture](#3).

## Overview of Performance Considerations

FEMU's performance is critical for accurately emulating modern SSDs with realistic latency and throughput characteristics. Since FEMU runs within a virtualized environment, there are various factors that can impact its performance:

- CPU scheduling between host and guest
- Memory allocation and access patterns
- I/O path overhead
- Interrupt handling
- Threading and synchronization

```mermaid
flowchart TD
    subgraph "FEMU Performance Factors"
        CPU["CPU Scheduling"]
        MEM["Memory Management"]
        IO["I/O Path"]
        INT["Interrupt Handling"]
        THRD["Threading Model"]
    end

    HOST["Host System"] --> CPU
    CPU --> PERF["FEMU Performance"]
    MEM --> PERF
    IO --> PERF
    INT --> PERF
    THRD --> PERF
    
    PERF --> METRICS["Performance Metrics"]
    METRICS --> IOPS["IOPS"]
    METRICS --> LAT["Latency"]
    METRICS --> THPT["Throughput"]
```

Sources: [femu-scripts/pin.sh]()

## CPU Pinning

CPU pinning is one of the most effective techniques for improving FEMU performance. It involves explicitly mapping virtual CPUs (vCPUs) and QEMU threads to specific physical CPUs, which prevents the operating system scheduler from migrating these processes across different CPU cores.

### Benefits of CPU Pinning

- Reduces context switching overhead
- Improves cache locality and reduces cache misses
- Minimizes scheduling jitter
- Provides more predictable and consistent latency

### CPU Pinning in FEMU

FEMU provides built-in scripts for CPU pinning that are designed to optimize performance:

```mermaid
sequenceDiagram
    participant User
    participant FEMU as "FEMU VM"
    participant pin.sh as "pin.sh"
    participant qmp_vcpu_pin as "qmp-vcpu-pin"
    participant Host as "Host OS"
    
    User->>FEMU: Start VM
    User->>pin.sh: Execute pin.sh
    pin.sh->>qmp_vcpu_pin: Call with QMP socket path
    qmp_vcpu_pin->>FEMU: Connect via QMP
    qmp_vcpu_pin->>FEMU: query-cpus-fast
    FEMU-->>qmp_vcpu_pin: Return vCPU thread IDs
    qmp_vcpu_pin->>Host: taskset -pc for each vCPU
    pin.sh->>Host: taskset -cp for QEMU main thread
    User->>FEMU: Run workload with optimized CPU affinity
```

Sources: [femu-scripts/pin.sh](), [femu-scripts/ftk/qmp-vcpu-pin]()

### How to Use CPU Pinning

To pin FEMU vCPUs to physical CPUs, run the following script after starting the FEMU VM:

```bash
./pin.sh
```

The script performs two key operations:
1. Pins each vCPU to a dedicated physical CPU using `qmp-vcpu-pin`
2. Pins the QEMU main thread to remaining physical CPUs

The `pin.sh` script automatically detects the number of available physical CPUs and creates an optimal mapping:

```
sudo ./ftk/qmp-vcpu-pin -s ./qmp-sock $(seq 0 $NRCPUS)
```

Sources: [femu-scripts/pin.sh:9-9]()

### Custom CPU Pinning

For workloads with specific requirements, you can modify the CPU pinning configuration:

1. Edit `pin.sh` to change the CPU mapping
2. Use `qmp-vcpu-pin` directly with your desired CPU mapping:

```bash
sudo ./ftk/qmp-vcpu-pin -s ./qmp-sock 1 3 5 7  # Pin vCPUs to CPUs 1,3,5,7
```

Sources: [femu-scripts/ftk/qmp-vcpu-pin:20-24]()

## NUMA Considerations

For systems with Non-Uniform Memory Access (NUMA) architecture, performance can be significantly affected by memory placement. It's generally recommended to keep all FEMU processes within the same NUMA node.

```mermaid
flowchart LR
    subgraph "NUMA Node 0"
        CPU0["CPU 0-7"]
        MEM0["Local Memory"]
    end
    
    subgraph "NUMA Node 1"
        CPU1["CPU 8-15"]
        MEM1["Local Memory"]
    end
    
    subgraph "FEMU Process Placement"
        POPT["Optimal: Same NUMA Node"]
        PSUB["Suboptimal: Cross-Node"]
    end
    
    CPU0 --- MEM0
    CPU1 --- MEM1
    
    MEM0 -.-> |"Fast Access"| CPU0
    MEM1 -.-> |"Fast Access"| CPU1
    MEM0 -.-> |"Slow Access"| CPU1
    MEM1 -.-> |"Slow Access"| CPU0
    
    POPT --> |"Pin vCPUs to"| CPU0
    PSUB --> |"vCPUs spread across"| CPU0
    PSUB --> |"vCPUs spread across"| CPU1
```

### NUMA-Aware CPU Pinning Recommendations

1. Identify your system's NUMA topology:
```bash
numactl --hardware
```

2. Pin all FEMU vCPUs to cores within the same NUMA node:
```bash
# Example: Pin to cores 0-7 (NUMA node 0)
sudo ./ftk/qmp-vcpu-pin -s ./qmp-sock 0 1 2 3 4 5 6 7
```

3. Allocate memory from the same NUMA node when launching FEMU:
```bash
numactl --cpunodebind=0 --membind=0 ./run-blackbox.sh
```

Sources: [femu-scripts/ftk/qmp-vcpu-pin]()

## QMP Interface for Performance Management

FEMU leverages the QEMU Monitor Protocol (QMP) to enable runtime performance management. The `qmp.py` library provides a Python interface to QMP, allowing programmatic control of various FEMU aspects.

```mermaid
classDiagram
    class QEMUMonitorProtocol {
        __init__(address, server, debug)
        connect(negotiate)
        cmd(name, args, id)
        command(cmd, **kwds)
        get_sock_fd()
        settimeout(timeout)
    }
    
    class QMPError {
    }
    
    QMPError <|-- QMPConnectError
    QMPError <|-- QMPCapabilitiesError
    QMPError <|-- QMPTimeoutError
    
    QEMUMonitorProtocol -- QMPError
```

### QMP Performance Control Examples

1. Query the current vCPU status:
```python
# Connect to QMP
qmp = QEMUMonitorProtocol("./qmp-sock")
qmp.connect()

# Get vCPU information
vcpus = qmp.command('query-cpus-fast')
```

2. Adjust vCPU throttling (for controlling emulation speed):
```python
# Throttle vCPU to 50% of normal speed
qmp.command('cpu-throttle', ratio=50)
```

Sources: [femu-scripts/ftk/qmp.py:29-185]()

## I/O Path Optimization

The I/O path in FEMU consists of several layers, each of which can impact performance. Understanding and optimizing this path is crucial for achieving high performance.

```mermaid
flowchart TD
    subgraph "Guest OS"
        APP["Application"]
        FS["File System"]
        BIO["Block I/O Layer"]
        NVME["NVMe Driver"]
    end
    
    subgraph "QEMU/FEMU"
        QNVME["QEMU NVMe Controller"]
        FCTL["FemuCtrl"]
        FTL["Flash Translation Layer"]
        NAND["NAND Simulation"]
    end
    
    APP --> FS
    FS --> BIO
    BIO --> NVME
    NVME --> QNVME
    QNVME --> FCTL
    FCTL --> FTL
    FTL --> NAND
    
    subgraph "Optimization Points"
        OP1["Guest I/O Scheduler"]
        OP2["NVMe Queue Depth"]
        OP3["FTL Configuration"]
        OP4["NAND Timing Parameters"]
    end
    
    OP1 -.-> BIO
    OP2 -.-> NVME
    OP3 -.-> FTL
    OP4 -.-> NAND
```

### I/O Path Optimization Recommendations

1. Configure optimal NVMe queue depth in the guest OS
2. Use appropriate I/O scheduler in the guest OS
3. Select the appropriate SSD mode for your workload:
   - BlackBox mode for general performance testing
   - NoSSD mode for highest raw performance
   - WhiteBox/OCSSD for host-managed flash investigations
   - ZNS for zoned namespace workloads

4. Optimize guest I/O patterns:
   - Use direct I/O (O_DIRECT) to bypass buffer cache
   - Align I/Os to page boundaries
   - Use queue depths that match your emulated SSD capabilities

## VM Configuration Optimization

The configuration of the FEMU virtual machine itself can significantly impact performance.

### Memory Configuration

1. Allocate sufficient memory to prevent swapping
2. Use hugepages to reduce TLB misses and page table overhead:
```bash
# Add to your run script
-mem-path /dev/hugepages -mem-prealloc
```

3. Consider using memory locking to prevent page faults:
```bash
# Add to your run script before launching QEMU
ulimit -l unlimited
```

### Network Configuration

If you're accessing FEMU over the network, consider using virtio-net with vhost:
```bash
# Add to your run script
-netdev tap,id=hostnet0,vhost=on -device virtio-net-pci,netdev=hostnet0
```

### Disk Configuration

For the VM root filesystem, use virtio-blk with cache=none:
```bash
# Add to your run script
-drive file=your_image.qcow2,if=virtio,aio=native,cache=none
```

## Performance Benchmarking and Monitoring

To ensure your performance optimizations are effective, it's important to benchmark and monitor FEMU performance.

### Recommended Benchmarking Tools

- FIO (Flexible I/O Tester): For comprehensive I/O testing
- IOzone: For file system performance testing
- dd: For quick simple tests

### Sample FIO Configuration for FEMU Testing

```
[global]
ioengine=libaio
direct=1
numjobs=4
runtime=60
time_based=1
group_reporting=1

[randread]
bs=4k
rw=randread
size=1G

[randwrite]
bs=4k
rw=randwrite
size=1G

[seqread]
bs=128k
rw=read
size=1G

[seqwrite]
bs=128k
rw=write
size=1G
```

### Performance Monitoring

Monitor system performance during FEMU operation:

1. CPU usage:
```bash
mpstat -P ALL 1
```

2. Memory usage:
```bash
free -m -s 1
```

3. I/O performance:
```bash
iostat -x 1
```

## Troubleshooting Performance Issues

### Common Performance Issues and Solutions

| Issue | Potential Causes | Solutions |
|-------|------------------|-----------|
| High latency | CPU contention | Apply CPU pinning, isolate cores |
| | I/O queue congestion | Optimize queue depth, use multiple queues |
| | Excessive interrupts | Use interrupt coalescing |
| Low throughput | Insufficient queue depth | Increase queue depth in guest |
| | CPU bottleneck | Add vCPUs, apply CPU pinning |
| | Guest OS bottlenecks | Optimize guest I/O scheduler |
| Inconsistent performance | CPU frequency scaling | Set CPU governor to "performance" |
| | NUMA effects | Ensure all FEMU processes on same NUMA node |
| | Host system interference | Isolate cores for FEMU use only |

### Performance Debugging

When experiencing performance issues:

1. Check CPU utilization per core
2. Verify CPU pinning is correctly applied
3. Monitor interrupt distribution
4. Check for system throttling (thermal, power)
5. Analyze guest I/O patterns with blktrace

```bash
# Inside guest
blktrace -d /dev/nvme0n1 -o trace
# Process and analyze
blkparse -i trace
```

## Conclusion

Performance optimization in FEMU involves carefully configuring both the host system and the virtual machine. CPU pinning is one of the most effective techniques for improving performance, and FEMU provides built-in tools for this purpose. Additionally, proper configuration of memory, I/O paths, and careful benchmarking can lead to significant performance improvements.

For debugging and extending FEMU with new features, see [Debugging and Development](#7).

---

# Page: Debugging and Development

# Debugging and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-submodule-status](.git-submodule-status)
- [.gitignore](.gitignore)
- [femu-scripts/gdb-run.sh](femu-scripts/gdb-run.sh)
- [femu-scripts/getaff.sh](femu-scripts/getaff.sh)
- [femu-scripts/ide-run.sh](femu-scripts/ide-run.sh)

</details>



This page documents the tools, techniques, and workflows for debugging FEMU and developing new features. It covers how to set up debugging environments, trace code execution, analyze performance bottlenecks, and extend the FEMU framework with new functionality. For information about performance optimization without debugging, see [Performance Optimization](#6).

## Debugging Tools

FEMU provides several built-in tools to aid in debugging, investigating issues, and extending the codebase.

### GDB Integration

FEMU includes a dedicated script for running the emulator under GDB control, which is essential for inspecting internal state and tracing execution flow.

```bash
./femu-scripts/gdb-run.sh
```

This script:
- Sets up a RAM-backed tmpfs filesystem for the emulated SSD
- Creates a raw disk image for testing
- Configures hugepages for better memory performance
- Launches QEMU under GDB with appropriate NVMe device parameters

Once in GDB, developers can:
- Set breakpoints in the FEMU codebase
- Step through execution
- Inspect variables and memory
- Trace control flow through the command processing pipeline

```mermaid
flowchart TD
    subgraph "Debugging Setup"
        Dev["Developer"] -->|Launches| GDB["gdb-run.sh"]
        GDB -->|Controls| QEMU["QEMU VM Process"]
        QEMU -->|Contains| FEMU["FemuCtrl"]
        
        Dev -->|Sets Breakpoints| BP["Key Debug Points"]
        BP -->|nvme_process_sq| SQ["Submission Queue Processing"]
        BP -->|nvme_io_cmd| IO["I/O Command Processing"]
        BP -->|nvme_proc_cqe| CQ["Completion Queue Processing"]
        BP -->|FTL Specific| FTL["FTL Operations"]
    end
    
    FEMU -->|Mode specific| BB["ssd_read/ssd_write"]
    FEMU -->|Mode specific| WB["ocssd_read/ocssd_write"]
    FEMU -->|Mode specific| ZNS["zns_read/zns_write"]
    
    BB --> NAND["NAND Simulation"]
    WB --> NAND
    ZNS --> NAND
```

Sources: [femu-scripts/gdb-run.sh]()

### Log and Trace Facilities

FEMU provides multiple logging mechanisms:

1. **Console Logging**: All output is captured to a file via the `tee` command in run scripts:
   ```bash
   tee /media/log
   ```

2. **QEMU Tracing**: The QEMU trace events system can be enabled with:
   ```bash
   -trace events=/path/to/events
   ```
   
3. **QMP Interface**: FEMU exposes the QEMU Machine Protocol for monitoring:
   ```bash
   -qmp unix:./qmp-sock,server,nowait
   ```

### Thread Affinity Analysis

FEMU provides a script to examine thread affinity, critical for debugging multi-threaded performance issues:

```bash
./femu-scripts/getaff.sh
```

This script:
- Identifies all QEMU processes
- Lists all thread IDs for each process
- Displays the CPU affinity for each thread

Sources: [femu-scripts/getaff.sh]()

## Development Workflow

### Debugging Lifecycle

The typical debugging workflow in FEMU follows these steps:

```mermaid
flowchart LR
    Issue["Issue Detected"] --> Build["Build with Debug Symbols"]
    Build --> GDBRun["Run with GDB"]
    GDBRun --> Debug["Identify Root Cause"]
    Debug --> Modify["Modify Code"]
    Modify --> Rebuild["Rebuild"]
    Rebuild --> Test["Test Fix"]
    Test --> Verify["Verify Solution"]
    
    Debug -->|"Add print statements"| Rebuild
    Debug -->|"Set GDB breakpoints"| GDBRun
    Test -->|"Issue persists"| Debug
```

### Build with Debug Symbols

For effective debugging, build FEMU with debug symbols and minimal optimizations:

```bash
./configure --enable-debug --disable-werror
make -j$(nproc)
```

This ensures that:
- Line numbers are preserved in stack traces
- Variables are not optimized away
- Code flow is more directly traceable to source

## Common Debug Scenarios

### NVMe Command Flow Issues

When NVMe commands aren't being processed correctly, follow this debugging path:

```mermaid
flowchart TD
    Start["Command Flow Issue"] --> SQ["Check Submission Queue"]
    SQ --> Process["Examine Command Processing"]
    Process --> FTL["Debug FTL Operations"]
    FTL --> Complete["Verify Completion Queue"]
    
    SQ -->|"Set Breakpoint"| BP1["nvme_process_sq"]
    Process -->|"Set Breakpoint"| BP2["nvme_io_cmd or admin handlers"]
    FTL -->|"Set Breakpoint"| BP3["ssd_read/write or equivalent"]
    Complete -->|"Set Breakpoint"| BP4["nvme_post_cqe"]
    
    subgraph "Key Files"
        F1["hw/femu/nvme.c"]
        F2["hw/femu/nvme-io.c"]
        F3["hw/femu/ftl.c / oc12.c / zns.c"]
    end
```

Key breakpoints for command flow debugging:
1. `nvme_process_sq` - Entry point for submission queue processing
2. `nvme_io_cmd` - I/O command handling
3. Mode-specific handlers (`ssd_read`, `ssd_write`, etc.)
4. `nvme_post_cqe` - Completion queue entry posting

Sources: [hw/femu/nvme-io.c](), [hw/femu/ftl.c]()

### NAND Simulation Issues

When troubleshooting the NAND simulation component:

```mermaid
flowchart TD
    Issue["NAND Simulation Issue"] --> Map["Check LPN-PPA Mapping"]
    Map --> Access["Debug Flash Access"]
    Access --> Latency["Verify Latency Calculation"]
    Latency --> GC["Examine Garbage Collection"]
    
    Map -->|"Set Breakpoint"| BP1["ftl_read_page / ftl_write_page"]
    Access -->|"Set Breakpoint"| BP2["ssd_advance_status"]
    Latency -->|"Set Breakpoint"| BP3["ssd_read_latency / ssd_write_latency"]
    GC -->|"Set Breakpoint"| BP4["do_gc"]
```

Key files to examine:
- `hw/femu/ftl.c` - BlackBox SSD FTL implementation
- `hw/femu/oc12.c`, `hw/femu/oc20.c` - OpenChannel SSD implementations
- `hw/femu/zns.c` - Zoned Namespace implementation

### Performance Bottlenecks

For performance issues:

1. Use Linux `perf` to profile FEMU:
   ```bash
   sudo perf record -g -p $(pgrep qemu)
   sudo perf report
   ```

2. Check thread affinity with `getaff.sh` and optimize with CPU pinning:
   ```bash
   ./femu-scripts/getaff.sh
   # After identifying thread IDs, pin critical threads:
   taskset -cp <cpu_list> <thread_id>
   ```

3. Enable per-operation logging to identify slow operations

Sources: [femu-scripts/getaff.sh]()

## Extending FEMU

### Adding New SSD Modes

To add a new SSD emulation mode:

1. Create new mode implementation files (e.g., `newmode.c`, `newmode.h`)
2. Add mode identifier in `hw/femu/nvme.h`
3. Implement required interfaces:
   - Read/write operations
   - Command processing handlers
   - Internal data structures
4. Update mode selection in `nvme_init_ctrl`
5. Create a run script based on existing examples

```mermaid
flowchart TD
    subgraph "Add New SSD Mode"
        AddFiles["1. Create Implementation Files"] --> 
        DefineMode["2. Add Mode Identifier"] -->
        Implement["3. Implement Interfaces"] -->
        UpdateInit["4. Update Initialization"] -->
        CreateScript["5. Create Run Script"]
    end
    
    Implement --> ReadWrite["Read/Write Operations"]
    Implement --> CommandProc["Command Processing"]
    Implement --> DataStructs["Internal Data Structures"]
    
    subgraph "Existing Mode Examples"
        BB["BlackBox: ftl.c/h"]
        WB["WhiteBox: oc12.c/h, oc20.c/h"]
        ZNS["ZNS: zns.c/h"]
    end
    
    Implement -.-> BB
    Implement -.-> WB
    Implement -.-> ZNS
```

### Modifying the FTL

To extend or customize the Flash Translation Layer:

1. Identify the relevant FTL implementation for your target mode:
   - BlackBox SSD: `hw/femu/ftl.c`
   - WhiteBox SSD: `hw/femu/oc12.c` or `hw/femu/oc20.c`
   - ZNS SSD: `hw/femu/zns.c`

2. Common FTL components to modify:
   - Address mapping (LPN to PPA translation)
   - Garbage collection algorithm
   - Wear leveling strategy
   - Write buffering and caching

3. Testing FTL modifications:
   - Use GDB to track page mappings and GC operations
   - Add logging to verify correct behavior
   - Run performance benchmarks to validate improvements

### Extending the NVMe Command Set

To add support for new NVMe commands:

1. Add command opcode definitions in `hw/femu/nvme.h`
2. Implement command handlers:
   - Admin commands in `hw/femu/nvme-admin.c`
   - I/O commands in `hw/femu/nvme-io.c`
3. Update command processing switch statements
4. Integrate with the appropriate mode-specific implementations

## IDE Debugging Alternative

For cases where NVMe debugging is not the focus, FEMU provides an alternative IDE-based debugging setup:

```bash
./femu-scripts/ide-run.sh
```

This script configures FEMU with IDE drives instead of NVMe, which can be useful for isolating issues or debugging the guest OS separately from the NVMe controller.

Sources: [femu-scripts/ide-run.sh]()

## Debugging Checklist

When troubleshooting FEMU issues, follow this checklist:

1. **Environment Setup**
   - Verify hugepages are properly configured
   - Check tmpfs mounting for test images
   - Ensure KVM is available and working

2. **Build Configuration**
   - Build with debug symbols enabled
   - Check for relevant compiler warnings

3. **Runtime Analysis**
   - Use the appropriate run script (GDB, IDE, or standard)
   - Set breakpoints at key processing points
   - Monitor thread affinity and CPU usage
   - Check log output for error messages or warnings

4. **Code Tracing**
   - Follow the command processing pipeline from submission to completion
   - Verify FTL operations for the specific SSD mode
   - Check interrupt handling and DMA operations

Sources: [femu-scripts/gdb-run.sh](), [femu-scripts/getaff.sh](), [femu-scripts/ide-run.sh]()