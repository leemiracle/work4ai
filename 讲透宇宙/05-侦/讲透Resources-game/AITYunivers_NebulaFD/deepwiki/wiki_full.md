# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.CLI/Program.cs](Nebula.CLI/Program.cs)
- [Nebula.Core/Data/PackageReaders/CCNPackageData.cs](Nebula.Core/Data/PackageReaders/CCNPackageData.cs)
- [Nebula.Core/FileReaders/AGMIFileReader.cs](Nebula.Core/FileReaders/AGMIFileReader.cs)
- [Nebula.Core/FileReaders/ANMFileReader.cs](Nebula.Core/FileReaders/ANMFileReader.cs)
- [Nebula.Core/FileReaders/CCNFileReader.cs](Nebula.Core/FileReaders/CCNFileReader.cs)
- [Nebula.Core/FileReaders/EXEFileReader.cs](Nebula.Core/FileReaders/EXEFileReader.cs)
- [Nebula.Core/FileReaders/IFileReader.cs](Nebula.Core/FileReaders/IFileReader.cs)
- [Nebula.Core/FileReaders/IPAFileReader.cs](Nebula.Core/FileReaders/IPAFileReader.cs)
- [Nebula.Core/FileReaders/KNPFileReader.cs](Nebula.Core/FileReaders/KNPFileReader.cs)
- [Nebula.Core/FileReaders/MFAFileReader.cs](Nebula.Core/FileReaders/MFAFileReader.cs)
- [Nebula.Core/FileReaders/OpenFileReader.cs](Nebula.Core/FileReaders/OpenFileReader.cs)
- [Nebula.Core/Utilities/Parameters.cs](Nebula.Core/Utilities/Parameters.cs)

</details>



This guide explains how to use the NebulaFD CLI application to decompile Clickteam Fusion 2.5 files. It covers the workflow from file selection to tool execution, including the plugin discovery system and format detection logic.

---

## Basic Usage Workflow

The CLI follows an interactive workflow. When executed, it prompts for a file path, allows for manual or automatic reader selection, and finally presents a list of available tools (such as dumping assets or parsing to MFA).

### Execution Flow

```mermaid
flowchart TD
    Start["Program.Main()"] --> Init["NebulaCore.Init()"]
    Init --> WaitFile["Program.WaitForFile()"]
    WaitFile --> SelectR["Program.SelectReader()"]
    
    subgraph Loading ["File Loading Phase"]
        SelectR --> Auto["Program.AutoDetectReader()"]
        Auto --> Load["IFileReader.LoadGame()"]
        Load --> ReadPkg["Program.ReadPackage()"]
    end
    
    ReadPkg --> SelectT["Program.SelectTool()"]
    
    subgraph ToolExec ["Tool Execution Phase"]
        SelectT --> Discover["Reflection Scan for INebulaTool"]
        Discover --> Run["INebulaTool.Execute()"]
    end
    
    Run --> Loop["Return to SelectTool"]

    style Load fill:#f9f9f9
    style Run fill:#f9f9f9
```

**Diagram: CLI Application Workflow**

The application is structured to separate the concern of *reading* a file (handled by `IFileReader`) from the concern of *processing* the data (handled by `INebulaTool`).

**Sources**: [Nebula.CLI/Program.cs:18-43](), [Nebula.CLI/Program.cs:147-175]()

---

## Configuration and Parameters

NebulaFD uses a `config.json` file to control various aspects of the parsing engine. This file is automatically generated on the first run by the `Parameters` class.

| Parameter | Code Property | Description |
|-----------|---------------|-------------|
| `ignore_images` | `DontIncludeImages` | Skips reading image data to save memory/time. |
| `ignore_events` | `DontIncludeEvents` | Skips parsing the event list. |
| `force_unicode` | `ForceUnicode` | Forces the engine to treat strings as Unicode (UTF-16). |
| `override_runtime_version` | `OverrideRuntimeVersion` | Forces a specific build number (e.g., 295) for compatibility. |
| `gpu_acceleration` | `GPUAcceleration` | Enables experimental GPU-based image translation. |

**Sources**: [Nebula.Core/Utilities/Parameters.cs:5-44](), [Nebula.Core/Utilities/Parameters.cs:56-73]()

---

## File Reader Selection

NebulaFD supports multiple input formats through the `IFileReader` interface. Users can choose to "Auto-Detect" the reader or manually select one from a list populated via reflection.

### Auto-Detection Logic

The `Program.AutoDetectReader()` method uses file extensions and header peeking to assign the correct reader.

| Extension | Detected Reader | Logic / Notes |
|-----------|-----------------|---------------|
| `.exe` | `EXEFileReader` | Scans for entry points and "wwww" unpacked signatures. |
| `.mfa` | `MFAFileReader` | Standard Clickteam Fusion source format. |
| `.ccn` | `CCNFileReader` | Standard compiled runtime format. |
| `.apk` | `APKFileReader` | Android package; scans for internal `.ccn` assets. |
| `.ipa` | `IPAFileReader` | iOS package; scans for internal `.cci` assets. |
| `.gam` | `KNPFileReader` | Klik & Play format; requires a matching `.img` file. |

**Sources**: [Nebula.CLI/Program.cs:104-145](), [Nebula.Core/FileReaders/IFileReader.cs:7-17]()

### Implementation Detail: EXE Parsing
The `EXEFileReader` performs complex analysis to find the embedded Fusion data. It uses `calculateEntryPoint` to find the end of the PE executable and the start of the Fusion payload. If the file is "Unpacked", it attempts to locate a `.dat` file or specific resources using the `Ressy` library.

**Sources**: [Nebula.Core/FileReaders/EXEFileReader.cs:23-52](), [Nebula.Core/FileReaders/EXEFileReader.cs:131-164]()

---

## Data Flow: From File to PackageData

Once a reader is selected, the `LoadGame` method is called. This populates a `PackageData` object, which serves as the central repository for all game assets (images, sounds, frames).

```mermaid
sequenceDiagram
    participant CLI as Program.cs
    participant FR as IFileReader (e.g. EXEFileReader)
    participant BR as ByteReader
    participant PKG as CCNPackageData
    participant CORE as NebulaCore

    CLI->>BR: Initialize with FileStream
    CLI->>FR: LoadGame(ByteReader, path)
    FR->>FR: calculateEntryPoint(ByteReader)
    FR->>PKG: Read(ByteReader)
    
    loop Chunk Reading
        PKG->>CORE: Update Build/Version Flags
        PKG->>PKG: InitChunk(ByteReader)
        PKG->>PKG: ReadCCN(ChunkReader)
    end
    
    PKG-->>CLI: Populate PackageData (Frames, Banks)
```

**Diagram: Data Loading Sequence**

In `CCNPackageData.Read`, the engine iterates through chunks. It identifies the Fusion version and build number, which sets global state in `NebulaCore`. This state (e.g., `NebulaCore.Fusion`, `NebulaCore.Build`) determines how subsequent data structures are parsed.

**Sources**: [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:10-41](), [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:52-79](), [Nebula.Core/FileReaders/EXEFileReader.cs:23-52]()

---

## Tool Execution

After the package is loaded into memory, the CLI displays a list of available `INebulaTool` implementations. These tools are discovered by scanning the `Tools/` directory and loaded via reflection.

### Common Tools

1.  **Asset Dumper**: Iterates through `PackageData` banks (Images, Sounds, etc.) and exports them to the local disk.
2.  **MFA Parser**: Converts the loaded `PackageData` (often from a CCN/EXE source) into a valid `.mfa` project file.

The `SelectTool` method in `Program.cs` manages this interactive loop, allowing users to run multiple tools on the same loaded file without re-parsing.

**Sources**: [Nebula.CLI/Program.cs:178-200]()

---

# Page: Architecture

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

# Page: Solution Structure

# Solution Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [Nebula.CLI/Nebula.CLI.csproj](Nebula.CLI/Nebula.CLI.csproj)
- [Nebula.Core/Nebula.Core.csproj](Nebula.Core/Nebula.Core.csproj)
- [Nebula.Tools/GameDumper/AssetDump.cs](Nebula.Tools/GameDumper/AssetDump.cs)
- [Nebula.sln](Nebula.sln)

</details>



This document describes the physical organization of the NebulaFD Visual Studio solution, including project structure, solution folders, dependencies, and build configurations. The solution is organized to support a plugin-based architecture where core logic, format handlers, and tools are decoupled.

For information about the runtime plugin discovery mechanism, see [3.3 Plugin Discovery System](). For details on the core infrastructure utilities provided by `Nebula.Core`, see [3.2 Core Infrastructure]().

## Solution Organization

The NebulaFD solution ([Nebula.sln:1-56]()) is structured using Visual Studio solution folders to create a hierarchical organization. The solution targets .NET 6.0 and organizes projects into functional groups:

**NebulaFD Project Hierarchy**
```mermaid
graph TB
    Solution["Nebula.sln"]
    
    Solution --> CoreProj["Nebula.Core (Project)"]
    Solution --> CLIProj["Nebula.CLI (Project)"]
    Solution --> ToolsFolder["Nebula.Tools (Solution Folder)"]
    
    ToolsFolder --> GameDumper["GameDumper (Project)"]
    
    CLIProj -.->|"Depends on"| CoreProj
    GameDumper -.->|"Depends on"| CoreProj
```

**Sources**: [Nebula.sln:6-13](), [Nebula.sln:50-52]()

## Projects Overview

The solution currently contains three primary projects, with the `Nebula.Tools` folder acting as a container for extensible utilities:

| Project | Location | Type | Purpose |
|---------|----------|------|---------|
| `Nebula.Core` | `Nebula.Core/` | Class Library | Core infrastructure: `ByteReader`, `ByteWriter`, `NebulaCore` global state, compression, and package reader interfaces. |
| `Nebula.CLI` | `Nebula.CLI/` | Console Executable | The main entry point (`Nebula.exe`). Handles user interaction, file loading, and tool execution. |
| `GameDumper` | `Nebula.Tools/GameDumper/` | Class Library | A plugin tool implementing `INebulaTool` for extracting assets (images, sounds, fonts) from loaded packages. |

**Sources**: [Nebula.sln:6-13](), [Nebula.Tools/GameDumper/AssetDump.cs:8-9]()

### Project Roles and implementation

#### Nebula.Core
This is the foundation of the system. It contains the shared logic for all Clickteam Fusion formats (CCN, MFA, etc.). It includes:
*   **Data Models**: Definitions for `PackageData`, `ImageBank`, `SoundBank`, etc.
*   **Utilities**: `NebulaCore` static class for global settings ([Nebula.Tools/GameDumper/AssetDump.cs:16-17]()).
*   **External Dependencies**: `ILGPU` for GPU acceleration, `Joveler.Compression.ZLib` for decompression, and `Newtonsoft.Json` for configuration ([Nebula.Core/Nebula.Core.csproj:14-17]()).

#### Nebula.CLI
The command-line interface project. It is configured to output as `Nebula.exe` ([Nebula.CLI/Nebula.CLI.csproj:10]()). 
*   **Build Automation**: It includes a `PreBuild` target to copy `zlibwapi.dll` from the `.resources` directory to the build output folder to ensure decompression libraries are available at runtime ([Nebula.CLI/Nebula.CLI.csproj:31-33]()).

#### Nebula.Tools (GameDumper)
The `GameDumper` project is a tool plugin. It implements `INebulaTool` ([Nebula.Tools/GameDumper/AssetDump.cs:8]()) and provides a multi-selection interface using `Spectre.Console` to allow users to dump specific asset types like Images, Sounds, or Shaders ([Nebula.Tools/GameDumper/AssetDump.cs:41-48]()).

**Sources**: [Nebula.Core/Nebula.Core.csproj:1-21](), [Nebula.CLI/Nebula.CLI.csproj:1-35](), [Nebula.Tools/GameDumper/AssetDump.cs:51-81]()

## Project Dependencies

The dependency graph ensures that the Core remains independent while the CLI and Tools consume the Core's infrastructure.

**Data Flow and Dependency Map**
```mermaid
graph LR
    subgraph "Interface Layer"
        CLI["Nebula.CLI (Nebula.exe)"]
    end

    subgraph "Tool Layer"
        GD["GameDumper.dll"]
    end

    subgraph "Core Layer"
        NC["Nebula.Core.dll"]
        NC_State["NebulaCore (Global State)"]
        NC_Data["PackageData (Loaded Game)"]
    end

    CLI -->|"References"| NC
    GD -->|"References"| NC
    GD -->|"Accesses"| NC_State
    GD -->|"Reads"| NC_Data
```

### Dependency Details
*   **Nebula.CLI**: Explicitly references `Nebula.Core.csproj` ([Nebula.CLI/Nebula.CLI.csproj:28]()).
*   **GameDumper**: References `Nebula.Core.Data.PackageReaders` and `Nebula.Core.Utilities` to access the currently loaded `PackageData` ([Nebula.Tools/GameDumper/AssetDump.cs:2-3]()).

**Sources**: [Nebula.CLI/Nebula.CLI.csproj:27-29](), [Nebula.Tools/GameDumper/AssetDump.cs:24-39]()

## Build Configuration

The solution defines standard build configurations, but specifically targets `x64` to support high-performance image translation and GPU kernels via `ILGPU`.

| Configuration | Platform | Output Path | Purpose |
|---------------|----------|-------------|---------|
| Debug | Any CPU / x64 | `..\build\` | Development and debugging. |
| Release | Any CPU / x64 | `..\build\` | Optimized production builds. |

**Sources**: [Nebula.sln:15-20](), [Nebula.Core/Nebula.Core.csproj:9](), [Nebula.CLI/Nebula.CLI.csproj:11]()

### Unified Output Path
All projects are configured to output to a shared `build/` directory at the solution root ([Nebula.Core/Nebula.Core.csproj:9](), [Nebula.CLI/Nebula.CLI.csproj:11]()). This is critical for the plugin system, as it allows the CLI to locate `INebulaTool` implementations in the same directory or subdirectories without complex path mapping.

### Continuous Integration
The project uses GitHub Actions ([.github/workflows/main.yml:1-33]()) to automate builds. The workflow:
1.  Sets up `msbuild` on `windows-latest` ([.github/workflows/main.yml:12-18]()).
2.  Restores NuGet packages ([.github/workflows/main.yml:20-22]()).
3.  Compiles the solution in `Release` configuration ([.github/workflows/main.yml:24-26]()).
4.  Uploads the contents of the `build/` folder as a build artifact named `Nebula` ([.github/workflows/main.yml:28-33]()).

**Sources**: [.github/workflows/main.yml:5-33]()

## Target Framework and Features

All projects target `.NET 6.0` ([Nebula.Core/Nebula.Core.csproj:4](), [Nebula.CLI/Nebula.CLI.csproj:5]()). Key features utilized include:
*   **AllowUnsafeBlocks**: Enabled in `Nebula.Core` ([Nebula.Core/Nebula.Core.csproj:8]()) for high-performance binary parsing and image buffer manipulation.
*   **ImplicitUsings/Nullable**: Enabled across the solution to modernize the codebase and reduce boilerplate ([Nebula.Core/Nebula.Core.csproj:5-6]()).
*   **Spectre.Console**: Integrated into both `Nebula.Core` and `Nebula.CLI` for rich terminal output, progress bars, and interactive menus ([Nebula.Core/Nebula.Core.csproj:19](), [Nebula.CLI/Nebula.CLI.csproj:24]()).

**Sources**: [Nebula.Core/Nebula.Core.csproj:1-21](), [Nebula.CLI/Nebula.CLI.csproj:1-26]()

---

# Page: Core Infrastructure

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs](Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs)
- [Nebula.Core/Data/Chunks/AppChunks/EngineVer.cs](Nebula.Core/Data/Chunks/AppChunks/EngineVer.cs)
- [Nebula.Core/Data/Chunks/AppChunks/ExeOnly.cs](Nebula.Core/Data/Chunks/AppChunks/ExeOnly.cs)
- [Nebula.Core/Data/Chunks/AppChunks/Extensions.cs](Nebula.Core/Data/Chunks/AppChunks/Extensions.cs)
- [Nebula.Core/Data/Chunks/AppChunks/SerialNumber.cs](Nebula.Core/Data/Chunks/AppChunks/SerialNumber.cs)
- [Nebula.Core/Data/Chunks/ChunkTypes/BoolChunk.cs](Nebula.Core/Data/Chunks/ChunkTypes/BoolChunk.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameter.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameter.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameLayer.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameLayer.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAnimations.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAnimations.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfo.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfo.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectProperties.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectProperties.cs)
- [Nebula.Core/Data/PackageReaders/AGMIPackageData.cs](Nebula.Core/Data/PackageReaders/AGMIPackageData.cs)
- [Nebula.Core/Data/PackageReaders/ANMPackageData.cs](Nebula.Core/Data/PackageReaders/ANMPackageData.cs)
- [Nebula.Core/Memory/BitDict.cs](Nebula.Core/Memory/BitDict.cs)
- [Nebula.Core/Memory/ByteReader.cs](Nebula.Core/Memory/ByteReader.cs)
- [Nebula.Core/Memory/ByteWriter.cs](Nebula.Core/Memory/ByteWriter.cs)
- [Nebula.Core/Memory/Decompressor.cs](Nebula.Core/Memory/Decompressor.cs)
- [Nebula.Core/Memory/Decryption.cs](Nebula.Core/Memory/Decryption.cs)
- [Nebula.Core/Utilities/Enums.cs](Nebula.Core/Utilities/Enums.cs)
- [Nebula.Core/Utilities/Logger.cs](Nebula.Core/Utilities/Logger.cs)
- [Nebula.Core/Utilities/Utilities.cs](Nebula.Core/Utilities/Utilities.cs)

</details>



## Purpose and Scope

The core infrastructure of NebulaFD provides the foundational utilities and interfaces in the `Nebula.Core` namespace that facilitate binary data manipulation, serialization, and cross-platform flag management. These shared utilities ensure consistency across the various format handlers (CCN, MFA, KNP, etc.).

Key components include:
- **Binary I/O System**: `ByteReader` and `ByteWriter` for advanced stream manipulation.
- **BitDict**: A flexible flag management system for bitmask-based data.
- **Memory Utilities**: Decryption and decompression (Zlib, TinyInflate).
- **Logging**: Centralized diagnostic output.
- **Serialization Interfaces**: `IReadable` and `IWritable` for object-level data flow.

---

## Binary I/O System

The binary I/O system extends standard .NET streams to handle the specific requirements of Clickteam Fusion files, such as custom string encodings and platform-specific numeric formats.

### ByteReader

`ByteReader` is the primary class for deserializing binary data. It inherits from `System.IO.BinaryReader`.

**Sources**: [Nebula.Core/Memory/ByteReader.cs:7-12]()

#### Stream Navigation and Inspection
Beyond standard reading, `ByteReader` provides non-destructive inspection (Peeking) and stream management.

| Method | Description | Implementation |
| :--- | :--- | :--- |
| `Peek*()` | Reads a value without advancing position. | Calls `Read*()` then `Skip(-size)`. |
| `Tell()` | Returns current stream position. | Returns `BaseStream.Position`. |
| `Size()` | Returns total stream length. | Returns `BaseStream.Length`. |
| `HasMemory(int)`| Checks if enough bytes remain. | `Size() - Tell() >= size`. |

**Sources**: [Nebula.Core/Memory/ByteReader.cs:13-81]()

#### String Handling (Yuniversal)
Clickteam Fusion formats use a mix of ASCII and UTF-16 (Unicode), often toggled by global flags or local prefixes. `ByteReader` manages this via "Yuniversal" methods.

```mermaid
graph TD
    subgraph "String Logic [ByteReader.cs]"
        A["ReadAutoYuniversal()"] --> B["Read Length (Short)"]
        B --> C{"NebulaCore._yunicode == null?"}
        C -- "Yes" --> D["Auto-detect encoding from null bytes"]
        D --> E{"NebulaCore.Yunicode?"}
        C -- "No" --> E
        E -- "True" --> F["ReadYunicode(len)"]
        E -- "False" --> G["ReadAscii(len)"]
    end
```

- **`ReadAscii`**: Reads 1-byte characters. [Nebula.Core/Memory/ByteReader.cs:99-122]()
- **`ReadYunicode`**: Reads 2-byte characters. [Nebula.Core/Memory/ByteReader.cs:140-159]()
- **`ReadYuniversal`**: Dispatches to ASCII or Unicode based on `NebulaCore.Yunicode`. [Nebula.Core/Memory/ByteReader.cs:195-208]()
- **`Read*Stop`**: Reads until a null terminator OR until the specified length is reached, then seeks to the end of the defined block to maintain alignment. [Nebula.Core/Memory/ByteReader.cs:124-138]()

**Sources**: [Nebula.Core/Memory/ByteReader.cs:177-225]()

#### Platform Specifics
`ByteReader` handles runtime-specific logic, such as the `ReadDouble` override which adjusts for non-Windows platforms.

**Sources**: [Nebula.Core/Memory/ByteReader.cs:92-97]()

---

## Flag Management (BitDict)

Many Clickteam structures use bitmasks for properties. `BitDict` provides a string-indexed interface for these flags, improving code readability.

### BitDict Structure
`BitDict` maps bit positions to descriptive names and allows access via index or key.

```mermaid
classDiagram
    class BitDict {
        +String[] Keys
        +UInt32 Value
        +UInt32 Default
        +GetFlag(string key) bool
        +SetFlag(string key, bool flag)
    }
    class ObjectCommon {
        +BitDict ObjectFlags
        +BitDict NewObjectFlags
        +BitDict PreferenceFlags
    }
    ObjectCommon --> BitDict : uses
```

**Sources**: [Nebula.Core/Memory/BitDict.cs:13-90]()

### Usage in ObjectCommon
In `ObjectCommon.cs`, `BitDict` is used to define object behaviors like `DisplayInFront`, `HasMovements`, and `VisibleAtStart`.

**Sources**: [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:10-56]()

---

## Memory Utilities

### Decryption
NebulaFD supports CCN package decryption. The key is typically generated by combining the Application Name, Copyright, and Editor Filename.

- **`MakeKey`**: Combines strings and initializes the decryption table. [Nebula.Core/Memory/Decryption.cs:37-44]()
- **`TransformChunk`**: Applies an RC4-like XOR transformation to byte arrays. [Nebula.Core/Memory/Decryption.cs:86-101]()
- **Key Generation**: The order of strings used for the key depends on `NebulaCore.Build`. [Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs:21-24]()

**Sources**: [Nebula.Core/Memory/Decryption.cs:1-103]()

### Decompression
The system supports multiple compression schemes:
- **Zlib/Deflate**: Handled via `System.IO.Compression` or `Joveler.Compression.ZLib`. [Nebula.Core/Memory/Decompressor.cs:58-71]()
- **TinyInflate**: A custom implementation used for "Anaconda" (OPF) data blocks. [Nebula.Core/Memory/Decompressor.cs:32-38]()

**Sources**: [Nebula.Core/Memory/Decompressor.cs:12-90]()

---

## Serialization Interfaces

The infrastructure defines a standard flow for reading and writing data chunks through the `Chunk` base class.

### IReadable and IWritable
While not explicitly defined as interfaces in the provided snippets, the `Chunk` base class enforces `ReadCCN`, `ReadMFA`, `WriteCCN`, and `WriteMFA` methods.

### Data Flow Example: Parameter Parsing
The `Parameter` class uses a factory pattern within `ReadCCN` to determine which specific parameter type to instantiate based on a `Code`.

```mermaid
sequenceDiagram
    participant R as ByteReader
    participant P as Parameter
    participant D as ParameterChunk (Specific)
    
    P->>R: ReadShort() (Length)
    P->>R: ReadShort() (Code)
    Note over P: Switch Code (e.g., 1=Object, 24=Color)
    P->>D: New Instance
    P->>D: ReadCCN(reader)
    D->>R: Read specific fields
    P->>R: Seek(endPosition)
```

**Sources**: [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameter.cs:18-56]()

---

## Logging Utility

The `Logger` class provides colored console output using `Spectre.Console` and maintains a session log in the `Logs/` directory.

- **`Log`**: Extension method for objects to log messages with their type name. [Nebula.Core/Utilities/Logger.cs:13-16]()
- **`Save`**: Flushes all session logs to `latest.log` and a timestamped file. [Nebula.Core/Utilities/Logger.cs:43-63]()

**Sources**: [Nebula.Core/Utilities/Logger.cs:1-65]()

---

# Page: Plugin Discovery System

# Plugin Discovery System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.CLI/Program.cs](Nebula.CLI/Program.cs)
- [Nebula.Core/FileReaders/AGMIFileReader.cs](Nebula.Core/FileReaders/AGMIFileReader.cs)
- [Nebula.Core/FileReaders/ANMFileReader.cs](Nebula.Core/FileReaders/ANMFileReader.cs)
- [Nebula.Core/FileReaders/CCNFileReader.cs](Nebula.Core/FileReaders/CCNFileReader.cs)
- [Nebula.Core/FileReaders/EXEFileReader.cs](Nebula.Core/FileReaders/EXEFileReader.cs)
- [Nebula.Core/FileReaders/IFileReader.cs](Nebula.Core/FileReaders/IFileReader.cs)
- [Nebula.Core/FileReaders/IPAFileReader.cs](Nebula.Core/FileReaders/IPAFileReader.cs)
- [Nebula.Core/FileReaders/KNPFileReader.cs](Nebula.Core/FileReaders/KNPFileReader.cs)
- [Nebula.Core/FileReaders/MFAFileReader.cs](Nebula.Core/FileReaders/MFAFileReader.cs)
- [Nebula.Core/FileReaders/OpenFileReader.cs](Nebula.Core/FileReaders/OpenFileReader.cs)
- [Nebula.Tools/GameDumper/AssetDumpers/FontDumper.cs](Nebula.Tools/GameDumper/AssetDumpers/FontDumper.cs)
- [Nebula.Tools/GameDumper/AssetDumpers/IconDumper.cs](Nebula.Tools/GameDumper/AssetDumpers/IconDumper.cs)
- [Nebula.Tools/GameDumper/AssetDumpers/ImageDumper.cs](Nebula.Tools/GameDumper/AssetDumpers/ImageDumper.cs)
- [Nebula.Tools/GameDumper/AssetDumpers/MusicDumper.cs](Nebula.Tools/GameDumper/AssetDumpers/MusicDumper.cs)
- [Nebula.Tools/GameDumper/AssetDumpers/PackDataDumper.cs](Nebula.Tools/GameDumper/AssetDumpers/PackDataDumper.cs)
- [Nebula.Tools/GameDumper/AssetDumpers/SoundDumper.cs](Nebula.Tools/GameDumper/AssetDumpers/SoundDumper.cs)

</details>



## Purpose and Scope

The Plugin Discovery System enables the Nebula CLI to dynamically detect, load, and execute package format handlers (`IFileReader`) and diagnostic/extraction utilities (`INebulaTool`) at runtime. This system leverages .NET reflection to scan assemblies, providing a modular architecture where new formats and tools can be added without modifying the core CLI logic.

This document covers the assembly scanning process, the reflection-based type discovery for readers and tools, and the multi-stage format detection strategy that utilizes file extensions, magic headers, and entry point calculations.

---

## Plugin Discovery Architecture

The discovery system bridges the gap between the static CLI entry point and the dynamic implementations found in `Nebula.Core` and external tool assemblies.

### Code Entity Mapping

```mermaid
graph TD
    subgraph "CLI Space (Nebula.CLI)"
        Program["Program.cs"]
        SelectReader["SelectReader()"]
        SelectTool["SelectTool()"]
        AutoDetect["AutoDetectReader()"]
    end

    subgraph "Core Interface Space (Nebula.Core)"
        IFileReader["IFileReader.cs"]
        ByteReader["ByteReader.cs"]
        NebulaCore["NebulaCore.cs (Global State)"]
    end

    subgraph "Implementation Space (Nebula.Core.FileReaders)"
        CCNReader["CCNFileReader.cs"]
        EXEReader["EXEFileReader.cs"]
        MFAReader["MFAFileReader.cs"]
        APKReader["APKFileReader.cs"]
    end

    subgraph "Tool Space (Nebula.Tools)"
        INebulaTool["INebulaTool.cs"]
        AssetDump["AssetDump.cs"]
        MFAParser["MFAParser.cs"]
    end

    Program -->|Scans Types| IFileReader
    SelectReader -->|Instantiates| CCNReader
    SelectReader -->|Instantiates| EXEReader
    SelectTool -->|Scans Assemblies| INebulaTool
    AutoDetect -->|Extension Match| MFAReader
    NebulaCore -->|Stores| IFileReader
```

**Diagram: Discovery System Component Mapping**

**Sources:** [Nebula.CLI/Program.cs:65-68](), [Nebula.Core/FileReaders/IFileReader.cs:7-17](), [Nebula.CLI/Program.cs:104-145]()

---

## File Reader Discovery and Selection

The CLI identifies valid file readers by scanning the `Nebula.Core` assembly for types that implement the `IFileReader` interface and possess a parameterless constructor.

### Discovery Mechanism
The discovery is performed using LINQ over the assembly types:
1. **Assembly Access**: The system targets the assembly containing `NebulaCore` [Nebula.CLI/Program.cs:65]().
2. **Interface Filtering**: It filters for types implementing `IFileReader` [Nebula.CLI/Program.cs:66]().
3. **Constructor Validation**: It ensures the type has a public parameterless constructor [Nebula.CLI/Program.cs:67]().
4. **Instantiation**: `Activator.CreateInstance(t)` is used to create a temporary instance to retrieve the reader's `Name` property for the UI [Nebula.CLI/Program.cs:68]().

### Auto-Detection Logic
If the user selects "Auto-Detect", the system falls back to `AutoDetectReader()`, which uses a switch-case on the file extension [Nebula.CLI/Program.cs:104-107]().

| Extension | Assigned Reader | Logic / Additional Checks |
|-----------|-----------------|---------------------------|
| `.exe`    | `EXEFileReader` | Scans for installers or Chowdren wrappers [Nebula.CLI/Program.cs:113-119](). |
| `.ccn`    | `CCNFileReader` | Checks for "wwww" (Unpacked) header [Nebula.CLI/Program.cs:110-111](). |
| `.mfa`    | `MFAFileReader` | Standard MFA bank-based reader [Nebula.CLI/Program.cs:120-122](). |
| `.apk`    | `APKFileReader` | Android package traversal [Nebula.CLI/Program.cs:132-134](). |
| `.gam`    | `KNPFileReader` | Checks for accompanying `.img` file [Nebula.CLI/Program.cs:138-140](). |
| `.zip`    | `OpenFileReader`| HTML5/XNA open structures [Nebula.CLI/Program.cs:129-131](). |

**Sources:** [Nebula.CLI/Program.cs:65-90](), [Nebula.CLI/Program.cs:104-145]()

---

## Deep Format Detection (EXE/CCN)

For complex formats like Windows Executables, simple extension checks are insufficient. The `EXEFileReader` and `CCNFileReader` perform internal byte-level validation.

### EXE Entry Point Calculation
The `EXEFileReader` parses the Portable Executable (PE) structure to find the Clickteam Fusion data appended to the end of the file.

```mermaid
sequenceDiagram
    participant CLI as Program.cs
    participant EXE as EXEFileReader
    participant BR as ByteReader
    
    CLI->>EXE: LoadGame(fileReader, path)
    EXE->>EXE: calculateEntryPoint(fileReader)
    EXE->>BR: ReadAscii(2) -- Check "MZ"
    EXE->>BR: Seek(60) -- Get PE Header Offset
    EXE->>BR: Seek(hdrOffset + 6) -- Get Section Count
    loop For Each Section
        EXE->>BR: Read Section Name (e.g. .reloc, .text)
        EXE->>BR: Accumulate sectionStart + sectionSize
    end
    EXE->>BR: Seek(CalculatedPosition)
    Note over EXE, BR: Reader is now at the start of CCN data
```

**Diagram: PE Entry Point Discovery Sequence**

**Key Detection Functions:**
- `CheckUnpacked()`: Inspects the first 4 bytes for the `wwww` signature, setting `NebulaCore.Unpacked = true` if found [Nebula.Core/FileReaders/CCNFileReader.cs:28-32]().
- `calculateEntryPoint()`: Iterates through PE sections to find the end of the executable code, where the `PackData` and `CCNPackage` reside [Nebula.Core/FileReaders/EXEFileReader.cs:131-164]().
- `CheckInstaller()`: Looks for the `wwgT` header at the calculated entry point [Nebula.Core/FileReaders/EXEFileReader.cs:54-62]().

**Sources:** [Nebula.Core/FileReaders/EXEFileReader.cs:131-164](), [Nebula.Core/FileReaders/CCNFileReader.cs:28-32](), [Nebula.Core/FileReaders/EXEFileReader.cs:54-62]()

---

## Tool Discovery and Execution

Tools (implementing `INebulaTool`) are discovered from the `Nebula.Tools` assembly. Unlike readers, tools are designed to operate on the `PackageData` populated by a reader.

### Tool Discovery Flow
1. **Assembly Loading**: The CLI identifies the assembly containing `AssetDump` [Nebula.CLI/Program.cs:194]().
2. **Type Scanning**: It searches for types implementing `INebulaTool` [Nebula.CLI/Program.cs:195]().
3. **Execution**: The selected tool's `Execute()` method is called [Nebula.CLI/Program.cs:220]().

### Asset Dumper Sub-Discovery
The `AssetDump` tool contains its own internal discovery for specific asset types (Images, Sounds, etc.). It uses a `ProgressContext` to track the execution of individual dumpers like `ImageDumper` and `SoundDumper` [Nebula.Tools/GameDumper/AssetDumpers/ImageDumper.cs:13-15](), [Nebula.Tools/GameDumper/AssetDumpers/SoundDumper.cs:11-13]().

**Sources:** [Nebula.CLI/Program.cs:194-220](), [Nebula.Tools/GameDumper/AssetDumpers/ImageDumper.cs:11-39](), [Nebula.Tools/GameDumper/AssetDumpers/SoundDumper.cs:9-25]()

---

## Implementation Summary Table

| Class | Discovery Role | Key Method | Logic |
|-------|----------------|------------|-------|
| `Program` | Orchestrator | `SelectReader` | Reflection scan for `IFileReader` [Nebula.CLI/Program.cs:65](). |
| `EXEFileReader` | Format Handler | `calculateEntryPoint` | PE section math to find CCN data [Nebula.Core/FileReaders/EXEFileReader.cs:131](). |
| `CCNFileReader` | Format Handler | `CheckUnpacked` | Header check for `wwww` [Nebula.Core/FileReaders/CCNFileReader.cs:30](). |
| `OpenFileReader` | Format Handler | `LoadGame` | Zip traversal for `.cc1` and `.png` resources [Nebula.Core/FileReaders/OpenFileReader.cs:28-57](). |
| `IPAFileReader` | Format Handler | `LoadGame` | Extraction of `.cci` from iOS packages [Nebula.Core/FileReaders/IPAFileReader.cs:29-36](). |

**Sources:** [Nebula.CLI/Program.cs:65-90](), [Nebula.Core/FileReaders/EXEFileReader.cs:131-164](), [Nebula.Core/FileReaders/CCNFileReader.cs:28-32](), [Nebula.Core/FileReaders/OpenFileReader.cs:22-70](), [Nebula.Core/FileReaders/IPAFileReader.cs:23-49]()

---

# Page: NebulaCore Global State

# NebulaCore Global State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/AppChunks/MenuBar.cs](Nebula.Core/Data/Chunks/AppChunks/MenuBar.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs](Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameter.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameter.cs)
- [Nebula.Core/Data/PackageReaders/CCNPackageData.cs](Nebula.Core/Data/PackageReaders/CCNPackageData.cs)
- [Nebula.Core/NebulaCore.cs](Nebula.Core/NebulaCore.cs)
- [Nebula.Core/Utilities/Parameters.cs](Nebula.Core/Utilities/Parameters.cs)
- [Nebula.Core/Utilities/Utilities.cs](Nebula.Core/Utilities/Utilities.cs)

</details>



The `NebulaCore` static class serves as the central hub for the decompiler's global state. It maintains the environmental context—such as the target platform, Fusion engine version, and text encoding—required to drive conditional parsing logic across all chunks and asset banks. Because Clickteam Fusion files (CCN/MFA) vary significantly in structure based on their build version and export platform, this global state is populated during the initial header parsing and referenced throughout the entire deserialization process.

## 1. Core State Properties

The `NebulaCore` class encapsulates fields that define the identity of the loaded application. These fields are typically set by the `CCNPackageData.Read` method or specific platform `IFileReader` implementations.

### Platform Flags
These boolean flags identify the original runtime environment of the application. They are used to handle platform-specific data offsets and asset formats (e.g., mobile vs. desktop sound headers).

| Flag | Description |
| :--- | :--- |
| `Windows` | Set if the application is a Windows runtime build [Nebula.Core/NebulaCore.cs:28](). |
| `Android` | Set if the application was extracted from an APK [Nebula.Core/NebulaCore.cs:29](). |
| `iOS` | Set if the application was extracted from an IPA [Nebula.Core/NebulaCore.cs:30](). |
| `Flash` | Set if the application is a SWF-based runtime [Nebula.Core/NebulaCore.cs:32](). |
| `HTML` | Set if the application is an HTML5-based runtime [Nebula.Core/NebulaCore.cs:33](). |
| `MFA` | Set if the source file is an editable MFA project rather than a compiled CCN [Nebula.Core/NebulaCore.cs:31](). |

### Version and Feature Fields
These fields track the specific iteration of the Clickteam Fusion engine used to create the file.

*   **`Fusion`**: A float representing the engine version (e.g., `1.5f`, `2.0f`, `2.5f`) [Nebula.Core/NebulaCore.cs:23]().
*   **`Build`**: The specific build number (e.g., `280`, `293`). This is critical for handling breaking changes in parameter structures [Nebula.Core/NebulaCore.cs:53]().
*   **`Plus`**: Boolean indicating if the application uses "2.5+" features, identified by Chunk ID `8787` [Nebula.Core/NebulaCore.cs:24](), [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:59-60]().
*   **`Seeded`**: Boolean indicating if the application is "Seeded," identified by Chunk ID `32494` [Nebula.Core/NebulaCore.cs:25](), [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:57-58]().
*   **`Unpacked`**: Boolean indicating if the application data is stored in an external `.001` file rather than embedded [Nebula.Core/NebulaCore.cs:26]().

### D3D Runtime Detection
The `D3D` property dynamically calculates the DirectX version used by the application by inspecting flags in the `AppHeader` [Nebula.Core/NebulaCore.cs:34-51]().

Sources: [Nebula.Core/NebulaCore.cs:23-56](), [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:10-81]()

## 2. Text Encoding (Yunicode)

NebulaFD uses a specialized state variable `_yunicode` to determine how strings should be read from the binary stream.

*   **Logic**: If `Yunicode` is true, the system uses UTF-16 (Unicode) parsing; otherwise, it defaults to ASCII [Nebula.Core/Utilities/Utilities.cs:23-27]().
*   **Detection**: During `CCNPackageData.Read`, the system checks the `Header`. If the header is not `"PAME"`, or if `Parameters.ForceUnicode` is enabled, `_yunicode` is set to true [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:43-46]().
*   **Implementation**: The extension method `ReadYuniversal` abstracts this check, allowing chunks to read strings without manually checking the global state every time [Nebula.Core/Utilities/Utilities.cs:23-27]().

Sources: [Nebula.Core/NebulaCore.cs:54-55](), [Nebula.Core/Utilities/Utilities.cs:23-27](), [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:43-46]()

## 3. Global State Initialization Flow

The following diagram illustrates how the `CCNPackageData` reader populates the `NebulaCore` global state during the initial stages of file parsing.

**State Initialization Sequence**
```mermaid
sequenceDiagram
    participant R as ByteReader
    participant PD as CCNPackageData
    participant NC as NebulaCore
    participant P as Parameters

    PD->>R: Read ProductBuild
    R-->>PD: Build Number
    PD->>NC: Set NC.Build = Build
    
    alt Parameters.OverrideRuntimeVersion != -1
        P->>NC: Override NC.Build
    end

    PD->>R: Read RuntimeVersion
    alt RuntimeVersion == 769
        PD->>NC: Set NC.Fusion = 1.5f
    else Build < 280
        PD->>NC: Set NC.Fusion = 2.0f or 2.1f
    end

    PD->>R: Peek ChunkID
    alt ChunkID == 0x2245 (ExtendedHeader)
        PD->>NC: Set Platform Flags (Windows/Android/etc)
    else ChunkID == 8787
        PD->>NC: Set NC.Plus = true
    else ChunkID == 32494
        PD->>NC: Set NC.Seeded = true
    end
