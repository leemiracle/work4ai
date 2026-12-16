<!-- source: DeepWiki mcp.deepwiki.com · repo firmadyne/firmadyne · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of FIRMADYNE, an automated and scalable system for performing emulation and dynamic analysis of Linux-based embedded firmware. This page covers the system's architecture, core components, and high-level workflow. For detailed setup instructions, see [Installation and Setup](#2). For specific configuration options, see [System Configuration](#3). For step-by-step usage examples, see [Examples and Tutorials](#8).

## Purpose and Core Functionality

FIRMADYNE is a research tool designed to automatically extract, emulate, and analyze embedded firmware images at scale. The system supports ARM and MIPS architectures and provides automated vulnerability testing, network analysis, and web interface discovery capabilities.

**Key Capabilities:**
- Automated firmware extraction and filesystem analysis
- Multi-architecture emulation (ARM, MIPS big/little endian)
- Network configuration inference and setup
- Vulnerability testing using Metasploit exploits
- Web interface enumeration and SNMP analysis
- Database-driven metadata storage and tracking

**System Architecture Overview**

```mermaid
graph TB
    subgraph "Input Layer"
        FW["Firmware Images"]
        CFG["firmadyne.config"]
    end
    
    subgraph "Extraction Pipeline"
        EXT["extractor.py"]
        ARCH["getArch.sh"]
        TAR2DB["tar2db.py"]
    end
    
    subgraph "Image Processing"
        MAKEIMG["makeImage.sh"]
        FIXIMG["fixImage.sh"]
        MOUNT["mount.sh/umount.sh"]
    end
    
    subgraph "Network Configuration"
        INFNET["inferNetwork.sh"]
        MAKENET["makeNetwork.py"]
    end
    
    subgraph "Emulation Runtime"
        RUNARM["run.sh (ARM)"]
        RUNMIPS["run.sh (MIPS)"]
        QEMU["QEMU Instances"]
    end
    
    subgraph "Analysis Tools"
        EXPLOITS["runExploits.py"]
        WEBACCESS["webAccess.py"]
        SNMP["snmpwalk.sh"]
    end
    
    subgraph "Storage Systems"
        POSTGRES[("PostgreSQL Database")]
        SCRATCH["./scratch/ Directory"]
        IMAGES["./images/ Directory"]
        BINARIES["./binaries/ Directory"]
    end
    
    FW --> EXT
    CFG --> EXT
    EXT --> ARCH
    ARCH --> TAR2DB
    TAR2DB --> POSTGRES
    TAR2DB --> MAKEIMG
    MAKEIMG --> FIXIMG
    FIXIMG --> INFNET
    INFNET --> MAKENET
    MAKENET --> RUNARM
    MAKENET --> RUNMIPS
    RUNARM --> QEMU
    RUNMIPS --> QEMU
    QEMU --> EXPLOITS
    QEMU --> WEBACCESS
    QEMU --> SNMP
    
    MAKEIMG --> SCRATCH
    EXT --> IMAGES
    RUNARM --> SCRATCH
    RUNMIPS --> SCRATCH
    POSTGRES --> TAR2DB
    BINARIES --> MAKEIMG
    BINARIES --> RUNARM
    BINARIES --> RUNMIPS
```

Sources: [README.md:28-75](), [README.md:130-153]()

## Core System Components

FIRMADYNE consists of several interconnected components that handle different aspects of the firmware analysis pipeline:

### Firmware Processing Components

| Component | Script/Binary | Purpose |
|-----------|---------------|---------|
| **Extractor** | `sources/extractor/extractor.py` | Extracts filesystems and kernels from firmware images using binwalk |
| **Architecture Detection** | `scripts/getArch.sh` | Identifies target architecture (ARM/MIPS) from extracted firmware |
| **Database Loader** | `scripts/tar2db.py` | Populates PostgreSQL database with firmware metadata and file information |
| **Image Builder** | `scripts/makeImage.sh` | Creates QEMU-compatible disk images from extracted filesystems |
| **Image Fixer** | `scripts/fixImage.sh` | Applies patches and initialization fixes to disk images |

### Network and Emulation Components

| Component | Script/Binary | Purpose |
|-----------|---------------|---------|
| **Network Inference** | `scripts/inferNetwork.sh` | Analyzes firmware to determine network configuration |
| **Network Generator** | `scripts/makeNetwork.py` | Creates network configuration files for emulation |
| **Emulation Scripts** | `scratch/{id}/run.sh` | Architecture-specific QEMU launch scripts |
| **Mount Manager** | `scripts/mount.sh`, `scripts/umount.sh` | Filesystem mounting utilities |

### Analysis and Testing Components

