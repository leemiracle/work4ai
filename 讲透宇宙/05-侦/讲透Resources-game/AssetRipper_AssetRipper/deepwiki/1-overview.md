<!-- source: DeepWiki mcp.deepwiki.com · repo AssetRipper/AssetRipper · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [Media/Images/LogoReimagined/LogoReimagined.blend](Media/Images/LogoReimagined/LogoReimagined.blend)
- [Media/Images/LogoReimagined/LogoReimagined.png](Media/Images/LogoReimagined/LogoReimagined.png)
- [Media/Images/LogoReimagined/LogoReimaginedBackground.png](Media/Images/LogoReimagined/LogoReimaginedBackground.png)
- [Media/Images/LogoReimagined/LogoReimaginedBackgroundTransparent.png](Media/Images/LogoReimagined/LogoReimaginedBackgroundTransparent.png)
- [Media/Images/LogoReimagined/LogoReimaginedTransparent.png](Media/Images/LogoReimagined/LogoReimaginedTransparent.png)
- [README.md](README.md)
- [Source/AssetRipper.GUI.Web/Pages/IndexPage.cs](Source/AssetRipper.GUI.Web/Pages/IndexPage.cs)
- [docs/articles/Credits.md](docs/articles/Credits.md)
- [docs/articles/Downloads.md](docs/articles/Downloads.md)
- [docs/articles/PremiumFeatures.md](docs/articles/PremiumFeatures.md)
- [docs/articles/Requirements.md](docs/articles/Requirements.md)
- [docs/articles/RoadMap.md](docs/articles/RoadMap.md)
- [docs/articles/RunningOnMac.md](docs/articles/RunningOnMac.md)
- [docs/index.md](docs/index.md)

</details>



This document provides a high-level introduction to AssetRipper, its core purpose as a Unity asset extraction and conversion tool, supported Unity versions, key features, Premium edition capabilities, and high-level architecture. 

