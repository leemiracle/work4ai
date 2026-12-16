<!-- source: DeepWiki mcp.deepwiki.com · repo UnderminersTeam/UndertaleModTool · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SCRIPTS.md](SCRIPTS.md)
- [SECURITY.md](SECURITY.md)
- [UndertaleModLib/UndertaleModLib.csproj](UndertaleModLib/UndertaleModLib.csproj)
- [UndertaleModTool.sln](UndertaleModTool.sln)
- [UndertaleModTool/Program.cs](UndertaleModTool/Program.cs)
- [UndertaleModTool/Properties/AssemblyInfo.cs](UndertaleModTool/Properties/AssemblyInfo.cs)
- [UndertaleModTool/UndertaleModTool.csproj](UndertaleModTool/UndertaleModTool.csproj)
- [UndertaleModToolUpdater/Program.cs](UndertaleModToolUpdater/Program.cs)
- [UndertaleModToolUpdater/UndertaleModToolUpdater.csproj](UndertaleModToolUpdater/UndertaleModToolUpdater.csproj)
- [images/flowey.gif](images/flowey.gif)
- [images/logo.png](images/logo.png)
- [images/ribbit-dr.png](images/ribbit-dr.png)

</details>



UndertaleModTool is a comprehensive toolkit for modifying GameMaker Studio games, with specialized support for Undertale and Deltarune. The system provides both graphical and command-line interfaces for reading, editing, and writing GameMaker data files, along with advanced features like GML decompilation/compilation, asset management, and automation scripting.