```
Sources: [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:10-81](), [Nebula.Core/NebulaCore.cs:23-56]()

## 4. Conditional Parsing Examples

The global state is used to drive branching logic in various parts of the codebase, ensuring that binary data is interpreted correctly for the specific Fusion version or platform.

### Parameter Deserialization
In `Parameter.ReadCCN`, the `NebulaCore.Build` and `NebulaCore.Fusion` values determine which concrete `ParameterChunk` type is instantiated for a given code. For example, Parameter code `26` changed from a `Short` to an `Int` in Build 296 of Fusion 2.5 [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameter.cs:39]().

### Image Bank Handling
The `ImageBank.ReadCCN` method uses platform flags to determine how many bytes to skip or how to read the `ImageCount`. Mobile platforms (Android, iOS) use a `Short` for the count, while desktop platforms use an `Int` [Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs:46-54]().

### Game Type Identification
The `GameType()` method provides a human-readable string representing the current state, combining the Fusion version, platform flags, and feature flags (Plus/Seeded) [Nebula.Core/NebulaCore.cs:66-102]().

**System Mapping: State to Logic**
```mermaid
graph TD
    subgraph "Global State (NebulaCore)"
        NC_Fusion["NC.Fusion"]
        NC_Build["NC.Build"]
        NC_Platform["NC.Android / NC.iOS / NC.Windows"]
        NC_Unicode["NC.Yunicode"]
    end

    subgraph "Conditional Logic Space"
        ParamLogic["Parameter.ReadCCN()"]
        ImageLogic["ImageBank.ReadCCN()"]
        StringLogic["Utilities.ReadYuniversal()"]
    end

    NC_Fusion -->|Version Branching| ParamLogic
    NC_Build -->|Build >= 296| ParamLogic
    NC_Platform -->|Header Offset Logic| ImageLogic
    NC_Unicode -->|Encoding Selection| StringLogic

    style NC_Fusion stroke-width:2px
    style NC_Build stroke-width:2px
    style NC_Platform stroke-width:2px
    style NC_Unicode stroke-width:2px
```
Sources: [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameter.cs:23-51](), [Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs:46-65](), [Nebula.Core/Utilities/Utilities.cs:23-27]()

## 5. User Configuration Overrides

The `Parameters` class (loaded from `config.json`) allows users to manually influence the global state if auto-detection fails or if specific behavior is desired.

| Parameter Property | Global State Impact |
| :--- | :--- |
| `ForceUnicode` | Forces `NebulaCore._yunicode` to `true` [Nebula.Core/Utilities/Parameters.cs:66](). |
| `OverrideRuntimeVersion` | Overwrites `NebulaCore.Build` immediately after reading it from the header [Nebula.Core/Utilities/Parameters.cs:68](). |
| `IgnoreHeader` | Prevents the `Header` string from influencing the `Yunicode` state [Nebula.Core/Utilities/Parameters.cs:67](). |

Sources: [Nebula.Core/Utilities/Parameters.cs:56-74](), [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:25-47]()

---

# Page: Package Formats

# Package Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs](Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs)
- [Nebula.Core/Data/Chunks/Chunk.cs](Nebula.Core/Data/Chunks/Chunk.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs)
- [Nebula.Core/Data/PackageData.cs](Nebula.Core/Data/PackageData.cs)
- [Nebula.Core/Data/PackageReaders/CCNPackageData.cs](Nebula.Core/Data/PackageReaders/CCNPackageData.cs)
- [Nebula.Core/Data/PackageReaders/KNPPackageData.cs](Nebula.Core/Data/PackageReaders/KNPPackageData.cs)
- [Nebula.Core/Data/PackageReaders/MFAPackageData.cs](Nebula.Core/Data/PackageReaders/MFAPackageData.cs)
- [Nebula.Core/Utilities/Parameters.cs](Nebula.Core/Utilities/Parameters.cs)

</details>



This document provides a high-level overview of the supported package formats in NebulaFD. NebulaFD is designed to handle multiple iterations of Clickteam engine files, ranging from legacy Klik & Play titles to modern Clickteam Fusion 2.5+ projects. The system distinguishes between **chunk-based** formats (used in compiled runtimes) and **bank-based** formats (used in editor source files).

For detailed information about specific formats, see the following child pages:
- [CTF25 CCN Format](#4.1) — Compiled applications and executables.
- [CTF25 MFA Format](#4.2) — Project source files (Edit-time).
- [Other Package Formats](#4.3) — Legacy KNP (.gam/.img), ANM, and AGMI formats.

---

## Format Overview

NebulaFD identifies formats primarily through header signatures and internal structure. All format readers populate a common `PackageData` base class to ensure compatibility with the tool pipeline.

| Format | Header Signature | Structure Type | Primary Use Case |
|--------|-----------------|----------------|------------------|
| **CTF25.CCN** | `PAMU` / `PAME` | Chunk-based | Compiled applications, executables |
| **CTF25.MFA** | `MFU2` | Bank-based | Project source files (.mfa) |
| **KNP** | `GAM` | Offset-based | Klik & Play / Games Factory 1.x |

**Sources:** [Nebula.Core/Data/PackageData.cs:24-29](), [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:16-17](), [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:30-33](), [Nebula.Core/Data/PackageReaders/KNPPackageData.cs:42-42]()

---

## PackageData Base Class

All format readers (implementations of `PackageData`) are responsible for populating a standardized set of asset banks and application metadata. This abstraction allows tools like the `AssetDumper` to function regardless of the source file format.

```csharp
public abstract class PackageData
{
    public AppHeader AppHeader = new();                 // 0x2223
    public ImageBank ImageBank = new();                 // 0x6666
    public SoundBank SoundBank = new();                 // 0x6668
    public List<Frame> Frames = new();                  // 0x3333
    public abstract void Read(ByteReader reader);
}
```

**Sources:** [Nebula.Core/Data/PackageData.cs:19-74]()

---

## Architectural Comparison

The codebase handles two fundamentally different ways of organizing binary data:

### 1. Chunk-Based Architecture (CCN)
Used by the `CCNPackageData` reader. This format consists of a stream of self-describing blocks. Each block has a `ChunkID`, a `Size`, and a `Flag` (indicating encryption or compression). The parser uses a `ChunkJumpTable` to instantiate the correct class for each ID.

```mermaid
graph TD
    subgraph CCN_Parsing ["CCN Chunk Streaming"]
        CCN_Start["Read Header (PAMU)"]
        CCN_Loop["While HasMemory(8)"]
        CCN_Init["Chunk.InitChunk(reader)"]
        CCN_Decrypt["Decryption.TransformChunk()"]
        CCN_Route["ChunkJumpTable(ID)"]
        CCN_Read["chunk.ReadCCN()"]
        
        CCN_Start --> CCN_Loop
        CCN_Loop --> CCN_Init
        CCN_Init --> CCN_Decrypt
        CCN_Decrypt --> CCN_Route
        CCN_Route --> CCN_Read
        CCN_Read --> CCN_Loop
    end
```
**Sources:** [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:52-79](), [Nebula.Core/Data/Chunks/Chunk.cs:23-76]()

### 2. Bank-Based Architecture (MFA)
Used by the `MFAPackageData` reader. Unlike CCN, the MFA format is sequential and deterministic. It reads specific "Banks" (Images, Sounds, Fonts) in a hardcoded order before reaching frame and object data.

```mermaid
graph TD
    subgraph MFA_Parsing ["MFA Sequential Banks"]
        MFA_Start["Read Header (MFU2)"]
        MFA_Fonts["FontBank.ReadMFA()"]
        MFA_Sounds["SoundBank.ReadMFA()"]
        MFA_Icons["IconBank.ReadMFA()"]
        MFA_Images["ImageBank.ReadMFA()"]
        MFA_Frames["Frame.ReadMFA() loop"]
        
        MFA_Start --> MFA_Fonts
        MFA_Fonts --> MFA_Sounds
        MFA_Sounds --> MFA_Icons
        MFA_Icons --> MFA_Images
        MFA_Images --> MFA_Frames
    end
```
**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:27-142]()

---

## Format Detection Logic

The system detects the appropriate reader by inspecting the first few bytes of the stream and checking for nested containers (like Windows EXEs or Packed archives).

| Signature | Detection Result | Logic |
|-----------|------------------|-------|
| `MZ` | Executable | Calls `SkipEXEHeader()` to find embedded data. |
| `wwww` | Packed Data | Calls `SkipPackData()` to reach the inner CCN. |
| `PAMU` | CCN (Unicode) | Sets `NebulaCore._yunicode = true`. |
| `PAME` | CCN (Non-Unicode)| Sets `NebulaCore._yunicode = false`. |
| `MFU2` | MFA Project | Sets `NebulaCore.MFA = true`. |

**Sources:** [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:43-46](), [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:30-32]()

---

## Configuration & Overrides

The parsing behavior for all formats can be modified via `config.json`, which is managed by the `Parameters` class. This allows developers to skip heavy assets or force specific encoding modes during research.

| Parameter | Code Symbol | Purpose |
|-----------|-------------|---------|
| `ignore_images` | `DontIncludeImages` | Skips image bank parsing to save memory. |
| `force_unicode` | `ForceUnicode` | Overrides header detection for text encoding. |
| `override_runtime_version` | `OverrideRuntimeVersion` | Forces a specific build number for conditional logic. |
| `dump_all_chunks` | `DumpAllChunks` | Saves every raw chunk to disk for hex analysis. |

**Sources:** [Nebula.Core/Utilities/Parameters.cs:8-43](), [Nebula.Core/Data/Chunks/Chunk.cs:62-68]()

---

## Legacy and Other Formats

NebulaFD also provides limited support for legacy formats through the `KNPPackageData` reader. This reader handles multi-file games (e.g., `.gam` + `.img` + `.snd`) by sequentially loading each component into the standard `PackageData` banks.

- **KNP (.gam)**: Contains application metadata and frame structures.
- **KNP (.img)**: Contains the image bank with legacy RLE compression.
- **AGMI**: Temporary internal format headers encountered during certain unpacking phases.

**Sources:** [Nebula.Core/Data/PackageReaders/KNPPackageData.cs:26-35](), [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:59-59]()

---

# Page: CTF25 CCN Format

# CTF25 CCN Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs](Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs)
- [Nebula.Core/Data/Chunks/AppChunks/EngineVer.cs](Nebula.Core/Data/Chunks/AppChunks/EngineVer.cs)
- [Nebula.Core/Data/Chunks/AppChunks/Extension.cs](Nebula.Core/Data/Chunks/AppChunks/Extension.cs)
- [Nebula.Core/Data/Chunks/AppChunks/ExtensionsMini.cs](Nebula.Core/Data/Chunks/AppChunks/ExtensionsMini.cs)
- [Nebula.Core/Data/Chunks/AppChunks/SerialNumber.cs](Nebula.Core/Data/Chunks/AppChunks/SerialNumber.cs)
- [Nebula.Core/Data/Chunks/ChunkList.cs](Nebula.Core/Data/Chunks/ChunkList.cs)
- [Nebula.Core/Data/PackageReaders/CCNPackageData.cs](Nebula.Core/Data/PackageReaders/CCNPackageData.cs)
- [Nebula.Core/Memory/Decryption.cs](Nebula.Core/Memory/Decryption.cs)
- [Nebula.Core/Utilities/Parameters.cs](Nebula.Core/Utilities/Parameters.cs)

</details>



The CTF25 CCN format is a chunk-based binary file format used by Clickteam Fusion 2.5 to store compiled applications and game projects. This format organizes data into a sequential stream of typed chunks, each containing specific elements such as frames, objects, animations, and extension data. The CCN format supports multiple container types (standalone, EXE-embedded, and packed) and includes a decryption system for protected content.

This page provides an overview of the CCN format structure, parsing implementation, and validation logic. For detailed information about specific chunk types, see [Chunk System](#4.1.2), [Frame Chunks](#4.1.3), and [Object Chunks](#4.1.4). For parsing workflow details, see [Package Structure and Parsing](#4.1.1).

**Sources:** [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:1-83](), [Nebula.Core/Data/Chunks/ChunkList.cs:1-131]()

---

## Format Overview

The CCN format consists of three layers: container detection, header validation, and chunk streaming. The format supports three container types that wrap the core CCN data:

| Container Type | Magic Header | Description | File Reader Logic |
|----------------|--------------|-------------|-------------------|
| Standalone CCN | `PAMU` / `PAME` | Direct CCN file without wrapper | `CCNPackageData.Read()` |
| Packed CCN | `wwwwI‡G` | CCN with custom pack header | `EXEFileReader.SkipPackData()` |
| EXE-embedded | `MZ` | CCN embedded in Windows executable | `EXEFileReader.SkipEXEHeader()` |

The core CCN structure begins with a `PAMU` (or `PAME` for non-Unicode) header followed by version metadata and a stream of typed chunks terminated by a `LAST` (0x7F7F) chunk marker.

**Sources:** [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:16-64](), [Nebula.Core/Data/Chunks/ChunkList.cs:128-128]()

---

## File Structure

```mermaid
graph TB
    File["File Start"]
    
    File --> ContainerCheck{"Container Type?"}
    
    ContainerCheck -->|"MZ"| EXEHeader["PE/EXE Header<br/>(EXEFileReader)"]
    ContainerCheck -->|"wwww"| PackHeader["Pack Header<br/>(wwwwI‡G)"]
    ContainerCheck -->|"PAMU/PAME"| CCNHeader["CCN Header"]
    
    EXEHeader --> PackCheck{"Packed?"}
    PackCheck -->|"Yes"| PackHeader
    PackCheck -->|"No"| CCNHeader
    PackHeader --> CCNHeader
    
    CCNHeader --> PAMUMagic["Magic: 'PAMU' or 'PAME' (4 bytes)"]
    PAMUMagic --> RuntimeVer["Runtime Version (2 bytes)<br/>Runtime Subversion (2 bytes)"]
    RuntimeVer --> ProductVer["Product Version (4 bytes)<br/>Product Build (4 bytes)"]
    
    ProductVer --> ChunkLoop["CCNPackageData.Read Loop"]
    
    ChunkLoop --> ChunkInit["Chunk.InitChunk(reader)<br/>ID (2 bytes)<br/>Size (4 bytes)"]
    ChunkInit --> ChunkRead["Chunk.ReadCCN(chunkReader)"]
    ChunkRead --> NextCheck{"ChunkID == 0x7F7F?"}
    NextCheck -->|"No"| ChunkLoop
    NextCheck -->|"Yes (LAST)"| End["End of File"]
    
    style CCNHeader fill:#f0f0f0
    style ChunkLoop fill:#e8e8e8
```

**Diagram: CCN File Format Structure**

The file structure shows the three-layer architecture: container wrapping (handled by FileReaders), CCN header validation, and chunk streaming (handled by `CCNPackageData`).

**Sources:** [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:16-79](), [Nebula.Core/Data/Chunks/ChunkList.cs:128-128]()

---

## PackageData Architecture

The `CCNPackageData` class serves as the primary parser for CCN format files. It inherits from `PackageData` and implements the `Read` method to process the binary stream.

```mermaid
graph TB
    PackageData["PackageData<br/>(Base Class)"]
    CCNPackageData["CCNPackageData<br/>(Main Parser)"]
    
    PackageData --> Fields["Fields:<br/>Frames: List&lt;Frame&gt;<br/>AppName: string<br/>EditorFilename: string"]
    
    CCNPackageData --|> PackageData
    
    CCNPackageData --> ReadMethod["Read(ByteReader reader)"]
    ReadMethod --> HeaderProc["Header Parsing<br/>(RuntimeVersion, Build)"]
    ReadMethod --> UnicodeDetect["Unicode Detection<br/>(Header != 'PAME')"]
    ReadMethod --> ChunkLoop["Chunk Loop<br/>(Chunk.InitChunk)"]
    
    ChunkLoop --> ChunkDispatch["ChunkList.ChunkJumpTable"]
    
    style CCNPackageData fill:#f0f0f0
```

**Diagram: CCNPackageData Logic Flow**

The `CCNPackageData` class provides chunk storage through its base class and implements Fusion-specific version detection logic.

**Sources:** [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:8-82](), [Nebula.Core/Data/Chunks/ChunkList.cs:15-130]()

---

## Parsing Flow and Version Detection

The parsing process identifies the Fusion version and build, which drives conditional logic throughout the codebase:

1.  **Header Check**: Reads the 4-byte magic. `PAME` indicates a non-Unicode (older) application, while `PAMU` is the standard Unicode header [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:16-17](), [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:45-46]().
2.  **Version Extraction**: Reads `RuntimeVersion`, `ProductVersion`, and `ProductBuild` [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:19-22]().
3.  **Fusion Detection**: 
    *   `RuntimeVersion == 769` identifies Fusion 1.5 [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:31-41]().
    *   Builds `< 280` are treated as Fusion 2.0 or 2.1 [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:33-34]().
4.  **Parameter Overrides**: The `Parameters` system allows users to force Unicode or override the runtime version via `config.json` [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:25-29](), [Nebula.Core/Utilities/Parameters.cs:28-33]().

**Sources:** [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:16-47](), [Nebula.Core/Utilities/Parameters.cs:66-68]()

---

## Chunk System

CCN files are a sequence of chunks. Each chunk has a 2-byte ID and a 4-byte size (after the ID and flags). The `ChunkList.ChunkJumpTable` maps these IDs to specific class implementations.

*   **App Chunks**: Metadata like `AppName` (0x2224), `Author` (0x2225), and `EngineVer` (0x224F).
*   **Bank Chunks**: Offsets and data for assets, such as `ImageBank` (0x6666) and `SoundBank` (0x6668).
*   **Frame Chunks**: Container for frame data (0x3333) and its components like `FrameHeader` (0x3334).

For a complete list of chunk IDs and their associated classes, see [Chunk System](#4.1.2).

**Sources:** [Nebula.Core/Data/Chunks/ChunkList.cs:17-129](), [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:52-79]()

---

## Decryption and Key Generation

Clickteam Fusion uses a custom decryption algorithm (Mode 3) for chunks. The decryption key is generated from application metadata.

1.  **Trigger**: Key generation is typically triggered when the `EditorFilename` chunk (0x222E) is read [Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs:14-25]().
2.  **Key Components**: The key is built from `AppName`, `Copyright`, and `EditorFilename` [Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs:22-24]().
3.  **Build Dependency**: 
    *   Builds `> 285` use the order: `AppName` + `Copyright` + `EditorFilename`.
    *   Older builds use the order: `EditorFilename` + `AppName` + `Copyright`.
4.  **Implementation**: The `Decryption` class handles the combined key creation and RC4-like table initialization [Nebula.Core/Memory/Decryption.cs:3-102]().

**Sources:** [Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs:14-28](), [Nebula.Core/Memory/Decryption.cs:37-44](), [Nebula.Core/Data/Chunks/AppChunks/EngineVer.cs:29-39]()

---

## Configuration and Parameters

The parsing behavior can be modified via `config.json`, which is managed by the `Parameters` class. This allows for selective parsing to improve speed or bypass corrupt data.

*   **Selective Loading**: `ignore_images`, `ignore_sounds`, `ignore_events`, etc. [Nebula.Core/Utilities/Parameters.cs:8-23]().
*   **Debug Dumping**: `dump_unk_chunks` and `dump_all_chunks` for format analysis [Nebula.Core/Utilities/Parameters.cs:24-27]().
*   **Compatibility**: `force_unicode` and `override_runtime_version` to handle non-standard or obfuscated headers [Nebula.Core/Utilities/Parameters.cs:28-33]().

**Sources:** [Nebula.Core/Utilities/Parameters.cs:5-74](), [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:25-47]()

---

## Related Pages
- [Package Structure and Parsing](#4.1.1)
- [Chunk System](#4.1.2)
- [Frame Chunks](#4.1.3)
- [Object Chunks](#4.1.4)

---

# Page: Package Structure and Parsing

# Package Structure and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/AppChunks/About.cs](Nebula.Core/Data/Chunks/AppChunks/About.cs)
- [Nebula.Core/Data/Chunks/AppChunks/AppCodePage.cs](Nebula.Core/Data/Chunks/AppChunks/AppCodePage.cs)
- [Nebula.Core/Data/Chunks/AppChunks/AppName.cs](Nebula.Core/Data/Chunks/AppChunks/AppName.cs)
- [Nebula.Core/Data/Chunks/AppChunks/Author.cs](Nebula.Core/Data/Chunks/AppChunks/Author.cs)
- [Nebula.Core/Data/Chunks/AppChunks/Copyright.cs](Nebula.Core/Data/Chunks/AppChunks/Copyright.cs)
- [Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs](Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs)
- [Nebula.Core/Data/Chunks/AppChunks/EngineVer.cs](Nebula.Core/Data/Chunks/AppChunks/EngineVer.cs)
- [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs](Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs)
- [Nebula.Core/Data/Chunks/AppChunks/ExtensionsPath.cs](Nebula.Core/Data/Chunks/AppChunks/ExtensionsPath.cs)
- [Nebula.Core/Data/Chunks/AppChunks/HelpFile.cs](Nebula.Core/Data/Chunks/AppChunks/HelpFile.cs)
- [Nebula.Core/Data/Chunks/AppChunks/SerialNumber.cs](Nebula.Core/Data/Chunks/AppChunks/SerialNumber.cs)
- [Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontBank.cs](Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontBank.cs)
- [Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontInfo.cs](Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontInfo.cs)
- [Nebula.Core/Data/PackageReaders/CCNPackageData.cs](Nebula.Core/Data/PackageReaders/CCNPackageData.cs)
- [Nebula.Core/Memory/Decryption.cs](Nebula.Core/Memory/Decryption.cs)
- [Nebula.Core/Utilities/Parameters.cs](Nebula.Core/Utilities/Parameters.cs)

</details>



## Purpose and Scope

This document describes the CCN package format validation, parsing initialization, and chunk streaming architecture in the `CTF25.CCN` handler. It covers the detection of CCN files (including those embedded in EXE containers or wrapped with pack data), header validation, version requirements (Runtime 770, Build >= 280), the main chunk reading loop, and decryption key generation.

For details on the chunk type system and individual chunk implementations, see [Chunk System](). For frame-specific and object-specific chunk structures, see [Frame Chunks]() and [Object Chunks]().

---

## Parameters Configuration

The parsing behavior is driven by the `Parameters` class, which loads settings from `config.json`. These flags allow for selective parsing to optimize performance or handle specific edge cases.

### Global Configuration Flags
| Flag | Code Property | Description |
| :--- | :--- | :--- |
| `ignore_images` | `DontIncludeImages` | Skips image data reading. [Nebula.Core/Utilities/Parameters.cs:56-56]() |
| `ignore_fonts` | `DontIncludeFonts` | Skips font data reading. [Nebula.Core/Utilities/Parameters.cs:57-57]() |
| `ignore_sounds` | `DontIncludeSounds` | Skips sound data reading. [Nebula.Core/Utilities/Parameters.cs:58-58]() |
| `ignore_events` | `DontIncludeEvents` | Skips event parsing. [Nebula.Core/Utilities/Parameters.cs:60-60]() |
| `force_unicode` | `ForceUnicode` | Forces UTF-16LE string reading. [Nebula.Core/Utilities/Parameters.cs:66-66]() |
| `override_runtime_version` | `OverrideRuntimeVersion` | Forces a specific build version. [Nebula.Core/Utilities/Parameters.cs:68-68]() |

**Sources**: [Nebula.Core/Utilities/Parameters.cs:7-74]()

---

## Format Detection and Validation

The `CCNPackageData` class handles the core parsing of the CCN structure. Before chunk streaming begins, it validates the `PAMU` header and initializes the global `NebulaCore` state.

### PAMU Header Structure
The CCN format begins with a fixed-size header containing versioning metadata.

| Offset | Size | Field | Description |
| :--- | :--- | :--- | :--- |
| 0 | 4 bytes | `Header` | ASCII "PAMU" or "PAME" (Unicode indicator). [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:16-16]() |
| 4 | 2 bytes | `RuntimeVersion` | Expected to be 770 for Fusion 2.5. [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:19-19]() |
| 6 | 2 bytes | `RuntimeSubversion` | Subversion identifier. [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:20-20]() |
| 8 | 4 bytes | `ProductVersion` | Version major (e.g., 1 for Fusion 2.0). [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:21-21]() |
| 12 | 4 bytes | `ProductBuild` | The specific build number (e.g., 295). [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:22-22]() |

### Version Logic and Platform Detection
The parser adjusts the `NebulaCore` global state based on header values and specific chunks encountered during the loop.

```mermaid
flowchart TD
    Start["Read(ByteReader)"] --> ReadHeader["Read Header, Versions, Build"]
    ReadHeader --> OverrideCheck{"OverrideRuntimeVersion != -1?"}
    OverrideCheck -- Yes --> SetOverride["NebulaCore.Build = Parameters.OverrideRuntimeVersion"]
    OverrideCheck -- No --> SetBuild["NebulaCore.Build = ProductBuild"]
    
    SetBuild --> FusionCheck{"RuntimeVersion != 769?"}
    FusionCheck -- No --> F15["NebulaCore.Fusion = 1.5f"]
    FusionCheck -- Yes --> BuildCheck{"Build < 280?"}
    BuildCheck -- Yes --> F20["NebulaCore.Fusion = 2.0f + (ProductVersion == 1 ? 0.1f : 0)"]
    
    SetOverride --> UnicodeCheck{"Parameters.ForceUnicode?"}
    F15 --> UnicodeCheck
    F20 --> UnicodeCheck
    
    UnicodeCheck -- Yes --> SetUni["NebulaCore._yunicode = true"]
    UnicodeCheck -- No --> HeaderUni["NebulaCore._yunicode = (Header != 'PAME')"]
    
    SetUni --> Loop["Chunk Reading Loop"]
    HeaderUni --> Loop
```
**Sources**: [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:12-47]()

---

## Chunk Reading Loop

The parser iterates through the file using `Chunk.InitChunk(reader)` to identify chunk boundaries and `ReadCCN(chunkReader)` to process internal data.

### Implementation Flow
1. **Header Identification**: Reads the first 8 bytes of a chunk (ID and Size). [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:54-54]()
2. **State Updates**:
    - `ChunkID == 32494`: Sets `NebulaCore.Seeded = true`. [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:57-58]()
    - `ChunkID == 8787`: Sets `NebulaCore.Plus = true`. [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:59-60]()
    - `ChunkID == 0x2245`: Encountered `ExtendedHeader`, sets platform flags. [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:61-62]()
3. **Termination**: The loop ends when `0x7F7F` (Last Chunk) is reached and followed by null bytes. [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:63-64]()

### Platform Detection (`ExtendedHeader`)
The `ExtendedHeader` chunk ([Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs:7-131]()) defines the target platform via `BuildType`:

| BuildType | Platform Flag |
| :--- | :--- |
| 0, 1, 2 | `NebulaCore.Windows = true` |
| 10 | `NebulaCore.Flash = true` |
| 12, 20, 34 | `NebulaCore.Android = true` |
| 13, 14, 15 | `NebulaCore.iOS = true` |
| 27, 28 | `NebulaCore.HTML = true` |
| >= 70 | `NebulaCore.Fusion = 3.0f` (Modern Consoles) |

**Sources**: [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs:70-105]()

---

## Decryption and Key Generation

CCN files utilize a custom decryption scheme for protected chunks. The key is derived from application metadata.

### Key Components
The key is generated by concatenating `AppName`, `Copyright`, and `EditorFilename`. The order of concatenation depends on the build version:

*   **Build > 285**: `AppName` + `Copyright` + `EditorFilename`. [Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs:21-22]()
*   **Build <= 285**: `EditorFilename` + `AppName` + `Copyright`. [Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs:23-24]()

### Key Generation Flow
```mermaid
sequenceDiagram
    participant EF as EditorFilename Chunk
    participant EV as EngineVer Chunk
    participant D as Decryption.MakeKey
    
    EF->>EF: Read String Value
    EF->>D: MakeKey(AppName, Copyright, EditorFilename)
    Note over D: Initializes Decryption Table
    
    EV->>EV: Read Version
    alt Version mismatch and not overridden
        EV->>EV: Revert NebulaCore.Build to EngineVersion
        EV->>D: Regenerate Key (MakeKey)
    end
```
**Sources**: [Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs:14-28](), [Nebula.Core/Data/Chunks/AppChunks/EngineVer.cs:29-39]()

### Decryption Logic (`DecodeMode3`)
Mode 3 chunks are transformed using the generated table before decompression. If the `ChunkID` is odd and the build is `> 285`, a XOR transformation is applied to the first byte:
`rawData[0] ^= (byte)((chunkId & 0xFF) ^ (chunkId >> 0x8))`.

**Sources**: [Nebula.Core/Memory/Decryption.cs:46-64]()

---

## Data Flow: From File to PackageData

The following diagram illustrates how the raw binary data is mapped to the `PackageData` object model through specific chunk classes.

```mermaid
flowchart LR
    subgraph "Binary Stream"
        B1["PAMU Header"]
        B2["Chunk 0x2229 (AppName)"]
        B3["Chunk 0x222E (EditorFilename)"]
        B4["Chunk 0x2245 (ExtendedHeader)"]
    end

    subgraph "Code Entities"
        CPD["CCNPackageData"]
        AN["AppName Chunk"]
        EF["EditorFilename Chunk"]
        EH["ExtendedHeader Chunk"]
        NC["NebulaCore (Static State)"]
    end

    B1 -->|Read| CPD
    B2 -->|ReadCCN| AN
    B3 -->|ReadCCN| EF
    B4 -->|ReadCCN| EH

    AN -->|Sets| CPD
    EF -->|Triggers| DK["Decryption.MakeKey"]
    EH -->|Sets| NC
    
    style CPD fill:#f9f9f9,stroke:#333,stroke-width:2px
    style NC fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources**: [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:8-82](), [Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs:14-28](), [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs:66-114]()

---

# Page: Chunk System

# Chunk System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs](Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs)
- [Nebula.Core/Data/Chunks/AppChunks/ExeOnly.cs](Nebula.Core/Data/Chunks/AppChunks/ExeOnly.cs)
- [Nebula.Core/Data/Chunks/AppChunks/Extension.cs](Nebula.Core/Data/Chunks/AppChunks/Extension.cs)
- [Nebula.Core/Data/Chunks/AppChunks/ExtensionsMini.cs](Nebula.Core/Data/Chunks/AppChunks/ExtensionsMini.cs)
- [Nebula.Core/Data/Chunks/Chunk.cs](Nebula.Core/Data/Chunks/Chunk.cs)
- [Nebula.Core/Data/Chunks/ChunkList.cs](Nebula.Core/Data/Chunks/ChunkList.cs)
- [Nebula.Core/Data/Chunks/ChunkTypes/BoolChunk.cs](Nebula.Core/Data/Chunks/ChunkTypes/BoolChunk.cs)
- [Nebula.Core/Data/Chunks/ChunkTypes/DataChunk.cs](Nebula.Core/Data/Chunks/ChunkTypes/DataChunk.cs)
- [Nebula.Core/Data/Chunks/ChunkTypes/IntChunk.cs](Nebula.Core/Data/Chunks/ChunkTypes/IntChunk.cs)
- [Nebula.Core/Data/Chunks/ChunkTypes/StringChunk.cs](Nebula.Core/Data/Chunks/ChunkTypes/StringChunk.cs)
- [Nebula.Core/Data/Chunks/ChunkTypes/UnknownChunk.cs](Nebula.Core/Data/Chunks/ChunkTypes/UnknownChunk.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs)
- [Nebula.Core/Memory/ByteWriter.cs](Nebula.Core/Memory/ByteWriter.cs)

</details>



## Purpose and Scope

The Chunk System provides the fundamental architecture for parsing and serializing data in Clickteam Fusion 2.5 formats. It defines a base infrastructure where all data structures (chunks) extend from a base `Chunk` class, use the `ChunkList` routing table for type identification, and implement standardized read/write methods for both CCN (runtime) and MFA (editor) formats.

This system handles the complexities of chunk-based file formats, including header validation, size tracking, data decompression (Zlib/OPF), and decryption (Mode 2/3).

---

## Architecture Overview

The chunk system implements a routing and serialization architecture that separates metadata management from type-specific logic.

**Chunk Architecture and Data Flow**

```mermaid
graph TB
    subgraph "Registry & Routing"
        CL["ChunkList / MFAChunkList<br/>ChunkJumpTable (Dictionary)"]
    end
    
    subgraph "Base Infrastructure"
        BC["Chunk (Abstract Base Class)<br/>ChunkID, ChunkSize, ChunkData"]
        BC -->|Method| IC["InitChunk / InitMFAChunk<br/>(Factory Methods)"]
        BC -->|Abstract| RS["ReadCCN / ReadMFA<br/>WriteCCN / WriteMFA"]
    end
    
    subgraph "Concrete Implementations"
        SC["Simple Chunks<br/>BoolChunk, IntChunk,<br/>StringChunk, DataChunk"]
        CC["Complex Chunks<br/>AppHeader, Frame,<br/>Extension, ObjectCommon"]
    end
    
    IC -->|Look up ID| CL
    CL -->|Instantiate| BC
    BC -->|Extended by| SC
    BC -->|Extended by| CC
```

**Sources:** [Nebula.Core/Data/Chunks/Chunk.cs:11-22](), [Nebula.Core/Data/Chunks/ChunkList.cs:15-17](), [Nebula.Core/Data/Chunks/ChunkTypes/BoolChunk.cs:5-6]()

---

## Chunk Base Class

`Chunk` is the abstract base class for all data blocks in the system. It manages the physical properties of a chunk (ID, flags, size) and provides the factory logic to handle decompression and decryption before passing data to concrete implementations.

### Class Structure

| Member | Type | Purpose |
|--------|------|---------|
| `ChunkID` | `short` | The unique identifier for the chunk type (e.g., `0x2223` for AppHeader). |
| `ChunkSize` | `int` | The size of the chunk data in the file. |
| `ChunkFlag` | `int` | Flags indicating compression or encryption status. |
| `ChunkData` | `byte[]` | The raw (or processed) byte array containing the chunk payload. |
| `InitChunk` | `static` | Factory method for CCN chunks; handles decryption and decompression. |
| `InitMFAChunk` | `static` | Factory method for MFA chunks. |

**Sources:** [Nebula.Core/Data/Chunks/Chunk.cs:16-21](), [Nebula.Core/Data/Chunks/Chunk.cs:23-24](), [Nebula.Core/Data/Chunks/Chunk.cs:78-79]()

### Initialization and Data Processing

When `InitChunk` is called, it performs the following lifecycle for a CCN chunk:

