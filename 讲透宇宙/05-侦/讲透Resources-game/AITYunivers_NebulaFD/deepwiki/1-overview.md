<!-- source: DeepWiki mcp.deepwiki.com · repo AITYunivers/NebulaFD · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [Nebula.Core/Data/Chunks/AppChunks/MenuBar.cs](Nebula.Core/Data/Chunks/AppChunks/MenuBar.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs](Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs)
- [Nebula.Core/NebulaCore.cs](Nebula.Core/NebulaCore.cs)
- [Nebula.Tools/GameDumper/AssetDump.cs](Nebula.Tools/GameDumper/AssetDump.cs)
- [Nebula.sln](Nebula.sln)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an introduction to NebulaFD, a decompiler for Clickteam Fusion 2.5 applications and source files. It covers the system's purpose, current development status, architectural design, and supported file formats. For detailed information about specific subsystems, refer to:

- Getting Started workflows: see [Getting Started](#2)
- Detailed architecture and module organization: see [Architecture](#3)
- Package format specifications: see [Package Formats](#4)
- Image processing implementation: see [Image Processing](#6)

**Sources**: [README.md:1-18]()

---

## System Purpose

NebulaFD is a decompiler designed to extract and analyze content from Clickteam Fusion 2.5 applications. It supports both compiled application files (`.ccn`) and source files (`.mfa`), enabling users to:

- Parse and inspect application metadata and structure via the `PackageData` model [[Nebula.Core/NebulaCore.cs:59-60]()]
- Extract embedded assets (images, sounds, fonts, shaders) using the `AssetDump` tool [[Nebula.Tools/GameDumper/AssetDump.cs:13-40]()]
- Analyze frame layouts and object hierarchies through chunk-based parsing [[Nebula.Core/Data/Chunks/AppChunks/MenuBar.cs:20-44]()]
- Convert proprietary image formats to standard formats using the `ImageBank` and `Image` hierarchy [[Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs:59-64]()]

The system uses a modular design where the `NebulaCore` static class maintains the global state of the decompilation session, including version detection and platform flags [[Nebula.Core/NebulaCore.cs:10-57]()].

**Sources**: [README.md:7-17](), [Nebula.Core/NebulaCore.cs:10-113](), [Nebula.Tools/GameDumper/AssetDump.cs:8-40]()

---

## Current Development Status

**NebulaFD is currently undergoing a complete rewrite.** The rewrite focuses on:

- **Modular Architecture**: Clear separation between the `Nebula.Core` engine and external `Nebula.Tools` like `GameDumper` [[Nebula.sln:6-13]()].
- **Platform Support**: Extensive flags for Windows, Android, iOS, Flash, and HTML runtime detection [[Nebula.Core/NebulaCore.cs:28-33]()].
- **Performance**: Use of asynchronous task management for heavy I/O operations like image and asset dumping [[Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs:98-101](), [Nebula.Tools/GameDumper/AssetDump.cs:91-94]()].
- **Extensibility**: A tool system where new utilities can implement the `INebulaTool` interface [[Nebula.Tools/GameDumper/AssetDump.cs:8-9]()].

**Sources**: [README.md:3-5](), [Nebula.Core/NebulaCore.cs:23-33](), [Nebula.sln:6-13]()

---

## Solution Structure

The NebulaFD solution is organized into logical projects and toolsets:

```mermaid
graph TB
    subgraph Solution["Nebula.sln"]
        subgraph Projects["Core Projects"]
            Core["Nebula.Core<br/>Binary I/O, Utilities, Formats"]
            CLI["Nebula.CLI<br/>Command-Line Interface"]
        end
        
        subgraph Tools_Folder["Nebula.Tools (Solution Folder)"]
            GameDumper["GameDumper.csproj<br/>Asset Extraction Tool"]
        end
    end
    
    CLI -->|"References"| Core
    GameDumper -->|"References"| Core
    
    subgraph Core_Namespace["Nebula.Core Entities"]
        NebulaCore_Class["NebulaCore (Static State)"]
        PackageData_Class["PackageData (Data Model)"]
        ByteReader_Class["ByteReader (Binary I/O)"]
    end
    
    Core --- NebulaCore_Class
    Core --- PackageData_Class
    Core --- ByteReader_Class
```

**Project Descriptions**:

| Project | Purpose | Key Entities |
|---------|---------|--------------|
| `Nebula.Core` | The engine core. Contains binary I/O, chunk parsing, and global state. | `NebulaCore`, `ByteReader`, `Chunk` |
| `Nebula.CLI` | Entry point for the user, handling tool discovery and execution. | `Program` |
| `GameDumper` | A plugin tool for extracting assets (Images, Sounds, etc.) from loaded data. | `AssetDump`, `ImageDumper` |

**Sources**: [Nebula.sln:6-13](), [Nebula.Core/NebulaCore.cs:10-11](), [Nebula.Tools/GameDumper/AssetDump.cs:8-10]()

---

## High-Level Architecture and Data Flow

The system follows a stateful architecture centered around `NebulaCore`. Data flows from binary files into a structured `PackageData` object, which is then operated on by various tools.

```mermaid
graph LR
    subgraph Input["Input Space"]
        File[".ccn / .exe / .mfa"]
    end

    subgraph Core_Space["Code Entity Space: Nebula.Core"]
        Reader["ByteReader"]
        NCore["NebulaCore"]
        PData["PackageData"]
        Chunks["Chunk Hierarchy"]
    end

    subgraph Tool_Space["Code Entity Space: Nebula.Tools"]
        ITool["INebulaTool"]
        ADump["AssetDump.Execute()"]
    end

    File --> Reader
    Reader --> Chunks
    Chunks --> PData
    PData --> NCore
    NCore --> ADump
    ADump --> ITool
```

**Architecture Characteristics**:

- **Global State**: `NebulaCore` stores the `CurrentReader` and `PackageData`, allowing tools to access the parsed game data globally [[Nebula.Core/NebulaCore.cs:58-59]()].
- **Chunk-Based Parsing**: Files are parsed into `Chunk` objects (e.g., `MenuBar`, `ImageBank`) which implement `ReadCCN` and `ReadMFA` [[Nebula.Core/Data/Chunks/AppChunks/MenuBar.cs:7-20](), [Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs:7-30]()].
- **Conditional Logic**: The parser uses `NebulaCore` flags (e.g., `Android`, `Fusion` version) to branch logic for different file formats [[Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs:46-56]()].

**Sources**: [Nebula.Core/NebulaCore.cs:10-60](), [Nebula.Core/Data/Chunks/AppChunks/MenuBar.cs:7-20](), [Nebula.Tools/GameDumper/AssetDump.cs:8-13]()

---

## Supported File Formats

NebulaFD provides unified handling for multiple Clickteam-related formats through the `IFileReader` interface [[Nebula.Core/NebulaCore.cs:58]()].

### CTF25.CCN Format (Compiled Applications)
- **Architecture**: Chunk-based streaming.
- **Identification**: Uses `PAMU` header or embedded in `MZ` (EXE) containers.
- **Parsing**: Implemented via `ReadCCN(ByteReader reader)` in chunk classes [[Nebula.Core/Data/Chunks/AppChunks/MenuBar.cs:20-21]()].
- **Logic**: Handles version-specific variations (e.g., `Fusion > 2.0f`) [[Nebula.Core/Data/Chunks/AppChunks/MenuBar.cs:30-31]()].

### CTF25.MFA Format (Source Files)
- **Architecture**: Bank-based sequential format.
- **Identification**: `MFU2` header.
- **Parsing**: Implemented via `ReadMFA(ByteReader reader)` in chunk classes [[Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs:67-68]()].
- **Asset Storage**: Uses banks like `ImageBank` to store palette and image data [[Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs:69-81]()].

### Platform Variants
NebulaFD detects and handles platform-specific data structures for:
- **Windows**: Standard desktop runtime.
- **Mobile**: Android (APK) and iOS (IPA) specifics, including different image/sound handle logic [[Nebula.Core/NebulaCore.cs:29-30](), [Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs:46-50]()].
- **Web**: Flash and HTML5 support [[Nebula.Core/NebulaCore.cs:32-33]()].

**Sources**: [Nebula.Core/NebulaCore.cs:23-33](), [Nebula.Core/Data/Chunks/AppChunks/MenuBar.cs:20-92](), [Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs:30-82]()

---

## Key Technologies

NebulaFD leverages modern .NET features for high-performance decompilation:

| Technology | Purpose | Implementation Reference |
|------------|---------|--------------------------|
| **ZLib** | Decompression of game chunks and assets. | `ZLibInit.GlobalInit` [[Nebula.Core/NebulaCore.cs:63]()] |
| **Spectre.Console** | Interactive CLI and progress visualization. | `AnsiConsole.Progress` [[Nebula.Tools/GameDumper/AssetDump.cs:87-95]()] |
| **Task Parallelism** | Parallel asset extraction and image processing. | `Task.Factory.StartNew` [[Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs:100]()] |
| **Reflection** | Executing tools via the `INebulaTool` interface. | `Nebula.Tools` namespace [[Nebula.Tools/GameDumper/AssetDump.cs:8-9]()] |

**Sources**: [Nebula.Core/NebulaCore.cs:1-64](), [Nebula.Tools/GameDumper/AssetDump.cs:1-96](), [Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs:98-101]()

---

## Next Steps

After understanding this overview, readers should proceed to:

1. **[Getting Started](#2)** - Learn how to use the CLI application for basic operations.
2. **[Architecture](#3)** - Understand the detailed system design and module interactions.
3. **[Package Formats](#4)** - Study the CCN and MFA format specifications.
4. **[Image Processing](#6)** - Learn about the image translation pipeline.

**Sources**: [README.md:1-18]()

---