This document covers the high-level architecture and core components of the UndertaleModTool ecosystem. For detailed information about specific subsystems, see [Core Architecture](#2), [User Interfaces](#3), and [Development and Extension](#4).

## System Architecture

UndertaleModTool consists of multiple interconnected applications and libraries that work together to provide comprehensive GameMaker modding capabilities. The project is built on `.NET 10` and utilizes a modular architecture to separate data serialization from user presentation.

### High-Level Component Structure

```mermaid
graph TB
    subgraph "User Applications"
        MainApp["UndertaleModTool<br/>WPF GUI Application"]
        CLI["UndertaleModCli<br/>Command Line Tool"]
        Updater["UndertaleModToolUpdater<br/>Auto-Update System"]
    end
    
    subgraph "Core Library Stack"
        ModLib["UndertaleModLib<br/>Core Data Processing"]
        Underanalyzer["Underanalyzer<br/>GML Analysis Engine"]
    end
    
    subgraph "External Data"
        GameFiles["GameMaker Data Files<br/>(data.win, game.unx, etc.)"]
        Scripts["C# Scripts<br/>(.csx files)"]
    end
    
    subgraph "Build & Distribution"
        Actions["GitHub Actions<br/>CI/CD Pipeline"]
        Releases["GitHub Releases<br/>Distribution System"]
    end
    
    MainApp --> ModLib
    CLI --> ModLib
    ModLib --> Underanalyzer
    
    MainApp --> GameFiles
    CLI --> GameFiles
    MainApp --> Scripts
    CLI --> Scripts
    
    Updater --> MainApp
    Actions --> Releases
    Releases --> Updater
    
    Actions --> MainApp
    Actions --> CLI
```

Sources: [UndertaleModTool.sln:6-19](), [README.md:1-45](), [UndertaleModTool/UndertaleModTool.csproj:1-41](), [UndertaleModLib/UndertaleModLib.csproj:85-86]()

### Core Data Processing Pipeline

The toolchain operates by parsing GameMaker's IFF-like `FORM` chunk structure into a C# object model, allowing for safe modification before re-serialization.

```mermaid
graph LR
    subgraph "Input Layer"
        DataFile["GameMaker Data File<br/>(data.win)"]
        UserScript["IScriptInterface<br/>Roslyn .csx Script"]
    end
    
    subgraph "UndertaleModLib Processing"
        Reader["UndertaleReader<br/>Binary Deserialization"]
        Writer["UndertaleWriter<br/>Binary Serialization"] 
        DataModel["UndertaleData<br/>Central Data Container"]
    end
    
    subgraph "Asset Models"
        Sprites["UndertaleSprite"]
        Sounds["UndertaleSound"]
        Rooms["UndertaleRoom"]
        Code["UndertaleCode"]
        Objects["UndertaleGameObject"]
    end
    
    subgraph "Logic Analysis"
        Underanalyzer["Underanalyzer<br/>GML Decompiler"]
    end
    
    DataFile --> Reader
    Reader --> DataModel
    
    DataModel --> Sprites
    DataModel --> Sounds 
    DataModel --> Rooms
    DataModel --> Code
    DataModel --> Objects
    
    Code --> Underanalyzer
    
    UserScript --> DataModel
    
    DataModel --> Writer
    Writer --> DataFile
```

Sources: [UndertaleModLib/UndertaleModLib.csproj:31-36](), [README.md:47-55](), [SCRIPTS.md:1-55]()

## Core Components

The system is organized into several key executable projects and supporting libraries within the `UndertaleModTool.sln` solution:

| Component | Type | Purpose | Key Entry Points |
|-----------|------|---------|------------------|
| **UndertaleModTool** | WPF Application | Primary GUI for editing GameMaker data. Windows-only for compilation. | `UndertaleModTool.Program` [UndertaleModTool/Program.cs:18-27]() |
| **UndertaleModCli** | Console Application | Command-line batch processing and cross-platform automation. | [README.md:24-25]() |
| **UndertaleModLib** | Library | Core data models and I/O logic for GameMaker chunks. | [UndertaleModLib/UndertaleModLib.csproj:5-11]() |
| **Underanalyzer** | Submodule | Advanced GML decompilation and static analysis engine. | [UndertaleModTool/UndertaleModTool.csproj:39-39]() |
| **UndertaleModToolUpdater** | Console Application | Standalone utility to replace application files during updates. | `UndertaleModToolUpdater.Program` [UndertaleModToolUpdater/Program.cs:9-11]() |

For details, see [Project Structure and Solution Layout](#1.2).

## Key Capabilities

UndertaleModTool provides comprehensive GameMaker modding functionality across several domains:

### File Format Support
- **GameMaker Data Files**: Supports `.win`, `.unx`, `.ios`, `.droid`, and `game.ios` formats [README.md:19-19]().
- **Chunk-based Architecture**: Handles pointers automatically to ensure file integrity after adding or removing assets [README.md:48-49]().
- **Byte-perfect Reconstruction**: Can recreate byte-for-byte exact copies from decoded data [README.md:47-47]().

### Asset Management
- **Graphics**: Export and import for Sprites, Backgrounds, and Tilesets [SCRIPTS.md:21-24](). Supports texture repacking [SCRIPTS.md:50-51]().
- **Audio**: Export and import for sounds in WAV and OGG formats [SCRIPTS.md:20-20]().
- **Rooms**: Built-in room/level editor for modifying object placement and layouts [README.md:50-50]().
- **Code**: High-level GML decompilation and compilation. Supports GML VM bytecode but not YYC [README.md:51-52]().

### Automation & Scripting
- **C# Scripting**: Uses Roslyn-based `.csx` scripts to automate complex tasks like mass string replacement or asset shuffling [README.md:53-54]().
- **Bundled Scripts**: Includes a variety of utility, technical, and game-specific scripts (e.g., `ExportAllCode.csx`, `ImportGML.csx`, `DisableDogcheck.csx`) [SCRIPTS.md:1-85]().

## Getting Started

To begin using or contributing to the project:
1. **Download**: Obtain the latest stable or nightly release [README.md:33-36]().
2. **Setup**: Windows users can run the WPF GUI; Linux/macOS users should utilize the CLI or Wine [README.md:13-26]().
3. **Build**: Requires `.NET 10 SDK`. Submodules must be cloned recursively to include `Underanalyzer` [README.md:78-80]().

For details, see [Getting Started](#1.1).

Sources: [README.md:1-105](), [SCRIPTS.md:1-85](), [UndertaleModTool/UndertaleModTool.csproj:1-117]()

---