For detailed installation steps and system requirements, see [Installation and Requirements](#1.1). For loading and export guides, see [Basic Usage](#1.2). For command-line arguments and headless automation, see [Command Line Interface](#1.3).

## What is AssetRipper

AssetRipper is an open-source tool designed for analyzing Unity game files, extracting serialized assets, and converting them back into editable formats compatible with the Unity Editor [README.md:8-11](), [docs/index.md:21-24](). It processes compiled Unity serialized files, resource containers, and asset bundles to reconstruct projects into native engine structures.

AssetRipper supports Unity engine versions ranging from `3.5.0` to `6000.4.X` [README.md:15](), [docs/index.md:28](). Originally created as a fork of `uTinyRipper`, the codebase incorporates heritage contributions from tools like `AssetStudio` [docs/articles/Credits.md:7-21]().

**Sources:** [README.md:8-15](), [docs/index.md:21-28](), [docs/articles/Credits.md:7-21]()

## Key Features and Capabilities

AssetRipper provides multiple core capabilities for game developers, modders, and security researchers:

| Capability | Description |
|------------|-------------|
| **Dependency Analysis** | Identify assets accidentally included in builds or locate broken references [README.md:10-13](), [docs/index.md:23-26](). |
| **Asset Conversion** | Convert compiled assets into native Unity formats (`YAML`, Prefabs, Scenes) [README.md:11](), [docs/index.md:24](). |
| **Code Identification** | Inspect and identify code blocks or symbols that could not be inlined or trimmed from builds [README.md:12](), [docs/index.md:25](). |
| **Multi-Backend Support** | Handle both **Mono** and **IL2Cpp** scripting backends for assembly reconstruction [docs/articles/PremiumFeatures.md:30-36](). |

**Sources:** [README.md:8-13](), [docs/index.md:21-26](), [docs/articles/PremiumFeatures.md:30-36]()

## High-Level Architecture

AssetRipper is organized around a multi-tier pipeline architecture separating import, processing, and export tasks across specialized namespaces and projects [Source/AssetRipper.GUI.Web/Pages/IndexPage.cs:5-41](). Building from source requires the .NET 10 SDK and an IDE with C# 14 support [docs/articles/Requirements.md:15-24]().

### System Architecture Diagram

```mermaid
graph TB
    subgraph "UserInterfaces[User Interfaces]"
        GUI["AssetRipper.GUI.Free"]
        Web["AssetRipper.GUI.Web.Pages.IndexPage"]
    end
    
    subgraph "Pipeline[Architecture Pipeline]"
        Import["AssetRipper.Import"]
        Processing["AssetRipper.Processing"]
        Export["AssetRipper.Export"]
    end
    
    subgraph "Core[Core Models]"
        Assets["AssetRipper.Assets"]
        Logic["AssetRipper.SerializationLogic"]
    end
    
    GUI --> Web
    Web --> Import
    Import --> Processing
    Processing --> Export
    Import --> Assets
    Assets --> Logic
```

**Sources:** [README.md:8-15](), [Source/AssetRipper.GUI.Web/Pages/IndexPage.cs:5-41](), [docs/articles/Requirements.md:15-24]()

## Assembly Management Subsystem

The assembly management subsystem handles parsing and resolving managed types from target games. It supports traditional metadata analysis for IL2Cpp builds via configurable script content levels and assembly mapping [docs/articles/PremiumFeatures.md:30-36]().

```mermaid
graph LR
    subgraph "InputSources[Input Sources]"
        MonoGame["Mono Assemblies"]
        IL2CppGame["IL2Cpp Metadata"]
    end
    
    subgraph "AssemblyManagement[Assembly Layer]"
        Dumper["AssetRipper.AssemblyDumper"]
        SLogic["AssetRipper.SerializationLogic"]
    end
    
    subgraph "OutputLayer[Target System]"
        ImportLayer["AssetRipper.Import"]
    end
    
    MonoGame --> Dumper
    IL2CppGame --> Dumper
    Dumper --> ImportLayer
    SLogic --> ImportLayer
```

**Sources:** [docs/articles/PremiumFeatures.md:30-36]()

## User Interfaces

AssetRipper provides three primary interface mechanisms:
- **Desktop GUI (`AssetRipper.GUI.Free`)**: Cross-platform desktop application hosting a local web-based interface [docs/articles/RunningOnMac.md:41-43]().
- **Web Interface (`AssetRipper.GUI.Web`)**: ASP.NET Core application managing routing, asset browsing APIs, and configuration [Source/AssetRipper.GUI.Web/Pages/IndexPage.cs:5-41]().
- **Command Line Interface**: Headless operation and automation via command arguments.

For usage details, see [Basic Usage](#1.2) and [Command Line Interface](#1.3).

**Sources:** [Source/AssetRipper.GUI.Web/Pages/IndexPage.cs:5-41](), [docs/articles/RunningOnMac.md:41-43]()

## Premium Edition

The Premium edition of AssetRipper introduces advanced reconstruction features designed to minimize discrepancies between ripped output and original development projects [README.md:19-22](), [docs/articles/PremiumFeatures.md:1-4](). Key features include:
- **Static Mesh Separation**: Reverses draw call batching optimizations to separate combined meshes [docs/articles/PremiumFeatures.md:6-14]().
- **Shader Decompilation**: Experimental decompiler supporting Vulkan and DirectX variants [docs/articles/PremiumFeatures.md:15-24]().
- **Prefab Outlining**: Rebuilds GameObject hierarchy repetitions into distinct prefabs [docs/articles/PremiumFeatures.md:25-29]().
- **Traditional IL2Cpp Analysis**: Advanced script and method recovery under Script Content Level 3 [docs/articles/PremiumFeatures.md:30-37]().
- **Asset Deduplication**: Reconstructs duplicated bundle assets back to single definitions [docs/articles/PremiumFeatures.md:38-52]().
- **User-Defined Package Export**: Automatically resolves references to Unity modules and packages [docs/articles/PremiumFeatures.md:54-62]().

**Sources:** [README.md:19-22](), [docs/articles/PremiumFeatures.md:1-62]()

## Getting Started

To get started with AssetRipper:
1. Review system requirements in [Installation and Requirements](#1.1).
2. Download and extract the release archive for your platform [docs/index.md:30-33]().
3. Launch the application (`AssetRipper.GUI.Free`) and load your Unity target files [docs/index.md:34-36]().
4. Configure export settings and perform your extraction.

**Sources:** [docs/index.md:30-38](), [docs/articles/Requirements.md:1-12]()

## Legal and Licensing

AssetRipper is open-source software licensed under the **GNU General Public License v3.0** [README.md:31-33](). It is an independent project not sponsored by or affiliated with Unity Technologies [README.md:34-35]().

**Sources:** [README.md:31-36]()

---

