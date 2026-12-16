<!-- source: DeepWiki mcp.deepwiki.com · repo pr0v3rbs/FirmAE · page 1 FirmAE Overview · fetched 2026-11-16 -->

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