| Component | Script/Binary | Purpose |
|-----------|---------------|---------|
| **Exploit Runner** | `analyses/runExploits.py` | Executes Metasploit exploits against emulated firmware |
| **Web Analyzer** | `analyses/webAccess.py` | Enumerates web interfaces and authentication requirements |
| **SNMP Walker** | `analyses/snmpwalk.sh` | Extracts SNMP community information |

Sources: [README.md:31-45](), [README.md:47-60](), [README.md:135-150]()

**Firmware Processing Data Flow**

```mermaid
sequenceDiagram
    participant USER as "User"
    participant EXT as "extractor.py"
    participant ARCH as "getArch.sh"
    participant DB as "PostgreSQL"
    participant TAR2DB as "tar2db.py"
    participant MAKEIMG as "makeImage.sh"
    participant INFNET as "inferNetwork.sh"
    participant MAKENET as "makeNetwork.py"
    participant QEMU as "QEMU Emulation"
    participant ANALYSIS as "Analysis Tools"

    USER->>EXT: "Firmware binary input"
    EXT->>EXT: "Extract filesystem using binwalk"
    EXT->>ARCH: "./images/{id}.tar.gz"
    ARCH->>DB: "Store architecture in image table"
    USER->>TAR2DB: "Load filesystem metadata"
    TAR2DB->>DB: "Populate object and object_to_image tables"
    USER->>MAKEIMG: "Create QEMU disk image"
    MAKEIMG->>MAKEIMG: "Build bootable filesystem"
    USER->>INFNET: "Infer network configuration"
    INFNET->>QEMU: "Boot firmware for network analysis"
    INFNET->>MAKENET: "Network interface data"
    MAKENET->>MAKENET: "Generate run.sh script"
    USER->>QEMU: "Execute ./scratch/{id}/run.sh"
    QEMU-->>ANALYSIS: "Running firmware instance"
    ANALYSIS->>ANALYSIS: "Vulnerability testing, web analysis, SNMP"
```

Sources: [README.md:135-150]()

## Database Schema and Storage

FIRMADYNE uses PostgreSQL to store firmware metadata and analysis results across five main tables:

### Database Tables

| Table | Primary Function | Key Columns |
|-------|------------------|-------------|
| `brand` | Vendor information | `id`, `name` |
| `image` | Firmware metadata | `id`, `filename`, `brand_id`, `arch`, `hash` |
| `object` | File checksums | `id`, `hash` |
| `object_to_image` | File-to-firmware mapping | `oid`, `iid`, `filename`, `permissions` |
| `product` | Product information | `iid`, `url`, `product`, `version` |

### Storage Directories

| Directory | Purpose | Created By |
|-----------|---------|------------|
| `./images/` | Extracted firmware tarballs | `extractor.py` |
| `./scratch/{id}/` | Per-firmware working directory | `makeImage.sh` |
| `./binaries/` | Cross-compiled binaries | `download.sh` |

Sources: [README.md:285-343]()

## Multi-Architecture Support

FIRMADYNE supports emulation across multiple embedded architectures using custom-built kernels and cross-compiled binaries:

**Supported Architectures:**
- **ARM**: ARMv6 soft-float (kernel v4.1, v3.10)
- **MIPS Big Endian**: 32-bit (kernel v2.6)  
- **MIPS Little Endian**: 32-bit (kernel v2.6)

**Architecture-Specific Binaries:**
- `binaries/console.{armel,mipseb,mipsel}` - Debug console applications
- `binaries/libnvram.so.{armel,mipseb,mipsel}` - NVRAM emulation libraries
- `binaries/{zImage.armel,vmlinux.mipseb,vmlinux.mipsel}` - Custom kernels

The system automatically detects firmware architecture using `getArch.sh` and selects appropriate binaries and emulation parameters.

Sources: [README.md:34-37](), [README.md:185-272](), [README.md:235-247](), [README.md:251-272]()

## Analysis Capabilities

FIRMADYNE provides three primary automated analysis capabilities designed to identify security vulnerabilities and enumerate attack surfaces:

### Vulnerability Testing
- **Tool**: `analyses/runExploits.py`
- **Capability**: Tests 60+ Metasploit exploits plus 14 custom vulnerabilities
- **Target**: Running firmware instances via network interface
- **Output**: Exploit success/failure results and artifacts

### Web Interface Analysis  
- **Tool**: `analyses/webAccess.py`
- **Capability**: Enumerates web-accessible files and authentication requirements
- **Method**: Filesystem analysis combined with live HTTP testing
- **Output**: Categorized web interface inventory

### SNMP Analysis
- **Tool**: `analyses/snmpwalk.sh` 
- **Capability**: Extracts SNMP community strings and MIB data
- **Method**: Tests default `public` and `private` communities
- **Output**: SNMP configuration and accessible OID data

Sources: [README.md:47-60](), [README.md:148-150]()

---

