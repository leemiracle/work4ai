<!-- source: DeepWiki mcp.deepwiki.com · repo CERT-Polska/drakvuf-sandbox · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

DRAKVUF Sandbox is an automated black-box malware analysis system built on the [DRAKVUF](https://drakvuf.com/) engine. This document provides a high-level introduction to the system architecture, components, and functionality. DRAKVUF Sandbox enables security researchers and analysts to safely analyze potentially malicious files without requiring an agent on the guest operating system.

For detailed information on system architecture, refer to [System Architecture](#2). For installation instructions, see [Installation and Setup](#3).

Sources: [README.md:6-10]()

## System Overview

DRAKVUF Sandbox combines several components to create a complete malware analysis platform. The system uses virtual machine introspection (VMI) to monitor malware behavior without being detected by the malware itself.

```mermaid
flowchart TD
    subgraph "User Interface"
        UI["Web Interface"]
    end
    
    subgraph "Backend Services"
        API["REST API"]
        TaskMgmt["Karton Task System"]
        Drakrun["Drakrun Analysis Manager"]
    end
    
    subgraph "Analysis Environment"
        DRAKVUF["DRAKVUF Engine"]
        Xen["Xen Hypervisor"]
        VM["Windows Guest VM"]
        Sample["Malware Sample"]
    end
    
    UI --> API
    API --> TaskMgmt
    TaskMgmt --> Drakrun
    Drakrun --> DRAKVUF
    DRAKVUF --> Xen
    Xen --> VM
    VM --> Sample
```

**Key Components Overview Diagram**

Sources: [README.md:6-10]()

## Key Features

- **Agent-less Analysis**: Uses VM introspection to analyze malware without installing agents in the guest OS
- **Web Interface**: Provides a user-friendly interface for uploading samples and viewing analysis results
- **Automated Analysis**: Performs fully automated analysis of suspicious files
- **Detailed Reports**: Generates comprehensive reports of malware behavior
- **Snapshot Management**: Maintains clean VM snapshots for consistent analysis environments

Sources: [README.md:6-10]()

## Analysis Workflow

The system follows a structured workflow to analyze suspicious files:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web UI"
    participant API as "REST API"
    participant Drakrun
    participant DRAKVUF
    participant VM as "Windows VM"
    
    User->>WebUI: Upload suspicious file
    WebUI->>API: Submit file
    API->>Drakrun: Create analysis task
    Drakrun->>VM: Restore clean snapshot
    Drakrun->>VM: Deploy sample
    VM->>VM: Execute sample
    DRAKVUF->>VM: Monitor execution
    DRAKVUF->>Drakrun: Collect behavioral data
    Drakrun->>API: Process & store results
    API->>WebUI: Provide analysis results
    WebUI->>User: Display analysis report
```

**Analysis Process Workflow Diagram**

Sources: [README.md:6-10]()

## System Components

DRAKVUF Sandbox consists of several core components that work together:

| Component | Description | Role |
|-----------|-------------|------|
| drakcore | Web interface and API server | Provides user interface and REST API endpoints |
| drakrun | Analysis manager | Handles VM management and coordinates analysis tasks |
| DRAKVUF Engine | VM introspection engine | Performs low-level monitoring of guest VM activity |
| Xen Hypervisor | Virtualization platform | Hosts guest Windows VM where samples are executed |
| Karton | Task management system | Coordinates analysis workflows and tasks |

For more detailed information about these components, see [Core Components](#2.1).

Sources: [README.md:6-10]()

## System Requirements

### Hardware Requirements
- Intel processor with Intel Virtualization Technology (VT-x) and Extended Page Tables (EPT)
- At least 2 core CPU and 5 GB RAM
- GRUB bootloader

### Supported Host Systems
- Debian 10 Buster
- Ubuntu 18.04 Bionic
- Ubuntu 20.04 Focal

### Supported Guest Systems
- Windows 7 (x64)
- Windows 10 build 2004 (x64)

### Virtualization Support
- Xen (works out of the box)
- VMware Workstation Player (requires Virtualize EPT option)
- KVM (experimental support)

Sources: [README.md:19-41]()

## Code Architecture Overview

The following diagram shows the relationships between key code components in the system:

```mermaid
flowchart TD
    subgraph "User Interfaces"
        WebApp["Web Application"]
        CLI["Command Line Tools"]
    end
    
    subgraph "Backend Core"
        DrakCore["drakcore"]
        DrakRun["drakrun"]
        AnalysisManager["Analysis Manager"]
        VMController["VM Controller"]
    end
    
    subgraph "Analysis Components"
        DRAKVUF["DRAKVUF Engine"]
        Plugins["Analysis Plugins"]
        PostProcessors["Result Processors"]
    end
    
    WebApp --> DrakCore
    CLI --> DrakRun
    DrakCore --> AnalysisManager
    DrakRun --> AnalysisManager
    AnalysisManager --> VMController
    VMController --> DRAKVUF
    DRAKVUF --> Plugins
    Plugins --> PostProcessors
    PostProcessors --> DrakCore
```

**Code Component Relationship Diagram**

Sources: [README.md:6-10]()

## Current Development Status

DRAKVUF Sandbox is under active development, particularly on the master branch. Users should be aware that not everything works smoothly and may encounter issues. For the most stable experience, it's recommended to use the latest release version rather than the development branch.

Sources: [README.md:3-4]()

## Next Steps

For installation instructions and system setup, see [Installation and Setup](#3). To learn more about the detailed system architecture, check [System Architecture](#2). For information on how to use the system, refer to the [User Guide](#4).

---