1. **Header Reading**: Reads the ID (2 bytes), Flag (2 bytes), and Size (4 bytes) [Nebula.Core/Data/Chunks/Chunk.cs:25-27]().
2. **Data Extraction**: Reads the raw bytes into a buffer [Nebula.Core/Data/Chunks/Chunk.cs:30]().
3. **Flag-Based Transformation**:
    - **Flag 0**: Raw data [Nebula.Core/Data/Chunks/Chunk.cs:38-40]().
    - **Flag 1 (Compression)**: Decompresses using `Decompressor.Decompress` (Zlib) or `Decompressor.DecompressOPF` depending on Fusion version [Nebula.Core/Data/Chunks/Chunk.cs:41-46]().
    - **Flag 2 (Encryption)**: Decrypts using `Decryption.TransformChunk` [Nebula.Core/Data/Chunks/Chunk.cs:47-50]().
    - **Flag 3 (Mode 3)**: Decodes using `Decryption.DecodeMode3` [Nebula.Core/Data/Chunks/Chunk.cs:51-53]().
4. **Routing**: Calls `ChunkJumpTable(id)` to instantiate the correct class [Nebula.Core/Data/Chunks/Chunk.cs:57]().

**Sources:** [Nebula.Core/Data/Chunks/Chunk.cs:23-61]()

---

## ChunkList Routing

The `ChunkList` class contains the `ChunkJumpTable`, a dictionary mapping `short` IDs to the `Type` of the concrete class that handles them.

**Code Entity Mapping: Chunk IDs to Classes**

```mermaid
map
    "0x2223" : "AppHeader"
    "0x2224" : "AppName"
    "0x2229" : "FrameItems"
    "0x224F" : "EngineVer"
    "0x3333" : "Frame"
    "0x4446" : "ObjectCommon"
    "0x6666" : "ImageBank"
    "0x7F7F" : "Last"
```

**Sources:** [Nebula.Core/Data/Chunks/ChunkList.cs:17-129]()

---

## Serialization Methods

Every chunk implementation must override four core methods to handle the two supported formats:

- `ReadCCN(ByteReader reader, params object[] extraInfo)`: Deserializes runtime format data [Nebula.Core/Data/Chunks/Chunk.cs:140]().
- `WriteCCN(ByteWriter writer, params object[] extraInfo)`: Serializes into runtime format [Nebula.Core/Data/Chunks/Chunk.cs:141]().
- `ReadMFA(ByteReader reader, params object[] extraInfo)`: Deserializes editor format data [Nebula.Core/Data/Chunks/Chunk.cs:142]().
- `WriteMFA(ByteWriter writer, params object[] extraInfo)`: Serializes into editor format [Nebula.Core/Data/Chunks/Chunk.cs:143]().

The `extraInfo` parameter is often used to pass parent objects or context-sensitive data, such as passing a `Frame` object to `FrameLayers` during reading [Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs:31]().

---

## Simple Chunk Types

To reduce boilerplate, the system provides abstract base classes for chunks that only contain a single primitive value.

| Class | Value Type | Common Usage |
|-------|------------|--------------|
| `BoolChunk` | `bool` | Toggle flags like `ExeOnly`. |
| `IntChunk` | `int` | Numeric metadata like `EngineVer`. |
| `ShortChunk` | `short` | Small numeric identifiers. |
| `StringChunk` | `string` | Text metadata like `AppName` or `Author`. |
| `DataChunk` | `byte[]` | Raw binary blobs for `UnknownChunk`. |

### Implementation Example: BoolChunk
`BoolChunk` implements the standard `ReadCCN` by reading a boolean from the `ByteReader` [Nebula.Core/Data/Chunks/ChunkTypes/BoolChunk.cs:9-12]() and `WriteCCN` by writing it back [Nebula.Core/Data/Chunks/ChunkTypes/BoolChunk.cs:19-22]().

### Unknown and Transition Chunks
- **UnknownChunk**: A fallback used when a Chunk ID is not found in the `ChunkJumpTable`. It stores the data as a raw byte array to preserve it during re-serialization [Nebula.Core/Data/Chunks/Chunk.cs:155-157]().
- **TransitionChunk**: Used for frame transitions (Fade In/Out), often referencing external transition files [Nebula.Core/Data/Chunks/ChunkList.cs:35]().

**Sources:** [Nebula.Core/Data/Chunks/ChunkTypes/BoolChunk.cs:5-28](), [Nebula.Core/Data/Chunks/ChunkTypes/IntChunk.cs:5-28](), [Nebula.Core/Data/Chunks/ChunkTypes/StringChunk.cs:5-28](), [Nebula.Core/Data/Chunks/ChunkTypes/DataChunk.cs:5-28]()

---

## Complex Chunk Implementation: Extension

The `Extension` chunk demonstrates how complex chunks handle multi-format serialization. It manages metadata for third-party Clickteam extensions (MFXs).

| Step | CCN Logic (`ReadCCN`) | MFA Logic (`ReadMFA`) |
|------|-----------------------|-----------------------|
| **1** | Reads size and handle [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:25-26](). | Reads handle as Int [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:43](). |
| **2** | Reads Magic Number [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:27](). | Reads FileName/Name via `ReadAutoYuniversal` [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:44-45](). |
| **3** | Reads Version if not "Mini" [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:29-33](). | Reads Magic Number [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:46](). |
| **4** | Reads FileName and SubType [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:35-36](). | Skips Unicode flag [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:48](). |

**Sources:** [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:6-65]()

---

# Page: Frame Chunks

# Frame Chunks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs](Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs)
- [Nebula.Core/Data/Chunks/Chunk.cs](Nebula.Core/Data/Chunks/Chunk.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs](Nebula.Core/Data/Chunks/FrameChunks/Frame.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameEffects.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameEffects.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameInstance.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameInstance.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameLayerEffect.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameLayerEffect.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameLayerEffects.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameLayerEffects.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameRect.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameRect.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameTransitionIn.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameTransitionIn.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameTransitionOut.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameTransitionOut.cs)

</details>



## Purpose and Scope

This document describes the frame-related chunk types in the CTF25.CCN format and their mapping to the MFA format. A frame represents a single scene or level in a Clickteam Fusion 2.5 application. Frame chunks contain metadata (name, dimensions, password), visual properties (palette, layers, shaders), object placement information (instances), and transition effects.

In the NebulaFD architecture, the `Frame` class acts as the central container for these chunks, providing methods for both `ReadCCN` (decompilation) and `ReadMFA`/`WriteMFA` (reconstruction).

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:18-47]()

---

## Frame Container

The `Frame` class manages the lifecycle of frame data. It uses a chunk-based reading loop for CCN files and a sequential field-based reader for MFA files.

### Frame Architecture

```mermaid
graph TD
    Frame["Frame (Chunk)"]
    
    subgraph "Metadata & Config"
        Header["FrameHeader (0x3334)"]
        Name["FrameName (0x3335)"]
        Password["FramePassword (0x3336)"]
        Handle["Handle (0x334C)"]
        Seed["FrameSeed (0x3344)"]
    end
    
    subgraph "Visuals & Rendering"
        Palette["FramePalette (0x3337)"]
        Layers["FrameLayers (0x3341)"]
        Rect["FrameRect (0x3342)"]
        LayerEffects["FrameLayerEffects (0x3345)"]
        Effects["FrameEffects (0x3349)"]
    end
    
    subgraph "Logic & Objects"
        Instances["FrameInstances (0x3338)"]
        Events["FrameEvents (0x333D)"]
        MoveTimer["FrameMoveTimer (0x3347)"]
    end
    
    subgraph "Transitions"
        TransIn["FrameTransitionIn (0x333B)"]
        TransOut["FrameTransitionOut (0x333C)"]
    end
    
    Frame --> Header
    Frame --> Name
    Frame --> Password
    Frame --> Palette
    Frame --> Instances
    Frame --> TransIn
    Frame --> TransOut
    Frame --> Events
    Frame --> Layers
    Frame --> Rect
    Frame --> LayerEffects
    Frame --> Effects
```

**Diagram: Frame container and associated code entities**

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:20-47]()

---

## Object Instance System

### FrameInstances and FrameInstance

The `FrameInstances` chunk contains the initial placement of all objects within the frame. Each placement is represented by a `FrameInstance` object.

| Field | Type | Description |
|-------|------|-------------|
| `Handle` | `uint` | Unique instance identifier |
| `ObjectInfo` | `uint` | Reference to the `ObjectInfo` index in the global bank |
| `PositionX` | `int` | X-coordinate in the frame |
| `PositionY` | `int` | Y-coordinate in the frame |
| `Layer` | `uint` | The layer index this instance resides on |
| `InstanceFlags` | `BitDict` | Flags such as `Locked` or `CreateOnly` |

The `ReadCCN` method handles version-specific coordinate sizes: Fusion 1.5 uses `short` (2 bytes), while Fusion 2.x uses `int` (4 bytes).

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/FrameInstance.cs:5-50](), [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:27-27]()

---

## Layer and Effect System

### FrameLayers and FrameLayer

The `FrameLayers` chunk (0x3341) manages the stack of layers. Each `FrameLayer` defines visibility, scrolling coefficients, and names.

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs:5-13]()

### FrameLayerEffect and FrameEffects

Fusion 2.5 supports complex visual effects via Ink Effects and HLSL/GLSL Shaders.

- **FrameLayerEffect**: Applied to a specific layer via the `FrameLayerEffects` (0x3345) bank.
- **FrameEffects**: Applied globally to the frame (0x3349).

```mermaid
graph LR
    subgraph "Effect Properties"
        Ink["InkEffect (int)"]
        RGB["RGBCoeff (Color)"]
        Blend["BlendCoeff (byte)"]
    end
    
    subgraph "Shader System"
        SH["ShaderHandle (int)"]
        S["Shader (Class)"]
        SP["ShaderParameters (Array)"]
    end

    FrameLayerEffect --> Ink
    FrameLayerEffect --> RGB
    FrameLayerEffect --> SH
    SH --> S
    S --> SP
```

**Diagram: Visual effect data flow in FrameLayerEffect**

The `RGBCoeff` is stored as BGR bytes in the file. `BlendCoeff` is stored as an inverted byte (`255 - value`) representing transparency. If a `ShaderHandle` is valid (>= 0), the system retrieves the `Shader` from the global `ShaderBank`.

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/FrameLayerEffect.cs:8-53](), [Nebula.Core/Data/Chunks/FrameChunks/FrameEffects.cs:8-52]()

---

## Transition Effects

### FrameTransitionIn and FrameTransitionOut

Transitions are used when switching between frames. They inherit from `TransitionChunk` and utilize `CommonTransitionData`.

**Serialization Details:**
- `Duration`: The length of the effect in milliseconds.
- `ModuleHandle`: Reference to the transition module (DLL/plugin).
- `Color`: A target color for fade-to-color effects.

In MFA format, transitions are preceded by a boolean byte (1 if exists, 0 if not).

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/FrameTransitionIn.cs:6-12](), [Nebula.Core/Data/Chunks/FrameChunks/FrameTransitionOut.cs:6-12](), [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:106-110]()

---

## Frame Metadata Chunks

### FrameRect

Defines the virtual size of the frame, which can be larger than the application window.
- `Left`, `Top`, `Right`, `Bottom` (all `int`).

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/FrameRect.cs:5-16]()

### FramePalette

Stores the 256-color palette for the frame. This is primarily used in 8-bit color modes.

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:26-26]()

### FramePassword

A string chunk (0x3336) used to protect frames in the editor. NebulaFD reads this using `ReadAutoYuniversal` to handle both ANSI and Unicode encodings depending on the `NebulaCore.Yunicode` state.

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:25-25](), [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:87-87]()

---

## Serialization Logic

### CCN Reading (Decompilation)
The `ReadCCN` method in `Frame.cs` implements a chunk-routing loop. It uses `InitChunk` to identify sub-chunks by their ID and dispatch them to their respective `ReadCCN` implementations. It also checks `Parameters.DontIncludeFrames` to support partial decompilation.

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:49-82](), [Nebula.Core/Data/Chunks/Chunk.cs:23-76]()

### MFA Writing (Reconstruction)
The `WriteMFA` method reconstructs the sequential MFA frame structure. This includes writing the `Handle`, `FrameName`, `FrameHeader`, and then serializing the layers, transitions, and object instances in a specific order required by the Fusion 2.5 editor.

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:143-170]()

---

# Page: Object Chunks

# Object Chunks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/AppChunks/BinaryFiles.cs](Nebula.Core/Data/Chunks/AppChunks/BinaryFiles.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameInstances.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameInstances.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/FrameItems.cs](Nebula.Core/Data/Chunks/ObjectChunks/FrameItems.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectBackdrop.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectBackdrop.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCounter.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCounter.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectExtension.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectExtension.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectParagraph.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectParagraph.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectQuickBackdrop.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectQuickBackdrop.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectSubApplication.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectSubApplication.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectHeaders.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectHeaders.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoHeader.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoHeader.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoShader.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoShader.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectNames.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectNames.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectShaders.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectShaders.cs)
- [Nebula.Core/Memory/ByteReader.cs](Nebula.Core/Memory/ByteReader.cs)

</details>



## Purpose and Scope

This page documents the object-related chunk structures in the CTF25 CCN format. Objects represent game entities such as counters, text, backdrops, and active objects placed in frames. The system uses a factory pattern and offset-based parsing to handle different object types with specialized property structures.

For information about the general chunk infrastructure, see [Chunk System](4.1.2). For frame-related chunks that reference object instances, see [Frame Chunks](4.1.3).

---

## Object Management and Registry

Object definitions are managed through a registry pattern where all objects in a frame are collected into a `FrameItems` container.

### FrameItems Registry
The `FrameItems` class acts as a central repository for all `ObjectInfo` definitions within a specific context. It maps object handles (unique IDs) to their respective `ObjectInfo` data structures.

| Class | Role | Key Member |
|-------|------|------------|
| `FrameItems` | Registry container for frame objects | `Dictionary<int, ObjectInfo> Items` |
| `ObjectHeaders` | Bulk loader for `ObjectInfo` headers | `ReadCCN` populates `NebulaCore.PackageData.FrameItems` |
| `ObjectNames` | Bulk loader for object names | Matches names to `FrameItems` via handle index |
| `ObjectShaders` | Bulk loader for object shaders | Matches shaders to `FrameItems` via handle index |

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/FrameItems.cs:7-10](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectHeaders.cs:20-47](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectNames.cs:18-21]()

### Object Initialization Flow

```mermaid
graph TD
    subgraph "Registry Population"
        OH["ObjectHeaders (0x2253)"] -->|"Create ObjectInfo"| FI["FrameItems Registry"]
        ON["ObjectNames (0x2254)"] -->|"Assign Names"| FI
        OS["ObjectShaders (0x2255)"] -->|"Assign Shaders"| FI
    end

    subgraph "Object Structure"
        FI -->|"Contains"| OI["ObjectInfo"]
        OI -->|"Header"| OIH["ObjectInfoHeader"]
        OI -->|"Properties"| OC["ObjectCommon"]
        OI -->|"Shader"| OIS["ObjectInfoShader"]
    end
```

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectHeaders.cs:16-48](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectNames.cs:14-22](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectShaders.cs:14-30]()

---

## ObjectInfo Structure

The `ObjectInfo` class is the primary container for a single object definition. It is composed of several specialized chunks.

### ObjectInfoHeader
Stores basic identification and visual effect data.
- **Handle**: The unique identifier for the object.
- **Type**: The numeric type of the object (e.g., 0 for Quick Backdrop, 1 for Backdrop).
- **Ink Effects**: Handles transparency, anti-aliasing, and RGB coefficients.
- **BlendCoeff**: Controls object transparency (calculated as `255 - reader.ReadByte()`).

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoHeader.cs:22-27](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoHeader.cs:37-57]()

### ObjectInfoShader
Manages per-object shader assignments and parameters. It references the global `ShaderBank` to retrieve shader definitions.
- **ShaderHandle**: Index into the `ShaderBank`.
- **ShaderParameters**: An array of integer parameters used by the shader.

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoShader.cs:9-10](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoShader.cs:20-30]()

---

## ObjectCommon and Properties Factory

`ObjectCommon` handles the bulk of object properties including movements, animations, and alterable values. It uses an internal offset-based system to navigate different data sections.

### Property Dispatching
The `ReadCCN` method in `ObjectCommon` acts as a dispatcher. If the object type is 0 or 1, it delegates to `ObjectQuickBackdrop` or `ObjectBackdrop`. Otherwise, it parses the standard `ObjectCommon` structure.

```mermaid
flowchart TD
    Start["ObjectCommon.ReadCCN"] --> TypeCheck{"Object Type?"}
    TypeCheck -->|"0"| QB["ObjectQuickBackdrop.ReadCCN"]
    TypeCheck -->|"1"| BD["ObjectBackdrop.ReadCCN"]
    TypeCheck -->|"Other"| Common["Parse ObjectCommon Offsets"]
    
    Common --> Offsets["Read 11 Offsets via GetOffset()"]
    Offsets --> Anim["Read ObjectAnimations"]
    Offsets --> Alts["Read Alterable Values/Strings/Names"]
    Offsets --> Mov["Read ObjectMovements"]
    Offsets --> Data["Read Type-Specific Data (Identifier-based)"]
```

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:94-104](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:110-140]()

### Identifier-Based Data Dispatch
The `DataOffset` points to type-specific structures. `ObjectCommon` uses the first two characters of the `Identifier` string to determine the data type:

| Identifier Prefix | Data Class | Description |
|-------------------|------------|-------------|
| "TE", "QS" | `ObjectParagraphs` | Text and Question/Answer objects |
| "CN", "SC", "LI" | `ObjectCounter` | Counters, Scores, and Lives |
| "FT" | `ObjectFormattedText` | Rich text objects |
| "SA" | `ObjectSubApplication` | Embedded sub-apps |
| *(None)* | `ObjectExtension` | Third-party extension data |

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:167-185]()

---

## Type-Specific Data Structures

### ObjectCounter
Handles numeric and visual counters.
- **DisplayType**: Determines rendering (0: Hidden, 1: Numbers, 2: Vert Bar, 3: Horiz Bar, 4: Animation, 5: Text).
- **Padding**: Configures leading zeros and decimal padding for floats.
- **Frames**: Array of image handles for "Numbers" or "Animation" types.
- **Shape**: `ObjectShape` definition for bar-based counters.

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCounter.cs:11-33](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCounter.cs:73-90]()

### ObjectParagraph and FormattedText
- **ObjectParagraph**: A single unit of text containing a `FontHandle`, `Color`, and the string `Value`. It uses `ReadYuniversal` to handle Unicode/ASCII transparency.
- **ObjectFormattedText**: Used for complex text objects, often containing multiple paragraphs.

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectParagraph.cs:14-16](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectParagraph.cs:26-41]()

### ObjectSubApplication
Contains properties for embedded Fusion applications.
- **Width/Height**: Dimensions of the sub-app window.
- **System Flags**: `BitDict` for "MDI", "Popup", "Hidden", etc.
- **FrameIndex**: The specific frame to load from the target.

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectSubApplication.cs:1-20]() (Inferred from standard structure)

---

## Flags and BitDicts

Objects utilize multiple `BitDict` structures to manage boolean properties efficiently.

| BitDict Name | Purpose | Key Flags |
|--------------|---------|-----------|
| `ObjectFlags` | General runtime behavior | `Background`, `HasMovements`, `HasAnimations`, `HasAlterables` |
| `NewObjectFlags` | Extended properties | `VisibleAtStart`, `ObstacleType` (Solid/Platform/Ladder) |
| `PreferenceFlags` | Engine-level optimizations | `OEPREFS_BACKSAVE`, `OEPREFS_GLOBAL`, `OEPREFS_INKEFFECTS` |
| `InkEffectFlags` | Rendering modifiers | `NotTransparent`, `AntiAliasing` |

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:10-56](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoHeader.cs:8-20]()

---

# Page: CTF25 MFA Format

# CTF25 MFA Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlag.cs](Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlag.cs)
- [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlags.cs](Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlags.cs)
- [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs](Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs)
- [Nebula.Core/Data/PackageData.cs](Nebula.Core/Data/PackageData.cs)
- [Nebula.Core/Data/PackageReaders/KNPPackageData.cs](Nebula.Core/Data/PackageReaders/KNPPackageData.cs)
- [Nebula.Core/Data/PackageReaders/MFAPackageData.cs](Nebula.Core/Data/PackageReaders/MFAPackageData.cs)

</details>



## Purpose and Scope

This document describes the **CTF25 MFA** (Multimedia Fusion Archive) file format, a bank-based package format used by Clickteam Fusion 2.5 for storing project source files. The MFA format uses sequential banks of typed data, in contrast to the chunk-based streaming architecture of the CCN format. 

For information about the compiled CCN format, see [CTF25 CCN Format](#4.1). For detailed information about MFA bank structures and parsing order, see [Package Structure and Banks](#4.2.1). For frame-specific structures within MFA files, see [Frame Items](#4.2.2).

**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:1-157]()

---

## Format Overview

The MFA format is a **bank-based sequential structure** where data is organized into typed banks that must be read in a specific order. Unlike the CCN format's self-describing chunks that can appear in any sequence, MFA banks follow a fixed schema defined by the file specification.

### Key Characteristics

| Feature | MFA Format | CCN Format |
|---------|-----------|-----------|
| **Structure** | Sequential banks | Chunk stream |
| **Header** | `MFU2` (4 bytes) | `PAMU` (4 bytes) |
| **Organization** | Fixed bank order | Variable chunk order |
| **Parsing Strategy** | Sequential reads | Chunk loop until `LAST` |
| **Use Case** | Source/project files | Compiled applications |
| **Encryption** | None | Optional |
| **Format Detection** | Single header check | Multiple wrapper checks (MZ, wwww, PAMU) |

**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:27-154](), [Nebula.Core/Data/PackageData.cs:19-74]()

---

## File Structure

### MFA File Layout

The following diagram illustrates the complete sequential structure of an MFA file as implemented in `MFAPackageData`:

```mermaid
graph TD
    File["MFA File"]
    
    File --> Header["File Header<br/>(MFU2)"]
    
    Header --> RuntimeInfo["Runtime Version Info<br/>RuntimeVersion (u16)<br/>RuntimeSubversion (u16)<br/>ProductVersion (i32)<br/>ProductBuild (i32)"]
    
    RuntimeInfo --> Metadata["Project Metadata<br/>AppName (AutoYuniversal)<br/>EditorFilename (AutoYuniversal)<br/>stamp (byte[])"]
    
    Metadata --> FontBank["FontBank (ATNF)"]
    FontBank --> SoundBank["SoundBank (APMS)"]
    SoundBank --> MusicBank["MusicBank (ASUM)"]
    MusicBank --> IconBank["IconBank (AGMI)"]
    IconBank --> ImageBank["ImageBank (AGMI)"]
    
    ImageBank --> AppProps["Application Properties<br/>Author, Description, Copyright<br/>Company, Version (6x AutoYuniversal)<br/>AppWidth, AppHeight, BorderColor<br/>DisplayFlags, GraphicFlags"]
    
    AppProps --> GameProps["Game Properties<br/>HelpFile (AutoYuniversal)<br/>InitScore (i32)<br/>InitLives (i32)<br/>FrameRate (i32)<br/>TargetFilename (AutoYuniversal)"]
    
    GameProps --> BinaryFileBank["BinaryFiles"]
    BinaryFileBank --> Controls["Controls Data<br/>ControlType (int[])<br/>ControlKeys (int[][])"]
    
    Controls --> Menu["MenuBar Data"]
    
    Menu --> Globals["Global Data<br/>GlobalValues<br/>GlobalStrings<br/>GlobalEvents"]
    
    Globals --> Graphics["Graphics Settings<br/>GraphicMode (i32)<br/>Application Icons"]
    
    Graphics --> QualifierBank["MFAQualifiers"]
    QualifierBank --> ExtensionBank["Extensions"]
    ExtensionBank --> FrameBank["Frames (Sequential)"]
    
    FrameBank --> Trailer["Trailing Object Chunks<br/>Loop until Last chunk"]
    
    Trailer --> End["End of File"]
```

**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:27-154]()

---

## MFAPackageData Class

The `MFAPackageData` class in the `Nebula.Core.Data.PackageReaders` namespace extends `PackageData` and serves as the primary parser for MFA files.

### Class Structure

```mermaid
classDiagram
    class PackageData {
        <<abstract>>
        +AppHeader AppHeader
        +ImageBank ImageBank
        +SoundBank SoundBank
        +FontBank FontBank
        +List~Frame~ Frames
        +Read(ByteReader reader)*
    }
    
    class MFAPackageData {
        +ImageBank IconBank
        +MFAQualifiers Qualifiers
        +int[] FrameOffsets
        +Read(ByteReader reader)
        +FinishParsing()
    }
    
    class Frame {
        +ReadMFA(ByteReader reader)
    }
    
    class MFAObjectInfo {
        +ReadMFA(ByteReader reader)
    }
    
    PackageData <|-- MFAPackageData
    MFAPackageData --> Frame
    Frame --> MFAObjectInfo
```

### Key Members

| Member | Type | Purpose |
|--------|------|---------|
| `ProductBuild` | `int` | Fusion 2.5 build number (e.g., 295) |
| `IconBank` | `ImageBank` | Collection of application and object icons |
| `ImageBank` | `ImageBank` | Main image asset collection |
| `FrameOffsets` | `int[]` | Absolute file offsets for frame data |

**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:17-26](), [Nebula.Core/Data/PackageData.cs:19-72]()

---

## Header Validation and Format Detection

### Format Detection

The `Read` method performs format detection by reading the first 4 bytes. If the header is `MFU2`, it enables the `_yunicode` flag in `NebulaCore`:

```csharp
Header = reader.ReadAscii(4);
NebulaCore._yunicode = Header == "MFU2";
NebulaCore.MFA = true;
```

**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:30-32]()

### Header Structure

Once the format is confirmed, the parser extracts version information:

| Offset | Type | Field | Description |
|--------|------|-------|-------------|
| 0x00 | `char[4]` | Header | Must be "MFU2" |
| 0x04 | `ushort` | RuntimeVersion | Runtime version number |
| 0x06 | `ushort` | RuntimeSubversion | Runtime subversion |
| 0x08 | `int` | ProductVersion | Product version (usually 2) |
| 0x0C | `int` | ProductBuild | **Product build number** (e.g. 295) |

**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:30-41]()

---

## Sequential Parsing Flow

The `Read` method follows a strict sequential parsing order. Each bank is preceded by a 4-byte signature (e.g., `ATNF`, `APMS`) which is skipped by the reader before calling the bank's `ReadMFA` method.

### Bank Processing Order

1. **FontBank** (`ATNF`) - Font asset definitions [line 50-51]()
2. **SoundBank** (`APMS`) - Sound asset definitions [line 53-54]()
3. **MusicBank** (`ASUM`) - Music asset definitions [line 56-57]()
4. **IconBank** (`AGMI`) - Application icon images [line 59-60]()
5. **ImageBank** (`AGMI`) - Primary image assets [line 62-63]()
6. **BinaryFiles** - Embedded binary files [line 88]()
7. **Global Data** - Values, Strings, and Events [line 106-108]()
8. **MFAQualifiers** - Object qualifier definitions [line 122]()
9. **Extensions** - Extension metadata [line 123]()
10. **Frames** - Frame/level definitions using `FrameOffsets` [line 133-140]()

**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:50-140]()

---

## Metadata and Properties

The MFA format stores extensive project metadata and application properties:

### String Encoding
MFA files use `ReadAutoYuniversal()`, which handles strings based on the `NebulaCore._yunicode` flag.
- `AppName`, `Author`, `Copyright`, `Description`, `Company`, `Version` are all read as `AutoYuniversal` [line 65-70]().

### Application Header
| Field | Type | Transformation |
|-------|------|----------------|
| `AppWidth` | `int` | Read directly [line 71]() |
| `AppHeight` | `int` | Read directly [line 72]() |
| `InitScore` | `int` | `(reader.ReadInt() + 1) * -1` [line 79]() |
| `InitLives` | `int` | `(reader.ReadInt() + 1) * -1` [line 80]() |

**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:65-81]()

---

## Trailing Object Chunks

After the frames are processed, the MFA format enters a loop to read application-level chunks (MFA-specific chunks) until a `Last` chunk is encountered:

```csharp
while (true)
{
    Chunk newChunk = Chunk.InitMFAChunk(reader);
    ByteReader chunkReader = new ByteReader(newChunk.ChunkData!);
    newChunk.ReadMFA(chunkReader, this);
    if (newChunk is Last)
        break;
}
```

This includes chunks like `MFAExtraFlags`, `MFAModulePath`, and the `MFAChunkList`.

**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:144-154]()

---

## Related Components

For detailed information about specific MFA subsystems, see:

- **[Package Structure and Banks](#4.2.1)** — Detailed documentation of bank types, metadata fields, and sequential parsing order.
- **[Frame Items](#4.2.2)** — Documentation of `MFAObjectInfo`, `MFAObjectLoader` hierarchy, and how CCN data is mapped to MFA format.
- **[Image Data Model](#6.1)** — Documentation of the `ImageMFA` implementation and bank structures.
- **[MFA Parser](#10.2)** — Details on the `MFAParser` tool that performs the CCN-to-MFA conversion.

**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:1-10](), [Nebula.Core/Data/PackageData.cs:1-15]()

---

# Page: Package Structure and Banks

# Package Structure and Banks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/MFAChunks/MFAAppIcon.cs](Nebula.Core/Data/Chunks/MFAChunks/MFAAppIcon.cs)
- [Nebula.Core/Data/Chunks/MFAChunks/MFAFrameChunks/MFAFolders.cs](Nebula.Core/Data/Chunks/MFAChunks/MFAFrameChunks/MFAFolders.cs)
- [Nebula.Core/Data/Chunks/MFAChunks/MFAFrameChunks/MFAFrameChunkList.cs](Nebula.Core/Data/Chunks/MFAChunks/MFAFrameChunks/MFAFrameChunkList.cs)
- [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAExtensionObject.cs](Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAExtensionObject.cs)
- [Nebula.Core/Data/PackageData.cs](Nebula.Core/Data/PackageData.cs)
- [Nebula.Core/Data/PackageReaders/KNPPackageData.cs](Nebula.Core/Data/PackageReaders/KNPPackageData.cs)
- [Nebula.Core/Data/PackageReaders/MFAPackageData.cs](Nebula.Core/Data/PackageReaders/MFAPackageData.cs)

</details>



## Purpose and Scope

This document describes the structure of the MFA (Multimedia Fusion Archive) package format, identified by the `MFU2` header signature. It covers header validation, sequential parsing order, bank types, and metadata fields. The MFA format uses a bank-based architecture where data is organized into sequential, typed sections that are read in a predefined order.

For information about the CCN chunk-based format, see [4.1.1 Package Structure and Parsing](). For detailed frame item structure within the `FrameBank`, see [4.2.2 Frame Items](). For image processing details, see [6. Image Processing]().

---

## Format Overview

The MFA format differs architecturally from CCN's chunk-based approach. Instead of reading a stream of self-describing chunks, the MFA parser follows a fixed sequential structure where specific banks are read in a predetermined order.

| Characteristic | MFA Format |
|----------------|------------|
| **Magic Header** | `MFU2` (4 ASCII bytes) |
| **Architecture** | Sequential bank-based + MFA-specific chunks |
| **Encoding** | Unicode strings (UTF-16) |
| **Structure** | Fixed parsing order |
| **Primary Implementation** | `MFAPackageData.cs` |

**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:17-32](), [Nebula.Core/Data/PackageData.cs:19-74]()

---

## Header Validation

### MFU2 Header Structure

The MFA package begins with a fixed header that identifies the format and version. The `MFAPackageData.Read` method performs format detection by examining the first 4 bytes:

[Nebula.Core/Data/PackageReaders/MFAPackageData.cs:30-31]()

If the header is `MFU2`, the system enables `NebulaCore._yunicode` and sets the `NebulaCore.MFA` flag to true:

[Nebula.Core/Data/PackageReaders/MFAPackageData.cs:31-32]()

```
Offset | Size | Type   | Field
-------|------|--------|------------------
0x00   | 4    | ASCII  | Magic ("MFU2")
0x04   | 2    | UShort | RuntimeVersion
0x06   | 2    | UShort | RuntimeSubversion
0x08   | 4    | Int32  | ProductVersion
0x0C   | 4    | Int32  | ProductBuild
```

Version information is read immediately after header validation:

[Nebula.Core/Data/PackageReaders/MFAPackageData.cs:35-41]()

**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:30-41]()

---

## Metadata Section

Following the header, the parser reads metadata containing application-level information. Unlike CCN, MFA strings are typically read using `ReadAutoYuniversal()`.

### Primary Metadata

```csharp
AppName = reader.ReadAutoYuniversal();
reader.ReadAutoYuniversal(); // Unknown/Skipped
EditorFilename = reader.ReadAutoYuniversal();
int stampLength = reader.ReadInt();
byte[] stamp = reader.ReadBytes(stampLength);
```

**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:43-48]()

### Extended Metadata and App Properties

After the initial asset banks are processed, the parser returns to read extended metadata fields:

| Field | Type | Transformation |
|-------|------|----------------|
| `Author` | String | `ReadAutoYuniversal()` |
| `Copyright` | String | `ReadAutoYuniversal()` |
| `AppWidth` | Int32 | Cast to Short |
| `AppHeight` | Int32 | Cast to Short |
| `InitScore` | Int32 | `(val + 1) * -1` |
| `InitLives` | Int32 | `(val + 1) * -1` |

**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:65-81]()

---

## Sequential Bank Structure

### Bank Parsing Order

The MFA format requires banks to be read in a strict sequence. Each bank is identified by a 4-byte ASCII marker (e.g., `ATNF`, `APMS`) which is usually skipped before calling the bank's `ReadMFA` method.

```mermaid
graph TD
    Start["MFAPackageData.Read(reader)"]
    Header["Read MFU2 Header<br/>runtimeVersion, ProductBuild"]
    Meta1["Read Metadata<br/>appName, editorFilename, stamp"]
    
    FontBank["ATNF: FontBank.ReadMFA(reader)"]
    SoundBank["APMS: SoundBank.ReadMFA(reader)"]
    MusicBank["ASUM: MusicBank.ReadMFA(reader)"]
    IconBank["AGMI: IconBank.ReadMFA(reader)"]
    ImageBank["AGMI: ImageBank.ReadMFA(reader)"]
    
    Meta2["Read Extended Metadata<br/>Author, Copyright, AppHeader,<br/>TargetFilename, About"]
    
    BinaryFileBank["BinaryFiles.ReadMFA(reader)"]
    
    Controls["Read Control Type/Keys"]
    MenuBar["MenuBar.ReadMFA(reader)"]
    Globals["GlobalValues.ReadMFA<br/>GlobalStrings.ReadMFA<br/>GlobalEvents.ReadMFA"]
    
    Qualifiers["Qualifiers.ReadMFA(reader)"]
    Extensions["Extensions.ReadMFA(reader)"]
    Frames["Read FrameOffsets<br/>Frame.ReadMFA(reader) loop"]
    
    MFAChunks["MFA Object Chunk Loop<br/>Chunk.InitMFAChunk(reader)"]
    End["FinishParsing()"]
    
    Start --> Header --> Meta1
    Meta1 --> FontBank --> SoundBank --> MusicBank --> IconBank --> ImageBank
    ImageBank --> Meta2 --> BinaryFileBank --> Controls --> MenuBar --> Globals
    Globals --> Qualifiers --> Extensions --> Frames --> MFAChunks --> End
```

**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:50-156]()

### Bank Implementation Details

- **FontBank (`ATNF`)**: Reads font definitions. [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:50-51]()
- **SoundBank (`APMS`)**: Reads sound samples. [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:53-54]()
- **MusicBank (`ASUM`)**: Reads music tracks. [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:56-57]()
- **IconBank (`AGMI`)**: Stores application-level icons. [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:59-60]()
- **ImageBank (`AGMI`)**: Stores the main image assets for objects. [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:62-63]()
- **BinaryFileBank**: Reads embedded binary data. [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:88]()

---

## Frame Bank and Offsets

Unlike CCN where frames are chunks, MFA uses a lookup table of offsets. The parser reads an array of integers, then seeks to each offset to parse the `Frame` object.

[Nebula.Core/Data/PackageReaders/MFAPackageData.cs:128-142]()

1. Read `FrameOffsets` count and array.
2. Store `returnOffset` to resume parsing after the frame loop.
3. For each offset:
    - `reader.Seek(offset)`
    - `frame.ReadMFA(reader)`
4. `reader.Seek(returnOffset)` to continue to MFA chunks.

---

## MFA-Specific Chunks

After the banks and frames are processed, the MFA format uses a chunk-based tail for additional metadata. These are initialized via `Chunk.InitMFAChunk(reader)`.

[Nebula.Core/Data/PackageReaders/MFAPackageData.cs:144-154]()

### Key MFA Chunks

| Chunk Class | ID | Purpose |
|-------------|----|---------|
| `MFAAppIcon` | `0x009A` | Maps IconBank handles to specific resolutions (16, 32, 64, 128, 256). |
| `MFAExtraFlags` | - | Stores additional application flags. |
| `MFAModulePath` | - | Path to the runtime modules. |
| `Last` | `0x0000` | Terminates the MFA chunk loop. |

**Sources:** [Nebula.Core/Data/Chunks/MFAChunks/MFAAppIcon.cs:10-14](), [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:152-153]()

