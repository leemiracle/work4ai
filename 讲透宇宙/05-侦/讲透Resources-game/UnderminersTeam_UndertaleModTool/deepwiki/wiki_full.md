# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr_artifacts.yml](.github/workflows/pr_artifacts.yml)
- [.github/workflows/publish_cli.yml](.github/workflows/publish_cli.yml)
- [.github/workflows/publish_gui.yml](.github/workflows/publish_gui.yml)
- [.github/workflows/publish_gui_nightly.yml](.github/workflows/publish_gui_nightly.yml)
- [.github/workflows/publish_gui_release.yml](.github/workflows/publish_gui_release.yml)
- [.github/workflows/publish_pr.yml](.github/workflows/publish_pr.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SCRIPTS.md](SCRIPTS.md)
- [UndertaleModLib/GameSpecificData/README.txt](UndertaleModLib/GameSpecificData/README.txt)
- [UndertaleModLib/UndertaleModLib.csproj](UndertaleModLib/UndertaleModLib.csproj)
- [UndertaleModLib/Util/GitVersion.cs](UndertaleModLib/Util/GitVersion.cs)
- [UndertaleModTool.sln](UndertaleModTool.sln)
- [UndertaleModTool/Properties/AssemblyInfo.cs](UndertaleModTool/Properties/AssemblyInfo.cs)
- [UndertaleModTool/UndertaleModTool.csproj](UndertaleModTool/UndertaleModTool.csproj)
- [UndertaleModToolUpdater/Program.cs](UndertaleModToolUpdater/Program.cs)
- [UndertaleModToolUpdater/UndertaleModToolUpdater.csproj](UndertaleModToolUpdater/UndertaleModToolUpdater.csproj)

</details>



UndertaleModTool is a comprehensive toolkit designed for modding, decompiling, and unpacking GameMaker Studio games, with specialized support for *Undertale* and *Deltarune* [README.md:1-9](). The project consists of a core library (`UndertaleModLib`), a WPF-based graphical interface (`UndertaleModTool`), and a cross-platform command-line interface (`UndertaleModCli`) [README.md:82-86]().

## System Requirements and Dependencies

To build or run the tool from source, the following environment is required:
*   **.NET SDK:** Version 10.0 or later [README.md:78-78](), [UndertaleModTool/UndertaleModTool.csproj:3-3]().
*   **Operating System:** 
    *   **Windows:** Required for the GUI (`UndertaleModTool`) due to its reliance on WPF [README.md:85-85](), [UndertaleModTool/UndertaleModTool.csproj:8-8]().
    *   **macOS/Linux:** Supported via the CLI (`UndertaleModCli`) or through compatibility layers like Wine [README.md:21-27]().
*   **Git Submodules:** The project depends on the `Underanalyzer` tool, which must be cloned recursively [README.md:80-80](), [UndertaleModTool/UndertaleModTool.csproj:39-39]().

### Key NuGet Packages
The solution leverages several specialized libraries for asset processing:
*   **Magick.NET-Q8-AnyCPU:** Used for image manipulation and texture processing [UndertaleModLib/UndertaleModLib.csproj:31-31]().
*   **AvalonEdit:** Provides the text editor component with syntax highlighting for GML [UndertaleModTool/UndertaleModTool.csproj:62-64]().
*   **Microsoft.CodeAnalysis.CSharp.Scripting:** Powers the Roslyn-based C# scripting engine [UndertaleModLib/UndertaleModLib.csproj:32-32]().
*   **NAudio & NAudio.Vorbis:** Handles audio playback and OGG format support [UndertaleModTool/UndertaleModTool.csproj:81-86]().

**Sources:** [README.md:21-27](), [README.md:78-86](), [UndertaleModTool/UndertaleModTool.csproj:3-93](), [UndertaleModLib/UndertaleModLib.csproj:31-36]()

## Solution Structure

The repository is organized into distinct projects that separate the core logic from the user interfaces.

### Component Relationship Diagram
This diagram illustrates how the different projects and submodules interact within the `UndertaleModTool.sln`.

```mermaid
graph TD
    subgraph "Solution: UndertaleModTool.sln"
        UMT["Project: UndertaleModTool (WPF GUI)"]
        UMC["Project: UndertaleModCli (CLI)"]
        UML["Project: UndertaleModLib (Core Library)"]
        UA["Submodule: Underanalyzer"]
        UMTU["Project: UndertaleModToolUpdater"]
    end

    UMT --> UML
    UMT --> UA
    UMC --> UML
    UML --> UA
    UMT -.-> UMTU
```
**Sources:** [UndertaleModTool/UndertaleModTool.csproj:39-40](), [UndertaleModLib/UndertaleModLib.csproj:85-86](), [.github/workflows/publish_gui_nightly.yml:37-38]()

## Building from Source

### Using the Command Line
From the root directory of the repository, use the .NET CLI to build the projects:

```bash
# Restore all dependencies including submodules
dotnet restore

# Build the GUI (Windows only)
dotnet build UndertaleModTool

# Build the CLI (Cross-platform)
dotnet build UndertaleModCli
```
[README.md:92-96](), [.github/workflows/publish_gui_nightly.yml:34-38]()

### Build Configurations and Artifacts
The project supports different publishing modes, managed via GitHub Actions:
*   **Single File:** All dependencies are embedded into a single executable [README.md:42-42](). Enabled via `-p:PublishSingleFile=true` [ .github/workflows/publish_gui_nightly.yml:41-41]().
*   **Framework Dependent vs Self-Contained:** Controlled by the `--self-contained` flag [README.md:95-95]().
*   **Runtime Identifiers (RID):** Supports `win-x64`, `win-x86`, `linux-x64`, and `osx-x64` [UndertaleModLib/UndertaleModLib.csproj:14-14](), [.github/workflows/publish_cli.yml:17-23]().

**Sources:** [README.md:92-96](), [.github/workflows/publish_gui_nightly.yml:15-56](), [.github/workflows/publish_cli.yml:11-23]()

## Supported File Formats

UndertaleModTool interacts primarily with GameMaker Studio "data" files. These files contain the compiled bytecode, textures, and metadata for the game.

| Extension | Platform | Description |
| :--- | :--- | :--- |
| `data.win` | Windows | Standard GameMaker data file. |
| `game.ios` | iOS | Data file for mobile deployments. |
| `game.unx` | Linux | Data file for Linux deployments. |
| `audiogroup*.dat` | All | External audio containers. |

**Sources:** [README.md:19-19](), [README.md:47-48]()

## Core Workflow

The typical workflow for modifying a game involves loading the data file, applying changes (either manually or via scripts), and saving the modified file.

### Data Flow Diagram
This diagram maps the high-level user actions to the internal systems responsible for processing the data.

```mermaid
sequenceDiagram
    participant User
    participant GUI as "UndertaleModTool.MainWindow"
    participant Lib as "UndertaleModLib.UndertaleIO"
    participant Data as "UndertaleModLib.UndertaleData"
    participant Script as "IScriptInterface / Roslyn"

    User->>GUI: File -> Open (data.win)
    GUI->>Lib: Read(FileStream)
    Lib->>Data: Initialize & Populate Chunks
    Data-->>GUI: Return UndertaleData Object
    User->>Script: Run Script (e.g., ExportAllCode.csx)
    Script->>Data: Access UndertaleCode entries
    User->>GUI: Edit Asset (e.g., Sprite)
    GUI->>Data: Update UndertaleSprite properties
    User->>GUI: File -> Save
    GUI->>Lib: Write(FileStream, UndertaleData)
```
**Sources:** [README.md:19-19](), [README.md:53-53](), [SCRIPTS.md:13-13](), [UndertaleModTool/UndertaleModTool.csproj:78-80]()

## Scripting and Automation

The tool includes a C# scripting engine (Roslyn) that allows for automated modifications. Scripts are stored in the `Scripts/` directory and implement the `IScriptInterface` [SCRIPTS.md:1-5](), [UndertaleModTool/UndertaleModTool.csproj:111-115]().

Common script categories include:
*   **Resource Exporters:** Dumping code, sprites, and sounds (e.g., `ExportAllCode.csx`) [SCRIPTS.md:6-30]().
*   **Resource Importers:** Batch importing assets (e.g., `ImportGML.csx`) [SCRIPTS.md:32-53]().
*   **UTDR Scripts:** Game-specific fixes and debug toggles (e.g., `Debug.csx`) [SCRIPTS.md:66-83]().

**Sources:** [SCRIPTS.md:1-83](), [UndertaleModTool/UndertaleModTool.csproj:78-80]()

---

# Page: Project Structure and Solution Layout

# Project Structure and Solution Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SCRIPTS.md](SCRIPTS.md)
- [UndertaleModCli/UndertaleModCli.csproj](UndertaleModCli/UndertaleModCli.csproj)
- [UndertaleModLib/Compiler/CodeBuilder.cs](UndertaleModLib/Compiler/CodeBuilder.cs)
- [UndertaleModLib/Compiler/CompileGroup.cs](UndertaleModLib/Compiler/CompileGroup.cs)
- [UndertaleModLib/Decompiler/GlobalDecompileContext.cs](UndertaleModLib/Decompiler/GlobalDecompileContext.cs)
- [UndertaleModLib/UndertaleDataExtensionMethods.cs](UndertaleModLib/UndertaleDataExtensionMethods.cs)
- [UndertaleModLib/UndertaleModLib.csproj](UndertaleModLib/UndertaleModLib.csproj)
- [UndertaleModLib/Util/QoiConverter.cs](UndertaleModLib/Util/QoiConverter.cs)
- [UndertaleModLibTests/UndertaleModLibTests.csproj](UndertaleModLibTests/UndertaleModLibTests.csproj)
- [UndertaleModTests/UndertaleModTests.csproj](UndertaleModTests/UndertaleModTests.csproj)
- [UndertaleModTool.sln](UndertaleModTool.sln)
- [UndertaleModTool/Properties/AssemblyInfo.cs](UndertaleModTool/Properties/AssemblyInfo.cs)
- [UndertaleModTool/Scripts/Technical Scripts/CheckDecompiler.csx](UndertaleModTool/Scripts/Technical Scripts/CheckDecompiler.csx)
- [UndertaleModTool/UndertaleModTool.csproj](UndertaleModTool/UndertaleModTool.csproj)
- [UndertaleModToolUpdater/Program.cs](UndertaleModToolUpdater/Program.cs)
- [UndertaleModToolUpdater/UndertaleModToolUpdater.csproj](UndertaleModToolUpdater/UndertaleModToolUpdater.csproj)

</details>



The UndertaleModTool repository is organized into a modular architecture that separates the core GameMaker data processing logic from the user interfaces and automation tools. The solution is built on .NET 10 and utilizes a project-reference hierarchy where the core library provides the foundation for all other components.

## Solution Architecture Overview

The project is divided into four primary functional areas: the core library (`UndertaleModLib`), the graphical user interface (`UndertaleModTool`), the command-line interface (`UndertaleModCli`), and the decompiler backend (`Underanalyzer`).

### Project Dependency Graph

The following diagram illustrates how the projects reference each other and the external `Underanalyzer` submodule.

**Solution Dependency Diagram**
```mermaid
graph TD
    subgraph "Solution: UndertaleModTool.sln"
        UTMT["UndertaleModTool (WPF GUI)"]
        UTCLI["UndertaleModCli (CLI)"]
        UTLIB["UndertaleModLib (Core Library)"]
        UTTEST["UndertaleModTests (Unit Tests)"]
        UTUPDATER["UndertaleModToolUpdater"]
    end

    subgraph "Submodule"
        UA["Underanalyzer (GML Logic)"]
    end

    UTMT --> UTLIB
    UTMT --> UA
    UTCLI --> UTLIB
    UTCLI --> UA
    UTLIB --> UA
    UTTEST --> UTLIB
    UTTEST --> UA
    UTUPDATER -.-> UTMT
```
Sources: [UndertaleModTool/UndertaleModTool.csproj:39-40](), [UndertaleModCli/UndertaleModCli.csproj:25-26](), [UndertaleModLib/UndertaleModLib.csproj:85-85](), [UndertaleModTool.sln:1-100]()

---

## Core Projects

### UndertaleModLib
`UndertaleModLib` is the central library responsible for the serialization and deserialization of GameMaker `IFF` (Interchange File Format) structures. It defines the `UndertaleData` model, which acts as the root object for all game assets.

- **Responsibility**: Reading/writing `data.win`, `game.ios`, and other platform-specific GameMaker files [README.md:19-19](), [README.md:47-48]().
- **Key Classes**: 
    - `UndertaleData`: The primary container for game resources.
    - `GlobalDecompileContext`: Implements `Underanalyzer.IGameContext` to bridge the library's data models with the decompiler logic [UndertaleModLib/Decompiler/GlobalDecompileContext.cs:20-25]().
    - `CompileGroup`: Manages batches of GML compilation operations [UndertaleModLib/Compiler/CompileGroup.cs:16-21]().
    - `QoiConverter`: Handles GameMaker's custom implementation of the QOI image format [UndertaleModLib/Util/QoiConverter.cs:10-11]().

Sources: [UndertaleModLib/UndertaleModLib.csproj:5-10](), [UndertaleModLib/Decompiler/GlobalDecompileContext.cs:80-92]()

### UndertaleModTool (WPF GUI)
The primary graphical interface for Windows users. It provides a visual tree of game assets and specialized editors for sprites, rooms, and code.

- **Target**: `net10.0-windows` [UndertaleModTool/UndertaleModTool.csproj:3-3]().
- **Features**: Uses `AvalonEdit` for GML syntax highlighting and `Fody` for property notification injection [UndertaleModTool/UndertaleModTool.csproj:62-65](), [UndertaleModTool/UndertaleModTool.csproj:91-91]().
- **Startup**: Initialized via `UndertaleModTool.Program` [UndertaleModTool/UndertaleModTool.csproj:16-16]().

Sources: [UndertaleModTool/UndertaleModTool.csproj:1-23](), [README.md:40-40]()

### UndertaleModCli
A cross-platform command-line interface designed for automation and use on non-Windows environments where WPF is unavailable.

- **Responsibility**: Running C# scripts (`.csx`) against game data without a GUI [README.md:41-41]().
- **Implementation**: Utilizes `System.CommandLine` for verb-based interaction [UndertaleModCli/UndertaleModCli.csproj:21-21]().

Sources: [UndertaleModCli/UndertaleModCli.csproj:1-15](), [README.md:24-25]()

### Underanalyzer (Submodule)
A specialized library for GML (GameMaker Language) decompilation and compilation. It is maintained as a separate repository and integrated as a Git submodule [README.md:80-80]().

- **Integration**: `UndertaleModLib` provides implementations for `ICodeBuilder` and `IBuiltins` to allow `Underanalyzer` to generate `UndertaleInstruction` objects [UndertaleModLib/Compiler/CodeBuilder.cs:15-18]().

Sources: [UndertaleModLib/Decompiler/GlobalDecompileContext.cs:4-9](), [UndertaleModLib/Compiler/CodeBuilder.cs:1-10]()

---

## Data Flow and Project Interaction

The following diagram maps how a user request (like compiling GML) flows through the solution entities.

**Compilation Data Flow Diagram**
```mermaid
sequenceDiagram
    participant UI as "UndertaleModTool (GUI)"
    participant CG as "CompileGroup (Lib)"
    participant UA as "Underanalyzer (Submodule)"
    participant CB as "CodeBuilder (Lib)"
    participant Data as "UndertaleData (Models)"

    UI->>CG: QueueCodeReplace(codeEntry, gmlSource)
    CG->>UA: Start Compilation
    UA->>CB: CreateInstruction(opcode, value)
    CB->>Data: Instantiate UndertaleInstruction
    Data-->>CB: Instruction Object
    CB-->>UA: IGMInstruction
    UA-->>CG: Compiled Bytecode
    CG->>Data: Update UndertaleCode.Instructions
```
Sources: [UndertaleModLib/Compiler/CompileGroup.cs:122-129](), [UndertaleModLib/Compiler/CodeBuilder.cs:64-70](), [UndertaleModLib/Decompiler/GlobalDecompileContext.cs:57-62]()

## Project File Layout

| Project | Output Type | Key Assets / Resources |
| :--- | :--- | :--- |
| `UndertaleModLib` | Library (`.dll`) | `GameSpecificData/` (JSON definitions for UT/DR) [UndertaleModLib/UndertaleModLib.csproj:70-81]() |
| `UndertaleModTool` | WinExe (`.exe`) | `Resources/` (Icons, XSHD highlighting definitions) [UndertaleModTool/UndertaleModTool.csproj:31-36]() |
| `UndertaleModCli` | Exe (`.exe`) | `runtimeconfig.json` [UndertaleModCli/UndertaleModCli.csproj:30-33]() |
| `UndertaleModToolUpdater` | Exe (`.exe`) | Update logic for the main GUI [UndertaleModToolUpdater/UndertaleModToolUpdater.csproj:1-10]() |

### Scripting System
The solution includes a robust scripting system using Roslyn (`Microsoft.CodeAnalysis.CSharp.Scripting`). Scripts are located in the `Scripts/` folder and are distributed with the GUI and CLI [UndertaleModTool/UndertaleModTool.csproj:111-116]().

- **Resource Exporters**: Scripts like `ExportAllCode.csx` or `ExportAllTextures.csx` [SCRIPTS.md:12-14]().
- **Resource Importers**: Scripts like `ImportGML.csx` or `NewTextureRepacker.csx` [SCRIPTS.md:41-50]().

Sources: [UndertaleModTool/UndertaleModTool.csproj:78-80](), [SCRIPTS.md:1-5]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UndertaleModLib/Models/UndertaleSequence.cs](UndertaleModLib/Models/UndertaleSequence.cs)
- [UndertaleModLib/Models/UndertaleTags.cs](UndertaleModLib/Models/UndertaleTags.cs)
- [UndertaleModLib/UndertaleBaseTypes.cs](UndertaleModLib/UndertaleBaseTypes.cs)
- [UndertaleModLib/UndertaleChunkTypes.cs](UndertaleModLib/UndertaleChunkTypes.cs)
- [UndertaleModLib/UndertaleChunks.cs](UndertaleModLib/UndertaleChunks.cs)
- [UndertaleModLib/UndertaleData.cs](UndertaleModLib/UndertaleData.cs)
- [UndertaleModLib/UndertaleIO.cs](UndertaleModLib/UndertaleIO.cs)
- [UndertaleModLib/UndertaleLists.cs](UndertaleModLib/UndertaleLists.cs)

</details>



This document provides a high-level overview of the fundamental systems that form the backbone of UndertaleModTool. It describes how GameMaker Studio data files are represented, parsed, and manipulated within the codebase. These core systems provide the foundation for all higher-level functionality, such as the GUI and CLI.

## Central Data Container

The `UndertaleData` class serves as the primary container for all GameMaker Studio data file content. It provides unified access to all game assets and maintains the hierarchical structure of the original file format.

```mermaid
graph TB
    subgraph "Root Container"
        UndertaleData["UndertaleData"]
        FORM["UndertaleChunkFORM"]
    end
    
    subgraph "Asset Collections (IList)"
        Sprites["Sprites"]
        Sounds["Sounds"]
        Code["Code"]
        Rooms["Rooms"]
        Objects["GameObjects"]
        Variables["Variables"]
        Functions["Functions"]
        Strings["Strings"]
    end
    
    subgraph "Metadata & Configuration"
        GeneralInfo["GeneralInfo"]
        Options["Options"]
        Language["Language"]
    end
    
    UndertaleData -- "contains" --> FORM
    UndertaleData -- "accesses via FORM" --> Sprites
    UndertaleData -- "accesses via FORM" --> Sounds
    UndertaleData -- "accesses via FORM" --> Code
    UndertaleData -- "accesses via FORM" --> Rooms
    UndertaleData -- "accesses via FORM" --> Objects
    UndertaleData -- "accesses via FORM" --> Variables
    UndertaleData -- "accesses via FORM" --> Functions
    UndertaleData -- "accesses via FORM" --> Strings
    UndertaleData -- "accesses via FORM" --> GeneralInfo
    UndertaleData -- "accesses via FORM" --> Options
    UndertaleData -- "accesses via FORM" --> Language
```

The `UndertaleData` class provides both string-based and type-based indexing via its `this[string resourceTypeName]` [UndertaleModLib/UndertaleData.cs:29-55]() and `this[Type resourceType]` [UndertaleModLib/UndertaleData.cs:63-93]() properties. This allows the system to dynamically access resource lists like `IList<UndertaleSprite>` or `IList<UndertaleGameObject>` by their class type or name.

**Sources:** [UndertaleModLib/UndertaleData.cs:22-179]()

## Chunk-based File Format System

GameMaker Studio data files use a hierarchical "IFF-like" chunk-based format. The `UndertaleChunkFORM` [UndertaleModLib/UndertaleChunks.cs:10-104]() is the root container that holds all other chunks. Each chunk represents a specific data type (e.g., `SPRT` for sprites, `CODE` for bytecode).

```mermaid
graph TD
    subgraph "IFF Structure"
        FORM["UndertaleChunkFORM (Root)"]
        GEN8["UndertaleChunkGEN8 (General Info)"]
        STRG["UndertaleChunkSTRG (Strings)"]
        CODE["UndertaleChunkCODE (Bytecode)"]
        SPRT["UndertaleChunkSPRT (Sprites)"]
        SEQN["UndertaleChunkSEQN (Sequences)"]
        TAGS["UndertaleChunkTAGS (Tags)"]
    end

    FORM --> GEN8
    FORM --> STRG
    FORM --> CODE
    FORM --> SPRT
    FORM --> SEQN
    FORM --> TAGS

    subgraph "Serialization Logic"
        Serialize["UndertaleChunk.Serialize()"]
        Unserialize["UndertaleChunk.Unserialize()"]
        Constructors["UndertaleChunkFORM.ChunkConstructors"]
    end

    Constructors -- "instantiates" --> FORM
```

Chunks are instantiated using a central registry of constructors in `ChunkConstructors` [UndertaleModLib/UndertaleChunks.cs:27-64](). The system handles complex padding requirements between chunks, which vary based on GameMaker versions [UndertaleModLib/UndertaleChunkTypes.cs:38-47]().

