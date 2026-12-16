<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-Omniverse/PhysX · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- README.md
- blast/README.md

</details>



## Purpose and Scope

This wiki documents the **NVIDIA PhysX repository**, a monorepo hosted at https://github.com/NVIDIA-Omniverse/PhysX that contains multiple physics simulation SDKs and Omniverse extensions. The repository serves as a centralized hub for NVIDIA's core physics technologies.

While the repository contains several major projects, this wiki focuses primarily on the **Blast SDK** architecture, APIs, authoring tools, and workflows.

### Included Projects
The repository is organized into several key sub-projects:
- **ovphysx**: A self-contained Python/C library for USD-based physics simulation, optimized for reinforcement learning and robotics [AGENTS.md:3-6]().
- **PhysX SDK**: The core C++ real-time physics engine [AGENTS.md:23]().
- **Blast SDK**: The destruction and fracture simulation library [AGENTS.md:24]().
- **Flow SDK**: Fluid and fire simulation technology [AGENTS.md:25]().
- **Omniverse Extensions**: Physics extensions specifically for Kit-based applications [AGENTS.md:26]().

For general repository information including contribution guidelines and licensing, see [Contributing to PhysX](#1.2) and [Licensing](#1.3). For Blast-specific build instructions, see [Building Blast SDK](#2.1).

**Sources**: [AGENTS.md:1-29](), [README.md:36-50]()

---

## Repository Organization

The NVIDIA PhysX repository is structured as a monorepo where each SDK resides in its own top-level directory. This allows the projects to share common infrastructure while maintaining independent build outputs.

### Directory Structure

```mermaid
graph TD
    Root["Repository Root (/)"]
    ovphysx["ovphysx/ (Python/C USD Physics)"]
    physx["physx/ (PhysX SDK)"]
    blast["blast/ (Blast SDK)"]
    flow["flow/ (Flow SDK)"]
    omni["omni/ (Omniverse Extensions)"]
    
    subgraph BlastProject["Blast SDK Internal Structure"]
        BlastSource["blast/source/"]
        BlastInclude["blast/include/"]
        BlastDocs["blast/docs/"]
        BlastBuild["blast/_build/ (Generated)"]
    end
    
    Root --> ovphysx
    Root --> physx
    Root --> blast
    Root --> flow
    Root --> omni
    
    blast --> BlastSource
    blast --> BlastInclude
    blast --> BlastDocs
    blast --> BlastBuild
```

**Sources**: [AGENTS.md:19-29](), [README.md:36-50](), [blast/README.md:8-14]()

---

## Blast SDK Components

The Blast SDK implements a tiered architecture consisting of a low-level core API, a high-level toolkit, and specialized extensions. This design separates the mathematical simulation of destruction from the higher-level object management and authoring tools.

### Component Architecture

```mermaid
graph TD
    subgraph "Core Simulation (Natural Language Space)"
        CoreAPI["Blast Core API"]
        AssetData["Asset Definition"]
        ActorSim["Actor Simulation"]
    end

    subgraph "Code Entity Space (blast/source/sdk/)"
        NvBlastAsset["NvBlastAsset (Struct)"]
        NvBlastFamily["NvBlastFamily (Struct)"]
        NvBlastActor["NvBlastActor (Struct)"]
    end

    subgraph "Extensions & Tools"
        ExtAuth["NvBlastExtAuthoring"]
        ExtSerial["NvBlastExtSerialization"]
        Fracture["FractureTool"]
    end

    CoreAPI --- NvBlastActor
    AssetData --- NvBlastAsset
    ActorSim --- NvBlastFamily
    
    NvBlastAsset --> ExtAuth
    NvBlastAsset --> ExtSerial
    ExtAuth --> Fracture
```

**Diagram 1: Mapping Blast Concepts to Code Entities**

### Core Components and Extensions
| Component | Purpose |
|-----------|---------|
| **Core SDK** | Handles the low-level graph and chunk-based destruction logic. |
| **NvBlastExtAuthoring** | Provides tools for fracturing meshes and generating bonds. |
| **NvBlastExtSerialization** | Manages the universal `.blast` file format. |

For details on the monorepo organization, see [Repository Structure](#1.1). For the full architecture, see [Blast SDK Architecture](#3).

**Sources**: [README.md:48](), [blast/README.md:1-3]()

---

## Build System and Outputs

The repository uses platform-specific scripts to trigger the build process for individual SDKs. For Blast, the build results are isolated into a `_build` directory within the project folder.

### Build Process and Artifacts

```mermaid
graph LR
    subgraph "Scripts (Code Entity Space)"
        WinBuild["build.bat"]
        LinBuild["build.sh"]
        LinSetup["setup.sh"]
    end

    subgraph "Output (File System)"
        WinOut["_build/windows-x86_64/"]
        LinOut["_build/linux-x86_64/"]
        SDKFolder["blast-sdk/"]
    end

    WinBuild --> WinOut
    LinSetup --> LinBuild
    LinBuild --> LinOut
    WinOut --> SDKFolder
    LinOut --> SDKFolder
```

**Diagram 2: Build Pipeline to Output Mapping**

| Platform | Build Command | Output Location |
|----------|---------------|-----------------|
| **Windows** | `build.bat` | `blast/_build\windows-x86_64\release\blast-sdk` |
| **Linux** | `./build.sh` | `blast/_build/linux-x86_64/release/blast-sdk` |

For detailed build instructions, see [Building Blast SDK](#2.1).

**Sources**: [blast/README.md:5-15]()

---

## Community and Support

NVIDIA provides several channels for developers to interact with the PhysX team and the broader community.

| Channel | Purpose |
|---------|---------|
| **GitHub Discussions** | Questions, comments, and general feedback [README.md:53](). |
| **GitHub Issues** | Strictly for bug reports or documentation issues [README.md:54](). |
| **Discord** | Real-time chat in the NVIDIA Omniverse #physics channel [README.md:55](). |

For guidance on how to contribute, see [Contributing to PhysX](#1.2).

**Sources**: [README.md:51-56]()

---

## Licensing

The repository is primarily licensed under the **BSD 3-Clause License**. Users are permitted to redistribute and use the code in source and binary forms, provided they adhere to the copyright notice and conditions specified in the license [README.md:8-30]().

For more details on third-party licenses and full terms, see [Licensing](#1.3).

**Sources**: [README.md:3-34]()

---

