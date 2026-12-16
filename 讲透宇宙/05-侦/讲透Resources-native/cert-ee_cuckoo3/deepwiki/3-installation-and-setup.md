<!-- source: DeepWiki mcp.deepwiki.com · repo cert-ee/cuckoo3 · page 3 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/mkdocs.yml](docs/mkdocs.yml)
- [install.sh](install.sh)
- [processing/cuckoo/processing/abtracts.py](processing/cuckoo/processing/abtracts.py)
- [processing/cuckoo/processing/cfgextr/__init__.py](processing/cuckoo/processing/cfgextr/__init__.py)
- [processing/cuckoo/processing/cfgextr/cfgextr.py](processing/cuckoo/processing/cfgextr/cfgextr.py)
- [processing/cuckoo/processing/cfgextr/emotet.py](processing/cuckoo/processing/cfgextr/emotet.py)
- [processing/cuckoo/processing/post/cfgextr.py](processing/cuckoo/processing/post/cfgextr.py)
- [processing/cuckoo/processing/signatures/pattern.py](processing/cuckoo/processing/signatures/pattern.py)

</details>



This document provides comprehensive instructions for installing and configuring Cuckoo3, a malware analysis sandbox system. It covers the complete installation process from system dependencies through initial configuration and verification.

For detailed configuration of specific components after installation, see [Configuration](#5). For creating virtual machines and machinery modules, see [Creating](#7). For troubleshooting installation issues, see [Troubleshooting](#8).

## Installation Overview

Cuckoo3 consists of multiple Python packages that work together to provide a complete malware analysis platform. The installation process involves setting up system dependencies, installing Python packages, and configuring the core components.

```mermaid
flowchart TD
    Start["Installation Start"] --> SysDeps["Install System Dependencies"]
    SysDeps --> GitDeps["Install Git Dependencies"]
    GitDeps --> LocalPkgs["Install Local Packages"]
    LocalPkgs --> Config["Initial Configuration"]
    Config --> Verify["Verification"]
    Verify --> Complete["Installation Complete"]
    
    GitDeps --> peepdf["peepdf<br/>PDF Analysis"]
    GitDeps --> sflock["sflock<br/>Archive Extraction"]
    GitDeps --> roach["roach<br/>Binary Analysis"]
    GitDeps --> httpreplay["httpreplay<br/>Network Replay"]
    
    LocalPkgs --> common["./common<br/>Shared Utilities"]
    LocalPkgs --> processing["./processing<br/>Analysis Pipeline"]
    LocalPkgs --> machineries["./machineries<br/>VM Management"]
    LocalPkgs --> web["./web<br/>Web Interface"]
    LocalPkgs --> node["./node<br/>Distributed Nodes"]
    LocalPkgs --> core["./core<br/>Core Engine"]
```

*Sources: [install.sh:1-26](), [docs/mkdocs.yml:60-66]()*

## System Requirements

Before installing Cuckoo3, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Operating System | Linux (Ubuntu/Debian recommended) |
| Python | 3.8+ |
| Package Manager | pip |
| Virtualization | KVM/QEMU, VirtualBox, or VMware |
| Memory | Minimum 8GB RAM (16GB+ recommended) |
| Storage | 100GB+ available space |
| Network | Isolated network configuration |

## Installation Process

### Step 1: System Dependencies

Install required system packages and dependencies. This typically includes Python development headers, virtualization tools, and network utilities.

### Step 2: Python Dependencies

The installation script handles Python package dependencies in a specific order to ensure compatibility:

```mermaid
flowchart LR
    wheel["wheel"] --> requests["requests"]
    requests --> GitPackages["Git-based Packages"]
    GitPackages --> LocalPackages["Local Packages"]
    
    subgraph "Git Dependencies"
        peepdf["cert-ee/peepdf<br/>PDF Analysis"]
        sflock["cert-ee/sflock<br/>Archive Handling"] 
        roach["cert-ee/roach<br/>Binary Analysis"]
        httpreplay["cert-ee/httpreplay<br/>Network Capture"]
    end
    
    subgraph "Local Package Order"
        common["./common"]
        processing["./processing"]
        machineries["./machineries"] 
        web["./web"]
        node["./node"]
        core["./core"]
    end
    
    GitPackages --> peepdf
    GitPackages --> sflock
    GitPackages --> roach
    GitPackages --> httpreplay
    
    LocalPackages --> common
    common --> processing
    processing --> machineries
    machineries --> web
    web --> node
    node --> core
```

*Sources: [install.sh:3-10](), [install.sh:11-25]()*

### Step 3: Automated Installation

The provided installation script automates the entire process:

The script performs the following operations:
1. Upgrades `wheel` and `requests` packages
2. Installs Git-based dependencies from the cert-ee organization
3. Installs local packages in dependency order
4. Validates each installation step

*Sources: [install.sh:11-25]()*

### Step 4: Package Installation Details

Each local package serves a specific role in the Cuckoo3 ecosystem:

| Package | Purpose | Key Components |
|---------|---------|----------------|
| `./common` | Shared utilities and base classes | Package enumeration, storage utilities |
| `./processing` | Analysis pipeline and processors | Signature matching, config extraction |
| `./machineries` | Virtual machine management | VM lifecycle, snapshots |
| `./web` | Web interface and API | Dashboard, submission forms |
| `./node` | Distributed analysis nodes | Remote execution, result collection |
| `./core` | Core orchestration engine | State management, workflow |

*Sources: [install.sh:11](), [processing/cuckoo/processing/abtracts.py:5-41](), [processing/cuckoo/processing/post/cfgextr.py:21-28]()*

## Component Architecture

Understanding the relationship between installed components helps with configuration and troubleshooting:

```mermaid
graph TB
    subgraph "Core Components"
        CoreEngine["Core Engine<br/>cuckoo.core"]
        StateController["State Controller<br/>Analysis workflow"]
        TaskQueue["Task Queue<br/>Task scheduling"]
    end
    
    subgraph "Processing Pipeline"
        ProcessingModule["Processing Module<br/>cuckoo.processing"]
        Processor["Processor<br/>Base class"]
        ConfigExtractor["ConfigExtractor<br/>Malware config extraction"]
        PatternSignature["PatternSignature<br/>Signature matching"]
    end
    
    subgraph "Infrastructure"
        Machinery["Machinery<br/>VM management"]
        WebInterface["Web Interface<br/>UI and API"]
        Node["Node<br/>Distributed execution"]
    end
    
    subgraph "External Dependencies"
        peepdf["peepdf<br/>PDF analysis"]
        sflock["sflock<br/>Archive extraction"] 
        roach["roach<br/>Binary analysis"]
        httpreplay["httpreplay<br/>Network replay"]
    end
    
    CoreEngine --> StateController
    StateController --> TaskQueue
    TaskQueue --> ProcessingModule
    
    ProcessingModule --> Processor
    Processor --> ConfigExtractor
    Processor --> PatternSignature
    
    CoreEngine --> Machinery
    CoreEngine --> WebInterface
    CoreEngine --> Node
    
    ProcessingModule --> peepdf
    ProcessingModule --> sflock
    ProcessingModule --> roach
    ProcessingModule --> httpreplay
```

*Sources: [processing/cuckoo/processing/abtracts.py:5-41](), [processing/cuckoo/processing/post/cfgextr.py:9-17](), [processing/cuckoo/processing/cfgextr/cfgextr.py:189-194](), [processing/cuckoo/processing/signatures/pattern.py:924-935]()*

## Post-Installation Configuration

After successful installation, several configuration steps are required:

### Core Configuration
- Database setup and connection
- Working directory configuration
- Logging configuration

### Machinery Configuration  
- Virtual machine templates
- Hypervisor connection settings
- Network configuration

### Processing Configuration
- Signature databases
- Analysis timeouts
- Processor modules

For detailed configuration instructions, see [Core Configuration](#5.1), [Machinery Configuration](#5.2), and [Processing Configuration](#5.3).

## Verification

Verify the installation by checking that all components are properly installed and can import correctly:

1. **Package Verification**: Ensure all packages are installed without import errors
2. **Database Connectivity**: Verify database connections work
3. **Machinery Access**: Test virtual machine management functionality
4. **Web Interface**: Confirm the web interface starts correctly

## Installation Error Handling

The installation script includes error checking and will exit if any package fails to install:

*Sources: [install.sh:15-25]()*

Common installation issues include:
- Missing system dependencies
- Python version compatibility
- Network connectivity for Git packages
- Permission issues with package directories

For troubleshooting specific installation errors, see [Common Errors](#8).

## Next Steps

After successful installation:

1. Configure core settings - see [Core Configuration](#5.1)
2. Set up virtual machines - see [Creating Virtual Machines](#7)
3. Configure machinery modules - see [Machinery Configuration](#5.2)  
4. Test the web interface - see [Web UI Guide](#4)

*Sources: [docs/mkdocs.yml:54-87]()*

---