---

## Code Entity Mapping

This diagram bridges the MFA data structures to their implementation classes.

```mermaid
classDiagram
    class MFAPackageData {
        +ImageBank IconBank
        +FrameEvents GlobalEvents
        +MFAQualifiers Qualifiers
        +int[] FrameOffsets
        +Read(ByteReader reader)
        +FinishParsing()
    }
    class PackageData {
        <<Abstract>>
        +ImageBank ImageBank
        +SoundBank SoundBank
        +AppHeader AppHeader
        +List~Frame~ Frames
    }
    class MFAAppIcon {
        +uint[] IconHandles
        +ReadMFA(reader)
    }
    class MFAExtensionObject {
        +string Name
        +string FileName
        +byte[] Data
        +ReadMFA(reader)
    }

    MFAPackageData --|> PackageData
    MFAPackageData ..> MFAAppIcon : parses in loop
    MFAPackageData ..> MFAExtensionObject : mapped in FinishParsing
```

**Sources:** [Nebula.Core/Data/PackageReaders/MFAPackageData.cs:17-25](), [Nebula.Core/Data/PackageData.cs:19-72](), [Nebula.Core/Data/Chunks/MFAChunks/MFAAppIcon.cs:6-14](), [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAExtensionObject.cs:5-20]()

---

# Page: Frame Items

# Frame Items

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs](Nebula.Core/Data/Chunks/FrameChunks/Frame.cs)
- [Nebula.Core/Data/Chunks/MFAChunks/MFAAppIcon.cs](Nebula.Core/Data/Chunks/MFAChunks/MFAAppIcon.cs)
- [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlag.cs](Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlag.cs)
- [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlags.cs](Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlags.cs)
- [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAExtensionObject.cs](Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAExtensionObject.cs)
- [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs](Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs)

</details>



This page documents the `Frame` and `MFAObjectInfo` structures used in the CTF25 MFA format. In the MFA format, frames are bank-based items that contain frame dimensions, appearance settings, layer organization, and a specific hierarchy of object definitions known as Frame Items.

For information about the overall MFA package structure, see 4.2.1 Package Structure and Banks. For CCN's frame representation using chunks, see 4.1.3 Frame Chunks.

## Frame Class Overview

The `Frame` class ([Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:20]()) serves as the primary container for frame data. While it supports CCN chunk-based reading, its `ReadMFA` and `WriteMFA` methods handle the sequential bank-based serialization required for MFA files.

### Frame Structure and Relationships

```mermaid
graph TB
    subgraph "Frame Entity [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs]"
        Frame["class Frame"]
    end

    subgraph "MFA Metadata [Nebula.Core/Data/Chunks/MFAChunks/MFAFrameChunks/MFAFrameInfo.cs]"
        MFAFrameInfo["MFAFrameInfo"]
        MFAFolders["MFAFolders"]
    end

    subgraph "Object Hierarchy [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/]"
        MFAObjectInfo["MFAObjectInfo"]
        MFAObjectLoader["MFAObjectLoader (Base)"]
        MFAActive["MFAActive"]
        MFAExtension["MFAExtensionObject"]
    end

    Frame -->|"contains"| MFAFrameInfo
    MFAFrameInfo -->|"contains"| MFAObjectInfo
    MFAFrameInfo -->|"contains"| MFAFolders
    MFAObjectInfo -->|"polymorphic"| MFAObjectLoader
    MFAObjectLoader <|-- MFAActive
    MFAObjectLoader <|-- MFAExtension
```
**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:20-41](), [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs:13-32]()

## MFA Object Information

The `MFAObjectInfo` class ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs:13]()) represents the definition of an object within a frame. This is distinct from a `FrameInstance`, which represents a specific placement of an object.

### MFAObjectLoader Hierarchy
The MFA format uses a polymorphic loader pattern to handle different object types. The `ObjectType` field determines which `MFAObjectLoader` subclass is instantiated during `ReadMFA` ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs:75-108]()).

| ObjectType ID | Class Name | Description |
| :--- | :--- | :--- |
| 0 | `MFAQuickBackdrop` | Simple geometric backdrop shapes |
| 1 | `MFABackdrop` | Static image backdrops |
| 2 | `MFAActive` | Dynamic animated objects |
| 3 | `MFAString` | Text display objects |
| 4 | `MFAQNA` | Question and Answer objects |
| 7 | `MFACounter` | Numeric display objects |
| 9 | `MFASubApplication` | Embedded sub-app frames |
| Default | `MFAExtensionObject` | Third-party MFX plugins |

**Sources:** [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs:75-108](), [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAExtensionObject.cs:5]()

### Object Chunks
Inside `MFAObjectInfo`, additional data is stored in a mini-chunk list terminated by a `Last` chunk ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs:63-73]()). These include:
*   **MFAAltFlags**: Stores alterable flags (boolean values) for the object ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlags.cs:5]()).
*   **MFAObjectEffects**: Stores ink effects and shader parameters ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs:37]()).
*   **MFACounterFlags**: Specific to counter objects ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs:35]()).

## Data Flow: CCN to MFA Mapping

During the `WriteMFA` process in the `Frame` class, existing CCN `ObjectInfo` data is mapped into the MFA-specific `MFAObjectInfo` format.

### Mapping Logic
1.  **Object Identification**: The system iterates through `FrameInstances` and retrieves the corresponding `ObjectInfo` from the global `FrameItems` registry ([Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:172-176]()).
2.  **Flag Synchronization**: CCN flags are synchronized to MFA `ObjectFlags` using `SyncFlags()` ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs:143-158]()).
3.  **Property Translation**: Common properties like `InkEffect`, `Transparent`, and `AntiAliasing` are copied directly ([Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:181-186]()).
4.  **Loader Initialization**: The correct `MFAObjectLoader` is created based on the CCN object type ([Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:202-230]()).

### Mapping Diagram

```mermaid
graph LR
    subgraph "CCN Space [ObjectInfo]"
        OI_Common["ObjectCommon<br/>(Properties/Values)"]
        OI_Header["OI Header<br/>(Type/Handle)"]
    end

    subgraph "Translation Logic [Frame.WriteMFA]"
        Map["Map CCN to MFA"]
    end

    subgraph "MFA Space [MFAObjectInfo]"
        MFA_OI["MFAObjectInfo"]
        MFA_Loader["MFAObjectLoader<br/>(Sub-type specific)"]
        MFA_Alt["MFAAltFlags"]
    end

    OI_Header --> Map
    OI_Common --> Map
    Map --> MFA_OI
    Map --> MFA_Loader
    Map --> MFA_Alt
```
**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:172-240](), [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAObjectInfo.cs:51-61]()

## Specialized Object Handling

### MFAExtensionObject
The `MFAExtensionObject` handles third-party plugins. It includes metadata such as `FileName`, `Magic` ID, and the raw `Data` buffer required by the plugin ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAExtensionObject.cs:7-15]()). 
*   **Version Handling**: The `WriteMFA` method adjusts the data offset based on the Fusion version (1.5 vs 2.5) ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAExtensionObject.cs:65-76]()).
*   **Hardcoded Fixes**: Specific logic exists for extensions like `INI++15.mfx` to ensure compatibility during decompilation ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAExtensionObject.cs:80-157]()).

### MFAAltFlags and MFAAltFlag
Alterable flags in MFA are stored as an array of `MFAAltFlag` objects within the `MFAAltFlags` chunk ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlags.cs:7]()).
*   Each flag contains a `Name` (string) and a `Value` (boolean) ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlag.cs:7-8]()).
*   During `WriteMFA`, the `MFAAltFlags` chunk calculates its own size and writes its ID (`0x39`) before the payload ([Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlags.cs:37-45]()).

**Sources:** [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAExtensionObject.cs:22-44](), [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlags.cs:20-28](), [Nebula.Core/Data/Chunks/MFAChunks/MFAObjectChunks/MFAAltFlag.cs:20-25]()

---

# Page: Other Package Formats

# Other Package Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAnimations.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAnimations.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfo.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfo.cs)
- [Nebula.Core/Data/PackageData.cs](Nebula.Core/Data/PackageData.cs)
- [Nebula.Core/Data/PackageReaders/AGMIPackageData.cs](Nebula.Core/Data/PackageReaders/AGMIPackageData.cs)
- [Nebula.Core/Data/PackageReaders/ANMPackageData.cs](Nebula.Core/Data/PackageReaders/ANMPackageData.cs)
- [Nebula.Core/Data/PackageReaders/KNPPackageData.cs](Nebula.Core/Data/PackageReaders/KNPPackageData.cs)
- [Nebula.Core/Data/PackageReaders/MFAPackageData.cs](Nebula.Core/Data/PackageReaders/MFAPackageData.cs)
- [Nebula.Core/FileReaders/AGMIFileReader.cs](Nebula.Core/FileReaders/AGMIFileReader.cs)
- [Nebula.Core/FileReaders/ANMFileReader.cs](Nebula.Core/FileReaders/ANMFileReader.cs)
- [Nebula.Core/FileReaders/CCNFileReader.cs](Nebula.Core/FileReaders/CCNFileReader.cs)
- [Nebula.Core/FileReaders/IFileReader.cs](Nebula.Core/FileReaders/IFileReader.cs)
- [Nebula.Core/FileReaders/IPAFileReader.cs](Nebula.Core/FileReaders/IPAFileReader.cs)
- [Nebula.Core/FileReaders/KNPFileReader.cs](Nebula.Core/FileReaders/KNPFileReader.cs)
- [Nebula.Core/FileReaders/MFAFileReader.cs](Nebula.Core/FileReaders/MFAFileReader.cs)
- [Nebula.Core/FileReaders/OpenFileReader.cs](Nebula.Core/FileReaders/OpenFileReader.cs)
- [Nebula.Core/Utilities/Logger.cs](Nebula.Core/Utilities/Logger.cs)

</details>



This section documents the secondary and legacy package formats supported by NebulaFD. While the primary focus of the engine is the Clickteam Fusion 2.5 `CCN` and `MFA` formats, NebulaFD provides extensive support for Klik & Play (`KNP`), standalone Animation (`ANM`) files, and temporary Image Bank (`AGMI`) files. All these formats are unified under the `PackageData` base class to ensure compatibility with the tool and translation pipelines.

## The PackageData Base Class

`PackageData` serves as the abstract foundation for all game data containers in NebulaFD [Nebula.Core/Data/PackageData.cs:19-20](). It defines a standardized structure that every `IFileReader` must populate, ensuring that tools like the `AssetDumper` can operate independently of the source file format.

### Shared Data Structure
The class maintains references to all major Fusion 2.5 data banks and application metadata, even if a specific format (like KNP) only populates a subset of them.

| Property | Chunk ID / Role | Description |
| :--- | :--- | :--- |
| `AppHeader` | `0x2223` | Application dimensions, flags, and frame rate [Nebula.Core/Data/PackageData.cs:30](). |
| `ImageBank` | `0x6666` | Central repository for all graphical assets [Nebula.Core/Data/PackageData.cs:68](). |
| `SoundBank` | `0x6668` | Repository for sound effects [Nebula.Core/Data/PackageData.cs:70](). |
| `Frames` | `0x3333` | List of `Frame` objects containing layer and instance data [Nebula.Core/Data/PackageData.cs:60](). |
| `Extensions` | `0x2234` | Registry of required MFX plugins [Nebula.Core/Data/PackageData.cs:44](). |

**Sources:** [Nebula.Core/Data/PackageData.cs:17-75]()

---

## Klik & Play (KNP) Format

The `KNPPackageData` implementation handles legacy projects created with Klik & Play. Unlike modern Fusion files which are often monolithic, KNP projects frequently split data across multiple files using specific extensions for different banks [Nebula.Core/Data/PackageReaders/KNPPackageData.cs:26-35]().

### KNP Data Flow
When a `.gam` file is loaded via `KNPFileReader`, the system attempts to locate adjacent bank files to reconstruct the full project.

**KNP Reconstruction Logic**
1. **.gam**: Main game data, headers, and frame structures [Nebula.Core/Data/PackageReaders/KNPPackageData.cs:27]().
2. **.snd**: External Sound Bank [Nebula.Core/Data/PackageReaders/KNPPackageData.cs:29]().
3. **.mus**: External Music Bank [Nebula.Core/Data/PackageReaders/KNPPackageData.cs:31]().
4. **.img**: External Image Bank [Nebula.Core/Data/PackageReaders/KNPPackageData.cs:33]().
5. **.mtf**: External Font Bank [Nebula.Core/Data/PackageReaders/KNPPackageData.cs:35]().

### Format Specifics
- **Icon Extraction**: KNP icons are stored as raw 32x32 pixel data with RLE compression, which the reader manually converts into a `Bitmap` for the `AppIcon` [Nebula.Core/Data/PackageReaders/KNPPackageData.cs:121-138]().
- **Sound Reconstruction**: KNP sounds are processed through `Sound.FixSoundData()` to ensure they conform to standard RIFF/WAVE structures [Nebula.Core/Data/PackageReaders/KNPPackageData.cs:160]().

**Sources:** [Nebula.Core/Data/PackageReaders/KNPPackageData.cs:15-163](), [Nebula.Core/FileReaders/KNPFileReader.cs:9-41]()

---

## Animation (ANM) Format

The `ANMPackageData` class is used for standalone animation files. These files follow a simplified chunk-based structure similar to `CCN` but are specifically tailored for object animations [Nebula.Core/Data/PackageReaders/ANMPackageData.cs:9-10]().

### ANM Parsing Logic
The reader iterates through a specific number of chunks defined in the file header, initializing them via `Chunk.InitChunk(reader)` and populating them using the standard `ReadCCN` pipeline [Nebula.Core/Data/PackageReaders/ANMPackageData.cs:26-34]().

**Sources:** [Nebula.Core/Data/PackageReaders/ANMPackageData.cs:9-37](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAnimations.cs:5-13]()

---

## AGMI (Temporary Image Banks)

`AGMIPackageData` handles `.tmp` or `.agmi` files, which are essentially isolated `ImageBank` exports used during certain build processes or by specific exporters [Nebula.Core/Data/PackageReaders/AGMIPackageData.cs:6-7]().

### Implementation Details
- **Header**: Validates a 4-byte ASCII header [Nebula.Core/Data/PackageReaders/AGMIPackageData.cs:11]().
- **Bank Loading**: Immediately invokes `ImageBank.ReadMFA(reader)`, as these files typically lack the complex chunk nesting of full applications [Nebula.Core/Data/PackageReaders/AGMIPackageData.cs:14]().

**Sources:** [Nebula.Core/Data/PackageReaders/AGMIPackageData.cs:6-17](), [Nebula.Core/FileReaders/AGMIFileReader.cs:8-37]()

---

## System Architecture: Reader to Data Mapping

The following diagrams illustrate how different file formats are mapped into the unified `PackageData` structure.

### Format Detection and Initialization
This diagram shows how the `IFileReader` implementations interact with their respective `PackageData` specialized classes.

```mermaid
graph TD
    subgraph "File Readers"
        KNPFR["KNPFileReader"]
        ANMFR["ANMFileReader"]
        AGMIFR["AGMIFileReader"]
    end

    subgraph "Package Data Entities"
        KNPPD["KNPPackageData"]
        ANMPD["ANMPackageData"]
        AGMIPD["AGMIPackageData"]
        BasePD["PackageData (Abstract)"]
    end

    KNPFR -- "instantiates" --> KNPPD
    ANMFR -- "instantiates" --> ANMPD
    AGMIFR -- "instantiates" --> AGMIPD

    KNPPD -- "inherits" --> BasePD
    ANMPD -- "inherits" --> BasePD
    AGMIPD -- "inherits" --> BasePD

    KNPFR -- "calls Read()" --> KNPPD
    ANMFR -- "calls Read()" --> ANMPD
    AGMIFR -- "calls Read()" --> AGMIPD
```
**Sources:** [Nebula.Core/FileReaders/IFileReader.cs:7-17](), [Nebula.Core/Data/PackageData.cs:19-74](), [Nebula.Core/FileReaders/KNPFileReader.cs:18-25]()

### KNP Multi-File Aggregation
This diagram details how `KNPPackageData.Read()` aggregates data from multiple disparate files into the single `PackageData` model.

```mermaid
graph LR
    subgraph "Input Files"
        GAM[".gam file"]
        IMG[".img file"]
        SND[".snd file"]
    end

    subgraph "KNPPackageData Methods"
        RG["ReadGameData()"]
        RI["ReadImageBank()"]
        RS["ReadSoundBank()"]
    end

    subgraph "Unified PackageData Model"
        AH["AppHeader"]
        IB["ImageBank"]
        SB["SoundBank"]
    end

    GAM --> RG
    IMG --> RI
    SND --> RS

    RG --> AH
    RI --> IB
    RS --> SB
```
**Sources:** [Nebula.Core/Data/PackageReaders/KNPPackageData.cs:26-35](), [Nebula.Core/Data/PackageReaders/KNPPackageData.cs:40-83](), [Nebula.Core/Data/PackageReaders/KNPPackageData.cs:140-162]()

---

# Page: File Readers

# File Readers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.CLI/Program.cs](Nebula.CLI/Program.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterSample.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterSample.cs)
- [Nebula.Core/FileReaders/AGMIFileReader.cs](Nebula.Core/FileReaders/AGMIFileReader.cs)
- [Nebula.Core/FileReaders/ANMFileReader.cs](Nebula.Core/FileReaders/ANMFileReader.cs)
- [Nebula.Core/FileReaders/APKFileReader.cs](Nebula.Core/FileReaders/APKFileReader.cs)
- [Nebula.Core/FileReaders/CCNFileReader.cs](Nebula.Core/FileReaders/CCNFileReader.cs)
- [Nebula.Core/FileReaders/EXEFileReader.cs](Nebula.Core/FileReaders/EXEFileReader.cs)
- [Nebula.Core/FileReaders/IFileReader.cs](Nebula.Core/FileReaders/IFileReader.cs)
- [Nebula.Core/FileReaders/IPAFileReader.cs](Nebula.Core/FileReaders/IPAFileReader.cs)
- [Nebula.Core/FileReaders/KNPFileReader.cs](Nebula.Core/FileReaders/KNPFileReader.cs)
- [Nebula.Core/FileReaders/MFAFileReader.cs](Nebula.Core/FileReaders/MFAFileReader.cs)
- [Nebula.Core/FileReaders/OpenFileReader.cs](Nebula.Core/FileReaders/OpenFileReader.cs)

</details>



The **File Reader** system in NebulaFD provides a polymorphic interface for loading Clickteam Fusion applications from various container formats across multiple platforms. Each reader implementation is responsible for locating the core game data (typically a `.ccn` or `.ccj` payload), extracting platform-specific assets like icons and fonts, and populating a `PackageData` object.

### The IFileReader Interface

All file readers implement the `IFileReader` interface [Nebula.Core/FileReaders/IFileReader.cs:7-17](). This interface ensures that the CLI and other tools can interact with any supported format through a standardized set of methods and properties.

| Member | Description |
| :--- | :--- |
| `Name` | The display name of the reader (e.g., "APK", "Normal EXE"). |
| `Icons` | A dictionary mapping sizes (16, 32, 64, etc.) to `Bitmap` objects extracted from the source. |
| `LoadGame()` | The primary entry point that takes a `ByteReader` and populates the internal `PackageData`. |
| `getPackageData()` | Returns the populated `PackageData` (e.g., `CCNPackageData` or `MFAPackageData`). |

### Reader Selection and Auto-Detection

The Nebula CLI allows users to either manually select a reader or use the `AutoDetectReader()` logic [Nebula.CLI/Program.cs:104-145](). Detection is primarily driven by file extensions, but some readers perform deeper inspection, such as checking for the `wwww` signature to identify unpacked applications [Nebula.Core/FileReaders/CCNFileReader.cs:28-32]().

#### Reader Inheritance and Flow
The following diagram illustrates how the `Program` class interacts with the `IFileReader` implementations to transition from a raw file to a structured `PackageData` entity.

**Reader Initialization Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input"]
        Detect["Format Detection"]
        Load["Game Loading"]
    end

    subgraph "Code Entity Space"
        CLI["Nebula.CLI.Program"]
        IFR["IFileReader Interface"]
        CCN["CCNFileReader"]
        EXE["EXEFileReader"]
        APK["APKFileReader"]
        PKD["PackageData"]
    end

    User --> CLI
    CLI -- "SelectReader()" --> Detect
    Detect -- "instantiates" --> IFR
    IFR <|-- CCN
    IFR <|-- EXE
    IFR <|-- APK
    CLI -- "LoadGame()" --> IFR
    IFR -- "populates" --> PKD
```
Sources: [Nebula.CLI/Program.cs:59-102](), [Nebula.Core/FileReaders/IFileReader.cs:7-17](), [Nebula.Core/FileReaders/CCNFileReader.cs:19-26]()

---

### Desktop File Readers

Desktop readers handle formats targeting Windows and generic runtime environments. These readers often involve complex parsing of executable structures to find embedded data.

*   **CCNFileReader**: The standard reader for standalone `.ccn` or `.ccj` files [Nebula.Core/FileReaders/CCNFileReader.cs:8-46](). It also detects "Unpacked" EXEs where the data is stored in an external `.dat` file.
*   **EXEFileReader**: Parses Windows Portable Executable (PE) files. It calculates the entry point to find the embedded CCN payload [Nebula.Core/FileReaders/EXEFileReader.cs:131-164]() and extracts application icons using the `TsudaKageyu` library [Nebula.Core/FileReaders/EXEFileReader.cs:85-115]().
*   **MFAFileReader**: Specifically for source `.mfa` files, populating `MFAPackageData` instead of the standard runtime data [Nebula.Core/FileReaders/MFAFileReader.cs:9-37]().
*   **KNPFileReader**: Supports Klik & Play games by looking for `.gam` and `.img` file pairs [Nebula.Core/FileReaders/KNPFileReader.cs:9-40]().

For details, see [Desktop File Readers](#5.1).

---

### Mobile File Readers

Mobile readers are designed to traverse compressed archive formats (APK for Android, IPA for iOS) to extract the runtime data and handle platform-specific asset mapping.

*   **APKFileReader**: Opens Android packages as `ZipArchive` objects [Nebula.Core/FileReaders/APKFileReader.cs:30](). It searches for `.ccn` files in `assets/` or `raw/` directories and maps external `.mp3` or `.ogg` files to the `SoundBank.ExternalFiles` dictionary [Nebula.Core/FileReaders/APKFileReader.cs:42-49]().
*   **IPAFileReader**: Handles iOS applications, extracting `.cci` payloads [Nebula.Core/FileReaders/IPAFileReader.cs:29-36](). It includes specialized logic to handle iOS icon color matrix transformations [Nebula.Core/FileReaders/IPAFileReader.cs:51-71]().

**Mobile Asset Resolution**
```mermaid
graph LR
    subgraph "APK/IPA Archive"
        CCN_File[".ccn / .cci"]
        Assets["/assets/sounds/"]
        Fonts["/fonts/*.ttf"]
    end

    subgraph "NebulaCore State"
        APK_Reader["APKFileReader"]
        SB["SoundBank.ExternalFiles"]
        FB["TrueTypeFontBank"]
    end

    APK_Reader -- "Extracts" --> CCN_File
    Assets -- "Populates" --> SB
    Fonts -- "Populates" --> FB
```
Sources: [Nebula.Core/FileReaders/APKFileReader.cs:31-54](), [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterSample.cs:25-30]()

For details, see [Mobile File Readers](#5.2).

---

### Other Specialized Readers

*   **OpenFileReader**: Designed for HTML5 and XNA exports. It handles ZIP-based structures where resources (images, sounds) are stored as individual files in a `resources/` folder rather than embedded chunks [Nebula.Core/FileReaders/OpenFileReader.cs:9-84]().
*   **ANM / AGMI Readers**: Handle specialized animation and temporary data formats, populating `ANMPackageData` and `AGMIPackageData` respectively [Nebula.Core/FileReaders/ANMFileReader.cs:8-37](), [Nebula.Core/FileReaders/AGMIFileReader.cs:8-37]().

Sources: [Nebula.Core/FileReaders/IFileReader.cs:1-17](), [Nebula.Core/FileReaders/EXEFileReader.cs:12-178](), [Nebula.Core/FileReaders/APKFileReader.cs:12-114](), [Nebula.Core/FileReaders/OpenFileReader.cs:9-84](), [Nebula.CLI/Program.cs:104-145]()

---

# Page: Desktop File Readers

# Desktop File Readers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.CLI/Program.cs](Nebula.CLI/Program.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameHeader.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameHeader.cs)
- [Nebula.Core/FileReaders/AGMIFileReader.cs](Nebula.Core/FileReaders/AGMIFileReader.cs)
- [Nebula.Core/FileReaders/ANMFileReader.cs](Nebula.Core/FileReaders/ANMFileReader.cs)
- [Nebula.Core/FileReaders/CCNFileReader.cs](Nebula.Core/FileReaders/CCNFileReader.cs)
- [Nebula.Core/FileReaders/EXEFileReader.cs](Nebula.Core/FileReaders/EXEFileReader.cs)
- [Nebula.Core/FileReaders/IFileReader.cs](Nebula.Core/FileReaders/IFileReader.cs)
- [Nebula.Core/FileReaders/IPAFileReader.cs](Nebula.Core/FileReaders/IPAFileReader.cs)
- [Nebula.Core/FileReaders/KNPFileReader.cs](Nebula.Core/FileReaders/KNPFileReader.cs)
- [Nebula.Core/FileReaders/MFAFileReader.cs](Nebula.Core/FileReaders/MFAFileReader.cs)
- [Nebula.Core/FileReaders/OpenFileReader.cs](Nebula.Core/FileReaders/OpenFileReader.cs)
- [Nebula.Core/FileReaders/PackData.cs](Nebula.Core/FileReaders/PackData.cs)

</details>



The desktop file readers in NebulaFD are responsible for identifying, parsing, and extracting data from various Clickteam Fusion application formats targeting desktop environments. These readers implement the `IFileReader` interface and handle the initial stage of the decompiler pipeline by converting raw binary streams into a structured `PackageData` object.

### The IFileReader Interface

All desktop readers must implement the `IFileReader` interface, which defines the contract for loading games and accessing extracted metadata such as application icons.

| Property/Method | Description |
| :--- | :--- |
| `Name` | The display name of the reader (e.g., "CCN", "Normal EXE"). |
| `Icons` | A dictionary mapping icon sizes to `Bitmap` objects extracted from the source. |
| `FilePath` | The path to the file currently being processed. |
| `LoadGame()` | The primary entry point for reading the file and populating `PackageData`. |
| `getPackageData()` | Returns the populated `PackageData` (usually a `CCNPackageData` or `MFAPackageData`). |

**Sources:** [Nebula.Core/FileReaders/IFileReader.cs:7-17]()

---

### CCNFileReader

The `CCNFileReader` is the standard reader for standalone `.ccn` and `.ccj` files. It also serves as the fallback for "Unpacked" executables where the game data has been separated from the runtime.

*   **Unpacked Detection:** It checks for the `wwww` magic bytes at the start of a file to determine if it is an unpacked runtime. [Nebula.Core/FileReaders/CCNFileReader.cs:30-30]()
*   **Data Loading:** If flagged as unpacked, it first reads the `PackData` (external files) before parsing the main CCN structures. [Nebula.Core/FileReaders/CCNFileReader.cs:22-25]()

**Sources:** [Nebula.Core/FileReaders/CCNFileReader.cs:8-45]()

---

### EXEFileReader

The `EXEFileReader` is the most complex desktop reader. It handles Windows Portable Executable (PE) files that contain embedded Fusion data.

#### Implementation Details
1.  **Entry Point Calculation:** It parses the PE header to skip the runtime executable code and find the Fusion "Overlay" where the game data begins. It iterates through PE sections (e.g., `.text`, `.data`, `.reloc`) to calculate the final offset. [Nebula.Core/FileReaders/EXEFileReader.cs:131-164]()
2.  **Icon Extraction:** Uses the `TsudaKageyu.IconExtractor` library to pull icons directly from the EXE resources. It normalizes these into standard sizes (16, 32, 48/64, 128, 256) for use in the decompiler. [Nebula.Core/FileReaders/EXEFileReader.cs:85-115]()
3.  **Unpacked Detection:** If the calculated entry point contains no data, it attempts to locate a `.dat` file with the same name as the EXE. [Nebula.Core/FileReaders/EXEFileReader.cs:32-48]()
4.  **Module Directory:** It attempts to extract the `ModulesDir` from PE resources (Type 6, Name 11) which often points to the extensions directory. [Nebula.Core/FileReaders/EXEFileReader.cs:36-43]()

#### Detection Logic
The `EXEFileReader` includes specialized checks for different Fusion-based runtimes:
*   **Installer Detection:** Checks for the `wwgT` header at the entry point. [Nebula.Core/FileReaders/EXEFileReader.cs:54-62]()
*   **Chowdren Detection:** Scans PE sections for `.gfids` and checks for the existence of `Assets.dat`. [Nebula.Core/FileReaders/EXEFileReader.cs:64-83]()

**Sources:** [Nebula.Core/FileReaders/EXEFileReader.cs:12-177]()

---

### OpenFileReader (ZIP-based)

The `OpenFileReader` handles modern web-based and cross-platform exports (HTML5/XNA) which are typically packaged as ZIP files.

*   **Resource Extraction:** It iterates through the ZIP archive, specifically looking for the `resources/` directory. [Nebula.Core/FileReaders/OpenFileReader.cs:28-30]()
*   **CCN/CCJ Handling:** It extracts `.cc1` files (renaming them to `.ccj`), decompresses them if necessary, and reads them using a standard `ByteReader`. [Nebula.Core/FileReaders/OpenFileReader.cs:32-45]()
*   **External Assets:** It identifies `.png` files in the resources and extracts them to a temporary directory for the `ImageBank` to process. [Nebula.Core/FileReaders/OpenFileReader.cs:52-57]()

**Sources:** [Nebula.Core/FileReaders/OpenFileReader.cs:9-84]()

---

### Specialized Readers

#### MFAFileReader
A direct reader for `.mfa` (source) files. Unlike CCN readers which use `CCNPackageData`, this reader populates `MFAPackageData`. [Nebula.Core/FileReaders/MFAFileReader.cs:9-37]()

#### KNPFileReader
Handles Klik & Play games, which consist of a `.gam` file (logic/header) and a `.img` file (graphics). It expects both files to exist in the same directory. [Nebula.Core/FileReaders/KNPFileReader.cs:9-39](), [Nebula.CLI/Program.cs:138-140]()

#### ANM and AGMI Readers
*   **ANMFileReader:** Specifically for standalone animation files. [Nebula.Core/FileReaders/ANMFileReader.cs:8-37]()
*   **AGMIFileReader:** For temporary/internal AGMI files. [Nebula.Core/FileReaders/AGMIFileReader.cs:8-37]()

---

### Data Flow and Reader Selection

The `Nebula.CLI` handles the selection of these readers through an `AutoDetectReader` method based on file extensions and header signatures.

**Reader Selection Logic**
| Extension | Reader Selected | Logic/Magic Bytes |
| :--- | :--- | :--- |
| `.exe` | `EXEFileReader` | Validates "MZ" signature. |
| `.mfa` | `MFAFileReader` | Standard source format. |
| `.zip` | `OpenFileReader` | Scans for `resources/` folder. |
| `.gam` | `KNPFileReader` | Checks for companion `.img` file. |
| `*` | `CCNFileReader` | Fallback; checks for `wwww` (Unpacked). |

**Sources:** [Nebula.CLI/Program.cs:104-145]()

### Implementation Diagram: Reader Selection and Initialization

The following diagram illustrates how the `Program` class interacts with the `IFileReader` implementations to initialize the `PackageData`.

"Reader Initialization Flow"
```mermaid
graph TD
    subgraph "CLI Entry Space"
        Main["Program.Main()"] --> SpectreMain["Program.SpectreMain()"]
        SpectreMain --> SelectReader["Program.SelectReader()"]
        SelectReader --> AutoDetect["Program.AutoDetectReader()"]
    end

    subgraph "Reader Entity Space"
        AutoDetect -- ".exe" --> EXE["EXEFileReader"]
        AutoDetect -- ".ccn" --> CCN["CCNFileReader"]
        AutoDetect -- ".zip" --> Open["OpenFileReader"]
        
        EXE --> CalcEP["calculateEntryPoint(ByteReader)"]
        EXE --> LoadIco["loadIcons(string)"]
        
        CCN --> CheckUnp["CheckUnpacked(ByteReader)"]
        
        Open --> ZipExt["ZipArchive.Entries"]
    end

    subgraph "Data Space"
        EXE -- "populates" --> CCNPkg["CCNPackageData"]
        CCN -- "populates" --> CCNPkg
        Open -- "populates" --> CCNPkg
        
        CCNPkg --> PackData["PackData.Read(ByteReader)"]
    end
```
**Sources:** [Nebula.CLI/Program.cs:104-145](), [Nebula.Core/FileReaders/EXEFileReader.cs:23-52](), [Nebula.Core/FileReaders/CCNFileReader.cs:19-26](), [Nebula.Core/FileReaders/OpenFileReader.cs:22-70]()

### Logic Flow: PackData and Fusion Version Detection

`PackData` is responsible for reading the embedded file list (external assets) and is often the first place where the Fusion engine version is detected.

"PackData Version Detection"
```mermaid
graph TD
    subgraph "Binary Stream"
        Peek["reader.PeekInt()"]
    end

    subgraph "Logic Space"
        Peek -- "2004318071" --> F25["Fusion 2.5 / 2.0"]
        Peek -- "32639 / 8748" --> Check15["Check Anti-Decompilation"]
        Check15 -- "Success" --> F20["Fusion 2.0"]
        Check15 -- "Failure" --> F15["Fusion 1.5"]
        Peek -- "Short == 1" --> TGF["The Games Factory (1.1)"]
    end

    subgraph "Code Entity Space"
        F25 --> SetF25["NebulaCore.Fusion = 2.5f"]
        F15 --> SetF15["NebulaCore.Fusion = 1.5f"]
        TGF --> SetF11["NebulaCore.Fusion = 1.1f"]
        
        SetF15 --> YuniOff["NebulaCore._yunicode = false"]
        SetF11 --> YuniOff
    end
