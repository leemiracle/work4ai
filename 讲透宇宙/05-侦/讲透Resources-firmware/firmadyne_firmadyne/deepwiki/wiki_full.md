# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [download.sh](download.sh)
- [setup.sh](setup.sh)
- [startup.sh](startup.sh)

</details>



This document covers the installation and initial configuration of FIRMADYNE, including system dependencies, database setup, and binary downloads required for firmware emulation. For detailed configuration options, see [System Configuration](#3). For information about the firmware processing workflow that follows setup, see [Firmware Processing Pipeline](#4).

## Prerequisites

FIRMADYNE requires a Linux environment with the following minimum specifications:

| Requirement | Specification |
|-------------|---------------|
| Operating System | Ubuntu 18.04+ or compatible Debian-based distribution |
| Architecture | x86_64 (amd64) |
| RAM | Minimum 4GB, recommended 8GB+ |
| Storage | Minimum 20GB free space |
| Privileges | Root/sudo access required |

## Installation Methods

FIRMADYNE supports two primary installation methods: native installation using the provided setup script, and containerized installation using Docker.

### Installation Process Flow

```mermaid
flowchart TD
    START["Start Installation"]
    METHOD{"Choose Method"}
    NATIVE["Native Installation"]
    DOCKER["Docker Installation"]
    
    subgraph "Native Setup Process"
        DEPS["Install System Dependencies"]
        BINWALK["Setup Binwalk"]
        POSTGRES["Configure PostgreSQL"]
        DOWNLOAD["Download Binaries"]
        CONFIG["Configure firmadyne.config"]
    end
    
    subgraph "Docker Setup Process"
        BUILD["Build Docker Image"]
        RUN["Run Container"]
        VERIFY_DOCKER["Verify Installation"]
    end
    
    subgraph "Common Components"
        DB_SCHEMA["Load Database Schema"]
        KERNEL_BINS["Download Kernel Binaries"]
        CONSOLE_BINS["Download Console Binaries"]
        LIBNV_BINS["Download libnvram Libraries"]
    end
    
    START --> METHOD
    METHOD --> NATIVE
    METHOD --> DOCKER
    
    NATIVE --> DEPS
    DEPS --> BINWALK
    BINWALK --> POSTGRES
    POSTGRES --> DOWNLOAD
    DOWNLOAD --> CONFIG
    
    DOCKER --> BUILD
    BUILD --> RUN
    RUN --> VERIFY_DOCKER
    
    DOWNLOAD --> KERNEL_BINS
    DOWNLOAD --> CONSOLE_BINS
    DOWNLOAD --> LIBNV_BINS
    BUILD --> DB_SCHEMA
    POSTGRES --> DB_SCHEMA
```

Sources: [setup.sh:1-45](), [Dockerfile:1-52](), [download.sh:1-29]()

### Native Installation

The native installation process is automated through the `setup.sh` script, which handles all dependencies and configuration.

#### System Dependencies

The installation requires numerous system packages for firmware analysis and emulation:

```mermaid
graph TB
    subgraph "Core Dependencies"
        BUSYBOX["busybox-static"]
        FAKEROOT["fakeroot"]
        GIT["git"]
        PYTHON["python3"]
    end
    
    subgraph "Filesystem Tools"
        DMSETUP["dmsetup"]
        KPARTX["kpartx"]
        UTIL_LINUX["util-linux"]
        UML["uml-utilities"]
    end
    
    subgraph "Network Tools"
        NETCAT["netcat-openbsd"]
        NMAP["nmap"]
        VLAN["vlan"]
        SNMP["snmp"]
    end
    
    subgraph "QEMU Emulators"
        QEMU_ARM["qemu-system-arm"]
        QEMU_MIPS["qemu-system-mips"]
        QEMU_X86["qemu-system-x86"]
        QEMU_UTILS["qemu-utils"]
    end
    
    subgraph "Database"
        POSTGRESQL["postgresql"]
        PSYCOPG2["python3-psycopg2"]
    end
    
    subgraph "Analysis Tools"
        BINWALK["binwalk"]
        PYTHON_MAGIC["python-magic"]
        JEFFERSON["jefferson"]
    end
```

Sources: [setup.sh:6](), [Dockerfile:14-18]()

#### Installation Steps

Execute the automated setup process:

```bash
chmod +x setup.sh
./setup.sh
```

The setup process performs the following operations:

1. **Package Installation**: Installs all required system packages via `apt-get` [setup.sh:6]()
2. **Directory Creation**: Creates the installation directory at `/firmadyne` [setup.sh:9-11]()
3. **Repository Cloning**: Clones binwalk and firmadyne repositories [setup.sh:14-15]()
4. **Binwalk Setup**: Installs binwalk with dependencies [setup.sh:18-21]()
5. **Python Dependencies**: Installs additional Python packages [setup.sh:24-25]()
6. **Database Configuration**: Sets up PostgreSQL with firmadyne user and schema [setup.sh:28-32]()
7. **Binary Downloads**: Downloads required kernel and library binaries [setup.sh:36]()
8. **Configuration**: Updates `firmadyne.config` with installation path [setup.sh:38-41]()

### Docker Installation

For containerized deployment, use the provided Dockerfile:

```bash
docker build -t firmadyne .
docker run -v $(pwd)/images:/firmadyne/images -it --privileged firmadyne
```

The Docker installation includes the same components as native installation but runs in an isolated container environment [Dockerfile:2]().

Sources: [Dockerfile:1-52]()

## Database Configuration

FIRMADYNE uses PostgreSQL to store firmware metadata and analysis results. The database setup involves:

### Database Setup Process

```mermaid
sequenceDiagram
    participant Setup as "setup.sh"
    participant PostgreSQL as "postgresql"
    participant Database as "firmware database"
    participant Schema as "database/schema"
    
    Setup->>PostgreSQL: "Start postgresql service"
    Setup->>PostgreSQL: "Create user 'firmadyne'"
    Setup->>Database: "Create database 'firmware'"
    Setup->>Database: "Grant ownership to firmadyne"
    Setup->>Schema: "Load database schema"
    Setup->>PostgreSQL: "Set password 'firmadyne'"
```

Sources: [setup.sh:28-32](), [Dockerfile:36-40]()

The database configuration creates:
- User: `firmadyne` with password `firmadyne`
- Database: `firmware` owned by the firmadyne user
- Schema: Loaded from `database/schema` file

## Binary Downloads

FIRMADYNE requires pre-compiled binaries for different architectures. The `download.sh` script retrieves these from GitHub releases:

### Binary Components

| Component | Architectures | Purpose |
|-----------|---------------|---------|
| Kernels | mipsel, mipseb, armel | QEMU emulation kernels |
| Console | armel, mipseb, mipsel | Interactive console access |
| libnvram | armel, mipseb, mipsel | NVRAM emulation library |

### Download Process

```mermaid
flowchart LR
    subgraph "GitHub Releases"
        KERNEL_REPO["firmadyne/kernel-v2.6<br/>firmadyne/kernel-v4.1"]
        CONSOLE_REPO["firmadyne/console"]
        LIBNVRAM_REPO["firmadyne/libnvram"]
    end
    
    subgraph "Local Storage"
        BINARIES_DIR["./binaries/"]
    end
    
    subgraph "Downloaded Files"
        VMLINUX_MIPSEL["vmlinux.mipsel"]
        VMLINUX_MIPSEB["vmlinux.mipseb"]
        ZIMAGE_ARMEL["zImage.armel"]
        CONSOLE_FILES["console.{armel,mipseb,mipsel}"]
        LIBNVRAM_FILES["libnvram.so.{armel,mipseb,mipsel}"]
    end
    
    KERNEL_REPO --> VMLINUX_MIPSEL
    KERNEL_REPO --> VMLINUX_MIPSEB
    KERNEL_REPO --> ZIMAGE_ARMEL
    CONSOLE_REPO --> CONSOLE_FILES
    LIBNVRAM_REPO --> LIBNVRAM_FILES
    
    VMLINUX_MIPSEL --> BINARIES_DIR
    VMLINUX_MIPSEB --> BINARIES_DIR
    ZIMAGE_ARMEL --> BINARIES_DIR
    CONSOLE_FILES --> BINARIES_DIR
    LIBNVRAM_FILES --> BINARIES_DIR
```

Sources: [download.sh:11-27]()

The download script uses `wget` with continuation support to fetch binaries [download.sh:6]():
- Kernel 2.6 for MIPS architectures [download.sh:12-13]()
- Kernel 4.1 for ARM architecture [download.sh:16]()
- Console binaries for all supported architectures [download.sh:19-21]()
- libnvram libraries for NVRAM emulation [download.sh:24-26]()

## Configuration Setup

The installation process automatically configures the `firmadyne.config` file with the correct installation path:

```bash
#!/bin/sh
FIRMWARE_DIR=/firmadyne/
```

This configuration file is created by [setup.sh:39-41]() and contains the base directory path used by all FIRMADYNE components.

## Service Management

For Docker deployments, the `startup.sh` script manages the PostgreSQL service:

```mermaid
flowchart TD
    STARTUP["startup.sh"]
    ENV_VARS["Set Environment Variables"]
    START_DB["Start PostgreSQL Service"]
    WAIT["Wait for Database"]
    EXEC["Execute Command"]
    
    STARTUP --> ENV_VARS
    ENV_VARS --> START_DB
    START_DB --> WAIT
    WAIT --> EXEC
```

Sources: [startup.sh:1-14]()

The startup script sets the `PGPASSWORD` environment variable and starts the PostgreSQL service before executing the main command [startup.sh:5-12]().

## Verification

After installation, verify the setup by checking:

1. **Database Connectivity**: Ensure PostgreSQL is running and accessible
2. **Binary Availability**: Confirm all required binaries are downloaded to `./binaries/`
3. **Configuration**: Verify `firmadyne.config` contains the correct installation path
4. **Dependencies**: Test that QEMU emulators and analysis tools are properly installed

The installation creates a complete FIRMADYNE environment ready for firmware analysis and emulation workflows.

Sources: [setup.sh:1-45](), [download.sh:1-29](), [Dockerfile:1-52](), [startup.sh:1-14]()

---

# Page: System Configuration

# System Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [firmadyne.config](firmadyne.config)

</details>



## Purpose and Scope

This document describes FIRMADYNE's system configuration mechanism, which centralizes all environment settings, directory paths, and architecture-specific parameters. The configuration system is implemented through the `firmadyne.config` file and provides a unified interface for all FIRMADYNE components to access system paths, validate inputs, and retrieve architecture-specific settings.

For information about the initial setup process, see [Installation and Setup](#2). For details about how configuration affects the firmware processing workflow, see [Firmware Processing Pipeline](#4).

## Configuration File Structure

The FIRMADYNE configuration system is implemented as a shell script that defines global variables and utility functions. All FIRMADYNE scripts source this configuration to maintain consistent behavior across the system.

```mermaid
graph TD
    CONFIG["firmadyne.config"]
    
    subgraph "Directory Variables"
        FIRMWARE_DIR["FIRMWARE_DIR"]
        BINARY_DIR["BINARY_DIR"]
        TARBALL_DIR["TARBALL_DIR"]
        SCRATCH_DIR["SCRATCH_DIR"]
        SCRIPT_DIR["SCRIPT_DIR"]
    end
    
    subgraph "Validation Functions"
        CHECK_ARCH["check_arch()"]
        CHECK_NUMBER["check_number()"]
        CHECK_ROOT["check_root()"]
    end
    
    subgraph "Path Resolver functions"
        GET_CONSOLE["get_console()"]
        GET_FS["get_fs()"]
        GET_KERNEL["get_kernel()"]
        GET_QEMU["get_qemu()"]
        GET_SCRATCH["get_scratch()"]
    end
    
    CONFIG --> FIRMWARE_DIR
    CONFIG --> CHECK_ARCH
    CONFIG --> GET_CONSOLE
    
    FIRMWARE_DIR --> BINARY_DIR
    FIRMWARE_DIR --> TARBALL_DIR
    FIRMWARE_DIR --> SCRATCH_DIR
    FIRMWARE_DIR --> SCRIPT_DIR
```

**Configuration File Structure Overview** 

Sources: [firmadyne.config:1-188]()

## Directory Structure Configuration

The configuration system establishes a standardized directory hierarchy for FIRMADYNE operations. Each directory serves a specific purpose in the firmware analysis pipeline.

| Directory Variable | Purpose | Default Relative Path |
|-------------------|---------|----------------------|
| `FIRMWARE_DIR` | Root directory for FIRMADYNE installation | User-specified |
| `BINARY_DIR` | Architecture-specific binaries (kernels, console, libnvram) | `${FIRMWARE_DIR}/binaries/` |
| `TARBALL_DIR` | Extracted firmware images storage | `${FIRMWARE_DIR}/images/` |
| `SCRATCH_DIR` | Temporary working directories for image processing | `${FIRMWARE_DIR}/scratch/` |
| `SCRIPT_DIR` | FIRMADYNE utility scripts location | `${FIRMWARE_DIR}/scripts/` |

The base `FIRMWARE_DIR` must be manually configured by uncommenting and setting the path in the configuration file [firmadyne.config:3-4](). All other directories are computed relative to this base path [firmadyne.config:7-10]().

Sources: [firmadyne.config:3-10]()

## Architecture Support Framework

FIRMADYNE supports three target architectures through a centralized architecture validation and mapping system. The architecture configuration determines which QEMU emulator, kernel, and binary components are used for firmware emulation.

```mermaid
graph LR
    subgraph "Supported Architectures"
        ARMEL["armel"]
        MIPSEB["mipseb"] 
        MIPSEL["mipsel"]
    end
    
    subgraph "Architecture Validation"
        CHECK_ARCH_FUNC["check_arch()"]
    end
    
    subgraph "QEMU Configuration"
        QEMU_ARM["qemu-system-arm"]
        QEMU_MIPS["qemu-system-mips"]
        QEMU_MIPSEL["qemu-system-mipsel"]
    end
    
    subgraph "Machine Types"
        VIRT["virt"]
        MALTA["malta"]
    end
    
    subgraph "Kernel Images"
        ZIMAGE["zImage.armel"]
        VMLINUX_EB["vmlinux.mipseb"]
        VMLINUX_EL["vmlinux.mipsel"]
    end
    
    ARMEL --> CHECK_ARCH_FUNC
    MIPSEB --> CHECK_ARCH_FUNC
    MIPSEL --> CHECK_ARCH_FUNC
    
    ARMEL --> QEMU_ARM
    MIPSEB --> QEMU_MIPS
    MIPSEL --> QEMU_MIPSEL
    
    ARMEL --> VIRT
    MIPSEB --> MALTA
    MIPSEL --> MALTA
    
    ARMEL --> ZIMAGE
    MIPSEB --> VMLINUX_EB
    MIPSEL --> VMLINUX_EL
```

**Architecture-to-Component Mapping**

The `check_arch()` function validates architecture strings against the supported set [firmadyne.config:14-33](). Architecture-specific components are resolved through dedicated getter functions:

- **QEMU Emulator Selection**: `get_qemu()` maps architectures to QEMU system emulators [firmadyne.config:109-129]()
- **Machine Type Configuration**: `get_qemu_machine()` returns appropriate QEMU machine types [firmadyne.config:153-173]()
- **Kernel Image Resolution**: `get_kernel()` determines the correct kernel binary path [firmadyne.config:78-98]()
- **Disk Device Mapping**: `get_qemu_disk()` provides architecture-specific device paths [firmadyne.config:131-151]()

Sources: [firmadyne.config:14-33](), [firmadyne.config:78-98](), [firmadyne.config:109-173]()

## Validation and Utility Functions

The configuration system provides several validation and utility functions that ensure input correctness and compute derived paths. These functions are used throughout the FIRMADYNE codebase to maintain consistent error handling and path resolution.

### Input Validation Functions

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `check_arch()` | Validates architecture string against supported architectures | 0 for invalid, 1 for valid |
| `check_number()` | Validates numeric image identifiers | 0 for invalid, 1 for valid |
| `check_root()` | Checks if running with root privileges | 0 for non-root, 1 for root |

### Path Resolution Functions

| Function | Purpose | Example Output |
|----------|---------|----------------|
| `get_console()` | Returns console binary path for architecture | `${BINARY_DIR}/console.armel` |
| `get_fs()` | Returns filesystem image path for image ID | `${SCRATCH_DIR}/${IID}/image.raw` |
| `get_fs_mount()` | Returns filesystem mount point path | `${SCRATCH_DIR}/${IID}/image/` |
| `get_nvram()` | Returns NVRAM library path for architecture | `${BINARY_DIR}/libnvram.so.armel` |
| `get_scratch()` | Returns scratch directory for image ID | `${SCRATCH_DIR}/${IID}/` |
| `get_device()` | Parses kpartx output to extract device path | `/dev/mapper/loop0p1` |

The validation functions use shell return codes where 1 indicates success and 0 indicates failure [firmadyne.config:35-49](). Path resolution functions output the computed path to stdout and exit with error codes for invalid inputs.

Sources: [firmadyne.config:35-49](), [firmadyne.config:51-187]()

## Configuration Integration Across Components

The configuration system is integrated throughout FIRMADYNE components through shell sourcing. This creates a consistent environment where all scripts and tools access the same paths and validation logic.

```mermaid
graph TD
    subgraph "Configuration Core"
        CONFIG_FILE["firmadyne.config"]
    end
    
    subgraph "Firmware Processing"
        EXTRACTOR["extractor.py"]
        GETARCH["getArch.sh"]
        TAR2DB["tar2db.py"]
        MAKEIMAGE["makeImage.sh"]
        FIXIMAGE["fixImage.sh"]
    end
    
    subgraph "Network Configuration"
        INFERNET["inferNetwork.sh"]
        MAKENET["makeNetwork.py"]
    end
    
    subgraph "Emulation Scripts"
        RUN_ARM["run.armel.sh"]
        RUN_MIPSEB["run.mipseb.sh"]
        RUN_MIPSEL["run.mipsel.sh"]
        DEBUG_SCRIPTS["debug.*.sh"]
    end
    
    subgraph "System Management"
        MOUNT_SH["mount.sh"]
        UMOUNT_SH["umount.sh"]
        DELETE_SH["delete.sh"]
        STARTUP_SH["startup.sh"]
    end
    
    CONFIG_FILE -.-> EXTRACTOR
    CONFIG_FILE -.-> GETARCH
    CONFIG_FILE -.-> TAR2DB
    CONFIG_FILE -.-> MAKEIMAGE
    CONFIG_FILE -.-> FIXIMAGE
    CONFIG_FILE -.-> INFERNET
    CONFIG_FILE -.-> MAKENET
    CONFIG_FILE -.-> RUN_ARM
    CONFIG_FILE -.-> RUN_MIPSEB
    CONFIG_FILE -.-> RUN_MIPSEL
    CONFIG_FILE -.-> DEBUG_SCRIPTS
    CONFIG_FILE -.-> MOUNT_SH
    CONFIG_FILE -.-> UMOUNT_SH
    CONFIG_FILE -.-> DELETE_SH
    CONFIG_FILE -.-> STARTUP_SH
```

**Configuration Usage Pattern Across FIRMADYNE**

Shell scripts source the configuration file directly, typically with a line like:
```bash
source ${FIRMADYNE_DIR}/firmadyne.config
```

Python scripts access configuration through subprocess calls to shell functions or by parsing the configuration file directly. The configuration ensures that:

- All components use consistent directory structures
- Architecture-specific binaries are correctly located
- Input validation follows the same patterns
- Path computation is standardized across the system

This centralized configuration approach eliminates hardcoded paths and provides a single point of control for system-wide settings.

Sources: [firmadyne.config:1-188]()

---

# Page: Firmware Processing Pipeline

# Firmware Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example_analysis.sh](example_analysis.sh)

</details>



## Purpose and Scope

This document provides an overview of FIRMADYNE's core firmware processing pipeline, which transforms raw firmware images into emulation-ready QEMU disk images with proper network configuration. The pipeline consists of sequential stages that extract, analyze, and prepare firmware for dynamic analysis.

For detailed information about specific pipeline components, see [Architecture Detection and Database Storage](#4.1), [Image Creation and Management](#4.2), and [Network Configuration](#4.3). For information about running the emulated firmware, see [Firmware Emulation](#5).

## Pipeline Overview

The FIRMADYNE processing pipeline follows a linear workflow with clear dependencies between stages. Each stage produces artifacts that are consumed by subsequent stages, with the PostgreSQL database serving as the central metadata repository.

### Core Pipeline Stages

```mermaid
graph TD
    FW[firmware_image.zip] --> EXT["extractor.py"]
    EXT --> TAR["images/N.tar.gz"]
    TAR --> ARCH["getArch.sh"]
    ARCH --> DB[("PostgreSQL<br/>firmware database")]
    TAR --> TAR2DB["tar2db.py"]
    TAR2DB --> DB
    DB --> MAKEIMG["makeImage.sh"]
    MAKEIMG --> QEMU_IMG["scratch/N/image.raw"]
    QEMU_IMG --> INFNET["inferNetwork.sh"]
    INFNET --> NETLOG["qemu.initial.serial.log"]
    NETLOG --> MAKENET["makeNetwork.py"]
    MAKENET --> RUNSH["scratch/N/run.sh"]
    RUNSH --> EMULATION["QEMU Emulation Ready"]
    
    DB --> MAKEIMG
    MAKEIMG --> MOUNT["mount.sh/umount.sh"]
```

Sources: [README.md:135-146](), [example_analysis.sh:15-29]()

### Pipeline Execution Sequence

The pipeline must be executed in the correct order due to dependencies between stages:

| Stage | Script | Input | Output | Purpose |
|-------|--------|--------|--------|---------|
| 1 | `extractor.py` | Firmware ZIP/binary | `images/N.tar.gz` | Extract filesystem from firmware |
| 2 | `getArch.sh` | TAR archive | Database entry | Detect target architecture |
| 3 | `tar2db.py` | TAR archive + image ID | Database entries | Store filesystem metadata |
| 4 | `makeImage.sh` | Image ID | `scratch/N/image.raw` | Create QEMU disk image |
| 5 | `inferNetwork.sh` | Image ID | Serial log | Analyze network interfaces |
| 6 | `makeNetwork.py` | Image ID + network data | `run.sh` script | Generate emulation script |

Sources: [README.md:135-146](), [example_analysis.sh:17-29]()

## Data Flow Architecture

The pipeline transforms firmware through several data representations, with the PostgreSQL database serving as the central coordination point.

### Data Transformation Flow

```mermaid
flowchart LR
    subgraph "Input Data"
        FW_ZIP["firmware.zip<br/>(Binary firmware)"]
        CONFIG["firmadyne.config<br/>(System configuration)"]
    end
    
    subgraph "Extracted Data"
        FILESYSTEM["Extracted filesystem<br/>(TAR archive)"]
        METADATA["Architecture metadata<br/>(Database entries)"]
    end
    
    subgraph "Database Storage"
        IMAGE_TBL[("image table<br/>(Firmware metadata)")]
        OBJECT_TBL[("object table<br/>(File hashes)")]
        OBJ2IMG_TBL[("object_to_image table<br/>(File mappings)")]
    end
    
    subgraph "QEMU Artifacts"
        DISK_IMG["image.raw<br/>(QEMU disk image)"]
        KERNEL_LOG["qemu.initial.serial.log<br/>(Boot analysis)"]
        RUN_SCRIPT["run.sh<br/>(Emulation script)"]
    end
    
    FW_ZIP --> FILESYSTEM
    FILESYSTEM --> IMAGE_TBL
    FILESYSTEM --> OBJECT_TBL
    FILESYSTEM --> OBJ2IMG_TBL
    CONFIG --> DISK_IMG
    IMAGE_TBL --> DISK_IMG
    OBJECT_TBL --> DISK_IMG
    OBJ2IMG_TBL --> DISK_IMG
    DISK_IMG --> KERNEL_LOG
    KERNEL_LOG --> RUN_SCRIPT
```

Sources: [README.md:294-326](), [README.md:135-146]()

## Pipeline Script Integration

The pipeline scripts are tightly integrated through shared configuration and database state. Each script performs specific validation and error handling.

### Script Dependencies and Interfaces

```mermaid
graph TB
    subgraph "Configuration Layer"
        FCONFIG["firmadyne.config<br/>FIRMWARE_DIR, DB settings"]
    end
    
    subgraph "Extraction Stage"
        EXTRACTOR["sources/extractor/extractor.py<br/>-b brand -sql host -np -nk"]
        GETARCH["scripts/getArch.sh<br/>./images/N.tar.gz"]
        TAR2DB["scripts/tar2db.py<br/>-i N -f ./images/N.tar.gz"]
    end
    
    subgraph "Image Creation Stage"
        MAKEIMAGE["scripts/makeImage.sh<br/>N (image_id)"]
        MOUNT_SCRIPTS["scripts/mount.sh<br/>scripts/umount.sh"]
    end
    
    subgraph "Network Stage"
        INFERNET["scripts/inferNetwork.sh<br/>N (image_id)"]
        MAKENETWORK["scripts/makeNetwork.py<br/>(automatic execution)"]
    end
    
    subgraph "Shared Resources"
        IMAGES_DIR["images/<br/>N.tar.gz files"]
        SCRATCH_DIR["scratch/N/<br/>Working directory"]
        POSTGRES[("PostgreSQL<br/>firmware database")]
    end
    
    FCONFIG --> EXTRACTOR
    FCONFIG --> MAKEIMAGE
    FCONFIG --> MOUNT_SCRIPTS
    
    EXTRACTOR --> IMAGES_DIR
    IMAGES_DIR --> GETARCH
    IMAGES_DIR --> TAR2DB
    
    GETARCH --> POSTGRES
    TAR2DB --> POSTGRES
    
    POSTGRES --> MAKEIMAGE
    MAKEIMAGE --> SCRATCH_DIR
    MAKEIMAGE --> MOUNT_SCRIPTS
    
    SCRATCH_DIR --> INFERNET
    INFERNET --> MAKENETWORK
    MAKENETWORK --> SCRATCH_DIR
```

Sources: [README.md:132-146](), [example_analysis.sh:15-26]()

## Error Handling and Validation

The pipeline includes several validation checkpoints and common failure modes that administrators should understand.

### Common Pipeline Failures

| Stage | Common Issue | Symptom | Resolution |
|-------|-------------|---------|-----------|
| Extraction | Unsupported firmware format | `extractor.py` fails | Check binwalk compatibility |
| Architecture | Unknown architecture | No database entry created | Manual architecture specification |
| Image Creation | Filesystem corruption | `makeImage.sh` fails | Re-extract or use different firmware |
| Network Inference | No network interfaces found | No `run.sh` generated | Check initial boot log |
| Network Inference | Init process crashes | NVRAM errors in log | Add missing NVRAM defaults |

Sources: [README.md:155-171]()

### Pipeline State Validation

The pipeline creates several artifacts that can be used to validate successful completion:

1. **Database Entries**: Verify `image`, `object`, and `object_to_image` tables are populated
2. **QEMU Image**: Check `scratch/N/image.raw` exists and has correct size
3. **Boot Log**: Examine `scratch/N/qemu.initial.serial.log` for successful boot
4. **Run Script**: Confirm `scratch/N/run.sh` is generated with proper network configuration

Sources: [README.md:135-146](), [README.md:155-171]()

## Integration with Analysis Tools

The pipeline prepares firmware for subsequent analysis phases by creating standardized artifacts that analysis tools expect.

### Pipeline Output Interfaces

```mermaid
graph LR
    subgraph "Pipeline Outputs"
        RUNSH["scratch/N/run.sh<br/>(Emulation launcher)"]
        IMGRAW["scratch/N/image.raw<br/>(QEMU disk image)"]
        SERIALLOG["scratch/N/qemu.final.serial.log<br/>(Runtime log)"]
        DBENTRIES[("Database entries<br/>(Metadata)")]
    end
    
    subgraph "Analysis Tools"
        SNMPWALK["analyses/snmpwalk.sh<br/>(SNMP analysis)"]
        WEBACCESS["analyses/webAccess.py<br/>(Web interface analysis)"]
        RUNEXPLOITS["analyses/runExploits.py<br/>(Vulnerability testing)"]
        NMAP["nmap<br/>(Network discovery)"]
    end
    
    RUNSH --> SNMPWALK
    RUNSH --> WEBACCESS
    RUNSH --> RUNEXPLOITS
    RUNSH --> NMAP
    
    IMGRAW --> WEBACCESS
    SERIALLOG --> WEBACCESS
    DBENTRIES --> WEBACCESS
```

Sources: [README.md:148-151]()

---

# Page: Architecture Detection and Database Storage

# Architecture Detection and Database Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/getArch.sh](scripts/getArch.sh)
- [scripts/tar2db.py](scripts/tar2db.py)

</details>



This document covers the architecture detection and database storage subsystems of FIRMADYNE's firmware processing pipeline. These components are responsible for identifying the CPU architecture of firmware binaries and storing detailed file metadata in the PostgreSQL database. 

For information about the broader firmware processing workflow and image creation, see [Image Creation and Management](#4.2). For details about system configuration and database setup, see [System Configuration](#3).

## Purpose and Scope

The architecture detection and database storage phase serves two critical functions in the FIRMADYNE pipeline:

1. **Architecture Detection**: Automatically identifies the CPU architecture (ARM, MIPS, x86, etc.) and endianness of firmware binaries to enable proper QEMU emulation
2. **Database Storage**: Extracts and stores comprehensive file metadata from firmware archives in PostgreSQL for later analysis and emulation setup

This phase occurs after firmware extraction but before QEMU image creation, providing essential metadata needed for subsequent emulation steps.

## Architecture Detection Process

### Detection Workflow

The architecture detection process is implemented in `getArch.sh` and follows this workflow:

```mermaid
flowchart TD
    INPUT["Input: firmware.tar.gz"]
    EXTRACT["Extract Binary Files"]
    ANALYZE["Analyze with file command"]
    MAPARCH["Map to Architecture"]
    MAPEND["Map to Endianness"]
    UPDATE["Update Database"]
    CLEANUP["Cleanup Temp Files"]
    
    INPUT --> EXTRACT
    EXTRACT --> ANALYZE
    ANALYZE --> MAPARCH
    MAPARCH --> MAPEND
    MAPEND --> UPDATE
    UPDATE --> CLEANUP
    
    subgraph "Binary Selection"
        BUSYBOX["busybox"]
        SBINFILES["/sbin/* binaries"]
        BINFILES["/bin/* binaries"]
    end
    
    subgraph "Architecture Mapping"
        MIPS["MIPS -> mips"]
        MIPS64["MIPS64 -> mips64"]
        ARM["ARM -> arm"]
        ARM64["ARM64 -> arm64"]
        X86["Intel 80386 -> intel"]
        X64["x86-64 -> intel64"]
        PPC["PowerPC -> ppc"]
    end
    
    subgraph "Endianness Mapping"
        LSB["LSB -> el"]
        MSB["MSB -> eb"]
    end
    
    EXTRACT --> BUSYBOX
    EXTRACT --> SBINFILES
    EXTRACT --> BINFILES
```

**Sources**: [scripts/getArch.sh:1-101]()

### Binary File Selection

The `getArch` function prioritizes specific binary files for architecture analysis:

| File Pattern | Purpose |
|--------------|---------|
| `*/busybox$` | Primary target - commonly present utility |
| `/sbin/[[:alpha:]]+` | System binaries |
| `/bin/[[:alpha:]]+` | User binaries |

The script extracts these files to a temporary directory and analyzes them using the `file` command.

**Sources**: [scripts/getArch.sh:61-69]()

### Architecture and Endianness Detection

The detection logic maps `file` command output to standardized architecture identifiers:

```mermaid
graph LR
    subgraph "File Command Output Analysis"
        FILETYPE["FILETYPE variable"]
        GETARCH["getArch()"]
        GETENDIAN["getEndian()"]
    end
    
    subgraph "Architecture Detection"
        MIPS64_CHECK["grep MIPS64"]
        MIPS_CHECK["grep MIPS"]
        ARM64_CHECK["grep ARM64"]
        ARM_CHECK["grep ARM"]
        INTEL_CHECK["grep Intel 80386"]
        X64_CHECK["grep x86-64"]
        PPC_CHECK["grep PowerPC"]
    end
    
    subgraph "Endianness Detection"
        LSB_CHECK["grep LSB"]
        MSB_CHECK["grep MSB"]
    end
    
    subgraph "Database Update"
        ARCHEND["ARCHEND = ARCH + END"]
        PSQL["psql UPDATE image"]
    end
    
    FILETYPE --> GETARCH
    FILETYPE --> GETENDIAN
    
    GETARCH --> MIPS64_CHECK
    GETARCH --> MIPS_CHECK
    GETARCH --> ARM64_CHECK
    GETARCH --> ARM_CHECK
    GETARCH --> INTEL_CHECK
    GETARCH --> X64_CHECK
    GETARCH --> PPC_CHECK
    
    GETENDIAN --> LSB_CHECK
    GETENDIAN --> MSB_CHECK
    
    GETARCH --> ARCHEND
    GETENDIAN --> ARCHEND
    ARCHEND --> PSQL
```

**Sources**: [scripts/getArch.sh:15-52](), [scripts/getArch.sh:83-89]()

### Database Integration

Upon successful detection, the script updates the PostgreSQL `image` table:

```sql
UPDATE image SET arch = '$ARCHEND' WHERE id = $IID;
```

The `ARCHEND` variable combines architecture and endianness (e.g., `mipsel`, `armeb`).

**Sources**: [scripts/getArch.sh:88]()

## Database Storage Process

### File Metadata Extraction

The `tar2db.py` script extracts comprehensive file metadata from firmware archives and stores it in PostgreSQL:

```mermaid
flowchart TD
    TARFILE["Input: firmware.tar.gz"]
    GETHASHES["getFileHashes()"]
    GETOIDS["getOids()"]
    CREATEOBJ["createObjects()"]
    INSERTOBJ["insertObjectToImage()"]
    COMMIT["Database Commit"]
    
    TARFILE --> GETHASHES
    GETHASHES --> GETOIDS
    GETOIDS --> CREATEOBJ
    CREATEOBJ --> INSERTOBJ
    INSERTOBJ --> COMMIT
    
    subgraph "File Processing"
        REGULAR["Regular Files"]
        SYMLINKS["Symbolic Links"]
        MD5HASH["MD5 Hash Calculation"]
        METADATA["UID/GID/Permissions"]
    end
    
    subgraph "Database Operations"
        OBJECT_TABLE["object table"]
        OBJ_TO_IMG["object_to_image table"]
        HASH_LOOKUP["Hash Lookup"]
        INSERT_NEW["Insert New Objects"]
    end
    
    GETHASHES --> REGULAR
    GETHASHES --> SYMLINKS
    REGULAR --> MD5HASH
    REGULAR --> METADATA
    
    GETOIDS --> HASH_LOOKUP
    CREATEOBJ --> INSERT_NEW
    INSERTOBJ --> OBJECT_TABLE
    INSERTOBJ --> OBJ_TO_IMG
```

**Sources**: [scripts/tar2db.py:11-22](), [scripts/tar2db.py:64-82]()

### Hash-Based Object Management

The system uses MD5 hashes to efficiently manage file objects and avoid duplication:

| Function | Purpose | Database Interaction |
|----------|---------|---------------------|
| `getFileHashes()` | Extract file metadata and calculate MD5 hashes | Read tar archive |
| `getOids()` | Map hashes to existing object IDs | Query `object` table |
| `createObjects()` | Create new object records for missing hashes | Insert into `object` table |
| `insertObjectToImage()` | Link objects to specific firmware images | Insert into `object_to_image` table |

**Sources**: [scripts/tar2db.py:24-41](), [scripts/tar2db.py:43-50](), [scripts/tar2db.py:52-63]()

### File Type Handling

The system processes two types of filesystem entries:

```mermaid
graph TD
    TARENTRY["Tar Archive Entry"]
    ISFILE{"f.isfile()"}
    ISSYM{"f.issym()"}
    
    REGFILE["Regular File Processing"]
    SYMLINK["Symbolic Link Processing"]
    
    REGFILE_DATA["filename, md5hash, uid, gid, mode"]
    SYMLINK_DATA["filename, linkpath"]
    
    TARENTRY --> ISFILE
    TARENTRY --> ISSYM
    
    ISFILE -->|True| REGFILE
    ISSYM -->|True| SYMLINK
    
    REGFILE --> REGFILE_DATA
    SYMLINK --> SYMLINK_DATA
    
    subgraph "Database Storage"
        OBJ_TO_IMG_REG["object_to_image (regular_file=True)"]
        OBJ_TO_IMG_LINK["object_to_image (regular_file=False)"]
    end
    
    REGFILE_DATA --> OBJ_TO_IMG_REG
    SYMLINK_DATA --> OBJ_TO_IMG_LINK
```

**Sources**: [scripts/tar2db.py:15-22](), [scripts/tar2db.py:55-62]()

## Database Schema Integration

### Core Tables

The architecture detection and database storage processes interact with several PostgreSQL tables:

| Table | Columns | Purpose |
|-------|---------|---------|
| `image` | `id`, `arch` | Stores firmware image metadata including detected architecture |
| `object` | `id`, `hash` | Stores unique file objects identified by MD5 hash |
| `object_to_image` | `iid`, `oid`, `filename`, `regular_file`, `uid`, `gid`, `permissions` | Links objects to specific firmware images with filesystem metadata |

### Database Connection

Both scripts connect to PostgreSQL using consistent parameters:

```python
psycopg2.connect(database="firmware", user="firmadyne", 
                password="firmadyne", host="127.0.0.1")
```

**Sources**: [scripts/tar2db.py:65-66]()

## Pipeline Integration

### Processing Sequence

These components operate in a specific sequence within the firmware processing pipeline:

```mermaid
sequenceDiagram
    participant Pipeline as "Processing Pipeline"
    participant GetArch as "getArch.sh"
    participant Tar2DB as "tar2db.py"
    participant Database as "PostgreSQL"
    participant NextStage as "Image Creation"
    
    Pipeline->>GetArch: "firmware.tar.gz"
    GetArch->>GetArch: "Extract binaries"
    GetArch->>GetArch: "Analyze with file command"
    GetArch->>Database: "UPDATE image SET arch"
    GetArch->>Pipeline: "Architecture detected"
    
    Pipeline->>Tar2DB: "firmware.tar.gz, image_id"
    Tar2DB->>Tar2DB: "Extract file metadata"
    Tar2DB->>Tar2DB: "Calculate MD5 hashes"
    Tar2DB->>Database: "INSERT INTO object"
    Tar2DB->>Database: "INSERT INTO object_to_image"
    Tar2DB->>Pipeline: "Metadata stored"
    
    Pipeline->>NextStage: "Architecture + metadata available"
```

**Sources**: [scripts/getArch.sh:1-101](), [scripts/tar2db.py:1-101]()

### Error Handling

Both scripts implement error handling appropriate for pipeline integration:

- `getArch.sh` exits with code 1 if architecture detection fails
- `tar2db.py` relies on database transaction rollback for consistency
- Temporary files are cleaned up regardless of success or failure

**Sources**: [scripts/getArch.sh:100](), [scripts/getArch.sh:90](), [scripts/getArch.sh:98]()

---

# Page: Image Creation and Management

# Image Creation and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/fixImage.sh](scripts/fixImage.sh)
- [scripts/makeImage.sh](scripts/makeImage.sh)
- [scripts/mount.sh](scripts/mount.sh)
- [scripts/umount.sh](scripts/umount.sh)

</details>



This document covers the creation and management of QEMU disk images from extracted firmware data. The image creation process transforms firmware filesystem tarballs into bootable QEMU disk images that can be emulated. This includes filesystem patching, device node creation, and FIRMADYNE integration setup.

For information about firmware extraction and database storage that precedes this step, see [Architecture Detection and Database Storage](#4.1). For network configuration that follows image creation, see [Network Configuration](#4.3).

## Overview

The image creation pipeline converts firmware filesystem tarballs into bootable QEMU disk images through a multi-stage process involving disk image creation, filesystem setup, and runtime patching. The system creates raw disk images with partition tables, extracts firmware contents, and applies necessary patches to make the firmware bootable in QEMU emulation.

```mermaid
flowchart TB
    subgraph "Input"
        IID["Image ID"]
        TARBALL["Firmware Tarball<br/>${TARBALL_DIR}/${IID}.tar.gz"]
        ARCH["Architecture<br/>(armel, mipseb, mipsel)"]
    end
    
    subgraph "Image Creation Process"
        MAKEIMAGE["makeImage.sh<br/>Main Image Creation"]
        QEMUIMG["qemu-img create<br/>Raw Disk Creation"]
        PARTITION["fdisk<br/>Partition Table"]
        KPARTX["kpartx<br/>Device Mapping"]
        MKFS["mkfs.ext2<br/>Filesystem Creation"]
        EXTRACT["tar -xf<br/>Content Extraction"]
        FIXIMAGE["fixImage.sh<br/>Filesystem Patching"]
    end
    
    subgraph "Output"
        DISKIMAGE["QEMU Disk Image<br/>${SCRATCH_DIR}/${IID}/image.raw"]
        MOUNTPOINT["Mount Directory<br/>${SCRATCH_DIR}/${IID}/image"]
    end
    
    IID --> MAKEIMAGE
    TARBALL --> EXTRACT
    ARCH --> MAKEIMAGE
    
    MAKEIMAGE --> QEMUIMG
    QEMUIMG --> PARTITION
    PARTITION --> KPARTX
    KPARTX --> MKFS
    MKFS --> EXTRACT
    EXTRACT --> FIXIMAGE
    FIXIMAGE --> DISKIMAGE
    DISKIMAGE --> MOUNTPOINT
```

**Sources:** [scripts/makeImage.sh:1-130]()

## QEMU Image Creation Process

The `makeImage.sh` script orchestrates the complete image creation workflow. It requires root privileges and takes an image ID as primary input, with optional architecture specification.

### Image Size Calculation

The system dynamically calculates appropriate disk image size based on the firmware tarball size:

```mermaid
flowchart LR
    TARBALL_SIZE["Tarball Size<br/>tar ztvf calculation"]
    MINIMUM["Minimum Size<br/>tarball + 10MB buffer"]
    IMAGE_SIZE["Final Image Size<br/>power of 2, ≥8MB minimum"]
    
    TARBALL_SIZE --> MINIMUM
    MINIMUM --> IMAGE_SIZE
```

The size calculation ensures sufficient space for the firmware plus overhead: [scripts/makeImage.sh:63-70]()

### Disk Image Creation and Partitioning

The process creates a raw QEMU disk image and establishes a basic partition structure:

| Step | Command | Purpose |
|------|---------|---------|
| Image Creation | `qemu-img create -f raw` | Creates raw disk image file |
| Partition Table | `echo -e "o\nn\np\n1\n\n\nw" \| fdisk` | Creates single primary partition |
| Device Mapping | `kpartx -a -s -v` | Maps partitions to device files |
| Filesystem | `mkfs.ext2` | Creates ext2 filesystem on partition |

**Sources:** [scripts/makeImage.sh:72-86]()

### Architecture-Specific Components

The system retrieves architecture-specific binaries and configurations:

```mermaid
graph LR
    ARCH_INPUT["Architecture<br/>(armel/mipseb/mipsel)"]
    CONSOLE["Console Binary<br/>get_console()"]
    LIBNVRAM["NVRAM Library<br/>get_nvram()"]
    FIRMADYNE_DIR["/firmadyne/ Directory<br/>in Image"]
    
    ARCH_INPUT --> CONSOLE
    ARCH_INPUT --> LIBNVRAM
    CONSOLE --> FIRMADYNE_DIR
    LIBNVRAM --> FIRMADYNE_DIR
```

**Sources:** [scripts/makeImage.sh:48-49](), [scripts/makeImage.sh:113-118]()

## Filesystem Patching with fixImage.sh

The `fixImage.sh` script executes within a chroot environment to patch the extracted firmware filesystem for proper emulation. It uses a statically-compiled busybox binary for all operations to ensure compatibility across different firmware architectures.

### Essential System Files Creation

The script creates or modifies critical system files required for Linux operation:

| File | Purpose | Default Content |
|------|---------|-----------------|
| `/etc/TZ` | Timezone configuration | `EST5EDT` |
| `/etc/hosts` | Hostname resolution | `127.0.0.1 localhost` |
| `/etc/passwd` | User accounts | Root user with `/bin/sh` shell |
| `/etc/shadow` | Password hashes | Empty root password |

**Sources:** [scripts/fixImage.sh:36-74]()

### Device Node Creation

When insufficient device nodes exist (fewer than 5), the script creates a comprehensive set of device nodes:

```mermaid
graph TB
    subgraph "Device Categories"
        MEMORY["Memory Devices<br/>/dev/mem, /dev/kmem<br/>/dev/null, /dev/zero"]
        TTY["Terminal Devices<br/>/dev/tty*, /dev/console<br/>/dev/ttyS*"]
        MTD["MTD Devices<br/>/dev/mtd*, /dev/mtdblock*<br/>Flash memory access"]
        EMBEDDED["Embedded Devices<br/>/dev/adsl0, /dev/ppp<br/>/dev/gpio/*"]
    end
    
    DEVICE_CHECK["Device Count Check<br/>find -type b -o -type c"]
    DEVICE_CHECK --> MEMORY
    DEVICE_CHECK --> TTY
    DEVICE_CHECK --> MTD
    DEVICE_CHECK --> EMBEDDED
```

The script creates device nodes with specific major and minor numbers appropriate for embedded systems: [scripts/fixImage.sh:76-171]()

### Vendor-Specific Patches

The system applies patches for specific firmware vendors based on binary analysis:

```mermaid
flowchart TB
    subgraph "Vendor Detection"
        LINKSYS["Linksys Firmware<br/>grep '/dev/gpio/in'"]
        ASUS["ASUS Firmware<br/>grep 'time_zone_x'"]
        NETGEAR["Various Vendors<br/>grep specific strings"]
    end
    
    subgraph "Applied Patches"
        GPIO_FILE["/dev/gpio/in<br/>GPIO state file"]
        NVRAM_OVERRIDE["/firmadyne/libnvram.override/<br/>Default NVRAM values"]
        REBOOT_DISABLE["Remove reboot scripts<br/>Prevent system reset"]
    end
    
    LINKSYS --> GPIO_FILE
    ASUS --> NVRAM_OVERRIDE
    NETGEAR --> NVRAM_OVERRIDE
    GPIO_FILE --> REBOOT_DISABLE
    NVRAM_OVERRIDE --> REBOOT_DISABLE
```

**Sources:** [scripts/fixImage.sh:174-218]()

## Image Mounting and Management

The system provides utilities for mounting and unmounting QEMU images for direct filesystem access during analysis or debugging.

### Mount Operations

The `mount.sh` script establishes device mappings and mounts the image filesystem:

```mermaid
sequenceDiagram
    participant User
    participant mount_sh as "mount.sh"
    participant kpartx as "kpartx"
    participant filesystem as "Filesystem"
    
    User->>mount_sh: "Image ID"
    mount_sh->>kpartx: "kpartx -a -s -v ${IMAGE}"
    kpartx-->>mount_sh: "Device path"
    mount_sh->>mount_sh: "Create mount directory"
    mount_sh->>filesystem: "mount ${DEVICE} ${IMAGE_DIR}"
    mount_sh-->>User: "Mounted at ${IMAGE_DIR}"
```

**Sources:** [scripts/mount.sh:31-45]()

### Unmount Operations

The `umount.sh` script safely dismounts images and cleans up device mappings:

| Step | Command | Purpose |
|------|---------|---------|
| Update mappings | `kpartx -u -s -v` | Refresh partition mappings |
| Unmount filesystem | `umount ${DEVICE}` | Unmount the partition |
| Remove mappings | `kpartx -d` + `losetup -d` + `dmsetup remove` | Clean up device mappings |

**Sources:** [scripts/umount.sh:31-39]()

## Key Configuration Functions

The image management system relies on several configuration functions defined in `firmadyne.config`:

```mermaid
graph TB
    subgraph "Path Generation Functions"
        GET_SCRATCH["get_scratch(IID)<br/>Working directory path"]
        GET_FS["get_fs(IID)<br/>Disk image file path"]
        GET_FS_MOUNT["get_fs_mount(IID)<br/>Mount point path"]
    end
    
    subgraph "Architecture Functions"
        GET_CONSOLE["get_console(ARCH)<br/>Console binary path"]
        GET_NVRAM["get_nvram(ARCH)<br/>NVRAM library path"]
    end
    
    subgraph "Utility Functions"
        GET_DEVICE["get_device(kpartx_output)<br/>Extract device path"]
        CHECK_ROOT["check_root()<br/>Verify root privileges"]
        CHECK_ARCH["check_arch(arch)<br/>Validate architecture"]
    end
    
    GET_SCRATCH --> GET_FS
    GET_FS --> GET_FS_MOUNT
    GET_CONSOLE --> GET_NVRAM
```

**Sources:** [scripts/makeImage.sh:45-49](), [scripts/mount.sh:27-32](), [scripts/umount.sh:27-31]()

## FIRMADYNE Integration Setup

During image creation, the system establishes the FIRMADYNE runtime environment within the firmware image:

| Component | Source | Destination | Purpose |
|-----------|--------|-------------|---------|
| Console binary | `get_console(ARCH)` | `/firmadyne/console` | Architecture-specific console |
| NVRAM library | `get_nvram(ARCH)` | `/firmadyne/libnvram.so` | NVRAM emulation |
| Initialization script | `preInit.sh` | `/firmadyne/preInit.sh` | Boot-time setup |
| TTY device | `mknod` | `/firmadyne/ttyS1` | Serial communication |

The system creates override directories for NVRAM values and establishes the runtime environment necessary for firmware emulation: [scripts/makeImage.sh:100-122]()

**Sources:** [scripts/makeImage.sh:100-122](), [scripts/fixImage.sh:187-216]()

---

# Page: Network Configuration

# Network Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/inferNetwork.sh](scripts/inferNetwork.sh)
- [scripts/makeNetwork.py](scripts/makeNetwork.py)
- [scripts/run-debug.sh](scripts/run-debug.sh)
- [scripts/run.sh](scripts/run.sh)

</details>



This section covers how FIRMADYNE infers network topology from firmware behavior and configures network interfaces for emulation. The system analyzes kernel logs during initial firmware execution to discover network interfaces, then generates TAP device configurations and QEMU network parameters for realistic network emulation.

For information about running the configured emulation, see [Firmware Emulation](#5). For details on the initial image preparation that precedes network configuration, see [Image Creation and Management](#4.2).

## Network Inference Process

FIRMADYNE uses a two-phase approach to network configuration: first inferring the network topology by analyzing firmware behavior, then configuring the host networking components needed for emulation.

```mermaid
sequenceDiagram
    participant User
    participant inferNetwork as "inferNetwork.sh"
    participant FirmwareEmu as "Firmware Emulation"
    participant makeNetwork as "makeNetwork.py"
    participant HostSystem as "Host Network Stack"
    
    User->>inferNetwork: "Start network inference for IID"
    inferNetwork->>FirmwareEmu: "Run firmware for 60 seconds"
    FirmwareEmu->>FirmwareEmu: "Generate kernel logs"
    Note right of FirmwareEmu: "ioctl_SIOCSIFHWADDR<br/>__inet_insert_ifa<br/>br_dev_ioctl logs"
    inferNetwork->>makeNetwork: "Parse logs and generate config"
    makeNetwork->>makeNetwork: "Extract interface info"
    makeNetwork->>HostSystem: "Configure TAP devices"
    makeNetwork->>makeNetwork: "Generate run.sh script"
```

The inference process is initiated by [scripts/inferNetwork.sh:39-44](), which runs the firmware for 60 seconds to capture initialization logs, then invokes `makeNetwork.py` to parse these logs and generate network configuration.

Sources: [scripts/inferNetwork.sh:39-47]()

## Network Discovery Components

The network discovery system analyzes kernel log output to identify network interfaces and their configuration. The main parsing functions extract different aspects of the network topology:

```mermaid
flowchart TD
    LogData["qemu.initial.serial.log"]
    stripTimestamps["stripTimestamps()"]
    
    subgraph "Network Interface Discovery"
        findNonLoInterfaces["findNonLoInterfaces()"]
        findMacChanges["findMacChanges()"]
        findIfacesForBridge["findIfacesForBridge()"]
        findVlanInfoForDev["findVlanInfoForDev()"]
    end
    
    subgraph "Configuration Building"
        buildConfig["buildConfig()"]
        NetworkTuple["(ip, dev, vlan_id, mac)"]
    end
    
    LogData --> stripTimestamps
    stripTimestamps --> findNonLoInterfaces
    stripTimestamps --> findMacChanges
    stripTimestamps --> findIfacesForBridge
    stripTimestamps --> findVlanInfoForDev
    
    findNonLoInterfaces --> buildConfig
    findMacChanges --> buildConfig
    findIfacesForBridge --> buildConfig
    findVlanInfoForDev --> buildConfig
    
    buildConfig --> NetworkTuple
```

### Interface Detection

The `findNonLoInterfaces()` function [scripts/makeNetwork.py:84-102]() searches for `__inet_insert_ifa` log entries that indicate IP address assignment to network interfaces. It filters out loopback addresses (127.x.x.x) and extracts interface names and IP addresses based on the firmware's endianness.

### MAC Address Management

MAC address changes are detected by `findMacChanges()` [scripts/makeNetwork.py:62-81](), which parses `ioctl_SIOCSIFHWADDR` log entries. This handles cases where firmware dynamically sets MAC addresses for network interfaces.

### Bridge Configuration

The `findIfacesForBridge()` function [scripts/makeNetwork.py:104-119]() identifies interfaces that are members of bridge devices by parsing `br_dev_ioctl` and `br_add_if` log entries. This is essential for firmware that uses bridged networking.

### VLAN Support

VLAN configuration is extracted by `findVlanInfoForDev()` [scripts/makeNetwork.py:121-130](), which processes `register_vlan_dev` log entries to identify VLAN IDs associated with network devices.

Sources: [scripts/makeNetwork.py:84-130]()

## TAP Device Management

FIRMADYNE creates TAP devices on the host system to provide network connectivity for emulated firmware. The TAP device configuration is generated as shell script templates that are embedded in the final QEMU run script.

```mermaid
flowchart TD
    NetworkConfig["Network Configuration<br/>(ip, dev, vlan_id, mac)"]
    
    subgraph "TAP Device Setup"
        CreateTAP["tunctl -t tap${IID}_${I}"]
        SetupVLAN["ip link add vlan interface"]
        ConfigureIP["ip addr add host_ip/24"]
        AddRoute["ip route add guest_ip"]
    end
    
    subgraph "TAP Device Cleanup"
        FlushRoute["ip route flush"]
        DeleteVLAN["ip link delete vlan"]
        DeleteTAP["tunctl -d tap${IID}_${I}"]
    end
    
    NetworkConfig --> CreateTAP
    CreateTAP --> SetupVLAN
    SetupVLAN --> ConfigureIP
    ConfigureIP --> AddRoute
    
    AddRoute -.-> FlushRoute
    FlushRoute --> DeleteVLAN
    DeleteVLAN --> DeleteTAP
```

### Host Network Configuration

The `startNetwork()` function [scripts/makeNetwork.py:213-243]() generates shell script commands to:

| Operation | Purpose | Template Variable |
|-----------|---------|------------------|
| Create TAP device | Establish host-side network interface | `TAPDEV_${I}` |
| Configure VLAN | Handle VLAN-tagged traffic | `HOSTNETDEV_${I}` |
| Assign IP address | Enable host-guest communication | Host IP derived from guest IP |
| Add routing | Route traffic to guest network | Route to guest IP via TAP device |

The host IP address is calculated by `getIP()` [scripts/makeNetwork.py:205-211](), which typically decrements the last octet of the guest IP address by 1 (or sets it to 2 if the guest uses .1).

### Network Cleanup

The `stopNetwork()` function [scripts/makeNetwork.py:245-270]() generates corresponding cleanup commands that reverse the setup process, ensuring TAP devices and routing entries are properly removed when emulation ends.

Sources: [scripts/makeNetwork.py:213-270]()

## QEMU Network Integration

The network configuration is integrated into QEMU through architecture-specific network device parameters. The system supports both ARM and MIPS architectures with different network device models.

```mermaid
flowchart TD
    NetworkTuple["(ip, dev, vlan_id, mac)"]
    qemuNetworkConfig["qemuNetworkConfig()"]
    
    subgraph "Architecture Handlers"
        qemuArchNetworkConfig["qemuArchNetworkConfig()"]
        ARMConfig["ARM: virtio-net-device"]
        MIPSConfig["MIPS: e1000"]
    end
    
    subgraph "Network Types"
        TAPNetwork["-netdev tap + TAP device"]
        SocketNetwork["-netdev socket (placeholder)"]
    end
    
    subgraph "QEMU Command"
        QEMUTemplate["QEMUCMDTEMPLATE"]
        RunScript["run.sh"]
    end
    
    NetworkTuple --> qemuNetworkConfig
    qemuNetworkConfig --> qemuArchNetworkConfig
    qemuArchNetworkConfig --> ARMConfig
    qemuArchNetworkConfig --> MIPSConfig
    
    ARMConfig --> TAPNetwork
    ARMConfig --> SocketNetwork
    MIPSConfig --> TAPNetwork
    MIPSConfig --> SocketNetwork
    
    TAPNetwork --> QEMUTemplate
    SocketNetwork --> QEMUTemplate
    QEMUTemplate --> RunScript
```

### Device Model Selection

The `qemuArchNetworkConfig()` function [scripts/makeNetwork.py:136-150]() selects appropriate network device models:

- **ARM**: Uses `virtio-net-device` for better performance with ARM kernels
- **MIPS**: Uses `e1000` Ethernet adapter emulation

For interfaces without detected network configuration, the system creates socket-based network connections as placeholders [scripts/makeNetwork.py:139,141]().

### Interface Mapping

The `qemuNetworkConfig()` function [scripts/makeNetwork.py:152-181]() maps discovered network interfaces to QEMU network device indices. It attempts to match interface numbers (e.g., `eth0` → index 0) but handles mismatches by warning about unmatched interfaces.

Sources: [scripts/makeNetwork.py:136-181]()

## Configuration File Generation

The final step generates an executable shell script that combines network setup, QEMU execution, and cleanup into a single run script.

### QEMU Command Template

The `QEMUCMDTEMPLATE` [scripts/makeNetwork.py:13-54]() defines the structure of the generated run script:

| Section | Purpose | Content |
|---------|---------|---------|
| Configuration loading | Load FIRMADYNE settings | Source `firmadyne.config` |
| Variable setup | Define paths and parameters | Image, kernel, QEMU binary paths |
| Network setup | Configure TAP devices | `START_NET` template expansion |
| Cleanup handler | Ensure proper cleanup | Trap EXIT signal |
| QEMU execution | Run firmware emulation | QEMU command with network parameters |

### Script Generation Process

The `qemuCmd()` function [scripts/makeNetwork.py:272-295]() combines all components:

1. Architecture-specific QEMU parameters (disk interface, environment variables)
2. Network device configuration from `qemuNetworkConfig()`
3. TAP device setup/teardown from `startNetwork()`/`stopNetwork()`
4. Template substitution to create final executable script

The generated script is made executable [scripts/makeNetwork.py:348]() and typically saved as `run.sh` in the scratch directory for the firmware image.

Sources: [scripts/makeNetwork.py:13-54](), [scripts/makeNetwork.py:272-295](), [scripts/makeNetwork.py:341-350]()

---

# Page: Firmware Emulation

# Firmware Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run.armel-debug.sh](scripts/run.armel-debug.sh)
- [scripts/run.mipseb-debug.sh](scripts/run.mipseb-debug.sh)
- [scripts/run.mipseb.sh](scripts/run.mipseb.sh)
- [scripts/run.mipsel-debug.sh](scripts/run.mipsel-debug.sh)
- [scripts/run.mipsel.sh](scripts/run.mipsel.sh)

</details>



This document covers FIRMADYNE's firmware emulation capabilities, which execute processed firmware images in QEMU virtual machines across different CPU architectures. The emulation system provides the runtime environment where extracted and prepared firmware runs for dynamic analysis and testing.

For information about preparing firmware for emulation, see [Firmware Processing Pipeline](#4). For details about network configuration used during emulation, see [Network Configuration](#4.3). For analysis tools that operate on running emulated firmware, see [Analysis and Testing Tools](#6).

## Architecture Support Overview

FIRMADYNE supports firmware emulation across multiple CPU architectures using architecture-specific QEMU emulation scripts. The system provides both standard and debug execution modes for each supported architecture.

```mermaid
graph TB
    subgraph "Emulation Entry Points"
        IID["Image ID Input"]
    end
    
    subgraph "Architecture Detection"
        ARCH_DETECT["get_kernel() function<br/>Architecture Selection"]
    end
    
    subgraph "MIPS Emulation"
        MIPSEL["run.mipsel.sh<br/>qemu-system-mipsel<br/>Malta Machine"]
        MIPSEB["run.mipseb.sh<br/>qemu-system-mips<br/>Malta Machine"]
        MIPSEL_DEBUG["run.mipsel-debug.sh<br/>Debug Mode"]
        MIPSEB_DEBUG["run.mipseb-debug.sh<br/>Debug Mode"]
    end
    
    subgraph "ARM Emulation"
        ARMEL_DEBUG["run.armel-debug.sh<br/>qemu-system-arm<br/>Virt Machine"]
    end
    
    subgraph "QEMU Configuration"
        KERNEL["Kernel Image<br/>get_kernel()"]
        FILESYSTEM["Root Filesystem<br/>get_fs()"]
        WORKDIR["Working Directory<br/>get_scratch()"]
    end
    
    subgraph "Network Infrastructure"
        NET_SOCKETS["Socket Network Devices<br/>Ports 2000-2003"]
        ETH_DEVICES["Ethernet Interfaces<br/>e1000/virtio-net"]
    end
    
    IID --> ARCH_DETECT
    ARCH_DETECT --> MIPSEL
    ARCH_DETECT --> MIPSEB
    ARCH_DETECT --> ARMEL_DEBUG
    
    MIPSEL --> MIPSEL_DEBUG
    MIPSEB --> MIPSEB_DEBUG
    
    KERNEL --> MIPSEL
    KERNEL --> MIPSEB
    KERNEL --> ARMEL_DEBUG
    
    FILESYSTEM --> MIPSEL
    FILESYSTEM --> MIPSEB  
    FILESYSTEM --> ARMEL_DEBUG
    
    WORKDIR --> MIPSEL
    WORKDIR --> MIPSEB
    WORKDIR --> ARMEL_DEBUG
    
    NET_SOCKETS --> ETH_DEVICES
    ETH_DEVICES --> MIPSEL
    ETH_DEVICES --> MIPSEB
    ETH_DEVICES --> ARMEL_DEBUG
```

**Sources:** [scripts/run.mipsel.sh:1-26](), [scripts/run.mipseb.sh:1-26](), [scripts/run.armel-debug.sh:1-26]()

## Emulation Script Structure

All emulation scripts follow a standardized structure for configuration loading, parameter validation, and QEMU execution. The scripts use helper functions from `firmadyne.config` to resolve file paths and system configuration.

### Configuration Loading

Each script loads the FIRMADYNE configuration using a hierarchical search pattern:

```mermaid
flowchart TD
    START["Script Execution"] --> CHECK_LOCAL{"./firmadyne.config<br/>exists?"}
    CHECK_LOCAL -->|Yes| LOAD_LOCAL["source ./firmadyne.config"]
    CHECK_LOCAL -->|No| CHECK_PARENT{"../firmadyne.config<br/>exists?"}
    CHECK_PARENT -->|Yes| LOAD_PARENT["source ../firmadyne.config"]
    CHECK_PARENT -->|No| ERROR["Error: Could not find<br/>'firmadyne.config'!<br/>exit 1"]
    LOAD_LOCAL --> VALIDATE
    LOAD_PARENT --> VALIDATE
    VALIDATE["check_number $1<br/>Validate Image ID"]
    VALIDATE --> RESOLVE["get_scratch(), get_fs(),<br/>get_kernel() Resolution"]
    RESOLVE --> QEMU_EXEC["QEMU System Execution"]
```

**Sources:** [scripts/run.mipsel.sh:6-18](), [scripts/run.mipseb.sh:6-18](), [scripts/run.armel-debug.sh:6-18]()

### Resource Resolution

The scripts use configuration helper functions to resolve runtime resources:

| Function | Purpose | Usage |
|----------|---------|-------|
| `get_scratch ${IID}` | Working directory for image ID | Serial logs, temporary files |
| `get_fs ${IID}` | Filesystem image path | QEMU disk image |
| `get_kernel "arch"` | Architecture kernel path | QEMU kernel parameter |
| `check_number $1` | Parameter validation | Image ID validation |

**Sources:** [scripts/run.mipsel.sh:21-23](), [scripts/run.mipseb.sh:21-23](), [scripts/run.armel-debug.sh:21-23]()

## QEMU Configuration Parameters

The emulation system configures QEMU with architecture-specific parameters optimized for firmware analysis and network connectivity.

### MIPS Emulation Configuration

MIPS emulation uses the Malta machine type with IDE storage and e1000 network devices:

```mermaid
graph LR
    subgraph "MIPS QEMU Parameters"
        MEMORY["-m 256<br/>256MB RAM"]
        MACHINE["-M malta<br/>Malta Board"]
        KERNEL_PARAM["-kernel ${KERNEL}<br/>Linux Kernel"]
        STORAGE["-drive if=ide,format=raw<br/>IDE Storage Interface"]
        APPEND["Kernel Command Line<br/>firmadyne.syscall=1<br/>root=/dev/sda1<br/>rdinit=/firmadyne/preInit.sh"]
    end
    
    subgraph "Network Configuration"
        NET0["-netdev socket,id=s0,listen=:2000<br/>-device e1000,netdev=s0"]
        NET1["-netdev socket,id=s1,listen=:2001<br/>-device e1000,netdev=s1"]
        NET2["-netdev socket,id=s2,listen=:2002<br/>-device e1000,netdev=s2"]
        NET3["-netdev socket,id=s3,listen=:2003<br/>-device e1000,netdev=s3"]
    end
    
    subgraph "Control Interfaces"
        SERIAL_LOG["-serial file:${WORK_DIR}/<br/>qemu.initial.serial.log"]
        SERIAL_UNIX["-serial unix:/tmp/qemu.${IID}.S1<br/>server,nowait"]
        MONITOR["-monitor unix:/tmp/qemu.${IID}<br/>server,nowait"]
    end
```

**Sources:** [scripts/run.mipsel.sh:25](), [scripts/run.mipseb.sh:25]()

### ARM Emulation Configuration  

ARM emulation uses the virt machine type with virtio devices for improved performance:

```mermaid
graph LR
    subgraph "ARM QEMU Parameters"
        MEMORY["-m 256<br/>256MB RAM"]
        MACHINE["-M virt<br/>ARM Virt Board"]
        KERNEL_PARAM["-kernel ${KERNEL}<br/>Linux Kernel"]
        STORAGE["-drive if=none,format=raw<br/>-device virtio-blk-device"]
        APPEND["Kernel Command Line<br/>firmadyne.syscall=0<br/>root=/dev/vda1<br/>rdinit=/firmadyne/preInit.sh"]
    end
    
    subgraph "Virtio Network Devices"
        VNET1["-device virtio-net-device,netdev=net1<br/>-netdev socket,listen=:2000,id=net1"]
        VNET2["-device virtio-net-device,netdev=net2<br/>-netdev socket,listen=:2001,id=net2"]
        VNET3["-device virtio-net-device,netdev=net3<br/>-netdev socket,listen=:2002,id=net3"]  
        VNET4["-device virtio-net-device,netdev=net4<br/>-netdev socket,listen=:2003,id=net4"]
    end
```

**Sources:** [scripts/run.armel-debug.sh:25]()

## Network Device Configuration

FIRMADYNE emulation provides four network interfaces per virtual machine, implemented using QEMU socket networking. Each interface listens on consecutive ports starting from 2000.

### Network Interface Mapping

| Interface | Port | Device Type | Purpose |
|-----------|------|-------------|---------|
| eth0 | 2000 | e1000/virtio-net | Primary network interface |
| eth1 | 2001 | e1000/virtio-net | Secondary network interface |
| eth2 | 2002 | e1000/virtio-net | Additional network interface |
| eth3 | 2003 | e1000/virtio-net | Additional network interface |

The socket-based networking allows external tools to connect to emulated firmware network services by establishing socket connections to the corresponding ports.

**Sources:** [scripts/run.mipsel.sh:25](), [scripts/run.mipseb.sh:25](), [scripts/run.armel-debug.sh:25]()

## Debug vs Production Modes

FIRMADYNE provides separate debug scripts with enhanced logging and different syscall interception settings for debugging firmware emulation issues.

### Key Differences

| Aspect | Production Mode | Debug Mode |
|--------|----------------|------------|
| Display | `-display none` | `-nographic` |
| Syscall Interception | `firmadyne.syscall=1` | `firmadyne.syscall=0` |
| Network Implementation | netdev socket | net nic/socket (MIPS) |
| Additional Logging | Standard kernel messages | `user_debug=31` (ARM) |

### Debug Mode Network Configuration

Debug scripts use different network device configurations:

```mermaid
graph TB
    subgraph "MIPS Debug Networking"
        MIPS_NET0["-net nic,vlan=0<br/>-net socket,vlan=0,listen=:2000"]
        MIPS_NET1["-net nic,vlan=1<br/>-net socket,vlan=1,listen=:2001"]
        MIPS_NET2["-net nic,vlan=2<br/>-net socket,vlan=2,listen=:2002"]
        MIPS_NET3["-net nic,vlan=3<br/>-net socket,vlan=3,listen=:2003"]
    end
    
    subgraph "ARM Debug Networking"
        ARM_NET["Same as production:<br/>virtio-net-device configuration"]
    end
```

**Sources:** [scripts/run.mipseb-debug.sh:25](), [scripts/run.mipsel-debug.sh:25](), [scripts/run.armel-debug.sh:25]()

## Control and Monitoring Interfaces

Emulated firmware instances provide multiple interfaces for monitoring and control during execution.

### Serial Console Access

Each emulated instance creates serial console endpoints for system monitoring:

- **Initial Boot Log**: `${WORK_DIR}/qemu.initial.serial.log` - Captures initial boot sequence
- **Runtime Console**: `unix:/tmp/qemu.${IID}.S1` - Interactive serial console access

### QEMU Monitor Interface  

The QEMU monitor provides low-level virtual machine control:

- **Monitor Socket**: `unix:/tmp/qemu.${IID}` - QEMU monitor commands for VM control

These interfaces enable external tools to monitor firmware boot progress, interact with firmware consoles, and control virtual machine execution state.

**Sources:** [scripts/run.mipsel.sh:25](), [scripts/run.mipseb.sh:25]()

## Kernel Command Line Parameters

The emulation system configures firmware kernels with specific command line parameters to enable FIRMADYNE functionality:

### Core Parameters

| Parameter | Purpose |
|-----------|---------|
| `firmadyne.syscall=0/1` | Enable/disable syscall interception |
| `root=/dev/sda1` (MIPS) or `/dev/vda1` (ARM) | Root filesystem device |
| `console=ttyS0` | Serial console configuration |
| `rdinit=/firmadyne/preInit.sh` | Custom initialization script |
| `rw` | Mount root filesystem read-write |
| `debug ignore_loglevel` | Enable debug logging |
| `print-fatal-signals=1` | Print fatal signal information |

### NAND Simulation

All architectures configure NAND flash simulation: `nandsim.parts=64,64,64,64,64,64,64,64,64,64`

This provides ten 64MB NAND partitions for firmware that expects NAND flash storage.

**Sources:** [scripts/run.mipsel.sh:25](), [scripts/run.mipseb.sh:25](), [scripts/run.armel-debug.sh:25]()

---

# Page: Analysis and Testing Tools

# Analysis and Testing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyses/README.md](analyses/README.md)
- [analyses/nmap.sh](analyses/nmap.sh)
- [analyses/runExploits.py](analyses/runExploits.py)
- [analyses/snmpwalk.sh](analyses/snmpwalk.sh)
- [analyses/webAccess.py](analyses/webAccess.py)

</details>



This document covers FIRMADYNE's analysis and testing capabilities that operate on emulated firmware instances. These tools perform vulnerability testing, web interface analysis, and network reconnaissance against running firmware to identify security issues and gather intelligence. For information about the firmware emulation environment these tools target, see [Firmware Emulation](#5).

## Analysis Framework Overview

FIRMADYNE provides multiple categories of analysis tools that work together to comprehensively test emulated firmware:

- **Vulnerability Testing**: Automated exploitation using known CVEs and custom exploits
- **Web Interface Analysis**: Discovery and accessibility testing of web-based management interfaces  
- **Network Analysis**: Port scanning, service enumeration, and protocol-specific testing
- **SNMP Analysis**: Community string testing and MIB traversal

### Analysis Tool Integration Architecture

```mermaid
graph TB
    subgraph "Emulated Firmware Environment"
        QEMU["QEMU Instance"]
        NETWORK["Network Stack"]
        WEB["Web Services"]
        SNMP["SNMP Services"]
    end
    
    subgraph "Analysis Tools"
        EXPLOITS["runExploits.py"]
        WEBACCESS["webAccess.py"]
        NMAP["nmap.sh"]
        SNMPWALK["snmpwalk.sh"]
    end
    
    subgraph "Infrastructure"
        DB[("PostgreSQL<br/>firmware database")]
        WORKDIR["Scratch Directory<br/>${IID}"]
        RUNSH["run.sh<br/>Target IP Config"]
    end
    
    subgraph "External Tools"
        MSF["Metasploit Framework<br/>msfconsole"]
        NMAPTOOL["nmap binary"]
        CURL["curl/HTTP clients"]
    end
    
    QEMU --> NETWORK
    NETWORK --> WEB
    NETWORK --> SNMP
    
    EXPLOITS --> WEB
    EXPLOITS --> MSF
    EXPLOITS --> CURL
    WEBACCESS --> WEB
    WEBACCESS --> DB
    NMAP --> NETWORK
    NMAP --> NMAPTOOL
    SNMPWALK --> SNMP
    
    WORKDIR --> RUNSH
    RUNSH --> NMAP
    RUNSH --> EXPLOITS
    
    DB --> WEBACCESS
```

Sources: [analyses/runExploits.py:1-190](), [analyses/webAccess.py:1-77](), [analyses/nmap.sh:1-54](), [analyses/snmpwalk.sh:1-9]()

## Vulnerability Testing Framework

The `runExploits.py` script provides automated vulnerability testing against emulated firmware using two distinct exploit categories: shell-based exploits and Metasploit exploits.

### Exploit Categories and Execution

| Exploit Type | Count | Execution Method | Verification |
|--------------|-------|------------------|--------------|
| Shell Exploits | 14 | Direct subprocess calls | Output pattern matching |
| Metasploit Exploits | 60+ | msfconsole script generation | Metasploit return codes |

### Shell Exploit Architecture

```mermaid
graph LR
    subgraph "SHELL_EXPLOITS Dictionary"
        E200["200: CVE-2016-1555<br/>boardData102.php"]
        E201["201: CVE-2016-1555<br/>boardData103.php"] 
        E202["202: ROM-0 Attack<br/>zynos vulnerability"]
        E203["203: CVE-2016-1558<br/>dlink_uid overflow"]
        E207["207: CVE-2016-1556<br/>getBoardConfig.php"]
        E209["209: CVE-2016-1559<br/>SNMP enum"]
    end
    
    subgraph "Execution Flow"
        SHELLCMD["exploit_shell()"]
        SUBPROCESS["subprocess.call()"]
        VERIFY["Verification Command"]
        LOGFILE["Output Log File"]
    end
    
    E200 --> SHELLCMD
    E201 --> SHELLCMD
    E202 --> SHELLCMD
    E203 --> SHELLCMD
    E207 --> SHELLCMD
    E209 --> SHELLCMD
    
    SHELLCMD --> SUBPROCESS
    SUBPROCESS --> VERIFY
    VERIFY --> LOGFILE
```

The shell exploit execution follows this pattern from [analyses/runExploits.py:121-138]():

1. **Command Execution**: Each exploit entry contains a curl or snmpwalk command template
2. **Target Substitution**: The `%(target)s` placeholder is replaced with the actual IP address
3. **Verification**: A second command verifies successful exploitation by checking for specific output patterns
4. **Logging**: Results are written to individual log files with return codes

### Metasploit Integration

```mermaid
sequenceDiagram
    participant Main as "process()"
    participant MSF as "exploit_metasploit()"
    participant Script as "script.rc"
    participant Console as "msfconsole"
    
    Main->>MSF: Generate exploit commands
    MSF->>Script: Write script.rc
    Note over Script: setg RHOST target<br/>use exploit/module<br/>exploit -z<br/>sessions -K
    Main->>Console: msfconsole -qnr script.rc
    Console->>Main: Execution results
```

The Metasploit integration in [analyses/runExploits.py:116-119]() and [analyses/runExploits.py:154-169]() generates a resource script that:

- Sets global RHOST/RHOSTS variables
- Loads each exploit module sequentially  
- Attempts exploitation with background execution (`-z` flag)
- Kills all sessions and logs output

### CVE Mapping and Vulnerability Categories

The exploit database includes vulnerabilities across multiple categories:

**Command Injection (CVE-2016-1555)**:
- Exploits 200, 201, 204, 205, 206 target various board data PHP scripts
- Inject shell commands through `macAddress` parameter

**Buffer Overflow Vulnerabilities**:
- CVE-2016-1558: D-Link authentication bypass via cookie overflow
- Multiple Metasploit modules for stack-based overflows

**Information Disclosure**:
- CVE-2016-1556: Configuration exposure via `getBoardConfig.php`
- CVE-2016-1559: SNMP enumeration vulnerabilities

Sources: [analyses/runExploits.py:8-25](), [analyses/runExploits.py:27-99](), [analyses/README.md:8-14]()

## Web Interface Analysis

The `webAccess.py` tool discovers and tests accessibility of web-based management interfaces by correlating filesystem contents with HTTP accessibility.

### Web Analysis Workflow

```mermaid
graph TD
    subgraph "Database Query Phase"
        DB[("PostgreSQL<br/>object_to_image")]
        QUERY["SELECT filename WHERE<br/>filename LIKE '%/www/%'"]
        FILES["File List"]
    end
    
    subgraph "HTTP Testing Phase"
        FILTER["Extension Filter<br/>.htm, .html, .cgi, .asp, .php, etc."]
        URLGEN["URL Generation<br/>http://target_ip/path"]
        HTTPREQ["urllib.request.urlopen()"]
        ANALYSIS["Response Analysis"]
    end
    
    subgraph "Result Categories"
        ACCESSIBLE["Accessible Files"]
        REDIRECTS["Redirects<br/>(location.href detection)"]
        ERRORS["HTTP Errors<br/>Timeouts, 404s"]
    end
    
    DB --> QUERY
    QUERY --> FILES
    FILES --> FILTER
    FILTER --> URLGEN
    URLGEN --> HTTPREQ
    HTTPREQ --> ANALYSIS
    ANALYSIS --> ACCESSIBLE
    ANALYSIS --> REDIRECTS
    ANALYSIS --> ERRORS
```

### Database Integration

The tool queries the PostgreSQL database using the connection parameters from [analyses/webAccess.py:25-26]():

```python
db = psycopg2.connect(database="firmware", user="firmadyne", 
                      password="firmadyne", host=cmd.sql)
```

The query in [analyses/webAccess.py:31-33]() retrieves files matching the web directory pattern:

```sql
SELECT filename FROM object_to_image 
WHERE iid=%s AND filename LIKE %/www/%
```

### Response Classification

The tool categorizes HTTP responses based on content analysis in [analyses/webAccess.py:55-59]():

- **Accessible**: Successful HTTP 200 responses without redirects
- **Redirects**: Responses containing `location.href` or `window.location` JavaScript  
- **Errors**: HTTP errors, timeouts, or connection failures

Sources: [analyses/webAccess.py:1-77](), [analyses/webAccess.py:31-42](), [analyses/webAccess.py:44-74]()

## Network Analysis Tools

FIRMADYNE includes network reconnaissance tools for port scanning and SNMP enumeration against emulated firmware instances.

### Network Scanning with nmap

The `nmap.sh` script performs automated port scanning by extracting target information from the emulation environment:

### Target IP Resolution Process

```mermaid
graph LR
    subgraph "IP Resolution"
        WORKDIR["Scratch Directory<br/>${IID}"]
        RUNSH["run.sh"]
        GREP["grep GUESTIP="]
        TARGETIP["Target IP Address"]
    end
    
    subgraph "Nmap Execution"
        NMAPBIN["nmap binary"]
        OPTS["-v -n -sSV<br/>Verbose, No DNS, Service Detection"]
        OUTPUT["nmap-basic-tcp.*<br/>Multiple formats"]
    end
    
    WORKDIR --> RUNSH
    RUNSH --> GREP
    GREP --> TARGETIP
    TARGETIP --> NMAPBIN
    NMAPBIN --> OPTS
    OPTS --> OUTPUT
```

The script extracts the target IP from [analyses/nmap.sh:40]():
```bash
TARGET_IP=`grep "GUESTIP=" "${WORK_DIR}"/run.sh | cut -d= -f2`
```

And executes nmap with comprehensive output formats in [analyses/nmap.sh:49]():
```bash
sudo nmap ${NMAP_OPTS} "${TARGET_IP}" -oA "$WORK_DIR"nmap-basic-tcp
```

### SNMP Enumeration

The `snmpwalk.sh` tool performs SNMP community string testing using default credentials:

```mermaid
graph LR
    subgraph "SNMP Testing"
        TARGET["Target IP"]
        PUBLIC["snmpwalk -v2c -c public"]
        PRIVATE["snmpwalk -v2c -c private"] 
        PUBLICTXT["snmp.public.txt"]
        PRIVATETXT["snmp.private.txt"]
    end
    
    TARGET --> PUBLIC
    TARGET --> PRIVATE
    PUBLIC --> PUBLICTXT
    PRIVATE --> PRIVATETXT
```

The tool tests both standard community strings in [analyses/snmpwalk.sh:5-6]():
- `public`: Standard read-only community
- `private`: Standard read-write community

Both queries traverse the entire MIB tree using the `.iso` OID root.

Sources: [analyses/nmap.sh:1-54](), [analyses/nmap.sh:20-49](), [analyses/snmpwalk.sh:1-9]()

## Analysis Tool Integration

The analysis tools integrate with FIRMADYNE's emulation environment through standardized interfaces and shared configuration.

### Emulation Environment Integration

```mermaid
graph TB
    subgraph "Emulation Environment"
        QEMU["QEMU Emulated Firmware"]
        NETIF["Network Interface<br/>br0, tap devices"]
        SERVICES["Running Services<br/>HTTP, SNMP, etc."]
    end
    
    subgraph "Configuration Layer"
        WORKDIR["Work Directory<br/>${SCRATCH}/${IID}"]
        RUNSH["run.sh<br/>GUESTIP configuration"]
        CONFIG["firmadyne.config<br/>Global settings"]
    end
    
    subgraph "Analysis Execution"
        MANUAL["Manual Analysis<br/>./runExploits.py -t IP"]
        AUTOMATED["Automated Pipeline<br/>Batch processing"]
        LOGGING["Log Management<br/>Individual exploit logs"]
    end
    
    QEMU --> NETIF
    NETIF --> SERVICES
    WORKDIR --> RUNSH
    CONFIG --> WORKDIR
    
    RUNSH --> MANUAL
    RUNSH --> AUTOMATED
    SERVICES --> MANUAL
    SERVICES --> AUTOMATED
    
    MANUAL --> LOGGING
    AUTOMATED --> LOGGING
```

### Output Management

Analysis tools produce structured output for further processing:

| Tool | Output Format | Location | Content |
|------|---------------|----------|---------|
| `runExploits.py` | Individual log files | `${output}.${exploit_id}.log` | Command output, return codes |
| `webAccess.py` | Text file | User-specified | Accessible URL list |
| `nmap.sh` | Multiple formats | `${WORK_DIR}nmap-basic-tcp.*` | XML, nmap, gnmap formats |
| `snmpwalk.sh` | Text files | `snmp.public.txt`, `snmp.private.txt` | SNMP walk output |

The analysis framework provides comprehensive security testing capabilities for emulated firmware, enabling researchers to identify vulnerabilities, map attack surfaces, and assess the security posture of IoT devices at scale.

Sources: [analyses/runExploits.py:140-186](), [analyses/webAccess.py:71-74](), [analyses/nmap.sh:49-52](), [analyses/README.md:1-11]()

---

# Page: Vulnerability Testing

# Vulnerability Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyses/README.md](analyses/README.md)
- [analyses/metasploit/linksys_tmunblock_admin_reset_bof.rb](analyses/metasploit/linksys_tmunblock_admin_reset_bof.rb)
- [analyses/runExploits.py](analyses/runExploits.py)

</details>



This document covers FIRMADYNE's vulnerability testing capabilities for emulated firmware. The vulnerability testing system automatically executes known exploits against running firmware instances to identify security vulnerabilities. For general analysis tools and web-specific testing, see [Analysis and Testing Tools](#6).

## Purpose and Scope

The vulnerability testing system in FIRMADYNE provides automated security assessment of emulated firmware by executing a comprehensive database of known exploits. The system tests for both publicly documented vulnerabilities and previously unknown vulnerabilities discovered by the FIRMADYNE research team. This includes 60 known vulnerabilities from the Metasploit framework and 14 previously unknown vulnerabilities that have been assigned CVE identifiers.

## Vulnerability Testing Architecture

The vulnerability testing system is implemented primarily through the `runExploits.py` script, which orchestrates the execution of different types of exploits against target firmware instances.

### Exploit Testing Workflow

```mermaid
graph TD
    START["runExploits.py main()"] --> PARSE["Parse command line arguments"]
    PARSE --> TARGET["Set target IP address (-t)"]
    PARSE --> EXPLOITS["Select exploits (-e)"]
    PARSE --> OUTPUT["Configure output logging (-o)"]
    
    EXPLOITS --> ALL_EXPLOITS["All exploits (-e x)"]
    EXPLOITS --> SPECIFIC["Specific exploits (-e 200,201,...)"]
    
    ALL_EXPLOITS --> COMBINE["Combine SHELL_EXPLOITS + METASPLOIT_EXPLOITS"]
    SPECIFIC --> FILTER["Filter selected exploit IDs"]
    
    COMBINE --> PROCESS["process() function"]
    FILTER --> PROCESS
    
    PROCESS --> SHELL_CHECK{"Is exploit in SHELL_EXPLOITS?"}
    PROCESS --> META_CHECK{"Is exploit in METASPLOIT_EXPLOITS?"}
    
    SHELL_CHECK -->|Yes| SHELL_EXEC["exploit_shell()"]
    META_CHECK -->|Yes| META_SCRIPT["exploit_metasploit()"]
    
    SHELL_EXEC --> CURL_SNMP["Execute curl/snmpwalk commands"]
    SHELL_EXEC --> VERIFY["Run verification command"]
    
    META_SCRIPT --> SCRIPT_RC["Append to script.rc"]
    SCRIPT_RC --> MSF_EXEC["Execute msfconsole -qnr script.rc"]
    
    CURL_SNMP --> LOG_SHELL["Log results to file"]
    VERIFY --> LOG_SHELL
    MSF_EXEC --> LOG_META["Log metasploit results"]
```

Sources: [analyses/runExploits.py:171-189](), [analyses/runExploits.py:140-170]()

### Exploit Classification System

The vulnerability testing system categorizes exploits into two primary types based on their execution mechanism:

```mermaid
graph TB
    subgraph "SHELL_EXPLOITS Dictionary"
        SHELL_200["200: CVE-2016-1555<br/>boardData102.php POST"]
        SHELL_201["201: CVE-2016-1555<br/>boardData103.php POST"]
        SHELL_202["202: ROM-0 Attack<br/>Direct ROM access"]
        SHELL_203["203: CVE-2016-1558<br/>Buffer overflow via cookie"]
        SHELL_207["207: CVE-2016-1556<br/>getBoardConfig.php"]
        SHELL_209["209: CVE-2016-1559<br/>SNMP community string"]
        SHELL_MORE["...more SHELL exploits"]
    end
    
    subgraph "METASPLOIT_EXPLOITS Dictionary"
        META_0["0: airties_login_cgi_bof"]
        META_1["1: belkin_login_bof"]
        META_2["2: ddwrt_cgibin_exec"]
        META_3["3: dlink_authentication_cgi_bof"]
        META_16["16: fritzbox_echo_exec"]
        META_MORE["...60+ Metasploit modules"]
    end
    
    subgraph "Execution Methods"
        CURL_CMD["curl commands with<br/>HTTP POST/GET requests"]
        SNMP_CMD["snmpwalk commands<br/>for SNMP vulnerabilities"]
        MSF_FRAMEWORK["Metasploit Framework<br/>automated exploit execution"]
    end
    
    SHELL_200 --> CURL_CMD
    SHELL_201 --> CURL_CMD
    SHELL_207 --> CURL_CMD
    SHELL_209 --> SNMP_CMD
    
    META_0 --> MSF_FRAMEWORK
    META_1 --> MSF_FRAMEWORK
    META_2 --> MSF_FRAMEWORK
    META_16 --> MSF_FRAMEWORK
```

Sources: [analyses/runExploits.py:8-25](), [analyses/runExploits.py:27-99]()

## Exploit Types and Implementation

### Shell-Based Exploits

Shell exploits are implemented as tuples containing a command string and an optional verification command. These exploits primarily use `curl` for HTTP-based attacks and `snmpwalk` for SNMP-based attacks.

| Exploit ID | CVE | Target | Command Type | Verification Method |
|------------|-----|---------|--------------|-------------------|
| 200-201, 204-206 | CVE-2016-1555 | Netgear devices | curl POST | grep qemu.serial |
| 202 | N/A | ZynOS ROM-0 | curl GET | None |
| 203 | CVE-2016-1558 | D-Link devices | curl with long cookie | grep BadVA |
| 207 | CVE-2016-1556 | Netgear devices | curl GET | grep credentials |
| 209-210 | CVE-2016-1559 | D-Link devices | snmpwalk | grep OID patterns |
| 211-214 | CVE-2016-1557 | Netgear devices | snmpwalk | None |

The `exploit_shell()` function executes these commands using `subprocess.call()` and captures output to log files for analysis.

Sources: [analyses/runExploits.py:121-138](), [analyses/README.md:8-14]()

### Metasploit Framework Exploits

Metasploit exploits are integrated through the generation of resource scripts (`script.rc`) that configure and execute multiple Metasploit modules in sequence. The system supports exploits targeting:

- **HTTP service vulnerabilities**: Buffer overflows, command injection, authentication bypasses
- **UPnP service vulnerabilities**: SOAP processing flaws, SSDP overflows  
- **Network service vulnerabilities**: DHCP, DNS, SSL/TLS implementation flaws
- **Device-specific backdoors**: Vendor-specific authentication bypasses

The `exploit_metasploit()` function generates Metasploit commands with proper target configuration and session management.

Sources: [analyses/runExploits.py:116-119](), [analyses/runExploits.py:154-169]()

## Running Vulnerability Tests

### Command Line Interface

The `runExploits.py` script accepts the following parameters:

- `-t <target>`: Target IP address of the emulated firmware
- `-e <exploits>`: Comma-separated list of exploit IDs, or 'x' for all exploits
- `-o <prefix>`: Output file prefix for logging results

### Execution Workflow

```mermaid
sequenceDiagram
    participant User
    participant runExploits as "runExploits.py"
    participant Shell as "Shell Commands"
    participant MSF as "Metasploit Framework"
    participant Target as "Emulated Firmware"
    
    User->>runExploits: python runExploits.py -t 192.168.1.1 -e x -o results
    runExploits->>runExploits: Parse SHELL_EXPLOITS and METASPLOIT_EXPLOITS
    
    loop For each shell exploit
        runExploits->>Shell: subprocess.call(curl/snmpwalk command)
        Shell->>Target: HTTP/SNMP request
        Target-->>Shell: Response
        Shell->>runExploits: Command execution result
        runExploits->>runExploits: Run verification command if present
    end
    
    runExploits->>runExploits: Generate script.rc for Metasploit
    runExploits->>MSF: msfconsole -qnr script.rc
    
    loop For each Metasploit exploit
        MSF->>Target: Exploit attempt
        Target-->>MSF: Response/Session
        MSF->>MSF: Log results to spool file
    end
    
    MSF->>runExploits: Execution complete
    runExploits-->>User: All exploits completed
```

Sources: [analyses/runExploits.py:140-170](), [analyses/runExploits.py:171-189]()

### Output and Logging

The system generates detailed logs for each exploit attempt:

- **Shell exploit logs**: Individual `.log` files containing command output and return codes
- **Metasploit logs**: Centralized log file containing all Metasploit module execution results
- **Verification results**: Success/failure status based on pattern matching in output

The `smart_open()` context manager handles output redirection, defaulting to stdout when no output file is specified.

Sources: [analyses/runExploits.py:102-114](), [analyses/runExploits.py:124-138]()

## Vulnerability Database Structure

### CVE Mapping and Attribution

The vulnerability database includes comprehensive tracking of discovered vulnerabilities:

| CVE Identifier | Affected Vendors | Exploit IDs | Vulnerability Type |
|----------------|------------------|-------------|-------------------|
| CVE-2016-1555 | Netgear | 200, 201, 204, 205, 206 | Command injection via boardData*.php |
| CVE-2016-1556 | Netgear | 207 | Information disclosure via getBoardConfig.php |
| CVE-2016-1557 | Netgear | 211, 212, 213, 214 | SNMP information disclosure |
| CVE-2016-1558 | D-Link | 203 | Buffer overflow via cookie header |
| CVE-2016-1559 | D-Link | 209, 210 | SNMP community string disclosure |

### Vendor-Specific Testing Coverage

The system provides extensive coverage for major firmware vendors:

- **D-Link**: 21 device models with buffer overflow and information disclosure tests
- **Netgear**: 25+ access point models with command injection and SNMP tests  
- **Linksys**: Multiple router models with authentication bypass and command execution
- **Generic vulnerabilities**: UPnP, SNMP, SSL/TLS, and web server implementation flaws

Sources: [analyses/README.md:15-106](), [analyses/runExploits.py:8-25]()

### Custom Metasploit Modules

FIRMADYNE includes custom Metasploit modules for previously unknown vulnerabilities. For example, the `linksys_tmunblock_admin_reset_bof.rb` module demonstrates a stack buffer overflow in the WRT120N router that temporarily resets the admin password.

The module implements ROP chain exploitation with precise memory address targeting and includes validation through login attempt verification.

Sources: [analyses/metasploit/linksys_tmunblock_admin_reset_bof.rb:1-99]()

---

# Page: System Management

# System Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [download.sh](download.sh)
- [scripts/delete.sh](scripts/delete.sh)

</details>



## Purpose and Scope

This document covers the management of FIRMADYNE system instances, including binary dependency management, project cleanup procedures, and system maintenance operations. System management encompasses the lifecycle operations that occur before and after the core firmware analysis workflow.

For information about the firmware processing pipeline itself, see [Firmware Processing Pipeline](#4). For emulation runtime management, see [Firmware Emulation](#5).

## Binary Management

FIRMADYNE requires several binary dependencies for proper operation across different architectures. The system provides automated binary acquisition through the `download.sh` script.

### Binary Dependencies

The system downloads the following components:

| Component | Architecture | Purpose |
|-----------|-------------|---------|
| Kernel 2.6 | MIPS (LE/BE) | MIPS firmware emulation |
| Kernel 4.1 | ARM (LE) | ARM firmware emulation |
| Console | ARM/MIPS | System console access |
| libnvram | ARM/MIPS | NVRAM emulation library |

### Download Process

The `download` function in [download.sh:5-7]() uses `wget` to retrieve binaries with resume capability:

```bash
download(){
 wget -N --continue -P./binaries/ $*
}
```

All binaries are stored in the `./binaries/` directory for use by the emulation system.

**Binary Download Flow:**
```mermaid
flowchart TD
    START["download.sh"] --> SETUP["setup download function"]
    SETUP --> MIPS_K["download MIPS kernels"]
    MIPS_K --> ARM_K["download ARM kernel"]
    ARM_K --> CONSOLE["download console binaries"]
    CONSOLE --> NVRAM["download libnvram libraries"]
    NVRAM --> COMPLETE["binaries ready"]
    
    MIPS_K --> MIPSEL["vmlinux.mipsel"]
    MIPS_K --> MIPSEB["vmlinux.mipseb"]
    ARM_K --> ARMEL["zImage.armel"]
    CONSOLE --> CONS_ARM["console.armel"]
    CONSOLE --> CONS_MIPSEL["console.mipsel"]
    CONSOLE --> CONS_MIPSEB["console.mipseb"]
    NVRAM --> LIB_ARM["libnvram.so.armel"]
    NVRAM --> LIB_MIPSEL["libnvram.so.mipsel"]
    NVRAM --> LIB_MIPSEB["libnvram.so.mipseb"]
```

Sources: [download.sh:1-29]()

## Project Cleanup and Deletion

The `delete.sh` script provides comprehensive cleanup of FIRMADYNE projects, removing all associated resources including processes, network configurations, database entries, and filesystem artifacts.

### Cleanup Workflow

The deletion process follows a systematic approach to ensure complete resource cleanup:

**Project Deletion Process:**
```mermaid
flowchart TD
    START["delete.sh IID"] --> CONFIG["load firmadyne.config"]
    CONFIG --> VALIDATE["validate image ID"]
    VALIDATE --> PROC_CHECK["check running processes"]
    PROC_CHECK --> KILL_QEMU["kill QEMU processes"]
    KILL_QEMU --> KILL_RUN["kill run.sh processes"]
    KILL_RUN --> UMOUNT["unmount filesystems"]
    UMOUNT --> NET_DOWN["tear down network"]
    NET_DOWN --> DB_CLEAN["delete database entries"]
    DB_CLEAN --> FS_CLEAN["cleanup filesystem"]
    FS_CLEAN --> COMPLETE["project deleted"]
    
    PROC_CHECK --> QEMU_PID["ps grep qemu IID"]
    PROC_CHECK --> RUN_PID["ps grep IID/run.sh"]
    NET_DOWN --> TAP0["ifconfig tap IID_0 down"]
    NET_DOWN --> TAP1["ifconfig tap IID_1 down"]
    NET_DOWN --> TAP2["ifconfig tap IID_2 down"]
    NET_DOWN --> TAP3["ifconfig tap IID_3 down"]
    NET_DOWN --> TAP4["ifconfig tap IID_4 down"]
    DB_CLEAN --> DELETE_SQL["DELETE from image WHERE id=IID"]
    FS_CLEAN --> QEMU_TEMP["/tmp/qemu.IID*"]
    FS_CLEAN --> TAR_FILE["images/IID.tar.gz"]
    FS_CLEAN --> KERNEL_FILE["images/IID.kernel"]
    FS_CLEAN --> SCRATCH_DIR["scratch/IID/"]
```

Sources: [scripts/delete.sh:1-67]()

### Configuration Loading

The script first loads the FIRMADYNE configuration using a fallback mechanism [scripts/delete.sh:3-10]():

```bash
if [ -e ./firmadyne.config ]; then
    source ./firmadyne.config
elif [ -e ../firmadyne.config ]; then
    source ../firmadyne.config
else
    echo "Error: Could not find 'firmadyne.config'!"
    exit 1
fi
```

## Process Management

### QEMU Process Termination

The system identifies and terminates running QEMU instances associated with the target image ID [scripts/delete.sh:19-25]():

```bash
echo "checking the process table for a running qemu instance ..."
PID=`ps -ef | grep qemu | grep "${IID}" | grep -v grep | awk '{print $2}'`
if ! [ -z $PID ]; then
    echo "killing process ${PID}"
    sudo kill -9 ${PID}
fi
```

### Run Script Process Termination

Additionally, the system terminates any associated run scripts [scripts/delete.sh:27-31]():

```bash
PID1=`ps -ef | grep "${IID}\/run.sh" | grep -v grep | awk '{print $2}'`
if ! [ -z $PID1 ]; then
    echo "killing process ${PID1}"
    sudo kill ${PID1}
fi
```

Sources: [scripts/delete.sh:19-31]()

## Network Management

### Network Interface Cleanup

The system performs network interface cleanup by bringing down and removing TAP interfaces [scripts/delete.sh:37-42]():

```bash
echo "In case the network is configured, reconfigure it now ..."
for i in 0 .. 4; do
    sudo ifconfig tap${IID}_${i} down
    sudo tunctl -d tap${IID}_${i}
done
```

This ensures that network resources are properly released and interfaces are removed from the system.

Sources: [scripts/delete.sh:37-42]()

## Database Management

### Database Entry Removal

The system removes project metadata from the PostgreSQL database [scripts/delete.sh:44-46]():

```bash
echo "Remove the database entries ..."
psql -d firmware -U firmadyne -h 127.0.0.1 -t -q -c "DELETE from image WHERE id=${IID};"
```

This SQL command removes the image record associated with the specified image ID from the `image` table in the `firmware` database.

Sources: [scripts/delete.sh:44-46]()

## Filesystem Management

### Filesystem Cleanup

The system performs comprehensive filesystem cleanup, removing temporary files, images, and scratch directories [scripts/delete.sh:48-64]():

**Filesystem Cleanup Components:**

| Resource Type | File Pattern | Purpose |
|---------------|--------------|---------|
| QEMU temp files | `/tmp/qemu.${IID}*` | Runtime QEMU artifacts |
| Image archives | `./images/${IID}.tar.gz` | Firmware image archives |
| Kernel files | `./images/${IID}.kernel` | Associated kernel files |
| Scratch directories | `./scratch/${IID}/` | Temporary processing files |

### Unmounting Operations

Prior to filesystem cleanup, the system ensures any mounted filesystems are properly unmounted [scripts/delete.sh:33-35]():

```bash
echo "In case the filesystem is mounted, umount it now ..."
sudo ./scripts/umount.sh ${IID}
```

This calls the `umount.sh` script to safely unmount any filesystem associated with the image ID.

**System Management Architecture:**
```mermaid
graph TB
    subgraph "Binary Management"
        DOWNLOAD["download.sh"]
        BINDIR["./binaries/"]
        KERNELS["kernel binaries"]
        CONSOLE["console binaries"]
        LIBNVRAM["libnvram libraries"]
    end
    
    subgraph "Project Management"
        DELETE["delete.sh"]
        CONFIG_LOAD["firmadyne.config loading"]
        VALIDATION["image ID validation"]
    end
    
    subgraph "Process Management"
        PS_CHECK["ps process checking"]
        QEMU_KILL["QEMU termination"]
        RUN_KILL["run.sh termination"]
    end
    
    subgraph "Network Management"
        IFCONFIG["ifconfig operations"]
        TUNCTL["tunctl operations"]
        TAP_CLEANUP["TAP interface cleanup"]
    end
    
    subgraph "Database Management"
        PSQL["psql operations"]
        IMAGE_DELETE["image table deletion"]
        DB_CONN["firmware database"]
    end
    
    subgraph "Filesystem Management"
        UMOUNT["umount.sh"]
        TEMP_CLEAN["temp file cleanup"]
        IMAGE_CLEAN["image file cleanup"]
        SCRATCH_CLEAN["scratch directory cleanup"]
    end
    
    DOWNLOAD --> BINDIR
    BINDIR --> KERNELS
    BINDIR --> CONSOLE
    BINDIR --> LIBNVRAM
    
    DELETE --> CONFIG_LOAD
    CONFIG_LOAD --> VALIDATION
    VALIDATION --> PS_CHECK
    PS_CHECK --> QEMU_KILL
    PS_CHECK --> RUN_KILL
    
    DELETE --> UMOUNT
    UMOUNT --> TAP_CLEANUP
    TAP_CLEANUP --> IFCONFIG
    TAP_CLEANUP --> TUNCTL
    
    DELETE --> PSQL
    PSQL --> IMAGE_DELETE
    IMAGE_DELETE --> DB_CONN
    
    DELETE --> TEMP_CLEAN
    DELETE --> IMAGE_CLEAN
    DELETE --> SCRATCH_CLEAN
```

Sources: [scripts/delete.sh:33-64]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example_analysis.sh](example_analysis.sh)

</details>



This page provides step-by-step tutorials and practical examples for common FIRMADYNE workflows. It demonstrates how to analyze firmware images from initial extraction through dynamic emulation and security analysis.

For detailed information about system configuration, see [System Configuration](#3). For comprehensive coverage of analysis capabilities, see [Analysis and Testing Tools](#6).

## Basic Firmware Analysis Tutorial

This tutorial walks through the complete firmware analysis process using a Netgear WNAP320 firmware image as an example. The workflow demonstrates the core FIRMADYNE pipeline from firmware extraction to security analysis.

### Complete Analysis Workflow

```mermaid
sequenceDiagram
    participant U as "User"
    participant E as "extractor.py"
    participant GA as "getArch.sh"
    participant T2D as "tar2db.py"
    participant MI as "makeImage.sh"
    participant IN as "inferNetwork.sh"
    participant RS as "run.sh"
    participant AN as "Analysis Tools"
    participant DB as "PostgreSQL"

    U->>E: "Extract firmware"
    E->>DB: "Store image metadata"
    U->>GA: "Detect architecture"
    GA->>DB: "Update arch field"
    U->>T2D: "Load filesystem to DB"
    T2D->>DB: "Populate object tables"
    U->>MI: "Create QEMU image"
    MI->>MI: "Build bootable disk"
    U->>IN: "Infer network config"
    IN->>IN: "Generate run.sh"
    U->>RS: "Start emulation"
    RS->>AN: "Firmware running"
    AN->>U: "Analysis results"
```

### Step-by-Step Process

#### Step 1: Download and Extract Firmware

Download the target firmware image and extract its filesystem:

```bash
# Download firmware
wget http://www.downloads.netgear.com/files/GDC/WNAP320/WNAP320%20Firmware%20Version%202.0.3.zip

# Extract filesystem (no kernel, no parallel processing)
./sources/extractor/extractor.py -b Netgear -sql 127.0.0.1 -np -nk "WNAP320 Firmware Version 2.0.3.zip" images
```

The `extractor.py` script extracts the firmware filesystem and stores metadata in the PostgreSQL database. The `-nk` flag skips kernel extraction, `-np` disables parallel processing, and `-sql` specifies the database server.

Sources: [README.md:134-136]()

#### Step 2: Architecture Detection

Identify the firmware's target architecture:

```bash
./scripts/getArch.sh ./images/1.tar.gz
```

The `getArch.sh` script analyzes the extracted filesystem to determine the processor architecture (ARM, MIPS, etc.) and updates the database.

Sources: [README.md:137-138]()

#### Step 3: Database Population

Load the filesystem contents into the database:

```bash
./scripts/tar2db.py -i 1 -f ./images/1.tar.gz
```

The `tar2db.py` script populates the `object` and `object_to_image` database tables with file metadata from the extracted filesystem.

Sources: [README.md:139-140]()

#### Step 4: QEMU Image Creation

Generate a bootable QEMU disk image:

```bash
sudo ./scripts/makeImage.sh 1
```

The `makeImage.sh` script creates a QEMU-compatible disk image containing the firmware filesystem and necessary boot components.

Sources: [README.md:141-142]()

#### Step 5: Network Configuration Inference

Automatically determine network settings:

```bash
./scripts/inferNetwork.sh 1
```

The `inferNetwork.sh` script boots the firmware in QEMU to detect network interfaces and generate appropriate configuration. Results are logged to `./scratch/1/qemu.initial.serial.log`.

Sources: [README.md:143-144]()

#### Step 6: Firmware Emulation

Start the emulated firmware:

```bash
./scratch/1/run.sh
```

The dynamically generated `run.sh` script launches the firmware in QEMU with the inferred network configuration. The system creates TAP devices and network routes on the host.

Sources: [README.md:145-147]()

## Analysis Examples

Once the firmware is running, various analysis tools can examine the emulated system:

### Analysis Tools Workflow

```mermaid
graph TD
    FW["Emulated Firmware<br/>192.168.0.100"] --> SNMP["snmpwalk.sh<br/>SNMP Analysis"]
    FW --> WEB["webAccess.py<br/>Web Interface Analysis"]
    FW --> EXPLOIT["runExploits.py<br/>Vulnerability Testing"]
    FW --> NMAP["nmap<br/>Network Scanning"]
    
    SNMP --> SNMPOUT["SNMP Community Dumps"]
    WEB --> WEBOUT["Accessible Web Pages"]
    EXPLOIT --> EXPLOITOUT["Vulnerability Reports"]
    NMAP --> NMAPOUT["Service Fingerprints"]
```

### SNMP Analysis

Dump SNMP community information:

```bash
./analyses/snmpwalk.sh 192.168.0.100
```

This script extracts data from `public` and `private` SNMP v2c communities without authentication.

Sources: [README.md:148]()

### Web Interface Analysis

Analyze accessible web pages:

```bash
./analyses/webAccess.py 1 192.168.0.100 log.txt
```

The `webAccess.py` script enumerates web server files and categorizes them by authentication requirements.

Sources: [README.md:149]()

### Vulnerability Testing

Run automated exploit testing:

```bash
mkdir exploits
./analyses/runExploits.py -t 192.168.0.100 -o exploits/exploit -e x
```

The `runExploits.py` script tests for 60 known vulnerabilities using Metasploit Framework exploits, plus 14 previously-unknown vulnerabilities discovered by the FIRMADYNE team.

Sources: [README.md:150]()

### Network Service Discovery

Perform comprehensive network scanning:

```bash
sudo nmap -O -sV 192.168.0.100
```

Standard network reconnaissance tools can analyze the emulated firmware's network services and fingerprint the operating system.

Sources: [README.md:151]()

## Automated Analysis Script Example

The repository includes a complete automated analysis script that demonstrates the entire workflow:

### Script Overview

```mermaid
flowchart TD
    START["example_analysis.sh"] --> DOWNLOAD["Download WNAP320 Firmware"]
    DOWNLOAD --> EXTRACT["python3 extractor.py"]
    EXTRACT --> ARCH["getArch.sh"]
    ARCH --> TAR2DB["tar2db.py"]
    TAR2DB --> MAKEIMG["makeImage.sh"]
    MAKEIMG --> INFNET["inferNetwork.sh"]
    INFNET --> RUN["run.sh"]
    RUN --> END["Firmware Running"]
    
    MAKEIMG --> ERROR{{"makeImage.sh returns error"}}
    ERROR --> CONTINUE["Continue with set +e"]
```

### Key Script Components

The [example_analysis.sh:1-30]() script demonstrates several important aspects:

**Docker Environment Setup**: The script is designed to run in a privileged Docker container with network access:
```bash
# docker run --privileged --rm -v $PWD:/work -w /work -it --net=host firmadyne
```

**Error Handling**: The script includes error handling for known issues with `makeImage.sh`:
```bash
# FIXME: Why does the following command return error status?
set +e
echo "firmadyne" | sudo -SE ./scripts/makeImage.sh 1
set -e
```

**Automated Workflow**: The script chains all major processing steps without user intervention.

Sources: [example_analysis.sh:1-30]()

## Debugging and Troubleshooting Tutorial

### Common Issues and Solutions

#### Issue: `run.sh` Not Generated

This occurs when network configuration inference fails. The troubleshooting process follows a systematic approach:

```mermaid
flowchart TD
    ISSUE["run.sh not generated"] --> CHECK1["Check inferNetwork.sh output"]
    CHECK1 --> FOUND{"Interfaces found?"}
    FOUND -->|Yes| BUG["Report bug"]
    FOUND -->|No| CHECK2["Examine qemu.initial.serial.log"]
    CHECK2 --> MOUNT{"Ends with 'Unable to mount root fs'?"}
    MOUNT -->|Yes| KPARTX["kpartx issue<br/>Delete scratch dir<br/>Restart at makeImage.sh"]
    MOUNT -->|No| TIMEOUT["Increase timeout in inferNetwork.sh<br/>from 60 to 120 seconds"]
    CHECK2 --> NVRAM{"NVRAM operation failed?"}
    NVRAM -->|Yes| NVRAMFIX["Add NVRAM entries<br/>to libnvram config"]
```

Sources: [README.md:155-161]()

#### Issue: Kernel Panic - No Working Init

When the firmware uses a non-standard initialization process:

1. Manually inspect the filesystem to identify the correct init process
2. Modify the boot parameters by appending `init=<path>` to QEMU
3. The init path must be the full path to the initialization binary

Sources: [README.md:162-163]()

#### Issue: Process Crashes with SIGSEGV

This typically indicates missing NVRAM entries:

1. Identify the failed NVRAM operation in the logs
2. Add the missing NVRAM entry to `NVRAM_DEFAULTS_PATH`
3. Update `NVRAM_DEFAULTS` in the libnvram configuration
4. Recompile libnvram if modifying `config.h`

Sources: [README.md:165-166]()

### Debug Methods

#### Full-System Debugging

For comprehensive debugging with GDB:

1. Compile a statically-linked `gdbserver` for the target architecture
2. Copy `gdbserver` into the firmware filesystem
3. Attach to the process of interest
4. Connect remotely using `gdb-multiarch`

#### QEMU GDB Stub

For kernel-level debugging:

1. Pass `-s -S` parameters to QEMU
2. Connect using `target remote localhost:1234` from `gdb-multiarch`
3. Manually add symbol files with `add-symbol-file` in GDB
4. Set breakpoints around `try_to_run_init_process()` in the kernel

#### User-Mode Emulation

For simplified debugging:

1. `chroot` into the firmware image (optional)
2. Set `LD_LIBRARY_PATH` to include FIRMADYNE libnvram
3. Use QEMU user-mode with `-L` parameter pointing to firmware `/lib`
4. Attach directly with `gdb-multiarch`

Sources: [README.md:168-171]()

## Console Access and System Management

### Default Access

The emulated firmware provides console access with default credentials:
- Username: `root`
- Password: `password`

### QEMU Monitor Commands

Important QEMU monitor key combinations:
- `Ctrl-c`: Send interrupt to guest
- `Ctrl-a + x`: Terminate emulation
- Console automatically connects to terminal

### Filesystem Mounting

Mount and unmount the firmware filesystem for inspection:

```bash
# Mount filesystem
./scripts/mount.sh 1

# Access files at scratch/1/image

# Unmount filesystem  
./scripts/umount.sh 1
```

Sources: [README.md:147-152]()

---

# Page: Development Reference

# Development Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [LICENSE.txt](LICENSE.txt)
- [binaries/README.md](binaries/README.md)

</details>



## Purpose and Scope

This document provides technical reference information for developers contributing to the FIRMADYNE project. It covers project structure, build artifacts, dependency management, and development workflows. For information about using FIRMADYNE's analysis capabilities, see [Analysis and Testing Tools](#6). For setup and installation procedures, see [Installation and Setup](#2).

## Project Structure Overview

FIRMADYNE follows a modular architecture with clear separation between source code, build artifacts, runtime data, and external dependencies. The project uses Git submodules to manage external components and maintains a structured directory layout for different types of files.

### Directory Structure

```mermaid
graph TB
    subgraph "FIRMADYNE Root Directory"
        ROOT["/"]
        
        subgraph "Source Management"
            SOURCES["sources/"]
            GITMODULES[".gitmodules"]
            GITIGNORE[".gitignore"]
        end
        
        subgraph "Build Artifacts"
            BINARIES["binaries/"]
            COMPILED["*.o, *.armel, *.mipseb, *.mipsel"]
        end
        
        subgraph "Runtime Directories"
            IMAGES["images/"]
            SCRATCH["scratch/"]
        end
        
        subgraph "Configuration"
            CONFIG["firmadyne.config"]
        end
        
        subgraph "Documentation"
            LICENSE["LICENSE.txt"]
            README["README.md"]
        end
    end
    
    ROOT --> SOURCES
    ROOT --> BINARIES
    ROOT --> IMAGES
    ROOT --> SCRATCH
    ROOT --> CONFIG
    ROOT --> LICENSE
    ROOT --> README
    ROOT --> GITMODULES
    ROOT --> GITIGNORE
    
    GITMODULES --> SOURCES
    GITIGNORE --> BINARIES
    GITIGNORE --> IMAGES
    GITIGNORE --> SCRATCH
    GITIGNORE --> CONFIG
    GITIGNORE --> COMPILED
```

Sources: [.gitignore:1-10](), [.gitmodules:1-13](), [binaries/README.md:1-17]()

## Git Submodules and External Dependencies

FIRMADYNE uses Git submodules to manage four critical external components that provide specialized functionality for firmware analysis and emulation.

### Submodule Architecture

```mermaid
graph TB
    subgraph "FIRMADYNE Main Repository"
        MAIN["firmadyne/firmadyne"]
        SOURCES["sources/"]
    end
    
    subgraph "External Repositories"
        EXTRACTOR_REPO["firmadyne/extractor"]
        CONSOLE_REPO["firmadyne/console"]  
        SCRAPER_REPO["firmadyne/scraper"]
        LIBNVRAM_REPO["firmadyne/libnvram"]
    end
    
    subgraph "Local Submodule Paths"
        EXTRACTOR_LOCAL["sources/extractor"]
        CONSOLE_LOCAL["sources/console"]
        SCRAPER_LOCAL["sources/scraper"] 
        LIBNVRAM_LOCAL["sources/libnvram"]
    end
    
    MAIN --> SOURCES
    SOURCES --> EXTRACTOR_LOCAL
    SOURCES --> CONSOLE_LOCAL
    SOURCES --> SCRAPER_LOCAL
    SOURCES --> LIBNVRAM_LOCAL
    
    EXTRACTOR_REPO --> EXTRACTOR_LOCAL
    CONSOLE_REPO --> CONSOLE_LOCAL
    SCRAPER_REPO --> SCRAPER_LOCAL
    LIBNVRAM_REPO --> LIBNVRAM_LOCAL
```

### Submodule Configuration

| Submodule | Path | Repository URL | Purpose |
|-----------|------|----------------|---------|
| extractor | `sources/extractor` | `https://github.com/firmadyne/extractor.git` | Firmware extraction utilities |
| console | `sources/console` | `https://github.com/firmadyne/console.git` | Console interface for emulated systems |
| scraper | `sources/scraper` | `https://github.com/firmadyne/scraper.git` | Firmware collection and scraping tools |
| libnvram | `sources/libnvram` | `https://github.com/firmadyne/libnvram.git` | NVRAM emulation library |

Sources: [.gitmodules:1-13]()

## Build Artifacts and Binary Organization

The build system generates architecture-specific binaries that are essential for firmware emulation across different processor architectures. These artifacts are organized by component type and target architecture.

### Binary Directory Structure

```mermaid
graph TB
    subgraph "binaries/ Directory"
        BINDIR["binaries/"]
        
        subgraph "Console Binaries"
            CONSOLE_ARM["console.armel"]
            CONSOLE_MIPSEB["console.mipseb"] 
            CONSOLE_MIPSEL["console.mipsel"]
        end
        
        subgraph "NVRAM Libraries"
            LIBNVRAM_ARM["libnvram.so.armel"]
            LIBNVRAM_MIPSEB["libnvram.so.mipseb"]
            LIBNVRAM_MIPSEL["libnvram.so.mipsel"]
        end
        
        subgraph "Kernel Images"
            KERNEL_ARM["zImage.armel"]
            KERNEL_MIPSEB["vmlinux.mipseb"]
            KERNEL_MIPSEL["vmlinux.mipsel"]
        end
    end
    
    BINDIR --> CONSOLE_ARM
    BINDIR --> CONSOLE_MIPSEB  
    BINDIR --> CONSOLE_MIPSEL
    BINDIR --> LIBNVRAM_ARM
    BINDIR --> LIBNVRAM_MIPSEB
    BINDIR --> LIBNVRAM_MIPSEL
    BINDIR --> KERNEL_ARM
    BINDIR --> KERNEL_MIPSEB
    BINDIR --> KERNEL_MIPSEL
```

### Architecture Support Matrix

| Component | ARM (armel) | MIPS Big Endian | MIPS Little Endian |
|-----------|-------------|-----------------|-------------------|
| Console | `console.armel` | `console.mipseb` | `console.mipsel` |
| NVRAM Library | `libnvram.so.armel` | `libnvram.so.mipseb` | `libnvram.so.mipsel` |
| Kernel | `zImage.armel` | `vmlinux.mipseb` | `vmlinux.mipsel` |

Sources: [binaries/README.md:1-17]()

## Development Workflow and File Management

The development workflow involves managing multiple types of generated files and ensuring proper isolation between build artifacts, runtime data, and configuration files.

### File Type Classification

```mermaid
graph TB
    subgraph "Tracked Files"
        SOURCE["Source Code"]
        DOCS["Documentation"]
        CONFIG_TEMPLATE["Configuration Templates"]
    end
    
    subgraph "Ignored Files (.gitignore)"
        USER_CONFIG["firmadyne.config"]
        OBJECT_FILES["*.o"]
        ARCH_BINARIES["*.armel, *.mipseb, *.mipsel"]
        BINARY_DIR["binaries/"]
        IMAGE_DIR["images/"]
        SCRATCH_DIR["scratch/"]
    end
    
    subgraph "Generated During"
        BUILD["Build Process"]
        RUNTIME["Runtime Execution"]
        USER_SETUP["User Configuration"]
    end
    
    BUILD --> OBJECT_FILES
    BUILD --> ARCH_BINARIES
    BUILD --> BINARY_DIR
    
    RUNTIME --> IMAGE_DIR
    RUNTIME --> SCRATCH_DIR
    
    USER_SETUP --> USER_CONFIG
```

### Git Ignore Patterns

The `.gitignore` file excludes several categories of files from version control:

| Pattern | Type | Purpose |
|---------|------|---------|
| `firmadyne.config` | Configuration | User-specific settings |
| `*.o` | Build artifacts | Compiled object files |
| `*.armel` | Architecture binaries | ARM little-endian executables |
| `*.mipseb` | Architecture binaries | MIPS big-endian executables |
| `*.mipsel` | Architecture binaries | MIPS little-endian executables |
| `binaries/` | Binary directory | Compiled binary artifacts |
| `images/` | Runtime data | QEMU disk images |
| `scratch/` | Temporary data | Temporary processing files |

Sources: [.gitignore:1-10]()

## Development Environment Setup

### Submodule Initialization

To set up a complete development environment, initialize and update all Git submodules:

```bash
git submodule init
git submodule update
```

### Build Dependencies

The project requires compilation of architecture-specific binaries from the submodule sources. Each submodule should be built according to its respective build instructions to generate the required artifacts in the `binaries/` directory.

### Directory Creation

The runtime directories are created automatically during system operation but can be pre-created for development:

- `binaries/` - For compiled binary artifacts
- `images/` - For QEMU disk images  
- `scratch/` - For temporary processing files

## License and Copyright

FIRMADYNE is released under the MIT License, providing broad permissions for use, modification, and distribution. The copyright is held by Daming Dominic Chen from 2015-2016.

### License Terms

The MIT License grants the following permissions:
- Commercial use
- Distribution  
- Modification
- Private use

With the requirements of:
- Include copyright notice
- Include license text

Sources: [LICENSE.txt:1-22]()