<!-- source: DeepWiki mcp.deepwiki.com · repo MoatLab/FEMU · page 1 Overview · fetched 2026-11-22 -->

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