```
**Sources:** [Nebula.Core/FileReaders/PackData.cs:11-35]()

---

# Page: Mobile File Readers

# Mobile File Readers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterSample.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterSample.cs)
- [Nebula.Core/FileReaders/AGMIFileReader.cs](Nebula.Core/FileReaders/AGMIFileReader.cs)
- [Nebula.Core/FileReaders/ANMFileReader.cs](Nebula.Core/FileReaders/ANMFileReader.cs)
- [Nebula.Core/FileReaders/APKFileReader.cs](Nebula.Core/FileReaders/APKFileReader.cs)
- [Nebula.Core/FileReaders/CCNFileReader.cs](Nebula.Core/FileReaders/CCNFileReader.cs)
- [Nebula.Core/FileReaders/IFileReader.cs](Nebula.Core/FileReaders/IFileReader.cs)
- [Nebula.Core/FileReaders/IPAFileReader.cs](Nebula.Core/FileReaders/IPAFileReader.cs)
- [Nebula.Core/FileReaders/KNPFileReader.cs](Nebula.Core/FileReaders/KNPFileReader.cs)
- [Nebula.Core/FileReaders/MFAFileReader.cs](Nebula.Core/FileReaders/MFAFileReader.cs)
- [Nebula.Core/FileReaders/OpenFileReader.cs](Nebula.Core/FileReaders/OpenFileReader.cs)

</details>



Mobile platform file readers in NebulaFD are specialized implementations of the `IFileReader` interface designed to handle the packaged nature of Android (APK) and iOS (IPA) applications. Unlike desktop readers that often encounter raw `.ccn` or `.exe` files, mobile readers must traverse compressed archives to locate game data, extract embedded assets like fonts and icons, and map externalized audio files.

## APKFileReader (Android)

The `APKFileReader` class manages the extraction of Clickteam Fusion content from Android application packages. It primarily searches for `.ccn` files within the `assets` or `raw` directories of the ZIP-aligned APK.

### Extraction Logic
The reader iterates through the `ZipArchive` entries [Nebula.Core/FileReaders/APKFileReader.cs:31-32](). It looks for specific patterns:
*   **Game Data**: Any file with a `.ccn` extension located in `assets/` or `raw/` is extracted to a temporary file `open.ccj`, read into a `ByteReader`, and then deleted [Nebula.Core/FileReaders/APKFileReader.cs:33-41]().
*   **Audio Assets**: Files with `.mp3`, `.ogg`, or `.wav` extensions in the same directories are read into memory and stored in the `SoundBank.ExternalFiles` dictionary, keyed by their filename without extension [Nebula.Core/FileReaders/APKFileReader.cs:42-49]().
*   **Fonts**: `.ttf` files found in the `fonts/` directory are processed via `loadFonts()` [Nebula.Core/FileReaders/APKFileReader.cs:51-54]().
*   **Icons**: The reader searches for `ic_launcher.png` or `launcher.png` within various `mipmap` or `drawable` density folders (e.g., `xxxhdpi`) to populate the application's icon set [Nebula.Core/FileReaders/APKFileReader.cs:56-65]().

### Font and Icon Processing
*   **`loadFonts(ZipArchiveEntry entry)`**: Creates a `TrueTypeFont` object, populates it with the raw byte data from the ZIP entry, and adds it to the global `NebulaCore.PackageData.TrueTypeFontBank.Fonts` collection [Nebula.Core/FileReaders/APKFileReader.cs:75-88]().
*   **`loadIcons(Bitmap bmp)`**: Takes the extracted launcher bitmap and generates a standard set of sizes (16x16, 32x32, 48x48, 128x128, 256x256) using the `ResizeImage` utility [Nebula.Core/FileReaders/APKFileReader.cs:91-101]().

**Sources:** [Nebula.Core/FileReaders/APKFileReader.cs:12-114]()

## IPAFileReader (iOS)

The `IPAFileReader` handles iOS application packages. While similar to the APK reader in its use of `ZipArchive`, it looks for `.cci` files (the iOS equivalent of `.ccn`) and handles specific iOS icon naming conventions.

### Extraction Logic
*   **Game Data**: Locates `.cci` files, extracts them to `open.ccj`, and initializes the `CCNPackageData` [Nebula.Core/FileReaders/IPAFileReader.cs:29-36]().
*   **App Name**: Infers the application name from the parent `.app` directory name containing the `.cci` file [Nebula.Core/FileReaders/IPAFileReader.cs:35-35]().
*   **Icons**: Specifically looks for entries starting with `AppIcon60x60@` [Nebula.Core/FileReaders/IPAFileReader.cs:37-40]().

### iOS Icon Color Correction
Unlike the APK reader, the `IPAFileReader` performs a color matrix transformation during `loadIcons()`. It applies a `ColorMatrix` to swap the Red and Blue channels (BGR to RGB) of the extracted iOS icon before resizing it into the standard icon dictionary [Nebula.Core/FileReaders/IPAFileReader.cs:51-78]().

**Sources:** [Nebula.Core/FileReaders/IPAFileReader.cs:11-92]()

## Platform-Specific Sound Resolution

The `ParameterSample` class, which represents a sound playback event in the Clickteam Fusion event system, contains logic that diverges based on the platform flags set by the mobile readers.

### Handle vs. Name Resolution
The `ReadCCN` method behaves differently depending on the `NebulaCore` platform state:
1.  **Mobile/Modern Resolution**: If `NebulaCore.Android` or `NebulaCore.Windows` is true and the build is >= 296, the parameter is added to `SoundBank.SampleParameters` for deferred resolution [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterSample.cs:25-26]().
2.  **Legacy/External Resolution**: For other configurations, it reads a `Yuniversal` string (the sound name). It then maps the numeric `Handle` to this `Name` in the `SoundBank.ExternalFiles` dictionary [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterSample.cs:27-30](). This allows the decompiler to link event-based sound triggers to the external files extracted by the `APKFileReader`.

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterSample.cs:21-31]()

## Technical Diagrams

### Mobile Extraction Pipeline
The following diagram illustrates how mobile readers bridge the gap between compressed application packages and the internal `CCNPackageData` structure.

**Figure 1: Mobile Package Extraction Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        APK["Android APK File"]
        IPA["iOS IPA File"]
        Assets["Game Assets (Sounds/Fonts)"]
    end

    subgraph "Code Entity Space"
        APKReader["APKFileReader"]
        IPAReader["IPAFileReader"]
        Zip["ZipArchive"]
        ExtFiles["SoundBank.ExternalFiles"]
        TTFBank["TrueTypeFontBank"]
        PkgData["CCNPackageData"]
        
        APKReader -- "Traverses" --> Zip
        IPAReader -- "Traverses" --> Zip
        
        Zip -- ".ccn / .cci" --> PkgData
        Zip -- ".mp3 / .ogg / .wav" --> ExtFiles
        Zip -- ".ttf" --> TTFBank
        
        APKReader -- "Sets" --> AndroidFlag["NebulaCore.Android = true"]
    end
```
**Sources:** [Nebula.Core/FileReaders/APKFileReader.cs:31-54](), [Nebula.Core/FileReaders/IPAFileReader.cs:25-41](), [Nebula.Core/FileReaders/APKFileReader.cs:70-70]()

### Sound Parameter Mapping
This diagram shows the relationship between event parameters and the external files extracted during the mobile loading process.

**Figure 2: Sound Handle Resolution Logic**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Event["Sound Playback Event"]
        ExternalSound["Extracted Audio File"]
    end

    subgraph "Code Entity Space"
        PS["ParameterSample"]
        SBEF["SoundBank.ExternalFiles"]
        
        PS -- "ReadCCN()" --> Logic{Check Platform}
        Logic -- "Android/iOS" --> Map["Map Handle to Name"]
        Map -- "Key: Handle.ToString()" --> SBEF
        
        SBEF -- "Value: byte[]" --> ExternalSound
    end
```
**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterSample.cs:21-31](), [Nebula.Core/FileReaders/APKFileReader.cs:48-48]()

## Summary of Reader Differences

| Feature | APKFileReader | IPAFileReader |
| :--- | :--- | :--- |
| **Data Extension** | `.ccn` [APKFileReader.cs:35]() | `.cci` [IPAFileReader.cs:29]() |
| **Search Path** | `assets/` or `raw/` [APKFileReader.cs:33]() | Root of `.app` folder [IPAFileReader.cs:35]() |
| **Icon Source** | `ic_launcher.png` [APKFileReader.cs:57]() | `AppIcon60x60@` [IPAFileReader.cs:37]() |
| **Icon Processing** | Simple Resize [APKFileReader.cs:96]() | BGR to RGB Color Matrix [IPAFileReader.cs:53]() |
| **Audio Mapping** | Populates `ExternalFiles` [APKFileReader.cs:48]() | Not implemented [IPAFileReader.cs:40]() |
| **Platform Flag** | Sets `NebulaCore.Android` [APKFileReader.cs:70]() | N/A |

**Sources:** [Nebula.Core/FileReaders/APKFileReader.cs:12-114](), [Nebula.Core/FileReaders/IPAFileReader.cs:11-92]()

---

# Page: Image Processing

# Image Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs](Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/Image1.5.cs](Nebula.Core/Data/Chunks/BankChunks/Images/Image1.5.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/Image2.5.cs](Nebula.Core/Data/Chunks/BankChunks/Images/Image2.5.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/ImageMFA.cs](Nebula.Core/Data/Chunks/BankChunks/Images/ImageMFA.cs)
- [Nebula.Core/Utilities/ImageTranslatorCPU.cs](Nebula.Core/Utilities/ImageTranslatorCPU.cs)
- [Nebula.Core/Utilities/ImageTranslatorGPU.cs](Nebula.Core/Utilities/ImageTranslatorGPU.cs)

</details>



This page documents the image extraction and translation pipeline in NebulaFD. The system handles reading compressed image data from package files, decompressing it, translating it from various platform-specific graphic modes to standard RGBA format, and exporting to PNG files. The pipeline supports both CPU-based SIMD-optimized translation and GPU-accelerated translation using ILGPU (CUDA/OpenCL).

For details about the underlying image data structures and the class hierarchy, see [Image Data Model](#6.1). For specifics on the SIMD-optimized and GPU-based translation algorithms, see [Translation Pipeline](#6.2).

## Overview

The image processing system operates on images stored in CCN, MFA, and mobile package formats. Images are stored in a compressed format where color data and alpha channel data are often stored with specific padding and alignment requirements. The system identifies the `GraphicMode` (ranging from mode 0 to 9), extracts the raw data, handles decompression (LZX, Zlib, or OPF), and translates it into standard 32-bit RGBA byte arrays.

**Key Components:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `Image` | [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:10-11]() | Abstract base class for all image types with factory and translation logic. |
| `ImageTranslatorCPU` | [Nebula.Core/Utilities/ImageTranslatorCPU.cs:7-8]() | Static utility for CPU-bound image decompression, padding calculation, and mode conversion. |
| `ImageTranslatorGPU` | [Nebula.Core/Utilities/ImageTranslatorGPU.cs:13-14]() | ILGPU-based translation layer for hardware-accelerated image processing. |
| `ImageBank` | [Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs]() | Central repository for managing and loading image assets. |

Sources: [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs](), [Nebula.Core/Utilities/ImageTranslatorCPU.cs](), [Nebula.Core/Utilities/ImageTranslatorGPU.cs]()

## Pipeline Architecture

The image pipeline bridges the gap between raw binary data in package files and usable `System.Drawing.Bitmap` objects.

```mermaid
graph TB
    subgraph "Input Sources"
        CCN["CCN ImageBank"]
        MFA["MFA ImageBank"]
        APK["Mobile (APK/IPA)"]
    end
    
    subgraph "Code Entity: Data Model"
        NewImage["Image.NewImage() Factory"]
        I15["Image15"]
        I25["Image25"]
        IMFA["ImageMFA"]
        IMob["ImageMobile"]
    end
    
    subgraph "Code Entity: Translation Layer"
        GetData["Image.GetData()"]
        CPU["ImageTranslatorCPU"]
        GPU["ImageTranslatorGPU"]
        Padding["GetPadding() / GetAlphaPadding()"]
    end
    
    subgraph "Code Entity: Memory & Output"
        Decomp["Decompressor (LZX/Zlib/OPF)"]
        BmpCache["Image.BitmapCache"]
        PNG["PNG Export"]
    end
    
    CCN --> NewImage
    MFA --> NewImage
    APK --> NewImage
    
    NewImage --> I15
    NewImage --> I25
    NewImage --> IMFA
    NewImage --> IMob
    
    I15 & I25 & IMFA & IMob --> GetData
    GetData --> Padding
    
    GetData -->|"Parameters.GPUAcceleration == false"| CPU
    GetData -->|"Parameters.GPUAcceleration == true"| GPU
    
    CPU & GPU --> Decomp
    Decomp --> BmpCache
    BmpCache --> PNG
```

**Diagram: Image Processing Pipeline Architecture**

Sources: [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:61-76,78-137,139-173](), [Nebula.Core/Utilities/ImageTranslatorCPU.cs:9-37](), [Nebula.Core/Utilities/ImageTranslatorGPU.cs:133-163]()

## Graphic Modes and Formats

NebulaFD supports a wide array of graphic modes used across different Clickteam Fusion runtimes. The `GraphicMode` field [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:34]() determines how `GetData()` [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:78-137]() routes the translation logic.

| Mode | Description | Code Implementation |
|------|-------------|---------------------|
| **0-2** | Android/iOS Transparency (4bpp, 4444, 5551) | `ImageTranslatorCPU.AndroidMode0-2ToRGBA` |
| **3** | Palette-based (CCN) or Android Non-Transparent | `ImageTranslatorCPU.ColorPaletteToRGBA` |
| **4** | Standard 24-bit BGR with optional Alpha mask | `ImageTranslatorCPU.Normal24BitMaskedToRGBA` |
| **5** | Android JPEG | `ImageTranslatorCPU.AndroidMode5ToRGBA` |
| **6-7** | 15-bit / 16-bit High Color | `ImageTranslatorCPU.Normal16BitToRGBA` |
| **8** | Fusion 2.5+ 32-bit RGBA | `ImageTranslatorCPU.TwoFivePlusToRGBA` |
| **9** | Flash 32-bit (Big Endian) | `ImageTranslatorCPU.FlashToRGBA` |

Sources: [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:13-27,84-135]()

## Translation Pipeline

The translation pipeline is responsible for de-interleaving color channels and removing platform-specific padding.

### CPU Translation (SIMD Optimized)
The `ImageTranslatorCPU` handles standard decompression and conversion. It calculates padding based on the `GraphicMode` and Fusion version to ensure rows are correctly aligned. For example, standard 24-bit images calculate padding to align BGR data on specific byte boundaries [Nebula.Core/Utilities/ImageTranslatorCPU.cs:9-37]().

### GPU Translation (ILGPU)
When `Parameters.GPUAcceleration` is enabled, the system offloads translation to the GPU. It uses ILGPU to load kernels like `GetNormal24BitMaskedToRGBAKernel` [Nebula.Core/Utilities/ImageTranslatorGPU.cs:79-131](). This is particularly effective for large image banks, as it parallelizes the per-pixel conversion from BGR+Alpha to RGBA.

```mermaid
graph LR
    subgraph "ImageTranslatorGPU Execution"
        Alloc["Accelerator.Allocate1D (deviceData)"]
        Kernel["LoadAutoGroupedStreamKernel"]
        Sync["Accelerator.Synchronize()"]
        Copy["deviceOutput.CopyToCPU()"]
    end
    
    subgraph "Kernel Logic"
        Pos["Calculate x, y, position"]
        Flip["Flip BGR to RGB"]
        Alpha["Apply Alpha or TransparentColor"]
        Write["Write to output View"]
    end
    
    Alloc --> Kernel
    Kernel --> Pos
    Pos --> Flip
    Flip --> Alpha
    Alpha --> Write
    Write --> Sync
    Sync --> Copy
```

**Diagram: GPU Translation Logic Flow**

Sources: [Nebula.Core/Utilities/ImageTranslatorGPU.cs:79-131,133-163]()

## Memory and Decompression

Images are often stored compressed using Zlib or LZX. The `ReadCCN` and `ReadMFA` implementations for various image types (e.g., `Image25`, `ImageMFA`) handle the initial decompression of the image metadata and the subsequent decompression of the `ImageData` block.

- **Image25/ImageMFA**: Uses `Decompressor.DecompressBlock` to extract the image header and then checks the `LZX` flag to determine if the pixel data needs further decompression [Nebula.Core/Data/Chunks/BankChunks/Images/Image2.5.cs:18-38](), [Nebula.Core/Data/Chunks/BankChunks/Images/ImageMFA.cs:17-34]().
- **Image15**: Uses `Decompressor.DecompressOPFBlock` for Fusion 1.5 specific compression [Nebula.Core/Data/Chunks/BankChunks/Images/Image1.5.cs:21]().

Sources: [Nebula.Core/Data/Chunks/BankChunks/Images/Image2.5.cs:18-38](), [Nebula.Core/Data/Chunks/BankChunks/Images/ImageMFA.cs:17-34](), [Nebula.Core/Data/Chunks/BankChunks/Images/Image1.5.cs:21]()

***

**Child Pages:**
* [Image Data Model](#6.1) — Detailed class hierarchy and property definitions.
* [Translation Pipeline](#6.2) — Deep dive into CPU SIMD and GPU kernel implementations.

---

# Page: Image Data Model

# Image Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/BankChunks/Fonts/FontBank.cs](Nebula.Core/Data/Chunks/BankChunks/Fonts/FontBank.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Fonts/FontOffsets.cs](Nebula.Core/Data/Chunks/BankChunks/Fonts/FontOffsets.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs](Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/Image1.5.cs](Nebula.Core/Data/Chunks/BankChunks/Images/Image1.5.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/Image2.5.cs](Nebula.Core/Data/Chunks/BankChunks/Images/Image2.5.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/ImageFlash.cs](Nebula.Core/Data/Chunks/BankChunks/Images/ImageFlash.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/ImageMFA.cs](Nebula.Core/Data/Chunks/BankChunks/Images/ImageMFA.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/ImageMobile.cs](Nebula.Core/Data/Chunks/BankChunks/Images/ImageMobile.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/ImageOffsets.cs](Nebula.Core/Data/Chunks/BankChunks/Images/ImageOffsets.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundOffsets.cs](Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundOffsets.cs)
- [Nebula.Core/Utilities/ImageTranslatorCPU.cs](Nebula.Core/Utilities/ImageTranslatorCPU.cs)
- [Nebula.Core/Utilities/ImageTranslatorGPU.cs](Nebula.Core/Utilities/ImageTranslatorGPU.cs)

</details>



## Purpose and Scope

This document describes the image data model used in NebulaFD to represent graphical assets extracted from Clickteam Fusion package files. The model provides a polymorphic hierarchy through the `Image` abstract class, supporting diverse platform-specific formats (Windows, Android, iOS, Flash) and version-specific storage (Fusion 1.5, 2.0, 2.5, 2.5+).

This page covers the structure, properties, and factory-based instantiation of image objects. For information about the pixel-level conversion and decompression logic, see [6.2 Translation Pipeline]().

---

## Image Abstract Class Hierarchy

The image data model uses an abstract base class pattern where `Image` defines the common interface, and specialized subclasses handle binary parsing logic unique to specific runtimes or platforms.

```mermaid
classDiagram
    class Image {
        <<abstract>>
        +uint Handle
        +short Width
        +short Height
        +byte GraphicMode
        +BitDict Flags
        +Color TransparentColor
        +byte[] ImageData
        +NewImage()$ Image
        +GetData() byte[]
        +GetBitmap() Bitmap
    }
    
    class Image15 {
        +ReadCCN(ByteReader)
    }
    class Image25 {
        +ReadCCN(ByteReader)
    }
    class Image25Plus {
        +ReadCCN(ByteReader)
    }
    class ImageMFA {
        +ReadMFA(ByteReader)
    }
    class ImageFlash {
        +ReadCCN(ByteReader)
    }
    class ImageMobile {
        +ReadCCN(ByteReader)
    }

    Image <|-- Image15 : "Fusion 1.5"
    Image <|-- Image25 : "Fusion 2.0/2.5"
    Image <|-- Image25Plus : "Fusion 2.5+ (Optimized)"
    Image <|-- ImageMFA : "MFA Format"
    Image <|-- ImageFlash : "Flash Runtime"
    Image <|-- ImageMobile : "Android/iOS"
```

**Sources:** [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:10-76](), [Nebula.Core/Data/Chunks/BankChunks/Images/Image1.5.cs:5-6](), [Nebula.Core/Data/Chunks/BankChunks/Images/Image2.5.cs:5-6](), [Nebula.Core/Data/Chunks/BankChunks/Images/ImageMFA.cs:6-7](), [Nebula.Core/Data/Chunks/BankChunks/Images/ImageFlash.cs:6-7](), [Nebula.Core/Data/Chunks/BankChunks/Images/ImageMobile.cs:5-6]()

---

## The NewImage() Factory

Because Clickteam Fusion uses significantly different image storage structures across platforms, NebulaFD uses a static factory method `NewImage()` to instantiate the correct subclass based on the global `NebulaCore` state.

| Condition | Implementation |
|-----------|----------------|
| `NebulaCore.MFA == true` | `ImageMFA` |
| `NebulaCore.Android` or `NebulaCore.iOS` | `ImageMobile` |
| `NebulaCore.Flash` | `ImageFlash` |
| `NebulaCore.Fusion == 1.5f` | `Image15` |
| `OptimizeImageSize` Flag & `Fusion > 2.0f` | `Image25Plus` |
| Default | `Image25` |

**Sources:** [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:61-76]()

---

## Image Properties

Every `Image` object contains metadata defining its dimensions, identification, and coordinate points used by the Fusion engine.

| Property | Type | Description |
|----------|------|-------------|
| `Handle` | `uint` | Unique ID used by objects and animations to reference this image. |
| `Width` / `Height` | `short` | Dimensions in pixels. |
| `GraphicMode` | `byte` | Defines pixel format (0-9). See [Graphic Modes](#graphic-modes). |
| `HotspotX` / `Y` | `short` | The pivot point for rotation and positioning. |
| `ActionPointX` / `Y`| `short` | The coordinate where projectiles or child objects are spawned. |
| `TransparentColor` | `Color` | The RGB value treated as transparent if the `Alpha` flag is absent. |
| `ImageData` | `byte[]` | Raw pixel data, often compressed or RLE-encoded. |

**Sources:** [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:29-41]()

---

## BitDict Flags

The `Flags` property uses a `BitDict` to manage boolean storage characteristics.

| Flag | Description |
|------|-------------|
| `RLE` / `RLEW` / `RLET` | Run-Length Encoding variants used for data compression. |
| `LZX` | Indicates the image uses Zlib/LZX block compression. |
| `Alpha` | Indicates the presence of an 8-bit alpha channel mask. |
| `RGBA` | Direct 32-bit color storage. |

**Sources:** [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:45-54]()

---

## Graphic Modes

The `GraphicMode` byte determines how the `ImageData` buffer is interpreted by the `ImageTranslator`.

| Mode | Platform | Description |
|------|----------|-------------|
| 0 | Android | 4 bytes per pixel (RGBA 8888) |
| 1 | Android | 2 bytes per pixel (RGBA 4444) |
| 2 | Android | 2 bytes per pixel (RGBA 5551) |
| 3 | Android/PC | Android: 3bpp (RGB 888). PC: 8-bit Indexed (Palette). |
| 4 | Normal | 24-bit BGR with optional 8-bit Alpha mask at the end. |
| 6 | Normal | 15-bit color (555). |
| 7 | Normal | 16-bit color (565). |
| 8 | 2.5+ | 32-bit RGBA. |
| 9 | Flash | 32-bit ARGB (reversed mode 8). |

**Sources:** [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:13-27](), [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:84-135]()

---

## ImageBank and Offsets

Images are managed via the `ImageBank`, which contains a dictionary of `Image` objects keyed by their `Handle`. In CCN files, images are often referenced by an `ImageOffsets` chunk containing pointers into the bank data.

```mermaid
sequenceDiagram
    participant Reader as "ByteReader"
    participant Offsets as "ImageOffsets Chunk"
    participant Bank as "ImageBank"
    participant Factory as "Image.NewImage()"
    
    Offsets->>Reader: "ReadInt[] (Offsets)"
    loop For each Offset
        Offsets->>Factory: "Request New Instance"
        Factory-->>Offsets: "Return ImageSubclass"
        Offsets->>Reader: "Seek(Offset)"
        Offsets->>ImageSubclass: "ReadCCN(Reader)"
        ImageSubclass->>Bank: "Register(Handle, this)"
    end
```

**Sources:** [Nebula.Core/Data/Chunks/BankChunks/Images/ImageOffsets.cs:17-43](), [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:61-76]()

---

## Implementation Details: Image25 (Standard PC)

The `Image25` implementation used for standard Fusion 2.0/2.5 files demonstrates the typical parsing flow:

1. **Handle Adjustment**: In builds >= 284, the handle read from the file is decremented [Nebula.Core/Data/Chunks/BankChunks/Images/Image2.5.cs:10-11]().
2. **Block Decompression**: The entire image header and data block is decompressed from a Zlib stream [Nebula.Core/Data/Chunks/BankChunks/Images/Image2.5.cs:18]().
3. **LZX Handling**: If the `LZX` flag is set within the internal header, a second pass of decompression is performed specifically for the `ImageData` [Nebula.Core/Data/Chunks/BankChunks/Images/Image2.5.cs:32-36]().
4. **Threading**: To improve performance, image parsing is wrapped in `Task` objects and added to the `ImageBank.TaskManager` [Nebula.Core/Data/Chunks/BankChunks/Images/Image2.5.cs:16-44]().

**Sources:** [Nebula.Core/Data/Chunks/BankChunks/Images/Image2.5.cs:7-45]()

---

# Page: Translation Pipeline

# Translation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/AppChunks/Extensions.cs](Nebula.Core/Data/Chunks/AppChunks/Extensions.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs](Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectProperties.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectProperties.cs)
- [Nebula.Core/Memory/Decompressor.cs](Nebula.Core/Memory/Decompressor.cs)
- [Nebula.Core/Utilities/ImageTranslatorCPU.cs](Nebula.Core/Utilities/ImageTranslatorCPU.cs)
- [Nebula.Core/Utilities/ImageTranslatorGPU.cs](Nebula.Core/Utilities/ImageTranslatorGPU.cs)

</details>



## Purpose and Scope

The Translation Pipeline transforms compressed, masked, or multi-mode image data from Clickteam Fusion package files into standard RGBA format suitable for rendering or export. The pipeline supports both **ImageTranslatorCPU** for standard processing and **ImageTranslatorGPU** (using ILGPU for CUDA/OpenCL) for hardware-accelerated conversion. It handles decompression (LZX/Zlib), padding/alignment calculation, graphic mode conversion (modes 0-9), RLE decoding, BGR+Alpha combining, alpha premultiplication, and PNG export.

For information about the underlying image data structures and properties, see [Image Data Model](#6.1).

---

## Pipeline Overview

The translation pipeline consists of sequential stages that transform proprietary image data into standard RGBA output. The pipeline dynamically selects a translator based on `Parameters.GPUAcceleration` and the image's `GraphicMode`.

```mermaid
graph LR
    subgraph "Stage 1: Data Retrieval"
        [Image.GetData] --> CheckGPU{"GPU Enabled?"}
        CheckGPU -->|"Yes"| [ImageTranslatorGPU]
        CheckGPU -->|"No"| [ImageTranslatorCPU]
    end
    
    subgraph "Stage 2: Decompression & RLE"
        [ImageTranslatorCPU] --> [Decompressor]
        [Decompressor] --> RLE{"RLE Flag?"}
        RLE -->|"Yes"| [RLE_Decoder]
        RLE -->|"No"| [DirectRead]
    end
    
    subgraph "Stage 3: Mode Conversion"
        [DirectRead] --> ModeSwitch{"GraphicMode?"}
        ModeSwitch -->|"Mode 0-5"| [Android_Mobile]
        ModeSwitch -->|"Mode 6-7"| [Normal_15_16Bit]
        ModeSwitch -->|"Mode 8"| [2.5_Plus_32Bit]
        ModeSwitch -->|"Mode 9"| [Flash_BGR]
    end
    
    subgraph "Stage 4: Normalization"
        [Android_Mobile] --> [PrepareForMfa]
        [Normal_15_16Bit] --> [PrepareForMfa]
        [2.5_Plus_32Bit] --> [PrepareForMfa]
    end
    
    subgraph "Stage 5: Output"
        [PrepareForMfa] --> [GetBitmap]
        [GetBitmap] --> [PNG_Export]
    end
```

**Sources:** [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:78-137](), [Nebula.Core/Utilities/ImageTranslatorCPU.cs:47-140](), [Nebula.Core/Utilities/ImageTranslatorGPU.cs:133-163]()

---

## Data Format Specification: Graphic Modes

NebulaFD supports ten distinct graphic modes used across different Fusion runtimes (Windows, Android, iOS, Flash).

| Mode | Platform | Description | Source |
|:---:|---|---|---|
| **0** | Android | 32-bit RGBA (4 bytes per pixel) | [Image.cs:15]() |
| **1** | Android | 16-bit RGBA (4 bits per channel) | [Image.cs:16]() |
| **2** | Android | 16-bit RGBA (5 bits per channel) | [Image.cs:17]() |
| **3** | Android/CCN | 24-bit RGB or 8-bit Palette | [Image.cs:18-20]() |
| **4** | Windows | 24-bit BGR + 8-bit Alpha Mask | [Image.cs:20]() |
| **5** | Android | JPEG Data | [Image.cs:22]() |
| **6** | Windows | 15-bit RGB (5-5-5) | [Image.cs:23]() |
| **7** | Windows | 16-bit RGB (5-6-5) | [Image.cs:24]() |
| **8** | 2.5+ | 32-bit ARGB (8 bits per channel) | [Image.cs:25]() |
| **9** | Flash | 32-bit BGRA (Reversed Mode 8) | [Image.cs:26]() |

**Sources:** [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:13-27]()

---

## Stage 1: Memory Management and Decompression

The pipeline uses `Decompressor` to handle Zlib and LZX streams. To minimize heap allocations, the system utilizes `ArrayPool<byte>` for intermediate buffers during translation.

```mermaid
graph TD
    [Image.GetData] --> [Decompressor.DecompressBlock]
    [Decompressor.DecompressBlock] --> ZlibCheck{"IsZlib?"}
    ZlibCheck -->|"Yes"| [ZLibStream]
    ZlibCheck -->|"No"| [DeflateStream]
    [ZLibStream] --> [OutputBuffer]
    [DeflateStream] --> [OutputBuffer]
```

**Sources:** [Nebula.Core/Memory/Decompressor.cs:58-71](), [Nebula.Core/Memory/Decompressor.cs:73-88]()

---

## Stage 2: Padding and Alignment Calculation

Fusion images often include row padding to align data to 2-byte or 4-byte boundaries. The `GetPadding` and `GetAlphaPadding` functions calculate these offsets based on the `GraphicMode` and `NebulaCore` platform flags.

*   **Color Padding:** Typically `(width * colorModeSize) % 2` or `% 4` depending on the build version and platform. [ImageTranslatorCPU.cs:9-37]()
*   **Alpha Padding:** Usually `(4 - (width % 4)) % 4` for Windows runtimes, while mobile runtimes often use `0` padding. [ImageTranslatorCPU.cs:39-45]()

**Sources:** [Nebula.Core/Utilities/ImageTranslatorCPU.cs:9-45](), [Nebula.Core/Utilities/ImageTranslatorGPU.cs:33-76]()

---

## Stage 3: CPU Translation Pipeline

`ImageTranslatorCPU` implements the core logic for all graphic modes. It uses platform-specific intrinsics (SSE2/AdvSimd) where possible, falling back to scalar loops.

### RLE Decoding
For modes like 4, 7, and 8, Fusion may apply RLE (Run-Length Encoding). The decoder checks for a command byte:
*   `command > 128`: The next pixel is repeated `command - 128` times. [ImageTranslatorCPU.cs:58-61]()
*   `command == 0`: A raw pixel loop follows. [ImageTranslatorCPU.cs:62-63]()

### Normal 24-Bit Masked (Mode 4)
This is the most common Windows format. It combines a 3-byte BGR stream with an optional 1-byte Alpha stream.
1.  **BGR Processing:** Reads 3 bytes, swaps R and B if necessary (Fusion 3.0/Seeded check). [ImageTranslatorCPU.cs:84-95]()
2.  **Transparency:** If no Alpha flag is present, it compares the pixel to `TransparentColor`. [ImageTranslatorCPU.cs:97-103]()
3.  **Alpha Combining:** Appends the Alpha stream bytes to the 4th channel of the output RGBA array. [ImageTranslatorCPU.cs:124-137]()

**Sources:** [Nebula.Core/Utilities/ImageTranslatorCPU.cs:47-140](), [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:45-54]()

---

## Stage 4: GPU Translation Pipeline (ILGPU)

`ImageTranslatorGPU` offloads the heavy pixel-shuffling work to the GPU using **ILGPU**. It supports CUDA and OpenCL backends.

### Kernel Architecture
The GPU implementation uses `LoadAutoGroupedStreamKernel` to compile C# methods into GPU kernels.
*   **Normal24BitMaskedToRGBAKernel:** Each thread processes one pixel (`Index1D i`). It calculates the source `position` including padding, performs RGB flipping, and handles transparency comparisons within the kernel. [ImageTranslatorGPU.cs:83-128]()
*   **Synchronization:** The CPU calls `accelerator.Synchronize()` before copying data back via `deviceOutput.CopyToCPU(output)`. [ImageTranslatorGPU.cs:156-159]()

**Sources:** [Nebula.Core/Utilities/ImageTranslatorGPU.cs:18-32](), [Nebula.Core/Utilities/ImageTranslatorGPU.cs:79-131](), [Nebula.Core/Utilities/ImageTranslatorGPU.cs:133-163]()

---

## Stage 5: Normalization and Export

### PrepareForMfa()
When converting to the MFA format, images must be normalized. This includes ensuring the `GraphicMode` is set to 4 (Windows Standard) and `IsMasked` is true. [Image.cs:158-165]()

### PNG Export
The `GetBitmap()` method converts the internal `colorArray` (RGBA) into a `System.Drawing.Bitmap`.
1.  **LockBits:** Locks the bitmap in `PixelFormat.Format32bppArgb`. [Image.cs:149-151]()
2.  **Marshal.Copy:** Copies the translated `colorArray` directly into the bitmap's memory pointer (`bmpData.Scan0`). [Image.cs:167]()
3.  **UnlockBits:** Releases the bitmap for use in the UI or file system. [Image.cs:168]()

**Sources:** [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:139-173](), [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:184-192]()

---

## Entity Mapping: Code Space to Pipeline Space

This diagram maps the logical pipeline stages to specific classes and methods in the `Nebula.Core` namespace.

```mermaid
classDiagram
    class Image {
        +byte[] ImageData
        +byte GraphicMode
        +GetData()
        +GetBitmap()
    }
    class ImageTranslatorCPU {
        +Normal24BitMaskedToRGBA()
        +Normal16BitToRGBA()
        +AndroidMode0ToRGBA()
        +GetPadding()
    }
    class ImageTranslatorGPU {
        +GetAccelerator()
        +Normal24BitMaskedToRGBA()
        +Normal16BitToRGBA()
    }
    class Decompressor {
        +DecompressBlock()
        +IsZlib()
    }

    Image --> ImageTranslatorCPU : "calls if GPU=false"
    Image --> ImageTranslatorGPU : "calls if GPU=true"
    ImageTranslatorCPU --> Decompressor : "uses for LZX/Zlib"
    ImageTranslatorGPU --> ILGPU_Kernel : "dispatches to"
```

**Sources:** [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:84-135](), [Nebula.Core/Utilities/ImageTranslatorCPU.cs:7-8](), [Nebula.Core/Utilities/ImageTranslatorGPU.cs:13-14](), [Nebula.Core/Memory/Decompressor.cs:12-13]()

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.resources/ObjectIcons/MMFApplication.png](.resources/ObjectIcons/MMFApplication.png)
- [.resources/ObjectIcons/Switch.png](.resources/ObjectIcons/Switch.png)
- [.resources/ObjectIcons/XboxOneExtension.png](.resources/ObjectIcons/XboxOneExtension.png)
- [Nebula.Core/Data/Chunks/AppChunks/BinaryFile.cs](Nebula.Core/Data/Chunks/AppChunks/BinaryFile.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Event.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Event.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/EventGroup.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/EventGroup.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameEvents.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameEvents.cs)

</details>



The Event System in NebulaFD is responsible for parsing, transforming, and serializing the logic of a Clickteam Fusion application. It manages the transition from binary instruction streams (found in CCN and MFA formats) into a structured object hierarchy that represents conditions, actions, and their associated parameters.

### Hierarchy and Container Structure

The system is organized into a nested hierarchy that mirrors the Clickteam Fusion Event Editor structure. The root container for a frame's logic is the `FrameEvents` chunk, which acts as a registry for all event-related data within that specific frame.

| Entity | Code Entity | Role |
| :--- | :--- | :--- |
| **Event List** | `FrameEvents` | High-level container for a frame. Manages `Qualifiers`, `EventGroups`, and the master `Events` list. |
| **Event Line** | `Event` | A single line in the event editor. Contains a list of `Conditions` and `Actions`. |
| **Logic Base** | `ACEventBase` | Shared base class for Conditions and Actions, handling common metadata like `ObjectType` and `Num`. |
| **Logic Unit** | `Condition` / `Action` | Specific logical instructions (e.g., "Start of Frame", "Set Counter"). |
| **Instruction Data** | `Parameter` | The arguments for a condition or action (e.g., specific objects, values, or strings). |

#### Event Architecture Overview
This diagram shows the relationship between the primary event containers and the logic units.

```mermaid
graph TD
    subgraph "Event Container Space"
        FE["FrameEvents (Chunk)"]
        E["Event"]
        EG["EventGroup"]
    end

    subgraph "Logic Entity Space"
        ACEB["ACEventBase"]
        COND["Condition"]
        ACT["Action"]
        PARAM["Parameter"]
    end

    FE -->|"List&lt;Event&gt;"| E
    FE -->|"EventGroup[]"| EG
    E -->|"List&lt;Condition&gt;"| COND
    E -->|"List&lt;Action&gt;"| ACT
    COND --|> ACEB
    ACT --|> ACEB
    ACEB -->|"Parameter[]"| PARAM
```
Sources: [Nebula.Core/Data/Chunks/FrameChunks/FrameEvents.cs:8-28](), [Nebula.Core/Data/Chunks/FrameChunks/Events/Event.cs:6-28](), [Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs:10-44]()

### FrameEvents Container

`FrameEvents` (ID `0x333D`) is the primary chunk responsible for reading the event block. It handles format-specific logic, such as reading the `QualifierJumptable` and managing `EventGroups` (folders) in MFA format.

*   **CCN Reading**: Uses identifiers like `ER>>`, `ERes`, and `ERev` to segment event data [Nebula.Core/Data/Chunks/FrameChunks/FrameEvents.cs:67-127]().
*   **MFA Reading**: Uses identifiers like `Evts`, `Rems` (Comments), and `SPRG` (Groups) [Nebula.Core/Data/Chunks/FrameChunks/FrameEvents.cs:140-174]().
*   **Qualifier Management**: Stores `Qualifier` objects which map groups of objects to a single event reference [Nebula.Core/Data/Chunks/FrameChunks/FrameEvents.cs:18-18]().

### The Event Class

The `Event` class represents a single row in the Event Editor. It contains the core flags that determine how the event is processed by the Fusion runtime.

*   **Event Flags**: Manages properties such as `Once`, `Repeat`, `HasChildren`, and `Grouped` via a `BitDict` [Nebula.Core/Data/Chunks/FrameChunks/Events/Event.cs:8-25]().
*   **Serialization**: Handles the complex task of calculating event sizes (which are written as negative shorts in Fusion) during `WriteMFA` [Nebula.Core/Data/Chunks/FrameChunks/Events/Event.cs:156-178]().

### ACEventBase Logic

`ACEventBase` provides the foundation for both `Condition` and `Action`. It defines how logic units identify themselves and reference other parts of the application.

*   **Identification**: Uses `ObjectType` (the type of object the event belongs to) and `Num` (the opcode/ID of the specific condition or action) [Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs:36-37]().
*   **Object Resolution**: The `GetObject()` method resolves the `ObjectInfo` associated with the event, handling the differences between CCN direct indexing and MFA handle-based indexing [Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs:66-74]().
*   **Metadata Mapping**: Includes helper methods like `GetGlobalValueName()` and `GetMenuItemName()` to translate raw IDs into human-readable strings for tools and debuggers [Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs:76-171]().

#### Data Mapping: Logic to Application State
This diagram illustrates how `ACEventBase` entities resolve their targets within the broader `PackageData` structure.

```mermaid
graph LR
    subgraph "ACEventBase Entity"
        ACE["ACEventBase"]
        OI["ObjectInfo (ID)"]
        PARAM_I["Parameter (Int)"]
    end

    subgraph "Global Application State"
        PD["PackageData"]
        GVN["GlobalValueNames"]
        FI["FrameItems"]
        MB["MenuBar"]
    end

    ACE -->|"GetObject()"| FI
    ACE -->|"GetGlobalValueName()"| GVN
    ACE -->|"GetMenuItemName()"| MB
    FI -.-> PD
    GVN -.-> PD
    MB -.-> PD
