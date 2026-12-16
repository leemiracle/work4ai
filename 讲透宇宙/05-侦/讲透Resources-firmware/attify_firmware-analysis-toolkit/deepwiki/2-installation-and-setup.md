<!-- source: DeepWiki mcp.deepwiki.com · repo attify/firmware-analysis-toolkit · page 2 Installation and Setup · fetched 2026-11-16 -->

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