For details, see [Data Models and File Format Processing](#2.1).

**Sources:** [UndertaleModLib/UndertaleChunks.cs:10-131](), [UndertaleModLib/UndertaleChunkTypes.cs:10-131]()

## Binary I/O and Serialization System

The I/O system uses `UndertaleReader` and `UndertaleWriter` to handle binary data. A key architectural feature is the `UndertaleResourceById<T, ChunkT>` [UndertaleModLib/UndertaleIO.cs:26-172]() system, which manages cross-asset references using IDs (pointers) that are patched during the `PostUnserialize` [UndertaleModLib/UndertaleIO.cs:111-142]() phase.

```mermaid
graph LR
    subgraph "I/O Entities"
        Reader["UndertaleReader"]
        Writer["UndertaleWriter"]
        Ref["UndertaleResourceRef"]
        ById["UndertaleResourceById"]
    end

    subgraph "Lifecycle"
        Unserialize["Unserialize()"]
        PostUnserialize["PostUnserialize()"]
        Serialize["Serialize()"]
    end

    Reader -- "triggers" --> Unserialize
    Unserialize -- "requests update" --> Ref
    Ref -- "resolves pointer" --> PostUnserialize
    ById -- "implements" --> Ref
```

The system supports specialized list types like `UndertaleSimpleList<T>` [UndertaleModLib/UndertaleLists.cs:81-148]() and `UndertaleObservableList<T>` [UndertaleModLib/UndertaleLists.cs:14-76]() to facilitate UI binding while maintaining serialization efficiency.

**Sources:** [UndertaleModLib/UndertaleIO.cs:19-172](), [UndertaleModLib/UndertaleLists.cs:1-148]()

## GML Processing Pipeline

The code processing system handles GameMaker Language (GML) bytecode, assembly, and high-level decompiled source. It centers around `UndertaleCode` models and `UndertaleInstruction` objects.

*   **Decompilation:** Converts bytecode in `UndertaleChunkCODE` into high-level GML.
*   **Compilation:** Converts GML or assembly back into `UndertaleInstruction` chains.
*   **Reference Chains:** Variables and functions are linked via reference chains that the `UndertaleWriter` uses to build the `VARI` and `FUNC` chunks.

For details, see [GML Decompilation and Compilation System](#2.2).

**Sources:** [UndertaleModLib/UndertaleChunks.cs:51-53](), [UndertaleModLib/UndertaleData.cs:146-148]()

## Asset Management Systems

Specialized systems manage complex assets like textures and sequences. For example, `UndertaleSequence` [UndertaleModLib/Models/UndertaleSequence.cs:11-135]() manages tracks, keyframes, and broadcast messages. The system also handles modern GameMaker features like `UndertaleTags` [UndertaleModLib/Models/UndertaleTags.cs:11-82](), which allows associating strings with any `UndertaleNamedResource`.

For details, see [Asset Management Systems](#2.3).

**Sources:** [UndertaleModLib/Models/UndertaleSequence.cs:11-168](), [UndertaleModLib/Models/UndertaleTags.cs:11-73]()

## Project System

The project system, centered around `ProjectContext`, allows users to work with game assets in a serialized, file-system-friendly format rather than a single binary blob. Assets that implement `IProjectAsset` [UndertaleModLib/Models/UndertaleSequence.cs:216-221]() can generate `ISerializableProjectAsset` instances for export and import.

For details, see [Project System](#2.4).

**Sources:** [UndertaleModLib/Models/UndertaleSequence.cs:208-230]()

---

# Page: Data Models and File Format Processing

# Data Models and File Format Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UndertaleModLib/Models/UndertaleFeatureFlags.cs](UndertaleModLib/Models/UndertaleFeatureFlags.cs)
- [UndertaleModLib/Models/UndertaleSequence.cs](UndertaleModLib/Models/UndertaleSequence.cs)
- [UndertaleModLib/Models/UndertaleTags.cs](UndertaleModLib/Models/UndertaleTags.cs)
- [UndertaleModLib/ModelsDebug/UndertaleDebugInfo.cs](UndertaleModLib/ModelsDebug/UndertaleDebugInfo.cs)
- [UndertaleModLib/ModelsDebug/UndertaleInstanceVars.cs](UndertaleModLib/ModelsDebug/UndertaleInstanceVars.cs)
- [UndertaleModLib/ModelsDebug/UndertaleScriptSource.cs](UndertaleModLib/ModelsDebug/UndertaleScriptSource.cs)
- [UndertaleModLib/UndertaleBaseTypes.cs](UndertaleModLib/UndertaleBaseTypes.cs)
- [UndertaleModLib/UndertaleChunkTypes.cs](UndertaleModLib/UndertaleChunkTypes.cs)
- [UndertaleModLib/UndertaleChunks.cs](UndertaleModLib/UndertaleChunks.cs)
- [UndertaleModLib/UndertaleData.cs](UndertaleModLib/UndertaleData.cs)
- [UndertaleModLib/UndertaleDebugChunks.cs](UndertaleModLib/UndertaleDebugChunks.cs)
- [UndertaleModLib/UndertaleDebugData.cs](UndertaleModLib/UndertaleDebugData.cs)
- [UndertaleModLib/UndertaleIO.cs](UndertaleModLib/UndertaleIO.cs)
- [UndertaleModLib/UndertaleLists.cs](UndertaleModLib/UndertaleLists.cs)
- [UndertaleModLib/UndertaleSerializationException.cs](UndertaleModLib/UndertaleSerializationException.cs)
- [UndertaleModLib/Util/AdaptiveBinaryReader.cs](UndertaleModLib/Util/AdaptiveBinaryReader.cs)
- [UndertaleModLib/Util/BufferBinaryReader.cs](UndertaleModLib/Util/BufferBinaryReader.cs)
- [UndertaleModLib/Util/BufferBinaryWriter.cs](UndertaleModLib/Util/BufferBinaryWriter.cs)
- [UndertaleModLib/Util/DebugUtil.cs](UndertaleModLib/Util/DebugUtil.cs)
- [UndertaleModLib/Util/FileBinaryReader.cs](UndertaleModLib/Util/FileBinaryReader.cs)
- [UndertaleModLib/Util/FileBinaryWriter.cs](UndertaleModLib/Util/FileBinaryWriter.cs)

</details>



This document explains how GameMaker Studio data files are structured, parsed, and represented as C# objects within UndertaleModTool. It covers the chunk-based binary file format, the deserialization pipeline, and the in-memory data model architecture.

For information about GML code compilation and decompilation, see [GML Decompilation and Compilation System](#2.2). For asset-specific processing systems, see [Asset Management Systems](#2.3).

## File Format Structure

GameMaker Studio data files use a hierarchical chunk-based format where each chunk contains specific types of game data. The file structure follows the FORM-chunk pattern, with the root `FORM` chunk containing all other data chunks.

### Chunk-Based Architecture

```mermaid
graph TB
    DataFile["data.win File"] --> FORM["FORM Chunk<br/>(UndertaleChunkFORM)"]
    
    FORM --> GEN8["GEN8<br/>General Information<br/>(UndertaleChunkGEN8)"]
    FORM --> SPRT["SPRT<br/>Sprites<br/>(UndertaleChunkSPRT)"]
    FORM --> SOND["SOND<br/>Sounds<br/>(UndertaleChunkSOND)"]
    FORM --> ROOM["ROOM<br/>Rooms<br/>(UndertaleChunkROOM)"]
    FORM --> CODE["CODE<br/>Code Entries<br/>(UndertaleChunkCODE)"]
    FORM --> STRG["STRG<br/>Strings<br/>(UndertaleChunkSTRG)"]
    FORM --> TXTR["TXTR<br/>Textures<br/>(UndertaleChunkTXTR)"]
    FORM --> Others["Other Chunks<br/>FONT, OBJT, BGND, etc."]
    
    GEN8 --> GeneralInfo["UndertaleGeneralInfo"]
    SPRT --> SpriteList["IList&lt;UndertaleSprite&gt;"]
    SOND --> SoundList["IList&lt;UndertaleSound&gt;"]
    ROOM --> RoomList["IList&lt;UndertaleRoom&gt;"]
    CODE --> CodeList["IList&lt;UndertaleCode&gt;"]
    STRG --> StringList["IList&lt;UndertaleString&gt;"]
    TXTR --> TextureList["IList&lt;UndertaleEmbeddedTexture&gt;"]
```

The `UndertaleChunkFORM` class serves as the root container, maintaining both a string-keyed dictionary (`Chunks`) and a type-keyed dictionary (`ChunksTypeDict`) for chunk access. Each chunk type has a dedicated constructor in the `ChunkConstructors` dictionary.

Sources: [UndertaleModLib/UndertaleChunks.cs:10-23](), [UndertaleModLib/UndertaleChunks.cs:27-64]()

### Chunk Type System

```mermaid
graph TB
    UndertaleChunk["UndertaleChunk<br/>(Abstract Base)"] --> SingleChunk["UndertaleSingleChunk&lt;T&gt;<br/>Contains one object"]
    UndertaleChunk --> ListChunk["UndertaleListChunk&lt;T&gt;<br/>Contains object list"]
    UndertaleChunk --> SimpleListChunk["UndertaleSimpleListChunk&lt;T&gt;<br/>Simple object list"]
    UndertaleChunk --> AlignedListChunk["UndertaleAlignUpdatedListChunk&lt;T&gt;<br/>Aligned object list"]
    
    SingleChunk --> ChunkGEN8["UndertaleChunkGEN8<br/>GeneralInfo"]
    SingleChunk --> ChunkOPTN["UndertaleChunkOPTN<br/>Options"]
    SingleChunk --> ChunkLANG["UndertaleChunkLANG<br/>Language"]
    
    ListChunk --> ChunkSPRT["UndertaleChunkSPRT<br/>Sprites"]
    ListChunk --> ChunkSOND["UndertaleChunkSOND<br/>Sounds"]
    ListChunk --> ChunkROOM["UndertaleChunkROOM<br/>Rooms"]
    ListChunk --> ChunkCODE["UndertaleChunkCODE<br/>Code"]
    
    SimpleListChunk --> ChunkGLOB["UndertaleChunkGLOB<br/>Global Scripts"]
    SimpleListChunk --> ChunkGMEN["UndertaleChunkGMEN<br/>Game End Scripts"]
    
    AlignedListChunk --> ChunkBGND["UndertaleChunkBGND<br/>Backgrounds"]
```

Each chunk type implements the core serialization interface with methods `SerializeChunk()`, `UnserializeChunk()`, and `UnserializeObjectCount()` for reading, writing, and object counting respectively.

Sources: [UndertaleModLib/UndertaleChunkTypes.cs:10-18]()

## Reading Pipeline

The data file reading process involves multiple phases: chunk discovery, object counting, memory pool initialization, deserialization, and reference resolution.

### UndertaleReader Processing Flow

```mermaid
flowchart TD
    FileInput["Binary File Input<br/>(Stream)"] --> ReaderInit["UndertaleReader<br/>Initialization"]
    ReaderInit --> ChunkDiscovery["Chunk Discovery<br/>AllChunkNames populated"]
    
    ChunkDiscovery --> ObjectCounting["Object Counting Phase<br/>FORM.UnserializeObjectCount()"]
    ObjectCounting --> PoolInit["Memory Pool Initialization<br/>objectPool, objectPoolRev"]
    
    PoolInit --> ChunkReading["Chunk Reading Phase<br/>FORM.UnserializeChunk()"]
    ChunkReading --> RefResolution["Reference Resolution<br/>UndertaleResourceRef.PostUnserialize()"]
    
    RefResolution --> BuiltinsInit["Builtins Initialization<br/>BuiltinList creation"]
    BuiltinsInit --> GameSpecific["Game-Specific Resolver<br/>GameSpecificRegistry"]
    GameSpecific --> TextureLink["Texture Group Linking<br/>UndertaleEmbeddedTexture.FindAllTextureInfo()"]
    
    TextureLink --> DataReady["UndertaleData Ready"]
    
    ObjectCounting --> VersionDetection["Version Detection<br/>TestForCommonGMSVersions()"]
    VersionDetection --> ObjectCounting
```

The reader implements an adaptive system using `AdaptiveBinaryReader` to switch between `FileBinaryReader` (for large chunks) and `BufferBinaryReader` (for performance on small chunks).

Sources: [UndertaleModLib/Util/AdaptiveBinaryReader.cs:34-49](), [UndertaleModLib/Util/AdaptiveBinaryReader.cs:114-127]()

### Object Pool and Reference System

The system uses `UndertaleResourceById<T, ChunkT>` to handle references between assets. During unserialization, only the ID is read, and the actual resource link is resolved in a post-processing step.

Sources: [UndertaleModLib/UndertaleIO.cs:26-33](), [UndertaleModLib/UndertaleIO.cs:111-142]()

## Data Model Architecture

The data model provides a strongly-typed object-oriented representation of GameMaker Studio game data, centered around the `UndertaleData` class.

### Central Data Container

The `UndertaleData` class provides both direct property access and indexer-based access by resource type name or type, supporting dynamic resource lookup scenarios.

Sources: [UndertaleModLib/UndertaleData.cs:29-55](), [UndertaleModLib/UndertaleData.cs:63-93]()

### Resource Hierarchy and Relationships

```mermaid
graph TB
    UndertaleResource["UndertaleResource<br/>(Base Interface)"] --> UndertaleNamedResource["UndertaleNamedResource<br/>Named resources"]
    UndertaleResource --> UndertaleObject["UndertaleObject<br/>Serializable objects"]
    
    UndertaleNamedResource --> UndertaleSprite["UndertaleSprite"]
    UndertaleNamedResource --> UndertaleSound["UndertaleSound"]
    UndertaleNamedResource --> UndertaleRoom["UndertaleRoom"]
    UndertaleNamedResource --> UndertaleGameObject["UndertaleGameObject"]
    UndertaleNamedResource --> UndertaleFont["UndertaleFont"]
    UndertaleNamedResource --> UndertaleBackground["UndertaleBackground"]
    
    UndertaleObject --> UndertaleCode["UndertaleCode"]
    UndertaleObject --> UndertaleString["UndertaleString"]
    UndertaleObject --> UndertaleFunction["UndertaleFunction"]
    UndertaleObject --> UndertaleVariable["UndertaleVariable"]
```

Most game assets inherit from `UndertaleNamedResource`, providing a consistent interface for name-based lookup operations.

Sources: [UndertaleModLib/UndertaleBaseTypes.cs:5-17](), [UndertaleModLib/UndertaleBaseTypes.cs:95-105]()

## Serialization Architecture

The serialization system provides bidirectional conversion between binary data and object models through the `UndertaleReader` and `UndertaleWriter` classes.

### Reader/Writer Interface System

Every serializable object implements the `UndertaleObject` interface, providing `Serialize()` and `Unserialize()` methods.

Sources: [UndertaleModLib/UndertaleBaseTypes.cs:5-17]()

### Resource Reference System

Resource references use a deferred resolution pattern where IDs are read immediately but converted to object references only after all objects are loaded.

Sources: [UndertaleModLib/UndertaleIO.cs:103-109](), [UndertaleModLib/UndertaleIO.cs:168-171]()

## Collection Types and Data Organization

The system provides specialized collection types optimized for GameMaker data structures and UI binding requirements.

### List Type Hierarchy

```mermaid
graph TB
    ObservableCollection["ObservableCollection&lt;T&gt;<br/>.NET Base"] --> UndertaleObservableList["UndertaleObservableList&lt;T&gt;<br/>UI-bindable base"]
    
    UndertaleObservableList --> UndertaleSimpleList["UndertaleSimpleList&lt;T&gt;<br/>Count + Objects"]
```

The `UndertaleSimpleList<T>` is a common structure serialized as a 32-bit count followed immediately by all objects in the list.

Sources: [UndertaleModLib/UndertaleLists.cs:14-17](), [UndertaleModLib/UndertaleLists.cs:81-82](), [UndertaleModLib/UndertaleLists.cs:105-124]()

## Version Detection and Compatibility

The system includes sophisticated version detection mechanisms to handle format variations across different GameMaker Studio releases, such as the major changes in GameMaker 2024.13.

Sources: [UndertaleModLib/Models/UndertaleSequence.cs:118-122](), [UndertaleModLib/UndertaleChunkTypes.cs:94-115]()

For a full list of supported asset models and their version-specific fields, see [Asset Models Reference](#2.1.1).

---

# Page: Asset Models Reference

# Asset Models Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UndertaleModLib/Models/UndertaleAnimationCurve.cs](UndertaleModLib/Models/UndertaleAnimationCurve.cs)
- [UndertaleModLib/Models/UndertaleBackground.cs](UndertaleModLib/Models/UndertaleBackground.cs)
- [UndertaleModLib/Models/UndertaleEmbeddedAudio.cs](UndertaleModLib/Models/UndertaleEmbeddedAudio.cs)
- [UndertaleModLib/Models/UndertaleEmbeddedImage.cs](UndertaleModLib/Models/UndertaleEmbeddedImage.cs)
- [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs](UndertaleModLib/Models/UndertaleEmbeddedTexture.cs)
- [UndertaleModLib/Models/UndertaleExtension.cs](UndertaleModLib/Models/UndertaleExtension.cs)
- [UndertaleModLib/Models/UndertaleFeatureFlags.cs](UndertaleModLib/Models/UndertaleFeatureFlags.cs)
- [UndertaleModLib/Models/UndertaleFilterEffect.cs](UndertaleModLib/Models/UndertaleFilterEffect.cs)
- [UndertaleModLib/Models/UndertaleFont.cs](UndertaleModLib/Models/UndertaleFont.cs)
- [UndertaleModLib/Models/UndertaleFunction.cs](UndertaleModLib/Models/UndertaleFunction.cs)
- [UndertaleModLib/Models/UndertaleGameObject.cs](UndertaleModLib/Models/UndertaleGameObject.cs)
- [UndertaleModLib/Models/UndertaleGeneralInfo.cs](UndertaleModLib/Models/UndertaleGeneralInfo.cs)
- [UndertaleModLib/Models/UndertaleGlobalInit.cs](UndertaleModLib/Models/UndertaleGlobalInit.cs)
- [UndertaleModLib/Models/UndertaleParticleSystem.cs](UndertaleModLib/Models/UndertaleParticleSystem.cs)
- [UndertaleModLib/Models/UndertalePath.cs](UndertaleModLib/Models/UndertalePath.cs)
- [UndertaleModLib/Models/UndertaleRoom.cs](UndertaleModLib/Models/UndertaleRoom.cs)
- [UndertaleModLib/Models/UndertaleScript.cs](UndertaleModLib/Models/UndertaleScript.cs)
- [UndertaleModLib/Models/UndertaleShader.cs](UndertaleModLib/Models/UndertaleShader.cs)
- [UndertaleModLib/Models/UndertaleSound.cs](UndertaleModLib/Models/UndertaleSound.cs)
- [UndertaleModLib/Models/UndertaleSprite.cs](UndertaleModLib/Models/UndertaleSprite.cs)
- [UndertaleModLib/Models/UndertaleTextureGroupInfo.cs](UndertaleModLib/Models/UndertaleTextureGroupInfo.cs)
- [UndertaleModLib/Models/UndertaleTexturePageItem.cs](UndertaleModLib/Models/UndertaleTexturePageItem.cs)
- [UndertaleModLib/Models/UndertaleTimeline.cs](UndertaleModLib/Models/UndertaleTimeline.cs)
- [UndertaleModLib/Models/UndertaleVariable.cs](UndertaleModLib/Models/UndertaleVariable.cs)
- [UndertaleModLib/Util/GMImage.cs](UndertaleModLib/Util/GMImage.cs)
- [UndertaleModLib/Util/TextureWorker.cs](UndertaleModLib/Util/TextureWorker.cs)
- [UndertaleModTool/App.xaml](UndertaleModTool/App.xaml)
- [UndertaleModTool/Controls/TransparencyGridBrush.xaml](UndertaleModTool/Controls/TransparencyGridBrush.xaml)
- [UndertaleModTool/Editors/UndertaleBackgroundEditor.xaml](UndertaleModTool/Editors/UndertaleBackgroundEditor.xaml)
- [UndertaleModTool/Editors/UndertaleEmbeddedImageEditor.xaml](UndertaleModTool/Editors/UndertaleEmbeddedImageEditor.xaml)
- [UndertaleModTool/Editors/UndertaleEmbeddedImageEditor.xaml.cs](UndertaleModTool/Editors/UndertaleEmbeddedImageEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml](UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml)
- [UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml.cs](UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleExtensionEditor.xaml](UndertaleModTool/Editors/UndertaleExtensionEditor.xaml)
- [UndertaleModTool/Editors/UndertaleExtensionEditor.xaml.cs](UndertaleModTool/Editors/UndertaleExtensionEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleParticleSystemEditor.xaml](UndertaleModTool/Editors/UndertaleParticleSystemEditor.xaml)
- [UndertaleModTool/Editors/UndertaleParticleSystemEditor.xaml.cs](UndertaleModTool/Editors/UndertaleParticleSystemEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleParticleSystemEmitterEditor.xaml](UndertaleModTool/Editors/UndertaleParticleSystemEmitterEditor.xaml)
- [UndertaleModTool/Editors/UndertaleParticleSystemEmitterEditor.xaml.cs](UndertaleModTool/Editors/UndertaleParticleSystemEmitterEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleShaderEditor.xaml](UndertaleModTool/Editors/UndertaleShaderEditor.xaml)
- [UndertaleModTool/Editors/UndertaleShaderEditor.xaml.cs](UndertaleModTool/Editors/UndertaleShaderEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleTextureGroupInfoEditor.xaml](UndertaleModTool/Editors/UndertaleTextureGroupInfoEditor.xaml)
- [UndertaleModTool/Editors/UndertaleTextureGroupInfoEditor.xaml.cs](UndertaleModTool/Editors/UndertaleTextureGroupInfoEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleTimelineEditor.xaml](UndertaleModTool/Editors/UndertaleTimelineEditor.xaml)
- [UndertaleModTool/Editors/UndertaleTimelineEditor.xaml.cs](UndertaleModTool/Editors/UndertaleTimelineEditor.xaml.cs)
- [UndertaleModTool/Scripts/Technical Scripts/CopySpriteBgFont.csx](UndertaleModTool/Scripts/Technical Scripts/CopySpriteBgFont.csx)
- [UndertaleModTool/Scripts/Technical Scripts/CopySpriteBgFontInternal.csx](UndertaleModTool/Scripts/Technical Scripts/CopySpriteBgFontInternal.csx)

</details>



This page documents the C# model classes within `UndertaleModLib` that represent GameMaker Studio asset types. These models facilitate the serialization and deserialization of the GameMaker `FORM` chunk architecture into strongly-typed objects.

## Core Resource Interfaces

Most asset models inherit from a hierarchy of base classes that provide common functionality like naming and project integration.

*   **`UndertaleObject`**: The base interface for any serializable data structure in the library.
*   **`UndertaleResource`**: A resource that exists within a specific chunk of the data file.
*   **`UndertaleNamedResource`**: A resource that possesses an `UndertaleString Name` property [UndertaleModLib/Models/UndertaleRoom.cs:19-62]().
*   **`IProjectAsset`**: An interface allowing the resource to be exported/imported as part of a `ProjectContext` [UndertaleModLib/Models/UndertaleSprite.cs:23-217]().

### Asset Hierarchy Diagram

"Asset Hierarchy and Interface Implementation"
```mermaid
classDiagram
    class UndertaleObject {
        <<interface>>
        +Serialize(writer)
        +Unserialize(reader)
    }
    class UndertaleResource {
        <<interface>>
    }
    class UndertaleNamedResource {
        +UndertaleString Name
    }
    class IProjectAsset {
        <<interface>>
        +GenerateSerializableProjectAsset()
    }

    UndertaleObject <|-- UndertaleResource
    UndertaleResource <|-- UndertaleNamedResource
    UndertaleNamedResource <|-- UndertaleRoom
    UndertaleNamedResource <|-- UndertaleSprite
    UndertaleNamedResource <|-- UndertaleGameObject
    
    IProjectAsset <.. UndertaleRoom
    IProjectAsset <.. UndertaleSprite
    IProjectAsset <.. UndertaleGameObject
```
Sources: [UndertaleModLib/Models/UndertaleRoom.cs:19-20](), [UndertaleModLib/Models/UndertaleSprite.cs:23-23](), [UndertaleModLib/Models/UndertaleGameObject.cs:34-34]()

---

## Primary Asset Models

### Rooms (`UndertaleRoom`)
Rooms contain the layout of a game level, including instances, tiles, and backgrounds.
*   **Key Fields**: `Width`, `Height`, `Persistence`, and `CreationCodeId` [UndertaleModLib/Models/UndertaleRoom.cs:72-105]().
*   **Version Specifics**: GMS2+ uses `Layers` for organization, whereas GMS1 uses separate `Backgrounds` and `Tiles` lists [UndertaleModLib/Models/UndertaleRoom.cs:164-191]().
*   **Flags**: `RoomEntryFlags` handle features like `EnableViews` and version detection (`IsGMS2`, `IsGMS2_3`, `IsGM2024_13`) [UndertaleModLib/Models/UndertaleRoom.cs:25-57]().

### Sprites (`UndertaleSprite`)
Sprites represent visual assets and their collision properties.
*   **Frames**: Stored in `UndertaleSimpleList<TextureEntry> Textures` [UndertaleModLib/Models/UndertaleSprite.cs:135-135]().
*   **Collision**: Handled via `CollisionMasks` [UndertaleModLib/Models/UndertaleSprite.cs:140-140]().
*   **Special Types**: Supports Spine (skeletal animation) and YYSWF (vector) sprites [UndertaleModLib/Models/UndertaleSprite.cs:149-163]().
*   **Modern Features**: Includes `V2Sequence` (GMS 2.3+) and `V3NineSlice` [UndertaleModLib/Models/UndertaleSprite.cs:172-174]().

### Game Objects (`UndertaleGameObject`)
The logic entities of a GameMaker game.
*   **Hierarchy**: Uses `ParentId` for object inheritance [UndertaleModLib/Models/UndertaleGameObject.cs:78-78]().
*   **Events**: A nested list structure `Events` where the top-level index corresponds to `EventType` [UndertaleModLib/Models/UndertaleGameObject.cs:151-172]().
*   **Physics**: Extensive properties for the Box2D integration, including `Friction`, `Density`, and `PhysicsVertices` [UndertaleModLib/Models/UndertaleGameObject.cs:102-144]().

### Embedded Textures (`UndertaleEmbeddedTexture`)
Represents the raw texture pages (atlases) stored in the `TXTR` chunk.
*   **Serialization**: In GM 2022.3+, the `_textureBlockSize` is recorded to allow the runner to skip texture data [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs:102-108]().
*   **Data Flow**: The `TextureData` property contains the `GMImage`, which is processed by `TextureWorker` for UI display or export [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs:53-58](), [UndertaleModLib/Util/TextureWorker.cs:25-41]().

"Texture Data Lifecycle"
```mermaid
flowchart TD
    subgraph "Disk / Data File"
        A["TXTR Chunk Blob"]
    end
    
    subgraph "UndertaleModLib Model"
        B["UndertaleEmbeddedTexture"]
        C["TexData (_textureData)"]
        D["GMImage"]
    end
    
    subgraph "Utility Space"
        E["TextureWorker.GetEmbeddedTexture()"]
        F["MagickImage (Cached)"]
    end

    A -- "UnserializeBlob()" --> C
    B -- "contains" --> C
    C -- "contains" --> D
    D -- "GetMagickImage()" --> E
    E -- "returns" --> F
```
Sources: [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs:178-191](), [UndertaleModLib/Util/TextureWorker.cs:30-40]()

---

## Specialized Asset Types

### Fonts (`UndertaleFont`)
Fonts map character codes to specific regions on a texture page.
*   **Glyphs**: The `Glyph` class defines `SourceX`, `SourceY`, `SourceWidth`, and `SourceHeight` for each character [UndertaleModLib/Models/UndertaleFont.cs:120-146]().
*   **SDF Support**: Modern GameMaker versions include `SDFSpread` for Signed Distance Field rendering [UndertaleModLib/Models/UndertaleFont.cs:89-95]().

### Shaders (`UndertaleShader`)
Contains source code or compiled binaries for various graphics APIs.
*   **Language Support**: Includes fields for `GLSL_ES`, `GLSL`, `HLSL9`, and raw data for `HLSL11`, `PSSL` (PlayStation), and `Cg` (PSVita/PS3) [UndertaleModLib/Models/UndertaleShader.cs:64-136]().
*   **Attributes**: `VertexShaderAttributes` defines the inputs for the vertex shader stage [UndertaleModLib/Models/UndertaleShader.cs:139-141]().

### Animation Curves (`UndertaleAnimationCurve`)
Introduced in GMS 2.3, these define values changing over time.
*   **Channels**: A curve consists of multiple `Channels`, each with its own `CurveType` (Linear, Smooth, Bezier) [UndertaleModLib/Models/UndertaleAnimationCurve.cs:41-41](), [UndertaleModLib/Models/UndertaleAnimationCurve.cs:129-143]().
*   **Points**: Data points within a channel that define the curve's shape [UndertaleModLib/Models/UndertaleAnimationCurve.cs:161-161]().

### Extensions (`UndertaleExtension`)
External code integration (DLLs, JS, GML).
*   **Files**: An extension contains multiple `UndertaleExtensionFile` objects [UndertaleModLib/Models/UndertaleExtension.cs:203-203]().
*   **Functions**: Each file defines functions with specific `Arguments` and `RetType` (String or Double) [UndertaleModLib/Models/UndertaleExtension.cs:115-125]().

---

## Serialization Patterns

Asset models typically implement `Serialize` and `Unserialize` methods. A common pattern is version-gated reading:

```csharp
// Example from UndertaleFont.Glyph
public void Unserialize(UndertaleReader reader)
{
    Character = reader.ReadUInt16();
    // ... basic fields ...
    if (reader.undertaleData.IsVersionAtLeast(2024, 11))
        UnknownAlwaysZero = reader.ReadInt16();
    Kerning = reader.ReadUndertaleObject<UndertaleSimpleListShort<GlyphKerning>>();
}
```
Sources: [UndertaleModLib/Models/UndertaleFont.cs:187-199]()

### General Information (`UndertaleGeneralInfo`)
The `GEN8` chunk contains global metadata for the game.
*   **Flags**: `InfoFlags` control features like `Fullscreen`, `Interpolate`, and `SteamEnabled` [UndertaleModLib/Models/UndertaleGeneralInfo.cs:20-112]().
*   **Function Classifications**: A bitmask (`FunctionClassification`) defining which API categories the game uses (e.g., `Math`, `File`, `Networking`) [UndertaleModLib/Models/UndertaleGeneralInfo.cs:118-186]().

Sources:
- [UndertaleModLib/Models/UndertaleRoom.cs:19-191]()
- [UndertaleModLib/Models/UndertaleSprite.cs:23-174]()
- [UndertaleModLib/Models/UndertaleGameObject.cs:34-213]()
- [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs:53-191]()
- [UndertaleModLib/Util/TextureWorker.cs:25-41]()
- [UndertaleModLib/Models/UndertaleFont.cs:89-199]()
- [UndertaleModLib/Models/UndertaleShader.cs:64-141]()
- [UndertaleModLib/Models/UndertaleAnimationCurve.cs:41-161]()
- [UndertaleModLib/Models/UndertaleExtension.cs:115-203]()
- [UndertaleModLib/Models/UndertaleGeneralInfo.cs:20-186]()

---

# Page: GML Decompilation and Compilation System

# GML Decompilation and Compilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UndertaleModLib/Compiler/BuiltinList.cs](UndertaleModLib/Compiler/BuiltinList.cs)
- [UndertaleModLib/Compiler/CodeBuilder.cs](UndertaleModLib/Compiler/CodeBuilder.cs)
- [UndertaleModLib/Compiler/CodeImportGroup.cs](UndertaleModLib/Compiler/CodeImportGroup.cs)
- [UndertaleModLib/Compiler/CompileGroup.cs](UndertaleModLib/Compiler/CompileGroup.cs)
- [UndertaleModLib/Compiler/ICodeImportOperation.cs](UndertaleModLib/Compiler/ICodeImportOperation.cs)
- [UndertaleModLib/Decompiler/Assembler.cs](UndertaleModLib/Decompiler/Assembler.cs)
- [UndertaleModLib/Decompiler/Disassembler.cs](UndertaleModLib/Decompiler/Disassembler.cs)
- [UndertaleModLib/Decompiler/GameSpecificResolver.cs](UndertaleModLib/Decompiler/GameSpecificResolver.cs)
- [UndertaleModLib/Decompiler/GlobalDecompileContext.cs](UndertaleModLib/Decompiler/GlobalDecompileContext.cs)
- [UndertaleModLib/GameSpecificData/Definitions/deltarune.json](UndertaleModLib/GameSpecificData/Definitions/deltarune.json)
- [UndertaleModLib/GameSpecificData/Definitions/gamemaker.json](UndertaleModLib/GameSpecificData/Definitions/gamemaker.json)
- [UndertaleModLib/GameSpecificData/Definitions/undertale.json](UndertaleModLib/GameSpecificData/Definitions/undertale.json)
- [UndertaleModLib/GameSpecificData/Underanalyzer/deltarune.json](UndertaleModLib/GameSpecificData/Underanalyzer/deltarune.json)
- [UndertaleModLib/GameSpecificData/Underanalyzer/gamemaker.json](UndertaleModLib/GameSpecificData/Underanalyzer/gamemaker.json)
- [UndertaleModLib/GameSpecificData/Underanalyzer/template.json](UndertaleModLib/GameSpecificData/Underanalyzer/template.json)
- [UndertaleModLib/GameSpecificData/Underanalyzer/undertale.json](UndertaleModLib/GameSpecificData/Underanalyzer/undertale.json)
- [UndertaleModLib/Models/UndertaleCode.cs](UndertaleModLib/Models/UndertaleCode.cs)
- [UndertaleModLib/Models/UndertaleString.cs](UndertaleModLib/Models/UndertaleString.cs)
- [UndertaleModLib/UndertaleDataExtensionMethods.cs](UndertaleModLib/UndertaleDataExtensionMethods.cs)
- [UndertaleModLib/Util/CombinedPrimitives.cs](UndertaleModLib/Util/CombinedPrimitives.cs)
- [UndertaleModLib/Util/StringBuilderHelper.cs](UndertaleModLib/Util/StringBuilderHelper.cs)
- [UndertaleModTests/GameLoadingTests.cs](UndertaleModTests/GameLoadingTests.cs)
- [UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs](UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs)
- [UndertaleModTool/Scripts/Resource Importers/ImportGML.csx](UndertaleModTool/Scripts/Resource Importers/ImportGML.csx)
- [UndertaleModTool/Scripts/Sample Scripts/HeCanBeEverywhere.csx](UndertaleModTool/Scripts/Sample Scripts/HeCanBeEverywhere.csx)
- [UndertaleModTool/Scripts/Technical Scripts/14_To_16.csx](UndertaleModTool/Scripts/Technical Scripts/14_To_16.csx)
- [UndertaleModTool/Scripts/Technical Scripts/15_to_17_To_16.csx](UndertaleModTool/Scripts/Technical Scripts/15_to_17_To_16.csx)
- [UndertaleModTool/Scripts/Technical Scripts/CheckDecompiler.csx](UndertaleModTool/Scripts/Technical Scripts/CheckDecompiler.csx)
- [UndertaleModTool/Scripts/Technical Scripts/ExecutionOrder.csx](UndertaleModTool/Scripts/Technical Scripts/ExecutionOrder.csx)
- [UndertaleModTool/Scripts/Technical Scripts/Profiler.csx](UndertaleModTool/Scripts/Technical Scripts/Profiler.csx)
- [UndertaleModTool/Scripts/Utility Scripts/FindAndReplace.csx](UndertaleModTool/Scripts/Utility Scripts/FindAndReplace.csx)

</details>



## Purpose and Scope

This document covers the GML (GameMaker Language) decompilation and compilation system, which provides the core functionality for converting between GameMaker bytecode, assembly representations, and high-level GML source code. This system enables reading, modifying, and writing GameMaker game code within UndertaleModTool.

For information about the broader data processing pipeline, see [Data Models and File Format Processing](#2.1). For details about the user interfaces that interact with this system, see [Main GUI Application](#3.1).

## System Architecture Overview

The GML decompilation and compilation system operates across multiple representation layers, with bidirectional conversion capabilities between each layer.

```mermaid
graph TD
    subgraph "Representation Layers"
        Bytecode["UndertaleInstruction[]<br/>Raw GameMaker Bytecode"]
        Assembly["Assembly Text<br/>Human-readable disassembly"]
        GML["GML Source Code<br/>High-level GameMaker Language"]
    end
    
    subgraph "Core Components"
        Disassembler["Disassembler<br/>Bytecode → Assembly"]
        Assembler["Assembler<br/>Assembly → Bytecode"] 
        UndertaleCodeEditor["UndertaleCodeEditor<br/>UI Integration"]
        GlobalDecompileContext["GlobalDecompileContext<br/>Game Context & Settings"]
    end
    
    subgraph "External Dependencies"
        Underanalyzer["Underanalyzer Library<br/>DecompileContext/CompileContext"]
    end
    
    subgraph "Compilation System"
        CompileGroup["CompileGroup<br/>Batch Compilation Management"]
        CodeBuilder["CodeBuilder<br/>Instruction Generation"]
        BuiltinList["BuiltinList<br/>GameMaker Built-ins Catalog"]
    end
    
    Bytecode -->|"Disassemble()"| Disassembler
    Disassembler --> Assembly
    Assembly -->|"Assemble()"| Assembler  
    Assembler --> Bytecode
    
    Bytecode -->|"DecompileContext"| Underanalyzer
    Underanalyzer --> GML
    GML -->|"CompileContext"| Underanalyzer
    Underanalyzer -->|"CodeBuilder"| CodeBuilder
    CodeBuilder --> Bytecode
    
    GlobalDecompileContext --> Underanalyzer
    CompileGroup --> CodeBuilder
    BuiltinList --> Underanalyzer
    UndertaleCodeEditor --> Disassembler
    UndertaleCodeEditor --> Underanalyzer
```

Sources: [UndertaleModLib/Models/UndertaleCode.cs:15-20](), [UndertaleModLib/Decompiler/Assembler.cs:11-12](), [UndertaleModLib/Decompiler/Disassembler.cs:10-11](), [UndertaleModLib/Decompiler/GlobalDecompileContext.cs:20-21]()

## Bytecode Instruction Model

The `UndertaleInstruction` class represents individual GameMaker bytecode instructions, providing the foundation for all decompilation and compilation operations.

### Instruction Structure

```mermaid
classDiagram
    class UndertaleInstruction {
        +Opcode Kind
        +ComparisonType ComparisonKind
        +DataType Type1, Type2
        +InstanceType TypeInst
        +short ValueShort
        +int ValueInt, JumpOffset
        +long ValueLong
        +double ValueDouble
        +UndertaleVariable ValueVariable
        +UndertaleFunction ValueFunction
        +UndertaleString ValueString
        +VariableType ReferenceType
        +InstructionType GetInstructionType()
        +void Serialize()
        +void Unserialize()
    }
    
    class InstructionType {
        <<enumeration>>
        SingleTypeInstruction
        DoubleTypeInstruction
        ComparisonInstruction
        GotoInstruction
        PushInstruction
        PopInstruction
        CallInstruction
        BreakInstruction
    }
    
    class Opcode {
        <<enumeration>>
        Conv, Mul, Div, Add, Sub
        Push, PushLoc, PushGlb, PushBltn
        Pop, Call, Ret, Exit
        B, Bt, Bf, PushEnv, PopEnv
        Break
    }
    
    UndertaleInstruction --> InstructionType
    UndertaleInstruction --> Opcode
```

Sources: [UndertaleModLib/Models/UndertaleCode.cs:19-59](), [UndertaleModLib/Models/UndertaleCode.cs:64-74](), [UndertaleModLib/Models/UndertaleCode.cs:198-208]()

### Instruction Serialization and Reference Chains

GameMaker bytecode uses reference chains to link instructions to variables and functions, optimizing storage by avoiding duplicate name strings.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `ParseReferenceChain<T>()` | Links bytecode references to variables/functions | [UndertaleModLib/Models/UndertaleCode.cs:358-386]() |
| `SerializeReferenceChain<T>()` | Writes reference chains during serialization | [UndertaleModLib/Models/UndertaleCode.cs:392-457]() |
| `ReferenceNextOccurrenceOffset` | Points to next instruction using same reference | [UndertaleModLib/Models/UndertaleCode.cs:285-288]() |

Sources: [UndertaleModLib/Models/UndertaleCode.cs:345-457]()

## Assembly Layer Processing

The assembly layer provides human-readable text representation of bytecode instructions, serving as an intermediate format between bytecode and high-level GML.

### Disassembly Process

```mermaid
flowchart LR
    UndertaleCode["UndertaleCode<br/>+Instructions[]<br/>+ChildEntries[]"] 
    DisassembleMethod["Disassemble()<br/>Extension Method"]
    LocalVars["AppendLocalVarDefinitionsToStringBuilder()<br/>Local Variable Metadata"]
    Fragments["ChildEntries Processing<br/>Sub-function Information"] 
    BlockAddresses["FindBlockAddresses()<br/>Jump Target Analysis"]
    InstrToString["UndertaleInstruction.ToString()<br/>Individual Instruction Text"]
    AssemblyText["Assembly Text Output<br/>Human-readable Format"]
    
    UndertaleCode --> DisassembleMethod
    DisassembleMethod --> LocalVars
    DisassembleMethod --> Fragments  
    DisassembleMethod --> BlockAddresses
    DisassembleMethod --> InstrToString
    InstrToString --> AssemblyText
```

Sources: [UndertaleModLib/Decompiler/Disassembler.cs:39-122](), [UndertaleModLib/Decompiler/Disassembler.cs:124-171]()

### Assembly Parsing and Reconstruction

The `Assembler` class converts assembly text back to bytecode instructions:

| Method | Purpose | Key Features |
|--------|---------|--------------|
| `AssembleOne()` | Parse single instruction | Opcode parsing, type parameter handling |
| `Assemble()` | Parse complete assembly | Label resolution, local variable directives |
| `ExtendedIDToName` | Map extended IDs to mnemonics | Handles `chkindex`, `pushaf`, `popaf`, etc. |

Sources: [UndertaleModLib/Decompiler/Assembler.cs:16-47](), [UndertaleModLib/Decompiler/Assembler.cs:67-153](), [UndertaleModLib/Decompiler/Assembler.cs:155-273]()

## Global Decompile Context

The `GlobalDecompileContext` provides game-specific context and settings required for decompilation and compilation operations. It implements `IGameContext` to interface with the `Underanalyzer` library.

### Context Initialization and Asset Management

```mermaid
graph TB
    subgraph "Context Creation"
        UndertaleData["UndertaleData<br/>Game Data Input"]
        GlobalDecompileContext["GlobalDecompileContext<br/>+Data: UndertaleData<br/>+GlobalFunctions: IGlobalFunctions<br/>+Builtins: IBuiltins"]
        BuildGlobalFunctionCache["BuildGlobalFunctionCache()<br/>Function Discovery"]
    end
    
    subgraph "Asset Lookups"
        PrepareForCompilation["PrepareForCompilation()<br/>Lookup Initialization"]
        AssetIdLookup["_assetIdLookup<br/>Dictionary&lt;string, int&gt;"]
        ScriptIdLookup["_scriptIdLookup<br/>Dictionary&lt;string, int&gt;"]
        CreateAssetLookups["CreateAssetLookups()<br/>Asset Indexing"]
    end
    
    subgraph "Version Detection"
        GameContext["IGameContext Implementation<br/>Version Flags & Feature Detection"]
        UsingGMLv2["UsingGMLv2"]
        UsingAssetReferences["UsingAssetReferences"] 
        UsingArrayCopyOnWrite["UsingArrayCopyOnWrite"]
    end
    
    UndertaleData --> GlobalDecompileContext
    GlobalDecompileContext --> BuildGlobalFunctionCache
    GlobalDecompileContext --> PrepareForCompilation
    PrepareForCompilation --> CreateAssetLookups
    CreateAssetLookups --> AssetIdLookup
    CreateAssetLookups --> ScriptIdLookup
    GlobalDecompileContext --> GameContext
```

Sources: [UndertaleModLib/Decompiler/GlobalDecompileContext.cs:20-57](), [UndertaleModLib/Decompiler/GlobalDecompileContext.cs:80-92](), [UndertaleModLib/Decompiler/GlobalDecompileContext.cs:97-125]()

## Compilation System Architecture

The compilation system manages the process of converting GML source code back to GameMaker bytecode through the `Underanalyzer` library integration.

### Compile Group Management

The `CompileGroup` class handles batch compilation operations, managing the lifecycle of code replacements and linking.

| Method Category | Purpose | Implementation |
|----------------|---------|----------------|
| Queuing | Add code to be compiled | [UndertaleModLib/Compiler/CompileGroup.cs:122-129]() |
| Linking | Resolve strings and functions | [UndertaleModLib/Compiler/CompileGroup.cs:143-176]() |
| Persistance | Keep lookups between compiles | [UndertaleModLib/Compiler/CompileGroup.cs:45-45]() |

Sources: [UndertaleModLib/Compiler/CompileGroup.cs:16-55](), [UndertaleModLib/Compiler/CompileGroup.cs:109-115]()

### Code Builder and Instruction Generation

The `CodeBuilder` implements the `ICodeBuilder` interface to generate `UndertaleInstruction` objects during compilation. It maps `Underanalyzer` opcodes to the internal `UndertaleInstruction.Opcode` format, including compatibility logic for older bytecode versions.

Sources: [UndertaleModLib/Compiler/CodeBuilder.cs:15-38](), [UndertaleModLib/Compiler/CodeBuilder.cs:44-61](), [UndertaleModLib/Compiler/CodeBuilder.cs:154-174]()

## Built-in Functions and Variables System

The `BuiltinList` class provides a comprehensive catalog of GameMaker's built-in functions, variables, and constants.

### Builtin Management Structure

```mermaid
classDiagram
    class BuiltinList {
        +Dictionary~string,double~ Constants
        +Dictionary~string,VariableInfo~ GlobalVars
        +Dictionary~string,VariableInfo~ GlobalArrayVars  
        +Dictionary~string,VariableInfo~ InstanceVars
        +Dictionary~string,FunctionInfo~ Functions
        +IBuiltinFunction LookupBuiltinFunction()
        +IBuiltinVariable LookupBuiltinVariable()
        +bool LookupConstantDouble()
    }
    
    class VariableInfo {
        +string Name
        +bool IsGlobal
        +bool CanSet  
        +bool IsAutomaticArray
    }
    
    class FunctionInfo {
        +string Name
        +int MinArguments
        +int MaxArguments
        +FunctionClassification Classification
    }
    
    BuiltinList --> VariableInfo
    BuiltinList --> FunctionInfo
```

The system initializes with game version-specific built-ins and can load additional functions from the game data itself via `LoadFunctionsFromData()`.

Sources: [UndertaleModLib/Compiler/BuiltinList.cs:12-42](), [UndertaleModLib/Compiler/BuiltinList.cs:47-82](), [UndertaleModLib/Compiler/BuiltinList.cs:87-105](), [UndertaleModLib/Compiler/BuiltinList.cs:110-145]()

## UI Integration and Editor System

The `UndertaleCodeEditor` provides the primary user interface for interacting with the decompilation and compilation system, utilizing `AvalonEdit` for syntax highlighting and editing.

### Editor Component Integration

```mermaid
graph TB
    subgraph "Editor UI Components"
        DecompiledEditor["DecompiledEditor<br/>AvalonEdit TextEditor<br/>GML Source Editing"]
        DisassemblyEditor["DisassemblyEditor<br/>AvalonEdit TextEditor<br/>Assembly Text Editing"]
    end
    
    subgraph "Processing Integration"
        SyntaxHighlighting["GML.xshd<br/>Syntax Highlighting Loader"]
        CompileCommand["Compile<br/>RoutedUICommand"]
    end
    
    subgraph "External Systems"
        UnderanalyzerDecompiler["Underanalyzer DecompileContext<br/>GML Generation"]
        DisassemblerStatic["Disassembler.Disassemble()<br/>Assembly Generation"]
    end
    
    DecompiledEditor --> SyntaxHighlighting
    DecompiledEditor --> CompileCommand
    CompileCommand --> UnderanalyzerDecompiler
    DisassemblyEditor --> DisassemblerStatic
```

Sources: [UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs:48-70](), [UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs:93-105](), [UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs:157-164]()

---

# Page: Asset Management Systems

# Asset Management Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UndertaleModCli/UndertaleModCli.csproj](UndertaleModCli/UndertaleModCli.csproj)
- [UndertaleModLib/Models/UndertaleAnimationCurve.cs](UndertaleModLib/Models/UndertaleAnimationCurve.cs)
- [UndertaleModLib/Models/UndertaleEmbeddedImage.cs](UndertaleModLib/Models/UndertaleEmbeddedImage.cs)
- [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs](UndertaleModLib/Models/UndertaleEmbeddedTexture.cs)
- [UndertaleModLib/Models/UndertaleSound.cs](UndertaleModLib/Models/UndertaleSound.cs)
- [UndertaleModLib/Models/UndertaleTextureGroupInfo.cs](UndertaleModLib/Models/UndertaleTextureGroupInfo.cs)
- [UndertaleModLib/Models/UndertaleTexturePageItem.cs](UndertaleModLib/Models/UndertaleTexturePageItem.cs)
- [UndertaleModLib/Models/UndertaleTimeline.cs](UndertaleModLib/Models/UndertaleTimeline.cs)
- [UndertaleModLib/Util/GMImage.cs](UndertaleModLib/Util/GMImage.cs)
- [UndertaleModLib/Util/QoiConverter.cs](UndertaleModLib/Util/QoiConverter.cs)
- [UndertaleModLib/Util/TextureWorker.cs](UndertaleModLib/Util/TextureWorker.cs)
- [UndertaleModLibTests/UndertaleModLibTests.csproj](UndertaleModLibTests/UndertaleModLibTests.csproj)
- [UndertaleModTests/UndertaleModTests.csproj](UndertaleModTests/UndertaleModTests.csproj)
- [UndertaleModTool/Editors/UndertaleEmbeddedImageEditor.xaml](UndertaleModTool/Editors/UndertaleEmbeddedImageEditor.xaml)
- [UndertaleModTool/Editors/UndertaleEmbeddedImageEditor.xaml.cs](UndertaleModTool/Editors/UndertaleEmbeddedImageEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml](UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml)
- [UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml.cs](UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleTextureGroupInfoEditor.xaml](UndertaleModTool/Editors/UndertaleTextureGroupInfoEditor.xaml)
- [UndertaleModTool/Editors/UndertaleTextureGroupInfoEditor.xaml.cs](UndertaleModTool/Editors/UndertaleTextureGroupInfoEditor.xaml.cs)

</details>



This document covers the specialized systems within UndertaleModTool that handle different types of game assets, including textures, fonts, sounds, animation curves, and extensions. These systems provide programmatic access through data models and user interfaces through specialized editors.

## Overall Asset Management Architecture

The asset management systems in UndertaleModTool are organized around specific asset types, each with dedicated data models, editors, and processing utilities.

Title: Asset Management System Overview
```mermaid
graph TB
    subgraph "Asset Data Models"
        UndertaleEmbeddedTexture["UndertaleEmbeddedTexture"]
        UndertaleTexturePageItem["UndertaleTexturePageItem"]
        UndertaleSound["UndertaleSound"]
        UndertaleAnimationCurve["UndertaleAnimationCurve"]
        UndertaleTimeline["UndertaleTimeline"]
    end
    
    subgraph "Processing Utilities"
        TextureWorker["TextureWorker"]
        GMImage["GMImage"]
        QoiConverter["QoiConverter"]
    end
    
    subgraph "Editor Interfaces"
        UndertaleEmbeddedTextureEditor["UndertaleEmbeddedTextureEditor"]
        UndertaleTextureGroupInfoEditor["UndertaleTextureGroupInfoEditor"]
        UndertaleEmbeddedImageEditor["UndertaleEmbeddedImageEditor"]
    end
    
    UndertaleEmbeddedTexture --> TextureWorker
    UndertaleTexturePageItem --> TextureWorker
    TextureWorker --> GMImage
    GMImage --> QoiConverter
    
    UndertaleEmbeddedTexture --> UndertaleEmbeddedTextureEditor
    UndertaleEmbeddedTexture --> UndertaleTextureGroupInfoEditor
    UndertaleEmbeddedTexture --> UndertaleEmbeddedImageEditor
```

**Sources:** [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs:17-18](), [UndertaleModLib/Models/UndertaleTexturePageItem.cs:18-19](), [UndertaleModLib/Util/TextureWorker.cs:12-13](), [UndertaleModLib/Util/GMImage.cs:12-13](), [UndertaleModLib/Util/QoiConverter.cs:10-11]()

## Texture Asset Management System

The texture management system handles GameMaker's texture pages and texture page items, supporting multiple image formats and both internal and external texture storage.

### Core Texture Models

| Class | Purpose | Key Properties |
|-------|---------|----------------|
| `UndertaleEmbeddedTexture` | Represents texture pages (TXTR chunk) | `TextureData`, `Scaled`, `GeneratedMips`, `TextureExternal` |
| `UndertaleTexturePageItem` | Represents regions within texture pages (TPAG chunk) | `SourceX/Y`, `TargetX/Y`, `BoundingWidth/Height` |
| `TexData` | Inner class for texture binary data | `Image`, `Width`, `Height` |
| `UndertaleTextureGroupInfo` | Metadata for texture groups (TGI1 chunk) | `Name`, `TexturePages`, `Sprites`, `Spines` |

**Sources:** [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs:17-89](), [UndertaleModLib/Models/UndertaleTexturePageItem.cs:18-84](), [UndertaleModLib/Models/UndertaleTextureGroupInfo.cs:12-25]()

### Texture Processing and Formats

The `GMImage` class serves as an immutable wrapper for GameMaker texture images [UndertaleModLib/Util/GMImage.cs:12-13](). It supports several formats:
*   **RawBgra**: 32-bit raw pixels [UndertaleModLib/Util/GMImage.cs:22-22]().
*   **Png**: Standard PNG format [UndertaleModLib/Util/GMImage.cs:27-27]().
*   **Qoi**: GameMaker's custom variant of the "Quite OK Image" format [UndertaleModLib/Util/GMImage.cs:32-32]().
*   **Bz2Qoi**: BZip2 compression applied to the custom QOI format [UndertaleModLib/Util/GMImage.cs:37-37]().

Title: Image Loading and Format Pipeline
```mermaid
graph LR
    subgraph "Input Stream"
        BinaryReader["UndertaleReader"]
    end

    subgraph "GMImage Logic"
        DetectFormat["Detect Magic Bytes"]
        FromQoi["QoiConverter.GetImageFromSpan"]
        FromBz2["BZip2InputStream + QoiConverter"]
        FromPng["MagickImage(Png)"]
    end

    subgraph "Code Entities"
        GMImage["GMImage Class"]
        TextureWorker["TextureWorker Class"]
    end

    BinaryReader --> DetectFormat
    DetectFormat -->|"fioq"| FromQoi
    DetectFormat -->|"2zoq"| FromBz2
    DetectFormat -->|0x89504E47| FromPng
    FromQoi --> GMImage
    FromBz2 --> GMImage
    FromPng --> GMImage
    GMImage --> TextureWorker
```

**Sources:** [UndertaleModLib/Util/GMImage.cs:76-86](), [UndertaleModLib/Util/GMImage.cs:268-339](), [UndertaleModLib/Util/QoiConverter.cs:57-65](), [UndertaleModLib/Util/TextureWorker.cs:25-41]()

### TextureWorker and Caching

`TextureWorker` manages and caches textures to improve performance during UI rendering and export operations [UndertaleModLib/Util/TextureWorker.cs:12-13]().
*   **Caching**: It uses a `Dictionary<UndertaleEmbeddedTexture, MagickImage>` to store processed images [UndertaleModLib/Util/TextureWorker.cs:14-15]().
*   **Cropping**: `GetTextureFor` extracts specific regions from a texture page based on `UndertaleTexturePageItem` coordinates, handling padding and resizing [UndertaleModLib/Util/TextureWorker.cs:63-106]().
*   **Replacement**: `UndertaleTexturePageItem.ReplaceTexture` allows replacing a specific sprite's area on a texture page while maintaining the original texture format [UndertaleModLib/Models/UndertaleTexturePageItem.cs:149-169]().

**Sources:** [UndertaleModLib/Util/TextureWorker.cs:25-41](), [UndertaleModLib/Util/TextureWorker.cs:63-106](), [UndertaleModLib/Models/UndertaleTexturePageItem.cs:149-169]()

## Sound and Audio Management

The `UndertaleSound` model handles audio entries, which can be either embedded in the data file or streamed from external files [UndertaleModLib/Models/UndertaleSound.cs:12-13]().

*   **AudioEntryFlags**: Determines if the sound is embedded (`0x1`), compressed (`0x2`), or decompressed on load (`0x3`) [UndertaleModLib/Models/UndertaleSound.cs:18-48]().
*   **Audio Groups**: Sounds are associated with `UndertaleAudioGroup` via `GroupID` [UndertaleModLib/Models/UndertaleSound.cs:126-147]().
*   **Format Support**: Supports `.wav`, `.mp3`, and `.ogg` via the `Type` property [UndertaleModLib/Models/UndertaleSound.cs:64-78]().

**Sources:** [UndertaleModLib/Models/UndertaleSound.cs:18-48](), [UndertaleModLib/Models/UndertaleSound.cs:126-147]()

## Animation Curves and Timelines

Introduced in GameMaker 2.3, these assets manage complex interpolation and timed events.

### Animation Curves
`UndertaleAnimationCurve` contains a list of `Channels` [UndertaleAnimationCurve.cs:11-41](). Each channel defines:
*   **CurveType**: Linear, Smooth (Catmull-Rom), or Bezier [UndertaleAnimationCurve.cs:129-143]().
*   **Points**: A list of control points defining the curve shape [UndertaleAnimationCurve.cs:159-161]().

### Timelines
`UndertaleTimeline` manages timed sequences of events. It contains `Moments`, which are lists of code instructions triggered at specific steps in the game loop [UndertaleModLib/Models/UndertaleTimeline.cs:11-25]().

**Sources:** [UndertaleModLib/Models/UndertaleAnimationCurve.cs:11-161](), [UndertaleModLib/Models/UndertaleTimeline.cs:11-25]()

## Asset Serialization and Data Flow

Serialization for assets often involves a two-step process, particularly for textures and audio, where a pointer is written in the main chunk, and the actual blob is written in a separate pass or chunk.

Title: Texture Serialization Lifecycle
```mermaid
sequenceDiagram
    participant W as UndertaleWriter
    participant T as UndertaleEmbeddedTexture
    participant D as TexData (Blob)

    W->>T: Serialize()
    T->>W: Write(Scaled)
    T->>W: Write(GeneratedMips)
    T->>W: WriteUndertaleObjectPointer(TextureData)
    Note over W,T: Later, during blob serialization...
    W->>T: SerializeBlob()
    T->>W: Align to 0x80 padding
    T->>D: Serialize()
    D->>W: Write Raw Image Bytes
    T->>W: Patch _textureBlockSize (GM 2022.3+)
```

**Sources:** [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs:97-119](), [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs:144-172](), [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs:156-157]()

## User Interface and Editors

Specialized editors provide visual management of these systems:
*   **UndertaleEmbeddedTextureEditor**: Provides a zoomable view of texture pages with an overlay highlighting the selected `UndertaleTexturePageItem` [UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml.cs:81-96]().
*   **TextureGroupInfoEditor**: Manages the mapping of sprites and fonts to specific texture groups [UndertaleModTool/Editors/UndertaleTextureGroupInfoEditor.xaml.cs:19-25]().
*   **Image Handling**: The GUI uses `MainWindow.GetBitmapSourceForImage` to convert `GMImage` objects into WPF-compatible `BitmapSource` for display [UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml.cs:70-72]().

**Sources:** [UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml.cs:70-72](), [UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml.cs:154-179]()

---

# Page: Project System

# Project System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SCRIPTS.md](SCRIPTS.md)
- [UndertaleModCli/CommandOptions/ProjectBuildOptions.cs](UndertaleModCli/CommandOptions/ProjectBuildOptions.cs)
- [UndertaleModLib/Project/ISerializableProjectAsset.cs](UndertaleModLib/Project/ISerializableProjectAsset.cs)
- [UndertaleModLib/Project/SerializableAssets/SerializableBackground.cs](UndertaleModLib/Project/SerializableAssets/SerializableBackground.cs)
- [UndertaleModLib/Project/SerializableAssets/SerializableShader.cs](UndertaleModLib/Project/SerializableAssets/SerializableShader.cs)
- [UndertaleModLib/Project/SerializableAssets/SerializableSprite.cs](UndertaleModLib/Project/SerializableAssets/SerializableSprite.cs)
- [UndertaleModLib/UndertaleModLib.csproj](UndertaleModLib/UndertaleModLib.csproj)
- [UndertaleModTool/Properties/AssemblyInfo.cs](UndertaleModTool/Properties/AssemblyInfo.cs)
- [UndertaleModTool/Scripts/Resource Importers/ImportShaders.csx](UndertaleModTool/Scripts/Resource Importers/ImportShaders.csx)
- [UndertaleModTool/UndertaleModTool.csproj](UndertaleModTool/UndertaleModTool.csproj)

</details>



The Project System in UndertaleModTool provides a workflow for managing game modifications as structured projects rather than direct data file edits. It centers around the `ProjectContext` class, which manages the lifecycle of tracking, exporting, and re-importing assets using serializable representations. This system allows for incremental saves, version-control-friendly asset formats, and automated rebuilding of GameMaker data files.

## Project Architecture

The system bridges the gap between the raw `UndertaleData` model (optimized for binary I/O) and a filesystem-friendly structure. Assets are converted into "Serializable" variants that store metadata in JSON and raw data (like PNGs for sprites or TXT for GML) in accompanying files.

### Core Components Diagram
This diagram illustrates the relationship between the core library entities and the project-specific serialization entities.

**Project Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Game Project"]
        B["Asset Metadata"]
        C["Texture Data"]
        D["Source Code"]
    end

    subgraph "Code Entity Space (UndertaleModLib.Project)"
        A1["ProjectContext"]
        B1["ISerializableProjectAsset"]
        C1["ISerializableTextureProjectAsset"]
        D1["SerializableCode / SerializableScript"]
        
        A1 --> B1
        B1 --> D1
        B1 -.-> C1
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    style A1 stroke-width:2px
    style B1 stroke-width:2px
```
**Sources:** [UndertaleModLib/Project/ISerializableProjectAsset.cs:24-67](), [UndertaleModLib/Project/SerializableAssets/SerializableSprite.cs:15-18]()

## Serializable Asset Representations

Every major GameMaker asset type has a corresponding class implementing `ISerializableProjectAsset`. These classes are responsible for "Populating" themselves from the live `UndertaleData` and "Importing" themselves back into it.

| Asset Type | Serializable Class | External Files |
| :--- | :--- | :--- |
| **Sprite** | `SerializableSprite` | `.json` (metadata), `.png` (frames), `.png` (masks) |
| **Background** | `SerializableBackground` | `.json` (metadata), `.png` (texture) |
| **Shader** | `SerializableShader` | `.json` (metadata), `.txt` (GLSL/HLSL), `.bin` (PSSL/Cg) |
| **Code** | `SerializableCode` | `.json` (metadata), `.gml` (decompiled code) |
| **Sound** | `SerializableSound` | `.json` (metadata), `.wav`/`.ogg` (audio) |

### Implementation Detail: Shaders
Shaders are a prime example of the multi-file serialization strategy. While the `SerializableShader` class holds the `ShaderType` and `VertexShaderAttributes` in JSON, the actual source code for various platforms is stored in individual text and binary files to remain human-readable and editable.

**Sources:** [UndertaleModLib/Project/SerializableAssets/SerializableShader.cs:14-40](), [UndertaleModLib/Project/SerializableAssets/SerializableShader.cs:104-118]()

## Data Flow: Export and Import

The project system follows a specific lifecycle to ensure data integrity, especially when dealing with complex assets like textures that require repacking.

### Project Build Workflow
```mermaid
sequenceDiagram
    participant CLI as UndertaleModCli
    participant PC as ProjectContext
    participant SA as ISerializableProjectAsset
    participant TP as TextureGroupPacker
    participant UD as UndertaleData

    CLI->>PC: LoadProject(projectFile)
    PC->>SA: PreImport(projectContext)
    Note over SA,UD: Locates or creates blank assets in UndertaleData
    
    PC->>TP: new TextureGroupPacker()
    loop For each Texture Asset
        PC->>SA: ImportTextures(projectContext, TP)
        SA->>TP: AddTexture(imagePath)
    end
    TP->>TP: Pack()
    
    loop For each Asset
        PC->>SA: Import(projectContext)
        SA->>UD: Apply metadata and reference packed textures
    end
    
    CLI->>UD: Save(destinationPath)
```
**Sources:** [UndertaleModLib/Project/ISerializableProjectAsset.cs:55-67](), [UndertaleModLib/Project/SerializableAssets/SerializableBackground.cs:161-193](), [UndertaleModCli/CommandOptions/ProjectBuildOptions.cs:8-29]()

### Key Functions
- **`PreImport(ProjectContext)`**: This step is critical for resolving dependencies. It checks if an asset with the same `DataName` already exists in the `UndertaleData`. If not, it creates a placeholder to ensure pointers can be established before the full data is populated.
  - *Source:* [UndertaleModLib/Project/SerializableAssets/SerializableShader.cs:122-138]()
- **`ImportTextures(ProjectContext, TextureGroupPacker)`**: Used by assets implementing `ISerializableTextureProjectAsset`. It registers the asset's raw images into the packer. The packer then generates new texture pages, and the asset's `Import` method later retrieves the resulting `UndertaleTexturePageItem`.
  - *Source:* [UndertaleModLib/Project/SerializableAssets/SerializableBackground.cs:196-210]()
- **`MarkAssetForExport(UndertaleObject)`**: A method in `ProjectContext` (often called by scripts) that flags a specific resource to be included in the project export.
  - *Source:* [UndertaleModTool/Scripts/Resource Importers/ImportShaders.csx:120-120]()

## Project JSON Format

The project is defined by a master JSON file (usually `project.json`) that lists the versioning info and the paths to all serialized assets. Individual assets are stored in subdirectories based on their type (e.g., `/sprites/`, `/code/`).

### Asset Type Mapping
The system uses `SerializableAssetType` to determine directory structures:
- `ToFilesystemNameSingular()`: Used for individual file naming (e.g., "object", "sprite").
- `ToFilesystemNamePlural()`: Used for directory naming (e.g., "objects", "sprites").

**Sources:** [UndertaleModLib/Project/ISerializableProjectAsset.cs:85-172]()

## Integration with CLI and Scripts

The project system is exposed via the `UndertaleModCli` through the `ProjectBuildOptions`. This allows users to automate the "Source + Project = Destination" workflow.

Scripts can also interact with the project system. For example, `ImportShaders.csx` uses the project system to mark modified shaders for export, ensuring that if a user is working within a project context, their changes are tracked correctly.

**Sources:** [UndertaleModCli/CommandOptions/ProjectBuildOptions.cs:8-29](), [UndertaleModTool/Scripts/Resource Importers/ImportShaders.csx:11-28]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UndertaleModCli/Program.UMTLibInherited.cs](UndertaleModCli/Program.UMTLibInherited.cs)
- [UndertaleModCli/Program.cs](UndertaleModCli/Program.cs)
- [UndertaleModLib/Scripting/IScriptInterface.cs](UndertaleModLib/Scripting/IScriptInterface.cs)
- [UndertaleModTests/GameScriptTests.cs](UndertaleModTests/GameScriptTests.cs)
- [UndertaleModTool/MainWindow.xaml](UndertaleModTool/MainWindow.xaml)
- [UndertaleModTool/MainWindow.xaml.cs](UndertaleModTool/MainWindow.xaml.cs)
- [UndertaleModTool/ScriptingFunctions.cs](UndertaleModTool/ScriptingFunctions.cs)

</details>



This document covers the different user interfaces through which users can interact with the UndertaleModTool system. It focuses on the graphical user interface (GUI) application and command-line interface (CLI), along with their shared programming interfaces for scripting and automation.

For information about the underlying data processing and file format handling that these interfaces operate on, see [Core Architecture](#2).

## Overview

UndertaleModTool provides two primary user interfaces:

- **Main GUI Application** (`UndertaleModTool`) - A WPF-based Windows application providing visual editing capabilities.
- **Command Line Interface** (`UndertaleModCli`) - A cross-platform console application for batch processing and automation.

Both interfaces implement the `IScriptInterface` contract, enabling them to execute the same C# scripts for GameMaker data manipulation.

## Interface Architecture

The following diagram illustrates how the different UI implementations relate to the core scripting interface and the underlying data model.

```mermaid
graph TB
    subgraph "User_Interface_Layer"
        GUI["MainWindow<br/>(WPF Application)"]
        CLI["Program<br/>(Console Application)"]
    end
    
    subgraph "Shared_Interface_Contract"
        IScriptInterface["IScriptInterface<br/>Scripting API"]
    end
    
    subgraph "GUI_Components"
        TabController["Tab Management"]
        DataEditor["Content Editors"]
        ResourceTree["Resource Navigation"]
        MenuSystem["Menu & Commands"]
    end
    
    subgraph "CLI_Components"
        CommandParser["Command Parser"]
        InteractiveMenu["Interactive Menu"]
        BatchProcessor["Batch Operations"]
    end
    
    subgraph "Core_Data_Layer"
        UndertaleData["UndertaleData<br/>Game Data Model"]
        ScriptEngine["C# Script Engine"]
    end
    
    GUI -- "implements" --> IScriptInterface
    CLI -- "implements" --> IScriptInterface
    
    GUI --> TabController
    GUI --> DataEditor
    GUI --> ResourceTree
    GUI --> MenuSystem
    
    CLI --> CommandParser
    CLI --> InteractiveMenu
    CLI --> BatchProcessor
    
    IScriptInterface --> UndertaleData
    IScriptInterface --> ScriptEngine
```

Sources: [UndertaleModTool/MainWindow.xaml.cs:57-58](), [UndertaleModCli/Program.cs:30-31](), [UndertaleModLib/Scripting/IScriptInterface.cs:64-65]()

## Main GUI Application

The GUI application is built using WPF and provides a comprehensive visual interface for editing GameMaker data files. The main window (`MainWindow`) serves as the central orchestrator for all user interactions, managing the lifecycle of loaded data and coordinating between various specialized editors.

### Window Structure and Components

The `MainWindow` uses a tabbed interface to allow multiple assets to be edited simultaneously. It features a searchable resource tree for navigation and a dynamic content area that swaps templates based on the selected asset type.

```mermaid
graph TB
    MainWindow["MainWindow<br/>(UndertaleModTool.MainWindow)"]
    
    subgraph "Navigation_and_Content"
        MainTree["MainTree<br/>(TreeView)"]
        DataEditor["DataEditor<br/>(ContentControl)"]
        Tabs["Tabs<br/>(ObservableCollection&lt;Tab&gt;)"]
    end
    
    subgraph "Logic_and_State"
        Data["Data<br/>(UndertaleData)"]
        Project["Project<br/>(ProjectContext)"]
        Dispatcher["Dispatcher<br/>(UI Thread Sync)"]
    end

    MainWindow --> MainTree
    MainWindow --> DataEditor
    MainWindow --> Tabs
    MainWindow --> Data
    MainWindow --> Project
    MainWindow --> Dispatcher
```

For details on the GUI lifecycle, thread coordination, and dark mode integration, see [Main GUI Application](#3.1).

Sources: [UndertaleModTool/MainWindow.xaml.cs:65-84](), [UndertaleModTool/MainWindow.xaml.cs:136-136](), [UndertaleModTool/MainWindow.xaml:75-120]()

## Command Line Interface

The CLI application (`UndertaleModCli`) provides a robust environment for automation and batch processing. It supports a verb-based command structure using `System.CommandLine` and includes an interactive mode for terminal-based workflows.

### CLI Command Structure

The CLI is organized around specific commands that define the operation to be performed on the game data.

| Command | Purpose | Key Parameters |
|---------|---------|----------------|
| `new` | Generates a blank data file | `-o`, `--output`, `-f`, `--overwrite` |
| `load` | Loads a data file for modification | `-s`, `--scripts`, `-i`, `--interactive` |
| `dump` | Exports assets from a data file | (Handled via specific sub-options) |
| `replace` | Replaces assets in a data file | (Handled via specific sub-options) |

For details on the CLI verbs, piped input handling, and cross-platform support, see [Command Line Interface](#3.2).

Sources: [UndertaleModCli/Program.cs:139-188](), [UndertaleModCli/Program.cs:30-31]()

## Specialized Editors

The tool includes a wide array of specialized editing interfaces tailored to specific GameMaker asset types. These range from high-level GML code editors to visual room and sprite editors.

- **Code Editor**: Integrated via `AvalonEdit`, providing syntax highlighting and clickable references for GML.
- **Visual Editors**: Specialized UI for rooms, sprites, textures, and fonts (glyph rectangle editing).
- **Asset Editors**: Form-based editors for game objects, sounds, shaders, paths, and extensions.

For details on each specialized editor implementation, see [Specialized Editors](#3.3).

Sources: [UndertaleModTool/MainWindow.xaml.cs:158-170](), [UndertaleModTool/MainWindow.xaml:107-130]()

## Reference Finding and Navigation

To manage the complex relationships within GameMaker data, the UI provides tools for finding where assets are used and navigating between them.

- **Find References**: A system that maps resource types to their usage locations using `UndertaleResourceReferenceMap`.
- **Search In Code**: A specialized window for performing global text searches across all GML scripts and code blocks.
- **Clickable Navigation**: The ability to click on asset names within the code editor or reference results to jump directly to that asset's editor.

For details on the navigation logic and reference mapping, see [Reference Finding and Navigation](#3.4).

Sources: [UndertaleModTool/MainWindow.xaml.cs:72-82](), [UndertaleModTool/MainWindow.xaml:51-56]()

## Shared Interface Contract (`IScriptInterface`)

Both the GUI and CLI implement the `IScriptInterface`. This shared contract ensures that scripts written for the tool can function regardless of the host environment.

```mermaid
classDiagram
    class IScriptInterface {
        <<interface>>
        +UndertaleData Data
        +ProjectContext Project
        +string FilePath
        +object Selected
        +Action~Action~ MainThreadAction
        +ScriptMessage(string message)
        +ScriptQuestion(string message) bool
        +RunUMTScript(string path) bool
    }
    class MainWindow {
        +RunScript(string path) Task
        +Dispatcher Dispatcher
    }
    class Program {
        +RunCSharpFile(string path)
        +bool IsInteractive
    }
    IScriptInterface <|.. MainWindow
    IScriptInterface <|.. Program
```

Sources: [UndertaleModLib/Scripting/IScriptInterface.cs:64-137](), [UndertaleModTool/MainWindow.xaml.cs:57-58](), [UndertaleModCli/Program.UMTLibInherited.cs:25-30]()

---

# Page: Main GUI Application

# Main GUI Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UndertaleModTool/Controls/ResourceListTreeViewItem.xaml](UndertaleModTool/Controls/ResourceListTreeViewItem.xaml)
- [UndertaleModTool/Controls/ResourceListTreeViewItem.xaml.cs](UndertaleModTool/Controls/ResourceListTreeViewItem.xaml.cs)
- [UndertaleModTool/Editors/UndertaleCodeEditor.xaml](UndertaleModTool/Editors/UndertaleCodeEditor.xaml)
- [UndertaleModTool/FileAssociations.cs](UndertaleModTool/FileAssociations.cs)
- [UndertaleModTool/MainWindow.xaml](UndertaleModTool/MainWindow.xaml)
- [UndertaleModTool/MainWindow.xaml.cs](UndertaleModTool/MainWindow.xaml.cs)
- [UndertaleModTool/NullConditionalDataTemplateSelector.cs](UndertaleModTool/NullConditionalDataTemplateSelector.cs)
- [UndertaleModTool/Program.cs](UndertaleModTool/Program.cs)
- [UndertaleModTool/Resources/GML.xshd](UndertaleModTool/Resources/GML.xshd)
- [UndertaleModTool/Resources/VMASM.xshd](UndertaleModTool/Resources/VMASM.xshd)
- [UndertaleModTool/Tab.cs](UndertaleModTool/Tab.cs)
- [UndertaleModTool/WindowExtensions.cs](UndertaleModTool/WindowExtensions.cs)
- [UndertaleModTool/Windows/DebugDataDialog.xaml](UndertaleModTool/Windows/DebugDataDialog.xaml)
- [UndertaleModTool/Windows/DebugDataDialog.xaml.cs](UndertaleModTool/Windows/DebugDataDialog.xaml.cs)
- [UndertaleModTool/Windows/LoaderDialog.xaml](UndertaleModTool/Windows/LoaderDialog.xaml)
- [UndertaleModTool/Windows/LoaderDialog.xaml.cs](UndertaleModTool/Windows/LoaderDialog.xaml.cs)
- [UndertaleModTool/Windows/RuntimePicker.xaml](UndertaleModTool/Windows/RuntimePicker.xaml)
- [UndertaleModTool/Windows/StringUpdateWindow.xaml](UndertaleModTool/Windows/StringUpdateWindow.xaml)
- [UndertaleModTool/Windows/StringUpdateWindow.xaml.cs](UndertaleModTool/Windows/StringUpdateWindow.xaml.cs)
- [UndertaleModTool/Windows/TextInputDialog.xaml](UndertaleModTool/Windows/TextInputDialog.xaml)
- [UndertaleModTool/Windows/TextInputDialog.xaml.cs](UndertaleModTool/Windows/TextInputDialog.xaml.cs)
- [UndertaleModTool/app.manifest](UndertaleModTool/app.manifest)

</details>



This document covers the primary WPF-based graphical user interface of UndertaleModTool, including the main window architecture, tab management system, data binding components, UI thread coordination, and integration with the core data processing pipeline.

## Main Window Architecture

The `MainWindow` class serves as the primary application window. It implements `INotifyPropertyChanged` for UI data binding and `IScriptInterface` to provide a bridge between the GUI host and the C# scripting environment.

```mermaid
graph TB
    MainWindow["MainWindow<br/>(MainWindow.xaml.cs)"]
    INotifyPropertyChanged["INotifyPropertyChanged<br/>Interface"]
    IScriptInterface["IScriptInterface<br/>Interface"]
    
    MainWindow --> INotifyPropertyChanged
    MainWindow --> IScriptInterface
    
    subgraph "Core Properties"
        Data["Data<br/>(UndertaleData)"]
        FilePath["FilePath<br/>(string)"]
        Project["Project<br/>(ProjectContext)"]
        Tabs["Tabs<br/>(ObservableCollection&lt;Tab&gt;)"]
        CurrentTab["CurrentTab<br/>(Tab)"]
        Selected["Selected<br/>(object)"]
    end
    
    subgraph "UI Thread Coordination"
        Dispatcher["Dispatcher<br/>(System.Windows.Threading)"]
        MainThreadAction["MainThreadAction<br/>(Action&lt;Action&gt;)"]
    end
    
    MainWindow --> Data
    MainWindow --> Tabs
    MainWindow --> CurrentTab
    MainWindow --> Project
    MainWindow --> MainThreadAction
    MainThreadAction --> Dispatcher
```

Sources: [UndertaleModTool/MainWindow.xaml.cs:57-106](), [UndertaleModTool/MainWindow.xaml.cs:136-136]()

## Window Layout and Command System

The main window uses a `DockPanel` layout. The top section contains a standard menu and a toolbar with navigation buttons. Keyboard shortcuts are handled via WPF `CommandBindings` and `InputBindings`.

| Command | Gesture | Functionality |
| :--- | :--- | :--- |
| `Open` | `Ctrl+O` | Opens a GameMaker data file (`.win`, `.unx`, `.ios`, `.droid`, `data.win`). |
| `Save` | `Ctrl+S` | Saves the current `UndertaleData` to disk. |
| `CloseTabCommand` | `Ctrl+W` | Closes the active editor tab. |
| `SearchInCodeCommand`| `Ctrl+Shift+F` | Opens the global search window for GML code. |
| `Print` | `F5` | Executes a "Temp Run" of the game. |
| `NewProjectCommand` | `Ctrl+N` (Context) | Initializes a new `ProjectContext` for modding. |

Sources: [UndertaleModTool/MainWindow.xaml:33-74](), [UndertaleModTool/MainWindow.xaml.cs:72-82]()

## Tabbed Editing and DataTemplate Dispatch

The application uses a `TabControl` to allow simultaneous editing of multiple assets. Each `Tab` object maintains its own navigation history. The central editing area, `DataEditor` (a `ContentControl`), uses a `DataTemplate` dispatch system to load the correct editor based on the object type.

```mermaid
graph TB
    subgraph "Tab System (Tab.cs)"
        TabObj["Tab Object"]
        History["History<br/>(ObservableCollection&lt;object&gt;)"]
        CurrentObject["CurrentObject<br/>(object)"]
    end

    subgraph "UI Dispatch (MainWindow.xaml)"
        DataEditor["DataEditor<br/>(ContentControl)"]
        TemplateSelector["DataTemplate Selection"]
    end

    subgraph "Specialized Editors"
        CodeEditor["UndertaleCodeEditor"]
        SpriteEditor["UndertaleSpriteEditor"]
        RoomEditor["UndertaleRoomEditor"]
    end

    TabObj --> History
    TabObj --> CurrentObject
    CurrentObject -- "Triggers" --> DataEditor
    DataEditor -- "Type-based Dispatch" --> TemplateSelector
    TemplateSelector --> CodeEditor
    TemplateSelector --> SpriteEditor
    TemplateSelector --> RoomEditor
```

Sources: [UndertaleModTool/Tab.cs:25-75](), [UndertaleModTool/MainWindow.xaml:495-505](), [UndertaleModTool/MainWindow.xaml.cs:84-94]()

## Asset Tree View and Filtering

The left-hand panel contains the `MainTree`, a `TreeView` that displays the hierarchy of the loaded `UndertaleData`. It uses a `ResourceTreeFilteredViewConverter` to filter assets in real-time based on the `SearchBox` text.

*   **Filtering**: The `FilteredViewConverter` takes the collection of assets and the search string to return a filtered `IEnumerable`.
*   **Context Menus**: Each `ResourceListTreeViewItem` provides a context menu for operations like "Find all references", "Delete", and "Open in new tab".
*   **Null Handling**: The `NullConditionalDataTemplateSelector` is used within the tree to display `(null)` placeholders for empty resource slots in the GameMaker lists.

Sources: [UndertaleModTool/MainWindow.xaml:25-25](), [UndertaleModTool/Controls/ResourceListTreeViewItem.xaml:17-41](), [UndertaleModTool/Controls/ResourceListTreeViewItem.xaml.cs:60-65]()

## Data Loading and Progress Lifecycle

Loading large game files is an asynchronous operation managed by the `LoaderDialog`. This dialog tracks progress and prevents the UI thread from freezing while the `UndertaleIO` system parses chunks.

```mermaid
sequenceDiagram
    participant MW as MainWindow
    participant LD as LoaderDialog
    participant UIO as UndertaleIO (Lib)
    
    MW->>LD: Create(Title, Message)
    MW->>MW: Start Task.Run(() => LoadFile(path))
    LD->>LD: ShowDialog()
    loop Reading Chunks
        UIO->>MW: Invoke FileMessageEvent(status)
        MW->>LD: ReportProgress(status)
        LD->>LD: Update UI (ProgressBar)
    end
    MW->>LD: TryClose()
    MW->>MW: Update UI with Data
```

Sources: [UndertaleModTool/Windows/LoaderDialog.xaml.cs:56-65](), [UndertaleModTool/Windows/LoaderDialog.xaml.cs:142-162](), [UndertaleModTool/MainWindow.xaml.cs:150-153]()

## UI Thread Coordination

Because many operations (loading, saving, decompiling, scripting) occur on background threads to keep the GUI responsive, the `MainWindow` provides a `MainThreadAction` helper. This uses the WPF `Dispatcher` to marshal calls back to the UI thread when UI updates are required.

Sources: [UndertaleModTool/MainWindow.xaml.cs:136-136]()

## Dark Mode Integration

The application features a custom dark theme. This is implemented by overriding system colors within the application's resource dictionary. The `MainWindow` also uses P/Invoke to set the Windows title bar to a dark color for a seamless look.

*   **Implementation**: Dynamic resource keys like `SystemColors.WindowBrushKey` are mapped to dark hex values (e.g., `#202020`).
*   **Code Editor**: AvalonEdit integration uses `GML.xshd` and `VMASM.xshd` syntax highlighting definitions tailored for the dark theme.

Sources: [UndertaleModTool/MainWindow.xaml.cs:212-229](), [UndertaleModTool/Resources/GML.xshd:3-8](), [UndertaleModTool/Resources/VMASM.xshd:3-11]()

## Auto-Update Mechanism

The GUI includes an update checker that runs asynchronously. It typically checks a remote manifest (like GitHub releases or a nightly build link) to compare versions and prompts the user to download the `UndertaleModToolUpdater` if a newer version is available.

Sources: [UndertaleModTool/MainWindow.xaml.cs:151-153]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UndertaleModCli/CommandOptions/DumpOptions.cs](UndertaleModCli/CommandOptions/DumpOptions.cs)
- [UndertaleModCli/CommandOptions/InfoOptions.cs](UndertaleModCli/CommandOptions/InfoOptions.cs)
- [UndertaleModCli/CommandOptions/LoadOptions.cs](UndertaleModCli/CommandOptions/LoadOptions.cs)
- [UndertaleModCli/CommandOptions/NewOptions.cs](UndertaleModCli/CommandOptions/NewOptions.cs)
- [UndertaleModCli/CommandOptions/ProjectBuildOptions.cs](UndertaleModCli/CommandOptions/ProjectBuildOptions.cs)
- [UndertaleModCli/CommandOptions/ReplaceOptions.cs](UndertaleModCli/CommandOptions/ReplaceOptions.cs)
- [UndertaleModCli/Program.UMTLibInherited.cs](UndertaleModCli/Program.UMTLibInherited.cs)
- [UndertaleModCli/Program.cs](UndertaleModCli/Program.cs)
- [UndertaleModLib/Scripting/IScriptInterface.cs](UndertaleModLib/Scripting/IScriptInterface.cs)
- [UndertaleModTests/GameScriptTests.cs](UndertaleModTests/GameScriptTests.cs)
- [UndertaleModTool/ScriptingFunctions.cs](UndertaleModTool/ScriptingFunctions.cs)

</details>



This document covers the command-line interface application (`UndertaleModCli`) that provides batch processing and automation capabilities for GameMaker Studio data file manipulation. The CLI offers the same core functionality as the GUI application but optimized for headless operation, scripting automation, and integration into build pipelines.

For information about the graphical user interface, see [Main GUI Application](#3.1). For details about the underlying scripting framework that both interfaces share, see [Scripting System](#4.1).

## Architecture Overview

The CLI application is built as a separate executable that leverages the same core `UndertaleModLib` library used by the GUI application. It implements the `IScriptInterface` to maintain compatibility with existing automation scripts while providing command-line specific adaptations.

### CLI System Architecture

```mermaid
graph TB
    subgraph "CLI Application"
        MainEntry["Program.Main()"]
        CommandParser["System.CommandLine Parser"]
        CommandHandlers["Command Handlers"]
        InteractiveMenu["Interactive Menu"]
    end
    
    subgraph "Core Integration"
        IScriptInterface["IScriptInterface Implementation"]
        ScriptEngine["C# Script Engine"]
        ProgressTracking["Progress Tracking"]
    end
    
    subgraph "UndertaleModLib Core"
        DataModels["UndertaleData Models"]
        FileIO["File I/O System"]
        Decompiler["GML Decompiler"]
        Compiler["GML Compiler"]
    end
    
    subgraph "Input/Output"
        DataFiles["GameMaker Data Files"]
        Scripts["C# Script Files (.csx)"]
        ExportedAssets["Exported Assets"]
        ConsoleOutput["Console Output"]
    end
    
    MainEntry --> CommandParser
    CommandParser --> CommandHandlers
    CommandHandlers --> IScriptInterface
    CommandHandlers --> InteractiveMenu
    
    IScriptInterface --> ScriptEngine
    IScriptInterface --> ProgressTracking
    IScriptInterface --> DataModels
    
    ScriptEngine --> Scripts
    DataModels --> FileIO
    DataModels --> Decompiler
    DataModels --> Compiler
    
    FileIO --> DataFiles
    CommandHandlers --> ExportedAssets
    ProgressTracking --> ConsoleOutput
```

Sources: [UndertaleModCli/Program.cs:111-170](), [UndertaleModCli/Program.UMTLibInherited.cs:25-68]()

## Command Structure

The CLI provides primary commands implemented using the `System.CommandLine` library. Each command follows a consistent pattern with options for verbosity, input/output paths, and command-specific parameters.

### Command Implementation Flow

```mermaid
graph LR
    subgraph "Entry Point"
        MainMethod["Program.Main(string[] args)"]
        RootCommand["RootCommand"]
    end
    
    subgraph "Command Definitions"
        NewCommand["new Command"]
        LoadCommand["load Command"] 
        InfoCommand["info Command"]
        DumpCommand["dump Command"]
        ReplaceCommand["replace Command"]
        ProjectCommand["project Command"]
    end
    
    subgraph "Command Handlers"
        NewHandler["Program.New(NewOptions)"]
        LoadHandler["Program.Load(LoadOptions)"]
        InfoHandler["Program.Info(InfoOptions)"]
        DumpHandler["Program.Dump(DumpOptions)"]
        ReplaceHandler["Program.Replace(ReplaceOptions)"]
        ProjectHandler["Program.Project(ProjectOptions)"]
    end
    
    subgraph "Program Instances"
        ProgramInstance["Program(FileInfo, bool, ...)"]
        DataProcessing["Data Processing Methods"]
    end
    
    MainMethod --> RootCommand
    RootCommand --> NewCommand
    RootCommand --> LoadCommand
    RootCommand --> InfoCommand
    RootCommand --> DumpCommand
    RootCommand --> ReplaceCommand
    RootCommand --> ProjectCommand
    
    NewCommand --> NewHandler
    LoadCommand --> LoadHandler
    InfoCommand --> InfoHandler
    DumpCommand --> DumpHandler
    ReplaceCommand --> ReplaceHandler
    
    LoadHandler --> ProgramInstance
    InfoHandler --> ProgramInstance
    DumpHandler --> ProgramInstance
    ReplaceHandler --> ProgramInstance
    
    ProgramInstance --> DataProcessing
```

Sources: [UndertaleModCli/Program.cs:111-209](), [UndertaleModCli/Program.cs:224-468]()

### Command Reference Table

| Command | Purpose | Key Options | Option Class |
|---------|---------|-------------|--------------|
| `new` | Create blank data file | `--output`, `--overwrite`, `--stdout` | `NewOptions` |
| `load` | Load and process data file | `--scripts`, `--output`, `--line`, `--interactive` | `LoadOptions` |
| `info` | Display data file information | `--verbose` | `InfoOptions` |
| `dump` | Extract assets from data file | `--code`, `--strings`, `--textures`, `--output` | `DumpOptions` |
| `replace` | Replace assets in data file | `--code`, `--textures`, `--output` | `ReplaceOptions` |
| `project` | Manage mod projects | `build`, `create` | `ProjectBuildOptions` |

Sources: [UndertaleModCli/Program.cs:139-209](), [UndertaleModCli/CommandOptions/DumpOptions.cs:8-44](), [UndertaleModCli/CommandOptions/ProjectBuildOptions.cs:8-29]()

## Script Execution System

The CLI implements the `IScriptInterface` to provide full compatibility with UndertaleModTool's C# scripting system. This allows the same automation scripts to run in both GUI and CLI environments with appropriate adaptations for console output and piped input.

### Piped Input Handling
The CLI includes a specific mechanism for handling redirected input (pipes). It buffers `Console.ReadLine()` into a `_pipedInputBuffer` queue. This allows scripts to consume piped data before the program falls back to interactive terminal input [UndertaleModCli/Program.cs:122-130]().

### Script Integration Architecture

```mermaid
graph TB
    subgraph "Script Execution Layer"
        CSharpScript["CSharpScript.EvaluateAsync()"]
        CliScriptOptions["Program.CliScriptOptions"]
        IScriptInterface["Program : IScriptInterface"]
    end
    
    subgraph "CLI Adaptations"
        ConsoleOutput["Console.WriteLine / Error"]
        ReadLineWithFallback["ReadLineWithFallback()"]
        ProgressDisplay["Text Progress Display"]
        PipedBuffer["_pipedInputBuffer"]
    end
    
    subgraph "Shared Interface Methods"
        ScriptMessage["ScriptMessage()"]
        ScriptQuestion["ScriptQuestion()"]
        SimpleTextInput["SimpleTextInput()"]
        UpdateProgressBar["UpdateProgressBar()"]
    end
    
    CSharpScript --> IScriptInterface
    IScriptInterface --> ScriptMessage
    IScriptInterface --> ScriptQuestion
    IScriptInterface --> SimpleTextInput
    IScriptInterface --> UpdateProgressBar
    
    ScriptQuestion --> ReadLineWithFallback
    SimpleTextInput --> ReadLineWithFallback
    ReadLineWithFallback --> PipedBuffer
    ScriptMessage --> ConsoleOutput
```

Sources: [UndertaleModCli/Program.cs:97-102](), [UndertaleModCli/Program.UMTLibInherited.cs:88-145](), [UndertaleModCli/Program.UMTLibInherited.cs:247-261]()

## Interactive Mode

The CLI provides an interactive menu system accessible via the `--interactive` flag on the `load` command. This mode allows users to perform multiple operations on a loaded data file without reloading it between operations.

### Interactive Menu Options
When in interactive mode, the program enters a loop `RunInteractiveMenu()` [UndertaleModCli/Program.cs:473-568]().
1. **Run script**: Prompts for a `.csx` path and executes it via `RunCSharpFile`.
2. **Run C# string**: Executes an arbitrary line of code via `RunCSharpCode`.
3. **Save**: Overwrites the current file.
4. **Save to different place**: Prompts for a new path.
5. **Display quick info**: Shows chunk counts and version info via `CliQuickInfo`.
6. **Quit**: Exits the loop.

Sources: [UndertaleModCli/Program.cs:473-568]()

## Data Processing Workflows

### Dump Operation Workflow
The `Dump` command handles selective extraction of game assets. It supports a special constant `UMT_DUMP_ALL` [UndertaleModCli/Program.cs:68]() to export all items in a category.
- **Code**: Uses the decompiler to export GML.
- **Textures**: Exports embedded texture pages as PNG.
- **Strings**: Dumps the string table to a text file.
- **Sprites**: Exports sprite assets.

Sources: [UndertaleModCli/Program.cs:608-672](), [UndertaleModCli/CommandOptions/DumpOptions.cs:25-44]()

### Replace Operation Workflow
The `Replace` command allows for batch replacement of assets using equal-separated values (e.g., `entryname=filepath`).
- **Code Replacement**: Reads a GML file and compiles it into the `UndertaleCode` entry using `CodeImportGroup.Import` [UndertaleModCli/Program.cs:721-729]().
- **Texture Replacement**: Replaces the `ImageData` of an `UndertaleEmbeddedTexture` with the contents of a PNG file [UndertaleModCli/Program.cs:797-805]().

Sources: [UndertaleModCli/Program.cs:384-468](), [UndertaleModCli/Program.cs:675-834]()

## Progress Tracking and Error Handling

The CLI implements console-appropriate progress tracking by overriding `IScriptInterface` methods to write to the standard output streams.

### Console Implementation Details

| Method | CLI Implementation | File Reference |
|--------|--------------------|----------------|
| `ScriptMessage` | `Console.WriteLine(message)` | [UndertaleModCli/Program.UMTLibInherited.cs:88-92]() |
| `ScriptError` | Formatted `Console.Error` block | [UndertaleModCli/Program.UMTLibInherited.cs:131-145]() |
| `UpdateProgressBar` | Tracks `progressValue` and `maxValue` | [UndertaleModCli/Program.UMTLibInherited.cs:212-218]() |
| `ScriptQuestion` | `ReadLineWithFallback()` with Y/N validation | [UndertaleModCli/Program.UMTLibInherited.cs:110-128]() |
| `MainThreadAction` | Executes action immediately (synchronous) | [UndertaleModCli/Program.UMTLibInherited.cs:66-66]() |

Sources: [UndertaleModCli/Program.UMTLibInherited.cs:66-244]()

---

# Page: Specialized Editors

# Specialized Editors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UndertaleModLib/Decompiler/Assembler.cs](UndertaleModLib/Decompiler/Assembler.cs)
- [UndertaleModLib/Models/UndertaleAudioGroup.cs](UndertaleModLib/Models/UndertaleAudioGroup.cs)
- [UndertaleModLib/Models/UndertaleCode.cs](UndertaleModLib/Models/UndertaleCode.cs)
- [UndertaleModLib/Models/UndertaleExtension.cs](UndertaleModLib/Models/UndertaleExtension.cs)
- [UndertaleModLib/Models/UndertaleParticleSystem.cs](UndertaleModLib/Models/UndertaleParticleSystem.cs)
- [UndertaleModLib/Models/UndertaleShader.cs](UndertaleModLib/Models/UndertaleShader.cs)
- [UndertaleModLib/Models/UndertaleString.cs](UndertaleModLib/Models/UndertaleString.cs)
- [UndertaleModLib/Models/UndertaleUINode.cs](UndertaleModLib/Models/UndertaleUINode.cs)
- [UndertaleModTests/GameLoadingTests.cs](UndertaleModTests/GameLoadingTests.cs)
- [UndertaleModTool/App.xaml](UndertaleModTool/App.xaml)
- [UndertaleModTool/Controls/AudioFileReference.xaml](UndertaleModTool/Controls/AudioFileReference.xaml)
- [UndertaleModTool/Controls/AudioFileReference.xaml.cs](UndertaleModTool/Controls/AudioFileReference.xaml.cs)
- [UndertaleModTool/Controls/TransparencyGridBrush.xaml](UndertaleModTool/Controls/TransparencyGridBrush.xaml)
- [UndertaleModTool/Controls/UndertaleObjectReference.xaml](UndertaleModTool/Controls/UndertaleObjectReference.xaml)
- [UndertaleModTool/Controls/UndertaleObjectReference.xaml.cs](UndertaleModTool/Controls/UndertaleObjectReference.xaml.cs)
- [UndertaleModTool/Controls/UndertaleRoomRenderer.xaml](UndertaleModTool/Controls/UndertaleRoomRenderer.xaml)
- [UndertaleModTool/Controls/UndertaleRoomRenderer.xaml.cs](UndertaleModTool/Controls/UndertaleRoomRenderer.xaml.cs)
- [UndertaleModTool/Controls/UndertaleStringReference.xaml](UndertaleModTool/Controls/UndertaleStringReference.xaml)
- [UndertaleModTool/Controls/UndertaleStringReference.xaml.cs](UndertaleModTool/Controls/UndertaleStringReference.xaml.cs)
- [UndertaleModTool/Controls/UndertaleTexturePageItemDisplay.xaml](UndertaleModTool/Controls/UndertaleTexturePageItemDisplay.xaml)
- [UndertaleModTool/Controls/UndertaleTexturePageItemDisplay.xaml.cs](UndertaleModTool/Controls/UndertaleTexturePageItemDisplay.xaml.cs)
- [UndertaleModTool/Converters/EventNameConverter.cs](UndertaleModTool/Converters/EventNameConverter.cs)
- [UndertaleModTool/Converters/UndertaleCachedImageLoader.cs](UndertaleModTool/Converters/UndertaleCachedImageLoader.cs)
- [UndertaleModTool/Editors/UndertaleAudioGroupEditor.xaml](UndertaleModTool/Editors/UndertaleAudioGroupEditor.xaml)
- [UndertaleModTool/Editors/UndertaleBackgroundEditor.xaml.cs](UndertaleModTool/Editors/UndertaleBackgroundEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs](UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleCodeLocalsEditor.xaml](UndertaleModTool/Editors/UndertaleCodeLocalsEditor.xaml)
- [UndertaleModTool/Editors/UndertaleEmbeddedAudioEditor.xaml](UndertaleModTool/Editors/UndertaleEmbeddedAudioEditor.xaml)
- [UndertaleModTool/Editors/UndertaleEmbeddedAudioEditor.xaml.cs](UndertaleModTool/Editors/UndertaleEmbeddedAudioEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleExtensionEditor.xaml](UndertaleModTool/Editors/UndertaleExtensionEditor.xaml)
- [UndertaleModTool/Editors/UndertaleExtensionEditor.xaml.cs](UndertaleModTool/Editors/UndertaleExtensionEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleExtensionFileEditor.xaml](UndertaleModTool/Editors/UndertaleExtensionFileEditor.xaml)
- [UndertaleModTool/Editors/UndertaleExtensionFileEditor.xaml.cs](UndertaleModTool/Editors/UndertaleExtensionFileEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleExtensionFunctionEditor.xaml](UndertaleModTool/Editors/UndertaleExtensionFunctionEditor.xaml)
- [UndertaleModTool/Editors/UndertaleExtensionFunctionEditor.xaml.cs](UndertaleModTool/Editors/UndertaleExtensionFunctionEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleFontEditor/EditGlyphRectangleWindow.xaml](UndertaleModTool/Editors/UndertaleFontEditor/EditGlyphRectangleWindow.xaml)
- [UndertaleModTool/Editors/UndertaleFontEditor/EditGlyphRectangleWindow.xaml.cs](UndertaleModTool/Editors/UndertaleFontEditor/EditGlyphRectangleWindow.xaml.cs)
- [UndertaleModTool/Editors/UndertaleFontEditor/UndertaleFontEditor.xaml](UndertaleModTool/Editors/UndertaleFontEditor/UndertaleFontEditor.xaml)
- [UndertaleModTool/Editors/UndertaleFontEditor/UndertaleFontEditor.xaml.cs](UndertaleModTool/Editors/UndertaleFontEditor/UndertaleFontEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleGameObjectEditor.xaml](UndertaleModTool/Editors/UndertaleGameObjectEditor.xaml)
- [UndertaleModTool/Editors/UndertaleGameObjectEditor.xaml.cs](UndertaleModTool/Editors/UndertaleGameObjectEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleGeneralInfoEditor.xaml](UndertaleModTool/Editors/UndertaleGeneralInfoEditor.xaml)
- [UndertaleModTool/Editors/UndertaleGeneralInfoEditor.xaml.cs](UndertaleModTool/Editors/UndertaleGeneralInfoEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleGlobalInitEditor.xaml](UndertaleModTool/Editors/UndertaleGlobalInitEditor.xaml)
- [UndertaleModTool/Editors/UndertaleGlobalInitEditor.xaml.cs](UndertaleModTool/Editors/UndertaleGlobalInitEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleParticleSystemEditor.xaml](UndertaleModTool/Editors/UndertaleParticleSystemEditor.xaml)
- [UndertaleModTool/Editors/UndertaleParticleSystemEditor.xaml.cs](UndertaleModTool/Editors/UndertaleParticleSystemEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleParticleSystemEmitterEditor.xaml](UndertaleModTool/Editors/UndertaleParticleSystemEmitterEditor.xaml)
- [UndertaleModTool/Editors/UndertaleParticleSystemEmitterEditor.xaml.cs](UndertaleModTool/Editors/UndertaleParticleSystemEmitterEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertalePathEditor.xaml](UndertaleModTool/Editors/UndertalePathEditor.xaml)
- [UndertaleModTool/Editors/UndertalePathEditor.xaml.cs](UndertaleModTool/Editors/UndertalePathEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleRoomEditor/UndertaleRoomEditor.xaml](UndertaleModTool/Editors/UndertaleRoomEditor/UndertaleRoomEditor.xaml)
- [UndertaleModTool/Editors/UndertaleRoomEditor/UndertaleRoomEditor.xaml.cs](UndertaleModTool/Editors/UndertaleRoomEditor/UndertaleRoomEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleRoomEditor/UndertaleTileEditor.xaml](UndertaleModTool/Editors/UndertaleRoomEditor/UndertaleTileEditor.xaml)
- [UndertaleModTool/Editors/UndertaleRoomEditor/UndertaleTileEditor.xaml.cs](UndertaleModTool/Editors/UndertaleRoomEditor/UndertaleTileEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleScriptEditor.xaml](UndertaleModTool/Editors/UndertaleScriptEditor.xaml)
- [UndertaleModTool/Editors/UndertaleShaderEditor.xaml](UndertaleModTool/Editors/UndertaleShaderEditor.xaml)
- [UndertaleModTool/Editors/UndertaleShaderEditor.xaml.cs](UndertaleModTool/Editors/UndertaleShaderEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleSoundEditor.xaml](UndertaleModTool/Editors/UndertaleSoundEditor.xaml)
- [UndertaleModTool/Editors/UndertaleSoundEditor.xaml.cs](UndertaleModTool/Editors/UndertaleSoundEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleSpriteEditor.xaml](UndertaleModTool/Editors/UndertaleSpriteEditor.xaml)
- [UndertaleModTool/Editors/UndertaleSpriteEditor.xaml.cs](UndertaleModTool/Editors/UndertaleSpriteEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleTexturePageItemEditor.xaml](UndertaleModTool/Editors/UndertaleTexturePageItemEditor.xaml)
- [UndertaleModTool/Editors/UndertaleTexturePageItemEditor.xaml.cs](UndertaleModTool/Editors/UndertaleTexturePageItemEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleTimelineEditor.xaml](UndertaleModTool/Editors/UndertaleTimelineEditor.xaml)
- [UndertaleModTool/Editors/UndertaleTimelineEditor.xaml.cs](UndertaleModTool/Editors/UndertaleTimelineEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleVariableChunkEditor.xaml](UndertaleModTool/Editors/UndertaleVariableChunkEditor.xaml)
- [UndertaleModTool/Editors/UndertaleVariableEditor.xaml](UndertaleModTool/Editors/UndertaleVariableEditor.xaml)
- [UndertaleModTool/Scripts/Technical Scripts/13_To_14.csx](UndertaleModTool/Scripts/Technical Scripts/13_To_14.csx)
- [UndertaleModTool/Windows/RuntimePicker.xaml.cs](UndertaleModTool/Windows/RuntimePicker.xaml.cs)

</details>



This document covers the specialized editing interfaces for different asset types within UndertaleModTool. These editors provide tailored user interfaces for modifying specific game assets like code, rooms, sprites, fonts, and game objects.

## Architecture Overview

The specialized editors form a layer between the main application interface and the core data models, providing asset-specific editing capabilities. Most editors inherit from `DataUserControl`, which provides a standardized way to handle data context and asset update notifications.

```mermaid
graph TB
    subgraph "Main Application Layer"
        MainWindow["MainWindow"]
        TabSystem["Tab Management System"]
        DataEditor["DataEditor Container"]
    end
    
    subgraph "Specialized Editors"
        CodeEditor["UndertaleCodeEditor"]
        RoomEditor["UndertaleRoomEditor"]
        FontEditor["UndertaleFontEditor"] 
        SpriteEditor["UndertaleSpriteEditor"]
        GameObjectEditor["UndertaleGameObjectEditor"]
        ShaderEditor["UndertaleShaderEditor"]
    end
    
    subgraph "Supporting Components"
        DataUserControl["DataUserControl base class"]
        Converters["Value Converters"]
        ObjRef["UndertaleObjectReference"]
        ImageLoader["UndertaleCachedImageLoader"]
    end
    
    subgraph "Data Models"
        UndertaleCode["UndertaleCode"]
        UndertaleRoom["UndertaleRoom"]
        UndertaleFont["UndertaleFont"] 
        UndertaleSprite["UndertaleSprite"]
        UndertaleGameObject["UndertaleGameObject"]
        UndertaleShader["UndertaleShader"]
    end

    MainWindow --> TabSystem
    TabSystem --> DataEditor
    DataEditor --> CodeEditor
    DataEditor --> RoomEditor
    DataEditor --> FontEditor
    DataEditor --> SpriteEditor
    
    CodeEditor --> DataUserControl
    RoomEditor --> DataUserControl
    FontEditor --> DataUserControl
    
    CodeEditor --> UndertaleCode
    RoomEditor --> UndertaleRoom
    FontEditor --> UndertaleFont
    SpriteEditor --> UndertaleSprite
    GameObjectEditor --> UndertaleGameObject
    ShaderEditor --> UndertaleShader

    RoomEditor --> ImageLoader
    SpriteEditor --> ObjRef
```

Sources: [UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs:48](), [UndertaleModTool/Editors/UndertaleRoomEditor/UndertaleRoomEditor.xaml.cs:43](), [UndertaleModTool/Editors/UndertaleSpriteEditor.xaml.cs:20](), [UndertaleModTool/Editors/UndertaleGameObjectEditor.xaml.cs:25]()

## Code Editor

The `UndertaleCodeEditor` is the primary interface for modifying GML (GameMaker Language). It utilizes the **AvalonEdit** text editor component.

### Core Components
- **Syntax Highlighting**: Loads GML rules from `UndertaleModTool.Resources.GML.xshd` [UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs:100-104]().
- **Dual View**: Supports switching between **Decompiled** GML and **Disassembly** bytecode [UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs:81-87]().
- **Clickable References**: Implements `NumberGenerator` and `NameGenerator` to allow users to click on asset names or IDs in code to navigate to them [UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs:158-159]().

### Compilation Flow
When a user compiles code, the editor invokes the `Assembler` to convert assembly text back into bytecode instructions.

```mermaid
graph LR
    subgraph "Editor Interface"
        UI["AvalonEdit Text Area"]
        CompileCmd["Compile Command"]
    end

    subgraph "Assembly Logic"
        Asm["Assembler.AssembleOne"]
        Instr["UndertaleInstruction"]
        OpCodes["Opcode Enum"]
    end

    subgraph "Data Model"
        CodeModel["UndertaleCode"]
        Bytecode["Bytecode List"]
    end

    UI --> CompileCmd
    CompileCmd --> Asm
    Asm --> OpCodes
    OpCodes --> Instr
    Instr --> CodeModel
    CodeModel --> Bytecode
```

Sources: [UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs:70](), [UndertaleModLib/Decompiler/Assembler.cs:67-69](), [UndertaleModLib/Models/UndertaleCode.cs:19-59]()

## Room Editor

The `UndertaleRoomEditor` provides a visual canvas for designing levels.

- **Rendering**: Uses `UndertaleRoomRenderer` to draw layers, backgrounds, tiles, and objects [UndertaleModTool/Controls/UndertaleRoomRenderer.xaml:56-79]().
- **Image Caching**: Utilizes `UndertaleCachedImageLoader` to efficiently handle texture page items and tiles during room rendering [UndertaleModTool/Converters/UndertaleCachedImageLoader.cs:28-35]().
- **GMS1 vs GMS2**: Handles the structural differences between GMS1 (simple object lists) and GMS2 (layered architecture) [UndertaleModTool/Controls/UndertaleRoomRenderer.xaml:59-77]().
- **Export**: Can render the entire room canvas to a PNG file using `SaveImagePNG` [UndertaleModTool/Editors/UndertaleRoomEditor/UndertaleRoomEditor.xaml.cs:118-134]().

Sources: [UndertaleModTool/Editors/UndertaleRoomEditor/UndertaleRoomEditor.xaml.cs:43](), [UndertaleModTool/Controls/UndertaleRoomRenderer.xaml.cs:12]()

## Sprite Editor

The `UndertaleSpriteEditor` manages sprite properties, frames, and collision masks.

- **Frame Management**: Displays a list of `Textures` (texture page items) associated with the sprite [UndertaleModTool/Editors/UndertaleSpriteEditor.xaml:128-154]().
- **Spine Support**: Specialized handling for Spine-based skeletal animations, including exporting `.json` and `.atlas` files [UndertaleModTool/Editors/UndertaleSpriteEditor.xaml.cs:126-170]().
- **Collision Masks**: Manages the `Masks` list for per-frame collision data [UndertaleModTool/Editors/UndertaleSpriteEditor.xaml:175-208]().

Sources: [UndertaleModTool/Editors/UndertaleSpriteEditor.xaml.cs:20](), [UndertaleModTool/Editors/UndertaleSpriteEditor.xaml:10-57]()

## Font Editor

The `UndertaleFontEditor` handles font metadata and glyph rectangle mapping.

- **Glyph Editing**: Includes `EditGlyphRectangleWindow` for visually adjusting the bounding box of characters on a texture page [UndertaleModTool/Editors/UndertaleFontEditor/EditGlyphRectangleWindow.xaml.cs:21]().
- **Texture Preview**: Shows the font's texture page with glyph overlays to ensure alignment [UndertaleModTool/Editors/UndertaleFontEditor/UndertaleFontEditor.xaml.cs:24]().

Sources: [UndertaleModTool/Editors/UndertaleFontEditor/UndertaleFontEditor.xaml.cs:24](), [UndertaleModTool/Editors/UndertaleFontEditor/EditGlyphRectangleWindow.xaml.cs:21]()

## Shader Editor

The `UndertaleShaderEditor` allows editing of vertex and fragment shaders across multiple languages (GLSL, HLSL, PSSL).

- **Multi-Language Support**: Fields for `GLSL_ES`, `GLSL`, `HLSL9`, and raw shader data for `HLSL11`, `PSSL`, and `Cg` [UndertaleModLib/Models/UndertaleShader.cs:64-141]().
- **Attributes**: Manages `VertexShaderAttributes` which define the inputs to the vertex shader [UndertaleModLib/Models/UndertaleShader.cs:18-48]().

Sources: [UndertaleModLib/Models/UndertaleShader.cs:13](), [UndertaleModTool/Editors/UndertaleShaderEditor.xaml.cs:16]()

## Extension Editor

The `UndertaleExtensionEditor` manages external libraries (DLLs, JS, GML) integrated into the game.

- **File Structure**: Extensions contain multiple `UndertaleExtensionFile` objects [UndertaleModLib/Models/UndertaleExtension.cs:178-203]().
- **Function Mapping**: Each file defines functions with specific `Arguments` and `RetType` (Return Type) [UndertaleModLib/Models/UndertaleExtension.cs:95-125]().
- **Kind**: Supports various extension kinds including `Dll`, `GML`, and `Js` [UndertaleModLib/Models/UndertaleExtension.cs:8-30]().

Sources: [UndertaleModLib/Models/UndertaleExtension.cs:3](), [UndertaleModTool/Editors/UndertaleExtensionEditor.xaml.cs:17]()

## Particle System Editor

The `UndertaleParticleSystemEditor` manages the properties of GMS2.3+ particle systems.

- **Emitter Management**: Uses `UndertaleParticleSystemEmitterEditor` to configure individual emitters within a system [UndertaleModTool/Editors/UndertaleParticleSystemEmitterEditor.xaml.cs:16]().
- **Data Model**: Maps to `UndertaleParticleSystem`, which contains lists of emitters and their complex behavior properties [UndertaleModLib/Models/UndertaleParticleSystem.cs:11]().

Sources: [UndertaleModTool/Editors/UndertaleParticleSystemEditor.xaml.cs:17](), [UndertaleModLib/Models/UndertaleParticleSystem.cs:11]()

## Other Specialized Editors

| Editor | Asset Type | Key Functionality |
|--------|------------|-------------------|
| `UndertaleSoundEditor` | Sounds | Playback, volume/pitch settings, and file replacement [UndertaleModTool/Editors/UndertaleSoundEditor.xaml.cs:20](). |
| `UndertaleBackgroundEditor`| Backgrounds | Tiling properties and texture assignment [UndertaleModTool/Editors/UndertaleBackgroundEditor.xaml.cs:20](). |
| `UndertalePathEditor` | Paths | Editing of path points (x, y, speed) [UndertaleModTool/Editors/UndertalePathEditor.xaml.cs:18](). |
| `UndertaleGeneralInfoEditor`| General Info | Game version, metadata, and debug flags [UndertaleModTool/Editors/UndertaleGeneralInfoEditor.xaml:21-116](). |
| `UndertaleGameObjectEditor` | Objects | Managing events (Create, Step, Draw, etc.) and their code [UndertaleModTool/Editors/UndertaleGameObjectEditor.xaml.cs:25](). |

Sources: [UndertaleModTool/Editors/UndertaleSoundEditor.xaml.cs:20](), [UndertaleModTool/Editors/UndertaleBackgroundEditor.xaml.cs:20](), [UndertaleModTool/Editors/UndertalePathEditor.xaml.cs:18](), [UndertaleModTool/Editors/UndertaleGeneralInfoEditor.xaml:21](), [UndertaleModTool/Editors/UndertaleGameObjectEditor.xaml.cs:25]()

---

# Page: Reference Finding and Navigation

# Reference Finding and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UndertaleModTool/Controls/System/ContextMenuDark.cs](UndertaleModTool/Controls/System/ContextMenuDark.cs)
- [UndertaleModTool/Controls/System/MenuItemDark.cs](UndertaleModTool/Controls/System/MenuItemDark.cs)
- [UndertaleModTool/Scripts/Technical Scripts/FindUnusedStrings.csx](UndertaleModTool/Scripts/Technical Scripts/FindUnusedStrings.csx)
- [UndertaleModTool/Windows/ClickableTextOutput.xaml](UndertaleModTool/Windows/ClickableTextOutput.xaml)
- [UndertaleModTool/Windows/ClickableTextOutput.xaml.cs](UndertaleModTool/Windows/ClickableTextOutput.xaml.cs)
- [UndertaleModTool/Windows/FindReferencesTypesDialog/FindReferencesResults.xaml](UndertaleModTool/Windows/FindReferencesTypesDialog/FindReferencesResults.xaml)
- [UndertaleModTool/Windows/FindReferencesTypesDialog/FindReferencesResults.xaml.cs](UndertaleModTool/Windows/FindReferencesTypesDialog/FindReferencesResults.xaml.cs)
- [UndertaleModTool/Windows/FindReferencesTypesDialog/FindReferencesTypesDialog.xaml](UndertaleModTool/Windows/FindReferencesTypesDialog/FindReferencesTypesDialog.xaml)
- [UndertaleModTool/Windows/FindReferencesTypesDialog/FindReferencesTypesDialog.xaml.cs](UndertaleModTool/Windows/FindReferencesTypesDialog/FindReferencesTypesDialog.xaml.cs)
- [UndertaleModTool/Windows/FindReferencesTypesDialog/UndertaleResourceReferenceMap.cs](UndertaleModTool/Windows/FindReferencesTypesDialog/UndertaleResourceReferenceMap.cs)
- [UndertaleModTool/Windows/FindReferencesTypesDialog/UndertaleResourceReferenceMethodsMap.cs](UndertaleModTool/Windows/FindReferencesTypesDialog/UndertaleResourceReferenceMethodsMap.cs)
- [UndertaleModTool/Windows/GMLSettingsWindow.xaml](UndertaleModTool/Windows/GMLSettingsWindow.xaml)
- [UndertaleModTool/Windows/GMLSettingsWindow.xaml.cs](UndertaleModTool/Windows/GMLSettingsWindow.xaml.cs)
- [UndertaleModTool/Windows/SearchInCodeWindow.xaml](UndertaleModTool/Windows/SearchInCodeWindow.xaml)
- [UndertaleModTool/Windows/SearchInCodeWindow.xaml.cs](UndertaleModTool/Windows/SearchInCodeWindow.xaml.cs)
- [UndertaleModTool/Windows/TextInput.Designer.cs](UndertaleModTool/Windows/TextInput.Designer.cs)
- [UndertaleModTool/Windows/TextInput.cs](UndertaleModTool/Windows/TextInput.cs)
- [UndertaleModTool/Windows/TextInput.resx](UndertaleModTool/Windows/TextInput.resx)

</details>



This document covers UndertaleModTool's system for finding and navigating cross-references between game assets. The reference finding system allows users to discover which game assets reference a particular resource (e.g., which rooms use a specific sprite) and navigate between related assets. It also supports finding unreferenced assets and searching within code/assembly.

## Purpose and Architecture

The reference finding system provides bi-directional asset relationship discovery in GameMaker Studio data files. It handles version-specific differences in how assets reference each other and presents results through specialized dialogs and output windows.

```mermaid
graph TB
    subgraph "Reference Finding Core"
        UndertaleResourceReferenceMap["UndertaleResourceReferenceMap<br/>Type Mapping System"]
        UndertaleResourceReferenceMethodsMap["UndertaleResourceReferenceMethodsMap<br/>Search Implementation"]
        TypesForVersion["TypesForVersion<br/>Version-Specific Rules"]
        PredicateForVersion["PredicateForVersion<br/>Search Predicates"]
    end
    
    subgraph "User Interface"
        FindReferencesTypesDialog["FindReferencesTypesDialog<br/>Type Selection UI"]
        FindReferencesResults["FindReferencesResults<br/>Hierarchical Results UI"]
        SearchInCodeWindow["SearchInCodeWindow<br/>GML/Assembly Search"]
        ClickableTextOutput["ClickableTextOutput<br/>Code Result Navigation"]
    end
    
    subgraph "Data Sources"
        UndertaleData["UndertaleData<br/>Game Data Container"]
        GameAssets["Game Assets<br/>Sprites, Rooms, Code, etc."]
    end
    
    UndertaleResourceReferenceMap --> TypesForVersion
    UndertaleResourceReferenceMethodsMap --> PredicateForVersion
    UndertaleResourceReferenceMethodsMap --> UndertaleResourceReferenceMap
    
    FindReferencesTypesDialog --> UndertaleResourceReferenceMap
    FindReferencesTypesDialog --> FindReferencesResults
    SearchInCodeWindow --> ClickableTextOutput
    
    UndertaleResourceReferenceMethodsMap --> UndertaleData
    UndertaleData --> GameAssets
```

Sources: [UndertaleModTool/Windows/FindReferencesTypesDialog/UndertaleResourceReferenceMap.cs:17-19]() [UndertaleModTool/Windows/FindReferencesTypesDialog/UndertaleResourceReferenceMethodsMap.cs:40-41]() [UndertaleModTool/Windows/SearchInCodeWindow.xaml.cs:25-26]()

## Reference Type Mapping System

The reference mapping system defines which asset types can reference other types, with version-specific rules to handle differences across GameMaker Studio versions.

### Core Type Mapping

The `UndertaleResourceReferenceMap` class maintains mappings between source types and the types that can reference them via `typeMap`.

| Source Type | Referenced By (Example) | Version Introduced |
|-------------|---------------|---------|
| `UndertaleSprite` | `UndertaleGameObject`, `UndertaleRoom.Tile` | 1.0.0 |
| `UndertaleSprite` | `UndertaleRoom.SpriteInstance` | 2.0.0 |
| `UndertaleSprite` | `UndertaleParticleSystemEmitter` | 2023.2.0 |
| `UndertaleString` | `UndertaleCode`, `UndertaleVariable`, `UndertaleRoom` | 1.0.0 |
| `UndertaleEmbeddedTexture` | `UndertaleTexturePageItem` | 1.0.0 |

Sources: [UndertaleModTool/Windows/FindReferencesTypesDialog/UndertaleResourceReferenceMap.cs:19-60]() [UndertaleModTool/Windows/FindReferencesTypesDialog/UndertaleResourceReferenceMap.cs:142-171]()

### Version-Specific Rules

The system handles GameMaker version differences through `TypesForVersion` structures, which specify a `Version` and an optional `BeforeVersion` to define the validity range of a mapping.

Sources: [UndertaleModTool/Windows/FindReferencesTypesDialog/UndertaleResourceReferenceMap.cs:10-15]()

## Search Implementation

The `UndertaleResourceReferenceMethodsMap` class implements the actual reference searching logic using predicate functions.

### Predicate System

Each asset type has version-specific predicates defined in `PredicateForVersion`. For example, `UndertaleSprite` search logic changes significantly between GameMaker 1.x and 2.x due to the introduction of the Layer system.

```mermaid
graph TD
    subgraph "UndertaleResourceReferenceMethodsMap"
        GetRefs["GetReferencesOfObject()"]
        GetUnreferenced["GetUnreferencedObjects()"]
        PredMap["typeMap Dictionary"]
    end
    
    subgraph "Predicate Logic (Sprite Example)"
        V1["Version 1.0.0 Predicate:<br/>Check UndertaleGameObject.Sprite"]
        V2["Version 2.0.0 Predicate:<br/>Check Room Layers, Tiles, Sprites"]
    end
    
    GetRefs --> PredMap
    PredMap --> V1
    PredMap --> V2
```

Sources: [UndertaleModTool/Windows/FindReferencesTypesDialog/UndertaleResourceReferenceMethodsMap.cs:32-38]() [UndertaleModTool/Windows/FindReferencesTypesDialog/UndertaleResourceReferenceMethodsMap.cs:51-150]()

### Search Optimization

- **YYC Filtering**: The `HashSetTypesOverride` class prevents searching for code-related references in YYC (YoYo Compiler) games, as code data is not available in the same format.
- **Reference Caching**: Static dictionaries `stringReferences`, `funcReferences`, and `variReferences` are used to cache relationships within `UndertaleCode` entries to speed up repetitive lookups.

Sources: [UndertaleModTool/Windows/FindReferencesTypesDialog/UndertaleResourceReferenceMethodsMap.cs:15-30]() [UndertaleModTool/Windows/FindReferencesTypesDialog/UndertaleResourceReferenceMethodsMap.cs:44-46]()

## Code and Assembly Search

The `SearchInCodeWindow` provides a dedicated interface for full-text, regex, and assembly-level searching across the game's code assets.

### Search Logic and Execution

1.  **Validation**: Checks if a file is loaded and ensures the game is not YYC (which lacks searchable bytecode).
2.  **Configuration**: Supports `isCaseSensitive`, `isRegexSearch`, `isMultilineRegex`, and `isInAssembly`.
3.  **Filtering**: Users can filter the search to specific code entry names via `FilterByNameExpander`.
4.  **Parallel Execution**: Uses `Parallel.ForEach` to search through `UndertaleCode` entries efficiently.
5.  **Decompilation**: If searching high-level code (not assembly), it uses `GlobalDecompileContext` to decompile bytecode on-the-fly.

Sources: [UndertaleModTool/Windows/SearchInCodeWindow.xaml.cs:82-102]() [UndertaleModTool/Windows/SearchInCodeWindow.xaml.cs:110-163]() [UndertaleModTool/Windows/SearchInCodeWindow.xaml.cs:190-193]() [UndertaleModTool/Windows/SearchInCodeWindow.xaml.cs:222-225]()

### Results Display (`ClickableTextOutput`)

Search results from code are displayed in a `ClickableTextOutput` window, which uses a `FlowDocument` to render results.

- **Hyperlinks**: Each result includes a `Hyperlink` to the specific line number. Clicking this navigates the main editor to that code entry and line.
- **Performance Handling**: If the result count exceeds 10,000 lines, the window disables clickable hyperlinks to maintain UI responsiveness.
- **Context Menus**: Includes "Open in new tab" and "Copy all" functionality for research.

Sources: [UndertaleModTool/Windows/ClickableTextOutput.xaml.cs:138-141]() [UndertaleModTool/Windows/ClickableTextOutput.xaml.cs:148-166]() [UndertaleModTool/Windows/ClickableTextOutput.xaml:36-41]()

## User Interface Components

### FindReferencesResults

This window displays asset-to-asset references in a `TreeView`.

- **Templates**: Uses `HierarchicalDataTemplate` to differentiate between standard resources, strings, and child instances (like specific tiles in a room).
- **Filtering**: A `SearchBox` at the top allows real-time filtering of the results using a `FilteredViewConverter`.
- **Export**: The `ExportButton_Click` method generates a structured text report of all found references.

Sources: [UndertaleModTool/Windows/FindReferencesTypesDialog/FindReferencesResults.xaml.cs:107-155]() [UndertaleModTool/Windows/FindReferencesTypesDialog/FindReferencesResults.xaml.cs:158-168]() [UndertaleModTool/Windows/FindReferencesTypesDialog/FindReferencesResults.xaml:14-23]()

### GML Settings Window

Navigation and code display are influenced by the `GMLSettingsWindow`, which manages `DecompilerSettings`.

- **Formatting**: Controls `IndentStyle` (Spaces vs Tabs) and `IndentSize`.
- **Decompiler Behavior**: Toggles features like "Display hex for numbers" or "Decompile to a single file".

Sources: [UndertaleModTool/Windows/GMLSettingsWindow.xaml.cs:21-27]() [UndertaleModTool/Windows/GMLSettingsWindow.xaml.cs:49-64]()

### Text Input Utility

A common `TextInput` form is used for quick queries or name filters, supporting multiline input and dark mode integration.

Sources: [UndertaleModTool/Windows/TextInput.cs:71-81]() [UndertaleModTool/Windows/TextInput.cs:92-102]()

---

# Page: Development and Extension

# Development and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr_artifacts.yml](.github/workflows/pr_artifacts.yml)
- [.github/workflows/publish_cli.yml](.github/workflows/publish_cli.yml)
- [.github/workflows/publish_gui.yml](.github/workflows/publish_gui.yml)
- [.github/workflows/publish_gui_nightly.yml](.github/workflows/publish_gui_nightly.yml)
- [.github/workflows/publish_gui_release.yml](.github/workflows/publish_gui_release.yml)
- [.github/workflows/publish_pr.yml](.github/workflows/publish_pr.yml)
- [README.md](README.md)
- [SCRIPTS.md](SCRIPTS.md)
- [UndertaleModLib/GameSpecificData/README.txt](UndertaleModLib/GameSpecificData/README.txt)
- [UndertaleModLib/UndertaleModLib.csproj](UndertaleModLib/UndertaleModLib.csproj)
- [UndertaleModTool/Properties/AssemblyInfo.cs](UndertaleModTool/Properties/AssemblyInfo.cs)
- [UndertaleModTool/UndertaleModTool.csproj](UndertaleModTool/UndertaleModTool.csproj)

</details>



This section covers the infrastructure and mechanisms that enable developers to extend, configure, and work with the UndertaleModTool system. It documents the C# scripting framework, the configuration management system, game-specific data definitions, and the testing and build pipelines that support the project's evolution.

For details on the scripting framework, see [Scripting System](#4.1). For information on user preferences and game definitions, see [Settings and Configuration](#4.2). For the validation framework, see [Testing Infrastructure](#4.3). For the CI/CD pipeline, see [Build System and Distribution](#4.4).

## System Overview

The development and extension capabilities are built around several key subsystems that work together to provide a flexible platform for both end-user customization and developer contribution:

```mermaid
graph TB
    subgraph "Extension Infrastructure"
        [ScriptingSystem] -- "IScriptInterface" --> [RoslynCsx]
        [SettingsSystem] -- "JSON" --> [UserPrefs]
        [GameDataDefs] -- "JSON" --> [GameSpecificData]
    end
    
    subgraph "Core Library"
        [UndertaleModLib] -- "Models" --> [UndertaleData]
        [UndertaleModLib] -- "Extensions" --> [UndertaleDataExtensionMethods]
    end
    
    subgraph "Application Hosts"
        [UndertaleModToolGUI] -- "WPF" --> [SettingsWindow]
        [UndertaleModCli] -- "Console" --> [ScriptExecution]
    end
    
    subgraph "Quality & Distribution"
        [TestingFramework] -- "xUnit/MSTest" --> [Validation]
        [GitHubActions] -- "Workflows" --> [BuildArtifacts]
    end

    [ScriptingSystem] --> [UndertaleData]
    [UndertaleDataExtensionMethods] --> [UndertaleData]
    [SettingsSystem] --> [UndertaleModToolGUI]
    [GameSpecificData] --> [UndertaleModLib]
    [TestingFramework] --> [UndertaleModLib]
    [GitHubActions] --> [UndertaleModToolGUI]
```

Sources: [UndertaleModTool/UndertaleModTool.csproj:39-40](), [UndertaleModLib/UndertaleModLib.csproj:85-86](), [README.md:82-86]()

## Scripting System

The scripting framework allows users to automate complex operations using C# scripts (`.csx` files). These scripts are executed via Roslyn and interact with the game data through the `IScriptInterface` contract.

*   **Capabilities**: Scripts can export/import assets, modify GML code, and perform batch updates.
*   **Categories**: The tool bundles numerous scripts including Resource Exporters, Importers, Technical Scripts, and Utility Scripts.
*   **Notable Scripts**: `ImportGML.csx` for code injection and `NewTextureRepacker.csx` for texture optimization.

For details, see [Scripting System](#4.1).

Sources: [UndertaleModTool/UndertaleModTool.csproj:78-80](), [SCRIPTS.md:6-54](), [README.md:67-68]()

## Settings and Configuration

UndertaleModTool provides a robust configuration system for both the application behavior and the GML decompiler.

*   **Application Settings**: Managed via the `Settings` class and `SettingsWindow`, covering UI themes, file associations, and experimental features.
*   **Decompiler Settings**: The `GMLSettingsWindow` allows fine-tuning of code output, including indentation and formatting.
*   **Game-Specific Data**: JSON files located in `GameSpecificData` provide definitions for Undertale, Deltarune, and generic GameMaker games to improve the modding experience.

For details, see [Settings and Configuration](#4.2).

Sources: [UndertaleModLib/UndertaleModLib.csproj:38-45](), [UndertaleModLib/GameSpecificData/README.txt:1-6]()

## Testing Infrastructure

To ensure stability across various GameMaker versions, the project employs a multi-tiered testing strategy.

*   **UndertaleModLibTests**: Unit tests for the core models, including QOI converter tests and local game list validation.
*   **UndertaleModTests**: Integration tests that execute scripts against game data to verify modding workflows.
*   **Validation Tools**: Scripts like `CheckDecompiler.csx` are used to verify the accuracy of the GML deconstruction process.

For details, see [Testing Infrastructure](#4.3).

Sources: [UndertaleModLib/UndertaleModLib.csproj:88-90](), [SCRIPTS.md:129-130]()

## Build System and Distribution

The project uses GitHub Actions to automate the build and distribution process for Windows, Linux, and macOS.

```mermaid
graph LR
    subgraph "CI/CD Pipeline"
        [SourceCode] -- "Push/PR" --> [GitHubActions]
        [GitHubActions] -- "dotnet build" --> [BuildJobs]
        [BuildJobs] -- "dotnet publish" --> [Artifacts]
    end

    subgraph "Distribution Formats"
        [Artifacts] --> [GUISingleFile]
        [Artifacts] --> [GUINonSingleFile]
        [Artifacts] --> [CLICrossPlatform]
        [Artifacts] --> [NightlyLink]
    end

    [Artifacts] -- "Release" --> [Stable/Nightly]
```

*   **Build Matrix**: Workflows build for `win-x64`, `linux-x64`, and `osx-x64`.
*   **Publishing Modes**: Supports both `SingleFile` (embedded dependencies) and framework-dependent distributions.
*   **Nightly Releases**: Bleeding-edge builds are automatically published to the `nightly` tag.

For details, see [Build System and Distribution](#4.4).

Sources: [.github/workflows/publish_gui_nightly.yml:17-21](), [.github/workflows/publish_gui_nightly.yml:58-72](), [README.md:38-44]()

---

# Page: Scripting System

# Scripting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SCRIPTS.md](SCRIPTS.md)
- [UndertaleModCli/Program.UMTLibInherited.cs](UndertaleModCli/Program.UMTLibInherited.cs)
- [UndertaleModCli/Program.cs](UndertaleModCli/Program.cs)
- [UndertaleModLib/Compiler/BuiltinList.cs](UndertaleModLib/Compiler/BuiltinList.cs)
- [UndertaleModLib/Compiler/CodeImportGroup.cs](UndertaleModLib/Compiler/CodeImportGroup.cs)
- [UndertaleModLib/Compiler/ICodeImportOperation.cs](UndertaleModLib/Compiler/ICodeImportOperation.cs)
- [UndertaleModLib/Scripting/IScriptInterface.cs](UndertaleModLib/Scripting/IScriptInterface.cs)
- [UndertaleModLib/UndertaleModLib.csproj](UndertaleModLib/UndertaleModLib.csproj)
- [UndertaleModTests/GameScriptTests.cs](UndertaleModTests/GameScriptTests.cs)
- [UndertaleModTool/Properties/AssemblyInfo.cs](UndertaleModTool/Properties/AssemblyInfo.cs)
- [UndertaleModTool/ScriptingFunctions.cs](UndertaleModTool/ScriptingFunctions.cs)
- [UndertaleModTool/Scripts/Resource Exporters/ExportAllRoomsToPNG.csx](UndertaleModTool/Scripts/Resource Exporters/ExportAllRoomsToPNG.csx)
- [UndertaleModTool/Scripts/Resource Exporters/ExportAllSounds.csx](UndertaleModTool/Scripts/Resource Exporters/ExportAllSounds.csx)
- [UndertaleModTool/Scripts/Resource Exporters/ExportAllSprites.csx](UndertaleModTool/Scripts/Resource Exporters/ExportAllSprites.csx)
- [UndertaleModTool/Scripts/Resource Exporters/ExportSpecificCode.csx](UndertaleModTool/Scripts/Resource Exporters/ExportSpecificCode.csx)
- [UndertaleModTool/Scripts/Resource Exporters/ExportSpritesAsGIF.csx](UndertaleModTool/Scripts/Resource Exporters/ExportSpritesAsGIF.csx)
- [UndertaleModTool/Scripts/Resource Importers/ApplyBasicGraphicsMod.csx](UndertaleModTool/Scripts/Resource Importers/ApplyBasicGraphicsMod.csx)
- [UndertaleModTool/Scripts/Resource Importers/ImportAllEmbeddedTextures.csx](UndertaleModTool/Scripts/Resource Importers/ImportAllEmbeddedTextures.csx)
- [UndertaleModTool/Scripts/Resource Importers/ImportAllStrings.csx](UndertaleModTool/Scripts/Resource Importers/ImportAllStrings.csx)
- [UndertaleModTool/Scripts/Resource Importers/ImportAllStringsJSON.csx](UndertaleModTool/Scripts/Resource Importers/ImportAllStringsJSON.csx)
- [UndertaleModTool/Scripts/Resource Importers/ImportAllTilesets.csx](UndertaleModTool/Scripts/Resource Importers/ImportAllTilesets.csx)
- [UndertaleModTool/Scripts/Resource Importers/ImportAssembly.csx](UndertaleModTool/Scripts/Resource Importers/ImportAssembly.csx)
- [UndertaleModTool/Scripts/Resource Importers/ImportFonts.csx](UndertaleModTool/Scripts/Resource Importers/ImportFonts.csx)
- [UndertaleModTool/Scripts/Resource Importers/ImportGML.csx](UndertaleModTool/Scripts/Resource Importers/ImportGML.csx)
- [UndertaleModTool/Scripts/Resource Importers/ImportGraphics.csx](UndertaleModTool/Scripts/Resource Importers/ImportGraphics.csx)
- [UndertaleModTool/Scripts/Resource Importers/ImportMasks.csx](UndertaleModTool/Scripts/Resource Importers/ImportMasks.csx)
- [UndertaleModTool/Scripts/Resource Importers/ImportSounds.csx](UndertaleModTool/Scripts/Resource Importers/ImportSounds.csx)
- [UndertaleModTool/Scripts/Resource Importers/ReduceEmbeddedTexturePages.csx](UndertaleModTool/Scripts/Resource Importers/ReduceEmbeddedTexturePages.csx)
- [UndertaleModTool/Scripts/Sample Scripts/HeCanBeEverywhere.csx](UndertaleModTool/Scripts/Sample Scripts/HeCanBeEverywhere.csx)
- [UndertaleModTool/Scripts/Technical Scripts/14_To_16.csx](UndertaleModTool/Scripts/Technical Scripts/14_To_16.csx)
- [UndertaleModTool/Scripts/Technical Scripts/15_to_17_To_16.csx](UndertaleModTool/Scripts/Technical Scripts/15_to_17_To_16.csx)
- [UndertaleModTool/Scripts/Technical Scripts/ConvertFrom17to16_for_2.3.csx](UndertaleModTool/Scripts/Technical Scripts/ConvertFrom17to16_for_2.3.csx)
- [UndertaleModTool/Scripts/Technical Scripts/ExecutionOrder.csx](UndertaleModTool/Scripts/Technical Scripts/ExecutionOrder.csx)
- [UndertaleModTool/Scripts/Technical Scripts/ImportGraphics_Full_Repack.csx](UndertaleModTool/Scripts/Technical Scripts/ImportGraphics_Full_Repack.csx)
- [UndertaleModTool/Scripts/Technical Scripts/LintAllScripts.csx](UndertaleModTool/Scripts/Technical Scripts/LintAllScripts.csx)
- [UndertaleModTool/Scripts/Technical Scripts/Profiler.csx](UndertaleModTool/Scripts/Technical Scripts/Profiler.csx)
- [UndertaleModTool/Scripts/Technical Scripts/TestExportAllCode.csx](UndertaleModTool/Scripts/Technical Scripts/TestExportAllCode.csx)
- [UndertaleModTool/Scripts/UTDR Scripts/Debug.csx](UndertaleModTool/Scripts/UTDR Scripts/Debug.csx)
- [UndertaleModTool/Scripts/UTDR Scripts/DeltaruneReloadJSON.csx](UndertaleModTool/Scripts/UTDR Scripts/DeltaruneReloadJSON.csx)
- [UndertaleModTool/Scripts/UTDR Scripts/DeltaruneTTFFonts.csx](UndertaleModTool/Scripts/UTDR Scripts/DeltaruneTTFFonts.csx)
- [UndertaleModTool/Scripts/UTDR Scripts/UndertaleBattlegroupSelector.csx](UndertaleModTool/Scripts/UTDR Scripts/UndertaleBattlegroupSelector.csx)
- [UndertaleModTool/Scripts/UTDR Scripts/UndertaleBetterVaporiser.csx](UndertaleModTool/Scripts/UTDR Scripts/UndertaleBetterVaporiser.csx)
- [UndertaleModTool/Scripts/UTDR Scripts/UndertaleBorderEnabler.csx](UndertaleModTool/Scripts/UTDR Scripts/UndertaleBorderEnabler.csx)
- [UndertaleModTool/Scripts/UTDR Scripts/UndertaleBorderEnablerv1_11.csx](UndertaleModTool/Scripts/UTDR Scripts/UndertaleBorderEnablerv1_11.csx)
- [UndertaleModTool/Scripts/UTDR Scripts/UndertaleChangeHomeBattlegroup.csx](UndertaleModTool/Scripts/UTDR Scripts/UndertaleChangeHomeBattlegroup.csx)
- [UndertaleModTool/Scripts/UTDR Scripts/UndertaleDebugMsg.csx](UndertaleModTool/Scripts/UTDR Scripts/UndertaleDebugMsg.csx)
- [UndertaleModTool/Scripts/UTDR Scripts/UndertaleDebugToggler.csx](UndertaleModTool/Scripts/UTDR Scripts/UndertaleDebugToggler.csx)
- [UndertaleModTool/Scripts/UTDR Scripts/UndertaleDialogSimulator.csx](UndertaleModTool/Scripts/UTDR Scripts/UndertaleDialogSimulator.csx)
- [UndertaleModTool/Scripts/UTDR Scripts/UndertaleFixAlphysLabCrashAndroid.csx](UndertaleModTool/Scripts/UTDR Scripts/UndertaleFixAlphysLabCrashAndroid.csx)
- [UndertaleModTool/Scripts/UTDR Scripts/UndertaleGoToRoom.csx](UndertaleModTool/Scripts/UTDR Scripts/UndertaleGoToRoom.csx)
- [UndertaleModTool/Scripts/UTDR Scripts/UndertaleSafeBlaster.csx](UndertaleModTool/Scripts/UTDR Scripts/UndertaleSafeBlaster.csx)
- [UndertaleModTool/Scripts/UTDR Scripts/UndertaleSimplifyBattlegroupScript.csx](UndertaleModTool/Scripts/UTDR Scripts/UndertaleSimplifyBattlegroupScript.csx)
- [UndertaleModTool/Scripts/UTDR Scripts/UndertaleSwitchAndXboxOnPC.csx](UndertaleModTool/Scripts/UTDR Scripts/UndertaleSwitchAndXboxOnPC.csx)
- [UndertaleModTool/Scripts/UTDR Scripts/UndertaleTTFFonts.csx](UndertaleModTool/Scripts/UTDR Scripts/UndertaleTTFFonts.csx)
- [UndertaleModTool/Scripts/UTDR Scripts/UndertaleWASD.csx](UndertaleModTool/Scripts/UTDR Scripts/UndertaleWASD.csx)
- [UndertaleModTool/Scripts/Utility Scripts/FancyRoomSelect.csx](UndertaleModTool/Scripts/Utility Scripts/FancyRoomSelect.csx)
- [UndertaleModTool/Scripts/Utility Scripts/FindAndReplace.csx](UndertaleModTool/Scripts/Utility Scripts/FindAndReplace.csx)
- [UndertaleModTool/UndertaleModTool.csproj](UndertaleModTool/UndertaleModTool.csproj)

</details>



The Scripting System provides a C# scripting framework that allows users to automate complex operations and create custom modifications for GameMaker Studio games. This system enables batch processing, asset manipulation, and advanced modding capabilities through executable C# script files (`.csx` format) using the Roslyn compiler.

## Purpose and Scope

The scripting system serves as an automation and extensibility layer that allows users to perform complex operations on GameMaker data files without requiring manual intervention through the GUI. Scripts can access the full `UndertaleModLib` API to read, modify, and write game data programmatically. It is the primary method for distributing complex mods that require logic beyond simple asset replacement.

## Script Architecture and Execution Environment

The scripting system is built around C# Script (CSX) files executed via the `Microsoft.CodeAnalysis.CSharp.Scripting` library [UndertaleModTool/UndertaleModTool.csproj:78-80](). Scripts implement the `IScriptInterface` contract to communicate with the host application (GUI or CLI).

### IScriptInterface Contract
The `IScriptInterface` defines the bridge between the script and the modding tool. It provides access to the loaded game data and methods for UI interaction [UndertaleModLib/Scripting/IScriptInterface.cs:64-137]().

| Property/Method | Description |
|-----------------|-------------|
| `Data` | The root `UndertaleData` object containing all game assets [UndertaleModLib/Scripting/IScriptInterface.cs:69](). |
| `Project` | The current `ProjectContext` if a project is open [UndertaleModLib/Scripting/IScriptInterface.cs:74](). |
| `ScriptMessage()` | Displays a message box or console output [UndertaleModLib/Scripting/IScriptInterface.cs:158](). |
| `ScriptQuestion()` | Prompts the user with a Yes/No question [UndertaleModLib/Scripting/IScriptInterface.cs:178](). |
| `SetProgressBar()` | Controls the visual progress tracking in the host [UndertaleModLib/Scripting/IScriptInterface.cs:197](). |
| `MainThreadAction` | Allows scripts to execute code on the UI thread (WPF Dispatcher) [UndertaleModLib/Scripting/IScriptInterface.cs:137](). |

### Execution Logic
The system uses `ScriptOptions` to provide scripts with necessary references (like `UndertaleModLib.dll`) and imports [UndertaleModCli/Program.cs:82](). Scripts can throw a `ScriptException` to stop execution without a full stack trace, which is handled gracefully by the host [UndertaleModLib/Scripting/IScriptInterface.cs:19-35]().

### Script Execution Flow
This diagram illustrates how the `MainWindow` (GUI) or `Program` (CLI) hosts the Roslyn engine to execute a `.csx` file.

```mermaid
graph TD
    subgraph "Host Application (GUI/CLI)"
        HostInstance["MainWindow / Program<br/>(implements IScriptInterface)"]
        Runner["RunUMTScript(path)"]
        ScriptOpts["ScriptOptions<br/>(References & Imports)"]
    end

    subgraph "Roslyn Scripting Engine"
        CSharpScript["CSharpScript.EvaluateAsync()"]
        Globals["Globals Object<br/>(this as IScriptInterface)"]
    end

    subgraph "User Script (.csx)"
        Logic["Script Logic<br/>(e.g. Data.Strings.Add)"]
        UI_Call["ScriptMessage('Done!')"]
    end

    Runner -->|Loads| ScriptOpts
    Runner -->|Invokes| CSharpScript
    CSharpScript -->|Injects| Globals
    Globals -->|Provides API to| Logic
    Logic -->|Calls back to Host| UI_Call
    UI_Call -->|Interface Method| HostInstance
```
Sources: [UndertaleModTool/ScriptingFunctions.cs:23-37](), [UndertaleModCli/Program.UMTLibInherited.cs:25-68](), [UndertaleModLib/Scripting/IScriptInterface.cs:64-137]()

## Script Categories and Organization

Scripts are organized into functional categories within the `Scripts/` directory [UndertaleModTool/UndertaleModTool.csproj:111-116]().

### Resource Exporters
Used to dump assets for external editing or archival.
- `ExportAllCode.csx`: Exports decompiled GML code [SCRIPTS.md:13]().
- `ExportAllSounds.csx`: Dumps audio as WAV/OGG [SCRIPTS.md:20]().
- `ExportSpritesAsGIF.csx`: Converts sprite animations to GIF [SCRIPTS.md:29]().

### Resource Importers
Handles the complex task of re-inserting assets and updating pointers.
- `ImportGML.csx`: Uses `CodeImportGroup` to compile and inject GML [SCRIPTS.md:41]().
- `ImportSounds.csx`: Imports audio files into the game's sound bank [SCRIPTS.md:49]().
- `NewTextureRepacker.csx`: Regenerates texture pages using a packing algorithm [SCRIPTS.md:50]().

### Technical Scripts
Low-level operations, often involving bytecode manipulation or testing.
- `14_To_16.csx`: Upgrades bytecode version 14 (UT 1.0.0) to 16 (UT 1.0.8+) by recalculating variable IDs and stack behavior [UndertaleModTool/Scripts/Technical Scripts/14_To_16.csx:20-34]().
- `LintAllScripts.csx`: Validates all bundled scripts for compilation errors [UndertaleModTool/ScriptingFunctions.cs:47-78]().

### UTDR Scripts
Game-specific modifications for Undertale and Deltarune.
- `Debug.csx`: Toggles the built-in GameMaker debug flag [SCRIPTS.md:70]().
- `DisableDogcheck.csx`: Patches room-loading logic to bypass "Dogcheck" [SCRIPTS.md:74]().
- `UndertaleDialogSimulator.csx`: A complex script that adds a UI for dialogue testing [SCRIPTS.md:84]().

Sources: [SCRIPTS.md:1-100](), [UndertaleModTool/Scripts/Technical Scripts/14_To_16.csx:1-34]()

## GML Import and Compilation

A notable feature of the scripting system is the ability to import high-level GML. This is facilitated by the `ImportGML.csx` script and the `CodeImportGroup` class.

### CodeImportGroup
This class manages a collection of GML files to be compiled together, allowing scripts to reference each other during the compilation phase. It interfaces with the `UndertaleCompiler` to convert GML into `UndertaleCode` objects.

```mermaid
graph LR
    subgraph "GML Import Process"
        GML_Files["GML Files<br/>(on disk)"]
        ImportScript["ImportGML.csx"]
        CGroup["CodeImportGroup"]
        Compiler["UndertaleCompiler"]
        DataObj["UndertaleData.Code"]
    end

    GML_Files -->|Read by| ImportScript
    ImportScript -->|Adds to| CGroup
    CGroup -->|Passes to| Compiler
    Compiler -->|Generates Bytecode| DataObj
```
Sources: [SCRIPTS.md:40-41](), [UndertaleModLib/Compiler/CodeImportGroup.cs]()

## Script Interaction with Built-in Lists

Scripts frequently interact with the `BuiltinList` class to identify GameMaker's internal functions and variables. This is crucial for scripts that perform bytecode transformations, such as `14_To_16.csx`.

- **Function Lookup**: `LookupBuiltinFunction(name)` returns `FunctionInfo` containing argument counts [UndertaleModLib/Compiler/BuiltinList.cs:148-155]().
- **Variable Lookup**: `LookupBuiltinVariable(name)` identifies if a variable is `Global`, `Instance`, or `Local` [UndertaleModLib/Compiler/BuiltinList.cs:158-177]().
- **Dynamic Loading**: The `BuiltinList` can be initialized from an existing `UndertaleData` instance to discover game-defined scripts that aren't part of the standard GM library [UndertaleModLib/Compiler/BuiltinList.cs:101-106]().

Sources: [UndertaleModLib/Compiler/BuiltinList.cs:87-177](), [UndertaleModTool/Scripts/Technical Scripts/14_To_16.csx:38-40]()

## Testing Infrastructure

Scripts are validated using the `GameScriptTestBase` in the `UndertaleModTests` project. This base class provides a mock `IScriptInterface` that redirects UI calls (like `ScriptMessage`) to the standard console output for automated verification [UndertaleModTests/GameScriptTests.cs:21-41]().

- `LintUMTScript()`: A utility used in tests to ensure scripts compile against the current version of `UndertaleModLib` [UndertaleModTool/ScriptingFunctions.cs:47-78]().

Sources: [UndertaleModTests/GameScriptTests.cs:21-185](), [UndertaleModTool/ScriptingFunctions.cs:47-78]()

---

# Page: Settings and Configuration

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UndertaleModLib/Decompiler/GameSpecificResolver.cs](UndertaleModLib/Decompiler/GameSpecificResolver.cs)
- [UndertaleModLib/GameSpecificData/Definitions/deltarune.json](UndertaleModLib/GameSpecificData/Definitions/deltarune.json)
- [UndertaleModLib/GameSpecificData/Definitions/gamemaker.json](UndertaleModLib/GameSpecificData/Definitions/gamemaker.json)
- [UndertaleModLib/GameSpecificData/Definitions/undertale.json](UndertaleModLib/GameSpecificData/Definitions/undertale.json)
- [UndertaleModLib/GameSpecificData/Underanalyzer/deltarune.json](UndertaleModLib/GameSpecificData/Underanalyzer/deltarune.json)
- [UndertaleModLib/GameSpecificData/Underanalyzer/gamemaker.json](UndertaleModLib/GameSpecificData/Underanalyzer/gamemaker.json)
- [UndertaleModLib/GameSpecificData/Underanalyzer/template.json](UndertaleModLib/GameSpecificData/Underanalyzer/template.json)
- [UndertaleModLib/GameSpecificData/Underanalyzer/undertale.json](UndertaleModLib/GameSpecificData/Underanalyzer/undertale.json)
- [UndertaleModTool/Converters/FilteredViewConverter.cs](UndertaleModTool/Converters/FilteredViewConverter.cs)
- [UndertaleModTool/Converters/ResourceTreeFilteredViewConverter.cs](UndertaleModTool/Converters/ResourceTreeFilteredViewConverter.cs)
- [UndertaleModTool/Settings.cs](UndertaleModTool/Settings.cs)
- [UndertaleModTool/Windows/GMLSettingsWindow.xaml](UndertaleModTool/Windows/GMLSettingsWindow.xaml)
- [UndertaleModTool/Windows/GMLSettingsWindow.xaml.cs](UndertaleModTool/Windows/GMLSettingsWindow.xaml.cs)
- [UndertaleModTool/Windows/SettingsWindow.xaml](UndertaleModTool/Windows/SettingsWindow.xaml)
- [UndertaleModTool/Windows/SettingsWindow.xaml.cs](UndertaleModTool/Windows/SettingsWindow.xaml.cs)

</details>



This document covers the configuration management system in UndertaleModTool, including user preferences, application settings, and customization options. The system provides persistent storage for user choices across GUI behavior, decompiler options, visual appearance, and game-specific data resolution.

## Architecture Overview

The settings system is built around a centralized `Settings` class that manages all configuration data through JSON serialization. The system follows a singleton pattern with automatic persistence and provides both programmatic and UI-based configuration management.

### System Components Diagram

```mermaid
graph TB
    subgraph "Settings Storage Layer"
        AppDataFolder["AppDataFolder<br/>%AppData%/UndertaleModTool"]
        SettingsJSON["settings.json<br/>JSON Configuration File"]
        GameSpecificData["GameSpecificData/<br/>Definitions & Underanalyzer JSONs"]
    end
    
    subgraph "Settings Core Classes"
        SettingsInstance["Settings.Instance<br/>[UndertaleModTool/Settings.cs]"]
        DecompilerSettings["DecompilerSettings<br/>[UndertaleModTool/Settings.cs]"]
        GameSpecificResolver["GameSpecificResolver<br/>[UndertaleModLib/Decompiler/GameSpecificResolver.cs]"]
    end
    
    subgraph "Configuration UI"
        SettingsWindow["SettingsWindow<br/>[UndertaleModTool/Windows/SettingsWindow.xaml]"]
        GMLSettingsWindow["GMLSettingsWindow<br/>[UndertaleModTool/Windows/GMLSettingsWindow.xaml]"]
    end
    
    subgraph "Configuration Categories"
        PathSettings["External Tool Paths<br/>GMS 1.4 / GMS 2"]
        UISettings["UI Behavior<br/>Asset Swapping, File Associations"]
        GridSettings["Visual Grid Settings<br/>Room Editor Configuration"]
        GMLSettings["GML Processing<br/>Formatting, Cleanups, Type Resolving"]
    end
    
    AppDataFolder --> SettingsJSON
    SettingsJSON --> SettingsInstance
    SettingsInstance --> DecompilerSettings
    
    SettingsWindow --> SettingsInstance
    GMLSettingsWindow --> DecompilerSettings
    
    SettingsInstance --> PathSettings
    SettingsInstance --> UISettings
    SettingsInstance --> GridSettings
    
    GameSpecificData --> GameSpecificResolver
    GameSpecificResolver --> GMLSettings
```
**Sources:** [UndertaleModTool/Settings.cs:15-60](), [UndertaleModLib/Decompiler/GameSpecificResolver.cs:13-19](), [UndertaleModTool/Windows/SettingsWindow.xaml.cs:23-25]()

## Settings Storage and Persistence

The configuration system uses JSON-based persistence with automatic loading and saving mechanisms. Settings are stored in the user's application data directory (`%AppData%\UndertaleModTool`) and loaded during application startup.

### Lifecycle and Data Flow

```mermaid
graph LR
    subgraph "Lifecycle"
        AppStart["App Start"]
        SettingsLoad["Settings.Load()"]
        UserActions["User Interaction"]
        SettingsSave["Settings.Save()"]
    end
    
    subgraph "Code Entity Space"
        LoadFunc["Settings.Load()"]
        SaveFunc["Settings.Save()"]
        JsonOptions["Settings.JsonOptions"]
        Deserializer["JsonSerializer.Deserialize"]
    end
    
    subgraph "Storage"
        SettingsFile["settings.json"]
    end
    
    AppStart --> LoadFunc
    LoadFunc --> Deserializer
    Deserializer --> SettingsFile
    
    UserActions --> SaveFunc
    SaveFunc --> SettingsFile
    
    LoadFunc -.-> JsonOptions
    SaveFunc -.-> JsonOptions
```

| Feature | Implementation | Location |
|---------|---------------|----------|
| **JSON Serialization** | Uses `System.Text.Json` with `JsonOptions` | [UndertaleModTool/Settings.cs:62-68]() |
| **Auto-Save** | GUI properties call `Settings.Save()` on `set` | [UndertaleModTool/Windows/SettingsWindow.xaml.cs:33-43]() |
| **Version Migration** | Compares `Instance.Version` to `MainWindow.Version` | [UndertaleModTool/Settings.cs:98-103]() |
| **Path Resolution** | Uses `Path.Join(AppDataFolder, "settings.json")` | [UndertaleModTool/Settings.cs:81]() |

**Sources:** [UndertaleModTool/Settings.cs:75-146](), [UndertaleModTool/Windows/SettingsWindow.xaml.cs:27-114]()

## Configuration Categories

### External Tool Integration
Settings for integrating with GameMaker Studio development environments:
* `GameMakerStudioPath`: Path to GMS 1.4 installation [UndertaleModTool/Settings.cs:26]().
* `GameMakerStudio2RuntimesPath`: Path to GMS 2 runtimes directory [UndertaleModTool/Settings.cs:27]().
* `ShowDebuggerOption`: Enables "Run game under GMS debugger" in the File menu [UndertaleModTool/Settings.cs:48]().

### UI Behavior and Navigation
* `AssetOrderSwappingEnabled`: Allows reordering assets via drag-and-drop [UndertaleModTool/Settings.cs:28]().
* `AutomaticFileAssociation`: Controls registration of `.win`, `.data`, and `.untype` files [UndertaleModTool/Settings.cs:29]().
* `ShowNullEntriesInResourceTree`: Displays unused/removed asset slots [UndertaleModTool/Settings.cs:53]().
* `RememberWindowPlacements`: Persists window bounds via `MainWindowPlacement` [UndertaleModTool/Settings.cs:55-56]().

### Visual Appearance
* `EnableDarkMode`: Toggles the application's dark theme [UndertaleModTool/Settings.cs:47]().
* `TransparencyGridColor1/2`: Customizes checkerboard background for sprites [UndertaleModTool/Settings.cs:44-45]().
* `GlobalGridWidth/Height/Thickness`: Global overrides for the room editor grid [UndertaleModTool/Settings.cs:34-42]().

**Sources:** [UndertaleModTool/Settings.cs:25-58](), [UndertaleModTool/Windows/SettingsWindow.xaml.cs:47-222]()

## GML Decompiler Configuration

The `DecompilerSettings` class implements `IDecompileSettings` from the Underanalyzer library, providing granular control over how bytecode is translated back to GML.

### Formatting Options
* **Indentation**: Supports `FourSpaces`, `TwoSpaces`, and `Tabs` via the `IndentStyleKind` enum [UndertaleModTool/Settings.cs:158-163]().
* **Braces**: `OpenBlockBraceOnSameLine` and `RemoveSingleLineBlockBraces` control GML structure [UndertaleModTool/Settings.cs:202-208]().
* **Literals**: `UseCSSColors` allows color constants to be formatted as `#RRGGBB` [UndertaleModTool/Settings.cs:213]().

### Code Cleanups
The decompiler provides several transformations to improve readability:
* `CleanupTry`: Simplifies compiler-generated try/catch blocks [UndertaleModTool/Settings.cs:216]().
* `CleanupLocalVarDeclarations`: Scopes variables correctly to their usage blocks [UndertaleModTool/Settings.cs:222]().
* `CleanupBuiltinArrayVariables`: Converts modern array syntax back to legacy builtin styles where appropriate [UndertaleModTool/Settings.cs:241]().

**Sources:** [UndertaleModTool/Settings.cs:152-250](), [UndertaleModTool/Windows/GMLSettingsWindow.xaml:60-90]()

## Game-Specific Data Definitions

UndertaleModTool uses a JSON-based system to resolve game-specific types, constants, and function signatures. This data is handled by the `GameSpecificResolver`.

### Data Resolution Flow

```mermaid
graph TD
    subgraph "File System (GameSpecificData/)"
        DefDir["Definitions/"]
        AnaDir["Underanalyzer/"]
    end
    
    subgraph "Logic [UndertaleModLib/Decompiler/GameSpecificResolver.cs]"
        Reload["ReloadDefinitions()"]
        Init["Initialize(UndertaleData)"]
        Eval["Evaluate(UndertaleData)"]
    end
    
    subgraph "Config Files"
        GM_JSON["gamemaker.json"]
        UT_JSON["undertale.json"]
        DR_JSON["deltarune.json"]
    end
    
    DefDir --> Reload
    Reload --> Eval
    Eval -- "If Match" --> AnaDir
    AnaDir --> GM_JSON
    AnaDir --> UT_JSON
    AnaDir --> DR_JSON
    
    GM_JSON --> Registry["data.GameSpecificRegistry"]
```

### Key Data Files
1. **`gamemaker.json`**: Contains standard GameMaker constants (e.g., `fa_left`, `mb_any`) and enums like `e__VW` (View Variables) [UndertaleModLib/GameSpecificData/Underanalyzer/gamemaker.json:5-130]().
2. **`undertale.json`**: Maps specific variables (e.g., `currentroom` to `Asset.Room`) and function arguments (e.g., `snd_play` takes `Asset.Sound`) [UndertaleModLib/GameSpecificData/Underanalyzer/undertale.json:43-127]().
3. **`deltarune.json`**: Defines complex Union types (e.g., `ZeroOrSprite`) and extensive variable-to-asset mappings unique to Deltarune [UndertaleModLib/GameSpecificData/Underanalyzer/deltarune.json:8-239]().

**Sources:** [UndertaleModLib/Decompiler/GameSpecificResolver.cs:13-196](), [UndertaleModLib/GameSpecificData/Underanalyzer/gamemaker.json:1-100](), [UndertaleModLib/GameSpecificData/Underanalyzer/undertale.json:1-150]()

## UI Components and Converters

### Settings Windows
* **`SettingsWindow`**: The main dialog for application-wide preferences. It uses two-way data binding to `Settings.Instance` [UndertaleModTool/Windows/SettingsWindow.xaml:48-95]().
* **`GMLSettingsWindow`**: A specialized window for decompiler/compiler options. It includes a `RestoreButton_Click` to reset `DecompilerSettings` to defaults [UndertaleModTool/Windows/GMLSettingsWindow.xaml.cs:38-46]().

### Resource Filtering
The `FilteredViewConverter` and its subclass `ResourceTreeFilteredViewConverter` allow the asset tree to be searched and filtered based on settings.
* `CreateFilter()`: Checks if an object is `ISearchable` or `UndertaleNamedResource` to match the search string [UndertaleModTool/Converters/FilteredViewConverter.cs:29-44]().
* `ResourceTreeFilteredViewConverter`: Adds a check for `Settings.Instance.ShowNullEntriesInResourceTree` to hide or show null asset slots [UndertaleModTool/Converters/ResourceTreeFilteredViewConverter.cs:10-19]().

**Sources:** [UndertaleModTool/Windows/SettingsWindow.xaml:1-103](), [UndertaleModTool/Windows/GMLSettingsWindow.xaml:1-100](), [UndertaleModTool/Converters/FilteredViewConverter.cs:16-53](), [UndertaleModTool/Converters/ResourceTreeFilteredViewConverter.cs:8-21]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UndertaleModCli/Program.UMTLibInherited.cs](UndertaleModCli/Program.UMTLibInherited.cs)
- [UndertaleModCli/Program.cs](UndertaleModCli/Program.cs)
- [UndertaleModCli/UndertaleModCli.csproj](UndertaleModCli/UndertaleModCli.csproj)
- [UndertaleModLib/Compiler/CodeBuilder.cs](UndertaleModLib/Compiler/CodeBuilder.cs)
- [UndertaleModLib/Compiler/CompileGroup.cs](UndertaleModLib/Compiler/CompileGroup.cs)
- [UndertaleModLib/Decompiler/GlobalDecompileContext.cs](UndertaleModLib/Decompiler/GlobalDecompileContext.cs)
- [UndertaleModLib/Scripting/IScriptInterface.cs](UndertaleModLib/Scripting/IScriptInterface.cs)
- [UndertaleModLib/UndertaleDataExtensionMethods.cs](UndertaleModLib/UndertaleDataExtensionMethods.cs)
- [UndertaleModLib/Util/QoiConverter.cs](UndertaleModLib/Util/QoiConverter.cs)
- [UndertaleModLibTests/LocalGameListTest.cs](UndertaleModLibTests/LocalGameListTest.cs)
- [UndertaleModLibTests/Models/EmbeddedAudioTest.cs](UndertaleModLibTests/Models/EmbeddedAudioTest.cs)
- [UndertaleModLibTests/Models/StringTest.cs](UndertaleModLibTests/Models/StringTest.cs)
- [UndertaleModLibTests/UndertaleModLibTests.csproj](UndertaleModLibTests/UndertaleModLibTests.csproj)
- [UndertaleModTests/GameScriptTests.cs](UndertaleModTests/GameScriptTests.cs)
- [UndertaleModTests/UndertaleModTests.csproj](UndertaleModTests/UndertaleModTests.csproj)
- [UndertaleModTool/ScriptingFunctions.cs](UndertaleModTool/ScriptingFunctions.cs)
- [UndertaleModTool/Scripts/Technical Scripts/CheckDecompiler.csx](UndertaleModTool/Scripts/Technical Scripts/CheckDecompiler.csx)

</details>



Testing Infrastructure documents the framework, validation systems, and quality assurance measures used in the UndertaleModTool project. It ensures library reliability across different GameMaker versions and provides a simulated environment for script execution.

## Testing Framework Architecture

The testing infrastructure is split into two primary projects targeting different layers of the application: `UndertaleModLibTests` for unit testing the core library and `UndertaleModTests` for high-level integration and script execution testing.

```mermaid
graph TD
    subgraph "Test Projects"
        UMLT["UndertaleModLibTests (xUnit)"]
        UMT["UndertaleModTests (MSTest)"]
    end

    subgraph "Core Components"
        UML["UndertaleModLib"]
        UA["Underanalyzer"]
    end

    subgraph "Infrastructure & Mocks"
        GSTB["GameScriptTestBase"]
        ISI["IScriptInterface"]
    end

    UMLT --> UML
    UMT --> UML
    UMT --> UA
    UMT --> GSTB
    GSTB -- "implements" --> ISI
    
    subgraph "Validation Tools"
        CD["CheckDecompiler.csx"]
        QOI["QoiConverter Tests"]
    end
```

Sources: [UndertaleModLibTests/UndertaleModLibTests.csproj:1-28](), [UndertaleModTests/UndertaleModTests.csproj:1-22]()

## UndertaleModLibTests (xUnit)

This project handles unit testing for individual models and utility classes. It uses the `xunit` framework [UndertaleModLibTests/UndertaleModLibTests.csproj:13]().

### Key Test Areas
- **Model Unit Tests**: Validates serialization and logic for specific assets like `StringTest.cs` and `EmbeddedAudioTest.cs`.
- **QOI Converter**: Tests the `QoiConverter` utility which handles GameMaker's custom "Quite OK Image" format implementation [UndertaleModLib/Util/QoiConverter.cs:10-11]().
- **Local Game List**: Tests the detection and management of local game installations via `LocalGameListTest.cs`.

Sources: [UndertaleModLibTests/UndertaleModLibTests.csproj:1-28](), [UndertaleModLib/Util/QoiConverter.cs:1-152]()

## UndertaleModTests (MSTest)

The `UndertaleModTests` project uses `MSTest` and focuses on integration testing, particularly verifying the GML decompiler and the C# scripting engine [UndertaleModTests/UndertaleModTests.csproj:16-20]().

### GameScriptTestBase and Mocking
The `GameScriptTestBase` class is a critical component that allows running UMT scripts in a headless, automated environment. It implements `IScriptInterface` [UndertaleModTests/GameScriptTests.cs:21](), providing mocks for UI-bound operations:

- **UI Redirection**: Methods like `ScriptMessage`, `ScriptWarning`, and `SetUMTConsoleText` are redirected to `Console.WriteLine` [UndertaleModTests/GameScriptTests.cs:68-76]().
- **Progress Tracking**: Mock implementations of `UpdateProgressBar` and `SetProgress` allow tracking script advancement without a WPF ProgressBar [UndertaleModTests/GameScriptTests.cs:87-132]().
- **User Input**: `ScriptInputDialog` and `ScriptQuestion` are mapped to `Console.ReadLine` or return default values to prevent blocking [UndertaleModTests/GameScriptTests.cs:134-144]().
- **Thread Synchronization**: `MainThreadAction` is implemented as a simple pass-through `static (f) => f()`, bypassing the need for a WPF Dispatcher [UndertaleModTests/GameScriptTests.cs:41]().

```mermaid
classDiagram
    class IScriptInterface {
        <<interface>>
        +UndertaleData Data
        +ProjectContext Project
        +ScriptMessage(string)
        +ScriptQuestion(string)
    }
    class GameScriptTestBase {
        <<abstract>>
        +MainThreadAction
        +ScriptMessage(string)
        +UpdateProgressBar()
    }
    class Program {
        <<CLI Implementation>>
        +MainThreadAction
        +ScriptMessage(string)
    }
    IScriptInterface <|.. GameScriptTestBase
    IScriptInterface <|.. Program
```

Sources: [UndertaleModTests/GameScriptTests.cs:21-185](), [UndertaleModLib/Scripting/IScriptInterface.cs:64-180](), [UndertaleModCli/Program.UMTLibInherited.cs:25-145]()

## Validation Systems

### Decompiler Validation (CheckDecompiler)
The `CheckDecompiler.csx` script is a technical script used to verify the accuracy of the Underanalyzer decompiler [UndertaleModTool/Scripts/Technical Scripts/CheckDecompiler.csx](). It performs mass decompilation of a game's code entries and reports failures or inconsistencies.

### Compilation Infrastructure
Testing also covers the `CompileGroup` and `CodeBuilder` classes which interface with `Underanalyzer`. 
- `CompileGroup` manages the context for batch GML compilation, handling string lookups and variable registration [UndertaleModLib/Compiler/CompileGroup.cs:16-104]().
- `CodeBuilder` translates high-level instructions into `UndertaleInstruction` objects, ensuring correct opcode mapping for different bytecode versions (e.g., handling Bytecode 14 specific mappings) [UndertaleModLib/Compiler/CodeBuilder.cs:15-61]().

```mermaid
sequenceDiagram
    participant T as Test Runner
    participant CG as CompileGroup
    participant CB as CodeBuilder
    participant UA as Underanalyzer
    
    T->>CG: QueueCodeReplace(code, gml)
    CG->>UA: Compile(gml)
    UA->>CB: CreateInstruction(opcode)
    CB->>CB: MapOpcode(opcode)
    CB-->>UA: UndertaleInstruction
    UA-->>CG: Bytecode
    CG-->>T: Success/Failure
```

Sources: [UndertaleModLib/Compiler/CompileGroup.cs:16-130](), [UndertaleModLib/Compiler/CodeBuilder.cs:15-115](), [UndertaleModLib/Decompiler/GlobalDecompileContext.cs:20-124]()

## CLI as a Testing Tool
`UndertaleModCli` serves as a functional test for the library's ability to run in a non-GUI environment. It implements `IScriptInterface` [UndertaleModCli/Program.cs:30]() and provides its own `MainThreadAction` implementation [UndertaleModCli/Program.UMTLibInherited.cs:66](), mirroring the behavior found in `GameScriptTestBase`. This allows developers to verify that scripts which work in the GUI also function correctly in headless environments.

Sources: [UndertaleModCli/Program.cs:30-111](), [UndertaleModCli/Program.UMTLibInherited.cs:25-68]()

---

# Page: Build System and Distribution

# Build System and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/workflows/pr_artifacts.yml](.github/workflows/pr_artifacts.yml)
- [.github/workflows/publish_cli.yml](.github/workflows/publish_cli.yml)
- [.github/workflows/publish_gui.yml](.github/workflows/publish_gui.yml)
- [.github/workflows/publish_gui_nightly.yml](.github/workflows/publish_gui_nightly.yml)
- [.github/workflows/publish_gui_release.yml](.github/workflows/publish_gui_release.yml)
- [.github/workflows/publish_pr.yml](.github/workflows/publish_pr.yml)
- [.gitignore](.gitignore)
- [UndertaleModLib/GameSpecificData/README.txt](UndertaleModLib/GameSpecificData/README.txt)
- [UndertaleModLib/Util/GitVersion.cs](UndertaleModLib/Util/GitVersion.cs)
- [UndertaleModTool.sln](UndertaleModTool.sln)
- [UndertaleModToolUpdater/Program.cs](UndertaleModToolUpdater/Program.cs)
- [UndertaleModToolUpdater/UndertaleModToolUpdater.csproj](UndertaleModToolUpdater/UndertaleModToolUpdater.csproj)

</details>



This document covers the automated build, testing, and distribution infrastructure for UndertaleModTool. It details the CI/CD pipeline implementation, build configurations, artifact generation, and update mechanisms that enable automated releases across multiple platforms. For information about the testing infrastructure that integrates with this build system, see [Testing Infrastructure](#4.3).

## Overview

The UndertaleModTool build system uses GitHub Actions for continuous integration and deployment, supporting multiple build configurations and deployment targets. The system builds three main components: the GUI application (`UndertaleModTool`), command-line interface (`UndertaleModCli`), and update utility (`UndertaleModToolUpdater`).

## Build System Architecture

```mermaid
graph TB
    subgraph "Source Control"
        repo["Repository"]
        master["master branch"]
        prs["Pull Requests"]
    end
    
    subgraph "CI/CD Workflows"
        nightly["publish_gui_nightly.yml"]
        stable["publish_gui_release.yml"] 
        cli_pub["publish_cli.yml"]
        pr_build["publish_pr.yml"]
        artifacts["pr_artifacts.yml"]
    end
    
    subgraph "Build Targets"
        gui_proj["UndertaleModTool.csproj"]
        cli_proj["UndertaleModCli.csproj"]
        lib_proj["UndertaleModLib.csproj"]
        updater_proj["UndertaleModToolUpdater.csproj"]
        tests_proj["UndertaleModTests.csproj"]
    end
    
    subgraph "Artifacts"
        gui_artifacts["GUI Windows Builds"]
        cli_artifacts["CLI Cross-platform Builds"]
        bleeding_edge["nightly Release"]
        stable_release["Stable Releases"]
    end
    
    repo --> nightly
    master --> nightly
    prs --> pr_build
    pr_build --> artifacts
    
    nightly --> gui_proj
    nightly --> cli_proj
    nightly --> updater_proj
    
    stable --> gui_proj
    cli_pub --> cli_proj
    
    gui_proj --> lib_proj
    cli_proj --> lib_proj
    
    nightly --> bleeding_edge
    stable --> stable_release
    pr_build --> gui_artifacts
    pr_build --> cli_artifacts
```

Sources: [.github/workflows/publish_gui_nightly.yml:1-57](), [.github/workflows/publish_gui_release.yml:1-54](), [.github/workflows/publish_cli.yml:1-53](), [.github/workflows/publish_pr.yml:1-96](), [UndertaleModTool.sln:6-19]()

## CI/CD Pipeline Implementation

### Workflow Triggers and Execution

The build system consists of several primary GitHub Actions workflows:

| Workflow | Trigger | Purpose | Artifacts |
|----------|---------|---------|-----------|
| `publish_gui_nightly.yml` | Push to master | Nightly (bleeding edge) releases | GUI + CLI builds |
| `publish_gui_release.yml` | Manual dispatch | Stable GUI releases | GUI + CLI builds |
| `publish_cli.yml` | Manual dispatch | CLI-only releases | CLI builds |
| `publish_pr.yml` | Pull requests | PR validation | GUI + CLI builds |
| `pr_artifacts.yml` | PR workflow completion | Artifact distribution | Download links via nightly.link |

### Build Matrix Configuration

```mermaid
graph LR
    subgraph "GUI Builds"
        win_gui["windows-latest"]
        debug_gui["Debug Config"]
        release_gui["Release Config"]
        bundled_gui["Bundled Runtime"]
        single_gui["Single File"]
        multi_gui["Multi File"]
    end
    
    subgraph "CLI Builds"
        win_cli["windows-latest<br/>win-x64"]
        linux_cli["ubuntu-latest<br/>linux-x64"]
        mac_cli["macOS-latest<br/>osx-x64"]
        bundled_cli["Self-contained"]
    end
    
    subgraph "Build Variants"
        debug_gui --> bundled_gui
        release_gui --> bundled_gui
        bundled_gui --> single_gui
        bundled_gui --> multi_gui
        
        win_cli --> bundled_cli
        linux_cli --> bundled_cli
        mac_cli --> bundled_cli
    end
```

The build matrix in [.github/workflows/publish_gui_nightly.yml:15-22]() demonstrates the strategy configuration for nightly GUI builds:

```yaml
strategy:
  fail-fast: false
  matrix:
    os: [windows-latest]
    configuration: [Debug]
    bundled: [true]
    singlefile: [true, false]
```

Sources: [.github/workflows/publish_gui_nightly.yml:15-22](), [.github/workflows/publish_cli.yml:11-24](), [.github/workflows/publish_gui_release.yml:13-19]()

### Build Process Steps

The standardized build process across workflows follows these steps:

1. **Repository Setup**: Checkout with submodules via `actions/checkout@v6` [.github/workflows/publish_gui_nightly.yml:26-28]()
2. **Runtime Setup**: Install .NET 10.0 SDK via `actions/setup-dotnet@v5` [.github/workflows/publish_gui_nightly.yml:29-32]()
3. **Dependency Resolution**: Execute `dotnet restore` [.github/workflows/publish_gui_nightly.yml:34]()
4. **Compilation**: Execute `dotnet build --no-restore` [.github/workflows/publish_gui_nightly.yml:37-38]()
5. **Publishing**: Execute `dotnet publish` with specific parameters like `-r win-x64`, `--self-contained`, and `PublishSingleFile` [.github/workflows/publish_gui_nightly.yml:41-42]()
6. **Asset Packaging**: Copy `README.md`, `SCRIPTS.md`, and `LICENSE.txt` [.github/workflows/publish_gui_nightly.yml:43-48]()
7. **Artifact Upload**: Upload via `actions/upload-artifact@v7` [.github/workflows/publish_gui_nightly.yml:52-56]()

Sources: [.github/workflows/publish_gui_nightly.yml:25-56](), [.github/workflows/publish_pr.yml:23-51]()

## Project Build Configurations

### Core Project Structure

The solution defined in [UndertaleModTool.sln]() contains the primary projects and their relationships:

```mermaid
graph TB
    subgraph "Application Projects"
        utmt["UndertaleModTool<br/>(GUI WPF App)"]
        utmcli["UndertaleModCli<br/>(Console App)"]
        updater["UndertaleModToolUpdater<br/>(Update Utility)"]
    end
    
    subgraph "Library Projects" 
        utmlib["UndertaleModLib<br/>(Core Library)"]
        underanalyzer["Underanalyzer<br/>(Analysis Engine)"]
    end
    
    subgraph "Test Projects"
        utmtests["UndertaleModTests"]
        utmlibtests["UndertaleModLibTests"]
    end
    
    utmt --> utmlib
    utmcli --> utmlib
    utmlib --> underanalyzer
    utmtests --> utmlib
    utmlibtests --> utmlib
    
    updater -.-> utmt
```

Sources: [UndertaleModTool.sln:6-19]()

### Target Framework and Runtime Configuration

Projects target .NET 10.0 with specific runtime configurations:

- **UndertaleModTool**: Built for `win-x64` in GUI workflows [.github/workflows/publish_gui_nightly.yml:41]()
- **UndertaleModCli**: Built for `linux-x64`, `osx-x64`, and `win-x64` [.github/workflows/publish_cli.yml:17-23]()
- **UndertaleModToolUpdater**: Targets `net10.0-windows` with `win-x64` and `win-x86` identifiers [UndertaleModToolUpdater/UndertaleModToolUpdater.csproj:5-8]()

### Build Optimization Features

Key build optimizations configured in workflows:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Self-contained deployment | `--self-contained true` | Bundle runtime with application for users without .NET installed |
| Single file publishing | `-p:PublishSingleFile=true` | Consolidate dependencies into a single executable |
| Commit Hash Visibility | `-p:DefineConstants="SHOW_COMMIT_HASH"` | Display versioning info in the GUI [.github/workflows/publish_gui_nightly.yml:41]() |
| Compression Level | `7z ... -mx9` | Maximum compression for stable releases [.github/workflows/publish_gui_release.yml:47]() |

Sources: [.github/workflows/publish_gui_nightly.yml:41-42](), [.github/workflows/publish_gui_release.yml:47](), [UndertaleModToolUpdater/UndertaleModToolUpdater.csproj:7]()

## Distribution Mechanisms

### Release Strategy

```mermaid
graph TB
    subgraph "Release Types"
        stable["Stable Releases<br/>Manual Trigger"]
        nightly["Nightly Releases<br/>Auto from master"]
        pr_artifacts["PR Artifacts<br/>Review Downloads"]
    end
    
    subgraph "GitHub Releases"
        tagged["Tagged Releases<br/>vX.Y.Z"]
        nightly_tag["nightly Tag<br/>Auto-updating"]
    end
    
    subgraph "Distribution Channels"
        github_releases["GitHub Releases"]
        nightly_link["nightly.link Service"]
        auto_updater["Built-in Updater"]
    end
    
    stable --> tagged
    nightly --> nightly_tag
    
    tagged --> github_releases
    nightly_tag --> github_releases
    nightly_tag --> auto_updater
    pr_artifacts --> nightly_link
```

### Artifact Naming Convention

Build artifacts follow a standardized naming pattern for identification:

- **GUI**: `GUI-{os}-{configuration}-isBundled-{bundled}-isSingleFile-{singlefile}.zip` [.github/workflows/publish_gui_nightly.yml:55]()
- **CLI**: `CLI-{os}-{configuration}-isBundled-{bundled}.zip` [.github/workflows/publish_gui_nightly.yml:103]()

### Nightly Release Management

The nightly workflow implements automatic release management through [.github/workflows/publish_gui_nightly.yml:106-129]():

1. **Release Cleanup**: Deletes the existing `nightly` release using `gh release delete nightly` [.github/workflows/publish_gui_nightly.yml:114]()
2. **Release Creation**: Uses `softprops/action-gh-release@v3` to create a new prerelease [.github/workflows/publish_gui_nightly.yml:119-126]()
3. **PR Feedback**: The `pr_artifacts.yml` workflow uses a script to comment on Pull Requests with direct `nightly.link` download URLs for the specific artifacts generated by that PR [.github/workflows/pr_artifacts.yml:48-64]().

Sources: [.github/workflows/publish_gui_nightly.yml:106-129](), [.github/workflows/pr_artifacts.yml:1-78]()

## Update System Implementation

### UndertaleModToolUpdater Architecture

The update system consists of the `UndertaleModToolUpdater` application that handles in-place updates:

```mermaid
graph TB
    subgraph "Update Process Flow"
        trigger["Update Triggered in GUI"]
        download["Download Update.zip"]
        launch_updater["Launch UndertaleModToolUpdater.exe"]
        wait_close["Wait for UTMT to Close"]
        extract["Extract Update Files"]
        replace["Replace Application Files"] 
        restart["Restart Updated UTMT"]
    end
    
    subgraph "File Operations"
        temp_path["Path.GetTempPath()/UndertaleModTool/"]
        update_zip["Update.zip"]
        app_folder["actualAppFolder file"]
        extraction["ZipFile.ExtractToDirectory()"]
        move_dir["MoveDirectory() function"]
    end
    
    trigger --> download
    download --> update_zip
    download --> launch_updater
    launch_updater --> wait_close
    wait_close --> extract
    extract --> temp_path
    extract --> extraction
    replace --> move_dir
    replace --> restart
    
    app_folder --> move_dir
```

### Updater Implementation Details

The updater process in [UndertaleModToolUpdater/Program.cs]() implements:

1. **Process Management**: Uses `Process.GetProcessesByName("UndertaleModTool")` to find and wait for the main application to exit [UndertaleModToolUpdater/Program.cs:16-26]().
2. **Path Resolution**: Reads the target application path from a file named `actualAppFolder` [UndertaleModToolUpdater/Program.cs:55]().
3. **File Extraction**: Extracts `Update.zip` from the temporary directory using `ZipFile.ExtractToDirectory` [UndertaleModToolUpdater/Program.cs:61]().
4. **File Replacement**: The `MoveDirectory` function iterates through the extracted files and moves them to the target `appPath`, deleting existing files if necessary [UndertaleModToolUpdater/Program.cs:80-98]().
5. **Application Restart**: Launches the updated `UndertaleModTool.exe` with the `deleteTempFolder` argument [UndertaleModToolUpdater/Program.cs:70-74]().

Sources: [UndertaleModToolUpdater/Program.cs:11-77](), [UndertaleModToolUpdater/Program.cs:80-101](), [UndertaleModToolUpdater/UndertaleModToolUpdater.csproj:1-17]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SCRIPTS.md](SCRIPTS.md)
- [UndertaleModCli/Program.UMTLibInherited.cs](UndertaleModCli/Program.UMTLibInherited.cs)
- [UndertaleModCli/Program.cs](UndertaleModCli/Program.cs)
- [UndertaleModCli/UndertaleModCli.csproj](UndertaleModCli/UndertaleModCli.csproj)
- [UndertaleModLib/Compiler/CodeBuilder.cs](UndertaleModLib/Compiler/CodeBuilder.cs)
- [UndertaleModLib/Compiler/CompileGroup.cs](UndertaleModLib/Compiler/CompileGroup.cs)
- [UndertaleModLib/Decompiler/Assembler.cs](UndertaleModLib/Decompiler/Assembler.cs)
- [UndertaleModLib/Decompiler/GlobalDecompileContext.cs](UndertaleModLib/Decompiler/GlobalDecompileContext.cs)
- [UndertaleModLib/Models/UndertaleCode.cs](UndertaleModLib/Models/UndertaleCode.cs)
- [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs](UndertaleModLib/Models/UndertaleEmbeddedTexture.cs)
- [UndertaleModLib/Models/UndertaleFunction.cs](UndertaleModLib/Models/UndertaleFunction.cs)
- [UndertaleModLib/Models/UndertaleGameObject.cs](UndertaleModLib/Models/UndertaleGameObject.cs)
- [UndertaleModLib/Models/UndertaleGeneralInfo.cs](UndertaleModLib/Models/UndertaleGeneralInfo.cs)
- [UndertaleModLib/Models/UndertaleRoom.cs](UndertaleModLib/Models/UndertaleRoom.cs)
- [UndertaleModLib/Models/UndertaleSequence.cs](UndertaleModLib/Models/UndertaleSequence.cs)
- [UndertaleModLib/Models/UndertaleSprite.cs](UndertaleModLib/Models/UndertaleSprite.cs)
- [UndertaleModLib/Models/UndertaleString.cs](UndertaleModLib/Models/UndertaleString.cs)
- [UndertaleModLib/Models/UndertaleTags.cs](UndertaleModLib/Models/UndertaleTags.cs)
- [UndertaleModLib/Models/UndertaleTexturePageItem.cs](UndertaleModLib/Models/UndertaleTexturePageItem.cs)
- [UndertaleModLib/Models/UndertaleVariable.cs](UndertaleModLib/Models/UndertaleVariable.cs)
- [UndertaleModLib/Scripting/IScriptInterface.cs](UndertaleModLib/Scripting/IScriptInterface.cs)
- [UndertaleModLib/UndertaleBaseTypes.cs](UndertaleModLib/UndertaleBaseTypes.cs)
- [UndertaleModLib/UndertaleChunkTypes.cs](UndertaleModLib/UndertaleChunkTypes.cs)
- [UndertaleModLib/UndertaleChunks.cs](UndertaleModLib/UndertaleChunks.cs)
- [UndertaleModLib/UndertaleData.cs](UndertaleModLib/UndertaleData.cs)
- [UndertaleModLib/UndertaleDataExtensionMethods.cs](UndertaleModLib/UndertaleDataExtensionMethods.cs)
- [UndertaleModLib/UndertaleIO.cs](UndertaleModLib/UndertaleIO.cs)
- [UndertaleModLib/UndertaleLists.cs](UndertaleModLib/UndertaleLists.cs)
- [UndertaleModLib/UndertaleModLib.csproj](UndertaleModLib/UndertaleModLib.csproj)
- [UndertaleModLib/Util/GMImage.cs](UndertaleModLib/Util/GMImage.cs)
- [UndertaleModLib/Util/QoiConverter.cs](UndertaleModLib/Util/QoiConverter.cs)
- [UndertaleModLib/Util/TextureWorker.cs](UndertaleModLib/Util/TextureWorker.cs)
- [UndertaleModLibTests/UndertaleModLibTests.csproj](UndertaleModLibTests/UndertaleModLibTests.csproj)
- [UndertaleModTests/GameLoadingTests.cs](UndertaleModTests/GameLoadingTests.cs)
- [UndertaleModTests/GameScriptTests.cs](UndertaleModTests/GameScriptTests.cs)
- [UndertaleModTests/UndertaleModTests.csproj](UndertaleModTests/UndertaleModTests.csproj)
- [UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs](UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs)
- [UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml](UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml)
- [UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml.cs](UndertaleModTool/Editors/UndertaleEmbeddedTextureEditor.xaml.cs)
- [UndertaleModTool/Properties/AssemblyInfo.cs](UndertaleModTool/Properties/AssemblyInfo.cs)
- [UndertaleModTool/ScriptingFunctions.cs](UndertaleModTool/ScriptingFunctions.cs)
- [UndertaleModTool/Scripts/Technical Scripts/CheckDecompiler.csx](UndertaleModTool/Scripts/Technical Scripts/CheckDecompiler.csx)
- [UndertaleModTool/UndertaleModTool.csproj](UndertaleModTool/UndertaleModTool.csproj)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within the UndertaleModTool repository. It serves as a reference for onboarding engineers to understand the relationship between GameMaker's file format and the library's internal abstractions.

## Core Data Structures

### UndertaleData
The root object model representing a complete GameMaker Studio data file (e.g., `data.win`, `game.unx`). It acts as a central hub providing access to all game assets through properties that map to specific chunks in the file.
*   **Implementation:** [UndertaleModLib/UndertaleData.cs:22-23]()
*   **Key Properties:** Provides lists for `Sprites`, `GameObjects`, `Rooms`, `Code`, and more [UndertaleModLib/UndertaleData.cs:118-178]().

### FORM (Chunk)
The top-level container in GameMaker's IFF-like file format. In the codebase, `UndertaleChunkFORM` manages a collection of sub-chunks.
*   **Implementation:** [UndertaleModLib/UndertaleChunks.cs:10-17]()
*   **Mechanism:** Uses a `ChunkConstructors` dictionary to map 4-character chunk names (like `SPRT`, `OBJT`) to their respective class implementations [UndertaleModLib/UndertaleChunks.cs:27-64]().

### UndertaleObject
The base interface/class for any data structure that can be serialized to or unserialized from a GameMaker data file.
*   **Implementation:** [UndertaleModLib/UndertaleBaseTypes.cs]() (Referenced in [UndertaleModLib/Models/UndertaleCode.cs:19]())
*   **Lifecycle:** Involves `Serialize` and `Unserialize` methods using `UndertaleWriter` and `UndertaleReader`.

---

## Asset & Model Terminology

### UndertaleResource
A specialized `UndertaleObject` that represents a named game asset.
*   **Subtypes:** 
    *   `UndertaleNamedResource`: Includes a `Name` property of type `UndertaleString` [UndertaleModLib/Models/UndertaleRoom.cs:19]().
    *   `IProjectAsset`: Interface for assets that can be tracked within a mod project context [UndertaleModLib/Models/UndertaleRoom.cs:19]().

### Chunks
Specific 4-letter identifiers for data sections in the GameMaker format:
| Chunk Name | Description | Model Class |
| :--- | :--- | :--- |
| `GEN8` | General Information | `UndertaleGeneralInfo` [UndertaleModLib/UndertaleChunks.cs:29]() |
| `SPRT` | Sprites | `UndertaleSprite` [UndertaleModLib/UndertaleChunks.cs:35]() |
| `CODE` | Bytecode entries | `UndertaleCode` [UndertaleModLib/UndertaleChunks.cs:51]() |
| `OBJT` | Game Objects | `UndertaleGameObject` [UndertaleModLib/UndertaleChunks.cs:44]() |
| `TXTR` | Texture Pages | `UndertaleEmbeddedTexture` [UndertaleModLib/UndertaleChunks.cs:55]() |

### Texture Blob
The raw binary data of an image (PNG, QOI, or BZ2 compressed) stored within the `TXTR` chunk.
*   **Handling:** Managed via `SerializeBlob` and `UnserializeBlob` to handle specific padding requirements (0x80 alignment) [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs:144-191]().

---

## GML & Scripting Concepts

### Bytecode / Instructions
The Virtual Machine (VM) instructions used by GameMaker.
*   **UndertaleInstruction:** Represents a single opcode and its operands [UndertaleModLib/Models/UndertaleCode.cs:19]().
*   **Opcode:** Enumeration of operations like `Add`, `Call`, `Push`, `Pop`, and `Cmp` [UndertaleModLib/Models/UndertaleCode.cs:24-59]().

### IScriptInterface
A contract that allows C# scripts (.csx files) to interact with the tool's internal state. It is implemented by both the GUI host and the CLI.
*   **Implementation:** [UndertaleModLib/Scripting/IScriptInterface.cs]()
*   **Usage in CLI:** [UndertaleModCli/Program.cs:30]()

### Underanalyzer
An external submodule integrated into the tool to provide advanced decompilation logic and game-specific heuristics.
*   **Reference:** [UndertaleModLib/UndertaleModLib.csproj:85]()

---

## Code Entity Mapping

### Diagram: Data Serialization Flow
This diagram shows how raw file data is transformed into high-level C# objects.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Game Data File (.win)"]
        B["Game Assets"]
        C["Bytecode"]
    end

    subgraph "Code Entity Space"
        A --> D["UndertaleReader"]
        D --> E["UndertaleChunkFORM"]
        E --> F["UndertaleData"]
        F --> G["UndertaleResource (e.g., UndertaleSprite)"]
        F --> H["UndertaleCode"]
        H --> I["UndertaleInstruction"]
    end

    D -- "Reads Chunks" --> E
    E -- "Populates" --> F
    F -- "Exposes" --> G
```
**Sources:** [UndertaleModLib/UndertaleChunks.cs:113-130](), [UndertaleModLib/UndertaleData.cs:98-178](), [UndertaleModLib/Models/UndertaleCode.cs:16-19]()

### Diagram: UI to Library Integration
This diagram bridges the GUI components to the underlying library models.

```mermaid
graph LR
    subgraph "User Interface (UndertaleModTool)"
        UI["MainWindow"]
        ED["UndertaleCodeEditor"]
        SV["SearchPanel"]
    end

    subgraph "Core Library (UndertaleModLib)"
        LIB["UndertaleData"]
        MOD["UndertaleCode"]
        DEC["GlobalDecompileContext"]
    end

    ED -- "Edits" --> MOD
    ED -- "Uses" --> DEC
    UI -- "Holds" --> LIB
    LIB -- "Contains" --> MOD
```
**Sources:** [UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs:48-53](), [UndertaleModLib/UndertaleData.cs:178]()

---

## UI Specifics

### DataUserControl
The base class for editor tabs in the WPF GUI.
*   **Example:** `UndertaleCodeEditor` inherits from `DataUserControl` [UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs:48]().

### AvalonEdit Integration
The third-party text editor component used for GML and Assembly editing.
*   **Syntax Highlighting:** Configured via `.xshd` files (e.g., `GML.xshd`) [UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs:100-104]().

---

## Miscellaneous Terms

*   **YYC (YoYo Compiler):** A GameMaker export mode that compiles GML to C++ instead of VM bytecode. UndertaleModTool primarily supports **VM** games [README.md:51]().
*   **Single File Build:** A distribution format where all dependencies are bundled into one executable [README.md:42]().
*   **Padding:** GameMaker files require specific byte alignments (e.g., 4-byte for strings, 0x80-byte for textures). The library handles this automatically during serialization [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs:156-157]().

**Sources:**
*   [UndertaleModLib/UndertaleData.cs:22-178]()
*   [UndertaleModLib/UndertaleChunks.cs:10-64]()
*   [UndertaleModLib/Models/UndertaleCode.cs:19-114]()
*   [UndertaleModLib/Models/UndertaleEmbeddedTexture.cs:144-191]()
*   [UndertaleModTool/Editors/UndertaleCodeEditor.xaml.cs:48-104]()
*   [README.md:42-51]()