```
Sources: [Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs:66-74](), [Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs:76-89](), [Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs:150-171]()

### Child Pages

For detailed technical documentation on the implementation of logic units and their data, see the following child pages:

*   **[Conditions and Actions](#7.1)**: Details the `Condition` and `Action` classes, the `Fix()` transformation pipeline for opcode remapping, and version-specific branching logic.
*   **[Event Parameters](#7.2)**: Covers the `Parameter` base class and its many specialized implementations (Object, Position, Create, Expression, etc.) used to store event arguments.

Sources: [Nebula.Core/Data/Chunks/FrameChunks/FrameEvents.cs:1-10]()

---

# Page: Conditions and Actions

# Conditions and Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Action.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Action.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Condition.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Condition.cs)

</details>



The **Condition** and **Action** classes represent the fundamental building blocks of the Clickteam Fusion event system. These entities encapsulate the logic executed during the runtime's event loop. NebulaFD provides a comprehensive transformation pipeline to normalize these entities across various Fusion versions (1.5, 2.0, 2.5) and builds (specifically handling the significant changes in Build 296), allowing for accurate reconstruction into the MFA format.

### Data Model and Inheritance

Both `Condition` and `Action` inherit from `ACEventBase`, which provides shared metadata such as `ObjectType`, `Num` (opcode), and `ObjectInfo` (instance handle).

| Property | Type | Description |
| :--- | :--- | :--- |
| `ObjectType` | `short` | The type of object the event belongs to (e.g., -1 for System, -2 for Mouse, >=0 for user objects). |
| `Num` | `short` | The specific opcode or ID of the condition/action. |
| `ObjectInfo` | `ushort` | Reference to the object instance in the frame's object list. |
| `Parameters` | `Parameter[]` | Array of parameters associated with the event. |
| `EventFlags` | `BitDict` | Standard flags like "Repeat", "Always", and "Bad". |

**Sources:**
- [Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs:12-43]()
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Condition.cs:9-11]()
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Action.cs:8-13]()

---

### Binary Deserialization (ReadCCN / ReadMFA)

The reading logic branches significantly based on the Fusion version and build number. Build 296 introduced a compressed flag structure (`Flags296`) and modified how `ObjectInfo` is stored for specific types.

#### Build 296 Branching Logic
For modern Fusion 2.5 applications (Build 296+), the `ReadCCN` method performs the following:
1. **Object Mapping**: If `ObjectType` is -7 (Timer) or >= 0 (User Object), it reads a 16-bit `ObjectInfo`.
2. **Flag Mapping**: It reads a single byte `Flags296` and maps bits to the legacy `EventFlags` and `OtherFlags` (e.g., mapping "Negated" and "Always").
3. **Qualifier Registration**: If the `ObjectInfo` has the high bit set (`0x8000`), it registers the object as a Qualifier in the `Parent.Parent.Qualifiers` list.

#### Version Differences
- **Fusion 1.5**: Uses `SByte` (8-bit) for `ObjectType` and `Num`.
- **Fusion 2.0/2.5**: Uses `Short` (16-bit) for `ObjectType` and `Num`.

**Sources:**
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Condition.cs:19-87]()
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Action.cs:15-83]()

---

### The Fix() Transformation Pipeline

The `Fix()` method is a critical transformation layer that normalizes opcodes and data structures from runtime-optimized CCN formats back into editor-compatible MFA formats.

#### Key Transformations:
1. **Opcode Remapping**: MMF 1.5 extension base opcodes (48) are shifted to MMF 2.0+ bases (80).
2. **Condition Expansion**: Certain optimized conditions are expanded. For example, Build 296 "Inlined Loops" are converted from simple integer parameters to full `ParameterExpressions` containing "NebulaLoop#" strings.
3. **Action Normalization**: Actions like "Set effect to Frame" (System Object, Num 32) convert raw `shaderID` values from the `ShaderBank` into human-readable `ParameterString` names.
4. **Action Splitting**: Some CCN actions represent multiple MFA actions. The `Fix()` method can append new actions to the `evntList` provided in the `extraInfo` parameter.

**Sources:**
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Condition.cs:144-189]()
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Action.cs:138-180]()

---

### Qualifier Management

Fusion uses Qualifiers to group objects. In the CCN format, these are often referenced via a bitmask on `ObjectInfo`. NebulaFD manages these through:
1. **Registration**: During `ReadCCN`, if `(ObjectInfo & 0x8000) != 0`, the qualifier is added to the frame's global qualifier list.
2. **QualifierJumptable**: During `WriteMFA`, the system uses a `QualifierJumptable` to map the runtime `ObjectInfo` back to the specific MFA qualifier index.

**Sources:**
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Condition.cs:69-82]()
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Action.cs:115-116]()

---

### Human-Readable Mapping (ToString)

The `ACEventBase` class provides utility methods to resolve raw IDs into the labels seen in the Fusion Event Editor.

| Method | Resolution Logic |
| :--- | :--- |
| `GetGlobalValueName` | Maps `ParameterInt` to `GlobalValueNames` bank or generates "Global Value A-Z". |
| `GetObjectAlterableValueName` | Accesses `ObjectCommon` properties to find custom names for alterable values. |
| `GetMenuItemName` | Traverses the `MenuBar` chunk to find labels associated with Menu IDs. |
| `GetKeyboardKey` | Maps virtual key codes (e.g., `0x08`) to strings (e.g., "Backspace"). |

**Sources:**
- [Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs:76-184]()

---

### Data Flow Diagrams

#### Event Deserialization and Transformation
This diagram shows how raw bytes are transformed into high-level event objects.

Title: CCN to MFA Event Pipeline
```mermaid
graph TD
    subgraph "Binary Space"
        A["ByteReader (CCN)"] --> B["ReadCCN()"]
    end

    subgraph "Logic Space (Condition/Action)"
        B --> C{"NebulaCore.Build >= 296?"}
        C -- "Yes" --> D["Parse Flags296"]
        C -- "No" --> E["Parse Legacy Flags"]
        
        D --> F["Register Qualifier"]
        E --> G["Read Parameters"]
        F --> G
        
        G --> H["Fix() Transformation"]
    end

    subgraph "Normalization Space"
        H --> I["Opcode Remapping"]
        H --> J["Parameter Expansion"]
        H --> K["Action Splitting"]
    end

    I & J & K --> L["MFA-Ready Event Object"]
```
**Sources:**
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Condition.cs:19-87]()
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Action.cs:15-83]()

#### Natural Language to Code Entity Mapping
This diagram bridges the gap between Fusion Editor concepts and the NebulaFD class structure.

Title: Event Editor to Code Entity Mapping
```mermaid
graph LR
    subgraph "Fusion Editor Concept"
        A["Event Line"]
        B["Object Icon"]
        C["Condition (Check)"]
        D["Action (Do)"]
        E["Alterable Value Name"]
    end

    subgraph "NebulaFD Code Entities"
        A --> F["Event Class"]
        B --> G["ACEventBase.ObjectType"]
        C --> H["Condition Class"]
        D --> I["Action Class"]
        E --> J["ACEventBase.GetObjectAlterableValueName()"]
    end

    subgraph "Data Sources"
        G --> K["ObjectInfo Chunks"]
        J --> L["ObjectCommon.ObjectAlterableValues"]
    end
```
**Sources:**
- [Nebula.Core/Data/Chunks/FrameChunks/Events/ACEventBase.cs:112-129]()
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Condition.cs:9-11]()
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Action.cs:8-13]()

### Serialization (WriteMFA)

Writing to MFA requires a two-pass approach using a temporary `ByteWriter` to calculate the chunk size before writing to the main stream.

1. **Jumptable Lookup**: Checks `QualifierJumptable` to translate `ObjectInfo`.
2. **Buffer Creation**: Writes `ObjectType`, `Num`, and flags to a `MemoryStream`.
3. **Parameter Recursive Write**: Calls `parameter.WriteMFA()` for each parameter in the array.
4. **Final Flush**: Writes the total size (ushort) followed by the buffered content to the main `ByteWriter`.

**Sources:**
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Action.cs:113-136]()
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Condition.cs:118-142]()

---

# Page: Event Parameters

# Event Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/AppChunks/MenuItem.cs](Nebula.Core/Data/Chunks/AppChunks/MenuItem.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Fonts/Font.cs](Nebula.Core/Data/Chunks/BankChunks/Fonts/Font.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameter.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameter.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/Expressions/ExpressionDouble.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/Expressions/ExpressionDouble.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/Expressions/ExpressionString.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/Expressions/ExpressionString.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterChildEvent.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterChildEvent.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterChunk.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterChunk.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterColor.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterColor.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterCreate.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterCreate.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterExpression.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterExpression.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterExpressions.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterExpressions.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterFile.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterFile.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterGroup.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterGroup.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterGroupPointer.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterGroupPointer.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterInt.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterInt.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterMovement.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterMovement.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterObject.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterObject.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterPosition.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterPosition.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterSample.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterSample.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterShoot.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterShoot.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterString.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterString.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterTimer.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterTimer.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterVariable.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterVariable.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterVariables.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterVariables.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAlterableValues.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAlterableValues.cs)
- [Nebula.Core/FileReaders/APKFileReader.cs](Nebula.Core/FileReaders/APKFileReader.cs)
- [Nebula.Core/Utilities/Utilities.cs](Nebula.Core/Utilities/Utilities.cs)

</details>



The Parameter system in NebulaFD handles the diverse set of data associated with Event Conditions and Actions. Parameters range from simple primitive types (integers, strings) to complex structures involving object references, coordinate positions, and nested mathematical expressions.

## The Parameter Architecture

Parameters are structured as a wrapper-data pattern. The `Parameter` class acts as a generic container that identifies the parameter type via a `Code` and delegates the actual parsing and serialization to a specialized `ParameterChunk` subclass.

### Class Hierarchy

```mermaid
classDiagram
    class Chunk {
        <<abstract>>
    }
    class Parameter {
        +int Code
        +ParameterChunk Data
        +ReadCCN(ByteReader)
        +WriteMFA(ByteWriter)
    }
    class ParameterChunk {
        +Chunk Parent
        +ReadCCN(ByteReader)
        +WriteMFA(ByteWriter)
    }
    
    Chunk <|-- Parameter
    Parameter *-- ParameterChunk
    ParameterChunk <|-- ParameterObject
    ParameterChunk <|-- ParameterPosition
    ParameterChunk <|-- ParameterExpressions
    ParameterChunk <|-- ParameterSample
    ParameterChunk <|-- ParameterVariables
```
**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameter.cs:6-9](), [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterChunk.cs:1-10]()

### Parameter Resolution Logic
When reading a CCN file, the `Parameter.ReadCCN` method determines the appropriate `ParameterChunk` implementation based on the `Code` field.

| Code | Implementation Class | Description |
| :--- | :--- | :--- |
| 1 | `ParameterObject` | References to Active or Background objects |
| 2, 42 | `ParameterTimer` | Time-based event values |
| 6, 7, 35, 36 | `ParameterSample` | Sound effects and music references |
| 9 | `ParameterCreate` | Data for creating new object instances |
| 15, 22, 27... | `ParameterExpressions` | Container for complex math/string expressions |
| 16, 21 | `ParameterPosition` | Coordinates, layers, and relative offsets |
| 18 | `ParameterShoot` | Projectile-specific creation data |
| 33 | `ParameterFile` | External file paths |
| 38 | `ParameterGroup` | Event group header data |
| 39 | `ParameterGroupPointer` | Jump pointers for event groups |
| 68 | `ParameterVariables` | Multi-variable assignments |

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameter.cs:23-51]()

---

## Core Parameter Types

### ParameterObject
Used by conditions and actions to target specific objects or Qualifiers (groups of objects). It maps internal CCN `ObjectInfo` handles to MFA-compatible identifiers using the `QualifierJumptable`.

*   **Key Fields:** `ObjectInfoList`, `ObjectInfo`, `ObjectType`.
*   **Resolution:** Uses `GetQualifierName` to resolve standard Fusion groups (e.g., "Group.Good", "Group.Enemies") based on bitwise flags [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterObject.cs:56-184]().

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterObject.cs:7-23]()

### ParameterPosition
Handles spatial data for object placement. It supports both absolute frame coordinates and relative offsets from other objects.

*   **Flags:** `OffsetFromDirection`, `OffsetFromActionPoint`, `InheritDirection` [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterPosition.cs:10-15]().
*   **Data:** Stores `X`, `Y`, `Slope`, `Angle`, `Direction`, and the target `Layer` [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterPosition.cs:17-25]().

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterPosition.cs:8-44]()

### ParameterSample
Manages sound assets. In modern builds (Build >= 296), sound parameters are registered globally in the `SoundBank.SampleParameters` list.

*   **Logic:** If the build is older or non-desktop, it treats the sample as an external file, mapping the `Handle` to a filename string in `SoundBank.ExternalFiles` [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterSample.cs:25-30]().

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterSample.cs:7-31]()

### ParameterVariables
A complex parameter type that handles up to 4 simultaneous variable operations (Alterable Values/Flags). It uses `BitDict` to track which variables exist and whether they are Global or Double-precision.

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterVariables.cs:5-50]()

---

## Expressions System

`ParameterExpressions` serves as a container for one or more `ParameterExpression` chunks. These represent the "Formula" logic in Clickteam Fusion (e.g., `X("Object") + 5`).

### Expression Data Flow

```mermaid
flowchart LR
    subgraph "Parameter Container"
        PEs["ParameterExpressions"]
    end
    
    subgraph "Expression Individual"
        PE["ParameterExpression"]
        EC["ExpressionChunk"]
    end
    
    PEs -- contains --> PE
    PE -- "holds" --> EC
    
    EC -- "Specialized as" --> EInt["ExpressionInt"]
    EC -- "Specialized as" --> EStr["ExpressionString"]
    EC -- "Specialized as" --> EDbl["ExpressionDouble"]
    EC -- "Specialized as" --> EExt["ExpressionExtension"]
```

### Expression Types
The `ParameterExpression` class determines the specific `ExpressionChunk` type based on the `ObjectType` and `Num` (opcode).

*   **ExpressionDouble:** Stores high-precision math values using `double Value` and `float Value2`. Values are rounded to 5 decimal places during `ReadCCN` [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/Expressions/ExpressionDouble.cs:6-20]().
*   **ExpressionString:** Handles literal string constants within formulas.
*   **ExpressionCommon:** Handles standard object properties like `X Position` or `Alterable Value`.

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterExpression.cs:48-73](), [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/Expressions/ExpressionDouble.cs:6-27]()

---

## Group and Control Parameters

### ParameterGroupPointer
Used for event flow control. It contains a `Pointer` to a location in the CCN data. NebulaFD converts this raw pointer into a `CCNPointer` by calculating `reader.Tell() - 12 + Pointer` [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterGroupPointer.cs:22](). When converting to MFA, the pointer is discarded as the Editor recalculates these dynamically [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterGroupPointer.cs:30]().

### ParameterChildEvent
Used for nested events (Fusion 2.5+). It allows events to be organized hierarchically, containing references to child event structures.

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterGroupPointer.cs:6-33](), [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameter.cs:48]()

## Technical Utilities
The parameter system heavily utilizes `ByteReader` extensions for platform-agnostic string reading:
*   `ReadYuniversal()`: Automatically selects between `ReadYunicode` and `ReadAscii` based on the `NebulaCore.Yunicode` global state [Nebula.Core/Utilities/Utilities.cs:23-27]().

**Sources:** [Nebula.Core/Utilities/Utilities.cs:23-27]()

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCounter.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCounter.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectParagraph.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectParagraph.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectHeaders.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectHeaders.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoHeader.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoHeader.cs)
- [Nebula.Core/Memory/ByteReader.cs](Nebula.Core/Memory/ByteReader.cs)

</details>



This page documents the key data structures used throughout NebulaFD to represent game objects, animations, movements, and visual properties. These structures form the foundation of the decompiler's data model, particularly within the CCN format handler.

For information about chunk-based parsing and serialization, see [Chunk System](#4.1.2). For frame-level structures like layers and instances, see [Frame Components](#8.3). For image data structures, see [Image Data Model](#6.1).

## Object Properties

The `ObjectCommon` class (and its related `ObjectInfo` hierarchy) serves as the central container for object properties. It aggregates multiple sub-structures including animations, movements, alterable values, and type-specific data. This structure uses an offset-based deserialization strategy to conditionally load nested data structures based on format version and object type.

### Field Organization

The following table describes the primary fields in `ObjectCommon`:

| Field | Type | Purpose |
|-------|------|---------|
| `ObjectFlags` | `BitDict` | General object behavior (DisplayInFront, HasMovements, etc.) |
| `NewObjectFlags` | `BitDict` | Extended flags (VisibleAtStart, Obstacle types) |
| `PreferenceFlags` | `BitDict` | Editor preferences (OEPREFS_*) |
| `Qualifiers` | `short[8]` | Object qualifier assignments |
| `Identifier` | `string` | 4-character object identifier (e.g., "TE" for Text) |
| `BackColor` | `Color` | Background color for the object |
| `ObjectAnimations` | `ObjectAnimations` | Animation data collection |
| `ObjectMovements` | `ObjectMovements` | Movement data collection |
| `ObjectParagraphs` | `ObjectParagraphs` | Text paragraphs for String/Text objects |
| `ObjectCounter` | `ObjectCounter` | Counter-specific data (Min/Max, Display type) |
| `ObjectExtension` | `ObjectExtension` | Third-party plugin data |

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:10-85]()

### Object Type Factory Pattern

The `ObjectCommon.ReadCCN` method implements a factory-like dispatch. It checks the `ObjectInfo.Header.Type` to determine if it should redirect parsing to specialized classes like `ObjectQuickBackdrop` or `ObjectBackdrop`. Furthermore, it uses the 4-character `Identifier` to route `DataOffset` parsing to specific components like `ObjectCounter` or `ObjectParagraphs`.

```mermaid
graph TD
    ReadCCN["ObjectCommon.ReadCCN()"]
    CheckType{"Type?"}
    
    ReadCCN --> CheckType
    CheckType -->|"Type 0"| QB["ObjectQuickBackdrop"]
    CheckType -->|"Type 1"| B["ObjectBackdrop"]
    CheckType -->|"Generic"| Generic["Continue Generic Parsing"]
    
    Generic --> GetOff["GetOffset Dispatch"]
    GetOff --> DataOff["DataOffset Routing"]
    
    DataOff -->|"ID: TE/QS"| Para["ObjectParagraphs"]
    DataOff -->|"ID: CN/SC/LI"| Count["ObjectCounter"]
    DataOff -->|"ID: SU"| SubApp["ObjectSubApplication"]
    
    style ReadCCN fill:#f9f9f9
    style CheckType fill:#f9f9f9
```

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:92-180]()

For details, see [Object Properties](#8.2).

## Animation System

The animation system uses a hierarchy where `ObjectAnimations` contains multiple `AnimationItem` instances, each containing a `DirectionBank`. A `DirectionBank` manages up to 32 directions, each holding a `DirectionItem` with timing and frame handles.

### Animation Hierarchy

```mermaid
graph TD
    ObjAnim["ObjectAnimations<br/>Collection of AnimationItems"]
    AnimItem["AnimationItem<br/>(e.g., Walking, Jumping)"]
    DirBank["DirectionBank<br/>(32 Directions)"]
    DirItem["DirectionItem<br/>(Speed, Repeat, Frames)"]
    ImgBank["ImageBank<br/>(Global Assets)"]
    
    ObjAnim --> AnimItem
    AnimItem --> DirBank
    DirBank --> DirItem
    DirItem -.->|"FrameHandles"| ImgBank
    
    style ObjAnim fill:#f9f9f9
    style DirBank fill:#f9f9f9
```

| Structure | Purpose |
|-----------|---------|
| `AnimationItem` | Represents a specific animation state (e.g., "Walking"). |
| `DirectionItem` | Contains `MinSpeed`, `MaxSpeed`, and `RepeatCount`. |
| `FrameHandles` | An array of `ushort` values pointing to images in the global bank. |

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:73-75](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectParagraph.cs:26-28]()

For details, see [Animation System](#8.1).

## Movement System

Movements are defined within the `ObjectMovements` container. NebulaFD supports various movement types (Static, Bouncing Ball, Platform, etc.) via the `ObjectMovement` definition.

### Movement Resolution

In `ObjectCommon.ReadCCN`, the `MovementsOffset` is used to seek to the movement data. The system reads these definitions which include specific parameters for each movement type, such as speeds, accelerations, and path nodes for path-based movements.

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:65-76](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:158-162]()

For details, see [Movement System](#8.4).

## Frame Components

Frame data structures represent the visual and structural layout of a game level. This includes dimensions, background settings, and the arrangement of object instances across layers.

### Frame Structure Bridge

```mermaid
graph LR
    Frame["Frame (CCN/MFA)"]
    Header["FrameHeader<br/>(Size, Color, Flags)"]
    Instances["FrameInstances<br/>(Object Placements)"]
    Layers["FrameLayers<br/>(Z-Order, Effects)"]
    
    Frame --> Header
    Frame --> Instances
    Frame --> Layers
    
    Instances --> Instance["FrameInstance<br/>(X, Y, ObjectHandle)"]
    Layers --> Layer["FrameLayer<br/>(Visible, FrameLayerEffect)"]
    
    style Frame fill:#f9f9f9
    style Header fill:#f9f9f9
```

| Component | Code Entity | Description |
|-----------|-------------|-------------|
| Placement | `FrameInstance` | Stores `PositionX`, `PositionY`, and the `ObjectInfo` handle. |
| Layering | `FrameLayer` | Manages visibility and `FrameLayerEffect` (ink effects/shaders). |
| Header | `FrameHeader` | Stores frame dimensions and `FramePalette`. |

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectHeaders.cs:23-45]()

For details, see [Frame Components](#8.3).

## Data Access Utilities

All structures utilize the `ByteReader` for binary deserialization, which provides specialized methods for Fusion-specific data types like colors and "Yuniversal" strings (auto-detecting Unicode vs ASCII).

| Method | Source | Purpose |
|--------|--------|---------|
| `ReadColor(type)` | [Nebula.Core/Memory/ByteReader.cs:227-238]() | Reads RGBA/BGRA color values. |
| `ReadAutoYuniversal()` | [Nebula.Core/Memory/ByteReader.cs:177-193]() | Reads strings based on `NebulaCore.Yunicode` state. |
| `ReadUShort()` | [Nebula.Core/Memory/ByteReader.cs:83]() | Standard 16-bit unsigned integer read. |

**Sources:** [Nebula.Core/Memory/ByteReader.cs:7-238]()

---

# Page: Animation System

# Animation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterExpression.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterExpression.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterGroup.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterGroup.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterGroupPointer.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Parameters/ParameterGroupPointer.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAlterableNames.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAlterableNames.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAlterableValues.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAlterableValues.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAnimations.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAnimations.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfo.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfo.cs)
- [Nebula.Core/Data/PackageReaders/AGMIPackageData.cs](Nebula.Core/Data/PackageReaders/AGMIPackageData.cs)
- [Nebula.Core/Data/PackageReaders/ANMPackageData.cs](Nebula.Core/Data/PackageReaders/ANMPackageData.cs)
- [Nebula.Core/Utilities/Logger.cs](Nebula.Core/Utilities/Logger.cs)

</details>



## Purpose and Scope

The Animation System defines the data structures used to represent sprite animations and associated object data within the NebulaFD framework. This system manages directional animations for game objects, storing frame sequences, playback speeds, and loop behaviors. Each animated object can have multiple animations (idle, walking, jumping, etc.), with each animation supporting up to 32 directional variants.

Additionally, this system encompasses object-specific data such as **Alterable Values**, **Alterable Strings**, and **Alterable Flags**, which provide the runtime state and metadata for game objects.

---

## System Overview

The Animation System implements a hierarchical structure where animation data is organized into items, direction banks, and direction items. This data is primarily stored within the `ObjectAnimations` chunk.

### Code Entity Mapping
The following diagram bridges the conceptual animation hierarchy to the specific classes implemented in `Nebula.Core`.

```mermaid
graph TB
    subgraph "Code Entity Space"
        OA["ObjectAnimations"]
        OAnim["ObjectAnimation"]
        DBank["DirectionBank"]
        DItem["DirectionItem"]
        IB["ImageBank"]
    end

    subgraph "Natural Language Space"
        Concept1["Animation Collection"]
        Concept2["Specific Animation (e.g. 'Walk')"]
        Concept3["32-Direction Container"]
        Concept4["Specific Direction Data"]
        Concept5["Global Image Registry"]
    end

    OA --- Concept1
    OAnim --- Concept2
    DBank --- Concept3
    DItem --- Concept4
    IB --- Concept5

    OA -->|"Dictionary&lt;int, ObjectAnimation&gt;"| OAnim
    OAnim -->|"Contains"| DBank
    DBank -->|"Up to 32 Directions"| DItem
    DItem -->|"FrameHandles (ushort)"| IB
```

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAnimations.cs:5-7](), [Nebula.Core/Data/PackageReaders/AGMIPackageData.cs:14-14]()

---

## Animation Hierarchy

### ObjectAnimations (Chunk 0x4449)
`ObjectAnimations` is the top-level chunk container for an object's animation set. It maintains a dictionary of `ObjectAnimation` items indexed by their animation ID.

| Property | Type | Description |
|----------|------|-------------|
| `Animations` | `Dictionary<int, ObjectAnimation>` | Map of animation IDs to their directional data. |
| `ChunkID` | `0x4449` | The specific chunk identifier in CCN format. |

**Parsing Logic:**
1. Reads a `short` (reserved) and a `Count` of animations [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAnimations.cs:18-19]().
2. Reads an array of `short` offsets [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAnimations.cs:21-23]().
3. Seeks to each offset and initializes an `ObjectAnimation` [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAnimations.cs:30-33]().

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAnimations.cs:5-64]()

### DirectionItem
The `DirectionItem` defines the playback properties for a single direction of an animation.

| Property | Type | Description |
|----------|------|-------------|
| `MinSpeed` | `byte` | Minimum playback speed. |
| `MaxSpeed` | `byte` | Maximum playback speed. |
| `RepeatCount` | `short` | Number of times the animation loops (0 for infinite in some contexts). |
| `RepeatFrom` | `ushort` | The frame index to jump back to when repeating. |
| `FrameHandles` | `List<ushort>` | A list of handles that point to images in the `ImageBank`. |

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAnimations.cs:56-62]() (Contextual reference to Directions).

---

## Alterable Values and Strings

Objects in NebulaFD maintain state through `ObjectAlterableValues` and `ObjectAlterableStrings`. These structures handle both the raw data (integers/strings) and their user-defined names.

### ObjectAlterableValues
This class manages numeric variables and boolean flags for an object.

| Property | Type | Description |
|----------|------|-------------|
| `AlterableValues` | `int[]` | Array of integer values. |
| `Names` | `string[]` | User-defined names for each value. |
| `AlterableFlags` | `BitDict` | A 32-bit bitmask representing boolean flags. |
| `FlagNames` | `string[]` | User-defined names for each of the 32 flags. |

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAlterableValues.cs:5-10]()

### ObjectAlterableNames
The `ObjectAlterableNames` chunk acts as a lookup table to populate the `Names` and `FlagNames` arrays in `ObjectAlterableValues` and `ObjectAlterableStrings`.

**Data Flow for Names:**
```mermaid
graph LR
    subgraph "CCN Parsing"
        OAN["ObjectAlterableNames"]
        reader["ByteReader"]
        OC["ObjectCommon"]
    end

    reader -->|"Read Offset Table"| OAN
    OAN -->|"Seek & ReadYuniversal"| Names["Value Names"]
    OAN -->|"Seek & ReadYuniversal"| FNames["Flag Names"]
    OAN -->|"Seek & ReadYuniversal"| SNames["String Names"]

    Names --> OC
    FNames --> OC
    SNames --> OC
```

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAlterableNames.cs:7-51]()

---

## Image Referencing

The Animation System does not store raw pixel data. Instead, it uses a **Handle-based reference system**.

1. **DirectionItem** contains a list of `ushort` values called `FrameHandles`.
2. These handles correspond to the `Handle` property of an `ImageItem` stored within the global `ImageBank`.
3. During rendering or conversion (e.g., in `MFAParser`), these handles are used to retrieve the correct image resource from the package's asset banks.

**Sources:** [Nebula.Core/Data/PackageReaders/AGMIPackageData.cs:14-14](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAnimations.cs:56-62]()

---

## Serialization Formats

### CCN (Clickteam Compressed)
In CCN format, animation data is offset-based. The system reads a header containing the count and a table of relative offsets to reach individual animation definitions [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAnimations.cs:17-23]().

### MFA (Multimedia Fusion Archive)
In MFA format, values and names are often stored sequentially. `ObjectAlterableValues` reads names using `ReadAutoYuniversal` (handling both Unicode and ANSI depending on `NebulaCore` state) followed by the value [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAlterableValues.cs:31-41]().

**Sources:** [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAlterableValues.cs:31-57](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectAnimations.cs:15-39]()

---

# Page: Object Properties

# Object Properties

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/AppChunks/Extensions.cs](Nebula.Core/Data/Chunks/AppChunks/Extensions.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectBackdrop.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectBackdrop.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCounter.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCounter.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectExtension.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectExtension.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectParagraph.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectParagraph.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectQuickBackdrop.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectQuickBackdrop.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectSubApplication.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectSubApplication.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectHeaders.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectHeaders.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoHeader.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoHeader.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoShader.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoShader.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectProperties.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectProperties.cs)
- [Nebula.Core/Memory/ByteReader.cs](Nebula.Core/Memory/ByteReader.cs)
- [Nebula.Core/Memory/Decompressor.cs](Nebula.Core/Memory/Decompressor.cs)

</details>



## Purpose and Scope

This document describes the object property system as implemented in NebulaFD. Object properties define the behavior, appearance, and configuration of game objects such as sprites, counters, text, backdrops, and extensions. The system utilizes a factory pattern to dispatch type-specific property structures based on object identifiers and headers. It handles platform-specific logic (Windows vs. Mobile) and version-dependent offset mappings for data sub-structures.

---

## Overview

Object properties are primarily managed through the `ObjectCommon` structure, which serves as the central hub for most object types. While basic metadata is stored in `ObjectInfoHeader`, the functional data (animations, movements, alterable values) is loaded via an offset-based dispatch system.

| Structure | Purpose |
|-----------|---------|
| `ObjectCommon` | Main property container for most objects; manages sub-structures via offsets. |
| `ObjectInfoHeader` | Contains core identity data: Handle, Type, Ink Effects, and Blend Coefficients. |
| `ObjectInfoShader` | Manages shader handles and parameters associated with an object. |
| `ObjectProperties` | A factory-like chunk that decompresses property blocks and routes them to `ObjectCommon`. |
| `ObjectExtension` | Container for third-party plugin data (MFX/Extension data). |

**Sources**: [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:8-86](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoHeader.cs:6-33](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectProperties.cs:7-13]()

---

## Object Property Dispatch

The loading of object properties follows a multi-stage dispatch. The `ObjectProperties` chunk reads compressed blocks of data, each representing the properties for a specific object handle.

### Property Loading Flow

```mermaid
graph TD
    ["ObjectProperties.ReadCCN"] --> Decompress["Decompressor.DecompressBlock"]
    Decompress --> PropReader["ByteReader (Property Block)"]
    PropReader --> Factory["ObjectCommon.ReadCCN"]
    Factory --> CheckType{"Header.Type?"}
    CheckType -- "0" --> QB["ObjectQuickBackdrop"]
    CheckType -- "1" --> B["ObjectBackdrop"]
    CheckType -- "Other" --> OC["ObjectCommon (Full)"]
    OC --> GetOffset["GetOffset (Platform/Version Dispatch)"]
    GetOffset --> SubLoad["Load Sub-Structures"]
```

**Diagram: Object Property Dispatch Logic**

The `ObjectCommon.ReadCCN` method performs an initial check on the object type. If the type is 0 or 1, it redirects to `ObjectQuickBackdrop` or `ObjectBackdrop` respectively. For all other types, it proceeds with the full `ObjectCommon` parsing logic.

**Sources**: [Nebula.Core/Data/Chunks/ObjectChunks/ObjectProperties.cs:15-29](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:92-104]()

---

## The Offset System (`GetOffset`)

Clickteam Fusion uses an offset-based table to locate optional sub-structures within the property block. The indices of these offsets vary based on the runtime version (Fusion 1.5 vs 2.x) and build number.

### Offset Mapping Table

| Index | Target Structure | Version/Build Dependency |
|-------|------------------|-------------------------|
| 0 | `AnimationOffset` | Swaps with Movement in Build 284+ |
| 1 | `MovementsOffset` | Swaps with Animation in Build 284+ |
| 4 | `ExtensionOffset` | Swaps with Data in Build 284+ |
| 6 | `DataOffset` | Swaps with Extension in Build 284+ |
| 7 | `AlterableValuesOffset` | Constant |
| 8 | `AlterableStringsOffset` | Fusion 2.0+ |
| 10 | `AlterableNamesOffset` | Fusion 2.5+ |

The `GetOffset` function in `ObjectCommon` abstracts this complexity by reading the appropriate offset from the `ByteReader` and assigning it to the internal offset fields.

**Sources**: [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:62-71](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:110-138]()

---

## Sub-Structure Implementation

### Type-Specific Data (Identifier-Based)

For objects that are not backdrops, the `DataOffset` points to type-specific structures. These are identified by a 4-character `Identifier` string (e.g., "TE" for Text, "CN" for Counter).

| Identifier Prefix | Class | Description |
|-------------------|-------|-------------|
| "TE", "QS" | `ObjectParagraphs` | Text objects, strings, and Question/Answer objects. |
| "CN", "SC", "LI" | `ObjectCounter` | Counters, Scores, and Lives objects. |
| "SU" | `ObjectSubApplication` | Embedded sub-application settings. |

**Sources**: [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:164-180]()

### Object Flags (BitDicts)

NebulaFD uses `BitDict` structures to manage the numerous bitflags associated with objects. These are categorized into three main sets:

1.  **ObjectFlags**: Core behavior (e.g., `DisplayInFront`, `HasMovements`, `HasAnimations`, `InactivateIfTooFar`).
2.  **NewObjectFlags**: Extended behavior (e.g., `VisibleAtStart`, `ObstacleType`, `AutomaticRotations`).
3.  **PreferenceFlags**: Engine-level preferences (e.g., `OEPREFS_GLOBAL`, `OEPREFS_INKEFFECTS`).

**Sources**: [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:10-56]()

### ObjectExtension

For third-party plugins, the `ObjectExtension` structure stores the raw plugin data. It includes the `ExtensionID` and `ExtensionVersion` to ensure the correct MFX can interpret the `ExtensionData` byte array.

**Sources**: [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectExtension.cs:5-38]()

---

## Visual Data Flow: From Chunk to Property

```mermaid
sequenceDiagram
    participant P as ObjectProperties
    participant D as Decompressor
    participant OC as ObjectCommon
    participant R as ByteReader
    
    P->>R: Read Property Block Size
    P->>D: DecompressBlock(Data)
    D-->>P: Uncompressed Property Bytes
    P->>OC: ReadCCN(PropReader, ObjectInfo)
    Note over OC: Check Identifier (e.g., "CN")
    OC->>OC: GetOffset(7) // Alterable Values
    OC->>OC: GetOffset(1) // Movements
    OC->>R: Seek(AnimationOffset)
    OC->>OC: ObjectAnimations.ReadCCN()
    OC->>R: Seek(DataOffset)
    alt Identifier == "CN"
        OC->>OC: ObjectCounter.ReadCCN()
    else Identifier == "TE"
        OC->>OC: ObjectParagraphs.ReadCCN()
    end
