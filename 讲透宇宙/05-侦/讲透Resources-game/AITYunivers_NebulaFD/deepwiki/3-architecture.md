<!-- source: DeepWiki mcp.deepwiki.com · repo AITYunivers/NebulaFD · page 3 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [Nebula.CLI/Nebula.CLI.csproj](Nebula.CLI/Nebula.CLI.csproj)
- [Nebula.Core/Data/Chunks/AppChunks/MenuBar.cs](Nebula.Core/Data/Chunks/AppChunks/MenuBar.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs](Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs)
- [Nebula.Core/Nebula.Core.csproj](Nebula.Core/Nebula.Core.csproj)
- [Nebula.Core/NebulaCore.cs](Nebula.Core/NebulaCore.cs)
- [README.md](README.md)

</details>



This document provides an overview of NebulaFD's system architecture, explaining the three-tier layered design, the plugin-based tool system, and the global state management. It describes how the CLI, core infrastructure, and format-specific packages work together to enable extensible decompilation of Clickteam Fusion 2.5 files.

For detailed information about specific subsystems, see:
- Solution structure and project organization: [Solution Structure](#3.1)
- Core infrastructure utilities (ByteReader, logging, decryption): [Core Infrastructure](#3.2)
- Plugin discovery and loading mechanism: [Plugin Discovery System](#3.3)
- Global state and platform flags: [NebulaCore Global State](#3.4)

---

## Three-Tier Architecture

NebulaFD follows a layered architecture that separates the user interface, core infrastructure, and format-specific logic. This design enables modularity, allowing the system to handle multiple Fusion versions and platforms (Windows, Android, iOS, etc.) through a unified interface.

### Architectural Layers

```mermaid
graph TB
    subgraph "Tier 1: User Interface"
        CLI["Nebula.CLI<br/>Command-line interface<br/>Plugin discovery"]
    end
    
    subgraph "Tier 2: Core Infrastructure"
        NCore["NebulaCore<br/>Global State & Flags"]
        PData["PackageData<br/>Central Data Model"]
        Memory["Nebula.Core.Memory<br/>ByteReader / ByteWriter"]
        ImgTrans["ImageTranslation<br/>CPU/GPU Decompression"]
    end
    
    subgraph "Tier 3: Format & Tool Plugins"
        FReaders["IFileReader Impls<br/>CCN, MFA, APK, EXE"]
        NTools["INebulaTool Impls<br/>Asset Dumper, MFA Parser"]
    end
    
    CLI -->|"uses"| NCore
    CLI -->|"discovers"| FReaders
    CLI -->|"executes"| NTools
    
    FReaders -->|"populates"| PData
    FReaders -->|"uses"| Memory
    
    NTools -->|"operates on"| PData
    NTools -->|"uses"| ImgTrans
    
    NCore -->|"drives logic in"| FReaders
```

**Sources**: [Nebula.Core/NebulaCore.cs:10-113](), [Nebula.CLI/Nebula.CLI.csproj:27-29]()

---

## Global State and Platform Dispatch

The architecture relies heavily on the `NebulaCore` static class to manage global state. This state includes versioning information and platform flags that drive conditional parsing logic across the entire codebase.

| State Category | Fields | Purpose |
|----------------|--------|---------|
| **Version** | `Fusion`, `Build`, `Plus` | Determines which chunk versions or event opcodes to parse. |
| **Platform** | `Windows`, `Android`, `iOS`, `Flash`, `HTML` | Dispatches platform-specific logic for image formats and sound headers. |
| **State** | `Seeded`, `Unpacked`, `Yunicode` | Handles encryption states and string encoding (Yunicode). |
| **Data** | `PackageData`, `CurrentReader` | Global access to the currently loaded file data. |

**Sources**: [Nebula.Core/NebulaCore.cs:23-59](), [Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs:46-54]()

---

## Module Organization

The Visual Studio solution organizes functionality into specific projects that align with the architectural tiers.

### Project Mapping

| Project | Namespace | Role |
|---------|-----------|------|
| **Nebula.Core** | `Nebula.Core` | The engine. Contains `NebulaCore`, `ByteReader`, `PackageData`, and all Chunk definitions. |
| **Nebula.CLI** | `Nebula.CLI` | The bootstrapper. Handles `Main`, user input, and dynamic assembly loading. |
| **Nebula.Tools** | `Nebula.Tools` | Plugin implementations for specific tasks like dumping assets or generating MFA files. |

### System Data Flow

The following diagram bridges the "Natural Language Space" of user actions to the "Code Entity Space" of classes and methods.

```mermaid
graph LR
    User["User Input"] --> CLI["Nebula.CLI.Program"]
    CLI --> Discovery["Plugin Discovery<br/>Assembly Scanning"]
    
    subgraph "Code Entity Space"
        Discovery --> Reader["IFileReader.Read()"]
        Reader --> CoreState["NebulaCore.Fusion / .Android"]
        Reader --> PData["PackageData"]
        
        PData --> Tool["INebulaTool.Execute()"]
        Tool --> Trans["ImageTranslatorCPU.Translate()"]
    end
    
    Trans --> Output["Extracted Assets / .mfa"]
```

**Sources**: [Nebula.Core/NebulaCore.cs:57-60](), [Nebula.CLI/Nebula.CLI.csproj:1-13](), [Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs:30-65]()

---

## Core Infrastructure

The `Nebula.Core` project provides the fundamental building blocks for binary manipulation and data modeling.

- **Binary I/O**: `ByteReader` and `ByteWriter` handle endianness and position tracking. They include specialized methods like `ReadYuniversal()` for Fusion's specific string formats. [Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs:39-39]()
- **Chunk System**: Most formats are parsed as a series of `Chunk` objects. Each chunk implements `ReadCCN` and `ReadMFA` to handle different serialization formats. [Nebula.Core/Data/Chunks/AppChunks/MenuBar.cs:7-20]()
- **Asset Banks**: Centralized storage for images, sounds, and fonts within `PackageData`. For example, the `ImageBank` manages a collection of `Image` objects indexed by handle. [Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs:15-18]()

---

## Plugin Discovery System

NebulaFD uses reflection to maintain a decoupled architecture between the interface and the implementation of specific tools or file formats.

1. **Discovery**: At startup, the CLI scans the `Tools/` directory for assemblies.
2. **Identification**: It looks for classes implementing `IFileReader` (for loading files) or `INebulaTool` (for processing data).
3. **Execution**: Once a file is loaded into the global `PackageData`, the user can select a tool to execute against that data.

For details on the loading process, see [Plugin Discovery System](#3.3).

---

## Build Configuration

The solution is configured for unified output to simplify plugin discovery.

- **Target Framework**: `.NET 6.0`. [Nebula.Core/Nebula.Core.csproj:4-4]()
- **Output Path**: All projects output to `..\build\`. [Nebula.CLI/Nebula.CLI.csproj:11-11]()
- **Dependencies**: Uses `Joveler.Compression.ZLib` for decompression and `Spectre.Console` for the interactive CLI. [Nebula.Core/Nebula.Core.csproj:15-19]()

**Sources**: [Nebula.Core/Nebula.Core.csproj:1-23](), [Nebula.CLI/Nebula.CLI.csproj:1-35]()

---

