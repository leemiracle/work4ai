# Page: Firmware Analysis Toolkit Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.sh](setup.sh)

</details>



This document provides comprehensive instructions for installing and configuring the Firmware Analysis Toolkit (FAT). It covers the automated installation process, manual configuration requirements, and verification steps needed to prepare FAT for firmware analysis operations.

For information about system requirements and platform compatibility, see [System Requirements](#2.1). For detailed configuration options and examples, see [Configuration Setup](#2.2).

## Installation Overview

FAT uses an automated installation script that handles dependency management, tool integration, and initial system configuration. The installation process consists of three main phases: automated dependency installation, manual configuration, and verification.

### Installation Workflow

The following diagram illustrates the complete installation workflow, showing the relationship between installation scripts, configuration files, and external dependencies:

```mermaid
flowchart TD
    A["User clones repository"] --> B["setup.sh execution"]
    B --> C["System package installation"]
    C --> D["binwalk installation with patches"]
    D --> E["firmadyne clone and configuration"]
    E --> F["QEMU builds download"]
    F --> G["fat.config initial setup"]
    G --> H["Manual configuration required"]
    H --> I["fat.config editing"]
    I --> J["sudo_password configuration"]
    J --> K["Installation complete"]
    
    subgraph "External Dependencies"
        L["binwalk repository"]
        M["firmadyne repository"]
        N["QEMU static builds"]
    end
    
    D --> L
    E --> M
    F --> N
    
    subgraph "Configuration Files"
        O["fat.config"]
        P["firmadyne.config"]
    end
    
    G --> O
    E --> P
```

Sources: [README.md:17-35](), [setup.sh:1-76]()

### System Dependencies and Tool Chain

The installation process establishes a complex tool chain with multiple interdependencies. This diagram shows the relationship between FAT components and their external dependencies:

```mermaid
graph TD
    A["setup.sh"] --> B["apt package installation"]
    A --> C["binwalk installation"]
    A --> D["firmadyne setup"]
    A --> E["qemu-builds download"]
    
    B --> F["python3-pip"]
    B --> G["python3-pexpect"]
    B --> H["qemu-system-arm"]
    B --> I["qemu-system-mips"]
    B --> J["util-linux"]
    
    C --> K["sasquatch patches"]
    C --> L["python-magic"]
    C --> M["jefferson"]
    C --> N["lzallright"]
    
    D --> O["firmadyne/extractor.py"]
    D --> P["firmadyne/scripts/getArch.sh"]
    D --> Q["firmadyne.config"]
    
    E --> R["qemu-2.0.0 static"]
    E --> S["qemu-2.5.0 static"]
    E --> T["qemu-3.0.0 static"]
    
    subgraph "Configuration Updates"
        U["fat.config firmadyne_path"]
        V["firmadyne.config FIRMWARE_DIR"]
        W["Python 2 to 3 patches"]
    end
    
    A --> U
    D --> V
    C --> W
    D --> W
```

Sources: [setup.sh:4-6](), [setup.sh:12-32](), [setup.sh:34-49](), [setup.sh:58-68]()

## Automated Installation Process

The installation is initiated by executing the `setup.sh` script, which handles all dependency management and initial configuration automatically.

### Installation Commands

```bash
git clone https://github.com/attify/firmware-analysis-toolkit
cd firmware-analysis-toolkit
./setup.sh
```

### System Package Installation

The `setup.sh` script begins by installing required system packages through the package manager:

```bash
sudo apt update
sudo apt install -y python3-pip python3-pexpect unzip busybox-static \
    fakeroot kpartx snmp uml-utilities util-linux vlan \
    qemu-system-arm qemu-system-mips qemu-system-x86 qemu-utils \
    wget tar
```

Sources: [setup.sh:4-5]()

### Binwalk Installation and Patching

The installation process clones binwalk and applies several patches to ensure compatibility with Ubuntu 20.04 and resolve upstream issues:

| Patch | Purpose | Implementation |
|-------|---------|----------------|
| Sasquatch patch | Fix sasquatch build failure | [setup.sh:17]() |
| Python 3 compatibility | Enable Ubuntu 20.04 support | [setup.sh:20]() |
| UBI reader fix | Fix branch name changes | [setup.sh:23]() |

The binwalk installation includes additional Python packages:
- `python-magic` for file type detection
- `jefferson` for JFFS2 filesystem extraction
- `lzallright` for UBI reader compatibility

Sources: [setup.sh:12-32]()

### Firmadyne Configuration

The installation script clones firmadyne and applies necessary patches for integration with FAT:

```bash
git clone --recursive https://github.com/firmadyne/firmadyne.git
cd firmadyne
./download.sh
```

Key configuration changes made to firmadyne:
- Sets `FIRMWARE_DIR` in `firmadyne.config` to the installation directory
- Comments out PostgreSQL database calls in `getArch.sh`
- Updates Python interpreter from `python` to `python3` in extractor scripts

Sources: [setup.sh:34-49]()

### QEMU Builds Download

The installation downloads pre-compiled static QEMU builds for multiple versions to ensure compatibility across different firmware architectures and Ubuntu versions:

| QEMU Version | Purpose | Compatibility |
|--------------|---------|---------------|
| 2.0.0 | Legacy firmware support | Older ARM kernels |
| 2.5.0 | Ubuntu 16.04 compatibility | General purpose |
| 3.0.0 | Modern firmware support | Recent architectures |

Sources: [setup.sh:58-68]()

## Manual Configuration Requirements

After the automated installation completes, manual configuration of the `fat.config` file is required to provide system-specific settings.

### Configuration File Structure

The `fat.config` file uses INI format with the following required parameters:

```ini
[DEFAULT]
sudo_password=your_password_here
firmadyne_path=/path/to/firmadyne
```

### Required Configuration Steps

1. **Edit fat.config**: Open the configuration file in a text editor
2. **Set sudo_password**: Provide the system sudo password for automated privilege escalation
3. **Verify firmadyne_path**: Ensure the path points to the installed firmadyne directory

The `setup.sh` script automatically sets the `firmadyne_path` based on the installation location, but the `sudo_password` must be manually configured.

Sources: [README.md:29-35](), [setup.sh:56]()

## Installation Verification

### File Permissions

The installation script sets appropriate execute permissions for the main scripts:

```bash
chmod +x fat.py
chmod +x reset.py
```

Sources: [setup.sh:52-53]()

### Directory Structure

After successful installation, the following directory structure should be present:

```
firmware-analysis-toolkit/
├── fat.py
├── reset.py
├── fat.config
├── setup.sh
├── firmadyne/
│   ├── scripts/
│   ├── sources/
│   └── firmadyne.config
├── binwalk/
└── qemu-builds/
    ├── 2.0.0/
    ├── 2.5.0/
    └── 3.0.0/
```

### Installation Completion

The installation script provides confirmation upon successful completion:

```
=====================================================
Firmware Analysis Toolkit installed successfully!
Before running fat.py for the first time,
please edit fat.config and provide your sudo password
=====================================================
```

Sources: [setup.sh:71-75]()

## Post-Installation Notes

### Python Version Requirements

FAT requires both Python 2 and Python 3 to be installed, as different components use different Python versions:
- FAT main scripts (`fat.py`, `reset.py`) use Python 3
- Some firmadyne dependencies and tools use Python 2
- The installation script patches several tools to use Python 3 where possible

### Security Considerations

The `sudo_password` in `fat.config` is stored in plain text and provides system-wide administrative access. Ensure appropriate file permissions and consider using a dedicated analysis environment or virtual machine.

### Platform Compatibility

The installation script is designed for Ubuntu-based systems and has been tested on Ubuntu 16.04, 18.04, and 20.04. For platform-specific issues and compatibility information, see [Platform Compatibility](#5.1).

Sources: [README.md:19](), [README.md:130-131]()

---

# Page: System Requirements

# System Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.sh](setup.sh)

</details>



This document outlines the complete system requirements for installing and running the Firmware Analysis Toolkit (FAT). It covers operating system compatibility, Python version requirements, system packages, and hardware considerations necessary for successful firmware emulation and analysis.

For information about the actual installation process and dependency setup, see [Configuration Setup](#2.2). For troubleshooting platform-specific issues, see [Platform Compatibility](#5.1).

## Operating System Requirements

### Supported Ubuntu Versions
FAT supports the following Ubuntu versions with varying levels of compatibility:

| Ubuntu Version | Support Status | Notes |
|----------------|----------------|-------|
| Ubuntu 16.04   | Fully Supported | Recommended for best compatibility |
| Ubuntu 18.04   | Fully Supported | Stable with all features |
| Ubuntu 20.04   | Supported | Requires patching for Python 2/3 compatibility |

### Virtual Machine Recommendation
FAT installation is highly recommended within a virtual machine environment due to:
- Extensive system modifications during setup
- Sudo privilege requirements
- Potential conflicts with existing toolchain installations
- Isolation of firmware analysis environment

**Virtual Machine Requirements:**
- Minimum 4GB RAM (8GB recommended)
- 20GB available disk space
- VM networking with bridge mode support
- Nested virtualization support (for QEMU emulation)

Sources: [README.md:19](), [README.md:130-131]()

## Python Version Requirements

### Dual Python Installation
FAT requires both Python 2 and Python 3 installations due to mixed dependency requirements:

```mermaid
graph TB
    subgraph "FAT Core"
        fat_py["fat.py"]
        reset_py["reset.py"]
    end
    
    subgraph "Firmadyne Dependencies"
        extractor["extractor.py"]
        makeNetwork["makeNetwork.py"]
        binwalk["binwalk"]
        sasquatch["sasquatch"]
    end
    
    subgraph "Python Interpreters"
        python3["Python 3.x"]
        python2["Python 2.x"]
    end
    
    fat_py --> python3
    reset_py --> python3
    extractor --> python3
    makeNetwork --> python3
    binwalk --> python2
    sasquatch --> python2
    
    style fat_py fill:#e1f5fe
    style python3 fill:#e8f5e8
    style python2 fill:#fff3e0
```

**Python 3 Components:**
- Primary FAT scripts (`fat.py`, `reset.py`)
- Modified Firmadyne scripts (`extractor.py`, `makeNetwork.py`)
- Modern analysis tools

**Python 2 Components:**
- Legacy binwalk dependencies
- Sasquatch filesystem extractor
- Ubuntu 16.04/18.04 compatibility layers

Sources: [README.md:19](), [setup.sh:47-48]()

## System Package Dependencies

### Core System Packages
The following packages are installed automatically by `setup.sh`:

| Package | Purpose | Critical |
|---------|---------|----------|
| `python3-pip` | Python 3 package manager | Yes |
| `python3-pexpect` | Automated interaction with programs | Yes |
| `unzip` | Archive extraction | Yes |
| `busybox-static` | Minimal Unix utilities | Yes |
| `fakeroot` | Fake root environment | Yes |
| `kpartx` | Partition table manipulation | Yes |
| `snmp` | Network monitoring protocol | No |
| `uml-utilities` | User Mode Linux utilities | Yes |
| `util-linux` | System utilities | Yes |
| `vlan` | VLAN configuration | Yes |
| `wget` | File download utility | Yes |
| `tar` | Archive manipulation | Yes |
| `lsb-core` | Linux Standard Base | Yes |

### QEMU Emulation Packages
Multiple QEMU system emulators are required for different architectures:

| Package | Architecture Support |
|---------|---------------------|
| `qemu-system-arm` | ARM/ARM64 firmware |
| `qemu-system-mips` | MIPS/MIPSEL firmware |
| `qemu-system-x86` | x86/x86_64 firmware |
| `qemu-utils` | QEMU disk utilities |

Sources: [setup.sh:5](), [setup.sh:7-10]()

## Analysis Tool Dependencies

### Binwalk Installation Chain
The system installs a comprehensive firmware analysis toolchain:

```mermaid
graph LR
    setup_sh["setup.sh"] --> binwalk_install["Binwalk Installation"]
    binwalk_install --> sasquatch["Sasquatch"]
    binwalk_install --> ubi_reader["UBI Reader"]
    binwalk_install --> jefferson["Jefferson"]
    binwalk_install --> python_magic["python-magic"]
    binwalk_install --> lzallright["lzallright"]
    
    sasquatch --> squashfs_extract["SquashFS Extraction"]
    ubi_reader --> ubi_extract["UBI/UBIFS Extraction"]
    jefferson --> jffs2_extract["JFFS2 Extraction"]
    python_magic --> file_type["File Type Detection"]
    lzallright --> compression["Compression Support"]
```

**Installed Analysis Tools:**
- **Binwalk**: Primary firmware extraction and analysis
- **Sasquatch**: SquashFS filesystem extraction
- **UBI Reader**: UBI/UBIFS filesystem support
- **Jefferson**: JFFS2 filesystem extraction
- **python-magic**: File type identification

### Firmadyne Integration
FAT integrates with Firmadyne requiring specific component installations:

| Component | Repository | Purpose |
|-----------|------------|---------|
| Firmadyne Core | `github.com/firmadyne/firmadyne` | Firmware emulation framework |
| Firmadyne Database | Downloaded via `download.sh` | Architecture detection database |
| Custom Patches | Applied by `setup.sh` | Python 3 compatibility fixes |

Sources: [setup.sh:12-32](), [setup.sh:34-49]()

## Static QEMU Build Requirements

### Multi-Version QEMU Support
FAT includes pre-built static QEMU binaries for compatibility across Ubuntu versions:

| QEMU Version | Ubuntu Compatibility | Architecture Support |
|--------------|---------------------|---------------------|
| 2.0.0 | Ubuntu 16.04 | ARM, MIPS, MIPSEL |
| 2.5.0 | Ubuntu 16.04/18.04 | ARM, MIPS, MIPSEL |
| 3.0.0 | Ubuntu 18.04/20.04 | ARM, MIPS, MIPSEL |

### QEMU Build Dependencies
```mermaid
graph TB
    subgraph "QEMU Build Process"
        ubuntu_1604["Ubuntu 16.04 Build Environment"]
        build_deps["Build Dependencies"]
        static_config["Static Configuration"]
        target_arch["Target Architectures"]
    end
    
    subgraph "Generated Binaries"
        qemu_200["qemu-system-static-2.0.0"]
        qemu_250["qemu-system-static-2.5.0"]
        qemu_300["qemu-system-static-3.0.0"]
    end
    
    ubuntu_1604 --> build_deps
    build_deps --> static_config
    static_config --> target_arch
    target_arch --> qemu_200
    target_arch --> qemu_250
    target_arch --> qemu_300
```

**Static Build Requirements:**
- Ubuntu 16.04 build environment (for glibc compatibility)
- Build dependencies: `build-dep qemu`
- Static linking configuration
- Target architecture support: ARM, MIPS, MIPSEL

Sources: [README.md:133-182](), [setup.sh:58-69]()

## Privilege Requirements

### Sudo Access Configuration
FAT requires sudo privileges for several operations:

| Operation | Sudo Requirement | Reason |
|-----------|------------------|--------|
| Package Installation | Yes | System package management |
| Network Bridge Setup | Yes | Virtual network configuration |
| Disk Image Mounting | Yes | Loop device management |
| QEMU System Emulation | Yes | Hardware virtualization access |

### Security Considerations
- Sudo password stored in `fat.config` for automation
- Privilege escalation required for network operations
- File system mounting requires root access
- QEMU system mode needs hardware virtualization

```mermaid
graph LR
    fat_config["fat.config"] --> sudo_pass["sudo_password"]
    sudo_pass --> firmadyne_ops["Firmadyne Operations"]
    sudo_pass --> network_setup["Network Setup"]
    sudo_pass --> disk_mount["Disk Mounting"]
    sudo_pass --> qemu_launch["QEMU Launch"]
    
    firmadyne_ops --> root_required["Root Required"]
    network_setup --> root_required
    disk_mount --> root_required
    qemu_launch --> root_required
```

Sources: [README.md:29-35](), [setup.sh:28]()

## Hardware Requirements

### Minimum System Specifications
- **CPU**: 64-bit processor with virtualization support
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 20GB available disk space
- **Network**: Ethernet interface for bridge networking

### Virtualization Support
- **Intel**: VT-x technology required
- **AMD**: AMD-V technology required
- **Nested Virtualization**: Required for VM-based installations
- **KVM Support**: Recommended for optimal QEMU performance

### Architecture Compatibility
FAT supports firmware analysis for multiple target architectures:
- ARM (32-bit and 64-bit)
- MIPS (big-endian and little-endian)
- x86/x86_64
- PowerPC (limited support)

Sources: [README.md:120](), [setup.sh:5]()

---

# Page: Configuration Setup

# Configuration Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fat.config](fat.config)

</details>



This document covers the configuration of the Firmware Analysis Toolkit after initial installation. It explains how to set up the required configuration parameters in `fat.config`, configure sudo access, and establish proper paths for Firmadyne integration. For installation procedures, see [System Requirements](#2.1). For usage after configuration, see [Analyzing Firmware](#3.1).

## Purpose and Scope

The configuration setup process prepares FAT for firmware analysis by establishing authentication credentials and system paths. This configuration is mandatory before running any firmware analysis operations, as FAT requires elevated privileges and must locate the Firmadyne framework installation.

## Configuration File Overview

FAT uses a single configuration file located at `fat.config` in the root directory. This file uses the INI format with a `[DEFAULT]` section containing all configuration parameters.

**Configuration File Structure**
```mermaid
graph LR
    subgraph "Configuration Flow"
        fat_config["fat.config"]
        fat_py["fat.py"]
        reset_py["reset.py"]
        firmadyne_path["Firmadyne Installation"]
    end
    
    fat_config -->|"reads sudo_password"| fat_py
    fat_config -->|"reads firmadyne_path"| fat_py
    fat_config -->|"reads configuration"| reset_py
    fat_py -->|"executes commands in"| firmadyne_path
    reset_py -->|"cleans artifacts in"| firmadyne_path
```

Sources: [fat.config:1-4](), [README.md:29-35]()

## Required Configuration Parameters

The configuration file contains two mandatory parameters that must be set before using FAT:

| Parameter | Purpose | Example Value | Required |
|-----------|---------|---------------|----------|
| `sudo_password` | Provides sudo authentication for automated operations | `attify123` | Yes |
| `firmadyne_path` | Points to the Firmadyne installation directory | `/home/attify/firmware-analysis-toolkit/firmadyne` | Yes |

### sudo_password Parameter

The `sudo_password` parameter enables FAT to execute privileged operations automatically without user interaction. Firmadyne requires elevated privileges for network configuration, disk image creation, and QEMU execution.

**Security Considerations**
- The password is stored in plain text in the configuration file
- Ensure proper file permissions on `fat.config` to prevent unauthorized access
- Consider using a dedicated user account with limited sudo privileges

### firmadyne_path Parameter

The `firmadyne_path` parameter specifies the absolute path to the Firmadyne installation directory. This path is established during the setup process when `setup.sh` clones and configures the Firmadyne repository.

**Path Requirements**
- Must be an absolute path
- Must point to a valid Firmadyne installation
- Directory must contain required Firmadyne scripts and binaries

Sources: [fat.config:2-3](), [README.md:32-34]()

## Configuration Process

The configuration setup follows the installation process and requires manual editing of the `fat.config` file.

**Configuration Workflow**
```mermaid
sequenceDiagram
    participant User
    participant setup_sh as "setup.sh"
    participant fat_config as "fat.config"
    participant fat_py as "fat.py"
    
    Note over User,fat_py: Post-Installation Configuration
    User->>setup_sh: Execute installation
    setup_sh->>fat_config: Set firmadyne_path automatically
    setup_sh->>User: Installation complete
    
    Note over User,fat_py: Manual Configuration Required
    User->>fat_config: Edit sudo_password manually
    User->>fat_py: Attempt to run firmware analysis
    fat_py->>fat_config: Load configuration parameters
    
    alt Configuration Valid
        fat_py->>User: Begin firmware analysis
    else Configuration Invalid
        fat_py->>User: Display configuration error
    end
```

Sources: [README.md:29-35]()

### Step-by-Step Configuration

1. **Locate Configuration File**
   - Navigate to the FAT installation directory
   - Open `fat.config` in a text editor

2. **Set sudo Password**
   - Replace the default password with your system's sudo password
   - Ensure the password matches your user account's sudo credentials

3. **Verify Firmadyne Path**
   - Confirm the `firmadyne_path` points to the correct installation directory
   - The path is typically set automatically by `setup.sh`

4. **Save and Validate**
   - Save the configuration file
   - Test the configuration by running a firmware analysis

**Example Configuration Process**
```bash
# Navigate to FAT directory
cd firmware-analysis-toolkit

# Edit configuration file
nano fat.config

# Verify configuration
ls -la fat.config
```

Sources: [README.md:29-35]()

## Configuration Integration

The configuration system integrates with FAT's core components to provide seamless operation across the firmware analysis pipeline.

**System Configuration Integration**
```mermaid
graph TB
    subgraph "Configuration Layer"
        fat_config["fat.config"]
    end
    
    subgraph "Core Components"
        fat_py["fat.py Main Orchestrator"]
        reset_py["reset.py Cleanup Utility"]
    end
    
    subgraph "Firmadyne Integration"
        extractor["extractor.py"]
        makeImage["makeImage.sh"]
        inferNetwork["inferNetwork.sh"]
        run_script["run.sh"]
    end
    
    subgraph "System Resources"
        sudo_access["Sudo Access"]
        firmadyne_dir["Firmadyne Directory"]
        qemu_builds["QEMU Builds"]
    end
    
    fat_config -->|"provides sudo_password"| fat_py
    fat_config -->|"provides firmadyne_path"| fat_py
    fat_config -->|"provides configuration"| reset_py
    
    fat_py -->|"authenticates with"| sudo_access
    fat_py -->|"executes scripts in"| firmadyne_dir
    fat_py -->|"coordinates"| extractor
    fat_py -->|"coordinates"| makeImage
    fat_py -->|"coordinates"| inferNetwork
    fat_py -->|"coordinates"| run_script
    
    firmadyne_dir -->|"contains"| extractor
    firmadyne_dir -->|"contains"| makeImage
    firmadyne_dir -->|"contains"| inferNetwork
    
    run_script -->|"launches"| qemu_builds
```

Sources: [fat.config:1-4](), [README.md:29-35]()

## Configuration Validation

After completing the configuration setup, validate that FAT can access all required resources and authenticate properly.

### Validation Checklist

- [ ] `fat.config` file exists and is readable
- [ ] `sudo_password` matches system credentials
- [ ] `firmadyne_path` points to valid Firmadyne installation
- [ ] Sudo access works with provided password
- [ ] Firmadyne directory contains required scripts

### Common Configuration Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Incorrect sudo password | Authentication failures during analysis | Update `sudo_password` in configuration |
| Invalid Firmadyne path | Script execution errors | Verify and correct `firmadyne_path` |
| File permission errors | Configuration file not readable | Set proper permissions on `fat.config` |
| Missing Firmadyne components | Script not found errors | Re-run `setup.sh` to reinstall Firmadyne |

### Testing Configuration

Test the configuration by running FAT with a sample firmware file:

```bash
# Test configuration with firmware analysis
./fat.py sample_firmware.bin
```

If configuration is correct, FAT will display the banner and begin firmware extraction. Configuration errors will be reported with specific error messages.

Sources: [README.md:40-48](), [fat.config:1-4]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fat.py](fat.py)

</details>



This guide provides comprehensive instructions for using the Firmware Analysis Toolkit (FAT) to analyze and emulate firmware images. It covers the basic usage workflow, command-line options, and how to interpret results from firmware analysis operations.

For initial system setup and configuration, see [Installation and Setup](#2). For detailed troubleshooting, see [Troubleshooting and Advanced Topics](#5).

## Overview

FAT operates as a command-line tool that automates the firmware analysis process through a series of sequential operations. The tool takes a firmware image as input and produces an emulated environment where the firmware can be executed and analyzed.

### Basic Usage Workflow

The standard firmware analysis workflow follows these steps:

```mermaid
flowchart TD
    A["User executes ./fat.py firmware_file"] --> B["run_extractor()"]
    B --> C["get_next_unused_iid()"]
    C --> D["identify_arch()"]
    D --> E["make_image()"]
    E --> F["infer_network()"]
    F --> G["final_run()"]
    G --> H["QEMU emulation starts"]
    
    B --> B1["extractor.py extracts firmware"]
    D --> D1["getArch.sh identifies architecture"]
    E --> E1["makeImage.sh builds disk image"]
    F --> F1["inferNetwork.sh configures networking"]
    G --> G1["run.sh launches QEMU"]
```

**Firmware Analysis Workflow with Code Functions**

Sources: [fat.py:39-71](), [fat.py:74-89](), [fat.py:92-99](), [fat.py:101-117](), [fat.py:119-142]()

## Command-Line Interface

FAT provides a simple command-line interface through the `fat.py` script:

```bash
./fat.py <firmware_file> [options]
```

### Basic Command Structure

```mermaid
graph LR
    A["./fat.py"] --> B["firmware_file<br/>(required)"]
    A --> C["-q/--qemu<br/>(optional)"]
    
    B --> B1["Path to firmware binary"]
    C --> C1["Specify QEMU version<br/>from qemu-builds/"]
    
    D["fat.py main()"] --> E["argparse.ArgumentParser"]
    E --> F["args.firm_path"]
    E --> G["args.qemu"]
```

**Command-Line Interface Structure**

Sources: [fat.py:144-149](), [fat.py:151-158]()

### Command Options

| Option | Description | Example |
|--------|-------------|---------|
| `firmware_file` | Path to the firmware binary (required) | `./fat.py firmware.bin` |
| `-q, --qemu` | Specify QEMU version from `qemu-builds/` directory | `./fat.py firmware.bin --qemu 2.5.0` |

## Understanding the Analysis Process

### Image ID Management

FAT assigns a unique Image ID to each firmware analysis session. This ID is used throughout the process to track artifacts:

```mermaid
graph TD
    A["get_next_unused_iid()"] --> B["Check scratch/ directory"]
    B --> C["Find unused ID (1-999)"]
    C --> D["Create firmadyne_path/scratch/ID/"]
    
    E["Extract firmware"] --> F["Tag generated by extractor.py"]
    F --> G["Rename TAG.tar.gz to ID.tar.gz"]
    G --> H["Store in firmadyne_path/images/"]
    
    I["Image ID used for:"]
    I --> J["ID.tar.gz (extracted firmware)"]
    I --> K["scratch/ID/ (working directory)"]
    I --> L["scratch/ID/run.sh (launch script)"]
```

**Image ID Management System**

Sources: [fat.py:32-36](), [fat.py:58-68]()

### Process Stages

#### 1. Firmware Extraction
The `run_extractor()` function calls Firmadyne's `extractor.py` to extract the firmware filesystem:

- Input: Original firmware binary
- Process: Uses `binwalk` and related tools to extract filesystem
- Output: Compressed filesystem archive in `images/` directory

#### 2. Architecture Identification  
The `identify_arch()` function determines the target architecture:

- Process: Analyzes extracted binaries using `getArch.sh`
- Supported architectures: `mipseb`, `mipsel`, `armel`, `arm`
- Output: Architecture string for QEMU selection

#### 3. Disk Image Creation
The `make_image()` function builds a QEMU-compatible disk image:

- Process: Creates a bootable disk image using `makeImage.sh`
- Includes: Linux kernel, extracted filesystem, configuration
- Output: QEMU disk image file

#### 4. Network Configuration
The `infer_network()` function sets up network interfaces:

- Process: Analyzes firmware to determine network configuration
- Creates: Bridge interfaces for emulated network access
- Output: Network interface assignments (e.g., `br0`, `br1`)

#### 5. QEMU Execution
The `final_run()` function launches the emulated firmware:

- Generates: Custom `run.sh` script for QEMU execution
- Configures: QEMU command-line parameters
- Provides: Interactive QEMU session

Sources: [fat.py:39-71](), [fat.py:74-89](), [fat.py:92-99](), [fat.py:101-117](), [fat.py:119-142]()

## Output Interpretation

### Standard Output Messages

FAT provides status messages throughout the analysis process:

```
[+] Firmware: firmware_name.bin
[+] Extracting the firmware...
[+] Image ID: 1
[+] Identifying architecture...
[+] Architecture: mipseb
[+] Building QEMU disk image...
[+] Setting up the network connection, please standby...
[+] Network interfaces: [('br0', '192.168.0.1')]
[+] All set! Press ENTER to run the firmware...
```

### Network Interface Information

The network interface output shows assigned IP addresses for accessing the emulated firmware:

- Format: `[('interface_name', 'ip_address')]`
- Common interfaces: `br0`, `br1` (bridge interfaces)
- Access: Use displayed IP addresses to connect to emulated services

### QEMU Control

Once firmware emulation starts, QEMU provides an interactive console:

- **Start emulation**: Press ENTER when prompted
- **Terminate emulation**: Press Ctrl + A, then X
- **Access firmware**: Connect to displayed IP addresses via browser or network tools

Sources: [README.md:39-83](), [fat.py:114-116](), [fat.py:134-141]()

## Advanced Usage

### QEMU Version Selection

FAT supports multiple QEMU versions for compatibility with different firmware types:

```bash
# Use system QEMU (default)
./fat.py firmware.bin

# Use specific QEMU version
./fat.py firmware.bin --qemu 2.5.0
./fat.py firmware.bin --qemu 3.0.0
```

Available versions are located in the `qemu-builds/` directory. For detailed QEMU version management, see [QEMU Version Management](#3.3).

### Configuration Requirements

Before using FAT, ensure proper configuration in `fat.config`:

```ini
[DEFAULT]
sudo_password=your_password
firmadyne_path=/path/to/firmadyne
```

For complete configuration setup, see [Configuration Setup](#2.2).

## Next Steps

- **For step-by-step firmware analysis**: See [Analyzing Firmware](#3.1)
- **For cleanup operations**: See [Cleanup and Reset Operations](#3.2)  
- **For QEMU version issues**: See [QEMU Version Management](#3.3)
- **For troubleshooting**: See [Troubleshooting and Advanced Topics](#5)
- **For command reference**: See [Command Line Reference](#6.2)

Sources: [README.md:17-56](), [fat.py:1-173]()

---

# Page: Analyzing Firmware

# Analyzing Firmware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fat.py](fat.py)

</details>



This document provides a step-by-step guide to analyzing firmware files using the Firmware Analysis Toolkit, explaining the complete workflow from firmware extraction through emulation launch and result interpretation. For information about installation and setup, see [Installation and Setup](#2). For cleanup operations after analysis, see [Cleanup and Reset Operations](#3.2).

## Analysis Workflow Overview

The firmware analysis process in FAT follows a linear pipeline that transforms a firmware binary into a running emulated system. The `fat.py` script orchestrates this process through five main stages, each handled by specific Firmadyne components.

### Analysis Pipeline

```mermaid
flowchart TD
    A[firmware_file] --> B["run_extractor()"]
    B --> C["get_next_unused_iid()"]
    C --> D[image_id]
    D --> E["identify_arch()"]
    E --> F[architecture]
    F --> G["make_image()"]
    G --> H["infer_network()"]
    H --> I["final_run()"]
    I --> J[running_firmware]
    
    B --> K["extractor.py"]
    E --> L["getArch.sh"] 
    G --> M["makeImage.sh"]
    H --> N["inferNetwork.sh"]
    I --> O["run.sh"]
    
    subgraph "Firmadyne Components"
        K
        L
        M
        N
        O
    end
    
    subgraph "File System State"
        P["images/IID.tar.gz"]
        Q["scratch/IID/"]
        R["scratch/IID/run.sh"]
    end
    
    B --> P
    G --> Q
    I --> R
```

Sources: [fat.py:39-71](), [fat.py:74-89](), [fat.py:92-99](), [fat.py:101-117](), [fat.py:119-142]()

## Step-by-Step Analysis Process

### 1. Firmware Extraction

The analysis begins with firmware extraction using the `run_extractor()` function, which calls Firmadyne's `extractor.py` script to decompose the firmware binary into its constituent filesystem components.

```bash
./fat.py firmware_file.bin
```

**Process Details:**
- `extractor.py` uses `binwalk` and associated tools to extract filesystem components
- Extracted content is packaged into a `.tar.gz` file in the `images/` directory
- The system generates a unique Image ID (IID) for tracking this analysis session
- Extraction requires sudo privileges for filesystem operations

**Expected Output:**
```
[+] Firmware: firmware_file.bin
[+] Extracting the firmware...
[+] Image ID: 1
```

Sources: [fat.py:39-71](), [README.md:73-75]()

### 2. Architecture Identification

The `identify_arch()` function determines the target architecture by analyzing the extracted binaries using the `getArch.sh` script.

**Process Details:**
- Analyzes ELF binaries in the extracted filesystem
- Identifies processor architecture (ARM, MIPS, x86, etc.)
- Determines endianness (little-endian vs big-endian)
- Maps architecture to appropriate QEMU system emulator

**Supported Architectures:**
| Architecture | QEMU Target | Common Devices |
|--------------|-------------|----------------|
| `armel` | `qemu-system-arm` | ARM-based routers, IoT devices |
| `mipseb` | `qemu-system-mips` | Big-endian MIPS routers |
| `mipsel` | `qemu-system-mipsel` | Little-endian MIPS devices |

**Expected Output:**
```
[+] Identifying architecture...
[+] Architecture: mipseb
```

Sources: [fat.py:74-89](), [README.md:76-77]()

### 3. QEMU Disk Image Creation

The `make_image()` function builds a bootable disk image using `makeImage.sh`, creating the virtual disk that QEMU will use to boot the firmware.

**Process Details:**
- Creates a disk image file in `scratch/IID/image.raw`
- Installs the extracted filesystem onto the disk image
- Configures the boot process for the target architecture
- Sets up device nodes and system initialization scripts

**Expected Output:**
```
[+] Building QEMU disk image...
```

Sources: [fat.py:92-99](), [README.md:78]()

### 4. Network Configuration

The `infer_network()` function analyzes the firmware's network configuration and creates appropriate virtual network interfaces using `inferNetwork.sh`.

**Process Details:**
- Boots the firmware in a controlled environment to detect network interfaces
- Identifies network configuration patterns
- Creates bridge interfaces for network connectivity
- Generates network interface mappings

**Expected Output:**
```
[+] Setting up the network connection, please standby...
[+] Network interfaces: [('br0', '192.168.0.1')]
```

**Network Interface Types:**
- **br0**: Primary bridge interface, typically the main web interface
- **br1, br2, etc.**: Additional interfaces for multi-homed devices
- **IP addresses**: Automatically assigned based on firmware configuration

Sources: [fat.py:101-117](), [README.md:79-80]()

### 5. Firmware Execution

The `final_run()` function launches the emulated firmware using the generated `run.sh` script, which contains the complete QEMU command line.

### QEMU Version Selection

The system supports multiple QEMU versions through the `qemu-builds/` directory structure:

```mermaid
graph TD
    A["final_run()"] --> B{qemu_dir specified?}
    B -->|Yes| C["qemu-builds/VERSION/"]
    B -->|No| D["system qemu"]
    C --> E["sed -i modify run.sh"]
    E --> F["QEMU=qemu_dir/qemu-system-arch"]
    D --> G["QEMU=qemu-system-arch"]
    F --> H["sudo run.sh"]
    G --> H
    
    subgraph "Architecture Mapping"
        I["armel -> arm"]
        J["mipseb -> mips"] 
        K["mipsel -> mipsel"]
    end
    
    E --> I
    E --> J
    E --> K
```

**Expected Output:**
```
[+] Using qemu-system-arm from /path/to/qemu-builds/2.5.0
[+] All set! Press ENTER to run the firmware...
[+] When running, press Ctrl + A X to terminate qemu
```

Sources: [fat.py:119-142](), [README.md:81-83]()

## Understanding Analysis Results

### Image ID Management

Each firmware analysis session receives a unique Image ID (IID) generated by the `get_next_unused_iid()` function. This ID serves as the primary key for tracking analysis artifacts across the filesystem.

**File Organization:**
```
firmadyne_path/
├── images/
│   └── 1.tar.gz          # Extracted filesystem archive
├── scratch/
│   └── 1/
│       ├── image.raw     # QEMU disk image
│       └── run.sh        # QEMU execution script
```

### Network Access

Once the firmware boots successfully, it becomes accessible through the configured network interfaces:

**Access Methods:**
- **Web Interface**: Browse to displayed IP addresses (e.g., `http://192.168.0.1`)
- **SSH/Telnet**: Connect to management interfaces if enabled
- **Network Services**: Access exposed services on their respective ports

**Troubleshooting Network Issues:**
- If no interfaces appear, increase timeout in `inferNetwork.sh` [README.md:122-126]()
- Multiple interfaces indicate multi-homed devices with separate management networks
- Bridge interfaces are created on the host system for connectivity

Sources: [fat.py:32-36](), [README.md:45-47]()

## Command Line Options

### Basic Usage

```bash
./fat.py firmware_file.bin
```

### QEMU Version Selection

```bash
./fat.py firmware_file.bin --qemu 2.5.0
```

**Available Options:**
| Option | Description | Example |
|--------|-------------|---------|
| `firm_path` | Path to firmware binary | `firmware.bin` |
| `-q, --qemu` | Specific QEMU version | `2.5.0`, `3.0.0` |

The `--qemu` option allows selection of bundled QEMU versions from the `qemu-builds/` directory, which is essential for compatibility with different firmware types and Ubuntu versions.

Sources: [fat.py:144-169](), [README.md:92-116]()

## Error Handling and Recovery

### Common Error Scenarios

**Extraction Failures:**
- `[!] Image extraction failed` indicates issues with `extractor.py`
- Verify firmware file format and binwalk compatibility
- Check file permissions and available disk space

**Image ID Conflicts:**
- `[!] Too many stale images` occurs when `scratch/` directory is full
- Run `reset.py` to clean up previous analysis sessions
- Manually delete contents of `images/` and `scratch/` directories if needed

**QEMU Compatibility Issues:**
- Missing QEMU version directory results in fallback to system QEMU
- ARM firmadyne kernel incompatibility with newer QEMU versions
- Use bundled QEMU versions for better compatibility

Sources: [fat.py:62-65](), [fat.py:155-158](), [README.md:120-121]()

---

# Page: Cleanup and Reset Operations

# Cleanup and Reset Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reset.py](reset.py)

</details>



This document covers the cleanup and reset functionality provided by FAT to manage analysis artifacts and prepare the system for new firmware analysis sessions. The reset utility removes temporary files, extracted firmware data, and emulation artifacts created during previous analysis runs.

For information about the initial setup and configuration, see [Configuration Setup](#2.2). For details about the analysis workflow that creates these artifacts, see [Analyzing Firmware](#3.1).

## Purpose and Scope

The `reset.py` utility provides automated cleanup of Firmadyne artifacts and temporary files created during firmware analysis. This ensures a clean environment for subsequent firmware analysis and prevents disk space accumulation from previous runs.

Sources: [reset.py:1-21]()

## Reset Utility Overview

The reset functionality is implemented as a standalone Python script that integrates with the FAT configuration system. It performs privileged file system operations to remove analysis artifacts that may be owned by root due to the emulation process.

### Core Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `reset.py` | Main cleanup script | Root directory |
| `fat.config` | Configuration source | Root directory |
| `pexpect` module | Sudo automation | External dependency |

Sources: [reset.py:1-21]()

## Configuration Integration

The reset utility reads configuration from the same `fat.config` file used by the main analysis tool, requiring two key parameters:

```
[DEFAULT]
firmadyne_path = /path/to/firmadyne
sudo_password = your_sudo_password
```

The script uses the `ConfigParser` module to extract these values and integrate with the existing configuration management system.

Sources: [reset.py:7-10]()

## Reset Operations

### File System Cleanup Process

```mermaid
sequenceDiagram
    participant User
    participant reset_py as "reset.py"
    participant ConfigParser
    participant pexpect
    participant FileSystem as "File System"

    User->>reset_py: Execute reset.py
    reset_py->>ConfigParser: Read fat.config
    ConfigParser-->>reset_py: Return firmadyne_path, sudo_password
    
    Note over reset_py,FileSystem: Clean Images Directory
    reset_py->>pexpect: spawn sudo rm images/*.tar.gz
    pexpect->>pexpect: Send sudo password
    pexpect->>FileSystem: Remove tar.gz files
    FileSystem-->>pexpect: Cleanup complete
    
    Note over reset_py,FileSystem: Clean Scratch Directory  
    reset_py->>pexpect: spawn sudo rm scratch/*
    pexpect->>pexpect: Send sudo password
    pexpect->>FileSystem: Remove scratch contents
    FileSystem-->>pexpect: Cleanup complete
    
    reset_py->>User: Report completion
```

Sources: [reset.py:12-20]()

### Cleanup Targets

The reset operation removes specific artifact categories:

#### Images Directory Cleanup
- **Target**: `*.tar.gz` files in `firmadyne_path/images/`
- **Purpose**: Remove extracted firmware archives
- **Command**: `sudo rm -rf firmadyne_path/images/*.tar.gz`

#### Scratch Directory Cleanup
- **Target**: All contents of `firmadyne_path/scratch/`
- **Purpose**: Remove temporary build artifacts and intermediate files
- **Command**: `sudo rm -rf firmadyne_path/scratch/*`

Sources: [reset.py:13-19]()

## Privilege Management

### Sudo Automation

The reset utility uses `pexpect` to handle sudo password automation, eliminating the need for manual password entry during cleanup operations:

```mermaid
flowchart TD
    A["reset.py starts"] --> B["Read sudo_password from config"]
    B --> C["Spawn sudo rm command"]
    C --> D["pexpect waits for password prompt"]
    D --> E["Send sudo_password via sendline()"]
    E --> F["Wait for command completion (EOF)"]
    F --> G["Repeat for next cleanup target"]
    G --> H["All cleanup operations complete"]
    
    subgraph "Security Context"
        I["Root-owned files require sudo"]
        J["QEMU emulation creates root files"]
        K["Automated password prevents interaction"]
    end
    
    C --> I
    I --> J
    J --> K
```

Sources: [reset.py:13-19]()

### Security Considerations

- **Password Storage**: Sudo password stored in plain text in `fat.config`
- **Privilege Scope**: Only used for file cleanup operations
- **Command Validation**: Commands are hardcoded to prevent injection

## Usage Workflow

### When to Use Reset

| Scenario | Reason | Timing |
|----------|--------|--------|
| Between analyses | Clean previous artifacts | After completing firmware analysis |
| Disk space management | Remove accumulated files | When storage is limited |
| Troubleshooting | Clear corrupted state | Before retrying failed analysis |
| Development testing | Fresh environment | During tool development |

### Integration with Analysis Cycle

```mermaid
flowchart LR
    A["New Firmware File"] --> B["fat.py Analysis"]
    B --> C["QEMU Emulation"]
    C --> D["Analysis Complete"]
    D --> E["reset.py Cleanup"]
    E --> F["Ready for Next Analysis"]
    F --> A
    
    subgraph "Artifacts Created"
        G["images/*.tar.gz"]
        H["scratch/* files"]
        I["Root-owned files"]
    end
    
    subgraph "Cleanup Actions"
        J["Remove tar.gz archives"]
        K["Clear scratch directory"]
        L["Handle sudo requirements"]
    end
    
    B --> G
    C --> H
    C --> I
    E --> J
    E --> K
    E --> L
```

Sources: [reset.py:1-21]()

## Command Execution

### Basic Usage

```bash
python3 reset.py
```

The script provides console output to indicate progress:

- `[+] Cleaning previous images and created files by firmadyne`
- `[+] All done. Go ahead and run fat.py to continue firmware analysis`

### Error Handling

The script uses `pexpect.EOF` to detect command completion and does not implement explicit error handling for failed cleanup operations.

Sources: [reset.py:12-20]()

## File System Impact

### Directory Structure Before Reset

```
firmadyne_path/
├── images/
│   ├── 1.tar.gz
│   ├── 2.tar.gz
│   └── ...
└── scratch/
    ├── build_artifacts/
    ├── temp_files/
    └── ...
```

### Directory Structure After Reset

```
firmadyne_path/
├── images/
│   └── (empty of .tar.gz files)
└── scratch/
    └── (completely empty)
```

The reset operation preserves directory structure while removing all targeted content, ensuring the file system is ready for subsequent analysis operations.

Sources: [reset.py:13-19]()

---

# Page: QEMU Version Management

# QEMU Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [qemu-builds/README.txt](qemu-builds/README.txt)

</details>



This document covers how the Firmware Analysis Toolkit manages different QEMU versions to ensure compatibility across various Ubuntu platforms and firmware architectures. QEMU version management is critical for successful firmware emulation due to compatibility issues between QEMU versions, host operating systems, and target firmware architectures.

For information about general system configuration, see [Configuration Setup](#2.2). For troubleshooting platform-specific issues, see [Platform Compatibility](#5.1).

## QEMU Version Compatibility Overview

FAT includes multiple statically compiled QEMU versions to address compatibility issues that arise from the complex interaction between QEMU versions, Ubuntu distributions, and firmware architectures. The primary compatibility challenges stem from the ARM firmadyne kernel's incompatibility with newer QEMU versions.

### Compatibility Matrix

| QEMU Version | Ubuntu 16.04 | Ubuntu 18.04 | Ubuntu 20.04 | ARM Support | MIPS Support |
|--------------|--------------|--------------|--------------|-------------|--------------|
| 2.0.0        | ✓            | ✓            | ✓            | ✓           | ✓            |
| 2.5.0        | ✓            | ⚠️           | ⚠️           | ✓           | ✓            |
| 3.0.0        | ✓            | ✓            | ✓            | Limited     | ✓            |
| System QEMU  | ✓            | ❌           | ❌           | ❌          | ✓            |

**Legend:**
- ✓ = Fully supported
- ⚠️ = Works with bundled builds only
- ❌ = Known compatibility issues

Sources: [README.md:120-121](), [README.md:130-131]()

## QEMU Version Selection Architecture

```mermaid
flowchart TD
    A["fat.py"] --> B{"QEMU version specified?"}
    B -->|"--qemu X.Y.Z"| C["qemu-builds/X.Y.Z/"]
    B -->|"No version"| D["System QEMU"]
    
    C --> E["qemu-system-{arch}"]
    D --> F["System qemu-system-{arch}"]
    
    E --> G["Firmware Emulation"]
    F --> G
    
    H["qemu-builds/"] --> I["2.0.0/bin/qemu-system-*"]
    H --> J["2.5.0/bin/qemu-system-*"]
    H --> K["3.0.0/bin/qemu-system-*"]
    
    I --> C
    J --> C
    K --> C
```

**QEMU Version Selection Process**

This diagram shows how FAT selects QEMU versions based on command-line arguments and falls back to system QEMU when no specific version is requested.

Sources: [README.md:92](), [README.md:113](), [qemu-builds/README.txt:1-2]()

## Using Specific QEMU Versions

### Command Line Interface

FAT allows users to specify QEMU versions through the `--qemu` command-line argument:

```bash
./fat.py firmware.bin --qemu 2.5.0
```

When a specific version is requested, FAT outputs the path to the selected QEMU binary:

```
[+] Using qemu-system-arm from /home/attify/firmware-analysis-toolkit/qemu-builds/2.5.0
```

### QEMU Build Directory Structure

```mermaid
graph TD
    A["qemu-builds/"] --> B["2.0.0/"]
    A --> C["2.5.0/"]
    A --> D["3.0.0/"]
    
    B --> E["bin/qemu-system-arm"]
    B --> F["bin/qemu-system-mips"]
    B --> G["bin/qemu-system-mipsel"]
    
    C --> H["bin/qemu-system-arm"]
    C --> I["bin/qemu-system-mips"]
    C --> J["bin/qemu-system-mipsel"]
    
    D --> K["bin/qemu-system-arm"]
    D --> L["bin/qemu-system-mips"]
    D --> M["bin/qemu-system-mipsel"]
```

**QEMU Builds Directory Structure**

Each QEMU version maintains its own directory with statically compiled binaries for supported architectures (ARM, MIPS, MIPSEL).

Sources: [qemu-builds/README.txt:1-2](), [README.md:113]()

## Static QEMU Builds Management

FAT includes pre-compiled static QEMU builds to ensure consistent behavior across different host environments. These builds are statically linked to avoid dependency issues on various Ubuntu distributions.

### Included QEMU Versions

| Version | Primary Use Case | Architecture Support |
|---------|-----------------|---------------------|
| 2.0.0   | Legacy firmware compatibility | arm-softmmu, mips-softmmu, mipsel-softmmu |
| 2.5.0   | Ubuntu 16.04 compatibility | arm-softmmu, mips-softmmu, mipsel-softmmu |
| 3.0.0   | Modern firmware support | arm-softmmu, mips-softmmu, mipsel-softmmu |

### Static Build Benefits

1. **Dependency Isolation**: No reliance on host system QEMU installation
2. **Version Consistency**: Predictable behavior across different environments
3. **Compatibility Assurance**: Tested combinations for known working configurations

Sources: [README.md:135](), [README.md:147](), [README.md:161](), [README.md:175]()

## Building Custom QEMU Versions

FAT provides detailed instructions for building additional static QEMU versions. All builds must be performed on Ubuntu 16.04 due to static compilation requirements with glibc.

### Build Process Flow

```mermaid
sequenceDiagram
    participant User
    participant Ubuntu16
    participant QEMUSource
    participant BuildDir
    participant StaticBinary

    User->>Ubuntu16: "sudo apt build-dep qemu -y"
    Ubuntu16->>QEMUSource: "wget qemu-X.Y.Z.tar.bz2"
    QEMUSource->>Ubuntu16: "tar xf qemu-X.Y.Z.tar.bz2"
    Ubuntu16->>BuildDir: "mkdir qemu-X.Y.Z-build"
    Ubuntu16->>QEMUSource: "./configure --static --target-list=..."
    QEMUSource->>QEMUSource: "make && make install"
    QEMUSource->>StaticBinary: "Static binaries in build dir"
```

**QEMU Static Build Process**

The build process requires Ubuntu 16.04 for proper static linkage with glibc.

### Configuration Parameters

Each QEMU version uses specific configuration parameters optimized for firmware emulation:

**QEMU 2.0.0 Configuration:**
```bash
./configure --prefix=$(realpath ../qemu-2.0.0-build) --static \
  --target-list=arm-softmmu,mips-softmmu,mipsel-softmmu \
  --disable-smartcard-nss --disable-spice --disable-libusb --disable-usb-redir
```

**QEMU 2.5.0 and 3.0.0 Configuration:**
```bash
./configure --prefix=$(realpath ../qemu-X.Y.Z-build) --static \
  --target-list=arm-softmmu,mips-softmmu,mipsel-softmmu \
  --disable-smartcard --disable-libusb --disable-usb-redir
```

### Build Requirements

- **Platform**: Ubuntu 16.04 (required for glibc static linkage)
- **Dependencies**: `sudo apt build-dep qemu -y`
- **Target Architectures**: arm-softmmu, mips-softmmu, mipsel-softmmu
- **Linkage**: Static compilation for portability

Sources: [README.md:137-151](), [README.md:155-165](), [README.md:169-179](), [README.md:182]()

## Architecture-Specific QEMU Selection

FAT automatically selects the appropriate QEMU binary based on the identified firmware architecture:

| Firmware Architecture | QEMU Binary |
|----------------------|-------------|
| `armel` / `arm`      | `qemu-system-arm` |
| `mipseb` / `mips`    | `qemu-system-mips` |
| `mipsel`             | `qemu-system-mipsel` |

The architecture detection process occurs during firmware analysis and determines which QEMU system emulator to invoke.

### QEMU Binary Path Resolution

```mermaid
flowchart LR
    A["Architecture Detection"] --> B{"QEMU Version Specified?"}
    B -->|"Yes"| C["qemu-builds/{version}/bin/qemu-system-{arch}"]
    B -->|"No"| D["System qemu-system-{arch}"]
    
    C --> E["Execute QEMU"]
    D --> E
    
    F["firmadyne_path"] --> G["scripts/run.{arch}.sh"]
    G --> E
```

**QEMU Binary Resolution Process**

This diagram shows how FAT resolves the correct QEMU binary path based on architecture detection and version specification.

Sources: [README.md:109](), [README.md:113](), [README.md:77]()

## Troubleshooting QEMU Version Issues

### Common Compatibility Problems

1. **ARM Kernel Incompatibility**: The ARM firmadyne kernel doesn't work with QEMU 2.11.1+ on Ubuntu 18.04
2. **Static vs System QEMU**: System QEMU installations may have different behavior than static builds
3. **Ubuntu Version Dependencies**: Different Ubuntu versions ship with incompatible QEMU versions

### Resolution Strategies

1. **Use Bundled Builds**: Always prefer `--qemu X.Y.Z` over system QEMU
2. **Version-Specific Selection**: Use QEMU 2.5.0 for ARM firmware on newer Ubuntu versions
3. **Fallback Options**: Try different QEMU versions if emulation fails

### Diagnostic Information

FAT provides diagnostic output showing which QEMU binary is being used:

```
[+] Using qemu-system-arm from /home/attify/firmware-analysis-toolkit/qemu-builds/2.5.0
```

This output helps verify that the correct QEMU version is being invoked for the firmware analysis.

Sources: [README.md:120-121](), [README.md:113]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fat.py](fat.py)
- [setup.sh](setup.sh)

</details>



This document provides a technical overview of the Firmware Analysis Toolkit (FAT) system architecture, detailing the core components, their relationships, and the integration points with external tools. It covers the orchestration layer, data flow pipeline, and file system organization that enables automated firmware emulation.

For installation and setup procedures, see [Installation and Setup](#2). For detailed component implementation, see [Core Components](#4.1). For data flow specifics, see [Data Flow and State Management](#4.2).

## System Overview

FAT is architected as a Python-based orchestration layer that wraps and simplifies the Firmadyne firmware emulation framework. The system eliminates Firmadyne's PostgreSQL database dependency while maintaining full emulation capabilities through a file-system-based approach using Image IDs for state management.

```mermaid
graph TB
    subgraph "FAT_Core" ["FAT Core Layer"]
        fat_py["fat.py<br/>Main Orchestrator"]
        reset_py["reset.py<br/>Cleanup Manager"]
        fat_config["fat.config<br/>Configuration Store"]
        setup_sh["setup.sh<br/>Installation Script"]
    end
    
    subgraph "Firmadyne_Integration" ["Firmadyne Integration Layer"]
        extractor_py["extractor.py<br/>Firmware Extraction"]
        getArch_sh["getArch.sh<br/>Architecture Detection"]
        makeImage_sh["makeImage.sh<br/>Disk Image Creation"]
        inferNetwork_sh["inferNetwork.sh<br/>Network Configuration"]
        run_sh["run.sh<br/>QEMU Launch Script"]
    end
    
    subgraph "External_Tools" ["External Tool Dependencies"]
        binwalk["binwalk<br/>Firmware Analysis"]
        qemu_builds["qemu-builds/<br/>Static QEMU Binaries"]
        system_qemu["System QEMU<br/>Default Emulator"]
    end
    
    subgraph "File_System" ["File System Storage"]
        images_dir["images/<br/>Extracted Firmware"]
        scratch_dir["scratch/<br/>Runtime Artifacts"]
    end
    
    fat_py --> extractor_py
    fat_py --> getArch_sh
    fat_py --> makeImage_sh
    fat_py --> inferNetwork_sh
    fat_py --> run_sh
    fat_py --> fat_config
    
    setup_sh --> binwalk
    setup_sh --> qemu_builds
    setup_sh --> fat_config
    
    reset_py --> images_dir
    reset_py --> scratch_dir
    reset_py --> fat_config
    
    extractor_py --> binwalk
    extractor_py --> images_dir
    
    run_sh --> qemu_builds
    run_sh --> system_qemu
    run_sh --> scratch_dir
```

Sources: [README.md:1-183](), [fat.py:1-173](), [setup.sh:1-76]()

## Core Processing Pipeline

The system implements a sequential processing pipeline managed by the `main()` function in `fat.py`. Each stage corresponds to specific Firmadyne script integration points and maintains state through the Image ID mechanism.

```mermaid
flowchart TD
    start["User Executes<br/>./fat.py firmware.bin"]
    
    subgraph "Extraction_Phase" ["Extraction Phase"]
        run_extractor["run_extractor()<br/>fat.py:39-71"]
        extractor_py_call["extractor.py<br/>Firmadyne Script"]
        get_next_unused_iid["get_next_unused_iid()<br/>fat.py:32-36"]
        image_tgz["Image ID Assignment<br/>images/{iid}.tar.gz"]
    end
    
    subgraph "Analysis_Phase" ["Analysis Phase"]
        identify_arch["identify_arch()<br/>fat.py:74-89"]
        getArch_sh_call["getArch.sh<br/>Firmadyne Script"]
        arch_result["Architecture Detection<br/>(mips, arm, etc.)"]
    end
    
    subgraph "Build_Phase" ["Build Phase"]
        make_image["make_image()<br/>fat.py:92-99"]
        makeImage_sh_call["makeImage.sh<br/>Firmadyne Script"]
        qemu_disk["QEMU Disk Image<br/>scratch/{iid}/"]
    end
    
    subgraph "Network_Phase" ["Network Phase"]
        infer_network["infer_network()<br/>fat.py:101-117"]
        inferNetwork_sh_call["inferNetwork.sh<br/>Firmadyne Script"]
        network_config["Network Interfaces<br/>br0, br1, etc."]
    end
    
    subgraph "Execution_Phase" ["Execution Phase"]
        final_run["final_run()<br/>fat.py:119-142"]
        run_sh_generation["run.sh Generation<br/>scratch/{iid}/run.sh"]
        qemu_launch["QEMU System Launch<br/>Interactive Session"]
    end
    
    start --> run_extractor
    run_extractor --> extractor_py_call
    extractor_py_call --> get_next_unused_iid
    get_next_unused_iid --> image_tgz
    
    image_tgz --> identify_arch
    identify_arch --> getArch_sh_call
    getArch_sh_call --> arch_result
    
    arch_result --> make_image
    make_image --> makeImage_sh_call
    makeImage_sh_call --> qemu_disk
    
    qemu_disk --> infer_network
    infer_network --> inferNetwork_sh_call
    inferNetwork_sh_call --> network_config
    
    network_config --> final_run
    final_run --> run_sh_generation
    run_sh_generation --> qemu_launch
```

Sources: [fat.py:144-172](), [fat.py:39-142]()

## External Tool Integration Architecture

FAT integrates multiple external tools through subprocess management and environment manipulation. The system handles version compatibility and dependency management through the `setup.sh` installation process.

| Tool | Integration Point | Version Management | Configuration |
|------|------------------|-------------------|---------------|
| `binwalk` | [setup.sh:13-32]() | Git clone with patches | deps.sh modifications |
| `firmadyne` | [setup.sh:34-49]() | Git submodule recursive | firmadyne.config editing |
| `QEMU` | [fat.py:106-110](), [fat.py:125-132]() | Multiple static builds | PATH manipulation |
| `extractor.py` | [fat.py:43-56]() | Firmadyne integration | Sudo password handling |

```mermaid
graph TB
    subgraph "Installation_Layer" ["Installation Layer (setup.sh)"]
        binwalk_install["Binwalk Installation<br/>setup.sh:13-32"]
        firmadyne_install["Firmadyne Installation<br/>setup.sh:34-49"]
        qemu_download["QEMU Downloads<br/>setup.sh:58-68"]
        python_fixes["Python 2/3 Compatibility<br/>setup.sh:17-20, 47-48"]
    end
    
    subgraph "Runtime_Integration" ["Runtime Integration (fat.py)"]
        pexpect_spawn["pexpect.spawn()<br/>Process Management"]
        sudo_auth["Sudo Authentication<br/>sudo_pass variable"]
        env_path["Environment PATH<br/>QEMU version selection"]
        config_parser["ConfigParser<br/>fat.config reading"]
    end
    
    subgraph "External_Processes" ["External Processes"]
        extractor_process["extractor.py Process<br/>Firmware Extraction"]
        getarch_process["getArch.sh Process<br/>Architecture Detection"]
        makeimage_process["makeImage.sh Process<br/>Image Building"]
        qemu_process["QEMU Process<br/>System Emulation"]
    end
    
    binwalk_install --> extractor_process
    firmadyne_install --> getarch_process
    firmadyne_install --> makeimage_process
    qemu_download --> qemu_process
    python_fixes --> extractor_process
    
    pexpect_spawn --> extractor_process
    pexpect_spawn --> getarch_process
    pexpect_spawn --> makeimage_process
    pexpect_spawn --> qemu_process
    
    sudo_auth --> extractor_process
    sudo_auth --> makeimage_process
    sudo_auth --> qemu_process
    
    env_path --> qemu_process
    config_parser --> sudo_auth
```

Sources: [setup.sh:1-76](), [fat.py:9-14](), [fat.py:52-53](), [fat.py:96-97](), [fat.py:139-140]()

## File System Organization and State Management

The system uses a file-system-based state management approach centered around Image IDs. This eliminates the PostgreSQL database dependency while maintaining full traceability of firmware analysis artifacts.

```mermaid
graph TB
    subgraph "FAT_Root" ["FAT Root Directory"]
        fat_py_file["fat.py"]
        reset_py_file["reset.py"] 
        fat_config_file["fat.config"]
        setup_sh_file["setup.sh"]
        qemu_builds_dir["qemu-builds/"]
    end
    
    subgraph "Firmadyne_Structure" ["Firmadyne Directory Structure"]
        firmadyne_images["images/<br/>Firmware Archives"]
        firmadyne_scratch["scratch/<br/>Runtime Data"]
        firmadyne_scripts["scripts/<br/>Processing Scripts"]
        firmadyne_sources["sources/<br/>Extractor Tools"]
    end
    
    subgraph "Image_Lifecycle" ["Image ID Lifecycle"]
        unused_iid["get_next_unused_iid()<br/>fat.py:32-36"]
        tag_rename["Tag → Image ID Rename<br/>fat.py:67"]
        scratch_creation["Scratch Directory<br/>{iid}/ creation"]
        run_sh_generation["run.sh Generation<br/>scratch/{iid}/run.sh"]
    end
    
    subgraph "QEMU_Versions" ["QEMU Version Management"]
        qemu_200["2.0.0/<br/>Static Binaries"]
        qemu_250["2.5.0/<br/>Static Binaries"]
        qemu_300["3.0.0/<br/>Static Binaries"]
        system_qemu_fallback["System QEMU<br/>Fallback Option"]
    end
    
    fat_config_file -.-> firmadyne_images
    unused_iid --> tag_rename
    tag_rename --> firmadyne_images
    tag_rename --> scratch_creation
    scratch_creation --> firmadyne_scratch
    scratch_creation --> run_sh_generation
    
    qemu_builds_dir --> qemu_200
    qemu_builds_dir --> qemu_250
    qemu_builds_dir --> qemu_300
    
    run_sh_generation --> qemu_200
    run_sh_generation --> qemu_250
    run_sh_generation --> qemu_300
    run_sh_generation --> system_qemu_fallback
```

Sources: [fat.py:32-67](), [fat.py:120-133](), [setup.sh:55-68]()

## Configuration and State Flow

The system maintains configuration state through the `fat.config` file and runtime state through the Image ID mechanism. Configuration parsing occurs at startup while runtime state evolves through the processing pipeline.

```mermaid
stateDiagram-v2
    [*] --> ConfigLoad
    ConfigLoad --> firmadyne_path_read: ConfigParser.read()
    ConfigLoad --> sudo_password_read: fat.config parsing
    
    firmadyne_path_read --> ImageIDGeneration
    sudo_password_read --> ImageIDGeneration
    
    ImageIDGeneration --> ImageExtraction: get_next_unused_iid()
    ImageExtraction --> ArchitectureDetection: run_extractor()
    ArchitectureDetection --> ImageBuilding: identify_arch()
    ImageBuilding --> NetworkInference: make_image()
    NetworkInference --> QEMUExecution: infer_network()
    QEMUExecution --> InteractiveSession: final_run()
    
    InteractiveSession --> [*]: User terminates
    
    note right of ConfigLoad
        fat.py:11-14
        ConfigParser instance
        Reads fat.config file
    end note
    
    note right of ImageIDGeneration
        fat.py:32-36
        Searches scratch/ directory
        Returns next available ID
    end note
    
    note right of QEMUExecution
        fat.py:119-142
        Modifies run.sh if custom QEMU
        Launches interactive session
    end note
```

Sources: [fat.py:9-14](), [fat.py:32-36](), [fat.py:119-142]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fat.py](fat.py)
- [setup.sh](setup.sh)

</details>



This document provides a detailed technical breakdown of the Firmware Analysis Toolkit's core components, their responsibilities, and how they coordinate to provide automated firmware emulation. It covers the main orchestration logic, installation procedures, and integration mechanisms with external tools.

For information about the complete data flow and state management across these components, see [Data Flow and State Management](#4.2). For user-facing operations and workflow guidance, see [User Guide](#3).

## Main Orchestrator: fat.py

The `fat.py` script serves as the primary entry point and orchestrator for the entire firmware analysis workflow. It coordinates all external tools and manages the complete analysis pipeline from firmware extraction to QEMU emulation.

### Core Workflow Functions

The orchestrator implements a sequential workflow through five main functions:

```mermaid
flowchart TD
    A["`main()`"] --> B["`run_extractor()`"]
    B --> C["`identify_arch()`"]
    C --> D["`make_image()`"]
    D --> E["`infer_network()`"]
    E --> F["`final_run()`"]
    
    G["`get_next_unused_iid()`"] --> B
    H["`show_banner()`"] --> A
    
    subgraph "Configuration Loading"
        I["ConfigParser.read('fat.config')"]
        J["firmadyne_path"]
        K["sudo_password"]
    end
    
    I --> J
    I --> K
    A --> I
```

**Configuration and State Management**

The orchestrator loads configuration through the `ConfigParser` class, reading from `fat.config` to obtain critical paths and credentials:

| Configuration Item | Purpose | Code Reference |
|-------------------|---------|----------------|
| `firmadyne_path` | Location of Firmadyne installation | [fat.py:13]() |
| `sudo_password` | Automated privilege escalation | [fat.py:14]() |

**Workflow Execution Pipeline**

1. **Firmware Extraction** (`run_extractor`): Invokes Firmadyne's `extractor.py` to decompose firmware images and generate compressed filesystem archives
2. **Architecture Detection** (`identify_arch`): Executes `getArch.sh` to determine target CPU architecture
3. **Image Construction** (`make_image`): Calls `makeImage.sh` to build QEMU-compatible disk images
4. **Network Configuration** (`infer_network`): Uses `inferNetwork.sh` to configure network interfaces
5. **Emulation Launch** (`final_run`): Executes the generated `run.sh` script to start QEMU emulation

Sources: [fat.py:1-172]()

### Process Management and Automation

The orchestrator uses the `pexpect` library for automated process interaction, handling password prompts and capturing output from external scripts:

```mermaid
graph LR
    subgraph "Process Orchestration"
        A["pexpect.spawn()"]
        B["child.sendline(sudo_pass)"]
        C["child.expect_exact()"]
        D["child.interact()"]
    end
    
    subgraph "External Scripts"
        E["extractor.py"]
        F["getArch.sh"]
        G["makeImage.sh"]
        H["inferNetwork.sh"]
        I["run.sh"]
    end
    
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    
    B --> A
    C --> A
    D --> A
```

**Image ID Management**

The `get_next_unused_iid()` function implements a simple incrementing strategy to assign unique identifiers to firmware analysis sessions, scanning the `scratch/` directory for available slots.

Sources: [fat.py:32-36](), [fat.py:52-71]()

## Installation and Setup: setup.sh

The `setup.sh` script handles the complete installation process, dependency management, and system configuration required for FAT operation.

### Dependency Installation Strategy

The setup script follows a multi-phase installation approach:

```mermaid
flowchart TD
    A["apt update && apt install"] --> B["binwalk installation"]
    B --> C["Firmadyne setup"]
    C --> D["QEMU builds download"]
    D --> E["Configuration file setup"]
    
    subgraph "System Packages"
        F["python3-pip"]
        G["qemu-system-*"]
        H["networking tools"]
        I["file system tools"]
    end
    
    subgraph "Python Tools"
        J["binwalk + deps"]
        K["python-magic"]
        L["jefferson"]
        M["lzallright"]
    end
    
    subgraph "Emulation Binaries"
        N["qemu-2.0.0"]
        O["qemu-2.5.0"]
        P["qemu-3.0.0"]
    end
    
    A --> F
    A --> G
    A --> H
    A --> I
    
    B --> J
    B --> K
    B --> L
    B --> M
    
    D --> N
    D --> O
    D --> P
```

**Compatibility Patching**

The setup script applies several patches to ensure compatibility across different Ubuntu versions and Python environments:

| Patch Target | Issue Addressed | Implementation |
|-------------|-----------------|----------------|
| `binwalk/deps.sh` | Sasquatch build failure | [setup.sh:17]() |
| `binwalk/deps.sh` | Python 2/3 compatibility | [setup.sh:20]() |
| `binwalk` | ubi_reader integration | [setup.sh:23]() |
| `firmadyne/scripts/getArch.sh` | PostgreSQL dependency removal | [setup.sh:45]() |
| `firmadyne/sources/extractor/extractor.py` | Python 3 migration | [setup.sh:48]() |

Sources: [setup.sh:1-76]()

### External Tool Integration

The setup process integrates multiple external tools with specific configuration requirements:

**Binwalk Integration**
- Clones from ReFirmLabs repository
- Applies compatibility patches for sasquatch and ubi_reader
- Installs additional Python dependencies (python-magic, jefferson)

**Firmadyne Integration**
- Clones with recursive submodule initialization
- Downloads required filesystem databases
- Patches PostgreSQL dependencies out of analysis scripts
- Configures paths in `firmadyne.config`

**QEMU Build Management**
- Downloads pre-compiled static binaries for versions 2.0.0, 2.5.0, and 3.0.0
- Stores in `qemu-builds/` directory for version-specific emulation

Sources: [setup.sh:12-49](), [setup.sh:58-69]()

## External Dependencies Integration

FAT acts as an integration layer between multiple external tools, each serving specific roles in the firmware analysis pipeline:

```mermaid
graph TB
    subgraph "FAT Core"
        A["fat.py"]
        B["setup.sh"]
        C["fat.config"]
    end
    
    subgraph "Firmadyne Framework"
        D["extractor.py"]
        E["getArch.sh"]
        F["makeImage.sh"]
        G["inferNetwork.sh"]
        H["run.sh"]
    end
    
    subgraph "Analysis Tools"
        I["binwalk"]
        J["sasquatch"]
        K["ubi_reader"]
        L["jefferson"]
    end
    
    subgraph "Emulation Layer"
        M["qemu-system-arm"]
        N["qemu-system-mips"]
        O["qemu-system-x86"]
        P["qemu-utils"]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    
    B --> I
    B --> J
    B --> K
    B --> L
    
    D --> I
    H --> M
    H --> N
    H --> O
    
    C --> A
    C --> B
```

**Tool Coordination Mechanisms**

1. **Path Management**: FAT maintains tool locations through configuration and environment variable manipulation
2. **Process Orchestration**: Uses `pexpect` for automated interaction with command-line tools
3. **Version Management**: Supports multiple QEMU versions through the `qemu-builds/` directory structure
4. **Dependency Resolution**: Setup script handles complex dependency chains and compatibility issues

Sources: [fat.py:43-51](), [fat.py:76-89](), [setup.sh:34-49]()

## State Management and File Organization

FAT manages analysis state through a file-based approach, using the Firmadyne directory structure with Image IDs as primary keys:

### Directory Structure and Data Flow

```mermaid
flowchart LR
    subgraph "Input"
        A["firmware.bin"]
    end
    
    subgraph "Firmadyne Directory Structure"
        B["images/"]
        C["scratch/"]
        D["sources/"]
        E["scripts/"]
    end
    
    subgraph "Generated Artifacts"
        F["<image_id>.tar.gz"]
        G["<image_id>/"]
        H["<image_id>/run.sh"]
        I["<image_id>/image.raw"]
    end
    
    A --> B
    B --> F
    C --> G
    G --> H
    G --> I
    
    subgraph "Configuration"
        J["fat.config"]
        K["firmadyne.config"]
    end
    
    J --> B
    J --> C
    K --> D
    K --> E
```

**Image ID Lifecycle Management**

The `get_next_unused_iid()` function implements a simple allocation strategy, scanning for available numeric identifiers in the range 1-999. This ID becomes the primary key for all artifacts related to a specific firmware analysis session.

**Artifact Organization**

| Directory | Contents | Purpose |
|-----------|----------|---------|
| `images/` | `<iid>.tar.gz` files | Extracted filesystem archives |
| `scratch/<iid>/` | `run.sh`, `image.raw`, network configs | Analysis workspace |
| `qemu-builds/` | Static QEMU binaries | Version-specific emulation |

Sources: [fat.py:32-36](), [fat.py:58-71](), [fat.py:119-142]()

## Component Interaction Architecture

The following diagram illustrates the specific code entities and their interaction patterns:

```mermaid
sequenceDiagram
    participant main as "main()"
    participant config as "ConfigParser"
    participant extractor as "run_extractor()"
    participant arch as "identify_arch()"
    participant image as "make_image()"
    participant network as "infer_network()"
    participant run as "final_run()"
    
    main->>config: "config.read('fat.config')"
    config-->>main: "firmadyne_path, sudo_password"
    
    main->>extractor: "run_extractor(firm_path)"
    extractor->>extractor: "get_next_unused_iid()"
    extractor->>extractor: "pexpect.spawn('sudo', extractor.py)"
    extractor-->>main: "image_id"
    
    main->>arch: "identify_arch(image_id)"
    arch->>arch: "pexpect.spawn(getArch.sh)"
    arch-->>main: "architecture"
    
    main->>image: "make_image(arch, image_id)"
    image->>image: "pexpect.spawn('sudo', makeImage.sh)"
    
    main->>network: "infer_network(arch, image_id, qemu_dir)"
    network->>network: "pexpect.spawn(inferNetwork.sh)"
    
    main->>run: "final_run(image_id, arch, qemu_dir)"
    run->>run: "pexpect.spawn('sudo', run.sh)"
    run->>run: "child.interact()"
```

This sequence demonstrates how `fat.py` orchestrates the analysis workflow through function calls, process spawning, and state management using Image IDs as the primary coordination mechanism.

Sources: [fat.py:144-172](), [fat.py:39-71](), [fat.py:74-89](), [fat.py:92-99](), [fat.py:101-117](), [fat.py:119-142]()

---

# Page: Data Flow and State Management

# Data Flow and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fat.py](fat.py)

</details>



This document describes how firmware data flows through the Firmware Analysis Toolkit (FAT) analysis pipeline, how the system manages state using Image IDs, and how data is organized within the file system. This covers the technical mechanics of how firmware progresses from initial upload through emulation, including temporary state management and cleanup operations.

For information about the core components and their integration, see [Core Components](#4.1). For details about configuration and setup, see [Configuration Setup](#2.2).

## Pipeline Data Flow Architecture

FAT processes firmware through a sequential pipeline where each stage produces artifacts consumed by the next stage. The system uses a file-based state management approach rather than a database, with Image IDs serving as the primary key to track firmware artifacts across processing stages.

### Main Processing Pipeline

The firmware analysis pipeline consists of five primary stages executed by `fat.py`:

```mermaid
flowchart TD
    A["run_extractor()"] --> B["get_next_unused_iid()"]
    B --> C["identify_arch()"]
    C --> D["make_image()"] 
    D --> E["infer_network()"]
    E --> F["final_run()"]
    
    G["Firmware File Input"] --> A
    A --> H["images/{iid}.tar.gz"]
    B --> I["Image ID Assignment"]
    C --> J["Architecture Detection"]
    D --> K["scratch/{iid}/image.raw"]
    E --> L["scratch/{iid}/run.sh"]
    F --> M["QEMU Emulation Launch"]
    
    N["reset.py"] --> O["Cleanup images/"]
    N --> P["Cleanup scratch/"]
```

**Data Flow Pipeline Functions**

Sources: [fat.py:39-172]()

### Image ID Management System

The Image ID system provides unique identifiers for each firmware analysis session. Image IDs are generated sequentially and used to organize all artifacts related to a specific firmware analysis.

```mermaid
flowchart TD
    A["get_next_unused_iid()"] --> B["Range Check 1-1000"]
    B --> C{"Directory Exists?<br/>scratch/{i}/"}
    C -->|No| D["Return Image ID {i}"]
    C -->|Yes| E["Increment i"]
    E --> F{"i < 1000?"}
    F -->|Yes| C
    F -->|No| G["Return Empty String"]
    
    H["run_extractor()"] --> I["Extract to images/{tag}.tar.gz"]
    I --> J["Get Next Unused IID"]
    J --> K["Rename to images/{iid}.tar.gz"]
    K --> L["Return Image ID"]
```

The `get_next_unused_iid()` function [fat.py:32-37]() implements a simple sequential ID allocation strategy:

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `get_next_unused_iid()` | Find next available Image ID | String ID (1-999) or empty string |
| Check Logic | Verify `scratch/{i}/` directory doesn't exist | Boolean existence check |
| Range Limit | Prevent infinite loops | Maximum 1000 concurrent analyses |

Sources: [fat.py:32-37](), [fat.py:61-68]()

## File System Organization

FAT organizes data across multiple directories within the Firmadyne installation path, with each Image ID creating its own isolated workspace.

### Directory Structure and State Storage

```mermaid
graph TD
    A["firmadyne_path/"] --> B["images/"]
    A --> C["scratch/"]
    A --> D["sources/extractor/"]
    A --> E["scripts/"]
    
    B --> F["{iid}.tar.gz<br/>Extracted Firmware"]
    C --> G["{iid}/"]
    G --> H["image.raw<br/>QEMU Disk Image"]
    G --> I["run.sh<br/>Launch Script"]
    
    D --> J["extractor.py<br/>Firmware Extraction"]
    E --> K["getArch.sh<br/>Architecture Detection"]
    E --> L["makeImage.sh<br/>Disk Image Creation"]
    E --> M["inferNetwork.sh<br/>Network Setup"]
```

**File System State Management**

| Directory | Purpose | Contents | Cleanup |
|-----------|---------|----------|---------|
| `images/` | Extracted firmware storage | `{iid}.tar.gz` files | `reset.py` removes all |
| `scratch/{iid}/` | Per-analysis workspace | `image.raw`, `run.sh`, logs | `reset.py` removes all |
| `sources/extractor/` | Extraction tools | `extractor.py` binary | Persistent |
| `scripts/` | Processing scripts | Shell scripts for pipeline stages | Persistent |

Sources: [fat.py:13](), [fat.py:50](), [fat.py:58](), [fat.py:120]()

## Pipeline Execution Flow

The pipeline execution follows a strict sequence with error handling and state validation at each stage.

### Stage-by-Stage Processing

```mermaid
sequenceDiagram
    participant User
    participant fat_py as "fat.py"
    participant extractor as "extractor.py"
    participant getArch as "getArch.sh"
    participant makeImage as "makeImage.sh"
    participant inferNetwork as "inferNetwork.sh"
    participant QEMU

    User->>fat_py: "./fat.py firmware.bin"
    fat_py->>extractor: "run_extractor()"
    extractor->>fat_py: "Tag: {uuid}"
    fat_py->>fat_py: "get_next_unused_iid()"
    fat_py->>fat_py: "Rename {tag}.tar.gz to {iid}.tar.gz"
    
    fat_py->>getArch: "identify_arch({iid})"
    getArch->>fat_py: "Architecture: {arch}"
    
    fat_py->>makeImage: "make_image({arch}, {iid})"
    makeImage->>fat_py: "image.raw created"
    
    fat_py->>inferNetwork: "infer_network({arch}, {iid})"
    inferNetwork->>fat_py: "Interfaces: [network_config]"
    inferNetwork->>fat_py: "run.sh generated"
    
    fat_py->>User: "Press ENTER to run firmware"
    User->>fat_py: "ENTER"
    fat_py->>QEMU: "Execute run.sh"
    QEMU->>User: "Interactive emulation"
```

**Error Handling and State Validation**

The pipeline includes validation checks at critical state transitions:

```mermaid
flowchart TD
    A["run_extractor()"] --> B{"image.tgz exists?"}
    B -->|No| C["Return empty string"]
    B -->|Yes| D{"get_next_unused_iid() success?"}
    D -->|No| E["Print stale images error"]
    D -->|Yes| F["Continue to identify_arch()"]
    
    F --> G{"Architecture detected?"}
    G -->|No| H["Pipeline terminates"]
    G -->|Yes| I["Continue to make_image()"]
    
    I --> J["Continue to infer_network()"]
    J --> K{"run.sh generated?"}
    K -->|No| L["Cannot emulate firmware"]
    K -->|Yes| M["Launch QEMU"]
```

Sources: [fat.py:60-71](), [fat.py:121-123](), [fat.py:162-168]()

## State Persistence and Cleanup

FAT uses file-based persistence with explicit cleanup mechanisms to manage disk space and prepare for new analyses.

### Cleanup Operations via reset.py

The system provides cleanup functionality through `reset.py` to remove analysis artifacts:

```mermaid
flowchart TD
    A["reset.py execution"] --> B["Read fat.config"]
    B --> C["Get firmadyne_path"]
    C --> D["Remove images/* files"]
    C --> E["Remove scratch/* directories"]
    D --> F["Ready for new analysis"]
    E --> F
    
    G["Manual cleanup check"] --> H{"Too many stale images?"}
    H -->|Yes| I["run reset.py"]
    H -->|No| J["Continue analysis"]
    I --> J
```

**State Management Strategy**

| Operation | Scope | Impact | Recovery |
|-----------|--------|--------|----------|
| Analysis Run | Creates `{iid}` workspace | Consumes disk space | Automatic cleanup on completion |
| Error/Interrupt | Leaves partial artifacts | Stale files remain | Manual `reset.py` execution |
| Normal Cleanup | Removes all analysis data | Frees disk space | No recovery needed |
| Stale Detection | Check for unused Image IDs | Prevents ID exhaustion | User prompted to run `reset.py` |

The system detects stale images when `get_next_unused_iid()` cannot find available IDs due to leftover directories from previous analyses [fat.py:62-65]().

Sources: [fat.py:32-37](), [fat.py:62-65](), [README.md:51-55]()

---

# Page: Troubleshooting and Advanced Topics

# Troubleshooting and Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.sh](setup.sh)

</details>



This page covers common troubleshooting scenarios, platform compatibility issues, advanced configuration options, and debugging techniques for the Firmware Analysis Toolkit (FAT). For basic installation and usage instructions, see [Installation and Setup](#2) and [User Guide](#3). For platform-specific compatibility information, see [Platform Compatibility](#5.1).

## Common Installation Issues

### Dependency Installation Failures

The most frequent installation problems occur during dependency setup in `setup.sh`. The script applies multiple patches to handle compatibility issues across different Ubuntu versions and Python environments.

**Binwalk Installation Issues**

FAT patches the binwalk installation process to address several upstream issues:

| Issue | Fix Applied | Lines in setup.sh |
|-------|-------------|-------------------|
| Sasquatch build failure | Apply GitHub patch 47 | [setup.sh:17]() |
| Python 2 dependency on Ubuntu 20.04 | Change to python3 in deps.sh | [setup.sh:20]() |
| ubi_reader branch name change | Apply GitHub patch 639 | [setup.sh:23]() |
| Missing lzallright dependency | Install via pip | [setup.sh:26]() |

**PostgreSQL Database Errors**

FAT eliminates the PostgreSQL dependency by commenting out database operations in Firmadyne scripts. If you encounter `psql` command errors, verify that the patching was successful:

```bash
grep -n "psql" firmadyne/scripts/getArch.sh
# Should show commented out psql commands
```

Sources: [setup.sh:45](), [README.md:15]()

### Permission and Sudo Issues

FAT requires sudo privileges for network interface creation and QEMU operations. Common permission-related problems:

**Sudo Password Configuration**

The `fat.config` file must contain a valid sudo password:

```ini
[DEFAULT]
sudo_password=your_actual_password
firmadyne_path=/path/to/firmadyne
```

**Network Interface Creation Failures**

If network setup fails, check that your user has permission to create bridge interfaces and that the required packages are installed:

```bash
sudo brctl show  # Verify bridge utilities work
sudo tunctl -t test  # Test tun/tap interface creation
```

Sources: [README.md:29-35](), [fat.config]()

## Runtime and Emulation Issues

### Architecture Detection Problems

FAT uses Firmadyne's `getArch.sh` script to identify firmware architecture. Detection can fail due to:

#### Troubleshooting Architecture Detection

```mermaid
flowchart TD
    A["firmware_file"] --> B["extractor.py"]
    B --> C["getArch.sh"]
    C --> D{"Architecture detected?"}
    D -->|Yes| E["mips/mipseb/arm/x86"]
    D -->|No| F["Check extraction logs"]
    F --> G["Verify binwalk output"]
    G --> H["Manual architecture override"]
    
    E --> I["makeImage.sh"]
    I --> J["inferNetwork.sh"]
    J --> K["run.sh with QEMU"]
    
    H --> I
```

**Manual Architecture Override**

If automatic detection fails, you can manually specify the architecture by modifying the Firmadyne workflow or examining the extracted filesystem manually.

Sources: [README.md:76-77](), [firmadyne/scripts/getArch.sh]()

### Network Interface Detection Issues

Network interface detection is performed by `inferNetwork.sh` with a default 60-second timeout. Common issues include:

**Timeout Too Short**

If no network interfaces are detected, increase the timeout value:

```bash
# Edit firmadyne/scripts/inferNetwork.sh
# Change from:
timeout --preserve-status --signal SIGINT 60 "${SCRIPT_DIR}/run.${ARCH}.sh" "${IID}"
# To:
timeout --preserve-status --signal SIGINT 120 "${SCRIPT_DIR}/run.${ARCH}.sh" "${IID}"
```

**Network Configuration Debugging**

```mermaid
graph TD
    A["inferNetwork.sh"] --> B["run.ARCH.sh"]
    B --> C["QEMU boot"]
    C --> D{"Network interfaces found?"}
    D -->|Yes| E["Bridge creation br0, br1, etc."]
    D -->|No| F["Increase timeout"]
    F --> G["Check QEMU boot logs"]
    G --> H["Verify kernel compatibility"]
    
    E --> I["IP assignment"]
    I --> J["Ready for access"]
```

Sources: [README.md:122-126]()

### QEMU Version Compatibility

FAT supports multiple QEMU versions to handle compatibility issues across different platforms and firmware types.

#### QEMU Version Selection Matrix

| Ubuntu Version | Default QEMU | Recommended Static Build | Architecture Support |
|----------------|--------------|--------------------------|---------------------|
| 16.04 | 2.5.0 | 2.5.0 | All (arm, mips, mipsel) |
| 18.04 | 2.11.1 | 2.5.0 or 3.0.0 | Limited with system QEMU |
| 20.04 | 4.2+ | 3.0.0 | Use static builds |

**Using Specific QEMU Versions**

```bash
./fat.py firmware.bin --qemu 2.5.0  # Use bundled 2.5.0
./fat.py firmware.bin --qemu 3.0.0  # Use bundled 3.0.0
./fat.py firmware.bin               # Use system QEMU
```

**ARM Firmware Kernel Issues**

The ARM Firmadyne kernel has known compatibility issues with newer QEMU versions. Use QEMU 2.5.0 for ARM firmware:

```bash
./fat.py arm_firmware.bin --qemu 2.5.0
```

Sources: [README.md:120-121](), [README.md:92-117](), [qemu-builds/]()

## Platform-Specific Issues

### Ubuntu 20.04 Compatibility

Ubuntu 20.04 support required significant patching due to Python 2 deprecation:

#### Python 2/3 Migration Issues

```mermaid
graph LR
    A["Ubuntu 20.04"] --> B["Python 2 deprecated"]
    B --> C["binwalk deps.sh patches"]
    C --> D["extractor.py python3 shebang"]
    D --> E["makeNetwork.py python3 shebang"]
    
    F["Firmadyne scripts"] --> G["Python 2 dependencies"]
    G --> H["Runtime failures"]
    H --> I["setup.sh patches applied"]
    I --> J["Python 3 compatibility"]
```

The setup script applies these fixes automatically:

1. Changes Python requirement in binwalk dependencies
2. Updates shebang lines in Firmadyne scripts
3. Installs Python 3 compatible packages

Sources: [setup.sh:19-20](), [setup.sh:47-48](), [README.md:130-131]()

### Virtual Machine Recommendations

FAT is designed to run in a controlled environment. Virtual machine setup considerations:

**Recommended VM Configuration**

| Component | Specification | Reason |
|-----------|---------------|---------|
| OS | Ubuntu 18.04/20.04 | Tested compatibility |
| RAM | 4GB minimum | QEMU emulation overhead |
| Storage | 20GB+ | Firmware extraction artifacts |
| Network | Bridge mode | Access to emulated firmware |

**Docker/Container Limitations**

FAT requires kernel modules and network interface creation that may not work in containerized environments. Use full VMs for best compatibility.

Sources: [README.md:19]()

## Advanced Configuration Options

### Custom QEMU Builds

FAT includes static QEMU builds for compatibility, but you can build custom versions for specific requirements.

#### Building Static QEMU

The repository includes build instructions for creating static QEMU binaries on Ubuntu 16.04:

**Build Process Overview**

```mermaid
flowchart TD
    A["Ubuntu 16.04 VM"] --> B["Install build dependencies"]
    B --> C["Download QEMU source"]
    C --> D["Configure with static flags"]
    D --> E["Compile for target architectures"]
    E --> F["Install to build directory"]
    
    G["Target Architectures"] --> H["arm-softmmu"]
    G --> I["mips-softmmu"]
    G --> J["mipsel-softmmu"]
    
    H --> E
    I --> E
    J --> E
```

**QEMU 2.5.0 Build Configuration**

```bash
./configure --prefix=$(realpath ../qemu-2.5.0-build) \
  --static \
  --target-list=arm-softmmu,mips-softmmu,mipsel-softmmu \
  --disable-smartcard \
  --disable-libusb \
  --disable-usb-redir
```

Sources: [README.md:155-164]()

### Firmadyne Configuration Customization

Advanced users can modify Firmadyne behavior by editing configuration files and scripts:

**Key Configuration Points**

| File | Purpose | Common Modifications |
|------|---------|---------------------|
| `firmadyne.config` | Core Firmadyne settings | FIRMWARE_DIR path |
| `scripts/inferNetwork.sh` | Network detection | Timeout values |
| `scripts/makeImage.sh` | Disk image creation | Size limits |
| `sources/extractor/extractor.py` | Firmware extraction | File type support |

Sources: [setup.sh:42](), [firmadyne/firmadyne.config]()

## Debugging Techniques

### Log Analysis and Verbose Output

FAT provides limited debugging output by default. To get more detailed information:

**Enable Verbose Logging**

Modify the Firmadyne scripts to add debug output or run components individually:

```bash
# Run extraction manually
cd firmadyne
python3 sources/extractor/extractor.py -b brand -f firmware.bin -r rootfs -k kernel

# Test architecture detection
./scripts/getArch.sh path/to/extracted/filesystem

# Test image creation
./scripts/makeImage.sh 1 /path/to/kernel
```

### Component Isolation Testing

Test individual components to isolate issues:

#### FAT Component Debugging Flow

```mermaid
graph TD
    A["fat.py failure"] --> B{"Which component failed?"}
    B -->|Extraction| C["Test binwalk directly"]
    B -->|Architecture| D["Run getArch.sh manually"]
    B -->|Image build| E["Test makeImage.sh"]
    B -->|Network| F["Run inferNetwork.sh"]
    B -->|QEMU| G["Test QEMU binary directly"]
    
    C --> H["Check binwalk dependencies"]
    D --> I["Verify filesystem extraction"]
    E --> J["Check disk space and permissions"]
    F --> K["Increase timeout values"]
    G --> L["Try different QEMU version"]
```

**Manual Component Testing**

```bash
# Test binwalk extraction
binwalk -e firmware.bin

# Test QEMU binary
./qemu-builds/2.5.0/qemu-system-arm --version

# Test network tools
sudo brctl show
sudo tunctl -t test-interface
```

Sources: [fat.py](), [firmadyne/scripts/]()

### File System and Artifact Inspection

Understanding FAT's file organization helps with debugging:

**Key Directories**

| Directory | Contents | Debugging Use |
|-----------|----------|---------------|
| `firmadyne/images/` | Extracted firmware and disk images | Check extraction results |
| `firmadyne/scratch/` | Temporary build files | Monitor build process |
| `qemu-builds/` | Static QEMU binaries | Verify QEMU availability |
| `binwalk/_*extracted/` | Binwalk extraction output | Raw firmware analysis |

**Cleanup and Reset**

Use `reset.py` to clean up artifacts between debugging sessions:

```bash
./reset.py  # Removes firmadyne/images/* and scratch/*
```

Sources: [reset.py](), [firmadyne/]()

---

# Page: Platform Compatibility

# Platform Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.sh](setup.sh)

</details>



This document covers platform compatibility requirements, supported operating systems, and common compatibility issues encountered when installing and running the Firmware Analysis Toolkit. It provides troubleshooting guidance for Python version conflicts, Ubuntu distribution compatibility, and QEMU version management across different platforms.

For general installation procedures, see [Installation and Setup](#2). For QEMU-specific version management, see [QEMU Version Management](#3.3).

## Supported Platforms Overview

FAT has been tested and verified to work on specific Ubuntu distributions with particular version requirements for Python and QEMU. The toolkit's compatibility matrix is determined by the underlying dependencies of Firmadyne and binwalk.

| Platform | Status | Python Requirements | QEMU Compatibility | Notes |
|----------|--------|-------------------|-------------------|--------|
| Ubuntu 16.04 | ✅ Fully Supported | Python 2.7 + 3.5+ | System QEMU 2.5.0 works | Recommended base platform |
| Ubuntu 18.04 | ✅ Supported | Python 2.7 + 3.6+ | System QEMU 2.11.1 has issues | Use bundled QEMU |
| Ubuntu 20.04 | ✅ Supported | Python 2.7 + 3.8+ | System QEMU 4.2+ has issues | Requires binwalk patches |
| Ubuntu 22.04+ | ⚠️ Experimental | Python 2.7 + 3.10+ | Untested | May require additional patches |

Sources: [README.md:19-21](), [README.md:120-121](), [README.md:130-131]()

## Ubuntu Version Compatibility

### Ubuntu 20.04 Support

Ubuntu 20.04 initially had compatibility issues that have been resolved through automated patching in the setup process. The main challenges were Python 2 dependencies in binwalk and its sub-dependencies.

```mermaid
flowchart TD
    A["Ubuntu 20.04 Installation"] --> B["setup.sh execution"]
    B --> C["Binwalk dependency issues"]
    C --> D["Python 2/3 compatibility patches"]
    D --> E["sasquatch build patch"]
    D --> F["ubi_reader branch fix"]
    D --> G["deps.sh Python version fix"]
    E --> H["Successful installation"]
    F --> H
    G --> H
    
    I["Manual interventions applied"] --> J["sed command patches"]
    J --> K["wget and patch commands"]
    K --> L["pip install workarounds"]
```

The setup script automatically applies several patches to resolve Ubuntu 20.04 compatibility:

- **Sasquatch build fix**: Applied via patch from GitHub pull request
- **Python version correction**: Changes `python` to `python3` in dependency scripts
- **ubi_reader branch fix**: Addresses branch name changes in the repository
- **Additional pip installations**: Installs missing dependencies like `lzallright`

Sources: [setup.sh:16-17](), [setup.sh:19-20](), [setup.sh:22-23](), [setup.sh:25-26]()

### Ubuntu 18.04 and 16.04 Support

These versions have native compatibility with most FAT components but require specific QEMU version management.

```mermaid
graph TB
    subgraph "Ubuntu 16.04"
        A["Native QEMU 2.5.0"] --> B["ARM kernel compatibility"]
        B --> C["Full functionality"]
    end
    
    subgraph "Ubuntu 18.04"
        D["System QEMU 2.11.1"] --> E["ARM kernel incompatibility"]
        E --> F["Use bundled QEMU 2.5.0"]
        F --> G["Full functionality"]
    end
    
    subgraph "Bundled QEMU Versions"
        H["qemu-builds/2.0.0/"]
        I["qemu-builds/2.5.0/"]
        J["qemu-builds/3.0.0/"]
    end
    
    F --> I
    C --> H
    C --> I
    G --> H
    G --> I
    G --> J
```

Sources: [README.md:120-121](), [setup.sh:60-67]()

## Python Version Compatibility

FAT requires both Python 2 and Python 3 to be installed simultaneously due to mixed dependencies across the toolkit components.

### Python Version Requirements

```mermaid
flowchart LR
    subgraph "FAT Core Components"
        A["fat.py"] --> B["Python 3 required"]
        C["reset.py"] --> B
    end
    
    subgraph "Firmadyne Dependencies"
        D["extractor.py"] --> E["Python 2 → Python 3 patched"]
        F["makeNetwork.py"] --> E
    end
    
    subgraph "Binwalk Dependencies"
        G["binwalk core"] --> H["Python 2/3 compatible"]
        I["sasquatch"] --> J["Python 2 build system"]
        K["ubi_reader"] --> L["Python 3 + poetry"]
        M["jefferson"] --> N["Python 3"]
    end
    
    O["System Requirements"] --> P["python2.7 + python3.x"]
    P --> B
    P --> E
    P --> H
    P --> J
    P --> L
    P --> N
```

### Python Compatibility Patches

The setup script applies several patches to ensure Python 2/3 compatibility:

1. **Firmadyne Script Updates**: Changes shebang lines from `python` to `python3`
2. **Binwalk Dependency Fixes**: Updates dependency installation scripts to use Python 3
3. **Manual Dependency Installation**: Installs Python 3 versions of critical packages

Sources: [setup.sh:47-48](), [setup.sh:19-20](), [setup.sh:29-31]()

## QEMU Compatibility Matrix

FAT supports multiple QEMU versions to handle compatibility issues across different Ubuntu distributions and firmware architectures.

### QEMU Version Support

```mermaid
graph TB
    subgraph "Static QEMU Builds"
        A["qemu-builds/2.0.0/"] --> B["qemu-system-arm"]
        A --> C["qemu-system-mips"]
        A --> D["qemu-system-mipsel"]
        
        E["qemu-builds/2.5.0/"] --> F["qemu-system-arm"]
        E --> G["qemu-system-mips"]
        E --> H["qemu-system-mipsel"]
        
        I["qemu-builds/3.0.0/"] --> J["qemu-system-arm"]
        I --> K["qemu-system-mips"]
        I --> L["qemu-system-mipsel"]
    end
    
    subgraph "System QEMU"
        M["System Installation"] --> N["Version dependent compatibility"]
        N --> O["Ubuntu 16.04: Compatible"]
        N --> P["Ubuntu 18.04: Issues with ARM"]
        N --> Q["Ubuntu 20.04: Major compatibility issues"]
    end
    
    subgraph "fat.py Selection Logic"
        R["--qemu version flag"] --> S["Use specific static build"]
        T["No version specified"] --> U["Use system QEMU"]
        U --> V["Fallback to compatible static build"]
    end
```

### QEMU Build Process

For users who need to compile custom QEMU versions, the system supports static compilation on Ubuntu 16.04:

| QEMU Version | Configure Options | Target Architectures | Build Requirements |
|--------------|------------------|---------------------|-------------------|
| 2.0.0 | `--static --disable-smartcard-nss --disable-spice` | arm, mips, mipsel | Ubuntu 16.04 build-dep |
| 2.5.0 | `--static --disable-smartcard --disable-libusb` | arm, mips, mipsel | Ubuntu 16.04 build-dep |
| 3.0.0 | `--static --disable-smartcard --disable-libusb` | arm, mips, mipsel | Ubuntu 16.04 build-dep |

Sources: [README.md:137-179](), [setup.sh:58-68]()

## Common Compatibility Issues

### Dependency Installation Failures

The most common compatibility issues arise during the dependency installation phase:

```mermaid
flowchart TD
    A["setup.sh execution"] --> B["Dependency installation"]
    B --> C{{"Binwalk installation"}}
    C -->|Success| D["Firmadyne setup"]
    C -->|Failure| E["Python 2/3 conflict"]
    E --> F["Apply Python 3 patches"]
    F --> G["Retry installation"]
    G --> D
    
    D --> H{{"Sasquatch compilation"}}
    H -->|Success| I["QEMU download"]
    H -->|Failure| J["Apply sasquatch patch"]
    J --> K["Manual build fix"]
    K --> I
    
    I --> L{{"ubi_reader installation"}}
    L -->|Success| M["Installation complete"]
    L -->|Failure| N["Branch/poetry issues"]
    N --> O["Apply ubi_reader patch"]
    O --> P["Install lzallright manually"]
    P --> M
```

### Network Interface Detection Issues

Some firmware may not properly detect network interfaces due to timing issues:

- **Symptom**: No network interfaces detected during emulation
- **Solution**: Increase timeout value in `scripts/inferNetwork.sh`
- **Configuration**: Change timeout from 60 seconds to higher value

Sources: [README.md:122-126]()

### Architecture-Specific QEMU Issues

Different firmware architectures may require specific QEMU versions:

| Architecture | Recommended QEMU | Compatibility Issues |
|--------------|------------------|---------------------|
| ARM | 2.5.0 static build | System QEMU 2.11.1+ incompatible |
| MIPS | 2.0.0 or 2.5.0 | Generally compatible |
| MIPSEL | 2.0.0 or 2.5.0 | Generally compatible |

### Troubleshooting Workflow

```mermaid
flowchart TD
    A["Installation/Runtime Issue"] --> B{{"Issue Type"}}
    B -->|Python Error| C["Check Python versions"]
    B -->|QEMU Error| D["Check QEMU version"]
    B -->|Network Error| E["Check network timeout"]
    B -->|Extraction Error| F["Check binwalk installation"]
    
    C --> G["Verify Python 2 + 3 installed"]
    G --> H["Re-run setup.sh"]
    
    D --> I["Try different QEMU version"]
    I --> J["Use --qemu flag"]
    
    E --> K["Increase inferNetwork.sh timeout"]
    
    F --> L["Reinstall binwalk dependencies"]
    L --> M["Apply compatibility patches"]
```

Sources: [setup.sh:1-76](), [README.md:118-131]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fat.config](fat.config)
- [fat.py](fat.py)
- [reset.py](reset.py)

</details>



This section provides complete reference documentation for the Firmware Analysis Toolkit's configuration options, command-line interfaces, file formats, and system integration points. This reference covers the technical specifications needed for advanced usage and integration scenarios.

For step-by-step usage instructions, see [User Guide](#3). For detailed configuration examples, see [Configuration File Reference](#6.1). For complete command-line documentation, see [Command Line Reference](#6.2).

## System Components Overview

The FAT system consists of three main executable components and one configuration file that work together to orchestrate firmware analysis:

```mermaid
graph TB
    subgraph "Executable Components"
        fat_py["fat.py<br/>Main Analysis Script"]
        reset_py["reset.py<br/>Cleanup Utility"] 
        setup_sh["setup.sh<br/>Installation Script"]
    end
    
    subgraph "Configuration"
        fat_config["fat.config<br/>System Configuration"]
    end
    
    subgraph "Key Variables"
        firmadyne_path["firmadyne_path"]
        sudo_password["sudo_password"]
    end
    
    fat_py --> fat_config
    reset_py --> fat_config
    fat_config --> firmadyne_path
    fat_config --> sudo_password
    
    fat_py -.->|"args.firm_path<br/>args.qemu"| fat_py
    setup_sh -.->|"modifies"| fat_config
```

Sources: [fat.py:11-14](), [reset.py:7-10](), [fat.config:1-4]()

## Configuration Schema

The configuration system uses Python's `ConfigParser` format with a `DEFAULT` section containing system-wide settings:

| Configuration Key | Type | Required | Purpose | Code Reference |
|------------------|------|----------|---------|----------------|
| `sudo_password` | string | Yes | Password for sudo operations | [fat.py:14](), [reset.py:10]() |
| `firmadyne_path` | path | Yes | Absolute path to Firmadyne installation | [fat.py:13](), [reset.py:9]() |

```mermaid
graph LR
    subgraph "fat.config Structure"
        DEFAULT["[DEFAULT]"]
        sudo_pass["sudo_password=value"]
        firmadyne["firmadyne_path=value"]
    end
    
    subgraph "Code Usage"
        config_reader["ConfigParser.read()"]
        sudo_var["sudo_pass variable"]
        path_var["firmadyne_path variable"]
    end
    
    DEFAULT --> sudo_pass
    DEFAULT --> firmadyne
    config_reader --> sudo_var
    config_reader --> path_var
    sudo_pass -.-> sudo_var
    firmadyne -.-> path_var
```

Sources: [fat.config:1-4](), [fat.py:11-14](), [reset.py:7-10]()

## File System Layout

The system operates with a specific directory structure that integrates with the Firmadyne framework:

```mermaid
graph TB
    subgraph "FAT Root Directory"
        fat_py_file["fat.py"]
        reset_py_file["reset.py"]
        fat_config_file["fat.config"]
        qemu_builds["qemu-builds/"]
    end
    
    subgraph "Firmadyne Directory Structure"
        firmadyne_root["firmadyne_path/"]
        images_dir["images/"]
        scratch_dir["scratch/"]
        sources_dir["sources/"]
        scripts_dir["scripts/"]
    end
    
    subgraph "Generated Files"
        image_files["*.tar.gz files"]
        scratch_subdirs["numbered subdirectories"]
        run_sh["run.sh scripts"]
    end
    
    firmadyne_root --> images_dir
    firmadyne_root --> scratch_dir
    firmadyne_root --> sources_dir
    firmadyne_root --> scripts_dir
    
    images_dir --> image_files
    scratch_dir --> scratch_subdirs
    scratch_subdirs --> run_sh
```

Sources: [fat.py:34-35](), [fat.py:50](), [fat.py:120](), [reset.py:13](), [reset.py:17]()

### Key Directory Functions

| Directory | Purpose | Cleanup | Code Reference |
|-----------|---------|---------|----------------|
| `{firmadyne_path}/images/` | Stores extracted firmware images as `{image_id}.tar.gz` | `reset.py` removes `*.tar.gz` | [fat.py:50](), [reset.py:13]() |
| `{firmadyne_path}/scratch/` | Temporary processing for each image ID | `reset.py` removes all contents | [fat.py:34](), [reset.py:17]() |
| `{firmadyne_path}/scratch/{image_id}/` | Per-analysis workspace containing `run.sh` | Auto-created during analysis | [fat.py:120]() |
| `qemu-builds/` | Static QEMU binary distributions | Manual management | [fat.py:154]() |

## Command Line Interface Specifications

### fat.py Arguments

The main analysis script uses `argparse` for command line processing:

```mermaid
graph LR
    subgraph "Required Arguments"
        firm_path["firm_path<br/>Firmware file path"]
    end
    
    subgraph "Optional Arguments"
        qemu_arg["-q, --qemu<br/>QEMU version"]
    end
    
    subgraph "Processing Logic"
        path_validation["File existence check"]
        qemu_validation["qemu-builds/ directory check"]
    end
    
    firm_path --> path_validation
    qemu_arg --> qemu_validation
    
    qemu_validation -.->|"fallback"| system_qemu["System QEMU"]
```

Sources: [fat.py:146-149](), [fat.py:151-158]()

### reset.py Interface

The cleanup utility has no command line arguments and operates on configuration only:

| Operation | Target | Method | Code Reference |
|-----------|--------|--------|----------------|
| Remove firmware images | `{firmadyne_path}/images/*.tar.gz` | `sudo rm -rf` | [reset.py:13]() |
| Remove scratch data | `{firmadyne_path}/scratch/*` | `sudo rm -rf` | [reset.py:17]() |

## Integration Points

### Firmadyne Script Integration

FAT orchestrates multiple Firmadyne scripts in sequence:

```mermaid
sequenceDiagram
    participant fat_py as "fat.py"
    participant extractor as "extractor.py"
    participant getArch as "getArch.sh"
    participant makeImage as "makeImage.sh"
    participant inferNetwork as "inferNetwork.sh"
    participant run_sh as "run.sh"
    
    fat_py->>extractor: "firmware_file images_dir"
    extractor-->>fat_py: "Tag: {hash}"
    
    fat_py->>getArch: "image_id.tar.gz"
    getArch-->>fat_py: "Architecture: {arch}"
    
    fat_py->>makeImage: "image_id arch"
    makeImage-->>fat_py: "disk image created"
    
    fat_py->>inferNetwork: "image_id arch"
    inferNetwork-->>fat_py: "Interfaces: {interfaces}"
    
    fat_py->>run_sh: "execute with sudo"
    run_sh-->>fat_py: "QEMU interactive session"
```

Sources: [fat.py:43-71](), [fat.py:74-89](), [fat.py:92-99](), [fat.py:101-117](), [fat.py:119-142]()

### Image ID Management

The system uses a simple integer-based Image ID allocation scheme:

| Function | Purpose | Range | Code Reference |
|----------|---------|-------|----------------|
| `get_next_unused_iid()` | Find next available Image ID | 1-999 | [fat.py:32-36]() |
| Image ID validation | Check for directory conflicts | Scratch directory existence | [fat.py:34]() |
| File naming | Map Image ID to file paths | `{image_id}.tar.gz` format | [fat.py:67]() |

## Return Codes and Error Handling

### Exit Conditions

| Condition | Behavior | Code Location |
|-----------|----------|---------------|
| Successful analysis | Interactive QEMU session | [fat.py:141]() |
| Extraction failure | Print error message, continue | [fat.py:162-163]() |
| Too many stale images | Print cleanup instructions, return empty | [fat.py:63-65]() |
| Missing run.sh | Print error message, return | [fat.py:121-123]() |

### Error Messages

The system provides specific error messages for common failure scenarios:

```mermaid
flowchart TD
    start["fat.py execution"] --> extract["run_extractor()"]
    extract --> check_image{"Image extracted?"}
    check_image -->|No| error1["Image extraction failed"]
    check_image -->|Yes| check_stale{"Too many stale images?"}
    check_stale -->|Yes| error2["Please run reset.py"]
    check_stale -->|No| check_runsh{"run.sh exists?"}
    check_runsh -->|No| error3["Cannot emulate firmware"]
    check_runsh -->|Yes| success["Interactive QEMU"]
```

Sources: [fat.py:63-65](), [fat.py:121-123](), [fat.py:162-163]()

---

# Page: Configuration File Reference

# Configuration File Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fat.config](fat.config)

</details>



This document provides complete reference documentation for the `fat.config` configuration file used by the Firmware Analysis Toolkit (FAT). The configuration file controls system-wide settings for firmware analysis operations, including authentication credentials and tool paths.

For information about initial system setup and configuration, see [Configuration Setup](#2.2). For command-line options and usage, see [Command Line Reference](#6.2).

## Configuration File Format

The `fat.config` file uses the standard Python ConfigParser INI format with a `[DEFAULT]` section containing all configuration parameters. The file must be located in the root directory of the FAT installation.

**Configuration File Structure:**
```mermaid
graph TD
    CONFIG_FILE["fat.config"]
    DEFAULT_SECTION["[DEFAULT] Section"]
    SUDO_PASS["sudo_password"]
    FIRMADYNE_PATH["firmadyne_path"]
    
    CONFIG_FILE --> DEFAULT_SECTION
    DEFAULT_SECTION --> SUDO_PASS
    DEFAULT_SECTION --> FIRMADYNE_PATH
    
    subgraph "Consuming Components"
        FAT_PY["fat.py"]
        RESET_PY["reset.py"]
    end
    
    CONFIG_FILE --> FAT_PY
    CONFIG_FILE --> RESET_PY
```

Sources: [fat.config:1-4](), [README.md:29-35]()

## Configuration Parameters

### Required Parameters

The following parameters must be configured for FAT to function properly:

| Parameter | Type | Description | Required |
|-----------|------|-------------|----------|
| `sudo_password` | string | Password for sudo authentication | Yes |
| `firmadyne_path` | path | Absolute path to Firmadyne installation directory | Yes |

### sudo_password

**Type:** String  
**Required:** Yes  
**Purpose:** Provides the sudo password for automated privilege escalation during firmware analysis operations.

FAT requires sudo privileges for several operations including network interface configuration, disk image mounting, and QEMU execution. This parameter automates the sudo authentication process to eliminate manual password entry during analysis.

**Example:**
```ini
sudo_password=attify123
```

**Security Note:** The sudo password is stored in plain text. Ensure appropriate file permissions are set on `fat.config` to restrict access.

### firmadyne_path

**Type:** Absolute file system path  
**Required:** Yes  
**Purpose:** Specifies the absolute path to the Firmadyne installation directory.

This path is used by FAT to locate Firmadyne components including extraction scripts, architecture detection tools, and emulation utilities. The path is typically set during installation by the `setup.sh` script.

**Example:**
```ini
firmadyne_path=/home/attify/firmware-analysis-toolkit/firmadyne
```

Sources: [fat.config:2-3](), [README.md:32-34]()

## Configuration File Loading and Usage

The configuration file is loaded by multiple FAT components using a consistent pattern:

```mermaid
sequenceDiagram
    participant fat_py as "fat.py"
    participant reset_py as "reset.py"
    participant config_file as "fat.config"
    participant firmadyne as "Firmadyne Components"
    
    fat_py->>config_file: "Load configuration"
    config_file-->>fat_py: "sudo_password, firmadyne_path"
    fat_py->>firmadyne: "Execute with sudo_password"
    fat_py->>firmadyne: "Use firmadyne_path for tool locations"
    
    reset_py->>config_file: "Load configuration"
    config_file-->>reset_py: "firmadyne_path"
    reset_py->>firmadyne: "Clean artifacts at firmadyne_path"
```

Sources: [README.md:29-35](), [README.md:54]()

## Complete Configuration Example

The following example shows a complete `fat.config` file with all required parameters:

```ini
[DEFAULT]
sudo_password=attify123
firmadyne_path=/home/attify/firmware-analysis-toolkit/firmadyne
```

This configuration:
- Sets the sudo password to `attify123` for automated privilege escalation
- Points to the Firmadyne installation at `/home/attify/firmware-analysis-toolkit/firmadyne`

Sources: [fat.config:1-4]()

## File Location and Permissions

**Location:** The `fat.config` file must be located in the root directory of the FAT installation, alongside `fat.py` and other core scripts.

**Permissions:** Since the configuration file contains sensitive authentication information, it should have restricted file permissions:

```bash
chmod 600 fat.config
```

**Validation:** FAT components will fail to start if the configuration file is missing or contains invalid parameters. Ensure both `sudo_password` and `firmadyne_path` are properly configured before running firmware analysis operations.

Sources: [README.md:29]()

---

# Page: Command Line Reference

# Command Line Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fat.py](fat.py)
- [reset.py](reset.py)
- [setup.sh](setup.sh)

</details>



This document provides complete command-line reference documentation for all executable components of the Firmware Analysis Toolkit. It covers the command-line interfaces, options, and usage patterns for the three primary scripts: `setup.sh`, `fat.py`, and `reset.py`.

For configuration file options and parameters, see [Configuration File Reference](#6.1). For detailed usage workflows and examples, see [User Guide](#3).

## Installation Script Reference

### setup.sh

The installation script performs automated setup of FAT and its dependencies. It requires no command-line arguments and must be run with sufficient privileges to install system packages.

```bash
./setup.sh
```

**Requirements:**
- Must be run from the FAT root directory
- Requires sudo privileges for package installation
- Requires internet connectivity for downloading dependencies

**Process Flow:**
The script performs the following operations in sequence:
1. Updates system packages and installs dependencies
2. Clones and configures binwalk with compatibility patches
3. Clones and configures firmadyne framework
4. Downloads and extracts QEMU static builds
5. Sets executable permissions on FAT scripts
6. Updates configuration files with detected paths

**Exit Behavior:**
The script exits with status 0 on success, displaying a message that manual configuration of `fat.config` is required before first use.

Sources: [setup.sh:1-76]()

## Main Analysis Tool Reference

### fat.py

The primary firmware analysis orchestrator that coordinates the complete analysis pipeline from extraction through emulation.

```bash
./fat.py <firmware_path> [options]
```

**Positional Arguments:**

| Argument | Description | Type | Required |
|----------|-------------|------|----------|
| `firm_path` | Path to the firmware image file to analyze | string | Yes |

**Optional Arguments:**

| Option | Long Form | Metavar | Description | Default |
|--------|-----------|---------|-------------|---------|
| `-q` | `--qemu` | `qemu_path` | QEMU version directory within qemu-builds/ | System QEMU |

**Usage Examples:**

```bash
# Basic firmware analysis using system QEMU
./fat.py /path/to/firmware.bin

# Analysis with specific QEMU version
./fat.py /path/to/firmware.bin -q 2.5.0

# Analysis with custom QEMU build
./fat.py /path/to/firmware.bin --qemu qemu-system-static-3.0.0
```

**Interactive Behavior:**
The tool includes several interactive prompts during execution:
- Displays banner and progress messages
- Waits for user confirmation before launching QEMU emulation
- Provides instructions for terminating the emulation session

**QEMU Version Resolution:**
When the `-q/--qemu` option is specified, the tool:
1. Constructs path as `qemu-builds/<qemu_path>`
2. Validates directory existence
3. Falls back to system QEMU if path is invalid
4. Modifies architecture naming for compatibility (armel→arm, mipseb→mips)

Sources: [fat.py:144-172](), [fat.py:146-159]()

## Firmware Analysis Pipeline

The following diagram illustrates the command-line tool interactions and data flow through the analysis pipeline:

**fat.py Command Flow and Process Integration**

```mermaid
flowchart TD
    CLI["fat.py CLI Args"] --> Parser["argparse.ArgumentParser"]
    Parser --> FirmPath["args.firm_path"]
    Parser --> QemuOpt["args.qemu"]
    
    FirmPath --> Extractor["run_extractor()"]
    Extractor --> ExtractorPy["firmadyne/sources/extractor/extractor.py"]
    ExtractorPy --> ImageID["Image ID Generation"]
    
    ImageID --> GetArch["identify_arch()"]
    GetArch --> GetArchSh["firmadyne/scripts/getArch.sh"]
    
    GetArchSh --> MakeImg["make_image()"]
    MakeImg --> MakeImgSh["firmadyne/scripts/makeImage.sh"]
    
    MakeImgSh --> InferNet["infer_network()"]
    InferNet --> InferNetSh["firmadyne/scripts/inferNetwork.sh"]
    
    QemuOpt --> QemuDir["qemu_dir Resolution"]
    QemuDir --> InferNet
    QemuDir --> FinalRun["final_run()"]
    
    InferNetSh --> FinalRun
    FinalRun --> RunSh["scratch/{image_id}/run.sh"]
    RunSh --> QemuExec["QEMU Emulation"]
```

Sources: [fat.py:39-72](), [fat.py:74-90](), [fat.py:92-99](), [fat.py:101-117](), [fat.py:119-142]()

## Cleanup Utility Reference

### reset.py

Cleanup utility that removes analysis artifacts and prepares the system for fresh firmware analysis.

```bash
./reset.py
```

**Arguments:** None

**Configuration Dependencies:**
The script reads configuration from `fat.config`:
- `firmadyne_path`: Location of firmadyne installation
- `sudo_password`: Password for privilege escalation

**Cleanup Operations:**
1. Removes all `.tar.gz` files from `firmadyne/images/` directory
2. Removes all contents from `firmadyne/scratch/` directory
3. Uses sudo privileges for file system operations

**Use Cases:**
- Clear stale analysis artifacts before new analysis
- Recover from interrupted or failed analysis sessions
- Prepare clean environment for batch processing

Sources: [reset.py:1-21]()

## Command-Line Tool Relationships

The following diagram shows how the three command-line tools interact with the file system and configuration:

**CLI Tools and File System Integration**

```mermaid
graph TB
    subgraph "CLI Tools"
        SetupSh["setup.sh"]
        FatPy["fat.py"]
        ResetPy["reset.py"]
    end
    
    subgraph "Configuration"
        FatConfig["fat.config"]
        FirmadyneConfig["firmadyne/firmadyne.config"]
    end
    
    subgraph "File System State"
        ImagesDir["firmadyne/images/"]
        ScratchDir["firmadyne/scratch/"]
        QemuBuilds["qemu-builds/"]
        RunSh["scratch/{id}/run.sh"]
    end
    
    subgraph "External Dependencies"
        BinwalkRepo["binwalk git repository"]
        FirmadyneRepo["firmadyne git repository"]
        QemuDownloads["QEMU static builds"]
    end
    
    SetupSh --> FatConfig
    SetupSh --> FirmadyneConfig
    SetupSh --> QemuBuilds
    SetupSh --> BinwalkRepo
    SetupSh --> FirmadyneRepo
    SetupSh --> QemuDownloads
    
    FatPy --> FatConfig
    FatPy --> ImagesDir
    FatPy --> ScratchDir
    FatPy --> QemuBuilds
    FatPy --> RunSh
    
    ResetPy --> FatConfig
    ResetPy --> ImagesDir
    ResetPy --> ScratchDir
```

Sources: [setup.sh:42-43](), [setup.sh:55-56](), [fat.py:12-14](), [fat.py:154-158](), [reset.py:7-10]()

## Error Handling and Exit Codes

### fat.py Error Conditions

| Condition | Message | Exit Behavior |
|-----------|---------|---------------|
| Missing firmware file | Standard argparse error | Exit with code 2 |
| Image extraction failure | "[!] Image extraction failed" | Continue execution, no analysis |
| Too many stale images | "[!] Too many stale images" | Return empty image ID |
| Missing run.sh | "[!] Cannot emulate firmware, run.sh not generated" | Skip emulation step |
| Invalid QEMU directory | "[!] Directory {path} not found" | Fall back to system QEMU |

### Privilege Escalation

All tools that require elevated privileges use `pexpect` to interact with `sudo`:
- Password is read from `fat.config` configuration file
- Interactive password prompts are automated
- Scripts fail if sudo password is incorrect or missing

**Security Note:** The sudo password is stored in plain text in the configuration file. Ensure appropriate file permissions are set on `fat.config`.

Sources: [fat.py:52-65](), [fat.py:121-123](), [fat.py:155-158](), [reset.py:13-19]()

## Integration with Firmadyne Scripts

FAT acts as a command-line wrapper around firmadyne's individual scripts. The following table maps FAT functions to their corresponding firmadyne scripts:

| FAT Function | Firmadyne Script | Purpose |
|--------------|------------------|---------|
| `run_extractor()` | `sources/extractor/extractor.py` | Firmware extraction and filesystem analysis |
| `identify_arch()` | `scripts/getArch.sh` | Architecture detection from binaries |
| `make_image()` | `scripts/makeImage.sh` | QEMU disk image creation |
| `infer_network()` | `scripts/inferNetwork.sh` | Network interface configuration |
| `final_run()` | `scratch/{id}/run.sh` | QEMU emulation execution |

Each function handles the command-line interface, argument passing, and output parsing for the corresponding firmadyne component.

Sources: [fat.py:39-72](), [fat.py:74-90](), [fat.py:92-99](), [fat.py:101-117](), [fat.py:119-142]()

---

# Page: Legal and Licensing

# Legal and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page provides comprehensive legal and licensing information for the Firmware Analysis Toolkit (FAT), including copyright details, license terms, and usage rights. This documentation covers the legal framework governing the use, modification, and distribution of FAT and considerations regarding third-party dependencies.

For system architecture and component relationships, see [System Architecture](#4). For installation and dependency management, see [Installation and Setup](#2).

## License Overview

The Firmware Analysis Toolkit is released under the MIT License, providing broad permissions for use, modification, and distribution while maintaining minimal restrictions.

### Primary License

FAT is licensed under the MIT License as specified in [LICENSE:1-22](). The complete license text establishes the legal framework for using the toolkit.

```mermaid
graph TB
    subgraph "FAT_License_Structure"
        MIT_LICENSE["MIT License<br/>(LICENSE file)"]
        FAT_CORE["fat.py<br/>reset.py<br/>setup.sh<br/>fat.config"]
        COPYRIGHT["Copyright (c) 2016<br/>Attify, Inc."]
    end
    
    subgraph "External_Dependencies"
        FIRMADYNE["Firmadyne Framework<br/>(Separate License)"]
        BINWALK["binwalk<br/>(Separate License)"]
        QEMU_BUILDS["QEMU Builds<br/>(GPL License)"]
        PYTHON_DEPS["Python Packages<br/>(Various Licenses)"]
    end
    
    MIT_LICENSE --> FAT_CORE
    COPYRIGHT --> FAT_CORE
    FAT_CORE -.-> FIRMADYNE
    FAT_CORE -.-> BINWALK
    FAT_CORE -.-> QEMU_BUILDS
    FAT_CORE -.-> PYTHON_DEPS
```

**License Structure and Component Coverage**

Sources: [LICENSE:1-22]()

## Copyright Information

The Firmware Analysis Toolkit is copyrighted by Attify, Inc. as established in [LICENSE:3](). The copyright notice must be preserved in all copies or substantial portions of the software.

| Element | Details |
|---------|---------|
| Copyright Holder | Attify, Inc. |
| Copyright Year | 2016 |
| License Type | MIT License |
| Copyright Notice Requirement | Must be included in all copies |

Sources: [LICENSE:3]()

## License Terms and Permissions

The MIT License grants extensive permissions while imposing minimal conditions. The following table summarizes the key rights and obligations:

| Permission | Granted | Conditions |
|------------|---------|------------|
| Use | ✓ | Include copyright notice |
| Modify | ✓ | Include copyright notice |
| Distribute | ✓ | Include copyright notice |
| Sublicense | ✓ | Include copyright notice |
| Sell | ✓ | Include copyright notice |
| Commercial Use | ✓ | Include copyright notice |

### License Text Requirements

As specified in [LICENSE:12-13](), the copyright notice and permission notice must be included in all copies or substantial portions of the software. This applies to:

- Complete distributions of FAT
- Modified versions of FAT components
- Substantial portions of FAT code integrated into other projects

Sources: [LICENSE:5-13]()

## Warranty and Liability Disclaimers

The MIT License includes comprehensive disclaimers regarding software warranties and liability limitations as outlined in [LICENSE:15-21]().

```mermaid
graph LR
    subgraph "Warranty_Disclaimers"
        NO_WARRANTY["No Warranty<br/>EXPRESS OR IMPLIED"]
        MERCHANTABILITY["No Warranty of<br/>MERCHANTABILITY"]
        FITNESS["No Warranty of<br/>FITNESS FOR PURPOSE"]
        NONINFRINGEMENT["No Warranty of<br/>NONINFRINGEMENT"]
    end
    
    subgraph "Liability_Limitations"
        NO_LIABILITY["No Liability for<br/>DAMAGES"]
        NO_CLAIMS["No Liability for<br/>CLAIMS"]
        CONTRACT_TORT["No Liability in<br/>CONTRACT OR TORT"]
    end
    
    NO_WARRANTY --> NO_LIABILITY
    MERCHANTABILITY --> NO_LIABILITY
    FITNESS --> NO_LIABILITY
    NONINFRINGEMENT --> NO_LIABILITY
```

**Warranty and Liability Structure**

### Key Disclaimers

- **AS IS BASIS**: Software provided without warranty of any kind [LICENSE:15]()
- **NO EXPRESS WARRANTY**: No guarantees regarding functionality or performance [LICENSE:15-16]()
- **NO IMPLIED WARRANTY**: No warranties of merchantability or fitness for purpose [LICENSE:16-17]()
- **LIABILITY LIMITATION**: Authors not liable for damages or claims [LICENSE:18-21]()

Sources: [LICENSE:15-21]()

## Third-Party Dependencies and Licenses

FAT integrates with several external tools and frameworks, each potentially subject to different licensing terms. Users must ensure compliance with all applicable licenses.

### Known Dependencies

| Component | Integration Method | License Consideration |
|-----------|-------------------|----------------------|
| `firmadyne` | External framework via `setup.sh` | Separate license terms apply |
| `binwalk` | Tool installation via `setup.sh` | Separate license terms apply |
| `qemu-builds` | Binary downloads via `setup.sh` | GPL license likely applies |
| Python packages | Various installations | Multiple license terms |

### License Compliance Requirements

When using FAT, users should:

1. **Verify Dependency Licenses**: Review licensing terms for all installed dependencies
2. **Maintain License Files**: Preserve license information for redistributed components  
3. **Respect Copyleft Terms**: Comply with GPL requirements for QEMU and similar tools
4. **Document License Stack**: Maintain records of all applicable licenses in derived works

```mermaid
flowchart TD
    USER["User/Organization"] --> FAT_USE["Uses FAT"]
    FAT_USE --> MIT_COMPLY["MIT License<br/>Compliance"]
    FAT_USE --> DEP_CHECK["Dependency License<br/>Verification"]
    
    MIT_COMPLY --> COPYRIGHT_PRESERVE["Preserve Copyright<br/>Notice"]
    MIT_COMPLY --> LICENSE_INCLUDE["Include License<br/>Text"]
    
    DEP_CHECK --> FIRMADYNE_LICENSE["Check Firmadyne<br/>License Terms"]
    DEP_CHECK --> BINWALK_LICENSE["Check binwalk<br/>License Terms"]
    DEP_CHECK --> QEMU_LICENSE["Check QEMU<br/>GPL Terms"]
    DEP_CHECK --> PYTHON_LICENSES["Check Python Package<br/>Licenses"]
    
    COPYRIGHT_PRESERVE --> COMPLIANT_USE["Legally Compliant<br/>Usage"]
    LICENSE_INCLUDE --> COMPLIANT_USE
    FIRMADYNE_LICENSE --> COMPLIANT_USE
    BINWALK_LICENSE --> COMPLIANT_USE
    QEMU_LICENSE --> COMPLIANT_USE
    PYTHON_LICENSES --> COMPLIANT_USE
```

**License Compliance Workflow**

Sources: [setup.sh]() (implied dependency installations)

## Usage Guidelines

### Commercial Use

The MIT License explicitly permits commercial use of FAT without additional licensing fees or restrictions. Organizations may:

- Use FAT for commercial firmware analysis services
- Integrate FAT into commercial security products
- Distribute FAT as part of commercial software packages
- Modify FAT for proprietary internal use

### Distribution Requirements

When distributing FAT or derivative works:

1. **Include Original License**: The complete MIT license text must be included [LICENSE:12-13]()
2. **Preserve Copyright**: The Attify, Inc. copyright notice must be maintained [LICENSE:3]()
3. **Document Modifications**: Clearly indicate any modifications made to the original code
4. **Dependency Licenses**: Include applicable licenses for all bundled dependencies

### Research and Academic Use

FAT is particularly suitable for research and academic applications due to the permissive MIT License terms. Academic users should:

- Cite the original FAT project in research publications
- Maintain proper attribution in derivative research tools
- Share improvements with the community when possible
- Respect the licensing terms of integrated research tools

Sources: [LICENSE:5-10]()

## Legal Considerations

### Jurisdiction and Governing Law

The MIT License does not specify governing law or jurisdiction for legal disputes. Users should consult with legal counsel regarding:

- Applicable local laws and regulations
- Export control restrictions for security tools
- Compliance with organizational legal policies
- International usage and distribution requirements

### Security Tool Considerations

As a firmware analysis and emulation toolkit, FAT may be subject to additional legal considerations:

- **Export Controls**: Some jurisdictions restrict export of security analysis tools
- **Computer Fraud Laws**: Ensure authorized use when analyzing firmware
- **Reverse Engineering**: Verify legal right to analyze target firmware
- **Data Protection**: Consider privacy implications of firmware analysis results

### Limitation of Support

The MIT License disclaimer extends to support obligations. Attify, Inc. and contributors provide no warranty regarding:

- Functionality in specific environments
- Compatibility with particular firmware types  
- Ongoing maintenance or updates
- Technical support or assistance

Sources: [LICENSE:15-21]()