```

**Diagram: Object Property Initialization Sequence**

**Sources**: [Nebula.Core/Data/Chunks/ObjectChunks/ObjectProperties.cs:15-29](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:140-180]()

---

## Shader Properties

The `ObjectInfoShader` chunk manages the visual effects applied to an object. It references a `ShaderHandle` from the global `ShaderBank`.

- **ShaderHandle**: An index into the `PackageData.ShaderBank`.
- **ShaderParameters**: An array of integers representing the specific parameter values (floats or ints cast to int) for the applied shader.

**Sources**: [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoShader.cs:7-34]()

---

## Summary Table of Components

| Component | File Path | Key Method |
|-----------|-----------|------------|
| `ObjectCommon` | [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:8]() | `ReadCCN` |
| `ObjectCounter` | [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCounter.cs:5]() | `ReadCCN` |
| `ObjectParagraph` | [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectParagraph.cs:6]() | `ReadCCN` |
| `ObjectInfoHeader` | [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoHeader.cs:6]() | `ReadCCN` |
| `ObjectInfoShader` | [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoShader.cs:7]() | `ReadCCN` |
| `ObjectProperties` | [Nebula.Core/Data/Chunks/ObjectChunks/ObjectProperties.cs:7]() | `ReadCCN` |

**Sources**: [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs:1-100](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectProperties.cs:1-46]()

---

# Page: Frame Components

# Frame Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs](Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs)
- [Nebula.Core/Data/Chunks/Chunk.cs](Nebula.Core/Data/Chunks/Chunk.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs](Nebula.Core/Data/Chunks/FrameChunks/Frame.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameEffects.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameEffects.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameInstance.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameInstance.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameLayerEffect.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameLayerEffect.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameRect.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameRect.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameTransitionIn.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameTransitionIn.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameTransitionOut.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameTransitionOut.cs)

</details>



This document describes the frame component structures used in both CTF25.CCN and CTF25.MFA formats. Frames represent individual scenes or levels within a Clickteam Fusion application and contain metadata, object placements, layers, palettes, and transition effects. The two formats use fundamentally different architectural approaches: CCN employs a chunk-based decomposition strategy while MFA uses a monolithic item structure.

## Format Comparison

The CCN and MFA formats represent frames using distinct architectural patterns that reflect their underlying design philosophies.

### CCN: Chunk-Based Frame Structure

In the CCN format, the `Frame` class [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:20]() acts as a container. It reads a stream of typed sub-chunks until the reader has no more memory [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:61-70](). Each sub-chunk is initialized via `InitChunk` [Nebula.Core/Data/Chunks/Chunk.cs:23]() and its specific `ReadCCN` method is invoked.

```mermaid
graph TB
    Frame["Frame Class<br/>(Chunk)"]
    
    ReadLoop["ReadCCN()<br/>Loop while HasMemory"]
    InitChunk["Chunk.InitChunk()<br/>ID, Flag, Size"]
    ChunkFactory["ChunkJumpTable(id)"]
    
    Frame --> ReadLoop
    ReadLoop --> InitChunk
    InitChunk --> ChunkFactory
    
    ChunkFactory --> Header["0x3334<br/>FrameHeader"]
    ChunkFactory --> Name["0x3335<br/>FrameName"]
    ChunkFactory --> Palette["0x3337<br/>FramePalette"]
    ChunkFactory --> Rect["0x3342<br/>FrameRect"]
    ChunkFactory --> Instances["0x3338<br/>FrameInstances"]
    ChunkFactory --> Layers["0x3341<br/>FrameLayers"]
    ChunkFactory --> TransIn["0x333B<br/>FrameTransitionIn"]
    ChunkFactory --> TransOut["0x333C<br/>FrameTransitionOut"]
    ChunkFactory --> Effects["0x3349<br/>FrameEffects"]
    ChunkFactory --> LayerFX["0x3345<br/>FrameLayerEffects"]
    
    ReadLoop --> Fix["Fix()<br/>Post-processing"]
```

**Sources**: [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:49-82](), [Nebula.Core/Data/Chunks/Chunk.cs:23-76]()

### MFA: Sequential Frame Structure

The MFA format reads frame data sequentially from the bank. It populates the `Frame` object fields in a fixed order [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:84-136]().

```mermaid
graph TB
    FrameMFA["Frame.ReadMFA()"]
    
    ReadBasic["Handle, Name, Header"]
    ReadEvents["MaxObjects"]
    ReadVisuals["Palette, Layers"]
    ReadTrans["Transitions (In/Out)"]
    ReadInstances["MFAObjectInfo, Folders, Instances"]
    ReadTrailing["Trailing MFA Frame Chunks"]
    
    FrameMFA --> ReadBasic
    ReadBasic --> ReadEvents
    ReadEvents --> ReadVisuals
    ReadVisuals --> ReadTrans
    ReadTrans --> ReadInstances
    ReadInstances --> ReadTrailing
```

**Sources**: [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:84-136]()

## Frame Metadata and Header

Frame metadata includes identifying information, dimensions, and display properties.

### FrameHeader

The `FrameHeader` contains the core dimensions and behavior flags.
- **Dimensions**: `Width` and `Height` define the frame size.
- **Background**: `BackgroundColor` (stored as an `int`).
- **Flags**: Managed via `BitDict FrameFlags` [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:76]().

### FrameRect

The `FrameRect` [Nebula.Core/Data/Chunks/FrameChunks/FrameRect.cs:5]() defines the virtual frame dimensions (boundaries) via `Left`, `Top`, `Right`, and `Bottom` integer fields [Nebula.Core/Data/Chunks/FrameChunks/FrameRect.cs:7-10]().

**Sources**: [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:23](), [Nebula.Core/Data/Chunks/FrameChunks/FrameRect.cs:18-37]()

## Instance Placement

Instances represent object placements within a frame, defining where each object appears.

### FrameInstance

Each `FrameInstance` [Nebula.Core/Data/Chunks/FrameChunks/FrameInstance.cs:5]() represents a single object on the canvas.

| Field | Type | Description |
|-------|------|-------------|
| `Handle` | `uint` | Unique instance ID [Nebula.Core/Data/Chunks/FrameChunks/FrameInstance.cs:12]() |
| `ObjectInfo` | `uint` | Pointer to the base Object definition [Nebula.Core/Data/Chunks/FrameChunks/FrameInstance.cs:13]() |
| `PositionX` / `PositionY` | `int` | Coordinates in the frame [Nebula.Core/Data/Chunks/FrameChunks/FrameInstance.cs:14-15]() |
| `Layer` | `uint` | The layer index this instance belongs to [Nebula.Core/Data/Chunks/FrameChunks/FrameInstance.cs:18]() |
| `InstanceFlags` | `BitDict` | Flags such as `Locked` or `CreateOnly` [Nebula.Core/Data/Chunks/FrameChunks/FrameInstance.cs:7-10]() |

**Sources**: [Nebula.Core/Data/Chunks/FrameChunks/FrameInstance.cs:12-19](), [Nebula.Core/Data/Chunks/FrameChunks/FrameInstance.cs:26-50]()

## Layer System

Layers control rendering order, visibility, and effects.

### FrameLayers and FrameLayer

The `FrameLayers` chunk [Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs:5]() contains an array of `FrameLayer` objects [Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs:7](). Each layer defines its own visibility and effects.

**Sources**: [Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs:17-43]()

## Visual Effects and Shaders

NebulaFD supports both standard Fusion ink effects and modern shader parameters.

### FrameEffects and FrameLayerEffect

Both classes (`FrameEffects` [Nebula.Core/Data/Chunks/FrameChunks/FrameEffects.cs:8]() and `FrameLayerEffect` [Nebula.Core/Data/Chunks/FrameChunks/FrameLayerEffect.cs:8]()) share a similar structure for applying visual transformations:

- **InkEffect**: The standard Fusion ink effect ID [Nebula.Core/Data/Chunks/FrameChunks/FrameEffects.cs:10]().
- **RGBCoeff**: A `System.Drawing.Color` used for color tinting [Nebula.Core/Data/Chunks/FrameChunks/FrameEffects.cs:12]().
- **BlendCoeff**: Transparency/Alpha blending value [Nebula.Core/Data/Chunks/FrameChunks/FrameEffects.cs:13]().
- **Shader**: A `Shader` object containing the actual effect code and a list of `ShaderParameters` [Nebula.Core/Data/Chunks/FrameChunks/FrameEffects.cs:15-16]().

When reading CCN, shader parameters are resolved by seeking to a `paramOffset` and reading values based on the shader's parameter definitions (Float vs Int) [Nebula.Core/Data/Chunks/FrameChunks/FrameLayerEffect.cs:57-73]().

**Sources**: [Nebula.Core/Data/Chunks/FrameChunks/FrameLayerEffect.cs:23-74](), [Nebula.Core/Data/Chunks/FrameChunks/FrameEffects.cs:24-70]()

## Transition Effects

Transitions are used when entering or leaving a frame.

### FrameTransitionIn/Out

`FrameTransitionIn` [Nebula.Core/Data/Chunks/FrameChunks/FrameTransitionIn.cs:6]() and `FrameTransitionOut` [Nebula.Core/Data/Chunks/FrameChunks/FrameTransitionOut.cs:6]() inherit from `TransitionChunk`. They store the module filename, duration, and plugin-specific parameter data required to execute the transition effect.

**Sources**: [Nebula.Core/Data/Chunks/FrameChunks/FrameTransitionIn.cs:6-20](), [Nebula.Core/Data/Chunks/FrameChunks/FrameTransitionOut.cs:6-20]()

---

# Page: Movement System

# Movement System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovement.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovement.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovementDefinitions/ObjectMovementPath.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovementDefinitions/ObjectMovementPath.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovementDefinitions/ObjectMovementPathNode.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovementDefinitions/ObjectMovementPathNode.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovements.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovements.cs)

</details>



The Movement System in NebulaFD is responsible for parsing, representing, and serializing the logic that dictates how objects move within a frame. It handles a variety of built-in Clickteam Fusion movement types, such as Static, Bouncing Ball, Platform, and Path-based movements, as well as third-party Movement Extensions.

## Overview of Movement Containers

Movements are stored within the `ObjectCommon` chunk of an object. The primary container is the `ObjectMovements` class, which manages an array of individual `ObjectMovement` definitions.

### ObjectMovements
The `ObjectMovements` class acts as the top-level collection for an object's movements. In Fusion 1.5, objects are limited to a single movement, whereas in Fusion 2.0/2.5, multiple movements can be defined and switched at runtime.

*   **CCN Reading:** For Fusion 1.5, it initializes an array of size 1 [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovements.cs:18-19](). For newer versions, it reads the count from an integer [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovements.cs:21]().
*   **MFA Reading:** Reads the movement count and iterates through `ObjectMovement.ReadMFA()` [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovements.cs:34-40]().

### ObjectMovement
The `ObjectMovement` class contains the metadata for a specific movement, including its ID, Name, Player control assignment, and the specific `ObjectMovementDefinition` that holds the movement-specific parameters.

**Movement System Entity Mapping**

```mermaid
graph TD
    subgraph "Code Entity Space"
        OMs["ObjectMovements"]
        OM["ObjectMovement"]
        OMD["ObjectMovementDefinition"]
        OMP["ObjectMovementPath"]
        OMPN["ObjectMovementPathNode"]
        OME["ObjectMovementExtension"]
    end

    subgraph "Natural Language Concepts"
        M_List["Movement List"]
        M_Entry["Movement Entry"]
        M_Logic["Movement Logic"]
        P_Move["Path Movement"]
        P_Node["Path Node/Waypoint"]
        Ext_Move["Extension Movement"]
    end

    OMs -- "contains array of" --> OM
    OM -- "dispatches to" --> OMD
    OMD -- "specialized as" --> OMP
    OMD -- "specialized as" --> OME
    OMP -- "contains array of" --> OMPN

    M_List -.-> OMs
    M_Entry -.-> OM
    M_Logic -.-> OMD
    P_Move -.-> OMP
    P_Node -.-> OMPN
    Ext_Move -.-> OME
```
Sources: [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovements.cs:5-7](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovement.cs:7-16](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovementDefinitions/ObjectMovementPath.cs:5-13]()

## Movement Definitions

The behavior of a movement is determined by its `Type`. The `ObjectMovement.ReadCCN` and `ReadMFA` methods use a switch-case on the `Type` field to instantiate the correct subclass of `ObjectMovementDefinition`.

| Type ID | Definition Class | Movement Description |
| :--- | :--- | :--- |
| 0 | `ObjectMovementStatic` | No movement logic. |
| 1 | `ObjectMovementMouse` | Object follows the mouse cursor. |
| 2 | `ObjectMovementRace` | Racing car style movement. |
| 3 | `ObjectMovementGeneric` | Eight-directions movement. |
| 4 | `ObjectMovementBall` | Bouncing ball movement with angles and speed. |
| 5 | `ObjectMovementPath` | Movement along a predefined node-based path. |
| 9 | `ObjectMovementPlatform` | Standard platformer physics (jump, gravity). |
| 14 | `ObjectMovementExtension` | Third-party movement plugins (MFX). |

Sources: [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovement.cs:47-78](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovement.cs:109-132]()

### Path-Based Movement
The `ObjectMovementPath` class implements complex node-based movement. It consists of a header defining global path properties (Loop, Reposition, Reverse) and an array of `ObjectMovementPathNode` objects.

*   **Node Structure:** Each `ObjectMovementPathNode` contains speed, direction, coordinate offsets (`Dx`, `Dy`), trigonometric values (`Cos`, `Sin`), and a `Pause` duration [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovementDefinitions/ObjectMovementPathNode.cs:7-15]().
*   **Serialization:** In MFA format, path nodes are written with a specific size-prefixing logic where each node records the size of the previous node [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovementDefinitions/ObjectMovementPath.cs:91-102]().

### Extension Movements
When `Type` is 14, the system treats the movement as an extension. In this case, the `ObjectMovementExtension` class stores the `FileName` of the external movement module (e.g., `MoveClick.mfx`) [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovement.cs:70-77]().

## Data Flow and Dispatch

The movement data is typically part of the `ObjectCommon` structure. Because the structure of `ObjectCommon` varies significantly between Fusion versions and platforms, the system uses a dispatch mechanism (often referred to as `GetOffset`) to locate the movement data block within the object's properties.

**Movement Deserialization Flow**

```mermaid
sequenceDiagram
    participant R as ByteReader
    participant OMs as ObjectMovements
    participant OM as ObjectMovement
    participant OMD as ObjectMovementDefinition

    OMs->>R: ReadInt (Movement Count)
    loop for each movement
        OMs->>OM: ReadCCN / ReadMFA
        OM->>R: Read Metadata (Type, Player, Dir)
        alt is Extension
            OM->>OMD: Instantiate ObjectMovementExtension
        else is Built-in
            OM->>OMD: Instantiate by Type (e.g. ObjectMovementBall)
        end
        OM->>OMD: ReadCCN / ReadMFA (DataSize)
        OMD->>R: Read specific parameters (Speed, Gravity, etc.)
    end
```
Sources: [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovements.cs:23-30](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovement.cs:23-81](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovement.cs:83-137]()

## MFA Format and MovementBank

In the MFA format, movements are serialized sequentially within the `ObjectMovements` chunk. 

1.  **Name and Extension:** The MFA reader first attempts to read a movement name and an extension filename. If the extension string is not empty, it immediately flags the movement as an `ObjectMovementExtension` [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovement.cs:85-99]().
2.  **Data Block:** A `DataSize` integer specifies the length of the movement-specific parameters. After reading the definition, the reader seeks to `StartingOffset + DataSize` to ensure alignment for the next movement [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovement.cs:136]().
3.  **Writing:** When writing to MFA, a temporary `ByteWriter` (`mvntWriter`) is used to calculate the size of the movement definition before committing it to the main stream [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovement.cs:147-170]().

Sources: [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovement.cs:83-137](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectMovement.cs:144-173]()

---

# Page: Asset Banks

# Asset Banks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/BankChunks/Fonts/FontBank.cs](Nebula.Core/Data/Chunks/BankChunks/Fonts/FontBank.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Fonts/FontOffsets.cs](Nebula.Core/Data/Chunks/BankChunks/Fonts/FontOffsets.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/ImageOffsets.cs](Nebula.Core/Data/Chunks/BankChunks/Images/ImageOffsets.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Shaders/ShaderBank.cs](Nebula.Core/Data/Chunks/BankChunks/Shaders/ShaderBank.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundBank.cs](Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundBank.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundOffsets.cs](Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundOffsets.cs)

</details>



Asset Banks are centralized repositories within `PackageData` that store all shared multimedia and data resources used by a Clickteam Fusion application. Unlike object-specific data, these assets are stored in global banks and referenced by unique handles (IDs) throughout the frames and events.

## Overview of Bank Types

The `PackageData` class serves as the primary container for these banks. During the `ReadCCN` process, the system populates these structures to be later used by tools like the `MFAParser` or `AssetDumper`.

| Bank Class | Purpose | Data Managed |
| :--- | :--- | :--- |
| `ImageBank` | Visual assets | Bitmaps, Hotspots, Transparency, Graphic Modes |
| `SoundBank` | Audio assets | WAV/RIFF samples, ADPCM data, external references |
| `MusicBank` | Background music | MIDI or MOD files |
| `FontBank` | Text styling | Font faces, sizes, and attributes |
| `TrueTypeFontBank` | Embedded fonts | TTF files extracted from mobile packages |
| `ShaderBank` | Visual effects | HLSL/XML shader definitions and parameters |
| `BinaryFiles` | Embedded data | Raw binary files included in the application |
| `PackData` | Compressed storage | Generic data chunks used in older or specific formats |

### Data Association Logic

The relationship between raw binary chunks and high-level bank objects is managed via "Offset" chunks. In Fusion 1.5 or specific mobile formats, the bank data is often separate from the lookup table.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Asset Reference"] -- "referenced by" --> B["Unique Handle"]
        B -- "looked up in" --> C["Global Bank"]
    end

    subgraph "Code Entity Space"
        C1["PackageData"] -- "contains" --> C2["ImageBank"]
        C1 -- "contains" --> C3["SoundBank"]
        C1 -- "contains" --> C4["FontBank"]
        
        D1["ImageOffsets"] -- "points to" --> C2
        D2["SoundOffsets"] -- "points to" --> C3
        D3["FontOffsets"] -- "points to" --> C4
        
        E1["ChunkID: 0x5555"] --> D1
        E2["ChunkID: 0x5557"] --> D2
        E3["ChunkID: 0x5556"] --> D3
    end
    
    A --> E1
```
**Sources:** [Nebula.Core/Data/Chunks/BankChunks/Images/ImageOffsets.cs:12-27](), [Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundOffsets.cs:12-27](), [Nebula.Core/Data/Chunks/BankChunks/Fonts/FontOffsets.cs:12-27]()

---

## Audio and Font Banks
These banks handle the storage and reconstruction of media. `SoundBank` is particularly complex as it must handle platform-specific formats (Android, iOS, Flash) and reconstruct valid RIFF/WAVE headers from raw sample data.

*   **SoundBank**: Manages `Sound` chunks and maintains a dictionary of `ExternalFiles` for mobile deployments [Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundBank.cs:9-13]().
*   **FontBank**: Stores `Font` definitions. In mobile formats (Android/iOS), fonts are typically uncompressed, whereas desktop versions use compression [Nebula.Core/Data/Chunks/BankChunks/Fonts/FontBank.cs:28-32]().
*   **TrueTypeFontBank**: Specifically for embedded `.ttf` files found in APK or IPA packages.

For details, see [Audio and Font Banks](#9.1).

---

## Shader Banks
The `ShaderBank` (Chunk ID `0x2243`) stores visual effect definitions used for ink effects and transitions. Modern Fusion 2.5+ applications on Windows utilize an offset-based lookup for shaders [Nebula.Core/Data/Chunks/BankChunks/Shaders/ShaderBank.cs:15-39]().

*   **MFAShaderLookup**: A list used during MFA reconstruction to map internal handles back to named shader files [Nebula.Core/Data/Chunks/BankChunks/Shaders/ShaderBank.cs:11]().
*   **DX9ShaderBank**: A fallback bank for DirectX 9 specific shader storage, accessed via the `ShaderBank` indexer if the primary bank does not contain the requested handle [Nebula.Core/Data/Chunks/BankChunks/Shaders/ShaderBank.cs:69-91]().

For details, see [Shader Banks](#9.2).

---

## Binary and Pack Data
Applications can embed raw files (e.g., CSV, JSON, or custom binary data) that are stored in the `BinaryFiles` bank. These are often referenced by extensions or the "Binary Data" tab in the Fusion editor.

```mermaid
graph LR
    subgraph "Nebula.Core Data Structures"
        PD["PackageData"]
        BF["BinaryFiles Bank"]
        PK["PackData Bank"]
    end

    subgraph "File Operations"
        RD["ReadCCN()"]
        WD["AssetDumper.BinaryFileDumper"]
    end

    PD --> BF
    PD --> PK
    RD -- "populates" --> BF
    WD -- "extracts from" --> BF
```

**Sources:** [Nebula.Core/Data/Chunks/BankChunks/Shaders/ShaderBank.cs:41](), [Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundBank.cs:23](), [Nebula.Core/Data/Chunks/BankChunks/Fonts/FontBank.cs:19]()

---

# Page: Audio and Font Banks

# Audio and Font Banks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs](Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Fonts/FontBank.cs](Nebula.Core/Data/Chunks/BankChunks/Fonts/FontBank.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Fonts/FontOffsets.cs](Nebula.Core/Data/Chunks/BankChunks/Fonts/FontOffsets.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/ImageOffsets.cs](Nebula.Core/Data/Chunks/BankChunks/Images/ImageOffsets.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Music/Music.cs](Nebula.Core/Data/Chunks/BankChunks/Music/Music.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Music/MusicBank.cs](Nebula.Core/Data/Chunks/BankChunks/Music/MusicBank.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Music/MusicOffsets.cs](Nebula.Core/Data/Chunks/BankChunks/Music/MusicOffsets.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs](Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundBank.cs](Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundBank.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundOffsets.cs](Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundOffsets.cs)
- [Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFont.cs](Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFont.cs)
- [Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontBank.cs](Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontBank.cs)
- [Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontInfo.cs](Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontInfo.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectFormattedText.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectFormattedText.cs)

</details>



This page details the implementation of asset banks for audio (Sound and Music) and typography (Bitmap Fonts and TrueType Fonts) within NebulaFD. These banks manage the storage, decompression, and platform-specific resolution of assets across Fusion 1.5, 2.0, and 2.5.

## SoundBank and Sound Chunks

The `SoundBank` class [Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundBank.cs:7-83]() serves as a container for all audio samples in a package. It manages a dictionary of `Sound` objects indexed by their `Handle`.

### Platform-Specific Sound Loading
The `Sound` chunk [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs:6-157]() implements highly conditional logic based on the target platform flags set in `NebulaCore`.

*   **Android/iOS**: Sounds are often stored as external files within the APK/IPA. The `SoundBank.ExternalFiles` dictionary [Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundBank.cs:9]() is populated by mobile file readers (e.g., `APKFileReader`) and then mapped to `Sound` objects during `ReadCCN` using internal filenames like `s0001` [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs:33-53]().
*   **Flash/HTML**: Only metadata (Handle, Name, Frequency) is typically read from the chunk, as the runtime handles the actual audio data externally [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs:62-75]().
*   **Fusion 1.5**: Uses `SoundOffsets` [Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundOffsets.cs]() to locate data within the bank and employs `Decompressor.DecompressOPFBlock` for the proprietary OPF compression [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs:80-90]().
*   **Fusion 2.5**: Standardizes on 0-based handles (internally decremented by 1) [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs:78-79]() and supports Zlib block decompression [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs:108-112]().

### Audio Data Reconstruction
Fusion often stores sound data in a raw or stripped format. The `FixSoundData` method [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs:158-168]() is responsible for reconstructing valid RIFF/WAVE headers.

| Feature | Description |
| :--- | :--- |
| **ADPCM Fact Chunk** | When format tag is 2 (ADPCM), NebulaFD writes a `fact` chunk to the reconstructed WAVE file. |
| **SampleParameters** | A static list [Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundBank.cs:10]() used to resolve sound names for event parameters after the bank is fully loaded [Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundBank.cs:45-46](). |
| **Flags** | A `BitDict` containing `LoadOnCall`, `PlayFromDisk`, and `HasName` [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs:11-17](). |

### Audio Data Flow (CCN to MFA)
This diagram illustrates how raw sound data is extracted from platform-specific CCN structures and normalized into the MFA bank format.

**Sound Reconstruction Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Audio Data"]
        B["RIFF/WAVE Header"]
        C["MFA Sound Bank"]
    end

    subgraph "Code Entity Space"
        D["Sound.ReadCCN()"]
        E["Sound.FixSoundData()"]
        F["Decompressor.DecompressBlock()"]
        G["SoundBank.ExternalFiles"]
        H["Sound.WriteMFA()"]
    end

    D -- "If Android" --> G
    D -- "If Compressed" --> F
    F --> E
    E --> H
    H --> C
    
    style D stroke-width:2px
    style H stroke-width:2px
```
Sources: [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs:28-157](), [Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundBank.cs:21-47]()

## MusicBank and Music Chunks

`MusicBank` [Nebula.Core/Data/Chunks/BankChunks/Music/MusicBank.cs:6-75]() functions similarly to the SoundBank but handles tracker modules or MIDI files. 

*   **MusicOffsets**: In older versions (Fusion 1.5), `MusicOffsets` [Nebula.Core/Data/Chunks/BankChunks/Music/MusicOffsets.cs:6-63]() provides the byte offsets for each music entry within the `MusicBank` data [Nebula.Core/Data/Chunks/BankChunks/Music/MusicOffsets.cs:28-45]().
*   **Handling**: Unlike sounds, music data is skipped for mobile/web platforms during CCN reading as they are typically handled as external assets [Nebula.Core/Data/Chunks/BankChunks/Music/Music.cs:23-24]().

Sources: [Nebula.Core/Data/Chunks/BankChunks/Music/Music.cs:5-92](), [Nebula.Core/Data/Chunks/BankChunks/Music/MusicBank.cs:6-75]()

## Font Banks

NebulaFD distinguishes between legacy bitmap fonts and modern TrueType fonts.

### FontBank (Bitmap Fonts)
The `FontBank` [Nebula.Core/Data/Chunks/BankChunks/Fonts/FontBank.cs:6-71]() stores `Font` objects which define typeface metadata (FaceName, Size, Weight, Italic, etc.).
*   **Fusion 1.5 Support**: Utilizes `FontOffsets` [Nebula.Core/Data/Chunks/BankChunks/Fonts/FontOffsets.cs:6-63]() to seek to specific font definitions within the bank [Nebula.Core/Data/Chunks/BankChunks/Fonts/FontOffsets.cs:28-45]().
*   **Compression**: Fonts are generally compressed in desktop builds but uncompressed for Android/iOS/Flash/HTML [Nebula.Core/Data/Chunks/BankChunks/Fonts/FontBank.cs:29]().

### TrueTypeFontBank
The `TrueTypeFontBank` [Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontBank.cs:5-56]() and `TrueTypeFontInfo` [Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontInfo.cs:5-44]() manage embedded TTF files.
*   **Extraction**: TTF data is often extracted from the application package (e.g., APK `assets` or IPA root).
*   **Mapping**: `TrueTypeFontInfo` maps file offsets to font names by reading 96-byte records [Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontInfo.cs:17-26]().

**Font System Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Font Metadata"]
        B["TTF File"]
    end

    subgraph "Code Entity Space"
        C["FontBank.Fonts"]
        D["FontOffsets.SortedOffsets"]
        E["TrueTypeFontBank.Fonts"]
        F["TrueTypeFontInfo.ReadCCN()"]
    end

    D -- "Locates" --> C
    F -- "Names" --> E
```
Sources: [Nebula.Core/Data/Chunks/BankChunks/Fonts/FontBank.cs:6-71](), [Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontBank.cs:5-56]()

## Summary of Bank Chunk IDs

| Chunk Type | Chunk ID | Class Name |
| :--- | :--- | :--- |
| Sound Bank | `0x6668` | `SoundBank` |
| Music Bank | `0x6669` | `MusicBank` |
| Font Bank | `0x6667` | `FontBank` |
| Image Offsets | `0x5555` | `ImageOffsets` |
| Font Offsets | `0x5556` | `FontOffsets` |
| Music Offsets | `0x5558` | `MusicOffsets` |
| TTF Info | `0x2258` | `TrueTypeFontInfo` |
| TTF Bank | `0x2259` | `TrueTypeFontBank` |

Sources: [Nebula.Core/Data/Chunks/BankChunks/Sounds/SoundBank.cs:18](), [Nebula.Core/Data/Chunks/BankChunks/Music/MusicBank.cs:14](), [Nebula.Core/Data/Chunks/BankChunks/Fonts/FontBank.cs:14](), [Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontBank.cs:13]()

---

# Page: Shader Banks

# Shader Banks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/BankChunks/Shaders/DX9ShaderBank.cs](Nebula.Core/Data/Chunks/BankChunks/Shaders/DX9ShaderBank.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Shaders/Shader.cs](Nebula.Core/Data/Chunks/BankChunks/Shaders/Shader.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Shaders/ShaderBank.cs](Nebula.Core/Data/Chunks/BankChunks/Shaders/ShaderBank.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameEffects.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameEffects.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameLayerEffect.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameLayerEffect.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoShader.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoShader.cs)
- [Nebula.Tools/GameDumper/AssetDumpers/ShaderDumper.cs](Nebula.Tools/GameDumper/AssetDumpers/ShaderDumper.cs)

</details>



The **Shader Bank** system in NebulaFD manages the storage, retrieval, and parameterization of pixel shaders (DirectX Effect files or compiled bytecode) used throughout a Clickteam Fusion application. Shaders are referenced by frames, layers, and individual objects to apply visual effects such as color manipulation, distortions, or custom blending.

## Shader Architecture

NebulaFD distinguishes between standard shaders (often DX11 or cross-platform) and legacy DirectX 9 shaders. Both are stored in specialized bank chunks within the `PackageData`.

### Data Flow Overview

The following diagram illustrates how shaders are stored in banks and subsequently referenced by various frame and object components.

**Shader Reference and Storage Map**
```mermaid
graph TD
    subgraph Banks ["Asset Banks (PackageData)"]
        SB["ShaderBank (0x2243)"]
        DX9SB["DX9ShaderBank (0x225A)"]
    end

    subgraph Entities ["Scene Entities"]
        FE["FrameEffects"]
        FLE["FrameLayerEffect"]
        OIS["ObjectInfoShader"]
    end

    SB -->|"ShaderHandle (Index)"| FE
    SB -->|"ShaderHandle (Index)"| FLE
    DX9SB -.->|"Fallback Lookup"| SB
    SB -->|"ShaderHandle (Index)"| OIS

    subgraph ShaderStructure ["Shader Internal Structure"]
        S["Shader Class"]
        SP["ShaderParameter"]
        S -->|"Contains"| SP
    end

    SB -->|"Stores"| S
```
**Sources:** [Nebula.Core/Data/Chunks/BankChunks/Shaders/ShaderBank.cs:7-17](), [Nebula.Core/Data/Chunks/BankChunks/Shaders/DX9ShaderBank.cs:5-14](), [Nebula.Core/Data/Chunks/FrameChunks/FrameEffects.cs:14-16](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoShader.cs:9-10]()

## Shader Storage Classes

### ShaderBank
The `ShaderBank` (Chunk ID `0x2243`) is the primary container for shaders. It maintains an array of file offsets and a dictionary of `Shader` objects keyed by their handle (index) [Nebula.Core/Data/Chunks/BankChunks/Shaders/ShaderBank.cs:7-10]().
* **MFAShaderLookup**: A list of shader names used during MFA reconstruction to ensure unique handles and proper mapping [Nebula.Core/Data/Chunks/BankChunks/Shaders/ShaderBank.cs:11-11]().
* **Lookup Logic**: The bank provides a custom indexer that falls back to `DX9ShaderBank` if a handle is not found in the primary bank [Nebula.Core/Data/Chunks/BankChunks/Shaders/ShaderBank.cs:69-91]().

### DX9ShaderBank
The `DX9ShaderBank` (Chunk ID `0x225A`) specifically handles shaders designed for the DirectX 9 runtime [Nebula.Core/Data/Chunks/BankChunks/Shaders/DX9ShaderBank.cs:5-14](). Its structure is identical to the standard `ShaderBank` but serves as a secondary storage layer.

### Shader Class
The `Shader` class represents an individual effect file.
* **Compiled State**: Shaders can be stored as raw ASCII `.fx` source or compiled `DXBC` bytecode [Nebula.Core/Data/Chunks/BankChunks/Shaders/Shader.cs:46-53]().
* **Handle & Name**: In Fusion 2.5 (Build 296+), names are often obfuscated or removed in CCN files, leading NebulaFD to generate temporary names like `Shader_{index}.fx` [Nebula.Core/Data/Chunks/BankChunks/Shaders/Shader.cs:28-32]().
* **FXData**: The raw binary content of the shader file [Nebula.Core/Data/Chunks/BankChunks/Shaders/Shader.cs:11-11]().

**Sources:** [Nebula.Core/Data/Chunks/BankChunks/Shaders/ShaderBank.cs:19-42](), [Nebula.Core/Data/Chunks/BankChunks/Shaders/Shader.cs:6-17](), [Nebula.Core/Data/Chunks/BankChunks/Shaders/DX9ShaderBank.cs:16-39]()

## Shader Parameters

Shaders utilize `ShaderParameter` objects to define the inputs required by the `.fx` file (e.g., `fIntensity`, `fColor`).

| Parameter Type | Data Field | Description |
| :--- | :--- | :--- |
| **0 (Int)** | `Value` | Integer values, often used for checkboxes or discrete selections. |
| **1 (Float)** | `FloatValue` | Floating point values for continuous ranges. |
| **2 (Color)** | `Value` | Encoded as an integer (INT_FLOAT4). |
| **3 (Image)** | `Value` | References to secondary textures. |

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/FrameLayerEffect.cs:66-70](), [Nebula.Tools/GameDumper/AssetDumpers/ShaderDumper.cs:129-152]()

## Shader Implementation in Scenes

### Frame and Layer Effects
Shaders are applied at two levels within a frame:
1.  **FrameEffects**: Applied to the entire frame [Nebula.Core/Data/Chunks/FrameChunks/FrameEffects.cs:8-16]().
2.  **FrameLayerEffect**: Applied to specific layers [Nebula.Core/Data/Chunks/FrameChunks/FrameLayerEffect.cs:8-16]().

Both chunks store a `ShaderHandle` which is resolved against the `ShaderBank` during `ReadCCN`. If the platform is not Windows and the handle is missing, the shader is discarded to prevent runtime errors [Nebula.Core/Data/Chunks/FrameChunks/FrameLayerEffect.cs:37-53]().

### Object-Level Shaders
The `ObjectInfoShader` chunk (ID `0x4448`) assigns a shader to a specific object instance. Unlike frame-level effects, this chunk often stores a specific array of integer parameters that correspond to the shader's defined inputs [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoShader.cs:7-16]().

**Sources:** [Nebula.Core/Data/Chunks/FrameChunks/FrameLayerEffect.cs:23-53](), [Nebula.Core/Data/Chunks/ObjectChunks/ObjectInfoShader.cs:18-34]()

## Asset Dumping and XML Generation

The `ShaderDumper` tool extracts shaders and generates the `.xml` metadata files required by the Clickteam Fusion editor to recognize the parameters.

**Shader Extraction Logic**
```mermaid
sequenceDiagram
    participant D as ShaderDumper
    participant B as ShaderBank
    participant S as Shader
    participant X as XMLWriter

    D->>B: Iterate Shaders
    B->>S: Get FXData
    alt is Android
        D->>D: Save as .fxao
    else is Windows
        D->>D: Save as .fxc (compiled) or .fx
    end
    D->>X: GenerateXML(Shader, FXData)
    X->>D: Return XML String
    D->>D: Save .xml metadata
```

During XML generation, the dumper attempts to reconstruct the UI property type (e.g., `checkbox` vs `edit`) by scanning the shader's source code for `bool` keywords or specific register assignments [Nebula.Tools/GameDumper/AssetDumpers/ShaderDumper.cs:133-138]().

**Sources:** [Nebula.Tools/GameDumper/AssetDumpers/ShaderDumper.cs:16-59](), [Nebula.Tools/GameDumper/AssetDumpers/ShaderDumper.cs:61-108]()

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Utilities/DebugDumper.cs](Nebula.Core/Utilities/DebugDumper.cs)
- [Nebula.Tools/GameDumper/AssetDump.cs](Nebula.Tools/GameDumper/AssetDump.cs)
- [Nebula.Tools/GameDumper/AssetDumpers/BinaryFileDumper.cs](Nebula.Tools/GameDumper/AssetDumpers/BinaryFileDumper.cs)
- [Nebula.Tools/GameDumper/GameDumper.csproj](Nebula.Tools/GameDumper/GameDumper.csproj)
- [Nebula.sln](Nebula.sln)

</details>



The `Nebula.Tools` project contains the extensible suite of utilities used to process, extract, and convert data from Clickteam Fusion applications. These tools are discovered dynamically by the CLI and operate on the unified `PackageData` model populated by the file readers.

## Nebula.Tools Infrastructure

The tools are organized within the `Nebula.Tools` solution folder [Nebula.sln:10-11](). Each tool implements the `INebulaTool` interface, allowing the `Nebula.CLI` to scan the `Tools/` directory and present available options to the user.

### Tool Execution Flow

The following diagram illustrates how tools interact with the core library and the user interface.

**Tool Discovery and Execution Logic**
```mermaid
graph TD
    subgraph "CLI Space"
        CLI["Nebula.CLI"]
        Discovery["Assembly Scanning"]
    end

    subgraph "Code Entity Space (Nebula.Tools)"
        ITool["INebulaTool Interface"]
        AD["AssetDump"]
        MP["MFAParser"]
    end

    subgraph "Data Space"
        NC["NebulaCore.PackageData"]
    end

    CLI --> Discovery
    Discovery -- "Loads" --> ITool
    ITool <|-- AD
    ITool <|-- MP
    AD -- "Reads" --> NC
    MP -- "Reads/Writes" --> NC
```
Sources: [Nebula.sln:10-13](), [Nebula.Tools/GameDumper/AssetDump.cs:8-10]()

---

## Asset Dumper

The **Asset Dumper** is a multi-purpose extraction utility designed to export raw assets from a loaded package into organized directories. It utilizes the `Spectre.Console` library to provide an interactive `MultiSelectionPrompt` for users to choose specific asset types for extraction [Nebula.Tools/GameDumper/AssetDump.cs:41-48]().

