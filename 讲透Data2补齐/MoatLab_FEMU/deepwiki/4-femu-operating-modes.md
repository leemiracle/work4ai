<!-- source: DeepWiki mcp.deepwiki.com · repo MoatLab/FEMU · page 4 FEMU Operating Modes · fetched 2026-11-22 -->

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

