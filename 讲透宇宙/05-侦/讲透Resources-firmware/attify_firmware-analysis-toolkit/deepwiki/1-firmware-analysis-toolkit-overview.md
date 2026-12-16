<!-- source: DeepWiki mcp.deepwiki.com · repo attify/firmware-analysis-toolkit · page 1 Firmware Analysis Toolkit Overview · fetched 2026-11-16 -->

# Firmware Analysis Toolkit Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Firmware Analysis Toolkit (FAT), its architecture, core functionality, and role as a simplified wrapper around the Firmadyne framework. It covers the system's purpose, key components, and how it streamlines firmware emulation for security researchers.

For detailed installation procedures, see [Installation and Setup](#2). For step-by-step usage instructions, see [User Guide](#3). For in-depth technical architecture details, see [System Architecture](#4).

## What is FAT

The Firmware Analysis Toolkit (FAT) is a Python-based automation wrapper designed to simplify firmware emulation and analysis for IoT and embedded device security research. FAT eliminates the complexity of directly using Firmadyne by removing the PostgreSQL database dependency and providing a streamlined command-line interface.

As stated in [README.md:15](), "Firmware Analysis Toolkit (FAT henceforth) is based on Firmadyne with some changes. Firmadyne uses a PostgreSQL database to store information about the emulated images. However just for the core functionality i.e. emulating firmware, PostgreSQL is not really needed. Hence FAT doesn't use it."

### Core Value Proposition

| Traditional Firmadyne | FAT Approach |
|----------------------|--------------|
| Complex PostgreSQL setup | File-system based state management |
| Manual configuration steps | Automated setup via `setup.sh` |
| Multiple tool integration points | Single entry point via `fat.py` |
| Database-dependent workflows | Direct firmware-to-emulation pipeline |

Sources: [README.md:8-16]()

## System Architecture Overview

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "FAT_Core" ["FAT Core Components"]
        fat_py["fat.py<br/>Main Orchestrator"]
        setup_sh["setup.sh<br/>Installation Script"]
        reset_py["reset.py<br/>Cleanup Utility"]
        fat_config["fat.config<br/>Configuration File"]
    end
    
    subgraph "Firmadyne_Integration" ["Firmadyne Integration Layer"]
        extractor["extractor.py<br/>Firmware Extraction"]
        getArch["getArch.sh<br/>Architecture Detection"]
        makeImage["makeImage.sh<br/>Disk Image Creation"]
        inferNetwork["inferNetwork.sh<br/>Network Setup"]
        run_scripts["run.*.sh<br/>QEMU Launch Scripts"]
    end
    
    subgraph "External_Tools" ["External Analysis Tools"]
        binwalk["binwalk<br/>Firmware Extraction Tool"]
        qemu_builds["qemu-builds/<br/>Static QEMU Binaries"]
        sasquatch["sasquatch<br/>SquashFS Extractor"]
    end
    
    fat_py --> extractor
    fat_py --> getArch
    fat_py --> makeImage
    fat_py --> inferNetwork
    fat_py --> run_scripts
    fat_py --> fat_config
    
    setup_sh --> binwalk
    setup_sh --> qemu_builds
    setup_sh --> fat_config
    
    reset_py --> fat_config
    
    extractor --> binwalk
    run_scripts --> qemu_builds
    binwalk --> sasquatch
```

This diagram shows how `fat.py` serves as the central orchestrator, coordinating Firmadyne scripts while `setup.sh` manages external tool installation and `reset.py` provides cleanup functionality.

Sources: [README.md:21-27](), [README.md:40-41](), [README.md:53-55]()

## Key Features and Capabilities

### Automated Firmware Analysis Pipeline

FAT provides a complete automated pipeline from firmware file input to running emulation:

1. **Firmware Extraction**: Automated extraction using binwalk integration
2. **Architecture Detection**: Automatic identification of firmware architecture (ARM, MIPS, etc.)
3. **Image Building**: QEMU disk image creation with proper filesystem mounting
4. **Network Configuration**: Automatic network interface setup and IP assignment
5. **Emulation Launch**: QEMU-based firmware emulation with proper kernel selection

### Multi-Architecture Support

FAT supports the primary embedded architectures through Firmadyne's kernel and QEMU integration:

| Architecture | QEMU Binary | Typical Use Cases |
|-------------|-------------|-------------------|
| `mipseb` | `qemu-system-mips` | Big-endian MIPS routers |
| `mipsel` | `qemu-system-mipsel` | Little-endian MIPS devices |
| `armel` | `qemu-system-arm` | ARM-based IoT devices |

### QEMU Version Management

FAT includes static QEMU builds to address compatibility issues across different Ubuntu versions:

- **QEMU 2.0.0**: Base compatibility version
- **QEMU 2.5.0**: Enhanced compatibility for Ubuntu 16.04/18.04
- **QEMU 3.0.0**: Modern version support

As noted in [README.md:120-121](), "the ARM firmadyne kernel doesn't work with the latest version of Qemu (2.11.1) available on the Ubuntu 18.04 official repository. However, Qemu (2.5.0) on Ubuntu 16.04 does work."

Sources: [README.md:92-117](), [README.md:133-183]()

## Typical Analysis Workflow

### Firmware Analysis Process Flow

```mermaid
sequenceDiagram
    participant User
    participant fat_py as "fat.py"
    participant fat_config as "fat.config"
    participant firmadyne_extractor as "extractor.py"
    participant firmadyne_getArch as "getArch.sh"
    participant firmadyne_makeImage as "makeImage.sh"
    participant firmadyne_inferNetwork as "inferNetwork.sh"
    participant qemu as "QEMU Process"

    User->>fat_py: "./fat.py firmware.bin"
    fat_py->>fat_config: "Load configuration"
    fat_py->>firmadyne_extractor: "Extract firmware"
    Note over firmadyne_extractor: "Generates Image ID"
    firmadyne_extractor-->>fat_py: "Image ID: 1"
    fat_py->>firmadyne_getArch: "Identify architecture"
    firmadyne_getArch-->>fat_py: "Architecture: mipseb"
    fat_py->>firmadyne_makeImage: "Build QEMU disk image"
    fat_py->>firmadyne_inferNetwork: "Setup network interfaces"
    firmadyne_inferNetwork-->>fat_py: "Network: [('br0', '192.168.0.1')]"
    fat_py->>User: "Press ENTER to run firmware..."
    User->>fat_py: "ENTER key"
    fat_py->>qemu: "Launch emulation"
    qemu-->>User: "Firmware accessible at 192.168.0.1"
```

This sequence demonstrates the complete automation provided by `fat.py`, from initial firmware file input through final emulated system access.

Sources: [README.md:73-83](), [README.md:105-116]()

## System Components Overview

### Core Python Components

| Component | File | Primary Function | Key Dependencies |
|-----------|------|------------------|------------------|
| Main Orchestrator | `fat.py` | Coordinates entire analysis pipeline | Firmadyne scripts, QEMU |
| Installation Manager | `setup.sh` | Sets up dependencies and tools | apt, git, wget |
| Cleanup Utility | `reset.py` | Removes analysis artifacts | Firmadyne directories |
| Configuration | `fat.config` | Stores system configuration | INI format parser |

### Configuration Management

The `fat.config` file uses INI format to store critical system parameters:

```ini
[DEFAULT]
sudo_password=attify123
firmadyne_path=/home/attify/firmadyne
```

As specified in [README.md:31-35](), the configuration requires both `sudo_password` for automated privilege escalation and `firmadyne_path` to locate the Firmadyne installation directory.

### File System Organization

FAT organizes analysis artifacts using Firmadyne's directory structure:

- **`images/`**: Stores extracted firmware and generated disk images
- **`scratch/`**: Temporary files during analysis process  
- **`qemu-builds/`**: Static QEMU binary distributions
- **Image ID System**: Numeric identifiers (1, 2, 3...) track individual firmware analyses

Sources: [README.md:29-35](), [README.md:51-55]()

## Integration with External Tools

### Binwalk Integration

FAT leverages binwalk for firmware extraction capabilities:
- Automatic firmware format detection
- Compressed filesystem extraction (SquashFS, JFFS2, etc.)
- Embedded file system analysis
- Integration with sasquatch and other extraction tools

### Firmadyne Script Coordination

FAT orchestrates multiple Firmadyne shell scripts:
- **`extractor.py`**: Primary firmware extraction logic
- **`getArch.sh`**: Architecture detection through binary analysis
- **`makeImage.sh`**: QEMU disk image construction
- **`inferNetwork.sh`**: Network interface configuration
- **`run.*.sh`**: Architecture-specific QEMU launch scripts

### Platform Compatibility Management

FAT addresses Python 2/3 compatibility issues inherent in the Firmadyne ecosystem. As noted in [README.md:19](), "you need to have both Python 3 and Python 2 installed since parts of Firmadyne and its dependencies use Python 2."

The system includes specific patches for Ubuntu 20.04 compatibility, as mentioned in [README.md:130-131](): "Ubuntu 20.04 is now supported. The current version of FAT patches the binwalk installation script to workaround the issue."

Sources: [README.md:17-27](), [README.md:128-132]()

---