### Key Features
*   **Parallel Execution**: Selected tasks (e.g., dumping images and sounds simultaneously) are wrapped in `Task` objects and executed in parallel using `Task.WaitAll` [Nebula.Tools/GameDumper/AssetDump.cs:91-94]().
*   **Asset Categorization**: Individual dumpers handle specific data types, such as `ImageDumper`, `SoundDumper`, and `BinaryFileDumper` [Nebula.Tools/GameDumper/AssetDump.cs:56-79]().
*   **Binary Extraction**: The `BinaryFileDumper` specifically extracts embedded files while maintaining relative path structures and resolving naming conflicts [Nebula.Tools/GameDumper/AssetDumpers/BinaryFileDumper.cs:26-39]().

For details, see [Asset Dumper](#10.1).

Sources: [Nebula.Tools/GameDumper/AssetDump.cs:19-40](), [Nebula.Tools/GameDumper/AssetDumpers/BinaryFileDumper.cs:9-24]()

---

## MFA Parser

The **MFA Parser** is the primary conversion tool in NebulaFD. It transforms the chunk-based CCN runtime format back into the bank-based MFA (Multimedia Fusion Application) format used by the Clickteam Fusion editor.

### Key Features
*   **Bank Serialization**: Sequential writing of Font, Sound, Music, and Image banks.
*   **Icon Generation**: Creation of application icons, object icons, and frame thumbnails required for the editor's workspace.
*   **Image Normalization**: Uses `PrepareForMfa()` to ensure image data is compatible with editor expectations.

For details, see [MFA Parser](#10.2).

---

## Diagnostic Utilities

Nebula provides internal utilities for debugging the parsing process, primarily located within the `Nebula.Core` project but utilized by the tools.

### Debug Dumper
The `DebugDumper` is used to export raw binary chunks during the parsing process if the `Parameters.DumpAllChunks` flag is enabled [Nebula.Core/Utilities/DebugDumper.cs:11-12](). This is essential for reverse-engineering unknown chunk types or verifying decryption accuracy.

| Method | Purpose |
| :--- | :--- |
| `Clean()` | Deletes the `DebugDumps` directory to start a fresh session [Nebula.Core/Utilities/DebugDumper.cs:9-17](). |
| `Dump(...)` | Writes a specific byte range from a `ByteReader` to a `.bin` file in a categorized folder [Nebula.Core/Utilities/DebugDumper.cs:19-39](). |

**Diagnostic Data Flow**
```mermaid
graph LR
    subgraph "Core Utilities"
        DD["DebugDumper"]
    end

    subgraph "Input Stream"
        BR["ByteReader"]
    end

    subgraph "File System"
        BIN[".bin files"]
        DIR["/DebugDumps/"]
    end

    BR -- "ReadBytes()" --> DD
    DD -- "Write" --> BIN
    BIN -- "Stored in" --> DIR
```
Sources: [Nebula.Core/Utilities/DebugDumper.cs:7-40]()

---

# Page: Asset Dumper

# Asset Dumper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/BankChunks/Shaders/Shader.cs](Nebula.Core/Data/Chunks/BankChunks/Shaders/Shader.cs)
- [Nebula.Core/Utilities/DebugDumper.cs](Nebula.Core/Utilities/DebugDumper.cs)
- [Nebula.Tools/GameDumper/AssetDump.cs](Nebula.Tools/GameDumper/AssetDump.cs)
- [Nebula.Tools/GameDumper/AssetDumpers/BinaryFileDumper.cs](Nebula.Tools/GameDumper/AssetDumpers/BinaryFileDumper.cs)
- [Nebula.Tools/GameDumper/AssetDumpers/FontDumper.cs](Nebula.Tools/GameDumper/AssetDumpers/FontDumper.cs)
- [Nebula.Tools/GameDumper/AssetDumpers/IconDumper.cs](Nebula.Tools/GameDumper/AssetDumpers/IconDumper.cs)
- [Nebula.Tools/GameDumper/AssetDumpers/ImageDumper.cs](Nebula.Tools/GameDumper/AssetDumpers/ImageDumper.cs)
- [Nebula.Tools/GameDumper/AssetDumpers/MusicDumper.cs](Nebula.Tools/GameDumper/AssetDumpers/MusicDumper.cs)
- [Nebula.Tools/GameDumper/AssetDumpers/PackDataDumper.cs](Nebula.Tools/GameDumper/AssetDumpers/PackDataDumper.cs)
- [Nebula.Tools/GameDumper/AssetDumpers/ShaderDumper.cs](Nebula.Tools/GameDumper/AssetDumpers/ShaderDumper.cs)
- [Nebula.Tools/GameDumper/AssetDumpers/SoundDumper.cs](Nebula.Tools/GameDumper/AssetDumpers/SoundDumper.cs)
- [Nebula.sln](Nebula.sln)

</details>



The Asset Dumper is a core utility within the `Nebula.Tools` project, implemented via the `AssetDump` class which adheres to the `INebulaTool` interface [Nebula.Tools/GameDumper/AssetDump.cs:8-9](). It provides an interactive, multi-select command-line interface for extracting embedded resources from Clickteam Fusion applications into standard file formats (PNG, WAV, MID, TTF, FX, etc.).

## System Overview

The tool operates by scanning the global `NebulaCore.PackageData` state to identify available asset banks [Nebula.Tools/GameDumper/AssetDump.cs:24-40](). It utilizes a parallel execution model where selected dumping tasks are dispatched as asynchronous operations, tracked by a unified progress visualization [Nebula.Tools/GameDumper/AssetDump.cs:87-95]().

### Data Flow and Execution

The following diagram illustrates the transition from the interactive menu selection to the specific dumper implementations.

**Asset Dump Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserChoice["User selects 'Dump Images', 'Dump Sounds', etc."]
    end

    subgraph "Code Entity Space"
        Tool["AssetDump : INebulaTool"]
        Menu["MultiSelectionPrompt"]
        Bank["NebulaCore.PackageData"]
        
        ImgD["ImageDumper::Execute()"]
        SndD["SoundDumper::Execute()"]
        ShdD["ShaderDumper::Execute()"]
        BinD["BinaryFileDumper::Execute()"]
        
        Tool --> Menu
        Menu -- "selectedTasks" --> Tool
        Tool -- "Task.Start()" --> ImgD
        Tool -- "Task.Start()" --> SndD
        Tool -- "Task.Start()" --> ShdD
        Tool -- "Task.Start()" --> BinD
        
        ImgD --> Bank
        SndD --> Bank
    end
```
Sources: [Nebula.Tools/GameDumper/AssetDump.cs:41-81](), [Nebula.Tools/GameDumper/AssetDump.cs:87-95]()

## Specialized Asset Dumpers

### Image and Icon Dumpers
The `ImageDumper` and `IconDumper` extract graphical assets from the `ImageBank` and `IconBank`.
*   **ImageDumper**: Uses `Task.Factory.StartNew` to parallelize the extraction of images [Nebula.Tools/GameDumper/AssetDumpers/ImageDumper.cs:26-34](). It leverages `Image.GetBitmap()` to convert internal Fusion graphic formats into GDI+ Bitmaps before saving as PNG [Nebula.Tools/GameDumper/AssetDumpers/ImageDumper.cs:28-29]().
*   **IconDumper**: Specifically targets `MFAPackageData.IconBank`, which contains application and object icons used within the MFA editor [Nebula.Tools/GameDumper/AssetDumpers/IconDumper.cs:16-19]().

### Audio Dumpers
*   **SoundDumper**: Iterates through `SoundBank.Sounds`. It includes a signature-based extension detector `GetExtension()` that identifies `RIFF` (.wav), `OggS` (.ogg), `FORM` (.aiff), and `ID3` (.mp3) headers [Nebula.Tools/GameDumper/AssetDumpers/SoundDumper.cs:18-43]().
*   **MusicDumper**: Extracts MIDI data from `MusicBank.Music`, appending the `.mid` extension [Nebula.Tools/GameDumper/AssetDumpers/MusicDumper.cs:18-23]().

### Shader Dumper
The `ShaderDumper` handles the extraction of HLSL shaders and their associated metadata. It processes both the standard `ShaderBank` and the `DX9ShaderBank` [Nebula.Tools/GameDumper/AssetDumpers/ShaderDumper.cs:20-21]().

*   **Logic**: If the platform is Android, it exports as `.fxao` (OpenGL); otherwise, it exports as `.fxc` (compiled) or `.fx` (source) [Nebula.Tools/GameDumper/AssetDumpers/ShaderDumper.cs:30-33]().
*   **XML Generation**: A `GenerateXML()` method reconstructs the Clickteam `.xml` effect description file [Nebula.Tools/GameDumper/AssetDumpers/ShaderDumper.cs:61-150](). It parses the shader's `FXData` to identify texture registers and sampler states to determine if `BackgroundTexture` is required [Nebula.Tools/GameDumper/AssetDumpers/ShaderDumper.cs:83-108]().

### File and Data Dumpers
*   **BinaryFileDumper**: Extracts files stored in the "Binary Files" tab of the Fusion editor. It includes logic in `GetPath()` to reconstruct original directory structures while preventing path traversal via `..\\` stripping [Nebula.Tools/GameDumper/AssetDumpers/BinaryFileDumper.cs:18-34]().
*   **PackDataDumper**: Extracts files from the `PackData` bank, often used for external files bundled with the executable [Nebula.Tools/GameDumper/AssetDumpers/PackDataDumper.cs:13-24]().

## Diagnostic Tools

### DebugDumper
`DebugDumper` is an internal utility used for engine development. When `Parameters.DumpAllChunks` is enabled, it exports raw binary segments of chunks during the parsing process to a `DebugDumps` directory [Nebula.Core/Utilities/DebugDumper.cs:11-15]().

**Debug Dump Data Flow**
```mermaid
graph LR
    subgraph "Nebula.Core.Memory"
        BR["ByteReader"]
    end

    subgraph "Nebula.Core.Utilities"
        DD["DebugDumper::Dump()"]
    end

    subgraph "FileSystem"
        BinFile["DebugDumps/{category}/{fileName}.bin"]
    end

    BR -- "ReadBytes(size)" --> DD
    DD -- "File.Open(path, Create)" --> BinFile
    DD -- "reader.Seek(pos)" --> BR
```
Sources: [Nebula.Core/Utilities/DebugDumper.cs:19-40]()

## Implementation Summary

| Dumper Class | Target Bank | Output Formats | Key Methods |
| :--- | :--- | :--- | :--- |
| `ImageDumper` | `ImageBank` | `.png` | `GetBitmap()`, `DisposeBmp()` |
| `SoundDumper` | `SoundBank` | `.wav`, `.ogg`, `.mp3` | `GetExtension()` |
| `ShaderDumper` | `ShaderBank` | `.fx`, `.fxc`, `.xml` | `GenerateXML()`, `GetFXData()` |
| `BinaryFileDumper`| `BinaryFiles` | Original | `GetPath()` |
| `PackDataDumper` | `PackData` | Original | `GetPath()` |

Sources: [Nebula.Tools/GameDumper/AssetDumpers/ImageDumper.cs:28-30](), [Nebula.Tools/GameDumper/AssetDumpers/SoundDumper.cs:27-44](), [Nebula.Tools/GameDumper/AssetDumpers/ShaderDumper.cs:16-43](), [Nebula.Tools/GameDumper/AssetDumpers/BinaryFileDumper.cs:26-39](), [Nebula.Tools/GameDumper/AssetDumpers/PackDataDumper.cs:27-41]()

---

# Page: MFA Parser

# MFA Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.resources/NebulaLogo.png](.resources/NebulaLogo.png)
- [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs](Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Frame.cs](Nebula.Core/Data/Chunks/FrameChunks/Frame.cs)
- [Nebula.Core/Utilities/ImageTranslatorCPU.cs](Nebula.Core/Utilities/ImageTranslatorCPU.cs)
- [Nebula.Core/Utilities/ImageTranslatorGPU.cs](Nebula.Core/Utilities/ImageTranslatorGPU.cs)
- [Nebula.Tools/GameDumper/MFAParser.cs](Nebula.Tools/GameDumper/MFAParser.cs)

</details>



The `MFAParser` is an implementation of `INebulaTool` that facilitates the full conversion pipeline from a runtime CCN package (or other supported formats) into a valid Clickteam Fusion 2.5 Edit-time MFA file. This process involves complex asset normalization, icon generation for the editor interface, and the serialization of bank-based data structures required by the Fusion editor.

## Conversion Pipeline Overview

The conversion follows a sequential flow from raw runtime data to serialized MFA banks.

### 1. Image Normalization
Runtime images often use platform-specific optimizations (e.g., Android modes, Flash formats, or RLE compression). The `MFAParser` triggers `PrepareForMfa()` on every image in the `ImageBank` to ensure they are converted to a standard 24-bit masked or 32-bit ARGB format compatible with the MFA specification.

### 2. Icon Bank Generation
MFA files require several types of icons that are not typically present in runtime CCN files:
*   **Application Icons:** Extracted from the source executable or substituted with a default MMF2/Fusion icon.
*   **Object Icons:** Generated per object using `GenerateObjectIcon()`. It attempts to use the first frame of an animation or looks up a representative icon in `.resources/ObjectIcons/`.
*   **Frame Thumbnails:** Generated via `MakeFrameIcon()`, which creates a scaled-down preview of the frame's initial layout.

### 3. Serialization
The parser writes the `MFU2` header followed by sequential banks:
*   `AppHeader`, `AppName`, `Author`, `Copyright`.
*   Asset Banks: `ImageBank`, `FontBank`, `SoundBank`, `MusicBank`.
*   Structural Banks: `QualifierBank`, `ExtensionBank`, `FrameBank`.

Sources: `[Nebula.Tools/GameDumper/MFAParser.cs:22-53]()`, `[Nebula.Tools/GameDumper/MFAParser.cs:55-118]()`

## Code Entity Map: Conversion Flow

This diagram maps the high-level conversion stages to the specific classes and methods responsible for the data transformation.

Title: MFA Parser Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Normalize Images"
        "Generate Icons"
        "Write MFA File"
    end

    subgraph "Code Entity Space"
        A["NebulaCore.PackageData"] --> B["MFAParser.Execute()"]
        B --> C["Image.PrepareForMfa()"]
        B --> D["MFAParser.GenerateObjectIcon()"]
        B --> E["MFAParser.MakeFrameIcon()"]
        
        C --> F["ByteWriter"]
        D --> G["IconBank (ImageBank)"]
        E --> G
        
        F --> H["MFU2 Header"]
        G --> I["Sequential Bank Serialization"]
    end

    "Normalize Images" -.-> C
    "Generate Icons" -.-> D
    "Generate Icons" -.-> E
    "Write MFA File" -.-> I
```
Sources: `[Nebula.Tools/GameDumper/MFAParser.cs:31-53]()`, `[Nebula.Tools/GameDumper/MFAParser.cs:122-153]()`

## Key Implementation Details

### Image Preparation
The `PrepareForMfa()` method is critical for compatibility. It converts internal `GraphicMode` representations (0-9) into the standard Mode 4 (24-bit + Mask) or Mode 8 (32-bit ARGB) used by the Fusion editor. This process is parallelized using `Task.Factory` to improve performance on large asset libraries.

### Icon Lookup and Generation
The `MFAParser` maintains a specific `IconBank` (an instance of `ImageBank`). 

| Icon Type | Source / Method | File Reference |
| :--- | :--- | :--- |
| **App Icons** | `NebulaCore.CurrentReader.Icons` or `MMFApplication.png` | `[Nebula.Tools/GameDumper/MFAParser.cs:57-118]()` |
| **Object Icons** | `GenerateObjectIcon(ObjectInfo)` | `[Nebula.Tools/GameDumper/MFAParser.cs:129-131]()` |
| **Frame Icons** | `MakeFrameIcon(Frame)` | `[Nebula.Tools/GameDumper/MFAParser.cs:187-188]()` |

For objects, if no image is available (e.g., logic-only objects), the parser searches the `.resources/ObjectIcons/` directory for a matching `.png` based on the object type or extension name.

### Serialization Order
The MFA format is strictly sequential. The `MFAParser` utilizes `ByteWriter` to output data in the following order:
1.  **Header:** `MFU2` signature.
2.  **App Metadata:** Chunks like `AppHeader`, `AppName`, and `AppIcons`.
3.  **Global Banks:** Serialization of the `ImageBank`, `SoundBank`, and `MusicBank`.
4.  **Frame Bank:** Iterates through `NebulaCore.PackageData.Frames`, calling `WriteMFA()` on each `Frame` object.
5.  **Offset Table:** A table of file offsets for each frame is written to allow the editor to seek to specific frames.

Sources: `[Nebula.Tools/GameDumper/MFAParser.cs:36-44]()`, `[Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:143-170]()`

## Code Entity Map: Object to MFA Mapping

This diagram illustrates how runtime `ObjectInfo` and `Frame` structures are transformed into their MFA-specific counterparts during the writing process.

Title: Runtime to MFA Mapping
```mermaid
graph LR
    subgraph "Runtime Objects (CCN)"
        OI["ObjectInfo"]
        FI["FrameInstance"]
        F["Frame"]
    end

    subgraph "MFA Parser Logic"
        MOI["MFAObjectInfo"]
        MFI["MFAFrameInfo"]
        IB["IconBank"]
    end

    subgraph "Output (MFA File)"
        W["ByteWriter.WriteMFA()"]
    end

    OI -->|GenerateObjectIcon| IB
    OI --> MOI
    FI --> MOI
    F --> MFI
    
    MOI --> W
    MFI --> W
    IB --> W
```
Sources: `[Nebula.Tools/GameDumper/MFAParser.cs:122-170]()`, `[Nebula.Core/Data/Chunks/FrameChunks/Frame.cs:171-180]()`

## Technical Considerations

### Memory Management
Because MFA conversion involves loading and processing every image and generating numerous bitmaps for icons, the parser manually triggers `GC.Collect()` and disposes of `BitmapCache` objects to prevent Out-Of-Memory (OOM) exceptions during large dumps.

### Extension Handling
When encountering `MFAExtensionObject`, the parser attempts to preserve the original `ModulePath` and `ExtraFlags`. This ensures that third-party plugins reference the correct `.mfx` files when the generated MFA is opened in the Fusion editor.

Sources: `[Nebula.Tools/GameDumper/MFAParser.cs:28-29]()`, `[Nebula.Tools/GameDumper/MFAParser.cs:52-53]()`

---

# Page: Application Metadata Chunks

# Application Metadata Chunks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Nebula.Core/Data/Chunks/AppChunks/About.cs](Nebula.Core/Data/Chunks/AppChunks/About.cs)
- [Nebula.Core/Data/Chunks/AppChunks/AppCodePage.cs](Nebula.Core/Data/Chunks/AppChunks/AppCodePage.cs)
- [Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs](Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs)
- [Nebula.Core/Data/Chunks/AppChunks/AppName.cs](Nebula.Core/Data/Chunks/AppChunks/AppName.cs)
- [Nebula.Core/Data/Chunks/AppChunks/Author.cs](Nebula.Core/Data/Chunks/AppChunks/Author.cs)
- [Nebula.Core/Data/Chunks/AppChunks/BinaryFiles.cs](Nebula.Core/Data/Chunks/AppChunks/BinaryFiles.cs)
- [Nebula.Core/Data/Chunks/AppChunks/Copyright.cs](Nebula.Core/Data/Chunks/AppChunks/Copyright.cs)
- [Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs](Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs)
- [Nebula.Core/Data/Chunks/AppChunks/EngineVer.cs](Nebula.Core/Data/Chunks/AppChunks/EngineVer.cs)
- [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs](Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs)
- [Nebula.Core/Data/Chunks/AppChunks/Extension.cs](Nebula.Core/Data/Chunks/AppChunks/Extension.cs)
- [Nebula.Core/Data/Chunks/AppChunks/ExtensionsMini.cs](Nebula.Core/Data/Chunks/AppChunks/ExtensionsMini.cs)
- [Nebula.Core/Data/Chunks/AppChunks/ExtensionsPath.cs](Nebula.Core/Data/Chunks/AppChunks/ExtensionsPath.cs)
- [Nebula.Core/Data/Chunks/AppChunks/GlobalStrings.cs](Nebula.Core/Data/Chunks/AppChunks/GlobalStrings.cs)
- [Nebula.Core/Data/Chunks/AppChunks/HelpFile.cs](Nebula.Core/Data/Chunks/AppChunks/HelpFile.cs)
- [Nebula.Core/Data/Chunks/AppChunks/Protection.cs](Nebula.Core/Data/Chunks/AppChunks/Protection.cs)
- [Nebula.Core/Data/Chunks/AppChunks/SerialNumber.cs](Nebula.Core/Data/Chunks/AppChunks/SerialNumber.cs)
- [Nebula.Core/Data/Chunks/AppChunks/TargetFilename.cs](Nebula.Core/Data/Chunks/AppChunks/TargetFilename.cs)
- [Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontBank.cs](Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontBank.cs)
- [Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontInfo.cs](Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontInfo.cs)
- [Nebula.Core/Data/Chunks/Chunk.cs](Nebula.Core/Data/Chunks/Chunk.cs)
- [Nebula.Core/Data/Chunks/ChunkList.cs](Nebula.Core/Data/Chunks/ChunkList.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameInstances.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameInstances.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameLayers.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/FrameItems.cs](Nebula.Core/Data/Chunks/ObjectChunks/FrameItems.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectNames.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectNames.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectShaders.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectShaders.cs)
- [Nebula.Core/Memory/Decryption.cs](Nebula.Core/Memory/Decryption.cs)

</details>



Application Metadata Chunks (AppChunks) are specialized data structures within the Clickteam Fusion 2.5 binary format that store global configuration, identity information, and environmental flags for an application. These chunks are processed early in the loading sequence as they often contain data required to initialize the decryption system or determine the target platform.

## Global Chunk Registry

The `ChunkList` class maintains a `ChunkJumpTable` which maps short-integers (Chunk IDs) to specific class types. This table is used by the `Chunk.InitChunk` factory method to instantiate the correct object during binary deserialization.

| Chunk ID | Class Type | Description |
| :--- | :--- | :--- |
| `0x2223` | `AppHeader` | Core dimensions, frame rate, and display flags. |
| `0x2245` | `ExtendedHeader` | Build type, platform detection, and D3D flags. |
| `0x224F` | `EngineVer` | Fusion versioning and Steam integration info. |
| `0x2234` | `Extensions` | Registry of MFX plugins used in the application. |
| `0x2232` | `GlobalValues` | Global numeric variables. |
| `0x2233` | `GlobalStrings` | Global string variables. |
| `0x2238` | `BinaryFiles` | Embedded external files. |

Sources: [Nebula.Core/Data/Chunks/ChunkList.cs:17-129](), [Nebula.Core/Data/Chunks/Chunk.cs:23-76]()

## Core Application Headers

### AppHeader (0x2223)
The `AppHeader` chunk defines the fundamental properties of the application window and runtime behavior. It utilizes several `BitDict` objects to manage flags for display, graphics, and runtime controls.

*   **Dimensions**: Stores `AppWidth` and `AppHeight` [Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs:106-107]().
*   **Performance**: Defines `FrameRate` (FPS) and `GraphicMode` (Color depth) [Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs:100-110]().
*   **Controls**: Contains `ControlType` and `ControlKeys` arrays for 4 players [Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs:113-123]().
*   **Flags**:
    *   `Flags`: Machine-independent speed, full-screen switching, and menu bar visibility [Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs:10-24]().
    *   `NewFlags`: V-Sync, Run when minimized, and visual theme settings [Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs:26-40]().

### ExtendedHeader (0x2245)
This chunk is critical for platform detection. The `BuildType` field is used to set global platform flags in `NebulaCore`.

*   **Platform Logic**:
    *   `BuildType` 0-2: Sets `NebulaCore.Windows = true` [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs:72-76]().
    *   `BuildType` 12, 20, 34: Sets `NebulaCore.Android = true` [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs:80-84]().
    *   `BuildType` 13-15: Sets `NebulaCore.iOS = true` [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs:85-89]().
    *   `BuildType` >= 70: Detects modern consoles and potentially Fusion 3 [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs:98-104]().
*   **Rendering**: Contains `CompressionFlags` and `ExtraFlags` for Direct3D and collision logic [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs:40-53]().

Sources: [Nebula.Core/Data/Chunks/AppChunks/AppHeader.cs:8-132](), [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs:7-114]()

## Identity and Security

Metadata chunks such as `AppName`, `Author`, `Copyright`, and `EditorFilename` are not just for display; they are frequently used to generate the decryption key for protected chunks.

### Decryption Key Generation
The `EditorFilename` chunk triggers key generation. If the application is packed, the `Decryption.MakeKey` method combines `AppName`, `Copyright`, and `EditorFilename` to initialize the RC4-like `decodeBuffer` used in `TransformChunk`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["App Identity"]
        B["Security Key"]
        C["File Origin"]
    end

    subgraph "Code Entity Space"
        A --> AppName["AppName.cs"]
        A --> Copyright["Copyright.cs"]
        C --> EditorFilename["EditorFilename.cs"]
        
        AppName & Copyright & EditorFilename --> MakeKey["Decryption.MakeKey()"]
        MakeKey --> InitTable["Decryption.InitDecryptionTable()"]
        InitTable --> DecodeBuffer["decodeBuffer[256]"]
    end
```

Sources: [Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs:14-28](), [Nebula.Core/Memory/Decryption.cs:37-44](), [Nebula.Core/Memory/Decryption.cs:69-84]()

## Extension Registry

Fusion applications rely on external MFX plugins. The `Extensions` (0x2234) and `ExtensionsMini` (0x2228) chunks store the registry of these plugins.

*   **Extension Object**: Each plugin is represented by an `Extension` class containing its `Name`, `FileName`, `MagicNumber` (ID), and `Handle` [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:6-15]().
*   **Handle Mapping**: Chunks like `ObjectCommon` reference extensions via the `Handle` defined here [Nebula.Core/Data/Chunks/AppChunks/ExtensionsMini.cs:23-26]().
*   **Format Differences**: MFA format stores these with explicit Unicode flags, while CCN uses `Yuniversal` (auto-detecting encoding) [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:21-49]().

Sources: [Nebula.Core/Data/Chunks/AppChunks/Extension.cs:6-65](), [Nebula.Core/Data/Chunks/AppChunks/ExtensionsMini.cs:5-28]()

## Global Variables and Strings

Global data is managed through pairs of chunks: one for the values and one for the names (banks).

*   **GlobalValues (0x2232)**: Stores an array of integers or floats.
*   **GlobalStrings (0x2233)**: Stores an array of strings. In MFA format, this chunk also reads associated names from `GlobalStringNames` [Nebula.Core/Data/Chunks/AppChunks/GlobalStrings.cs:27-37]().
*   **Name Banks**: `GlobalValueNames` (0x223C) and `GlobalStringNames` (0x223D) provide the labels seen in the Fusion editor.

Sources: [Nebula.Core/Data/Chunks/AppChunks/GlobalStrings.cs:5-55](), [Nebula.Core/Data/Chunks/ChunkList.cs:36-47]()

## Binary Assets and Files

### BinaryFiles (0x2238)
The `BinaryFiles` chunk acts as a container for embedded assets that are not images or sounds (e.g., configuration files, shaders, or data tables).
*   Each file is wrapped in a `BinaryFile` object.
*   The `ExeOnly` (0x2240) chunk indicates whether these files should only be extracted/used by the standalone executable [Nebula.Core/Data/Chunks/ChunkList.cs:42-50]().

### TrueTypeFontInfo (0x2258)
While fonts are stored in banks, the `TrueTypeFontInfo` chunk provides the metadata mapping for TTF assets. It maps file offsets to font names within the `TrueTypeFontBank` [Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontInfo.cs:13-27]().

Sources: [Nebula.Core/Data/Chunks/AppChunks/BinaryFiles.cs:1-10](), [Nebula.Core/Data/Chunks/BankChunks/TrueTypeFonts/TrueTypeFontInfo.cs:5-43]()

## Metadata Flow Diagram

The following diagram illustrates how application metadata drives the global state of the decompiler.

```mermaid
flowchart TD
    subgraph "Binary Stream"
        CH["Chunk.InitChunk"]
    end

    subgraph "App Metadata Chunks"
        AH["AppHeader (0x2223)"]
        EH["ExtendedHeader (0x2245)"]
        EV["EngineVer (0x224F)"]
        EF["EditorFilename (0x222E)"]
    end

    subgraph "NebulaCore Global State"
        WIN["NebulaCore.Windows"]
        AND["NebulaCore.Android"]
        BLD["NebulaCore.Build"]
        KEY["Decryption.DecryptionKey"]
    end

    CH --> AH & EH & EV & EF
    
    EH -- "BuildType" --> WIN
    EH -- "BuildType" --> AND
    EV -- "EngineVersion" --> BLD
    EF -- "AppName + Copyright" --> KEY
    
    style WIN stroke-dasharray: 5 5
    style AND stroke-dasharray: 5 5
```

Sources: [Nebula.Core/Data/Chunks/AppChunks/ExtendedHeader.cs:66-105](), [Nebula.Core/Data/Chunks/AppChunks/EngineVer.cs:23-42](), [Nebula.Core/Data/Chunks/AppChunks/EditorFilename.cs:14-28]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [Nebula.Core/Data/Chunks/AppChunks/MenuBar.cs](Nebula.Core/Data/Chunks/AppChunks/MenuBar.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs](Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs](Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs)
- [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs](Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Action.cs](Nebula.Core/Data/Chunks/FrameChunks/Events/Action.cs)
- [Nebula.Core/Data/Chunks/FrameChunks/FrameLayer.cs](Nebula.Core/Data/Chunks/FrameChunks/FrameLayer.cs)
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs](Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs)
- [Nebula.Core/Data/PackageReaders/CCNPackageData.cs](Nebula.Core/Data/PackageReaders/CCNPackageData.cs)
- [Nebula.Core/Memory/BitDict.cs](Nebula.Core/Memory/BitDict.cs)
- [Nebula.Core/Memory/ByteReader.cs](Nebula.Core/Memory/ByteReader.cs)
- [Nebula.Core/NebulaCore.cs](Nebula.Core/NebulaCore.cs)
- [Nebula.Core/Utilities/Enums.cs](Nebula.Core/Utilities/Enums.cs)
- [Nebula.Core/Utilities/ImageTranslatorCPU.cs](Nebula.Core/Utilities/ImageTranslatorCPU.cs)
- [Nebula.Core/Utilities/ImageTranslatorGPU.cs](Nebula.Core/Utilities/ImageTranslatorGPU.cs)
- [Nebula.Core/Utilities/Parameters.cs](Nebula.Core/Utilities/Parameters.cs)
- [README.md](README.md)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used within the NebulaFD project. It bridges the gap between Clickteam Fusion 2.5 technical jargon and the internal C# abstractions used to decompile and translate these formats.

## Domain Terms & Jargon

### Clickteam Fusion Specifics
*   **CCN**: The compiled distribution format for Clickteam Fusion applications. It is a chunk-based binary format used by the runtime [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:8-9]().
*   **MFA**: The source project format for Clickteam Fusion. Unlike CCN, it uses a sequential "bank" system for assets [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs:121-122]().
*   **Chunk**: The fundamental unit of data in a CCN file. Each chunk has an ID and a data payload [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:54-55]().
*   **Bank**: A collection of specific asset types (Images, Sounds, Fonts) used primarily in MFA files to allow global referencing by handle [Nebula.Core/Data/Chunks/BankChunks/Images/ImageBank.cs:1-10]().
*   **Handle**: A unique numerical identifier (often `uint` or `ushort`) used to reference an asset within a bank [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs:8-9]().
*   **Qualifier**: A grouping mechanism for objects, allowing events to target multiple object types simultaneously [Nebula.Core/Data/Chunks/FrameChunks/Events/Action.cs:65-78]().

### NebulaFD Abstractions
*   **BitDict**: A utility class used to manage bitwise flags as a dictionary-like interface, mapping bit positions to human-readable names [Nebula.Core/Memory/BitDict.cs:1-10]().
*   **ByteReader / ByteWriter**: Extended binary I/O classes that handle Fusion-specific logic like Yunicode strings and platform-dependent double precision [Nebula.Core/Memory/ByteReader.cs:7-12]().
*   **Yunicode**: A portmanteau of "Yunivers" and "Unicode." It refers to Nebula's internal handling of Fusion's 16-bit character encoding, which varies based on the `_yunicode` flag in the global state [Nebula.Core/NebulaCore.cs:54-55]().

---

## Core Data Mapping
The following diagram illustrates how natural language domain concepts map to specific classes and data structures within the `Nebula.Core` namespace.

### Concept to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Compiled Game"]
        B["Source Project"]
        C["Game Asset"]
        D["Logic Unit"]
    end

    subgraph "Code Entity Space"
        A --- E["CCNPackageData"]
        B --- F["MFAPackageData"]
        C --- G["Chunk"]
        C --- H["Sound"]
        C --- I["Image"]
        D --- J["Action"]
        D --- K["Condition"]
    end

    E -- "inherits" --> L["PackageData"]
    G -- "base class for" --> H
    G -- "base class for" --> I
    J -- "inherits" --> M["ACEventBase"]
    K -- "inherits" --> M
```
**Sources:** [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:8-9](), [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs:6-7](), [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:10-11](), [Nebula.Core/Data/Chunks/FrameChunks/Events/Action.cs:8-9]().

---

## Binary Format Terminology

| Term | Implementation | Description |
| :--- | :--- | :--- |
| **Graphic Mode** | `Image.GraphicMode` | Defines the pixel format (e.g., Mode 4 is 24-bit + Alpha, Mode 8 is 32-bit 2.5+) [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:13-27](). |
| **RLE / RLET** | `Image.Flags` | Run-Length Encoding types used for image compression. RLET includes transparency [Nebula.Core/Utilities/ImageTranslatorCPU.cs:56-57](). |
| **Action Point** | `Image.ActionPointX/Y` | The coordinates where projectiles or other objects are spawned relative to the image [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:37-38](). |
| **Hotspot** | `Image.HotspotX/Y` | The rotation and placement pivot point of an image [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs:35-36](). |
| **Chunk ID** | `Chunk.ChunkID` | A 16-bit identifier used to route binary data to the correct parser class [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:55-57](). |

---

## Global State Identifiers
The `NebulaCore` static class maintains the environment state which dictates how parsers behave.

| Flag | Code Reference | Effect |
| :--- | :--- | :--- |
| **Fusion** | `NebulaCore.Fusion` | A float (e.g., 1.5, 2.0, 2.5) that changes structure offsets [Nebula.Core/NebulaCore.cs:23](). |
| **Build** | `NebulaCore.Build` | The specific Clickteam build number (e.g., 280, 296) [Nebula.Core/NebulaCore.cs:53](). |
| **Platform** | `NebulaCore.Windows`, `Android`, etc. | Booleans that toggle platform-specific logic like Android Mode 0 images [Nebula.Core/NebulaCore.cs:28-33](). |
| **Seeded** | `NebulaCore.Seeded` | Indicates if the application uses a custom encryption seed [Nebula.Core/NebulaCore.cs:25](). |

### Global State Flow
```mermaid
flowchart LR
    "CCNPackageData.Read" -- "Sets" --> "NebulaCore.Build"
    "CCNPackageData.Read" -- "Sets" --> "NebulaCore.Fusion"
    "CCNPackageData.Read" -- "Sets" --> "NebulaCore.Yunicode"
    
    subgraph "Conditional Parsing"
        "NebulaCore.Fusion" -- "1.5f" --> "Action.ReadCCN (Short ObjectType)"
        "NebulaCore.Fusion" -- "2.5f" --> "Action.ReadCCN (Int ObjectType)"
        "NebulaCore.Android" -- "True" --> "Sound.ReadCCN (Handle Mapping)"
    end
```
**Sources:** [Nebula.Core/Data/PackageReaders/CCNPackageData.cs:23-47](), [Nebula.Core/Data/Chunks/FrameChunks/Events/Action.cs:19-28](), [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs:33-35](), [Nebula.Core/NebulaCore.cs:23-33]().

---

## Image Translation Terms
*   **Stride**: The width of a single row of pixels in bytes, including padding [Nebula.Core/Utilities/ImageTranslatorCPU.cs:50]().
*   **Padding**: Extra bytes added to the end of pixel rows to align data to specific boundaries (usually 2 or 4 bytes) [Nebula.Core/Utilities/ImageTranslatorCPU.cs:9-37]().
*   **Alpha Mask**: A separate 8-bit grayscale channel stored after the color data in certain graphic modes [Nebula.Core/Utilities/ImageTranslatorCPU.cs:124-126]().
*   **LZX Decompression**: A compression algorithm used in later Fusion 2.5 builds, handled by `Decompressor.DecompressBlock` [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs:111-112]().

**Sources:**
- [Nebula.Core/Data/Chunks/FrameChunks/Events/Action.cs]()
- [Nebula.Core/Data/Chunks/BankChunks/Sounds/Sound.cs]()
- [Nebula.Core/Data/PackageReaders/CCNPackageData.cs]()
- [Nebula.Core/Utilities/Parameters.cs]()
- [Nebula.Core/Data/Chunks/BankChunks/Images/Image.cs]()
- [Nebula.Core/Memory/ByteReader.cs]()
- [Nebula.Core/Utilities/ImageTranslatorCPU.cs]()
- [Nebula.Core/Data/Chunks/ObjectChunks/ObjectCommon/ObjectCommon.cs]()
- [Nebula.Core/NebulaCore.cs]()
- [Nebula.Core/Data/Chunks/AppChunks/MenuBar.cs]()