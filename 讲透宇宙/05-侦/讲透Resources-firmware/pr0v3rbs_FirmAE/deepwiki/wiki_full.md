# Page: FirmAE Overview

# FirmAE Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [firmae.config](firmae.config)

</details>



FirmAE is a fully-automated framework designed for emulation and vulnerability analysis of IoT firmware. It significantly improves the emulation success rate from 16.28% (baseline Firmadyne) to 79.36% through a series of innovative arbitration techniques. This document provides a comprehensive introduction to the FirmAE system, its architecture, and key capabilities.

For detailed installation instructions, see [Installation and Setup](#2). For information about analyzing firmware with FirmAE, see [Firmware Analysis Workflow](#3).

## Purpose and Scope

FirmAE addresses the challenge of reliably emulating diverse firmware images for security analysis. The framework provides:

1. Automated extraction of firmware components
2. Platform for emulation with high success rates across different architectures
3. Tools for vulnerability discovery and analysis
4. Support for debugging and troubleshooting emulated firmware

This system was tested on 1,124 wireless-router and IP-camera firmware images from eight major vendors, leading to the discovery of 12 new 0-day vulnerabilities affecting 23 devices.

Sources: [README.md:1-7]()

## System Architecture

FirmAE follows a modular, pipeline-based architecture that processes firmware through distinct stages from extraction to analysis.

### Core Components Diagram

```mermaid
graph TD
    subgraph "Initialization Components"
        init["init.sh"]
        config["firmae.config"]
        docker_init["docker-init.sh"]
    end
    
    subgraph "Core Processing Pipeline"
        run["run.sh"]
        extractor["extractor.py"]
        makeImage["makeImage.sh"]
        makeNetwork["makeNetwork.py"]
        test_emulation["test_emulation.sh"]
        analyses["analyses_all.sh"]
    end
    
    subgraph "Architecture Support"
        run_armel["run.armel.sh"]
        run_mipseb["run.mipseb.sh"]
        run_mipsel["run.mipsel.sh"]
    end
    
    subgraph "Docker Environment"
        docker_helper["docker-helper.py"]
    end
    
    init --> config
    config --> run
    run --> extractor
    extractor --> makeImage
    makeImage --> makeNetwork
    makeNetwork --> test_emulation
    test_emulation --> analyses
    
    run --> |"Architecture-specific execution"| run_armel
    run --> |"Architecture-specific execution"| run_mipseb
    run --> |"Architecture-specific execution"| run_mipsel
    
    docker_init --> docker_helper
    docker_helper --> run
```

Sources: [README.md:30-53](), [firmae.config:1-17]()

### Workflow Overview

The FirmAE system processes firmware through these main stages:

1. **Initialization**: Set up the environment using `init.sh` and configuration parameters from `firmae.config`
2. **Extraction**: The `extractor.py` module extracts filesystem contents and kernel from firmware images
3. **Architecture Identification**: Determine the CPU architecture (ARM, MIPS big-endian, MIPS little-endian)
4. **Image Creation**: `makeImage.sh` creates a QEMU-compatible disk image
5. **Network Configuration**: `makeNetwork.py` configures the network environment for the emulated device
6. **Emulation**: Architecture-specific scripts (`run.armel.sh`, `run.mipseb.sh`, or `run.mipsel.sh`) manage QEMU emulation
7. **Analysis**: `analyses_all.sh` and related tools perform vulnerability analysis

```mermaid
flowchart LR
    firmware["Firmware Image"] --> extraction["Extraction (extractor.py)"]
    extraction --> architecture["Architecture Detection (getArch.py)"]
    architecture --> image["Image Creation (makeImage.sh)"]
    image --> network["Network Configuration (makeNetwork.py)"]
    network --> emulation["Emulation (test_emulation.sh)"]
    emulation --> analysis["Vulnerability Analysis (analyses_all.sh)"]
    
    subgraph "Supporting Components"
        config["firmae.config"] --- extraction
        config --- image
        config --- network
        config --- emulation
    end
```

Sources: [README.md:27-53](), [firmae.config:25-90]()

## Arbitration Techniques

A key innovation in FirmAE is its five arbitration techniques that significantly improve emulation success rates:

```mermaid
graph TD
    subgraph "Arbitration Techniques"
        boot["FIRMAE_BOOT: Boot process arbitration"]
        network["FIRMAE_NET: Network interface arbitration"]
        nvram["FIRMAE_NVRAM: NVRAM initialization arbitration"]
        kernel["FIRMAE_KERNEL: Kernel version arbitration"]
        etc["FIRMAE_ETC: Configuration and services arbitration"]
    end
    
    subgraph "Configuration"
        config["firmae.config"]
    end
    
    config --> boot
    config --> network
    config --> nvram
    config --> kernel
    config --> etc
    
    boot --> |"Affects"| timeout["TIMEOUT setting"]
    etc --> |"Modifies"| timeout
```

Sources: [firmae.config:3-15](), [README.md:72-86]()

Each arbitration technique addresses a specific challenge in emulating diverse firmware:

1. **FIRMAE_BOOT**: Handles boot process inconsistencies
2. **FIRMAE_NET**: Resolves network interface configuration issues
3. **FIRMAE_NVRAM**: Provides proper NVRAM initialization for devices that depend on it
4. **FIRMAE_KERNEL**: Selects appropriate kernel version for different firmware images
5. **FIRMAE_ETC**: Manages configuration files and services for proper initialization

These techniques can be individually enabled or disabled in the `firmae.config` file, allowing for customization of the emulation process. When the `FIRMAE_ETC` arbitration is enabled, the system uses longer timeouts (240 seconds vs. 60 seconds) to accommodate the more complex initialization process.

## Execution Modes

FirmAE provides different execution modes to support various use cases:

| Mode | Command | Purpose |
|------|---------|---------|
| Check | `run.sh -c <brand> <firmware>` | Test if firmware can be successfully emulated |
| Analysis | `run.sh -a <brand> <firmware>` | Analyze firmware for vulnerabilities |
| Run | `run.sh -r <brand> <firmware>` | Run emulation for manual testing or custom analysis |
| Debug | `run.sh -d <brand> <firmware>` | User-level debugging tools for network-reachable firmware |
| Boot Debug | `run.sh -b <brand> <firmware>` | Kernel-level boot debugging |

Sources: [README.md:39-69]()

## Docker Integration

FirmAE provides Docker integration for isolated and parallel execution:

```mermaid
graph TB
    subgraph "Host System"
        docker_init["docker-init.sh: Build Docker image"]
        docker_helper["docker-helper.py: Manage containers"]
    end
    
    subgraph "Docker Container"
        firmae["FirmAE Framework"]
        firmae_tools["Emulation & Analysis Tools"]
    end
    
    subgraph "Execution Modes"
        check["-ec: Check emulation"]
        analyze["-ea: Check & analyze"]
        debug["-ed: Debug mode"]
    end
    
    docker_init --> docker_helper
    docker_helper --> |"Creates"| firmae
    docker_helper --> check
    docker_helper --> analyze
    docker_helper --> debug
    
    check --> firmae
    analyze --> firmae
    debug --> firmae
    
    firmae --> firmae_tools
```

Sources: [README.md:88-108](), [firmae.config:17-23]()

The Docker environment provides several advantages:

1. **Isolation**: Each firmware analysis runs in its own container
2. **Parallelization**: Multiple firmware images can be analyzed simultaneously
3. **Reproducibility**: Consistent environment for repeatable analysis

The system detects when it's running in Docker and adjusts paths and IP addresses accordingly through the `FIRMAE_DOCKER` environment variable check in the configuration file.

## Architecture Support

FirmAE supports multiple CPU architectures commonly found in IoT devices:

```mermaid
graph LR
    subgraph "Architecture Support"
        armel["ARM (Little Endian)"]
        mipseb["MIPS (Big Endian)"]
        mipsel["MIPS (Little Endian)"]
    end
    
    subgraph "Implementation Details"
        arch_scripts["Architecture-specific scripts
        run.armel.sh, run.mipseb.sh, run.mipsel.sh"]
        kernels["Multiple kernel versions"]
        qemu["QEMU machine configurations"]
    end
    
    armel --> arch_scripts
    mipseb --> arch_scripts
    mipsel --> arch_scripts
    
    arch_scripts --> kernels
    arch_scripts --> qemu
```

Sources: [firmae.config:35-223]()

The system includes specialized handling for each architecture:

1. **ARM (armel)**
   - Uses `zImage.armel` kernel
   - QEMU machine type: "virt"
   - Disk device: `/dev/vda1`

2. **MIPS Big-Endian (mipseb)**
   - Uses `vmlinux.mipseb.2` or `vmlinux.mipseb.4` kernel depending on arbitration settings
   - QEMU machine type: "malta"
   - Disk device: `/dev/sda1`

3. **MIPS Little-Endian (mipsel)**
   - Uses `vmlinux.mipsel.2` or `vmlinux.mipsel.4` kernel depending on arbitration settings
   - QEMU machine type: "malta"
   - Disk device: `/dev/sda1`

The `firmae.config` file includes helper functions that determine the appropriate binaries, kernel images, and QEMU configurations based on the detected architecture.

## Summary

FirmAE represents a significant advancement in firmware emulation and analysis. By implementing novel arbitration techniques and supporting multiple architectures, it achieves a substantially higher emulation success rate than previous solutions. The modular design and Docker integration provide flexibility and scalability for large-scale firmware analysis.

For more detailed information about specific aspects of FirmAE, refer to:

- [Key Features and Capabilities](#1.1) - Detailed overview of FirmAE capabilities
- [Installation and Setup](#2) - Complete installation instructions
- [Firmware Analysis Workflow](#3) - In-depth explanation of the analysis process
- [Architecture-Specific Emulation](#4) - Details on architecture support
- [Debugging Tools and Techniques](#6) - Information about debugging capabilities

Sources: [README.md:1-157](), [firmae.config:1-324]()

---

# Page: Key Features and Capabilities

# Key Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page details the primary features and capabilities of FirmAE, focusing on what makes it an effective framework for automated firmware emulation and vulnerability analysis. For information about installation requirements, see [System Requirements](#1.2).

## Purpose and Scope

FirmAE significantly improves the success rate of firmware emulation compared to previous frameworks like Firmadyne, and provides comprehensive tools for vulnerability discovery in embedded device firmware. This document covers the key features that enable these capabilities, including arbitration techniques, architecture support, and analysis tools.

## Core Capabilities Overview

FirmAE's primary innovation is its significantly improved firmware emulation success rate, achieved through multiple technical approaches:

| Framework | Emulation Success Rate | Sample Size |
|-----------|------------------------|-------------|
| Firmadyne | 16.28% | 1,124 firmware images |
| FirmAE    | 79.36% | 1,124 firmware images |

Sources: [README.md:3-7]()

## Arbitration Techniques

The cornerstone of FirmAE's enhanced emulation capabilities is its five arbitration techniques. These techniques address common issues that cause emulation failures in IoT firmware and can be individually enabled or disabled in the configuration file.

```mermaid
flowchart TD
    subgraph "FirmAE Arbitration System"
        config["firmae.config
        (Arbitration Settings)"]
        
        subgraph "Arbitration Techniques"
            boot["FIRMAE_BOOT
            (Boot System Arbitration)"]
            network["FIRMAE_NETWORK
            (Network Configuration)"]
            nvram["FIRMAE_NVRAM
            (NVRAM Emulation)"]
            kernel["FIRMAE_KERNEL
            (Kernel Modification)"]
            etc["FIRMAE_ETC
            (Filesystem Preprocessing)"]
        end
        
        run["run.sh
        (Main Execution Script)"]
        
        emulator["test_emulation.sh
        (Emulation Testing)"]
    end
    
    config --> boot
    config --> network
    config --> nvram
    config --> kernel
    config --> etc
    
    boot --> run
    network --> run
    nvram --> run
    kernel --> run
    etc --> run
    
    run --> emulator
```

| Technique | Purpose | Configuration Variable |
|-----------|---------|------------------------|
| Boot Arbitration | Handles boot sequence issues | FIRMAE_BOOT |
| Network Arbitration | Resolves network configuration problems | FIRMAE_NETWORK |
| NVRAM Arbitration | Emulates non-volatile RAM settings | FIRMAE_NVRAM |
| Kernel Arbitration | Modifies kernel for compatibility | FIRMAE_KERNEL |
| ETC Arbitration | Preprocesses filesystem for emulation | FIRMAE_ETC |

Each arbitration technique can be enabled or disabled in the `firmae.config` file, allowing for customized emulation strategies depending on the firmware being analyzed.

Sources: [README.md:71-86](), [firmae.config:1-7]()

## Multi-Architecture Support

FirmAE supports multiple CPU architectures commonly found in embedded devices, with specialized emulation scripts for each architecture type.

```mermaid
graph TD
    subgraph "Architecture Detection & Emulation"
        extractor["extractor.py
        (Firmware Extractor)"]
        getArch["getArch.py
        (Architecture Detection)"]
        
        subgraph "Architecture-Specific Scripts"
            armel["run.armel.sh
            (ARM Little-Endian)"]
            mipseb["run.mipseb.sh
            (MIPS Big-Endian)"]
            mipsel["run.mipsel.sh
            (MIPS Little-Endian)"]
        end
        
        run["run.sh
        (Main Script)"]
        qemu["QEMU
        (Emulation Engine)"]
    end
    
    extractor --> getArch
    getArch --> run
    run --> armel
    run --> mipseb
    run --> mipsel
    armel --> qemu
    mipseb --> qemu
    mipsel --> qemu
```

The architecture detection and emulation system allows FirmAE to automatically identify and appropriately emulate firmware for different CPU architectures without manual intervention.

Sources: [run.sh](), [run.armel.sh](), [run.mipseb.sh](), [run.mipsel.sh](), [extractor.py]()

## Comprehensive Analysis Pipeline

FirmAE implements a complete pipeline for firmware analysis, from extraction to vulnerability discovery:

```mermaid
flowchart LR
    firmware[("Firmware
    Image")] --> extraction["extractor.py
    (Extraction)"]
    extraction --> arch["getArch.py
    (Architecture Detection)"]
    arch --> image["makeImage.sh
    (QEMU Image Creation)"]
    image --> network["makeNetwork.py
    (Network Configuration)"]
    network --> emulation["test_emulation.sh
    (Emulation & Testing)"]
    emulation --> analysis["analyses_all.sh
    (Vulnerability Analysis)"]
```

| Stage | Purpose | Key Components |
|-------|---------|----------------|
| Extraction | Extract filesystem and kernel | extractor.py, binwalk |
| Architecture Detection | Identify CPU architecture | getArch.py |
| Image Creation | Create QEMU-compatible image | makeImage.sh |
| Network Configuration | Set up network interfaces | makeNetwork.py |
| Emulation | Run and test firmware | test_emulation.sh, QEMU |
| Analysis | Discover vulnerabilities | analyses_all.sh |

This integrated pipeline enables automated processing of firmware images from start to finish, with minimal manual intervention required.

Sources: [run.sh](), [extractor.py](), [makeImage.sh](), [makeNetwork.py](), [test_emulation.sh](), [analyses_all.sh]()

## Vulnerability Analysis System

FirmAE includes a dynamic analysis system that infers web service information from filesystem contents and kernel logs, facilitating the discovery of security vulnerabilities.

```mermaid
graph TB
    subgraph "Vulnerability Analysis System"
        analyses["analyses_all.sh
        (Main Analysis Script)"]
        
        subgraph "Analysis Components"
            webInference["Web Service Inference"]
            fuzz["Fuzzing Engine"]
            rsf["RouterSploit Integration"]
        end
        
        firmware["Emulated Firmware"]
        results["Vulnerability Reports"]
    end
    
    firmware --> analyses
    analyses --> webInference
    analyses --> fuzz
    analyses --> rsf
    webInference --> results
    fuzz --> results
    rsf --> results
```

FirmAE's analysis capabilities have led to the discovery of 12 new 0-day vulnerabilities affecting 23 devices from major vendors including ASUS, Belkin, D-Link, and TRENDNet. These vulnerabilities are documented with CVE identifiers.

Sources: [README.md:5-7](), [README.md:123-135](), [analyses_all.sh]()

## Docker Integration for Scalability

FirmAE leverages Docker for isolation and parallel execution, enhancing both scalability and reproducibility of firmware analysis.

```mermaid
graph TD
    subgraph "Docker Environment"
        dockerfile["core/Dockerfile
        (Container Definition)"]
        docker_init["docker-init.sh
        (Environment Setup)"]
        docker_helper["docker-helper.py
        (Container Management)"]
        
        subgraph "Execution Modes"
            check["Check Mode (-ec)
            Emulation Testing"]
            analyze["Analysis Mode (-ea)
            Vulnerability Discovery"]
            debug["Debug Mode (-ed)
            Troubleshooting"]
        end
    end
    
    dockerfile --> docker_init
    docker_init --> docker_helper
    docker_helper --> check
    docker_helper --> analyze
    docker_helper --> debug
```

| Mode | Flag | Purpose |
|------|------|---------|
| Check | -ec | Test emulation capabilities only |
| Analysis | -ea | Perform emulation and vulnerability analysis |
| Debug | -ed | Debug successfully emulated firmware |

The Docker integration allows for parallel processing of multiple firmware images, significantly increasing analysis throughput.

Sources: [README.md:88-108](), [docker-init.sh](), [docker-helper.py](), [core/Dockerfile]()

## Advanced Debugging Capabilities

FirmAE provides comprehensive debugging tools to troubleshoot emulation issues at both user and kernel levels.

```mermaid
graph TD
    subgraph "Debugging System"
        run_script["run.sh
        (Main Script with Debug Flags)"]
        
        subgraph "Debug Options"
            user_debug["User-Level Debugging (-d)
            Network-Reachable Systems"]
            kernel_debug["Kernel-Level Debugging (-b)
            Boot Process Issues"]
        end
        
        debug_script["debug.py
        (Debug Utilities)"]
        gdb["GDB
        (GNU Debugger)"]
    end
    
    run_script --> user_debug
    run_script --> kernel_debug
    user_debug --> debug_script
    kernel_debug --> debug_script
    debug_script --> gdb
```

| Option | Flag | Use Case |
|--------|------|----------|
| User-Level | -d | Debugging network-reachable firmware |
| Kernel-Level | -b | Debugging boot process issues |

These debugging capabilities enable researchers to troubleshoot issues in the emulation process and better understand the internal workings of the emulated firmware.

Sources: [README.md:55-69](), [run.sh](), [debug.py]()

## Execution Modes

FirmAE supports multiple execution modes to accommodate different analysis needs:

| Mode | Flag | Purpose |
|------|------|---------|
| Check | -c | Test emulation capabilities |
| Analysis | -a | Perform vulnerability analysis |
| Run | -r | Run for web service testing or custom analysis |
| Debug (User) | -d | User-level debugging |
| Debug (Kernel) | -b | Kernel-level boot debugging |

These execution modes provide flexibility for different types of firmware analysis tasks.

Sources: [README.md:39-69](), [run.sh]()

## Summary of Improvements

FirmAE represents a significant advancement in firmware emulation and analysis technology, addressing key limitations of previous frameworks like Firmadyne:

1. **Higher Success Rate**: Increasing emulation success from 16.28% to 79.36%
2. **Comprehensive Analysis**: Enabling automated vulnerability discovery
3. **Scalability**: Supporting parallel processing through Docker
4. **Flexibility**: Providing configurable arbitration techniques
5. **Proven Effectiveness**: Discovering 12 new 0-day vulnerabilities in real-world devices

These capabilities make FirmAE an essential tool for security researchers analyzing embedded device firmware.

Sources: [README.md:3-7]()

---

# Page: System Requirements

# System Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/Dockerfile](core/Dockerfile)
- [install.sh](install.sh)

</details>



This document provides a comprehensive overview of the hardware and software prerequisites for running FirmAE, the automated firmware emulation and analysis framework. It details the minimum system specifications, required software dependencies, and configuration requirements needed to successfully deploy and operate FirmAE. For installation instructions, see [Installation and Setup](#2).

## 1. Hardware Requirements

FirmAE requires adequate resources to emulate firmware images and perform analysis:

### 1.1 Recommended System Specifications

| Component | Minimum Requirement | Recommended |
|-----------|---------------------|-------------|
| CPU | 4+ cores | 8+ cores |
| RAM | 8 GB | 16+ GB |
| Disk Space | 50 GB | 100+ GB |
| Network | Standard Ethernet connection | Gigabit Ethernet |

The resource requirements increase when emulating multiple firmware images simultaneously or when analyzing complex firmware.

```mermaid
graph LR
    subgraph "Hardware Requirements"
        CPU["CPU (8+ cores)"] --> Performance["Emulation Performance"]
        RAM["RAM (16+ GB)"] --> Performance
        Storage["Storage (100+ GB)"] --> Data["Firmware Storage & Analysis Results"]
        Network["Network Connection"] --> Internet["Internet Access for Dependencies"]
    end
```

Sources: [install.sh](), [core/Dockerfile]()

## 2. Software Prerequisites

FirmAE has been developed and tested primarily on Ubuntu 18.04 LTS but may work on other Linux distributions with appropriate package adjustments.

### 2.1 Base Operating System

- Ubuntu 18.04 LTS (recommended)
- Other Debian-based Linux distributions may work with modifications

```mermaid
graph TD
    subgraph "Software Environment"
        OS["Ubuntu 18.04 LTS"] --> Base["Base System"]
        
        Base --> Core["Core Dependencies"]
        Base --> Docker["Docker Environment"]
        Base --> DB["PostgreSQL Database"]
        Base --> Emulation["QEMU Emulation"]
        
        Core --> Analysis["Analysis Tools"]
    end
```

Sources: [core/Dockerfile:1-3]()

### 2.2 Core Dependencies

The following package categories are required for FirmAE:

#### 2.2.1 Basic Utilities

```
curl wget tar git ruby python python3 python3-pip bc
```

#### 2.2.2 System Utilities

```
busybox-static bash-static fakeroot dmsetup kpartx netcat-openbsd nmap snmp 
uml-utilities util-linux vlan socat net-tools iputils-ping iptables iproute2
```

#### 2.2.3 Firmware Analysis Tools

```
binwalk (v2.3.4)
mtd-utils gzip bzip2 tar arj lhasa p7zip p7zip-full cabextract fusecram 
cramfsswap squashfs-tools sleuthkit default-jdk cpio lzop lzma srecord 
zlib1g-dev liblzma-dev liblzo2-dev unzip python3-magic unrar
```

#### 2.2.4 QEMU Emulation Packages

```
qemu-system-arm qemu-system-mips qemu-system-x86 qemu-utils
```

Sources: [install.sh:3-59](), [core/Dockerfile:4-33]()

### 2.3 Docker Environment

FirmAE heavily relies on Docker for containerization and isolation:

- docker.io
- Docker user group configuration

```mermaid
graph TD
    subgraph "FirmAE Docker Environment"
        Docker["Docker Engine"] --> Container["FirmAE Container"]
        
        Container --> Binwalk["Binwalk v2.3.4"]
        Container --> QEMU["QEMU Systems:<br>ARM, MIPS, x86"]
        Container --> Utils["System Utilities"]
        Container --> Chrome["Google Chrome<br>(for Web Analysis)"]
        
        Host["Host System"] -- "Docker Socket" --> Container
        Host -- "Volume Mount<br>/work/FirmAE" --> Container
        Host -- "Volume Mount<br>/work/firmwares" --> Container
        Host -- "Network Access" --> Container
    end
```

Sources: [install.sh:8-11](), [core/Dockerfile]()

### 2.4 Database Configuration

FirmAE requires PostgreSQL for storing firmware metadata and analysis results:

- PostgreSQL database server
- Database user: `firmadyne` with password `firmadyne`
- Database name: `firmware`
- PostgreSQL configuration to listen on addresses `172.17.0.1`, `127.0.0.1`, and `localhost`

Sources: [install.sh:14-23]()

### 2.5 Python Packages

```
psycopg2 psycopg2-binary python-lzo cstruct ubi_reader coloredlogs
selenium bs4 requests future paramiko pysnmp==4.4.6 pycryptodome
```

Sources: [install.sh:6,23,40,45,49](), [core/Dockerfile:9,12,27,36]()

### 2.6 Analysis Tools

FirmAE includes several components for vulnerability analysis:

- Google Chrome
- ChromeDriver (v2.38)
- RouterSploit framework with dependencies

Sources: [install.sh:44-50,55-59](), [core/Dockerfile:36-41]()

## 3. System Configuration Requirements

### 3.1 Network Configuration

FirmAE requires specific network capabilities to properly emulate firmware networking:

- Support for TAP interfaces
- Bridge control capabilities
- IP routing and firewall functionalities
- Network address translation (NAT)

### 3.2 Docker Configuration

```mermaid
graph TD
    subgraph "Docker Configuration Requirements"
        User["User in Docker Group"] --> Permissions["Container Permissions"]
        Socket["Docker Socket Access"] --> API["Docker API Access"]
        Networking["Docker Bridge Network"] --> DB_Access["DB Access (172.17.0.1)"]
        Volumes["Volume Mounts"] --> Data_Storage["Firmware Data Storage"]
    end
```

The Docker environment must be configured with:

- User added to the Docker group (`usermod -aG docker $USER`)
- Access to Docker socket
- Permission to create network interfaces
- Adequate storage volumes

Sources: [install.sh:9-11](), [core/Dockerfile:48-50]()

### 3.3 PostgreSQL Configuration

PostgreSQL must be configured to accept connections from the Docker container:

```
listen_addresses = '172.17.0.1,127.0.0.1,localhost'
host all all 172.17.0.1/24 trust
```

This allows the FirmAE container to connect to the database running on the host system.

Sources: [install.sh:19-20]()

## 4. Minimum vs. Recommended Requirements

The following table summarizes the minimum vs. recommended requirements for optimal FirmAE performance:

| Requirement | Minimum | Recommended |
|-------------|---------|-------------|
| Operating System | Ubuntu 18.04 LTS | Ubuntu 18.04 LTS |
| CPU | 4 cores | 8+ cores |
| RAM | 8 GB | 16+ GB |
| Disk Space | 50 GB | 100+ GB |
| Docker | Basic Docker | Docker with user in docker group |
| Network | Basic networking | Full control over network interfaces |
| PostgreSQL | Basic setup | Optimized for performance |

## 5. Installation Verification

A successful FirmAE installation will have:

1. All dependencies installed
2. PostgreSQL database properly configured
3. Docker container operational
4. Network interfaces properly configured
5. QEMU emulation functioning

```mermaid
flowchart TD
    subgraph "FirmAE Environment Verification"
        Start["Start Verification"] --> Dependencies["Check Dependencies"]
        Dependencies --> Docker["Test Docker Container"]
        Docker --> Database["Verify Database Connection"]
        Database --> Network["Test Network Configuration"]
        Network --> QEMU["Verify QEMU Emulation"]
        QEMU --> Analysis["Test Analysis Components"]
        Analysis --> End["Verification Complete"]
        
        Dependencies -- "Missing" --> Install["Install Dependencies"]
        Install --> Dependencies
        
        Docker -- "Failed" --> Fix_Docker["Fix Docker Configuration"]
        Fix_Docker --> Docker
        
        Database -- "Failed" --> Fix_DB["Fix PostgreSQL Configuration"]
        Fix_DB --> Database
        
        Network -- "Failed" --> Fix_Network["Fix Network Configuration"]
        Fix_Network --> Network
        
        QEMU -- "Failed" --> Fix_QEMU["Fix QEMU Installation"]
        Fix_QEMU --> QEMU
        
        Analysis -- "Failed" --> Fix_Analysis["Fix Analysis Tools"]
        Fix_Analysis --> Analysis
    end
```

Sources: [install.sh](), [core/Dockerfile]()

## 6. Compatibility Notes

- FirmAE is primarily designed for Linux environments and has been tested most thoroughly on Ubuntu 18.04 LTS.
- While it may run on other distributions, additional configuration might be required.
- FirmAE is not designed to run on Windows natively but could potentially work through WSL2 (Windows Subsystem for Linux) with proper configuration.
- Mac OS X support is not officially tested.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [download.sh](download.sh)
- [install.sh](install.sh)

</details>



This page provides comprehensive instructions for installing and configuring the FirmAE framework on your system. It covers the complete setup process from initial dependencies to final verification. For Docker-specific environment configuration, see [Docker Environment Setup](#2.1), and for detailed configuration options, refer to [Configuration Options](#2.2).

## Prerequisites

Before installing FirmAE, ensure your system meets the following requirements:

- Ubuntu 18.04 or newer (recommended)
- At least 4GB RAM
- At least 20GB free disk space
- Administrative (sudo) privileges

## Installation Process Overview

FirmAE installation involves several key steps, from system preparation to binary tool acquisition. The process is managed by two main scripts: `install.sh` and `download.sh`.

```mermaid
flowchart TD
    start([Start Installation]) --> prerequisites["Install System Prerequisites"]
    prerequisites --> db["Configure PostgreSQL Database"]
    db --> tools["Install Analysis Tools"]
    tools --> qemu["Install QEMU"]
    qemu --> binaries["Download Binary Tools"]
    binaries --> docker["Configure Docker"]
    docker --> verify["Verify Installation"]
    verify --> end([Installation Complete])
```

Sources: [install.sh:1-60](), [download.sh:1-57]()

## Step 1: Clone the Repository

First, clone the FirmAE repository to your local system:

```bash
git clone https://github.com/pr0v3rbs/FirmAE.git
cd FirmAE
```

## Step 2: Run the Installation Script

The main installation script `install.sh` automates the setup of all required dependencies and tools:

```bash
./install.sh
```

This script performs the following operations:

| Operation | Description |
|-----------|-------------|
| System Packages | Installs base packages like git, Python, curl, etc. |
| Docker Setup | Installs Docker and adds your user to the docker group |
| PostgreSQL | Sets up the database used to track firmware analysis |
| Binwalk | Installs firmware extraction tool and its dependencies |
| QEMU | Installs emulation engines for supported architectures |
| Analysis Tools | Installs Chrome, Selenium, and other analysis dependencies |

Sources: [install.sh:3-59]()

### Database Configuration Details

The installation script configures PostgreSQL with the following settings:

- Creates a user `firmadyne` with password `firmadyne`
- Creates a database named `firmware`
- Loads the schema from `./database/schema`
- Configures PostgreSQL to listen on 172.17.0.1 (Docker bridge), 127.0.0.1, and localhost
- Allows connections from the Docker subnet (172.17.0.1/24)

Sources: [install.sh:14-20]()

## Step 3: Download Binary Tools

After the main installation, run the download script to fetch necessary binary tools:

```bash
./download.sh
```

The download script retrieves the following components:

```mermaid
graph TD
    subgraph "Downloaded Binary Components"
        direction LR
        
        subgraph "Kernel Images"
            k1["MIPS Little-Endian (v2.6/v4.1)"]
            k2["MIPS Big-Endian (v2.6/v4.1)"]
            k3["ARM Little-Endian (v4.1)"]
        end
        
        subgraph "System Tools"
            b1["Busybox Utilities"]
            b2["Console Tools"]
            b3["NVRAM Libraries"]
        end
        
        subgraph "Debugging Tools"
            d1["GDB"]
            d2["GDBServer"]
            d3["Strace"]
        end
    end
```

Sources: [download.sh:11-56]()

These binaries are essential for emulating different firmware architectures and providing necessary system functionalities within the emulated environment.

## Step 4: Restart System or Re-login

After installation, you need to restart your system or log out and log back in to ensure Docker permissions are applied correctly:

```bash
sudo reboot
```

Alternatively, you can reload your group memberships without logging out:

```bash
newgrp docker
```

## Installation Architecture

The following diagram illustrates the component relationships established during installation:

```mermaid
graph TB
    subgraph "Host System"
        install["install.sh"]
        download["download.sh"]
        docker_config["Docker Configuration"]
        postgres["PostgreSQL Database"]
        
        subgraph "Installed Tools"
            binwalk["Binwalk"]
            qemu["QEMU"]
            chromedriver["ChromeDriver"]
            python_deps["Python Dependencies"]
        end
        
        subgraph "Downloaded Binaries"
            kernels["Architecture-specific Kernels"]
            busybox["Busybox Utilities"]
            libnvram["NVRAM Libraries"]
            debug_tools["Debugging Tools"]
        end
    end
    
    install --> docker_config
    install --> postgres
    install --> binwalk
    install --> qemu
    install --> chromedriver
    install --> python_deps
    
    download --> kernels
    download --> busybox
    download --> libnvram
    download --> debug_tools
    
    postgres --> |"Used by"| docker_config
    kernels --> |"Used by"| qemu
```

Sources: [install.sh:1-60](), [download.sh:1-57]()

## Verifying Installation

After completing the installation process, verify that all components are properly installed:

1. **Check Docker installation**:
   ```bash
   docker --version
   ```

2. **Verify PostgreSQL configuration**:
   ```bash
   sudo -u postgres psql -c "\l" | grep firmware
   ```

3. **Check binary tools**:
   ```bash
   ls -la binaries/
   ```

All binary files should be present in the `binaries/` directory, and the PostgreSQL database should be configured correctly.

## Installation Components Relationship to Code

The installation process sets up several key components that interact with the FirmAE codebase:

```mermaid
graph LR
    subgraph "Installation Components"
        install["install.sh"]
        download["download.sh"]
        postgres["PostgreSQL"]
        binaries["Binary Tools"]
    end
    
    subgraph "Core FirmAE Components"
        extractor["extractor.py"]
        makeImage["makeImage.sh"]
        makeNetwork["makeNetwork.py"]
        run["run.sh"]
        analyses["analyses_all.sh"]
    end
    
    install --> postgres
    download --> binaries
    
    postgres --> |"Stores firmware metadata"| extractor
    binaries --> |"Provides kernels for"| makeImage
    binaries --> |"Provides utilities for"| run
    binaries --> |"Enables debugging in"| analyses
```

Sources: [install.sh:1-60](), [download.sh:1-57]()

## Troubleshooting Installation Issues

### Common Docker Issues

If you encounter Docker permission issues after installation:

```bash
# Check if your user is in the Docker group
groups | grep docker

# If not present, add your user and reload groups
sudo usermod -aG docker $USER
newgrp docker
```

### PostgreSQL Configuration Issues

If FirmAE cannot connect to the PostgreSQL database:

```bash
# Check if PostgreSQL is running
sudo systemctl status postgresql

# Verify the PostgreSQL configuration
sudo grep -A 3 "listen_addresses" /etc/postgresql/*/main/postgresql.conf
sudo grep -A 3 "172.17.0.1" /etc/postgresql/*/main/pg_hba.conf

# Restart PostgreSQL
sudo systemctl restart postgresql
```

### Missing Binaries

If you encounter "file not found" errors related to missing binaries:

```bash
# Re-run the download script
./download.sh

# Verify file permissions
chmod +x binaries/*
```

Sources: [install.sh:9-20](), [download.sh:1-57]()

## Next Steps

After completing installation, proceed to [Firmware Analysis Workflow](#3) to learn how to use FirmAE for analyzing firmware images.

---

# Page: Docker Environment Setup

# Docker Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/Dockerfile](core/Dockerfile)
- [docker-helper.py](docker-helper.py)

</details>



This page details the Docker-based containerization approach used by FirmAE for firmware emulation and analysis. It covers Docker image configuration, container setup, and the helper utilities that manage containerized firmware analysis workflows. For information about other configuration options outside of Docker, see [Configuration Options](#2.2).

## Docker Architecture in FirmAE

FirmAE utilizes Docker to create isolated environments for firmware analysis, ensuring clean and reproducible emulation across different firmware samples. The containerization strategy allows for parallel analysis of multiple firmware images while managing system resource allocation.

```mermaid
graph TD
    subgraph "Host System"
        docker_helper["docker-helper.py"]
        host_fs["Host Filesystem"]
        db[(PostgreSQL DB)]
    end
    
    subgraph "Docker Container (FirmAE Core)"
        run["run.sh"]
        extractor["extractor.py"]
        qemu["QEMU Emulator"]
        analysis["analyses_all.sh"]
    end
    
    docker_helper -->|"creates/manages"| run
    host_fs -->|"mounted at /work/firmwares/"| run
    host_fs -->|"mounted at /work/FirmAE/"| run
    extractor -->|"accesses"| db
    run -->|"executes"| extractor
    run -->|"configures"| qemu
    run -->|"executes"| analysis
    analysis -->|"stores results"| host_fs
```

Sources: [docker-helper.py:18-203](), [core/Dockerfile:48-53]()

## Docker Container Configuration

### Base Docker Image

FirmAE's container environment is defined in the `core/Dockerfile`, which establishes an Ubuntu 18.04 base with all necessary dependencies for firmware extraction, emulation, and analysis.

Key components installed in the Docker image include:

- **System Tools**: Network utilities, system administration tools
- **Firmware Analysis Tools**: Binwalk (v2.3.4), extraction utilities
- **Emulation Components**: QEMU for ARM, MIPS, and x86
- **Analysis Tools**: Python libraries for vulnerability analysis

```mermaid
graph TB
    base["Ubuntu 18.04 Base Image"]
    --> sys_utils["System Utilities (net-tools, iptables, etc.)"]
    --> python["Python Environment (python3, pip)"]
    --> binwalk["Binwalk 2.3.4 & Extraction Tools"]
    --> qemu["QEMU System (arm, mips, x86)"]
    --> analysis["Analysis Tools & Libraries"]
    --> final["Final fcore Image"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [core/Dockerfile:1-37]()

### Volumes and Environment Variables

The Docker container mounts two key volumes from the host system:

1. **FirmAE Framework Directory**: Mounted at `/work/FirmAE` in the container
2. **Firmware Storage Directory**: Mounted at `/work/firmwares` in the container

This approach allows the container to access the FirmAE codebase and target firmware files while keeping analysis results persistent on the host system.

The container sets up key environment variables to control FirmAE's behavior:

| Environment Variable | Value | Purpose |
|----------------------|-------|---------|
| USER | root | Ensures scripts run with proper permissions |
| FIRMAE_DOCKER | true | Signals to FirmAE that it's running in Docker |

Sources: [core/Dockerfile:47-53](), [docker-helper.py:48-56]()

## Docker Helper Utility

FirmAE provides a Python utility (`docker-helper.py`) that manages Docker containers for firmware analysis. This tool handles creating, monitoring, and terminating containers as needed.

### Container Lifecycle Management

The Docker helper creates containers with a specific naming pattern: `docker{idx}_{firmware}`, where `idx` is an identifier and `firmware` is the firmware file name. Each container is initialized with:

- Privileged execution (required for network configuration)
- Access to host devices
- Mounted FirmAE and firmware volumes

```mermaid
sequenceDiagram
    participant User
    participant docker_helper as "docker_helper.py"
    participant Docker as "Docker Engine"
    participant Container as "FirmAE Container"
    participant DB as "PostgreSQL DB"
    
    User->>docker_helper: Execute with mode and firmware
    docker_helper->>Docker: Create container (docker run)
    Docker->>Container: Initialize
    docker_helper->>Container: Execute run.sh with parameters
    Container->>DB: Connect and query
    Container->>Container: Process firmware
    Container-->>docker_helper: Analysis results
    docker_helper->>Docker: Stop container
```

Sources: [docker-helper.py:44-69](), [docker-helper.py:211-215]()

### Container Execution Modes

The Docker helper supports several execution modes for firmware analysis:

| Mode | Option | Purpose |
|------|--------|---------|
| Emulation | `-e` | Only emulate firmware |
| Combined | `-ec` | Emulate and check firmware |
| Analysis | `-ea` | Emulate and analyze firmware for vulnerabilities |
| Debug | `-ed` | Run in debug mode with interactive shell |
| Remote Debug | `-er` | Run with remote debugging enabled |

Sources: [docker-helper.py:205-209](), [docker-helper.py:226-284]()

## Running Firmware Analysis in Docker

### Single Firmware Analysis

To analyze a single firmware image, FirmAE creates one Docker container that handles the entire process:

```bash
sudo ./docker-helper.py -ec [brand] [firmware_path]
```

The process includes:
1. Container creation with a unique name
2. Firmware extraction (`extractor.py`)
3. QEMU image creation
4. Network configuration
5. Emulation testing
6. Results storage on the host filesystem

Sources: [docker-helper.py:225-240]()

### Parallel Batch Analysis

For batch analysis of multiple firmware images, FirmAE uses Python's multiprocessing to create and manage multiple Docker containers in parallel:

```mermaid
graph TD
    input["Firmware List File/Directory"]
    -->parser["Parse Firmware List"]
    -->cores["Determine Available CPU Cores"]
    -->pool["Create Process Pool"]
    
    pool-->|"Firmware 1"| container1["Docker Container 1"]
    pool-->|"Firmware 2"| container2["Docker Container 2"]
    pool-->|"Firmware N"| containerN["Docker Container N"]
    
    container1-->results["Collect Results"]
    container2-->results
    containerN-->results
```

The Docker helper automatically:
- Determines the number of available CPU cores
- Creates a process pool limited to available cores
- Assigns each firmware to a process
- Collects and aggregates results

Sources: [docker-helper.py:241-272]()

## Docker Communication Mechanisms

FirmAE's Docker containers communicate with the host system through several mechanisms:

1. **File System**: Results and logs are written to the mounted volumes
2. **Database**: Containers connect to PostgreSQL on the host for metadata storage
3. **Network**: Containers configure TAP interfaces and bridges for firmware network emulation

The Docker helper provides methods to:
- Execute commands within containers (`run_command`)
- Run scripts inside containers (`run_script`)
- Check analysis results from the host (`check_result`)

Sources: [docker-helper.py:152-203](), [docker-helper.py:96-104]()

## Troubleshooting Docker Setup

Common issues with the Docker environment include:

1. **Database Connection Failures**: Containers may fail to connect to the host PostgreSQL database
   - Check for errors in the firmware log file
   - Verify PostgreSQL is running on the host
   
2. **Resource Limitations**: When running multiple containers in parallel
   - Reduce the number of parallel containers
   - Increase host system memory or CPU resources

3. **Networking Issues**: TAP interface or bridge configuration problems
   - Use the `get_docker_tap_ip` method to debug container networking
   - Check container logs for network configuration errors

Sources: [docker-helper.py:94-97](), [docker-helper.py:196-203]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [firmae.config](firmae.config)

</details>



This page documents the configuration options and environment variables used throughout the FirmAE framework. These settings control the behavior of firmware emulation, specify paths to important directories, and provide utility functions used by various scripts in the system. For information about Docker environment setup, see [Docker Environment Setup](#2.1).

## Core Configuration File

The central configuration file for FirmAE is [firmae.config](), which contains environment variables, path definitions, and utility functions used by all the major scripts in the system.

```mermaid
graph TD
    subgraph "firmae.config File Structure"
        config["firmae.config"]
        arb["Arbitration Flags"]
        timeout["Timeout Settings"]
        env["Environment Variables"]
        paths["Directory Paths"]
        helpers["Helper Functions"]
        
        config --> arb
        config --> timeout
        config --> env
        config --> paths
        config --> helpers
    end
    
    subgraph "Imported By"
        run["run.sh"]
        debug["debug.py"]
        extract["extractor.py"]
        makeImg["makeImage.sh"]
        makeNet["makeNetwork.py"]
    end
    
    config --> run
    config --> debug
    config --> extract
    config --> makeImg
    config --> makeNet
```

Sources: [firmae.config]()

## Arbitration Technique Flags

FirmAE implements five arbitration techniques that significantly improve the emulation success rate. These can be individually enabled or disabled through boolean flags in the configuration file.

| Flag | Description | Default |
|------|-------------|---------|
| `FIRMAE_BOOT` | Controls boot-related arbitration techniques | `true` |
| `FIRMAE_NET` | Controls network-related arbitration techniques | `true` |
| `FIRMAE_NVRAM` | Controls NVRAM-related arbitration techniques | `true` |
| `FIRMAE_KERNEL` | Controls kernel-related arbitration techniques | `true` |
| `FIRMAE_ETC` | Controls miscellaneous arbitration techniques | `true` |

These flags can be modified in [firmae.config:3-7]() to customize the emulation process according to specific needs.

```mermaid
flowchart LR
    subgraph "Arbitration Techniques"
        boot["FIRMAE_BOOT"]
        network["FIRMAE_NET"]
        nvram["FIRMAE_NVRAM"]
        kernel["FIRMAE_KERNEL"]
        etc["FIRMAE_ETC"]
    end
    
    subgraph "System Components"
        boot --> bootProc["Boot Process"]
        network --> netConfig["Network Configuration"]
        nvram --> nvramSim["NVRAM Simulation"]
        kernel --> kernelMod["Kernel Modifications"]
        etc --> miscFix["Miscellaneous Fixes"]
    end
    
    subgraph "Affects"
        bootProc --> emul["Emulation Success Rate"]
        netConfig --> emul
        nvramSim --> emul
        kernelMod --> emul
        miscFix --> emul
    end
```

Sources: [firmae.config:3-7](), [README.md:74-86]()

## Timeout Settings

The configuration file includes timeout settings that vary based on whether the `FIRMAE_ETC` flag is enabled:

| Variable | With `FIRMAE_ETC=true` | With `FIRMAE_ETC=false` | Purpose |
|----------|------------------------|-------------------------|---------|
| `TIMEOUT` | 240 seconds | 60 seconds | General operation timeout |
| `CHECK_TIMEOUT` | 360 seconds | 60 seconds | Network connectivity check timeout |

These values can be customized in [firmae.config:9-15]() if longer or shorter timeouts are needed for specific firmware.

Sources: [firmae.config:9-15]()

## Environment Variables and Paths

FirmAE sets environment variables and directory paths differently based on whether it's running in a Docker container or directly on the host system.

### Environment-Specific Variables

```mermaid
flowchart TD
    start["Environment Check"]
    docker_check{"FIRMAE_DOCKER set?"}
    
    docker_env["Docker Environment:
    FIRMAE_DIR=/work/FirmAE
    PSQL_IP=172.17.0.1"]
    
    host_env["Host Environment:
    FIRMAE_DIR=current directory
    PSQL_IP=127.0.0.1"]
    
    start --> docker_check
    docker_check -- "Yes" --> docker_env
    docker_check -- "No" --> host_env
```

Sources: [firmae.config:17-23]()

### Directory and Binary Paths

FirmAE defines the following directory paths for various components:

| Variable | Description |
|----------|-------------|
| `BINARY_DIR` | Location of tool binaries needed for emulation |
| `TARBALL_DIR` | Location of firmware image tarballs |
| `SCRATCH_DIR` | Working directory for extracted firmware |
| `SCRIPT_DIR` | Location of FirmAE scripts |

Additionally, the `BINARIES` array defines essential binaries required for the emulation process:

```
BINARIES=( "busybox" "console" "gdb" "gdbserver" "strace" "libnvram.so" "libnvram_ioctl.so" )
```

Sources: [firmae.config:25-31]()

## Helper Functions

The configuration file includes numerous helper functions that provide standardized ways to interact with different system components. These functions are used throughout FirmAE's scripts.

```mermaid
graph TD
    subgraph "Helper Function Categories"
        val["Validation Functions"]
        fs["Filesystem Functions"]
        kernel["Kernel Functions"]
        qemu["QEMU Functions"]
        net["Network Functions"]
        part["Partition Functions"]
    end
    
    subgraph "Validation Functions"
        val --> check_arch["check_arch()"]
        val --> check_number["check_number()"]
        val --> check_root["check_root()"]
    end
    
    subgraph "Filesystem Functions"
        fs --> get_fs["get_fs()"]
        fs --> get_fs_mount["get_fs_mount()"]
        fs --> get_scratch["get_scratch()"]
    end
    
    subgraph "Kernel Functions"
        kernel --> get_kernel["get_kernel()"]
        kernel --> get_boot_kernel["get_boot_kernel()"]
        kernel --> get_binary["get_binary()"]
    end
    
    subgraph "QEMU Functions"
        qemu --> get_qemu["get_qemu()"]
        qemu --> get_qemu_disk["get_qemu_disk()"]
        qemu --> get_qemu_machine["get_qemu_machine()"]
    end
    
    subgraph "Network Functions"
        net --> check_network["check_network()"]
    end
    
    subgraph "Partition Functions"
        part --> get_device["get_device()"]
        part --> add_partition["add_partition()"]
        part --> del_partition["del_partition()"]
    end
```

Sources: [firmae.config:35-323]()

### Architecture-Related Functions

The following functions handle architecture-specific configuration:

| Function | Purpose | Input |
|----------|---------|-------|
| `check_arch()` | Validates architecture names | Architecture string (armel, mipseb, mipsel) |
| `get_kernel()` | Returns path to kernel image | Architecture string |
| `get_boot_kernel()` | Returns path to boot kernel | Architecture string |
| `get_binary()` | Returns path to architecture-specific binary | Binary name and architecture |
| `get_qemu()` | Returns QEMU command for architecture | Architecture string |
| `get_qemu_disk()` | Returns appropriate disk device for QEMU | Architecture string |
| `get_qemu_machine()` | Returns QEMU machine type | Architecture string |

The architecture options that FirmAE supports are:
- `armel`: ARM little-endian architecture
- `mipseb`: MIPS big-endian architecture
- `mipsel`: MIPS little-endian architecture

Sources: [firmae.config:35-54](), [firmae.config:90-223]()

### Filesystem and Path Functions

These functions handle filesystem paths and validation:

| Function | Purpose | Input |
|----------|---------|-------|
| `check_number()` | Validates image numbers | Image number |
| `get_fs()` | Returns path to the raw filesystem image | Image number |
| `get_fs_mount()` | Returns path to the mounted filesystem | Image number |
| `get_scratch()` | Returns path to the scratch directory | Image number |

Sources: [firmae.config:55-62](), [firmae.config:72-88](), [firmae.config:225-232]()

### Network and Connectivity Functions

The `check_network()` function is critical for testing network connectivity of the emulated firmware:

```mermaid
flowchart TD
    start["check_network() Start"] --> loop["Loop for CHECK_TIMEOUT seconds"]
    loop --> ip_loop["For each IP address"]
    
    ip_loop --> web_check{"Web service
    reachable?"}
    web_check -- "Yes" --> record_web["Record web access time"]
    web_check -- "No" --> ping_check{"Ping
    successful?"}
    
    ping_check -- "Yes" --> record_ping["Record ping time"]
    ping_check -- "No" --> continue["Continue to next IP"]
    
    record_web --> results["Return results:
    IP, Ping status, Web status,
    Ping time, Web time"]
    record_ping --> next_cycle["Next cycle or IP"]
    continue --> next_cycle
    
    next_cycle --> check_done{"Web service
    found?"}
    check_done -- "Yes" --> results
    check_done -- "No" --> loop
```

Sources: [firmae.config:234-284]()

### Partition Management Functions

These functions handle partition management for firmware images:

| Function | Purpose | Input |
|----------|---------|-------|
| `get_device()` | Gets the most recent device mapper path | None |
| `add_partition()` | Sets up a loopback device for a disk image | Image file path |
| `del_partition()` | Removes a partition mapping | Device path |

Sources: [firmae.config:286-323]()

## Docker Integration

When running in Docker mode, FirmAE uses modified paths and IP addresses:

| Variable | In Docker | On Host | Purpose |
|----------|-----------|---------|---------|
| `FIRMAE_DIR` | `/work/FirmAE` | Current directory | Base directory for FirmAE |
| `PSQL_IP` | `172.17.0.1` | `127.0.0.1` | PostgreSQL server IP address |

The Docker environment is detected through the presence of the `FIRMAE_DOCKER` environment variable, which is set when using the Docker container.

Sources: [firmae.config:17-23](), [README.md:88-108]()

## Customizing Configuration

To customize FirmAE's behavior for specific use cases, you can modify the appropriate sections of the [firmae.config]() file:

1. **Disable specific arbitration techniques** by setting the corresponding flag to `false`:
   ```sh
   FIRMAE_BOOT=true
   FIRMAE_NET=true
   FIRMAE_NVRAM=false  # Disable NVRAM arbitration
   FIRMAE_KERNEL=true
   FIRMAE_ETC=true
   ```

2. **Adjust timeout values** for more complex firmware that requires longer boot times:
   ```sh
   if (${FIRMAE_ETC}); then
     TIMEOUT=360  # Increased from 240
     CHECK_TIMEOUT=480  # Increased from 360
   else
     TIMEOUT=120  # Increased from 60
     CHECK_TIMEOUT=120  # Increased from 60
   fi
   ```

3. **Change directory paths** to accommodate different system configurations:
   ```sh
   BINARY_DIR=/custom/path/to/binaries/
   TARBALL_DIR=/custom/path/to/images/
   SCRATCH_DIR=/custom/path/to/scratch
   SCRIPT_DIR=/custom/path/to/scripts/
   ```

Sources: [firmae.config](), [README.md:74-86]()

---

# Page: Firmware Analysis Workflow

# Firmware Analysis Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run.sh](run.sh)

</details>



## Purpose and Scope

This page explains the end-to-end process for analyzing firmware images using FirmAE. The firmware analysis workflow consists of a series of stages from firmware extraction to emulation and optional vulnerability analysis. This page focuses specifically on the workflow itself; for details about individual components like firmware extraction or network configuration, see their respective dedicated pages ([Firmware Extraction Process](#3.1), [QEMU Image Creation](#3.2), [Network Configuration System](#3.3), and [Emulation Testing](#3.4)).

## Workflow Overview

The FirmAE firmware analysis workflow follows a linear pipeline architecture that progressively transforms a raw firmware image into an emulated system that can be analyzed. The process is highly automated, implementing multiple arbitration techniques to achieve a high emulation success rate.

```mermaid
flowchart TD
    firmware["Firmware Image"] --> extract["1. Firmware Extraction"]
    extract --> arch["2. Architecture Detection"]
    arch --> image["3. QEMU Image Creation"]
    image --> network["4. Network Configuration"]
    network --> emulation["5. Emulation Testing"]
    emulation --> result{Successful?}
    result -->|Yes| analysis["6. Vulnerability Analysis (Optional)"]
    result -->|No| debug["Debugging (Optional)"]
```

Sources: [run.sh:75-302](), [README.md:27-53]()

## Core Workflow Stages

### 1. Firmware Extraction

The first stage extracts both the filesystem and kernel from the firmware image. This extraction is performed using `extractor.py`, which creates a unique identifier (IID) for the firmware image and stores the extracted filesystem and kernel in the `images` directory.

Key activities:
- Extract filesystem from firmware image
- Extract kernel from firmware image
- Generate unique image identifier (IID)
- Create working directory in scratch space

Sources: [run.sh:104-124]()

### 2. Architecture Determination and Setup

Once the filesystem is extracted, FirmAE determines the architecture of the firmware to select the appropriate QEMU emulator. 

Key activities:
- Identify CPU architecture using `getArch.py`
- Validate that the architecture is supported
- Infer kernel version if kernel is available
- Create necessary metadata files

Sources: [run.sh:157-179]()

### 3. QEMU Image Creation

This stage prepares the filesystem for emulation by converting it to a format that QEMU can use.

Key activities:
- Import filesystem data into database using `tar2db.py`
- Create QEMU disk image using `makeImage.sh`
- Apply filesystem patches and modifications as needed

Sources: [run.sh:185-197]()

### 4. Network Configuration

FirmAE configures the network environment for the emulated firmware to ensure proper connectivity.

Key activities:
- Infer network interfaces using `makeNetwork.py`
- Configure network settings for emulation
- Set up TAP interfaces and bridges
- Prepare for connectivity testing

Sources: [run.sh:203-215]()

### 5. Emulation Testing

Once the image and network are prepared, FirmAE tests the emulation to verify that it works correctly.

Key activities:
- Run the emulation using appropriate QEMU binary
- Test network connectivity (ping test)
- Test web service availability
- Report success or failure

Sources: [run.sh:219-237]()

### 6. Vulnerability Analysis (Optional)

If emulation is successful and analysis mode is selected, FirmAE performs vulnerability analysis on the firmware.

Key activities:
- Wait for web services to start
- Run vulnerability analyses using `analyses_all.sh`
- Collect and report results
- Clean up resources after analysis

Sources: [run.sh:243-263]()

## Workflow Implementation

The firmware analysis workflow is implemented primarily in `run.sh`, which orchestrates the entire process. The script uses a modular approach where each stage is handled by specialized scripts and tools.

```mermaid
flowchart TD
    run_sh["run.sh (Main Orchestrator)"] --> extractor["extractor.py"]
    run_sh --> getArch["getArch.py"]
    run_sh --> inferKernel["inferKernel.py"]
    run_sh --> tar2db["tar2db.py"]
    run_sh --> makeImage["makeImage.sh"]
    run_sh --> makeNetwork["makeNetwork.py"]
    run_sh --> test_emulation["test_emulation.sh (implied)"]
    run_sh --> analyses_all["analyses_all.sh"]
    
    subgraph "Data Storage"
        images["images/ directory"]
        scratch["scratch/ directory"]
        postgres["PostgreSQL DB"]
    end
    
    extractor -->|"stores extracted files"| images
    extractor -->|"stores metadata"| postgres
    tar2db -->|"imports filesystem"| postgres
    getArch -->|"queries"| images
    makeImage -->|"creates"| scratch
    makeNetwork -->|"configures"| scratch
```

Sources: [run.sh:75-302]()

## Operational Modes

FirmAE supports several operational modes that affect how the workflow executes:

| Mode | Flag | Description | Exit Behavior |
|------|------|-------------|---------------|
| Check Mode | `-c` or `--check` | Checks if firmware can be emulated successfully | Exits after checking |
| Analyze Mode | `-a` or `--analyze` | Runs vulnerability analysis on successfully emulated firmware | Exits after analysis |
| Run Mode | `-r` or `--run` | Just runs the emulation without analysis | Keeps running until manually stopped |
| Debug Mode | `-d` or `--debug` | Enables debugging tools for the emulation | Keeps running until debugging complete |
| Boot Debug Mode | `-b` or `--boot` | Enables kernel boot debugging using QEMU | Keeps running until manually stopped |

Example usage:
```bash
# Check if firmware can be emulated
sudo ./run.sh -c <brand> <firmware>

# Analyze firmware for vulnerabilities
sudo ./run.sh -a <brand> <firmware>

# Run emulation without analysis
sudo ./run.sh -r <brand> <firmware>

# Debug emulation
sudo ./run.sh -d <brand> <firmware>

# Debug kernel boot process
sudo ./run.sh -b <brand> <firmware>
```

Sources: [run.sh:1-12](), [run.sh:30-48](), [README.md:39-48]()

## Workflow Monitoring and Metrics

FirmAE tracks various metrics during the workflow execution to help assess performance and diagnose issues:

1. **Time Measurements**: The duration of each stage is recorded in the scratch directory for the firmware:
   - Extraction time: `time_extract`
   - Architecture detection time: `time_arch`
   - Database import time: `time_tar`
   - Image creation time: `time_image`
   - Network configuration time: `time_network`
   - Analysis time (if applicable): `time_analyze`

2. **Status Indicators**:
   - `ping`: Whether network connectivity was achieved
   - `web`: Whether web service was accessible
   - `result`: Overall success or failure of emulation
   - `ip`: IP address of the emulated firmware

3. **Log Files**:
   - `tar2db.log`: Log of the database import process
   - `makeImage.log`: Log of the image creation process
   - `makeNetwork.log`: Log of the network configuration process

```mermaid
flowchart LR
    run_sh["run.sh"] --> metrics["Metrics Collection"]
    
    subgraph "Time Metrics"
        time_extract["time_extract"]
        time_arch["time_arch"]
        time_tar["time_tar"]
        time_image["time_image"]
        time_network["time_network"]
        time_analyze["time_analyze"]
    end
    
    subgraph "Status Indicators"
        ping["ping (boolean)"]
        web["web (boolean)"]
        result["result (boolean)"]
        ip["ip (string)"]
    end
    
    subgraph "Log Files"
        tar2db_log["tar2db.log"]
        makeImage_log["makeImage.log"]
        makeNetwork_log["makeNetwork.log"]
    end
    
    metrics --> time_extract
    metrics --> time_arch
    metrics --> time_tar
    metrics --> time_image
    metrics --> time_network
    metrics --> time_analyze
    
    metrics --> ping
    metrics --> web
    metrics --> result
    metrics --> ip
    
    metrics --> tar2db_log
    metrics --> makeImage_log
    metrics --> makeNetwork_log
```

Sources: [run.sh:151-152](), [run.sh:177-179](), [run.sh:189-190](), [run.sh:196-197](), [run.sh:214-215](), [run.sh:262-263]()

## Arbitration Techniques

FirmAE employs five key arbitration techniques to significantly increase the emulation success rate. These techniques can be enabled or disabled in the `firmae.config` file.

| Technique | Environment Variable | Description |
|-----------|----------------------|-------------|
| Boot Arbitration | `FIRMAE_BOOT` | Addresses issues in the boot process |
| Network Arbitration | `FIRMAE_NETWORK` | Resolves network configuration issues |
| NVRAM Arbitration | `FIRMAE_NVRAM` | Handles NVRAM emulation challenges |
| Kernel Arbitration | `FIRMAE_KERNEL` | Addresses kernel-level issues |
| /etc Arbitration | `FIRMAE_ETC` | Resolves configuration file issues |

Sources: [README.md:71-86]()

## Performance Considerations

The firmware analysis workflow is designed to be robust but has some built-in safeguards:

1. **Timeouts**: Various stages have timeouts to prevent hanging:
   - Extraction has a 300-second timeout
   - Network configuration has a configurable timeout (default: 240 seconds when `/etc` arbitration is enabled)

2. **Parallel Execution**: When using Docker, multiple firmware analyses can be executed in parallel using `docker-helper.py`

3. **Resource Cleanup**: The workflow includes cleanup steps to release resources after completion

Sources: [run.sh:107-109](), [run.sh:123-124](), [run.sh:205-208](), [README.md:95-101]()

---

# Page: Firmware Extraction Process

# Firmware Extraction Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/unstuff](core/unstuff)
- [sources/extractor/extractor.py](sources/extractor/extractor.py)

</details>



This document details the firmware extraction mechanism in FirmAE, focusing on how the framework extracts filesystems and kernels from various firmware images. This extraction process is a crucial first step in the firmware analysis workflow, as it prepares the firmware contents for subsequent emulation and vulnerability analysis. For information about creating QEMU images from the extracted components, see [QEMU Image Creation](#3.2).

## Overview

FirmAE's extraction system identifies and extracts both the kernel and root filesystem from firmware packages. The extraction process uses Binwalk for initial firmware scanning and implements several specialized extraction techniques for handling different firmware formats.

```mermaid
flowchart TD
    subgraph "Firmware Extraction Process"
        input["Input Firmware"]
        extract["Extractor"]
        scan["Binwalk Scan"]
        check_fw["Firmware Type Check"]
        check_fs["Filesystem Check"]
        check_kernel["Kernel Check"]
        recursive["Recursive Extraction"]
        kernel["Extracted Kernel"]
        rootfs["Extracted Root Filesystem"]
        
        input --> extract
        extract --> scan
        scan --> check_fw
        check_fw -->|Known Format| kernel
        check_fw -->|Known Format| rootfs
        check_fw -->|Unknown Format| check_kernel
        check_fw -->|Unknown Format| check_fs
        check_fs -->|Found Filesystem| rootfs
        check_kernel -->|Found Kernel| kernel
        check_fs -->|Not Found| recursive
        check_kernel -->|Not Found| recursive
        recursive -->|Found Files| scan
    end
```

Sources: [sources/extractor/extractor.py:20-211](), [sources/extractor/extractor.py:397-479]()

## Key Components

The firmware extraction process is implemented primarily by two classes in `extractor.py`:

1. **Extractor**: The main class that manages the overall extraction process
2. **ExtractionItem**: Represents a single item being processed during extraction

```mermaid
classDiagram
    class Extractor {
        -input: str
        -output_dir: str
        -do_kernel: bool
        -do_rootfs: bool
        -kernel_done: bool
        -rootfs_done: bool
        -visited: dict
        -pool: multiprocessing.Pool
        +extract()
        +io_find_rootfs()
        +io_dd()
        +io_md5()
        +magic()
    }
    
    class ExtractionItem {
        -extractor: Extractor
        -item: str
        -temp: str
        -tag: str
        -depth: int
        -checksum: str
        -database: Connection
        +extract()
        -_check_firmware()
        -_check_kernel()
        -_check_rootfs()
        -_check_recursive()
        -_check_blacklist()
    }
    
    Extractor --> ExtractionItem : creates
    ExtractionItem --> Extractor : references
```

Sources: [sources/extractor/extractor.py:21-211](), [sources/extractor/extractor.py:213-735]()

## Extraction Workflow

### 1. Initialization

The extraction process begins with the creation of an `Extractor` instance, which accepts parameters such as:

- Input file or directory path
- Output directory path
- Flags for extracting kernel and/or root filesystem
- Number of parallel processes
- Database connection for tracking results

Sources: [sources/extractor/extractor.py:37-68]()

### 2. File Processing

For each firmware file, the `Extractor` creates an `ExtractionItem` instance that handles the extraction of that specific file:

1. Generate an MD5 checksum to identify the file
2. Check if the file has been processed before
3. Check if the file type is blacklisted
4. Create a temporary directory for extraction
5. Use Binwalk to scan and extract the file contents
6. Process the Binwalk results

Sources: [sources/extractor/extractor.py:180-211](), [sources/extractor/extractor.py:397-479]()

### 3. Firmware Format Detection

The extractor can identify and handle several firmware formats through the `_check_firmware()` method:

```mermaid
flowchart TD
    input["Input File"] --> scan["Binwalk Scan"]
    scan --> check{"Firmware Format Check"}
    check -->|"uImage Header"| uimage["Extract uImage Kernel"]
    check -->|"TP-Link/TRX Header"| extract["Extract Kernel & Rootfs by Offset"]
    check -->|"Other"| other["Try Other Methods"]
    
    subgraph "Offset-based Extraction"
        extract --> extract_kernel["Extract Kernel\nusing dd"]
        extract --> extract_rootfs["Extract Rootfs\nusing dd"]
    end
    
    uimage --> output_kernel["Output Kernel File"]
    extract_kernel --> output_kernel
    extract_rootfs --> output_rootfs["Output Rootfs Archive"]
```

Sources: [sources/extractor/extractor.py:529-632]()

### 4. Kernel Identification

If the firmware format is not recognized, the extractor attempts to identify the kernel by searching for kernel version strings:

```
Linux kernel version 2.6.X
```

When a Linux kernel is found, it is copied to the output directory with a `.kernel` extension.

Sources: [sources/extractor/extractor.py:634-656]()

### 5. Root Filesystem Extraction

For root filesystem identification, the extractor examines extracted directories to find those that contain standard Linux filesystem structures:

```
bin/, etc/, dev/, home/, lib/, etc.
```

When a valid filesystem is found, it is archived as a `.tar.gz` file in the output directory.

Sources: [sources/extractor/extractor.py:149-178](), [sources/extractor/extractor.py:658-680]()

### 6. Recursive Extraction

For compressed or archived files that don't immediately yield a kernel or root filesystem, the extractor recursively processes their contents:

1. Walk through the extracted files
2. Create new `ExtractionItem` instances for each file
3. Process each file using the same extraction logic
4. Continue until kernel and root filesystem are found or recursion depth limit is reached

Sources: [sources/extractor/extractor.py:685-735]()

## Extraction Techniques

### Direct Extraction

For known firmware formats like uImage or TRX, the extractor directly extracts the kernel and root filesystem using offset and size information:

1. Parse header information to determine offsets and sizes
2. Use `dd` equivalent functionality to extract specific sections
3. Process the extracted sections as separate items

Sources: [sources/extractor/extractor.py:529-632](), [sources/extractor/extractor.py:80-92]()

### Filesystem Recognition

To identify valid root filesystems, the extractor uses a heuristic approach:

1. Define a list of standard UNIX directories (`bin`, `etc`, `dev`, etc.)
2. Count how many of these directories exist in an extracted path
3. If the count exceeds a threshold (default: 4), consider it a valid root filesystem

This approach allows the extractor to identify root filesystems across various Linux-based firmware.

Sources: [sources/extractor/extractor.py:29-31](), [sources/extractor/extractor.py:149-178]()

## Database Integration

The extraction process can optionally track results in a PostgreSQL database:

- Firmware image metadata (filename, brand, MD5 hash)
- Extraction status (kernel and root filesystem extraction success)
- Kernel version information

```mermaid
flowchart LR
    extract["Extractor"] -->|"Stores metadata"| db[(PostgreSQL DB)]
    db --> tables["Tables:
    - brand
    - image"]
```

Sources: [sources/extractor/extractor.py:278-319](), [sources/extractor/extractor.py:357-375]()

## Handling Different File Types

The extraction process includes a file type blacklisting mechanism to avoid processing irrelevant files:

- Executable files (ELF, PE)
- Object files and shared libraries
- PDF, Word, and other document formats
- Image, text, and video files

This filtering improves extraction efficiency by focusing on file types likely to contain firmware components.

Sources: [sources/extractor/extractor.py:483-527]()

## Command Line Usage

The extractor can be used directly from the command line:

```
extractor.py <input> <output> [-nf] [-nk] [-np] [-b BRAND] [-d]
```

Options:
- `-nf`: Disable root filesystem extraction
- `-nk`: Disable kernel extraction
- `-np`: Disable parallel processing
- `-b BRAND`: Specify the firmware brand
- `-d`: Enable debug output

Sources: [sources/extractor/extractor.py:750-780]()

## Integration with FirmAE Workflow

The extraction process is the first major step in the FirmAE analysis workflow:

```mermaid
flowchart LR
    fw["Firmware Image"] --> extract["Firmware Extraction\n(extractor.py)"]
    extract -->|"kernel.bin"| image["QEMU Image Creation\n(makeImage.sh)"]
    extract -->|"rootfs.tar.gz"| image
    image --> network["Network Configuration\n(makeNetwork.py)"]
    network --> emulation["Emulation Testing\n(test_emulation.sh)"]
```

After extraction, the extracted kernel and root filesystem are used by the QEMU image creation process, which prepares them for emulation.

Sources: [sources/extractor/extractor.py:397-479]()

## Limitations and Considerations

- The extraction process relies heavily on Binwalk for initial file scanning and extraction
- Certain firmware formats may not be recognized and might require custom extraction methods
- Recursion depth and breadth are limited to prevent excessive processing
- Some firmware may use custom compression or encryption that requires specialized handling

Sources: [sources/extractor/extractor.py:411-412](), [sources/extractor/extractor.py:717-720]()

---

# Page: QEMU Image Creation

# QEMU Image Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/fixImage.sh](scripts/fixImage.sh)
- [scripts/inferFile.sh](scripts/inferFile.sh)
- [scripts/makeImage.sh](scripts/makeImage.sh)

</details>



This documentation explains the process of creating QEMU-compatible images from extracted firmware files in FirmAE. This is a crucial step that transforms extracted firmware files into a format that can be emulated in QEMU. For information about the extraction process itself, see [Firmware Extraction Process](#3.1). For details on network configuration after image creation, see [Network Configuration System](#3.3).

## Overview

The QEMU image creation process prepares an emulatable filesystem from the firmware extracted during the firmware analysis workflow. This process involves creating a raw disk image, formatting it, populating it with the extracted firmware filesystem, and then applying modifications to enable proper emulation.

```mermaid
flowchart TD
    subgraph "QEMU Image Creation Process"
        A["Extract Firmware"]
        B["Create Raw QEMU Image"]
        C["Create Partition Table"]
        D["Format Filesystem"]
        E["Mount Image"]
        F["Extract Filesystem Tarball"]
        G["Create FIRMADYNE Directories"]
        H["Identify Init Scripts"]
        I["Patch Filesystem"]
        J["Add Architecture-Specific Binaries"]
        K["Unmount and Finalize Image"]
    
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
        G --> H
        H --> I
        I --> J
        J --> K
    end
```

Sources: [scripts/makeImage.sh]()

## QEMU Image Creation Script

The main script that handles QEMU image creation is `makeImage.sh`, which takes an image ID and architecture as input parameters. This script creates a QEMU disk image, formats it, and populates it with the extracted firmware filesystem.

### Usage

```
makeImage.sh <image ID> [<architecture>]
```

The `<image ID>` is a unique identifier for the firmware, and `<architecture>` specifies the CPU architecture (e.g., armel, mipseb, mipsel).

### Input and Output

```mermaid
flowchart LR
    subgraph "Inputs"
        tar["Firmware Filesystem Tarball
        (IID.tar.gz)"]
        arch["Target Architecture"]
    end

    subgraph "makeImage.sh Process"
        process["QEMU Image Creation Process"]
    end

    subgraph "Outputs"
        image["Raw QEMU Image
        (scratch/IID/image.raw)"]
        init["Boot Initialization Scripts
        (scratch/IID/init)"]
        service["Service Information
        (scratch/IID/service)"]
    end

    tar --> process
    arch --> process
    process --> image
    process --> init
    process --> service
```

Sources: [scripts/makeImage.sh:15-26]()

## Process Steps

The QEMU image creation process consists of several key steps:

### 1. Environment Setup

The script begins by setting up the environment, including:
- Sourcing the FirmAE configuration
- Checking for root privileges
- Creating working directories
- Copying the firmware filesystem tarball

Sources: [scripts/makeImage.sh:6-46]()

### 2. Raw Image Creation

The script creates a raw QEMU disk image and sets up a partition table:

```mermaid
flowchart TD
    A["Create 1GB Raw Image"] --> B["Create Partition Table"]
    B --> C["Add Partition"]
    C --> D["Format with ext2 Filesystem"]
    D --> E["Mount Image"]
```

Sources: [scripts/makeImage.sh:48-70]()

### 3. Filesystem Population

After creating and mounting the image, the script populates it with the extracted firmware filesystem:

1. The filesystem tarball is extracted into the mounted image
2. FIRMADYNE directories are created for system components
3. Utilities like `busybox` and `bash-static` are copied to assist with system setup

Sources: [scripts/makeImage.sh:72-82]()

### 4. Boot Process Identification

A critical part of the process is identifying how the firmware boots. This is done using the `inferFile.sh` script, which:

1. Identifies potential boot scripts from:
   - Kernel initialization parameters
   - `/init` files
   - Common boot scripts (`preinitMT`, `preinit`, `rcS`)
2. Creates a list of these files in `/firmadyne/init`
3. Sets up service identification for web servers and other critical services

```mermaid
flowchart TD
    A["Execute inferFile.sh"] --> B["Analyze Kernel Init"]
    B --> C["Find Boot Scripts"]
    C --> D["Create /firmadyne/init"]
    A --> E["Identify Web Services"]
    E --> F["Create Service Configuration"]

    subgraph "Service Detection"
        E
        F
    end

    subgraph "Boot Script Detection"
        B
        C
        D
    end
```

Sources: [scripts/inferFile.sh]()

### 5. Filesystem Patching

The `fixImage.sh` script is executed to patch the filesystem for proper emulation:

1. Sets up essential directories (`/proc`, `/dev`, `/etc`, etc.)
2. Creates necessary device nodes
3. Sets up basic configuration files
4. Adds default NVRAM entries to handle firmware-specific requirements

This process ensures the extracted firmware can run in a QEMU environment by providing expected system structures and configurations.

Sources: [scripts/fixImage.sh]()

### 6. FIRMADYNE Component Setup

To facilitate emulation, the script sets up several FIRMADYNE components:

1. Architecture-specific binaries are copied into the image
2. Helper scripts are installed:
   - `preInit.sh`: Pre-initialization script
   - `network.sh`: Network configuration script
   - `run_service.sh`: Service startup script
3. Debugging tools are set up
4. Network timers are adjusted for faster startup

Sources: [scripts/makeImage.sh:106-135]()

### 7. Finalization

The process concludes by:

1. Unmounting the QEMU image
2. Running integrity checks with `e2fsck`
3. Removing the temporary partition 

The resulting image is now ready for emulation in QEMU with the appropriate architecture-specific configuration.

Sources: [scripts/makeImage.sh:137-146]()

## QEMU Image Structure

The created QEMU image has a specific structure designed to facilitate firmware emulation:

```mermaid
flowchart TD
    subgraph "QEMU Raw Disk Image"
        A["Partition Table"]
        B["ext2 Filesystem"]
        
        subgraph "Filesystem Contents"
            C["/bin, /sbin, /usr, etc.
            (Original Firmware)"]
            D["/firmadyne Directory"]
            E["/etc Directory
            (Patched)"]
            F["/dev Directory
            (Device Nodes)"]
        end
        
        A --> B
        B --> C
        B --> D
        B --> E
        B --> F
    end
    
    subgraph "/firmadyne Directory"
        G["Architecture-specific Binaries"]
        H["Helper Scripts
        (preInit.sh, network.sh)"]
        I["Service Configuration"]
        J["NVRAM Emulation"]
    end
    
    D --> G
    D --> H
    D --> I
    D --> J
```

Sources: [scripts/makeImage.sh:76-79](), [scripts/makeImage.sh:106-128]()

## FIRMADYNE Customizations

The image creation process makes several key customizations to ensure the firmware operates correctly in an emulated environment:

### System and Device Setup

- Creates essential system directories like `/proc`, `/dev`, `/etc`, `/var`
- Sets up device nodes for hardware access
- Creates necessary files like `/etc/TZ`, `/etc/hosts`, and `/etc/passwd`

```mermaid
flowchart LR
    subgraph "Device Node Creation"
        A["Check Existing Devices"]
        B["Create Memory Devices
        (/dev/mem, /dev/null, etc.)"]
        C["Create TTY Devices
        (/dev/tty, /dev/console, etc.)"]
        D["Create MTD Devices
        (/dev/mtdblock*)"]
        E["Create Special Devices
        (/dev/gpio/in)"]
    end
    
    A -->|"< 5 devices"| B
    B --> C
    C --> D
    D --> E
```

Sources: [scripts/fixImage.sh:52-182]()

### Boot Process Configuration

- Identifies and sets up boot initialization scripts
- Configures system services like web servers
- Prevents system reboots by removing reboot capabilities
- Sets up pre-initialization script for emulation environment

Sources: [scripts/inferFile.sh:3-78](), [scripts/fixImage.sh:184-191]()

### NVRAM Emulation

- Adds default NVRAM entries for common firmware requirements
- Sets up configuration values needed by specific services or binaries
- Creates NVRAM override directory for custom values

Sources: [scripts/fixImage.sh:192-221]()

## Integration with Architecture-Specific Emulation

The QEMU image creation process integrates with architecture-specific emulation by:

1. Copying architecture-specific binaries into the image
2. Setting up correct system paths based on architecture
3. Configuring NVRAM emulation specific to the architecture
4. Adjusting network settings based on architecture needs

This ensures the created image can be properly emulated using the appropriate QEMU system emulator (e.g., `qemu-system-arm` for ARM architecture or `qemu-system-mips` for MIPS).

Sources: [scripts/makeImage.sh:107-112]()

## Conclusion

The QEMU image creation process is a critical component of the FirmAE framework that transforms extracted firmware into an emulatable format. By creating a properly structured disk image with essential system components and customizations, it enables accurate firmware emulation and subsequent vulnerability analysis.

After the QEMU image is created, the next step in the workflow is to configure networking for the emulated environment, which is covered in [Network Configuration System](#3.3).

---

# Page: Network Configuration System

# Network Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/makeNetwork.py](scripts/makeNetwork.py)
- [scripts/network.sh](scripts/network.sh)

</details>



The Network Configuration System in FirmAE is responsible for establishing network connectivity between the host system and emulated firmware. It automatically detects network interfaces from firmware, configures appropriate network settings, and enables communication with emulated devices. This system is a critical component for successfully emulating networked devices and accessing their web interfaces and network services.

For information about the actual firmware emulation process, see [Emulation Testing](#3.4).

## System Architecture

The Network Configuration System consists of two primary components:

1. **Host-side component** (`makeNetwork.py`): Configures host network interfaces, detects firmware network configuration, and sets up the network environment
2. **Guest-side component** (`network.sh`): Runs inside the emulated firmware to configure network settings based on detected parameters

```mermaid
flowchart TD
    subgraph "Host System"
        makeNetwork["makeNetwork.py"]
        qemuConfig["QEMU Configuration"]
        tapDevices["TAP Interfaces"]
        hostBridge["Network Bridge"]
    end
    
    subgraph "Guest System (Emulated Firmware)"
        networksh["network.sh"]
        guestInterfaces["Network Interfaces"]
        guestBridge["Bridge Configuration"]
    end
    
    makeNetwork -->|"Creates"| tapDevices
    makeNetwork -->|"Configures"| hostBridge
    makeNetwork -->|"Generates"| qemuConfig
    makeNetwork -->|"Injects"| networksh
    
    networksh -->|"Configures"| guestInterfaces
    networksh -->|"Sets up"| guestBridge
    
    tapDevices <-->|"Connected via QEMU"| guestInterfaces
    hostBridge <-->|"Network Communication"| guestBridge
```

Sources: [scripts/makeNetwork.py:11-27](), [scripts/network.sh:1-7]()

## Network Detection Process

The system uses a two-phase approach to detect and configure network interfaces:

1. **Initial Inference Phase**: Emulates firmware temporarily to detect network interfaces, IP addresses, and network bridge configurations
2. **Configuration Phase**: Based on detected network topology, configures appropriate network settings

```mermaid
sequenceDiagram
    participant runsh as "run.sh"
    participant makeNetwork as "makeNetwork.py"
    participant qemu as "QEMU Emulation"
    participant extractScript as "Network Extraction"
    participant configScript as "Network Configuration"
    
    runsh->>makeNetwork: Call with firmware ID
    makeNetwork->>qemu: Run temporary emulation
    qemu->>extractScript: Generate network logs
    makeNetwork->>extractScript: Parse network logs
    extractScript->>makeNetwork: Return network interfaces, IPs
    makeNetwork->>makeNetwork: Find bridge configurations
    makeNetwork->>makeNetwork: Detect MAC changes
    makeNetwork->>configScript: Generate network configuration
    makeNetwork->>qemu: Generate QEMU command script
    configScript->>qemu: Configure guest network
```

Sources: [scripts/makeNetwork.py:477-490](), [scripts/makeNetwork.py:542-553]()

## Network Configuration Types

The system identifies several network configuration types based on detected interfaces and addresses:

| Network Type | Description | Configuration Action |
|-------------|-------------|---------------------|
| `normal` | Standard network with properly configured interfaces | Uses detected IP and interfaces |
| `reload` | Network with invalid IP addresses | Sets default IP (192.168.0.1) |
| `bridge` | Only bridge interfaces detected | Maps bridge to eth interfaces |
| `bridgereload` | Bridge interfaces with invalid IPs | Maps bridge with default IP |
| `default` | No network interfaces detected | Sets up minimal configuration |
| `None` | Failed to detect network | No network configuration |

Sources: [scripts/makeNetwork.py:555-628](), [scripts/network.sh:9-58]()

## Network Detection Algorithm

The system analyzes QEMU emulation logs to extract network configuration information:

```mermaid
flowchart TD
    start["Start Network Detection"]
    emulate["Run Temporary Emulation"]
    parseLog["Parse QEMU Serial Log"]
    findInterfaces["Find Non-Loopback Interfaces"]
    findMacs["Detect MAC Address Changes"]
    findPorts["Identify Open Ports"]
    bridgeConfig["Detect Bridge Configurations"]
    vlanConfig["Detect VLAN Configurations"]
    networkList["Generate Network List"]
    filterConfig["Filter and Classify Network"]
    
    start --> emulate
    emulate --> parseLog
    parseLog --> findInterfaces
    parseLog --> findMacs
    parseLog --> findPorts
    findInterfaces --> bridgeConfig
    bridgeConfig --> vlanConfig
    findInterfaces --> networkList
    findMacs --> networkList
    vlanConfig --> networkList
    networkList --> filterConfig
    filterConfig --> checkType["Determine Network Type"]
```

Sources: [scripts/makeNetwork.py:114-164](), [scripts/makeNetwork.py:186-213](), [scripts/makeNetwork.py:421-460]()

## Host-Side Network Configuration

The system creates TAP interfaces on the host to connect with the emulated firmware:

1. For each detected network interface, a corresponding TAP device is created
2. IP addresses are assigned to these TAP devices
3. If necessary, VLAN interfaces are created
4. Routing is configured to enable communication with the firmware

```mermaid
flowchart TD
    startNet["startNetwork Function"]
    createTap["Create TAP Devices"]
    vlanSetup["Setup VLAN (if needed)"]
    ipConfig["Configure IP Addresses"]
    routing["Configure Host Routing"]
    
    subgraph "For Each Network Interface"
        createTap --> vlanCheck{"VLAN Needed?"}
        vlanCheck -->|"Yes"| vlanSetup
        vlanCheck -->|"No"| ipConfig
        vlanSetup --> ipConfig
        ipConfig --> routing
    end
    
    startNet --> createTap
```

Sources: [scripts/makeNetwork.py:315-359](), [scripts/makeNetwork.py:361-383]()

## Guest-Side Network Configuration

The `network.sh` script runs inside the emulated firmware and configures network settings based on the detected network type:

```mermaid
flowchart TD
    start["network.sh Start"]
    readType["Read Network Type"]
    typeCheck{"Network Type?"}
    
    typeCheck -->|"default"| default["Setup Default Bridge"]
    typeCheck -->|"normal"| normal["Configure Using Detected IP"]
    typeCheck -->|"reload"| reload["Reset to Default IP"]
    typeCheck -->|"bridge"| bridge["Bridge eth0 to Network Bridge"]
    typeCheck -->|"bridgereload"| bridgeReload["Bridge with Default IP"]
    typeCheck -->|"None"| none["Skip Configuration"]
    
    default --> finalConfig["Final Network Configuration"]
    normal --> finalConfig
    reload --> finalConfig
    bridge --> finalConfig
    bridgeReload --> finalConfig
    none --> finalConfig
    
    start --> readType
    readType --> typeCheck
```

Sources: [scripts/network.sh:4-58]()

## QEMU Network Interface Configuration

The system generates a QEMU command with appropriate network interface parameters:

1. Configures network devices based on the detected architecture (ARM or MIPS)
2. Maps host TAP interfaces to guest network interfaces
3. Sets up port forwarding for detected services
4. Handles both user-mode networking and TAP-based networking

```mermaid
flowchart LR
    qemuConfig["QEMU Configuration"]
    
    subgraph "Network Device Types"
        armDevice["ARM: virtio-net-device"]
        mipsDevice["MIPS: e1000"]
    end
    
    subgraph "Network Modes"
        tapMode["TAP Mode"]
        userMode["User Mode"]
    end
    
    qemuConfig --> networkMode{"Network Mode?"}
    
    networkMode -->|"User Mode"| userMode
    networkMode -->|"TAP Mode"| tapMode
    
    userMode --> portForward["Configure Port Forwarding"]
    tapMode --> tapInterface["Map to TAP Device"]
    
    arch{"Architecture?"}
    arch -->|"ARM"| armDevice
    arch -->|"MIPS"| mipsDevice
    
    armDevice --> deviceConfig["Network Device Configuration"]
    mipsDevice --> deviceConfig
```

Sources: [scripts/makeNetwork.py:228-282](), [scripts/makeNetwork.py:385-419]()

## Network Configuration Process Flow

The complete network configuration process involves several interrelated steps:

```mermaid
sequenceDiagram
    participant run as "run.sh"
    participant makeNet as "makeNetwork.py"
    participant qemuTemp as "Temporary QEMU Instance"
    participant qemuFinal as "Final QEMU Instance"
    participant netsh as "network.sh (in Guest)"
    
    run->>makeNet: Process firmware
    makeNet->>qemuTemp: Run temporary emulation
    qemuTemp-->>makeNet: Generate logs
    makeNet->>makeNet: Analyze network logs
    makeNet->>makeNet: Detect interfaces, IPs, bridges
    makeNet->>makeNet: Generate network configuration
    makeNet->>makeNet: Create QEMU script with network settings
    run->>qemuFinal: Start emulation with network
    qemuFinal->>netsh: Execute network.sh
    netsh->>netsh: Configure guest network
    makeNet-->>run: Report success/failure
```

Sources: [scripts/makeNetwork.py:637-691]()

## Network Identification Methods

The system uses several techniques to identify network configurations from QEMU logs:

| Network Element | Detection Method | Function |
|-----------------|-----------------|----------|
| IP Addresses | Parses `__inet_insert_ifa` log entries | `findNonLoInterfaces()` |
| MAC Addresses | Parses `ioctl_SIOCSIFHWADDR` log entries | `findMacChanges()` |
| Open Ports | Parses `inet_bind` log entries | `findPorts()` |
| Bridge Interfaces | Parses `br_dev_ioctl` and `br_add_if` log entries | `findIfacesForBridge()` |
| VLAN Interfaces | Parses `register_vlan_dev` log entries | `findVlanInfoForDev()` |

Sources: [scripts/makeNetwork.py:120-141](), [scripts/makeNetwork.py:143-163](), [scripts/makeNetwork.py:166-184](), [scripts/makeNetwork.py:187-202](), [scripts/makeNetwork.py:204-213]()

## Integration with Firmware Analysis Workflow

The Network Configuration System is a crucial part of the firmware analysis workflow in FirmAE:

```mermaid
flowchart TD
    subgraph "FirmAE Workflow"
        extract["Firmware Extraction"]
        image["QEMU Image Creation"]
        network["Network Configuration"]
        emulation["Firmware Emulation"]
        analysis["Vulnerability Analysis"]
    end
    
    extract --> image
    image --> network
    network --> emulation
    emulation --> analysis
    
    subgraph "Network Configuration System"
        netDetect["Network Detection"]
        hostConfig["Host Network Setup"]
        guestConfig["Guest Network Setup"]
        netTest["Network Testing"]
    end
    
    network --> netDetect
    netDetect --> hostConfig
    hostConfig --> guestConfig
    guestConfig --> netTest
    netTest --> emulation
```

Sources: [scripts/makeNetwork.py:684-690]()

## Network Configuration Files

The system creates several configuration files to store network information:

| File | Purpose |
|------|---------|
| `ip_num` | Number of detected IP addresses |
| `ip.X` | Each detected IP address (X is index) |
| `isDhcp` | Whether DHCP is used |
| `network_type` | Detected network type |
| `net_bridge` | Bridge interface name |
| `net_interface` | Network interface name |

Sources: [scripts/makeNetwork.py:656-683](), [scripts/network.sh:4-6](), [scripts/network.sh:15-16]()

## Limitations and Edge Cases

The Network Configuration System handles several edge cases:

1. **Multiple bridges**: Some firmware uses multiple bridge interfaces for different purposes
2. **Invalid IP addresses**: Some firmware initially configures interfaces with invalid IPs
3. **VLAN configurations**: Handles VLAN tagging for networks that require it
4. **DHCP interfaces**: Detects and handles interfaces configured via DHCP
5. **Self-bridging**: Detects and prevents firmware from adding bridge interfaces to themselves

Sources: [scripts/makeNetwork.py:565-626](), [scripts/network.sh:37-57]()

---

# Page: Emulation Testing

# Emulation Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run_service.sh](scripts/run_service.sh)
- [scripts/test_emulation.sh](scripts/test_emulation.sh)

</details>



## Purpose and Scope

This document describes the emulation testing component of FirmAE, which verifies that firmware is successfully emulated and properly functioning before proceeding to vulnerability analysis. This testing phase confirms network connectivity and service availability within the emulated environment. For information about network configuration that precedes testing, see [Network Configuration System](#3.3), and for details on vulnerability analysis that follows successful emulation, see [Vulnerability Analysis](#7).

## Emulation Testing Process

The emulation testing process in FirmAE follows a specific sequence to verify that a firmware image is properly emulated:

1. The testing process begins by running the emulated firmware
2. It checks whether the firmware uses DHCP or static IP addressing
3. It tests network connectivity through ping and web service checks
4. It records the test results for use by other components
5. It terminates the QEMU process after testing is complete

```mermaid
flowchart TD
    start["test_emulation.sh (IID, ARCH)"] --> workDir["Get work directory using get_scratch()"]
    workDir --> runEmulation["Execute ${WORK_DIR}/run.sh"]
    runEmulation --> waitBoot["Wait 10 seconds for boot"]
    waitBoot --> checkDhcp{"Check ${WORK_DIR}/isDhcp"}
    checkDhcp -->|"true"| useDhcp["Use 127.0.0.1 for testing"]
    checkDhcp -->|"false"| useStatic["Read IP addresses from ip.X files"]
    useDhcp --> networkTest["Run check_network test"]
    useStatic --> networkTest
    networkTest --> recordResults["Record test results to files"]
    recordResults --> killQemu["Kill QEMU process"]
    killQemu --> end["End"]
```

Sources: [scripts/test_emulation.sh:1-59]()

## Network Connectivity Testing

FirmAE performs network connectivity testing to verify that the emulated firmware is responsive and services are accessible. The testing approach differs based on the network configuration:

### IP Address Determination

- **DHCP Configuration**: When the firmware uses DHCP (indicated by `isDhcp` being set to true), FirmAE tests connectivity using the loopback address `127.0.0.1`
- **Static IP Configuration**: For firmware with static IP addressing, FirmAE reads the number of IP addresses from `ip_num` and then tests each IP address listed in the `ip.X` files

### Connectivity Tests

FirmAE performs two types of connectivity tests:

1. **Ping Test**: Verifies basic network connectivity using ICMP echo requests
2. **Web Service Test**: Checks if web services are running and accessible

These tests are executed by the `check_network` function, which is called with the list of IP addresses to test.

```mermaid
flowchart TD
    start["check_network function"] --> loopIPs["Loop through IPs to test"]
    loopIPs --> pingTest["Ping IP address"]
    pingTest --> webTest["Test web service access"]
    webTest --> returnResults["Return results (IP, ping_result, web_result, time_ping, time_web)"]
```

Sources: [scripts/test_emulation.sh:31-54]()

## Test Result Recording

Test results are recorded in several files within the working directory:

| File | Purpose |
|------|---------|
| `ping` | Contains "true" if ping test succeeded |
| `time_ping` | Records the time taken for successful ping |
| `ip` | Records the IP address that responded to ping |
| `web` | Contains "true" if web service test succeeded |
| `time_web` | Records the time taken for web service access |

These files are used by other components of FirmAE to determine whether the emulation was successful and if further analysis can proceed.

Sources: [scripts/test_emulation.sh:46-54]()

## Service Monitoring

FirmAE includes a mechanism to monitor and maintain services within the emulated environment. The `run_service.sh` script runs inside the emulated firmware and:

1. Reads the service binary path from `/firmadyne/service`
2. Waits for 120 seconds to allow the system to fully initialize
3. Starts the specified service
4. Continuously monitors the service and restarts it if it stops running

This monitoring ensures that network services remain available throughout the testing and analysis process.

```mermaid
flowchart TD
    start["run_service.sh"] --> readService["Read BINARY from /firmadyne/service"]
    readService --> checkEnv{"Check FIRMAE_ETC"}
    checkEnv -->|"true"| wait["Sleep 120 seconds"]
    wait --> startService["Start service ($BINARY)"]
    startService --> monitorLoop["Monitor loop"]
    monitorLoop --> sleep["Sleep 10 seconds"]
    sleep --> checkRunning{"Is service running?"}
    checkRunning -->|"Yes"| sleep
    checkRunning -->|"No"| restart["Restart service"]
    restart --> sleep
    checkEnv -->|"false"| exit["Exit"]
```

Sources: [scripts/run_service.sh:1-17]()

## Integration with FirmAE Workflow

Emulation testing is a critical step in the FirmAE firmware analysis workflow, positioned between network configuration and vulnerability analysis:

```mermaid
flowchart LR
    extraction["Firmware Extraction"] --> imageCreation["QEMU Image Creation"]
    imageCreation --> networkConfig["Network Configuration"]
    networkConfig --> emulationTest["Emulation Testing"]
    emulationTest -->|"Success"| vulnAnalysis["Vulnerability Analysis"]
    emulationTest -->|"Failure"| debugging["Debugging"]
    
    subgraph "Current Section"
    emulationTest
    end
```

The success or failure of emulation testing determines the next steps in the analysis process:

- **Success**: If both ping and web tests succeed, FirmAE proceeds to vulnerability analysis
- **Failure**: If tests fail, debugging may be required to identify and resolve issues with the emulation

Sources: [scripts/test_emulation.sh:1-59]()

---

# Page: Architecture-Specific Emulation

# Architecture-Specific Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run.armel.sh](scripts/run.armel.sh)
- [scripts/run.mipseb.sh](scripts/run.mipseb.sh)
- [scripts/run.mipsel.sh](scripts/run.mipsel.sh)

</details>



## Purpose and Scope

This document explains how FirmAE handles the emulation of different CPU architectures found in embedded devices. It covers the architecture-specific components, configuration parameters, and execution processes that enable FirmAE to support multiple hardware platforms. This page focuses on the core architecture detection and selection mechanisms, while detailed specifics for individual architectures can be found in [ARM Architecture Support](#4.1) and [MIPS Architecture Support](#4.2).

## Supported Architectures

FirmAE currently supports the following architectures:

| Architecture | Endianness     | QEMU System Command      | Script                |
|--------------|----------------|--------------------------|----------------------|
| ARM          | Little-endian  | qemu-system-arm          | run.armel.sh         |
| MIPS         | Big-endian     | qemu-system-mips         | run.mipseb.sh        |
| MIPS         | Little-endian  | qemu-system-mipsel       | run.mipsel.sh        |

Sources: [scripts/run.armel.sh](), [scripts/run.mipseb.sh](), [scripts/run.mipsel.sh]()

## Architecture Detection and Selection Flow

FirmAE incorporates an automated architecture detection process to determine the appropriate emulation strategy for a given firmware image.

```mermaid
flowchart TD
    start["Firmware Image"] --> extract["Extract Firmware (extractor.py)"]
    extract --> detect["Detect Architecture (getArch.py)"]
    
    detect --> arch_decision{"Architecture Type?"}
    
    arch_decision -->|"ARM (Little-Endian)"| armel["run.armel.sh"]
    arch_decision -->|"MIPS (Big-Endian)"| mipseb["run.mipseb.sh"]
    arch_decision -->|"MIPS (Little-Endian)"| mipsel["run.mipsel.sh"]
    
    armel --> qemu_arm["qemu-system-arm"]
    mipseb --> qemu_mips["qemu-system-mips"]
    mipsel --> qemu_mipsel["qemu-system-mipsel"]
    
    qemu_arm --> emulation["Firmware Emulation"]
    qemu_mips --> emulation
    qemu_mipsel --> emulation
```

Sources: [scripts/run.armel.sh](), [scripts/run.mipseb.sh](), [scripts/run.mipsel.sh]()

## Architecture-Specific Components

### QEMU Machine Configuration

Each architecture requires specific QEMU machine configurations and parameters. FirmAE retrieves these settings through helper functions defined in the `firmae.config` file.

```mermaid
classDiagram
    class QEMUConfig {
        get_kernel(arch, kimg)
        get_qemu_machine(arch)
        get_qemu_disk(arch)
    }
    
    class ArchConfig {
        ARCH: string
        QEMU_MACHINE: string
        QEMU_ROOTFS: string
        KERNEL_PATH: string
    }
    
    class ARMELConfig {
        ARCH: "armel"
        QEMU_MACHINE: from get_qemu_machine()
        QEMU_ROOTFS: from get_qemu_disk()
        KERNEL_PATH: from get_kernel()
    }
    
    class MIPSEBConfig {
        ARCH: "mipseb"
        QEMU_MACHINE: from get_qemu_machine()
        QEMU_ROOTFS: from get_qemu_disk()
        KERNEL_PATH: from get_kernel()
    }
    
    class MIPSELConfig {
        ARCH: "mipsel"
        QEMU_MACHINE: from get_qemu_machine()
        QEMU_ROOTFS: from get_qemu_disk()
        KERNEL_PATH: from get_kernel()
    }
    
    QEMUConfig <|-- ArchConfig
    ArchConfig <|-- ARMELConfig
    ArchConfig <|-- MIPSEBConfig
    ArchConfig <|-- MIPSELConfig
```

Sources: [scripts/run.armel.sh:23-26](), [scripts/run.mipseb.sh:23-26](), [scripts/run.mipsel.sh:23-26]()

### Architecture-Specific Execution Scripts

FirmAE uses dedicated scripts for each supported architecture. These scripts initialize the environment and launch QEMU with the appropriate configuration.

#### Common Structure

All architecture-specific scripts follow a similar structure:

1. Source configuration from `firmae.config`
2. Accept an image ID and QEMU initialization parameters
3. Set up working directory and image paths
4. Retrieve architecture-specific kernel and QEMU parameters
5. Configure networking options
6. Launch QEMU with appropriate parameters

Sources: [scripts/run.armel.sh:6-20](), [scripts/run.mipseb.sh:6-20](), [scripts/run.mipsel.sh:6-20]()

## Architecture-Specific QEMU Configuration

Different architectures require distinct QEMU configurations, particularly for storage and network devices.

### Storage Device Configuration

```mermaid
graph TD
    subgraph "ARM Storage Configuration"
        arm_fs["Image File"] -->|"format=raw,id=rootfs"| arm_drive["Drive Configuration"]
        arm_drive -->|"if=none"| arm_dev["virtio-blk-device"]
    end
    
    subgraph "MIPS Storage Configuration"
        mips_fs["Image File"] -->|"format=raw,file={IMAGE}"| mips_drive["Drive Configuration"]
        mips_drive -->|"if=ide"| mips_dev["IDE Device"]
    end
```

Sources: [scripts/run.armel.sh:34](), [scripts/run.mipseb.sh:34](), [scripts/run.mipsel.sh:34]()

### Network Device Configuration

```mermaid
graph TD
    subgraph "ARM Network Configuration"
        arm_net["QEMU_NETWORK"] -->|"FIRMAE_NET=true"| arm_net_user["virtio-net-device with user networking"]
        arm_net -->|"FIRMAE_NET=false"| arm_net_socket["virtio-net-device with socket networking"]
    end
    
    subgraph "MIPS Network Configuration"
        mips_net["QEMU_NETWORK"] -->|"FIRMAE_NET=true"| mips_net_user["e1000 with user networking"]
        mips_net -->|"FIRMAE_NET=false"| mips_net_socket["e1000 with socket networking"]
    end
```

Sources: [scripts/run.armel.sh:28-32](), [scripts/run.mipseb.sh:28-32](), [scripts/run.mipsel.sh:28-32]()

## Architecture-Specific Command Line Parameters

Each architecture requires specific command line parameters for proper emulation. Below is a comparison of the key QEMU command structures for each supported architecture:

### ARM (Little-Endian)

```
qemu-system-arm -m 256 -M ${QEMU_MACHINE} -kernel ${KERNEL} 
-drive if=none,file=${IMAGE},format=raw,id=rootfs 
-device virtio-blk-device,drive=rootfs 
-append "firmadyne.syscall=1 root=${QEMU_ROOTFS} console=ttyS0 ... ${QEMU_INIT} ..."
```

Sources: [scripts/run.armel.sh:34]()

### MIPS (Big-Endian)

```
qemu-system-mips -m 256 -M ${QEMU_MACHINE} -kernel ${KERNEL} 
-drive if=ide,format=raw,file=${IMAGE} 
-append "firmadyne.syscall=1 root=${QEMU_ROOTFS} console=ttyS0 ... ${QEMU_INIT} ..."
```

Sources: [scripts/run.mipseb.sh:34]()

### MIPS (Little-Endian)

```
qemu-system-mipsel -m 256 -M ${QEMU_MACHINE} -kernel ${KERNEL} 
-drive if=ide,format=raw,file=${IMAGE} 
-append "firmadyne.syscall=1 root=${QEMU_ROOTFS} console=ttyS0 ... ${QEMU_INIT} ..."
```

Sources: [scripts/run.mipsel.sh:34]()

## End-to-End Architecture-Specific Emulation Process

The following diagram illustrates the complete flow of architecture-specific emulation in FirmAE, from firmware extraction to successful emulation:

```mermaid
flowchart TD
    start["Start Emulation Process"] --> extract["Extract Firmware Components"]
    extract --> arch_detect["Architecture Detection"]
    
    arch_detect --> get_arch["get_architecture()"]
    get_arch --> select_comp["Select Architecture Components"]
    
    select_comp --> get_kernel["get_kernel(arch, kimg)"]
    select_comp --> get_machine["get_qemu_machine(arch)"]
    select_comp --> get_rootfs["get_qemu_disk(arch)"]
    
    get_kernel --> kernel["Architecture-Specific Kernel"]
    get_machine --> machine["Architecture-Specific QEMU Machine"]
    get_rootfs --> rootfs["Architecture-Specific Root FS Path"]
    
    kernel --> run_script["Run Architecture-Specific Script"]
    machine --> run_script
    rootfs --> run_script
    
    run_script -->|"ARM"| run_armel["run.armel.sh"]
    run_script -->|"MIPS-BE"| run_mipseb["run.mipseb.sh"]
    run_script -->|"MIPS-LE"| run_mipsel["run.mipsel.sh"]
    
    run_armel --> qemu_arm["qemu-system-arm"]
    run_mipseb --> qemu_mips["qemu-system-mips"]
    run_mipsel --> qemu_mipsel["qemu-system-mipsel"]
    
    qemu_arm --> emulation["Firmware Emulation"]
    qemu_mips --> emulation
    qemu_mipsel --> emulation
    
    emulation --> test["Test Emulation Success"]
    test -->|"Success"| analysis["Proceed to Analysis"]
    test -->|"Failure"| debug["Debug Emulation Issues"]
```

Sources: [scripts/run.armel.sh](), [scripts/run.mipseb.sh](), [scripts/run.mipsel.sh]()

## Common Configuration Parameters

All architecture-specific scripts share common kernel command line parameters:

| Parameter | Purpose |
|-----------|---------|
| firmadyne.syscall=1 | Enable syscall instrumentation |
| root=${QEMU_ROOTFS} | Specify root filesystem location |
| console=ttyS0 | Set serial console |
| nandsim.parts=64,64,64,64,64,64,64,64,64,64 | Configure NAND flash simulation parameters |
| rw | Mount root filesystem read-write |
| debug ignore_loglevel print-fatal-signals=1 | Enable debug output |
| FIRMAE_NET=${FIRMAE_NET} | Pass networking configuration |
| FIRMAE_NVRAM=${FIRMAE_NVRAM} | Pass NVRAM configuration |
| FIRMAE_KERNEL=${FIRMAE_KERNEL} | Pass kernel configuration |
| FIRMAE_ETC=${FIRMAE_ETC} | Pass etc directory configuration |
| user_debug=31 | Enable user-space debugging |

Sources: [scripts/run.armel.sh:34](), [scripts/run.mipseb.sh:34](), [scripts/run.mipsel.sh:34]()

## Conclusion

FirmAE's architecture-specific emulation system is designed to handle various CPU architectures commonly found in embedded devices. By using dedicated scripts and configuration parameters for each supported architecture (ARM, MIPS big-endian, and MIPS little-endian), FirmAE ensures proper emulation of firmware images regardless of their original hardware platform. The modular approach allows for easy extension to support additional architectures in the future.

---

# Page: ARM Architecture Support

# ARM Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run.armel.sh](scripts/run.armel.sh)

</details>



## Purpose and Scope

This document details how FirmAE emulates ARM architecture-based firmware images. It covers the ARM-specific emulation setup, configuration parameters, networking options, and execution processes. For information about MIPS architecture emulation, see [MIPS Architecture Support](#4.2).

## ARM Emulation Overview

FirmAE uses QEMU to emulate ARM-based embedded systems, enabling the execution and analysis of firmware images extracted from ARM-based devices. The ARM architecture emulation is handled specifically by the `run.armel.sh` script, which configures and launches QEMU with appropriate parameters.

```mermaid
flowchart TD
    subgraph "ARM Emulation Process"
        config["firmae.config"]
        run_armel["run.armel.sh"]
        qemu["QEMU ARM Emulation"]
        fs["Firmware Image"]
        kernel["ARM Kernel"]
        
        config -->|"provides settings"| run_armel
        run_armel -->|"configures and launches"| qemu
        fs -->|"loaded as root filesystem"| qemu
        kernel -->|"used as boot kernel"| qemu
    end

    subgraph "External Components"
        test_emulation["test_emulation.sh"]
        makeNetwork["makeNetwork.py"]
        
        test_emulation -->|"calls"| run_armel
        makeNetwork -->|"sets up networking for"| run_armel
    end
```

Sources: [scripts/run.armel.sh:1-35]()

## ARM Emulation Setup

The ARM emulation process requires several key components:

1. **ARM Kernel** - A Linux kernel compiled for ARM architecture
2. **QEMU Machine Type** - Set to an appropriate ARM machine model
3. **Filesystem Image** - The extracted firmware filesystem
4. **Configuration Parameters** - Settings from `firmae.config`

The script accepts two parameters:
- Image ID (required) - Identifies the firmware image to be emulated
- QEMU initialization parameter (optional) - Additional options passed to the kernel

```mermaid
classDiagram
    class run_armel {
        +execute_emulation(image_id, qemu_init)
    }
    
    class Components {
        +WORK_DIR
        +IMAGE
        +KERNEL
        +QEMU_MACHINE
        +QEMU_ROOTFS
        +QEMU_NETWORK
    }
    
    class QEMU_Execution {
        +memory: 256MB
        +machine_type: from config
        +kernel: ARM kernel
        +drive: firmware image
        +network: configured interfaces
        +serial: log outputs
        +monitor: control interface
    }
    
    run_armel --> Components : configures
    Components --> QEMU_Execution : used for
```

Sources: [scripts/run.armel.sh:15-27]()

### Key ARM Configuration Parameters

| Parameter | Description | Source |
|-----------|-------------|--------|
| `WORK_DIR` | Scratch directory for the firmware image | `get_scratch ${IID}` |
| `IMAGE` | Path to the extracted filesystem | `get_fs ${IID}` |
| `KERNEL` | Path to the ARM kernel | `get_kernel "armel" false` |
| `QEMU_MACHINE` | QEMU machine type for ARM | `get_qemu_machine "armel"` |
| `QEMU_ROOTFS` | Root filesystem parameter | `get_qemu_disk "armel"` |

Sources: [scripts/run.armel.sh:22-26]()

## QEMU Configuration for ARM

FirmAE configures QEMU with specific parameters to effectively emulate ARM-based firmware:

### QEMU Command Structure

The QEMU command for ARM emulation includes:

1. **Basic Setup**:
   - `qemu-system-arm`: ARM architecture emulator
   - Memory allocation: 256MB
   - Machine type: Specified in configuration

2. **Boot Configuration**:
   - Kernel: ARM Linux kernel
   - Drive: Firmware filesystem image
   - Append: Kernel command line parameters

3. **I/O Configuration**:
   - Serial: Log output and communication
   - Monitor: Control interface
   - Display: Disabled for headless operation

4. **Special Parameters**:
   - `firmadyne.syscall=1`: Enable system call interception
   - Debug flags: For troubleshooting and analysis
   - Configuration flags: Pass FirmAE settings to the emulated system

Sources: [scripts/run.armel.sh:34]()

## Network Configuration

The network configuration for ARM emulation depends on the `FIRMAE_NET` setting:

### Network Modes

```mermaid
flowchart TD
    start["Network Configuration"] --> decision{"FIRMAE_NET enabled?"}
    decision -->|"Yes"| user_mode["User-mode networking:
    - Single virtio-net device
    - User netdev interface"]
    decision -->|"No"| socket_mode["Socket-based networking:
    - Multiple virtio-net devices (4)
    - Socket netdev interfaces
    - Listening on ports 2000-2003"]
```

When `FIRMAE_NET` is enabled, FirmAE configures QEMU with a single network interface using QEMU's user-mode networking. When disabled, it sets up four network interfaces using socket-based interfaces, which allow for more complex networking scenarios and external connections.

| Network Mode | Configuration | Used For |
|--------------|--------------|----------|
| User-mode (`FIRMAE_NET=true`) | Single virtio-net device | Simple networking, internet access |
| Socket-based (`FIRMAE_NET=false`) | Four virtio-net devices on ports 2000-2003 | Complex networking, custom topologies |

Sources: [scripts/run.armel.sh:28-32]()

## ARM Emulation Execution

The ARM emulation process executes QEMU with the following I/O configurations:

1. **Serial Interfaces**:
   - Primary serial output to file: `${WORK_DIR}/qemu.initial.serial.log`
   - Secondary serial on Unix socket: `/tmp/qemu.${IID}.S1`

2. **Monitor Interface**:
   - QEMU monitor on Unix socket: `/tmp/qemu.${IID}`

3. **Display**:
   - Disabled with `-display none` for headless operation

These interfaces allow FirmAE to control the emulation, capture output, and interact with the emulated firmware.

```mermaid
flowchart LR
    qemu["QEMU ARM Emulation"] --> serial1["Serial 1:
    Log File"]
    qemu --> serial2["Serial 2:
    Unix Socket"]
    qemu --> monitor["Monitor:
    Unix Socket"]
    
    subgraph "External Tools"
        debug["debug.py"]
        test["test_emulation.sh"]
    end
    
    serial2 -.->|"connects to"| debug
    monitor -.->|"connects to"| debug
    serial1 -.->|"analyzed by"| test
```

Sources: [scripts/run.armel.sh:34]()

## Kernel Command Line Parameters

FirmAE passes several important parameters to the ARM kernel during boot:

| Parameter | Purpose |
|-----------|---------|
| `firmadyne.syscall=1` | Enable syscall interception for analysis |
| `root=${QEMU_ROOTFS}` | Specify root filesystem location |
| `console=ttyS0` | Direct console output to first serial port |
| `nandsim.parts=64,64,64,64,64,64,64,64,64,64` | Configure NAND simulator partitions |
| `rw` | Mount root filesystem as read-write |
| `debug ignore_loglevel print-fatal-signals=1` | Enable comprehensive kernel logging |
| `user_debug=31` | Enable maximum userspace debugging |
| `FIRMAE_*` environment variables | Pass configuration to userspace scripts |

These parameters configure the kernel for debugging and analysis, ensuring proper operation of the emulated firmware.

Sources: [scripts/run.armel.sh:34]()

## Integration with FirmAE Workflow

The ARM emulation component integrates with the broader FirmAE workflow in the following ways:

```mermaid
flowchart TD
    extract["extractor.py"] -->|"extracts firmware"| architecture["Architecture Detection"]
    architecture -->|"identifies ARM"| makeImage["makeImage.sh"]
    makeImage -->|"creates filesystem image"| makeNetwork["makeNetwork.py"]
    makeNetwork -->|"configures networking"| test_emulation["test_emulation.sh"]
    test_emulation -->|"executes"| run_armel["run.armel.sh"]
    run_armel -->|"launches"| qemu["QEMU ARM Emulation"]
    qemu -->|"emulates"| firmware["ARM Firmware"]
    qemu -->|"connects to"| analysis["Vulnerability Analysis"]
```

The `run.armel.sh` script is typically called by `test_emulation.sh` when an ARM firmware image needs to be emulated. The emulation results are then used for connectivity testing and vulnerability analysis.

Sources: [scripts/run.armel.sh:1-35]()

---

# Page: MIPS Architecture Support

# MIPS Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run.mipseb.sh](scripts/run.mipseb.sh)
- [scripts/run.mipsel.sh](scripts/run.mipsel.sh)

</details>



This document details how FirmAE provides emulation support for MIPS architecture-based firmware. It focuses specifically on the implementation details for both MIPS big-endian (MIPSEB) and MIPS little-endian (MIPSEL) architectures. For information about ARM architecture support, see [ARM Architecture Support](#4.1).

## 1. Overview of MIPS Support in FirmAE

FirmAE provides comprehensive support for MIPS-based firmware emulation, which is essential as MIPS remains one of the most common architectures in IoT and embedded devices. The framework handles both endianness variants:

- **MIPS big-endian (MIPSEB)**: Common in older network devices and certain router models
- **MIPS little-endian (MIPSEL)**: Widely used in modern embedded systems and consumer IoT devices

The emulation process leverages QEMU (Quick Emulator) with specialized kernel images and system configurations tailored to each MIPS variant.

```mermaid
graph TD
    subgraph "MIPS Architecture Support"
        fextract["Firmware Extraction"]
        archdet["Architecture Detection"]
        
        subgraph "MIPS Big-Endian"
            mipseb["run.mipseb.sh"]
            qemube["qemu-system-mips"]
            kernelbe["MIPSEB Kernel"]
        end
        
        subgraph "MIPS Little-Endian"
            mipsel["run.mipsel.sh"]
            qemule["qemu-system-mipsel"]
            kernelle["MIPSEL Kernel"]
        end
        
        emulate["Firmware Emulation"]
        analyze["Vulnerability Analysis"]
    end
    
    fextract --> archdet
    archdet --> mipseb
    archdet --> mipsel
    
    mipseb --> qemube
    kernelbe --> qemube
    
    mipsel --> qemule
    kernelle --> qemule
    
    qemube --> emulate
    qemule --> emulate
    
    emulate --> analyze
```

Sources: [scripts/run.mipseb.sh](), [scripts/run.mipsel.sh]()

## 2. MIPS Execution Scripts

FirmAE uses dedicated scripts for each MIPS variant:

### 2.1 MIPS Big-Endian Script

The `run.mipseb.sh` script handles the emulation of big-endian MIPS firmware. It:

1. Loads the configuration from `firmae.config`
2. Takes an image ID as input parameter
3. Resolves paths to necessary files (filesystem image, kernel, etc.)
4. Configures QEMU with appropriate parameters
5. Launches the emulation with a MIPS big-endian kernel

Key components referenced in the script:

```mermaid
flowchart LR
    id1["run.mipseb.sh"] --> id2["firmae.config\n(Environment Config)"]
    id1 --> id3["qemu-system-mips\n(MIPS BE Emulator)"]
    id1 --> id4["MIPS BE Kernel"]
    id1 --> id5["Firmware Image"]
    id1 --> id6["Network Configuration"]
```

Sources: [scripts/run.mipseb.sh:1-34]()

### 2.2 MIPS Little-Endian Script

Similarly, the `run.mipsel.sh` script handles the emulation of little-endian MIPS firmware with the same workflow but different architecture-specific resources:

```mermaid
flowchart LR
    id1["run.mipsel.sh"] --> id2["firmae.config\n(Environment Config)"]
    id1 --> id3["qemu-system-mipsel\n(MIPS LE Emulator)"]
    id1 --> id4["MIPS LE Kernel"]
    id1 --> id5["Firmware Image"]
    id1 --> id6["Network Configuration"]
```

Sources: [scripts/run.mipsel.sh:1-34]()

## 3. QEMU Configuration for MIPS

Both MIPS variants use QEMU emulation but with different configuration parameters. Below is a comparison of the key settings:

| Parameter | MIPS Big-Endian | MIPS Little-Endian |
|-----------|-----------------|-------------------|
| QEMU System | qemu-system-mips | qemu-system-mipsel |
| Memory | 256 MB | 256 MB |
| Machine Type | From config (`get_qemu_machine "mipseb"`) | From config (`get_qemu_machine "mipsel"`) |
| Kernel | MIPSEB specific kernel | MIPSEL specific kernel |
| Root FS | From config (`get_qemu_disk "mipseb"`) | From config (`get_qemu_disk "mipsel"`) |

Sources: [scripts/run.mipseb.sh:24-26](), [scripts/run.mipsel.sh:24-26]()

## 4. Network Configuration

FirmAE provides two networking modes for MIPS emulation, controlled by the `FIRMAE_NET` environment variable:

1. **User-mode networking** (`FIRMAE_NET=true`): Uses QEMU's user networking with multiple e1000 virtual network adapters
2. **Socket-based networking** (`FIRMAE_NET=false`): Creates a socket-based networking setup with ports open for external connectivity

### 4.1 Network Configuration Comparison

```mermaid
flowchart TB
    subgraph "FIRMAE_NET Configuration"
        decision{"FIRMAE_NET\nValue?"}
        
        decision -->|"true"| usermode["User-mode Networking\n- Multiple virtual adapters\n- Simplified connectivity\n- NAT-based networking"]
        
        decision -->|"false"| socket["Socket-based Networking\n- Listening sockets on ports 2000-2003\n- External connectivity\n- Used for network testing"]
    end
```

### 4.2 Network Implementation Details

For both MIPS variants, the networking setup is similar but with subtle differences in the implementation:

```
# MIPS Big-Endian (User-mode)
-device e1000,netdev=net1 -netdev user,id=net1 -device e1000,netdev=net2 -netdev user,id=net2 
-device e1000,netdev=net3 -netdev user,id=net3 -device e1000,netdev=net4 -netdev user,id=net4

# MIPS Little-Endian (User-mode)
-device e1000,netdev=net0 -netdev user,id=net0 -device e1000,netdev=net1 -netdev user,id=net1 
-device e1000,netdev=net2 -netdev user,id=net2 -device e1000,netdev=net3 -netdev user,id=net3
```

Sources: [scripts/run.mipseb.sh:28-32](), [scripts/run.mipsel.sh:28-32]()

## 5. QEMU Launch Parameters

Both MIPS variants use similar QEMU command line arguments but with architecture-specific binaries and configurations. The key parameters include:

| Parameter | Purpose |
|-----------|---------|
| `-m 256` | Allocates 256MB of RAM to the emulated system |
| `-M ${QEMU_MACHINE}` | Specifies the emulated machine type from configuration |
| `-kernel ${KERNEL}` | Points to the appropriate MIPS kernel |
| `-drive if=ide,format=raw,file=${IMAGE}` | Mounts the filesystem image |
| `-append "..."` | Passes kernel boot parameters including syscall interception |
| `-serial file:${WORK_DIR}/qemu.initial.serial.log` | Captures initial serial output |
| `-serial unix:/tmp/qemu.${IID}.S1,server,nowait` | Creates a UNIX socket for serial communication |
| `-monitor unix:/tmp/qemu.${IID},server,nowait` | Creates a UNIX socket for QEMU monitor |
| `-display none` | Runs QEMU without a graphical display |

Sources: [scripts/run.mipseb.sh:34](), [scripts/run.mipsel.sh:34]()

## 6. Special MIPS Boot Parameters

The kernel command line contains several important parameters that control the emulation behavior:

```mermaid
graph TD
    subgraph "MIPS Boot Parameters"
        id1["firmadyne.syscall=1"] --> id2["Enables syscall interception"]
        id3["root=${QEMU_ROOTFS}"] --> id4["Sets root filesystem location"]
        id5["console=ttyS0"] --> id6["Directs console output to serial"]
        id7["nandsim.parts=64,64,64,64,64,64,64,64,64,64"] --> id8["Configures NAND flash simulation"]
        id9["${QEMU_INIT}"] --> id10["Custom initialization parameters"]
        id11["FIRMAE_*"] --> id12["Environment variables passed to emulated system"]
    end
```

Sources: [scripts/run.mipseb.sh:34](), [scripts/run.mipsel.sh:34]()

## 7. Endianness in MIPS Architecture

Understanding endianness is crucial when working with MIPS architecture in FirmAE:

```mermaid
flowchart LR
    subgraph "MIPS Endianness"
        subgraph "Big-Endian (MIPSEB)"
            id1["Most significant byte at lowest address"]
            id3["0x12345678 stored as: 12 34 56 78"]
        end
        
        subgraph "Little-Endian (MIPSEL)"
            id2["Least significant byte at lowest address"]
            id4["0x12345678 stored as: 78 56 34 12"]
        end
    end
```

This endianness difference requires:
1. Different QEMU system emulators
2. Different kernel images
3. Different byte order handling in debug scenarios

## 8. Integration with the FIRMAE Workflow

The MIPS architecture support integrates into the larger FirmAE workflow as follows:

```mermaid
flowchart TD
    subgraph "FirmAE Workflow"
        extract["Firmware Extraction"] --> detect["Architecture Detection"]
        detect --> arch{"Architecture Type?"}
        
        arch -->|"MIPSEB"| mipseb["run.mipseb.sh"]
        arch -->|"MIPSEL"| mipsel["run.mipsel.sh"]
        arch -->|"ARM"| arm["run.armel.sh"]
        
        mipseb --> qemu["QEMU Emulation"]
        mipsel --> qemu
        arm --> qemu
        
        qemu --> network["Network Configuration"]
        network --> test["Emulation Testing"]
        test --> analyze["Vulnerability Analysis"]
    end
```

Sources: [scripts/run.mipseb.sh](), [scripts/run.mipsel.sh]()

## Summary

FirmAE provides robust support for emulating MIPS-based firmware through dedicated scripts for both big-endian and little-endian variants. The system uses QEMU with architecture-specific kernels and configurations to create an environment where firmware can be executed as if it were running on the actual hardware. This emulation approach enables security researchers to analyze MIPS-based IoT devices and embedded systems for vulnerabilities without requiring access to the physical devices.

---

# Page: Docker Integration

# Docker Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/Dockerfile](core/Dockerfile)
- [docker-helper.py](docker-helper.py)

</details>



This page documents the Docker integration within FirmAE, explaining how containerization is used to provide isolated, reproducible environments for firmware emulation and analysis. The Docker integration enables parallel processing of multiple firmware images and standardizes the execution environment across different host systems.

## Purpose and Scope

The Docker integration in FirmAE serves to:
- Isolate the emulation environment from the host system
- Enable parallel processing of multiple firmware images
- Ensure reproducibility of analysis results
- Standardize dependencies and tool versions
- Simplify deployment across different systems

For information about installing Docker for FirmAE, see [Docker Environment Setup](#2.1).

## Docker Environment Architecture

FirmAE uses Docker to create isolated environments for firmware emulation. The system architecture consists of a host system that runs multiple Docker containers, each responsible for emulating and analyzing individual firmware images.

```mermaid
flowchart TD
    subgraph "Host System"
        dh["docker_helper.py"]
        host_fs["Host Filesystem"]
        db[("PostgreSQL Database")]
    end

    subgraph "Docker Container 1"
        run1["run.sh"]
        emulation1["Emulation Process"]
    end

    subgraph "Docker Container 2"
        run2["run.sh"]
        emulation2["Emulation Process"]
    end

    subgraph "Docker Container N"
        runN["run.sh"]
        emulationN["Emulation Process"]
    end

    dh -->|"creates/manages"| run1
    dh -->|"creates/manages"| run2
    dh -->|"creates/manages"| runN

    host_fs -->|"mounted at /work/firmwares/"| run1
    host_fs -->|"mounted at /work/firmwares/"| run2
    host_fs -->|"mounted at /work/firmwares/"| runN
    
    host_fs -->|"mounted at /work/FirmAE/"| run1
    host_fs -->|"mounted at /work/FirmAE/"| run2
    host_fs -->|"mounted at /work/FirmAE/"| runN

    db <-->|"stores results"| run1
    db <-->|"stores results"| run2
    db <-->|"stores results"| runN
```

Sources: [docker-helper.py:46-70](). [core/Dockerfile:47-53]()

## Docker Container Base Image

The FirmAE Docker container is built using a custom Dockerfile that sets up all necessary dependencies for firmware emulation and analysis. The container is based on Ubuntu 18.04 and includes:

1. Basic system utilities
2. Network tools and utilities
3. Python with required packages
4. Binwalk and its dependencies
5. QEMU emulators for different architectures (ARM, MIPS, x86)
6. Analysis tools including Selenium and Chrome

The Dockerfile also creates required directories and sets appropriate environment variables:

```mermaid
flowchart TD
    ubuntu["Ubuntu 18.04 Base Image"]
    
    subgraph "System Tools"
        basic["Basic Utilities<br>(wget, tar, bc, etc.)"]
        network["Network Tools<br>(socat, net-tools, iptables)"]
    end
    
    subgraph "Analysis Environment"
        python["Python/Python3"]
        binwalk["Binwalk 2.3.4"]
        qemu["QEMU Emulators<br>(ARM, MIPS, x86)"]
        chrome["Google Chrome"]
        selenium["Selenium"]
    end
    
    subgraph "Configuration"
        env["Environment Variables<br>USER=root<br>FIRMAE_DOCKER=true"]
        dirs["Directories<br>/work/FirmAE<br>/work/firmwares"]
    end
    
    ubuntu --> basic
    ubuntu --> network
    ubuntu --> python
    python --> binwalk
    ubuntu --> qemu
    python --> selenium
    selenium --> chrome
    ubuntu --> dirs
    ubuntu --> env
```

Sources: [core/Dockerfile:1-54]()

## Docker Helper Module

The `docker_helper.py` script is the core component that manages Docker containers in FirmAE. It provides an interface for creating, running, and monitoring firmware analysis containers.

### Docker Helper Class Structure

```mermaid
classDiagram
    class docker_helper {
        +firmae_root: string
        +count: int
        +last_core: string
        +remove_image: bool
        +__init__(firmae_root, remove_image)
        +__sync_status()
        +get_container_list(with_pause)
        +stop_core(container_name)
        +run_core(idx, mode, brand, firmware_path)
        +run_command(core, cmd)
        +run_script(core, script)
        +check_result(firmware, docker_name, brand, iid, is_emulation)
        +get_docker_tap_ip(docker_name)
    }
```

Sources: [docker-helper.py:18-203]()

### Key Functions

The Docker helper provides several key functions:

1. **Container Management**:
   - Creating new containers with `run_core()`
   - Stopping containers with `stop_core()`
   - Listing running containers with `get_container_list()`

2. **Command Execution**:
   - Running commands in containers with `run_command()`
   - Running scripts in containers with `run_script()`

3. **Monitoring**:
   - Checking emulation and analysis results with `check_result()`
   - Getting container network information with `get_docker_tap_ip()`

Sources: [docker-helper.py:41-203]()

## Container Creation and Workflow

When a firmware needs to be analyzed, FirmAE creates a Docker container and mounts the necessary directories:

```mermaid
sequenceDiagram
    participant User
    participant docker_helper as "docker_helper.py"
    participant Docker as "Docker Engine"
    participant Container as "FirmAE Container"
    participant QEMU as "QEMU Emulation"
    
    User->>docker_helper: run.sh -a [brand] [firmware]
    docker_helper->>Docker: Create container
    Docker->>Container: Start container
    docker_helper->>Container: Execute run.sh
    Container->>Container: Extract firmware
    Container->>Container: Create QEMU image
    Container->>Container: Configure network
    Container->>QEMU: Start emulation
    QEMU-->>Container: Emulation results
    Container-->>docker_helper: Report status
    
    alt Emulation successful
        Container->>Container: Run analysis
        Container-->>docker_helper: Analysis results
    else Emulation failed
        Container-->>docker_helper: Failure report
    end
    
    docker_helper->>Docker: Stop container
    docker_helper-->>User: Final report
```

Sources: [docker-helper.py:44-151]()

## Docker Container Command Line Options

The `docker-helper.py` script supports several command-line modes for different operations:

| Mode | Description | Example Usage |
|------|-------------|---------------|
| `-ec` | Emulate firmware with container | `python docker-helper.py -ec [brand] [firmware]` |
| `-ea` | Emulate and analyze firmware | `python docker-helper.py -ea [brand] [firmware]` |
| `-er` | Run interactive shell in container | `python docker-helper.py -er [firmware]` |
| `-ed` | Run in debug mode | `python docker-helper.py -ed [firmware]` |
| `-c` | Run a command in all containers | `python docker-helper.py -c "command"` |
| `-s` | Run a script in all containers | `python docker-helper.py -s script.sh` |

Sources: [docker-helper.py:205-303]()

## Parallel Firmware Analysis

FirmAE leverages Docker to analyze multiple firmware images in parallel. The system uses a process pool to manage parallel container execution:

```mermaid
flowchart TD
    dh["docker_helper"]
    pool["Multiprocessing Pool"]
    
    firmware1["Firmware 1"]
    firmware2["Firmware 2"]
    firmware3["Firmware 3"]
    firmwareN["Firmware N"]
    
    container1["Docker Container 1"]
    container2["Docker Container 2"]
    container3["Docker Container 3"]
    containerN["Docker Container N"]
    
    dh -->|"creates"| pool
    pool -->|"process 1"| firmware1
    pool -->|"process 2"| firmware2
    pool -->|"process 3"| firmware3
    pool -->|"process N"| firmwareN
    
    firmware1 -->|"analyze in"| container1
    firmware2 -->|"analyze in"| container2
    firmware3 -->|"analyze in"| container3
    firmwareN -->|"analyze in"| containerN
```

Sources: [docker-helper.py:242-272]()

## Container Resource Mapping

The Docker containers used by FirmAE map several key resources from the host system:

| Host Resource | Container Mount Point | Purpose |
|---------------|------------------------|---------|
| /dev | /dev | Access to device files for emulation |
| FirmAE directory | /work/FirmAE | Access to FirmAE scripts and tools |
| Firmware directory | /work/firmwares | Access to firmware files for analysis |
| PostgreSQL database | (network connection) | Storage of analysis results |

The containers are run with the `--privileged=true` flag to give them full access to host devices, which is necessary for certain emulation operations.

Sources: [docker-helper.py:48-56](). [core/Dockerfile:47-49]()

## Docker Environment Variables

The Docker container sets specific environment variables to indicate it's running in a containerized environment:

```
USER=root
FIRMAE_DOCKER=true
```

These variables are used by scripts within FirmAE to adjust their behavior when running inside a Docker container.

Sources: [core/Dockerfile:52-53]()

## Monitoring Container Status

FirmAE includes functionality to monitor the progress of firmware emulation and analysis within containers. The `check_result()` method watches for the creation of result files that indicate success or failure:

1. For emulation, it monitors: `scratch/{iid}/result`
2. For analysis, it monitors: `analyses/analyses_log/{brand}/{iid}/result`

The function checks these files with appropriate timeouts (40 minutes for emulation, 60 minutes for analysis) to determine if the process succeeded.

Sources: [docker-helper.py:172-194]()

## Communication Between Containers and Host

The communication between the host system and Docker containers is handled through:

1. **File system mapping**: The host's FirmAE directory and firmware directory are mounted in the container
2. **Result files**: Containers write result files that are read by the host
3. **PostgreSQL database**: Both host and containers connect to the same database
4. **Docker command execution**: The host executes commands in containers using `docker exec`

Sources: [docker-helper.py:48-56](). [docker-helper.py:152-170]()

## Best Practices for Docker Integration

When working with FirmAE's Docker integration:

1. Ensure Docker is properly installed and the current user has permissions to run Docker commands
2. Provide absolute paths when specifying firmware locations
3. Monitor system resources when running parallel analysis, as multiple QEMU instances can be resource-intensive
4. Use the `-er` mode for debugging issues within the container environment
5. For batch processing, create a list file (.list) with firmware paths for efficient processing

Sources: [docker-helper.py:210-304]()

---

# Page: Debugging Tools and Techniques

# Debugging Tools and Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [debug.py](debug.py)

</details>



This page documents the debugging capabilities provided by FirmAE for troubleshooting emulated firmware images. The tools and techniques described here help with diagnosing emulation issues, analyzing runtime behavior, and inspecting network traffic to better understand firmware operation. For information about vulnerability analysis, see [Vulnerability Analysis](#7).

## Overview of Debugging Support

FirmAE provides several debugging mechanisms that operate at different levels of the emulation stack, from kernel-level debugging to user-space tools and network traffic inspection. These capabilities are essential when working with firmware that fails to boot properly or exhibits unexpected behavior during emulation.

```mermaid
flowchart TD
    subgraph "FirmAE Debugging Architecture"
        A["Debugging Entry Points"] --> B["User-Level Debugging"]
        A --> C["Kernel-Level Debugging"]
        A --> D["Docker-Based Debugging"]
        
        B --> B1["debug.py Interface"]
        B1 --> B11["Shell Access"]
        B1 --> B12["Network Analysis"]
        B1 --> B13["GDB Remote Debugging"]
        B1 --> B14["File Transfer"]
        
        C --> C1["QEMU Debugging"]
        C --> C2["Boot Issue Diagnosis"]
        
        D --> D1["Containerized Debug"]
    end
```

Sources: [README.md:55-69](), [debug.py:1-171]()

## Debugging Entry Points

FirmAE provides three primary methods to initiate debugging on firmware images:

| Entry Command | Description | When to Use |
|---------------|-------------|------------|
| `./run.sh -d <brand> <firmware>` | User-level basic debugging | After successful emulation, when firmware is network reachable |
| `./run.sh -b <brand> <firmware>` | Kernel-level boot debugging | When firmware fails to boot properly |
| `./docker-helper.py -ed <firmware>` | Docker-based debugging | For containerized debug environment |

These commands must be executed after the firmware has been processed with `run.sh -c` which extracts and prepares the firmware for emulation.

Sources: [README.md:55-69](), [README.md:95-108]()

## The debug.py Interactive Tool

The primary debugging interface in FirmAE is provided by `debug.py`, which offers a menu-driven approach to various debugging features. This tool establishes connections to the emulated firmware and provides mechanisms to interact with it.

```mermaid
classDiagram
    class firmae_helper {
        +int iid
        +string targetName
        +string targetIP
        +bool telnetInit
        +bool netcatOn
        +show_info()
        +connect()
        +sendrecv(cmd)
        +send(cmd)
        +initalize_telnet()
        +connect_socat()
        +connect_shell()
        +show_processlist()
        +tcpdump()
        +file_transfer(target_filepath)
        +run_gdbserver(PID, PORT)
    }
    
    class "Main Menu" {
        +connect_to_socat()
        +connect_to_shell()
        +tcpdump()
        +run_gdbserver()
        +file_transfer()
        +exit()
    }
    
    "Main Menu" --> firmae_helper : uses
```

Sources: [debug.py:16-102](), [debug.py:130-170]()

### Connecting to the Debug Shell

The debug shell provides direct access to the emulated firmware's command line interface. Two methods are available:

1. **Shell Connection** (`connect_shell()`): Establishes a telnet connection to the firmware on port 31338, providing a full shell environment.

2. **SOCAT Connection** (`connect_socat()`): Connects to the QEMU serial console through a Unix socket, useful for accessing console output when standard networking is unavailable.

The shell connection initializes telnet by creating necessary directories and mountpoints in the emulated environment before establishing the connection.

Sources: [debug.py:56-78]()

### Network Traffic Analysis

FirmAE provides tcpdump functionality to capture and analyze network traffic to and from the emulated firmware.

```mermaid
sequenceDiagram
    participant User
    participant "debug.py" as Debug
    participant "Host tcpdump" as Tcpdump
    participant "Tap Interface" as Tap
    participant "Emulated Firmware" as Firmware
    
    User->>Debug: Select tcpdump option
    Debug->>User: Request filter parameters
    User->>Debug: Provide filter parameters
    Debug->>Tcpdump: Execute tcpdump with parameters
    Tcpdump->>Tap: Attach to tap interface
    Tap->>Firmware: Capture traffic
    Tcpdump->>User: Display captured packets
```

The tcpdump feature uses the host system's tcpdump utility to capture traffic on the tap interface associated with the emulated firmware. This allows for detailed packet inspection without requiring tcpdump to be installed in the emulated environment.

Sources: [debug.py:82-84]()

### Remote Debugging with GDB

For advanced debugging scenarios, FirmAE provides integration with gdbserver, enabling remote debugging of processes running in the emulated firmware.

```mermaid
flowchart LR
    subgraph "Host System"
        A["gdb-multiarch"]
    end
    
    subgraph "Emulated Firmware"
        B["gdbserver"]
        C["Target Process"]
    end
    
    A -->|"target remote IP:PORT"| B
    B -->|"attaches to"| C
```

The workflow for GDB remote debugging:

1. Obtain process list with `show_processlist()`
2. Identify the target process ID (PID)
3. Start gdbserver in the emulated firmware with `run_gdbserver(PID)`
4. Connect from the host system using `gdb-multiarch` with the command `target remote firmware_IP:PORT`

Sources: [debug.py:98-101](), [debug.py:157-164]()

### File Transfer Capability

The debug tool provides a mechanism to transfer files from the host to the emulated firmware, which is particularly useful for transferring additional tools or test files.

```mermaid
sequenceDiagram
    participant User
    participant "debug.py" as Debug
    participant "Host System" as Host
    participant "Emulated Firmware" as Firmware
    
    User->>Debug: Select file transfer option
    Debug->>User: Request file path
    User->>Debug: Provide file path
    Debug->>Firmware: Start netcat listener on port 31339
    Debug->>Host: Send file using netcat to firmware
    Host->>Firmware: File data
    Debug->>User: Confirm transfer completion
```

The file transfer feature starts a netcat listener on the firmware side and then sends the file from the host using netcat. After transfer, the file is available in the `/firmadyne/` directory on the emulated firmware.

Sources: [debug.py:86-96](), [debug.py:165-167]()

## Kernel-Level Debugging

For firmware that fails to boot properly, FirmAE provides kernel-level debugging capabilities by invoking `./run.sh -b <brand> <firmware>`. This method is particularly useful for diagnosing issues early in the boot process.

Kernel-level debugging allows inspection of:
- Kernel initialization
- Device detection and initialization
- Boot process errors
- Kernel panics

This mode typically provides direct access to the QEMU monitor and console outputs to observe the early boot sequence in detail.

Sources: [README.md:65-69]()

## Docker-Based Debugging

For users working with the Docker-containerized version of FirmAE, debugging can be initiated using the `./docker-helper.py -ed <firmware>` command. This provides a containerized debugging environment that isolates the debugging process from the host system.

Docker-based debugging maintains all the features available in the standard debugging mode but executes them within the container environment.

Sources: [README.md:104-108]()

## Debugging Workflow Example

Below is a typical workflow for debugging a firmware image in FirmAE:

1. **Extract and emulate the firmware**:
   ```
   sudo ./run.sh -c <brand> <firmware>
   ```

2. **Initiate debugging**:
   ```
   sudo ./run.sh -d <brand> <firmware>
   ```

3. **Use the debug menu to perform required tasks**:
   - Connect to shell to explore the filesystem
   - Use tcpdump to inspect network traffic
   - Run gdbserver to debug specific processes
   - Transfer additional tools if needed

4. **Analyze findings and apply fixes or workarounds**

This workflow can be adapted based on specific debugging needs and the nature of the emulated firmware.

Sources: [README.md:55-69](), [debug.py:130-170]()

## Interaction Between Debug Components

FirmAE's debugging architecture connects multiple components to provide comprehensive debugging capabilities:

```mermaid
graph TD
    subgraph "Host System"
        A["debug.py"]
        B["GDB Client"]
        C["tcpdump"]
    end
    
    subgraph "Emulated Environment"
        D["Shell (Telnet/Netcat)"]
        E["gdbserver"]
        F["QEMU"]
        G["Target Process"]
        H["Network Services"]
    end
    
    A -->|"connects to"| D
    A -->|"launches"| C
    A -->|"initiates"| E
    B -->|"connects to"| E
    C -->|"monitors"| H
    E -->|"attaches to"| G
    F -->|"emulates"| G
    F -->|"provides"| H
```

The debug.py tool serves as the central coordination point, establishing connections between host-side debugging tools and the components running in the emulated environment.

Sources: [debug.py:1-171]()

## System Requirements for Debugging

Effective debugging in FirmAE requires:

1. Sufficient system resources for emulation (as per [System Requirements](#1.2))
2. GDB with multi-architecture support (`gdb-multiarch`)
3. Network utilities (`tcpdump`, `netcat`, `socat`)
4. Python 3 environment

These tools are typically installed as part of the FirmAE setup process, but may need to be installed separately if debugging functionality is not working as expected.

Sources: [debug.py:3-14](), [README.md:10-25]()

## Debugging Limitations

While FirmAE provides robust debugging capabilities, some limitations should be noted:

- Debugging requires successful initial emulation preparation (via `run.sh -c`)
- Some advanced hardware-specific debugging may not be possible in the emulated environment
- Debug performance may be slower than on real hardware due to emulation overhead
- Not all firmware components may be fully functional in the emulated environment

Understanding these limitations helps set appropriate expectations when debugging complex firmware issues.

Sources: [README.md:55-69]()

---

# Page: Vulnerability Analysis

# Vulnerability Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [analyses/analyses_all.sh](analyses/analyses_all.sh)
- [scripts/util.py](scripts/util.py)

</details>



This page documents the vulnerability analysis capabilities within FirmAE. It covers the automated analysis tools, their configuration, execution workflow, and how they identify potential security vulnerabilities in emulated firmware. For information about the emulation setup that precedes vulnerability analysis, see [Firmware Analysis Workflow](#3) and [Emulation Testing](#3.4).

## Overview of Vulnerability Analysis in FirmAE

FirmAE incorporates several vulnerability analysis tools designed to automatically identify security issues in successfully emulated firmware. The framework's automated analysis has proven effective, as demonstrated by the discovery of 12 0-day vulnerabilities affecting 23 devices from major vendors including ASUS, Belkin, D-Link, and TRENDNet.

The analysis system includes:
- Web service analyzer (initializer)
- Network/service discovery (nmap)
- Vulnerability fuzzing (command injection and buffer overflow detection)
- Known vulnerability scanning (RouterSploit framework)

Sources: [README.md:5-6](), [README.md:123-135](), [analyses/analyses_all.sh:1-33]()

## Analysis Architecture

The vulnerability analysis system in FirmAE is executed after successful firmware emulation. It interfaces with the emulated firmware primarily through network connections and uses a combination of active scanning and fuzzing techniques.

```mermaid
graph TD
    subgraph "FirmAE Vulnerability Analysis System"
        analyses_all["analyses_all.sh"]
        
        subgraph "Analysis Components"
            initializer["initializer.py<br>(Web Service Analysis)"]
            nmap["nmap<br>(Network/Service Discovery)"]
            fuzzer_ci["fuzzer.py ci mode<br>(Command Injection)"]
            fuzzer_bof["fuzzer.py bof mode<br>(Buffer Overflow)"]
            rsf["RouterSploit<br>(Known Vulnerabilities)"]
        end
        
        subgraph "Results Storage"
            log_dir["Analysis Logs Directory"]
            exploit_dir["Exploits Directory"]
        end
    end
    
    subgraph "Emulated Firmware"
        web_service["Web Services"]
        network_services["Network Services"]
        admin_interfaces["Admin Interfaces"]
    end
    
    analyses_all -->|"executes"| initializer
    analyses_all -->|"executes"| nmap
    analyses_all -->|"executes"| fuzzer_ci
    analyses_all -->|"executes"| fuzzer_bof
    analyses_all -->|"executes"| rsf
    
    initializer -->|"analyzes"| web_service
    nmap -->|"scans"| network_services
    fuzzer_ci -->|"tests"| admin_interfaces
    fuzzer_bof -->|"tests"| admin_interfaces
    rsf -->|"exploits known vulnerabilities"| network_services
    
    initializer -->|"logs to"| log_dir
    nmap -->|"logs to"| log_dir
    fuzzer_ci -->|"logs to"| log_dir
    fuzzer_bof -->|"logs to"| log_dir
    rsf -->|"logs to"| log_dir
    
    fuzzer_ci -->|"identifies exploits"| exploit_dir
    fuzzer_bof -->|"identifies exploits"| exploit_dir
    rsf -->|"identifies exploits"| exploit_dir
```

Sources: [analyses/analyses_all.sh:24-31]()

## Analysis Components

### Web Service Analyzer (initializer.py)

The initializer is responsible for discovering and analyzing web services in the emulated firmware. It helps to:

1. Identify web server endpoints
2. Map the structure of web interfaces
3. Determine potential entry points for further testing

The initializer serves as the foundation for subsequent analysis by identifying the attack surface of the web interface.

### Network and Service Discovery (nmap)

FirmAE uses `nmap` with OS detection (`-O`) and service version detection (`-sV`) to identify:

- Open ports and running services
- Operating system details
- Service versions that may have known vulnerabilities

This information is crucial for understanding the exposed attack surface of the firmware.

### Fuzzing System

The fuzzer component operates in two distinct modes:

1. **Command Injection (ci)**: Tests for command injection vulnerabilities in web interfaces and service endpoints
2. **Buffer Overflow (bof)**: Tests for memory corruption vulnerabilities through buffer overflow attacks

```mermaid
flowchart TD
    subgraph "FirmAE Fuzzer System"
        fuzzer["fuzzer.py"]
        
        subgraph "Fuzzing Modes"
            ci_mode["Command Injection Mode"]
            bof_mode["Buffer Overflow Mode"]
        end
        
        subgraph "Target Information"
            brand["Brand Information"]
            image_id["Image ID"]
            target_ip["Target IP"]
        end
        
        subgraph "Execution"
            payload_gen["Payload Generation"]
            attack_vector["Attack Vector Identification"]
            request_formation["HTTP Request Formation"]
            response_analysis["Response Analysis"]
        end
    end
    
    fuzzer -->|"runs in"| ci_mode
    fuzzer -->|"runs in"| bof_mode
    
    brand -->|"informs"| fuzzer
    image_id -->|"identifies"| fuzzer
    target_ip -->|"connects to"| fuzzer
    
    ci_mode -->|"generates"| payload_gen
    bof_mode -->|"generates"| payload_gen
    
    payload_gen -->|"identifies"| attack_vector
    attack_vector -->|"forms"| request_formation
    request_formation -->|"evaluates"| response_analysis
    
    response_analysis -->|"logs results"| logs["Fuzzer Logs"]
    response_analysis -->|"identifies exploits"| exploits["Exploit Files"]
```

Sources: [analyses/analyses_all.sh:27-29]()

### Known Vulnerability Scanner (RouterSploit)

The RouterSploit framework is integrated into FirmAE to test for known vulnerabilities in router firmware. It includes:

- Exploits for known CVEs
- Default credential checking
- Misconfiguration detection

FirmAE uses RouterSploit with a timeout of 300 seconds to perform automated vulnerability scanning against the emulated firmware.

Sources: [analyses/analyses_all.sh:31]()

## Running Vulnerability Analysis

Vulnerability analysis in FirmAE can be initiated in two primary ways:

1. **Automatic Analysis Mode**:
   ```bash
   sudo ./run.sh -a <brand> <firmware>
   ```
   This mode runs the full firmware emulation followed by comprehensive vulnerability analysis using all integrated tools.

2. **Run Mode** (for custom analysis):
   ```bash
   sudo ./run.sh -r <brand> <firmware>
   ```
   This mode allows you to connect to the emulated firmware and perform manual testing or run custom analysis tools.

For Docker-based parallel analysis:
```bash
./docker-helper.py -ea <brand> <firmware>
```

Sources: [README.md:44-53](), [README.md:97-101]()

## Analysis Directory Structure

The vulnerability analysis results are organized in a hierarchical directory structure:

```
analyses_log/
├── <brand>/
│   └── <image_id>/
│       ├── initializer_log       # Web service analysis results
│       ├── initializer_time      # Execution time statistics
│       ├── nmap_log.txt          # Network scan results (XML format)
│       ├── nmap_time             # Scan time statistics
│       ├── fuzzer_log_ci         # Command injection test results
│       ├── fuzzer_ci_time        # Execution time statistics
│       ├── fuzzer_log_bof        # Buffer overflow test results
│       ├── fuzzer_bof_time       # Execution time statistics
│       ├── rsf                   # RouterSploit results
│       ├── result                # Overall analysis status 
│       └── exploits/             # Directory containing discovered exploits
```

Sources: [analyses/analyses_all.sh:15-21]()

## Discovered Vulnerabilities

FirmAE has been instrumental in discovering multiple 0-day vulnerabilities across various vendors:

| Vendor    | CVE/Vulnerability                                             | Affected Components                                  |
|-----------|--------------------------------------------------------------|-----------------------------------------------------|
| ASUS      | CVE-2019-20082                                               | Router web interface                                 |
| Belkin    | Belkin01                                                     | Undisclosed component                                |
| D-Link    | CVE-2018-20114                                               | Router firmware component                            |
|           | CVE-2018-19986                                               | HNAP1SetRouterSettings                              |
|           | CVE-2018-19987                                               | HNAP1SetAccessPointMode                             |
|           | CVE-2018-19988                                               | HNAP1SetClientInfoDemo                              |
|           | CVE-2018-19989                                               | HNAP1SetQoSSettings                                 |
|           | CVE-2018-19990                                               | HNAP1SetWifiVerifyAlpha                             |
|           | CVE-2019-6258                                                | Router firmware component                            |
|           | CVE-2019-20084                                               | Router firmware component                            |
| TRENDNet  | CVE-2019-11399                                               | Router firmware component                            |
|           | CVE-2019-11400                                               | Router firmware component                            |

These vulnerabilities were discovered by running FirmAE's analysis tools on successfully emulated firmware images.

Sources: [README.md:123-135]()

## Integration with Database System

The vulnerability analysis system integrates with FirmAE's PostgreSQL database to track firmware images and analysis results:

```mermaid
graph TD
    subgraph "Vulnerability Analysis System"
        analyses_all["analyses_all.sh"]
        initializer["initializer.py"]
        fuzzer["fuzzer.py"]
    end
    
    subgraph "Database System"
        postgres["PostgreSQL Database"]
        image_table["image Table"]
        brand_table["brand Table"]
        analysis_results["Analysis Results"]
    end
    
    subgraph "Utility Functions"
        get_iid["get_iid()"]
        get_brand["get_brand()"]
        query_["query_()"]
    end
    
    analyses_all -->|"passes IID & brand"| initializer
    analyses_all -->|"passes IID & brand"| fuzzer
    
    initializer -->|"retrieves data via"| get_iid
    fuzzer -->|"retrieves data via"| get_brand
    
    get_iid -->|"calls"| query_
    get_brand -->|"calls"| query_
    
    query_ -->|"queries"| postgres
    
    postgres -->|"contains"| image_table
    postgres -->|"contains"| brand_table
    postgres -->|"stores"| analysis_results
```

The analysis tools use the following database functions:
- `get_iid()`: Retrieves the image ID based on the MD5 hash of the firmware file
- `get_brand()`: Retrieves the brand name associated with a firmware image
- `query_()`: Executes SQL queries against the PostgreSQL database

Sources: [scripts/util.py:18-66]()

## Conclusion

FirmAE's vulnerability analysis system provides a comprehensive and automated approach to discovering security issues in firmware images. By combining web service analysis, network scanning, fuzzing techniques, and known vulnerability testing, it creates a powerful framework for identifying both known and unknown security vulnerabilities.

The effectiveness of this approach is demonstrated by the discovery of multiple 0-day vulnerabilities affecting various IoT devices, making FirmAE a valuable tool for security researchers and firmware developers.

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [firmae.config](firmae.config)
- [run.sh](run.sh)

</details>



This page documents advanced usage patterns for FirmAE beyond the basic emulation workflow. It covers configuration options, specialized run modes, Docker integration for parallel analysis, debugging techniques, and customization options. For basic usage instructions, see [FirmAE Overview](#1) and [Installation and Setup](#2).

## Configuration Options and Arbitration Techniques

FirmAE uses several "arbitration techniques" to increase emulation success rates. These can be individually enabled or disabled in the `firmae.config` file. The configuration file also contains other important settings that affect emulation behavior.

```mermaid
flowchart TD
    subgraph "Arbitration Techniques"
        boot["FIRMAE_BOOT
        Modify bootloader parameters"]
        net["FIRMAE_NET
        Modify network settings"]
        nvram["FIRMAE_NVRAM
        Intercept NVRAM operations"]
        kernel["FIRMAE_KERNEL
        Use different kernel versions"]
        etc["FIRMAE_ETC
        Fix filesystem issues"]
    end
    
    config["/firmae.config File"] --> boot
    config --> net
    config --> nvram
    config --> kernel
    config --> etc
    
    boot --> emulation["Firmware Emulation"]
    net --> emulation
    nvram --> emulation
    kernel --> emulation
    etc --> emulation
    
    subgraph "Other Settings"
        timeout["TIMEOUT
        Time for initial log collection"]
        check_timeout["CHECK_TIMEOUT
        Time for connectivity checks"]
    end
    
    config --> timeout
    config --> check_timeout
    timeout --> emulation
    check_timeout --> emulation
```

Sources: [firmae.config:1-15](), [README.md:73-86]()

To enable or disable any arbitration technique, edit the `firmae.config` file and set the corresponding variable to `true` or `false`:

```
FIRMAE_BOOT=true   # Bootloader parameter modification
FIRMAE_NET=true    # Network settings modification
FIRMAE_NVRAM=true  # NVRAM operation interception
FIRMAE_KERNEL=true # Kernel version selection
FIRMAE_ETC=true    # Filesystem fixes
```

The timeout settings are automatically adjusted based on whether the `FIRMAE_ETC` option is enabled:
- With `FIRMAE_ETC=true`: `TIMEOUT=240` and `CHECK_TIMEOUT=360` seconds
- With `FIRMAE_ETC=false`: `TIMEOUT=60` and `CHECK_TIMEOUT=60` seconds

These timeout values control how long FirmAE waits during different phases of the emulation process.

## Advanced Run Modes

FirmAE provides several specialized run modes beyond the basic check mode described in the basic usage guide. These modes provide different levels of interaction and analysis capabilities.

```mermaid
flowchart TD
    firmware["Firmware Image"] --> |"run.sh"| modes
    
    subgraph "modes"
        check["Check Mode (-c, --check)
        Check connectivity and quit"]
        run["Run Mode (-r, --run)
        Run emulation (no quit)"]
        analyze["Analyze Mode (-a, --analyze)
        Check vulnerabilities"]
        debug["Debug Mode (-d, --debug)
        Interactive debugging"]
        boot["Boot Debug Mode (-b, --boot)
        Kernel boot debugging"]
    end
    
    check --> |"Success"| result["Emulation Result
    (web/network access)"]
    run --> |"Manual testing"| custom["Custom Testing/Analysis"]
    analyze --> |"analyses_all.sh"| vulns["Vulnerability Reports"]
    debug --> |"debug.py"| debugtools["Debug Console & Tools"]
    boot --> |"GDB"| kernel_debug["Kernel-level Debugging"]
```

Sources: [run.sh:1-13](), [README.md:27-69]()

### Run Mode (-r, --run)

Run mode starts the emulation and keeps it running for manual testing or custom analysis:

```
$ sudo ./run.sh -r <brand> <firmware>
```

This mode is useful when you need to:
- Manually test the emulated firmware's web interface
- Perform custom analysis not included in the standard analysis scripts
- Test modifications to the emulation environment

### Analyze Mode (-a, --analyze)

Analyze mode starts the emulation, checks for web access, and then runs vulnerability analysis scripts:

```
$ sudo ./run.sh -a <brand> <firmware>
```

This mode:
1. Extracts and emulates the firmware
2. Checks if web services are accessible
3. Runs `analyses_all.sh` to check for vulnerabilities
4. Automatically terminates the emulation when complete

Sources: [run.sh:239-263]()

### Debug Mode (-d, --debug)

Debug mode provides user-level debugging capabilities:

```
$ sudo ./run.sh -d <brand> <firmware>
```

This mode:
1. Starts the emulation and checks network connectivity
2. Launches the debug.py script for interactive debugging
3. Keeps the emulation running until manually terminated

Sources: [run.sh:265-283](), [README.md:55-63]()

### Boot Debug Mode (-b, --boot)

Boot debug mode enables kernel-level debugging during the boot process:

```
$ sudo ./run.sh -b <brand> <firmware>
```

This mode:
1. Starts QEMU with GDB server enabled
2. Allows you to connect with GDB for kernel debugging: `gdb-multiarch -q <kernel_path> -ex='target remote:1234'`
3. Is useful for troubleshooting kernel-related boot issues

Sources: [run.sh:290-298](), [README.md:65-69]()

## Docker Integration for Parallel Analysis

FirmAE provides Docker integration for isolated and parallel firmware analysis, which is particularly useful for analyzing multiple firmware images simultaneously.

```mermaid
flowchart TD
    subgraph "Host System"
        dockerhelper["docker-helper.py"] --> dockercmd["Docker Commands"]
        dockercmd --> containers
    end
    
    subgraph "containers"
        container1["Container 1
        (Firmware 1)"]
        container2["Container 2
        (Firmware 2)"]
        container3["Container 3
        (Firmware 3)"]
    end
    
    container1 --> |"Port mapping"| postgresql["PostgreSQL Database
    (172.17.0.1)"]
    container2 --> |"Port mapping"| postgresql
    container3 --> |"Port mapping"| postgresql
    
    subgraph "Volume Mounts"
        firmae["/work/FirmAE"]
        firmware["/work/firmwares"]
    end
    
    firmware --> container1
    firmware --> container2
    firmware --> container3
    firmae --> container1
    firmae --> container2
    firmae --> container3
```

Sources: [README.md:88-108](), [firmae.config:17-23]()

### Setting Up Docker Environment

Before using Docker with FirmAE, you need to prepare the Docker image:

```
$ ./docker-init.sh
```

This creates a Docker image with all necessary dependencies for FirmAE.

### Docker Parallel Mode

The docker-helper.py script provides options for running emulation and analysis in Docker containers:

```
$ ./docker-helper.py -ec <brand> <firmware>  # Check emulation only
$ ./docker-helper.py -ea <brand> <firmware>  # Emulate and analyze
```

This allows you to:
- Run multiple firmware analyses in parallel
- Isolate each analysis in its own container
- Share results through the host's PostgreSQL database

Sources: [README.md:97-101]()

### Docker Debug Mode

After successful emulation, you can debug a firmware in a Docker container:

```
$ ./docker-helper.py -ed <firmware>
```

This launches a container with the debug environment for the specified firmware.

Sources: [README.md:105-108]()

## Customizing FirmAE for Specific Architectures

FirmAE supports multiple CPU architectures with architecture-specific settings and kernels. You can customize these settings for specific firmware types.

```mermaid
flowchart LR
    subgraph "Architecture Detection"
        extractor["extractor.py"] --> getArch["getArch.py"]
        getArch --> |"Determines"| arch["Architecture Type"]
    end
    
    arch --> |"armel"| arm["ARM Emulation
    (run.armel.sh)"]
    arch --> |"mipseb"| mipsbe["MIPS Big-Endian Emulation
    (run.mipseb.sh)"]
    arch --> |"mipsel"| mipsle["MIPS Little-Endian Emulation
    (run.mipsel.sh)"]
    
    subgraph "Architecture-Specific Settings"
        kernel["Kernel Selection"] 
        machine["QEMU Machine Type"]
        disk["Disk Device Path"]
    end
    
    arm --> kernel
    arm --> machine
    arm --> disk
    mipsbe --> kernel
    mipsbe --> machine
    mipsbe --> disk
    mipsle --> kernel
    mipsle --> machine
    mipsle --> disk
```

Sources: [firmae.config:96-223]()

### Kernel Selection Options

FirmAE provides different kernel options for different architectures, controlled by the `FIRMAE_KERNEL` setting:

| Architecture | When `FIRMAE_KERNEL=true` | When `FIRMAE_KERNEL=false` |
|--------------|--------------------------|---------------------------|
| armel        | zImage.armel             | zImage.armel              |
| mipseb       | vmlinux.mipseb.4         | vmlinux.mipseb.2          |
| mipsel       | vmlinux.mipsel.4         | vmlinux.mipsel.2          |

Using different kernels can help when the default kernel is incompatible with certain firmware images.

Sources: [firmae.config:96-118](), [firmae.config:120-148]()

### QEMU Machine Types

FirmAE uses different QEMU machine types for different architectures:

| Architecture | QEMU Machine Type |
|--------------|------------------|
| armel        | virt             |
| mipseb       | malta            |
| mipsel       | malta            |

Sources: [firmae.config:203-223]()

## Advanced Debugging Techniques

FirmAE provides several advanced debugging techniques beyond the basic debug mode.

```mermaid
flowchart TD
    subgraph "Debugging Entry Points"
        rundebug["run.sh -d
        User-level debugging"]
        runboot["run.sh -b
        Kernel-level debugging"]
    end
    
    rundebug --> debugpy["debug.py"]
    runboot --> gdb["GDB Connection
    (port 1234)"]
    
    debugpy --> |"Provides"| utils["Debugging Utilities"]
    gdb --> |"Provides"| kerneldebug["Kernel Debugging Tools"]
    
    subgraph "utils"
        console["Interactive Console"]
        network["Network Tools"]
        filesystem["Filesystem Access"]
    end
    
    subgraph "kerneldebug"
        breakpoints["Breakpoints"]
        stacktrace["Stack Traces"]
        memoryview["Memory Inspection"]
    end
```

Sources: [run.sh:265-298](), [README.md:55-69]()

### Kernel Boot Debugging

For low-level kernel debugging:

1. Start FirmAE in boot debug mode:
   ```
   $ sudo ./run.sh -b <brand> <firmware>
   ```

2. In another terminal, connect with GDB:
   ```
   $ gdb-multiarch -q <kernel_path> -ex='target remote:1234'
   ```

3. Use GDB commands to set breakpoints, examine memory, etc.

This approach is particularly useful for:
- Debugging kernel panics or boot failures
- Understanding firmware-specific kernel modifications
- Investigating hardware initialization issues

### Custom Analysis Integration

FirmAE's run mode allows integration with custom analysis tools:

1. Start FirmAE in run mode:
   ```
   $ sudo ./run.sh -r <brand> <firmware>
   ```

2. Note the IP address assigned to the emulated firmware

3. Run your custom analysis scripts against that IP address

This approach allows you to:
- Integrate FirmAE with other security tools
- Perform specialized analyses not included in the standard toolkit
- Develop new vulnerability detection methods

## Working with Multiple Firmware Images

FirmAE can process multiple firmware images in batch mode, either directly or through Docker.

```mermaid
flowchart TD
    firmware_dir["Firmware Directory"] --> run["run.sh"]
    run --> |"Processes each file"| emulation["Sequential Emulation"]
    
    firmware_dir --> dockerhelper["docker-helper.py"]
    dockerhelper --> |"Spawns containers"| parallel["Parallel Emulation"]
    
    emulation --> results["Results Directory"]
    parallel --> results
    
    subgraph "Processing Options"
        check["Check Mode Only"]
        analyze["Full Analysis"]
    end
    
    check --> emulation
    analyze --> emulation
    check --> parallel
    analyze --> parallel
```

Sources: [run.sh:305-322]()

### Batch Processing with run.sh

To process multiple firmware images sequentially:

```
$ sudo ./run.sh -c <brand> <firmware_directory>
$ sudo ./run.sh -a <brand> <firmware_directory>
```

This will:
1. Find all files in the specified directory
2. Process each file as a separate firmware image
3. Create separate scratch directories for each image

Note: Debug mode (-d) does not support directory input and requires a specific firmware file.

Sources: [run.sh:305-322]()

### Parallel Processing with Docker

For parallel processing:

```
$ ./docker-helper.py -ec <brand> <firmware_directory>
$ ./docker-helper.py -ea <brand> <firmware_directory>
```

This will:
1. Launch multiple Docker containers in parallel
2. Process firmware images simultaneously
3. Significantly reduce total processing time for large firmware sets

## Performance Tuning and Resource Management

When working with multiple firmware images or resource-intensive analyses, consider these performance optimizations:

1. **Adjust timeouts** in firmae.config:
   - Lower timeouts for faster processing when emulation is known to succeed quickly
   - Increase timeouts for complex firmware that needs more boot time

2. **Selective arbitration**:
   - Disable unnecessary arbitration techniques for faster processing
   - For example, if NVRAM issues are not expected: `FIRMAE_NVRAM=false`

3. **Docker resource limits**:
   - When running multiple containers, set appropriate CPU and memory limits
   - Example: `docker run --cpus=2 --memory=4g ...`

4. **Filesystem options**:
   - Use SSD storage for the scratch directory to improve I/O performance
   - Consider using a RAM disk for temporary files if sufficient memory is available

These adjustments can significantly improve throughput when analyzing large firmware collections.

Sources: [firmae.config:1-15]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debug.py](debug.py)
- [scripts/test_emulation.sh](scripts/test_emulation.sh)

</details>



This page provides guidance on diagnosing and resolving common issues that may arise when using FirmAE. It covers debugging emulated firmware, addressing network connectivity problems, and resolving extraction failures. For information about installation issues, see [Installation and Setup](#2), and for advanced debugging techniques, refer to [Debugging Tools and Techniques](#6).

## FirmAE Debugging Tools

FirmAE provides several built-in tools to help you diagnose issues with firmware emulation and extraction.

### Using the FirmAE Debugger

The FirmAE Debugger (`debug.py`) is a comprehensive tool that provides multiple options for troubleshooting emulated firmware.

```mermaid
flowchart TD
    subgraph "FirmAE Debugger Interface"
        A["debug.py [iid]"] --> B["Menu Options"]
        B --> C1["1. Connect to socat"]
        B --> C2["2. Connect to shell"]
        B --> C3["3. tcpdump"]
        B --> C4["4. run gdbserver"]
        B --> C5["5. file transfer"]
        
        C1 --> D1["Serial console access via UNIX socket"]
        C2 --> D2["Shell access via telnet"]
        C3 --> D3["Network traffic monitoring"]
        C4 --> D4["Process debugging with GDB"]
        C5 --> D5["Transfer files to emulated firmware"]
    end
```

To use the debugger:

1. Find the image ID (iid) of your emulated firmware (typically located in the scratch directory)
2. Run the debugger with the image ID: `./debug.py [iid]`
3. Select from the available debugging options in the menu

Example usage:
```
$ ./debug.py 1
[*] firmware - netgear_r7000
[*] IP - 192.168.0.1
[*] connecting to netcat (192.168.0.1:31337)
[+] netcat connected

------------------------------
|       FirmAE Debugger      |
------------------------------
1. connect to socat
2. connect to shell
3. tcpdump
4. run gdbserver
5. file transfer
6. exit
> 
```

Sources: [debug.py:1-171]()

### Debugging Functions

The following table outlines the key debugging functions available through the FirmAE Debugger:

| Feature | Description | Use Case |
|---------|-------------|----------|
| Socat Connection | Connects to the serial console via UNIX socket | Accessing boot logs, diagnosing boot failures |
| Shell Access | Interactive shell via telnet | Exploring filesystem, checking configurations, running commands |
| tcpdump | Network traffic capture | Monitoring network communication, diagnosing connection issues |
| GDB Server | Remote debugging with GDB | Debugging crashes, analyzing process behavior |
| File Transfer | Copy files to emulated firmware | Testing exploits, adding diagnostic tools |

Sources: [debug.py:65-96](), [debug.py:98-101]()

## Common Emulation Issues

### Firmware Boot Failures

If the firmware fails to boot properly, try the following steps:

```mermaid
flowchart TD
    A["Firmware Boot Failure"] --> B{"Check emulation log"}
    B -->|"Kernel panic"| C["Check kernel extraction and architecture"]
    B -->|"File system errors"| D["Check file system extraction"]
    B -->|"Init process failure"| E["Use socat to view console output"]
    
    C --> F["Re-run extraction with correct architecture flags"]
    D --> G["Check if filesystem was correctly extracted and mounted"]
    E --> H["Debug init scripts with shell access"]
    
    F --> I["Re-run emulation"]
    G --> I
    H --> I
```

1. Check emulation logs in `scratch/[iid]/emulation.log`
2. Connect to the console using the debugger's socat option to view boot messages
3. Verify that the correct architecture was detected during extraction
4. Check if filesystem mounting was successful

Sources: [scripts/test_emulation.sh:25-25]()

### Network Configuration Problems

Network issues are among the most common problems when emulating firmware. The test_emulation.sh script performs basic network connectivity checks, but additional troubleshooting may be needed.

```mermaid
flowchart TD
    A["Network Connectivity Problem"] --> B{"Check ping results"}
    B -->|"Ping successful"| C["Web service issue"]
    B -->|"Ping failed"| D["IP configuration issue"]
    
    C --> E["Check web server process with shell access"]
    D --> F["Check IP configuration in scratch/[iid]/"]
    
    F --> G{"DHCP enabled?"}
    G -->|"Yes"| H["Check DHCP client process"]
    G -->|"No"| I["Verify static IP configuration"]
    
    E --> J["Restart web service manually"]
    H --> K["Fix DHCP configuration"]
    I --> L["Update IP settings"]
    
    J --> M["Retest connectivity"]
    K --> M
    L --> M
```

To diagnose network issues:

1. Check if ping test was successful (`cat scratch/[iid]/ping`)
2. Verify the IP address assigned to the firmware (`cat scratch/[iid]/ip`)
3. Use tcpdump to monitor network traffic:
   ```
   # In the debugger menu, select option 3
   > 3
   sudo tcpdump -i tap[iid] tcp port 80
   ```
4. Connect to the shell and check network configuration:
   ```
   # In the debugger menu, select option 2
   > 2
   /firmadyne/busybox ifconfig
   ```

Sources: [scripts/test_emulation.sh:32-54](), [debug.py:82-84]()

## Debugging Processes with GDB

For crashes or service failures, you can attach GDB to processes running in the emulated firmware:

1. Connect to the shell and identify the process ID:
   ```
   # In the debugger menu, select option 2
   > 2
   ps
   ```

2. Start GDB server on the target process:
   ```
   # In the debugger menu, select option 4
   > 4
   [+] target pid : 123
   ```

3. On your host system, connect to the GDB server:
   ```
   gdb-multiarch
   (gdb) target remote 192.168.0.1:1337
   ```

Sources: [debug.py:98-101]()

## Troubleshooting the Emulation Environment

The following diagram shows the components involved in FirmAE's emulation environment and the typical troubleshooting points:

```mermaid
graph TD
    subgraph "Host System"
        tap["TAP Interface (tap{iid})"]
        bridge["Network Bridge (bridge{iid})"]
        qemu["QEMU Process"]
        scratch["Scratch Directory (scratch/{iid}/)"]
    end
    
    subgraph "Emulated System"
        kernel["Kernel"]
        fs["Filesystem"]
        init["Init Process"]
        network["Network Configuration"]
        services["System Services"]
    end
    
    kernel -->|"Boot failure"| qemu
    fs -->|"Mount errors"| kernel
    init -->|"Init failure"| fs
    network -->|"Network issues"| init
    services -->|"Service errors"| network
    
    qemu -->|"QEMU logs"| scratch
    tap -->|"Network traffic"| bridge
    bridge -->|"Connection to emulated system"| qemu
    
    subgraph "Debugging Tools"
        debug["debug.py"]
        test["test_emulation.sh"]
        socat["socat"]
        gdb["gdbserver"]
    end
    
    debug -->|"Debug interface"| qemu
    test -->|"Connectivity testing"| tap
    socat -->|"Console access"| qemu
    gdb -->|"Process debugging"| services
```

Sources: [scripts/test_emulation.sh:1-60](), [debug.py:1-171]()

## Common Issues and Solutions

### Issue: Emulation Fails to Start

Possible causes and solutions:

1. **QEMU crash**
   - Check the emulation log: `cat scratch/[iid]/emulation.log`
   - Verify the architecture was correctly identified during extraction
   - Try with different QEMU parameters (modify the run script for your architecture)

2. **Resource constraints**
   - Increase available memory or CPU resources
   - Close other resource-intensive applications

Sources: [scripts/test_emulation.sh:24-26]()

### Issue: No Network Connectivity

Possible causes and solutions:

1. **TAP interface issues**
   - Check if TAP interface exists: `ip link show tap[iid]`
   - Recreate the TAP interface: `sudo ip tuntap add dev tap[iid] mode tap user $USER`

2. **Bridge configuration problems**
   - Verify bridge exists: `ip link show bridge[iid]`
   - Check if the TAP interface is connected to the bridge

3. **IP address conflicts**
   - Make sure the IP address assigned to the emulated firmware doesn't conflict with your host network

Sources: [scripts/test_emulation.sh:32-54]()

### Issue: Web Interface Not Accessible

Possible causes and solutions:

1. **Web server not started**
   - Check if web server process is running (use debugger shell)
   - Manually start the web server if needed

2. **Firewall blocking connections**
   - Check if the firmware has a firewall enabled
   - Configure iptables in the emulated firmware

3. **Wrong IP address**
   - Verify the correct IP address: `cat scratch/[iid]/ip`
   - Try accessing the web interface on all IP addresses assigned to the firmware

Sources: [scripts/test_emulation.sh:43-54]()

### Issue: Shell Access Not Working

Possible causes and solutions:

1. **Telnet initialization failure**
   - Check if initialization commands completed successfully
   - Manually run the initialization commands in debug.py

2. **Netcat connection issues**
   - Verify netcat is running in the emulated firmware
   - Check for connection errors in the debugger

Sources: [debug.py:56-63](), [debug.py:71-77]()

## Resolving Docker-related Issues

Since FirmAE uses Docker for containment, some issues may be related to the Docker environment:

1. **Docker permission problems**
   - Run with sudo or add your user to the docker group
   - Check if the Docker daemon is running

2. **Container resource limitations**
   - Increase memory/CPU limits for the container
   - Check Docker resource usage with `docker stats`

3. **Volume mounting issues**
   - Verify that volumes are correctly mounted
   - Check permissions on mounted directories

## Advanced Debugging Techniques

For complex issues, consider these advanced debugging techniques:

1. **File transfer for custom tools**
   - Use the file transfer option in the debugger to transfer diagnostic tools
   - Example:
     ```
     # In the debugger menu, select option 5
     > 5
     [+] target file path : ./my_diagnostic_tool
     ```

2. **Modifying firmware files**
   - Mount the firmware image and modify files directly
   - Add debugging statements to initialization scripts

3. **Custom QEMU options**
   - Modify the run script to add additional QEMU parameters
   - Enable additional debugging features in QEMU

Sources: [debug.py:86-96]()

## Troubleshooting Checklist

When encountering issues with FirmAE, follow this general troubleshooting checklist:

1. Check extraction logs for errors
2. Verify the detected architecture is correct
3. Review emulation logs for kernel or system errors
4. Check network configuration and connectivity
5. Use the debugger to access the shell and examine the system state
6. Monitor network traffic with tcpdump
7. If services are crashing, use GDB to debug the process
8. Verify Docker settings and resource allocations

By following these troubleshooting steps, you should be able to diagnose and resolve most issues encountered when using FirmAE for firmware emulation and analysis.