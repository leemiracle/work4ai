# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dotnet-core.yml](.github/workflows/dotnet-core.yml)
- [Cpp2IL.Core/Cpp2IL.Core.csproj](Cpp2IL.Core/Cpp2IL.Core.csproj)
- [Cpp2IL.Core/Cpp2IlApi.cs](Cpp2IL.Core/Cpp2IlApi.cs)
- [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs](Cpp2IL.Core/Cpp2IlRuntimeArgs.cs)
- [Cpp2IL.Core/Extensions/MiscExtensions.cs](Cpp2IL.Core/Extensions/MiscExtensions.cs)
- [Cpp2IL.Core/Utils/MiscUtils.cs](Cpp2IL.Core/Utils/MiscUtils.cs)
- [Cpp2IL/CommandLineArgs.cs](Cpp2IL/CommandLineArgs.cs)
- [Cpp2IL/Cpp2IL.csproj](Cpp2IL/Cpp2IL.csproj)
- [Cpp2IL/Program.cs](Cpp2IL/Program.cs)
- [LibCpp2IL/LibCpp2IL.csproj](LibCpp2IL/LibCpp2IL.csproj)
- [LibCpp2IL/LibCpp2IlMain.cs](LibCpp2IL/LibCpp2IlMain.cs)
- [README.md](README.md)
- [StableNameDotNet/StableNameDotNet.csproj](StableNameDotNet/StableNameDotNet.csproj)
- [WasmDisassembler/WasmDisassembler.csproj](WasmDisassembler/WasmDisassembler.csproj)

</details>



Cpp2IL is a specialized toolset designed to reverse engineer Unity's IL2CPP (Intermediate Language to C++) compiled games. It analyzes compiled native binaries and metadata, reconstructs the original .NET type system, and generates managed assemblies or analysis reports.

The project has undergone a major architectural rewrite to move away from `Mono.Cecil` in favor of `AsmResolver.DotNet` and a custom Intermediate Representation (ISIL) for cross-architecture analysis. [README.md:51-55]()

## System Purpose and Scope

When Unity compiles a game using IL2CPP, it converts .NET assemblies into C++ code, which is then compiled into native machine code (x86, ARM, WASM, etc.). Cpp2IL reverses this by:
1. **Parsing**: Extracting information from `global-metadata.dat` and native binaries via `LibCpp2IL`. [README.md:14-17]()
2. **Reconstruction**: Building a high-level `ApplicationAnalysisContext` hierarchy representing assemblies, types, and methods. [Cpp2IL.Core/Cpp2IlApi.cs:125-134]()
3. **Analysis**: Using `ProcessingLayers` to recover attributes, method calls, and control flow. [README.md:33-35]()
4. **Output**: Generating "Dummy DLLs" or specialized reports (JSON, PDB, Control Flow Graphs). [README.md:36-38]()

## High-Level Architecture

Cpp2IL is organized into several modular components. The CLI serves as a thin wrapper around `Cpp2IL.Core`, which in turn utilizes `LibCpp2IL` for binary parsing.

### Architecture Diagram
```mermaid
graph TD
    subgraph "User Interface Space"
        CLI["Program.cs (Cpp2IL CLI)"]
    end

    subgraph "Code Entity Space (Cpp2IL.Core)"
        CoreAPI["Cpp2IlApi"]
        Contexts["ApplicationAnalysisContext"]
        Layers["ProcessingLayers"]
        ISIL["ISIL Translation"]
    end

    subgraph "Binary & Metadata Space (LibCpp2IL)"
        Lib["LibCpp2IlMain"]
        Meta["Il2CppMetadata"]
        Bin["Il2CppBinary (PE/ELF/Mach-O/Wasm)"]
    end

    CLI --> CoreAPI
    CoreAPI --> Contexts
    Contexts --> Layers
    Layers --> ISIL
    CoreAPI --> Lib
    Lib --> Meta
    Lib --> Bin
```
Sources: [Cpp2IL/Program.cs:23-53](), [Cpp2IL.Core/Cpp2IlApi.cs:19-32](), [Cpp2IL.Core/Cpp2IL.Core.csproj:61-66](), [LibCpp2IL/LibCpp2IL.csproj:38-40]()

### Component Overview
*   **Cpp2IL (CLI)**: Handles path resolution for various formats (APK, IPA, Game Folders) and manages the `CommandLineArgs`. [Cpp2IL/Program.cs:29-53](), [Cpp2IL/CommandLineArgs.cs:10-74]()
*   **Cpp2IL.Core**: The engine providing the `Cpp2IlApi`, the `AnalysisContext` model, and the ISIL translation pipeline. [Cpp2IL.Core/Cpp2IL.Core.csproj:1-21]()
*   **LibCpp2IL**: The low-level library for parsing IL2CPP structures. It is platform-agnostic and handles binary mapping. [LibCpp2IL/LibCpp2IlMain.cs:14-34]()
*   **WasmDisassembler**: A zero-dependency disassembler for WebAssembly bytecode, used by LibCpp2IL for WebGL games. [WasmDisassembler/WasmDisassembler.csproj:10-17]()
*   **StableNameDotNet**: Provides consistent naming for obfuscated or generic types to ensure reproducible outputs. [Cpp2IL.Core/Cpp2IL.Core.csproj:64-65]()

For details, see [Project Structure](#1.1).

## The Analysis Pipeline

The transformation from native code to managed metadata follows a structured pipeline. The `Cpp2IlApi` coordinates the initialization of `LibCpp2IlMain` and the creation of the analysis model.

### Analysis Lifecycle
```mermaid
flowchart LR
    Input["Native Binary + Metadata"] --> Resolution["Path & Version Resolution"]
    Resolution --> Initialization["LibCpp2IlMain.LoadFromFileAsContext"]
    Initialization --> ContextBuilding["ApplicationAnalysisContext"]
    ContextBuilding --> Processing["ProcessingLayers (e.g. attributeinjector)"]
    Processing --> Output["OutputFormat (e.g. dll_il_recovery)"]
    
    subgraph "Natural Language to Code Entity Mapping"
        Resolution -- "Uses" --> Det["Cpp2IlApi.DetermineUnityVersion"]
        ContextBuilding -- "Creates" --> AAC["ApplicationAnalysisContext"]
        Processing -- "Executes" --> PL["Cpp2IlPluginManager"]
        Output -- "Invokes" --> OF["OutputFormatRegistry"]
    end
```
Sources: [Cpp2IL/Program.cs:81-114](), [Cpp2IL.Core/Cpp2IlApi.cs:79-102](), [README.md:33-48]()

### Processing Layers & Output Formats
The architecture uses a modular plugin-based approach:
*   **Processing Layers**: These modify the `AnalysisContext` before output. Examples include the `attributeinjector` for recovering attributes. [README.md:40-44]()
*   **Output Formats**: These define the final product. Users select formats via the `--output-as` option, such as `dll_il_recovery` or `controlflowgraph`. [README.md:45-48](), [Cpp2IL/CommandLineArgs.cs:45-46]()

## Build and Release System

Cpp2IL uses a multi-targeted build system to support modern .NET runtimes and legacy environments:
*   **Single-File Artifacts**: The CLI supports publishing as a single file with compression enabled for platforms like `win-x64` and `linux-arm64`. [Cpp2IL/Cpp2IL.csproj:7-12](), [.github/workflows/dotnet-core.yml:11-14]()
*   **Target Frameworks**: Supports `net10.0`, `net9.0`, and `net8.0` for core libraries, ensuring broad compatibility. [Cpp2IL.Core/Cpp2IL.Core.csproj:19-19](), [LibCpp2IL/LibCpp2IL.csproj:20-20]()
*   **Legacy Support**: The CLI project specifically targets `net472` for compatibility with environments like Wine. [Cpp2IL/Cpp2IL.csproj:13-13]()

For details, see [Build System](#1.2).

## Platform & Architecture Support

Cpp2IL handles a variety of native environments by abstracting instruction sets and binary formats:
*   **Architectures**: x86/x64 (via `Iced`), ARM64 (via `Disarm`), ARMv7 (via `Capstone`), and WASM. [Cpp2IL.Core/Cpp2IL.Core.csproj:46-53]()
*   **Binary Formats**: PE, ELF, Mach-O, NSO, and Wasm. [LibCpp2IL/LibCpp2IL.csproj:39-39]()
*   **Path Resolution**: Automatic detection for Windows, Linux, macOS, APK, XAPK, and IPA. [Cpp2IL/Program.cs:29-53]()

Sources: [Cpp2IL/Program.cs:29-53](), [Cpp2IL.Core/Cpp2IL.Core.csproj:41-59]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dotnet-core.yml](.github/workflows/dotnet-core.yml)
- [Cpp2IL.Core/Api/Cpp2IlPlugin.cs](Cpp2IL.Core/Api/Cpp2IlPlugin.cs)
- [Cpp2IL.Core/Cpp2IL.Core.csproj](Cpp2IL.Core/Cpp2IL.Core.csproj)
- [Cpp2IL.Core/Cpp2IlApi.cs](Cpp2IL.Core/Cpp2IlApi.cs)
- [Cpp2IL.Core/Cpp2IlPluginManager.cs](Cpp2IL.Core/Cpp2IlPluginManager.cs)
- [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs](Cpp2IL.Core/Cpp2IlRuntimeArgs.cs)
- [Cpp2IL.Core/Extensions/MiscExtensions.cs](Cpp2IL.Core/Extensions/MiscExtensions.cs)
- [Cpp2IL.Core/Utils/MiscUtils.cs](Cpp2IL.Core/Utils/MiscUtils.cs)
- [Cpp2IL.Plugin.Mfuscator/SortedCollection.cs](Cpp2IL.Plugin.Mfuscator/SortedCollection.cs)
- [Cpp2IL/CommandLineArgs.cs](Cpp2IL/CommandLineArgs.cs)
- [Cpp2IL/Cpp2IL.csproj](Cpp2IL/Cpp2IL.csproj)
- [Cpp2IL/Program.cs](Cpp2IL/Program.cs)
- [LibCpp2IL/LibCpp2IL.csproj](LibCpp2IL/LibCpp2IL.csproj)
- [LibCpp2IL/LibCpp2IlContextBuilder.cs](LibCpp2IL/LibCpp2IlContextBuilder.cs)
- [LibCpp2IL/LibCpp2IlMain.cs](LibCpp2IL/LibCpp2IlMain.cs)
- [README.md](README.md)
- [StableNameDotNet/StableNameDotNet.csproj](StableNameDotNet/StableNameDotNet.csproj)
- [WasmDisassembler/WasmDisassembler.csproj](WasmDisassembler/WasmDisassembler.csproj)

</details>



This document describes the organization of the Cpp2IL solution, explaining the purpose of each project and how they relate to each other. It provides a technical overview of the codebase structure for developers working on or with the Cpp2IL toolkit. For information about the overall system architecture, see [Core Architecture]().

## Solution Overview

Cpp2IL is organized as a .NET solution with multiple projects that form a layered architecture for IL2CPP reverse engineering. The solution includes core libraries, a command-line interface, utility modules, plugins, and test projects.

Title: Cpp2IL Solution Dependency Graph
```mermaid
graph TD
    subgraph "Command-Line Interface"
        Cpp2IL["Cpp2IL (CLI Application)"]
    end
    
    subgraph "Core Libraries"
        Core["Cpp2IL.Core"]
        LibCpp2IL["LibCpp2IL"]
        WasmDisassembler["WasmDisassembler"]
        StableNameDotNet["StableNameDotNet"]
    end
    
    subgraph "Plugins"
        PluginMfuscator["Cpp2IL.Plugin.Mfuscator"]
        PluginOrbisPkg["Cpp2IL.Plugin.OrbisPkg"]
        PluginPdb["Cpp2IL.Plugin.Pdb"]
        PluginStrippedReg["Cpp2IL.Plugin.StrippedCodeRegSupport"]
        PluginCFG["Cpp2IL.Plugin.ControlFlowGraph"]
    end
    
    subgraph "Tests"
        CoreTests["Cpp2IL.Core.Tests"]
        LibTests["LibCpp2ILTests"]
    end
    
    Cpp2IL --> Core
    Core --> LibCpp2IL
    Core --> StableNameDotNet
    LibCpp2IL --> WasmDisassembler
    
    PluginMfuscator --> Core
    PluginOrbisPkg --> Core
    PluginPdb --> Core
    PluginStrippedReg --> Core
    PluginCFG --> Core
    
    CoreTests --> Core
    LibTests --> LibCpp2IL

    classDef primary stroke-width:2px;
    class Cpp2IL,Core,LibCpp2IL primary;
```

Sources: [Cpp2IL/Cpp2IL.csproj:42-44](), [Cpp2IL.Core/Cpp2IL.Core.csproj:61-66](), [LibCpp2IL/LibCpp2IL.csproj:38-40]()

## Core Projects

The Cpp2IL solution consists of several key projects that form the backbone of the IL2CPP reverse engineering system:

### Cpp2IL (Command-Line Interface)

This is the main executable project that provides a command-line interface for using the Cpp2IL tools. It handles user input, processes command-line arguments, and coordinates the analysis and output processes.

- **Entry Point**: `Program.cs` manages path resolution for various platforms (Windows, Linux, macOS, Android, iOS) [Cpp2IL/Program.cs:23-53]().
- **Argument Parsing**: Uses `CommandLineArgs` to define options like `--game-path`, `--output-as`, and `--use-processor` [Cpp2IL/CommandLineArgs.cs:10-74]().
- **Target Frameworks**: `net10.0` and `net472` (for legacy .NET Framework support) [Cpp2IL/Cpp2IL.csproj:13-13]().
- **Key Dependencies**: `Cpp2IL.Core`, `CommandLineParser`, `Pastel` [Cpp2IL/Cpp2IL.csproj:33-44]().

Sources: [Cpp2IL/Cpp2IL.csproj:1-49](), [Cpp2IL/Program.cs:23-120](), [Cpp2IL/CommandLineArgs.cs:10-74]()

### Cpp2IL.Core

The primary engine for IL2CPP reverse engineering, providing the analysis contexts, processing layers, and output formats.

- **API Layer**: `Cpp2IlApi` serves as the primary entry point for initializing the application model and managing state [Cpp2IL.Core/Cpp2IlApi.cs:19-32]().
- **Analysis Engine**: Manages the `ApplicationAnalysisContext` which represents the entire game state [Cpp2IL.Core/Cpp2IlApi.cs:124-134]().
- **Key Dependencies**: 
  - `AsmResolver.DotNet` (for DLL generation) [Cpp2IL.Core/Cpp2IL.Core.csproj:43-43]().
  - `Disarm` (for ARM64 disassembly) [Cpp2IL.Core/Cpp2IL.Core.csproj:47-47]().
  - `Iced` (for x86/x64 disassembly) [Cpp2IL.Core/Cpp2IL.Core.csproj:50-50]().
  - `AssetRipper.Gee.External.Capstone` (for ARM disassembly) [Cpp2IL.Core/Cpp2IL.Core.csproj:53-53]().

Sources: [Cpp2IL.Core/Cpp2IL.Core.csproj:1-72](), [Cpp2IL.Core/Cpp2IlApi.cs:19-176]()

### LibCpp2IL

Core library responsible for parsing IL2CPP binaries and metadata. It provides the low-level structures for metadata and registration information.

- **Initialization**: `LibCpp2IlMain` provides methods to load metadata and binaries into a `LibCpp2IlContext` [LibCpp2IL/LibCpp2IlMain.cs:34-42]().
- **Unity Version Detection**: Implements logic to extract Unity versions from `globalgamemanagers`, `data.unity3d`, or executable file info [LibCpp2IL/LibCpp2IlMain.cs:49-94]().
- **Target Frameworks**: `net10.0`, `net9.0`, `net8.0`, `net7.0`, `net6.0`, `netstandard2.0` [LibCpp2IL/LibCpp2IL.csproj:20-20]().

Sources: [LibCpp2IL/LibCpp2IL.csproj:1-46](), [LibCpp2IL/LibCpp2IlMain.cs:15-167]()

### WasmDisassembler

A specialized library for disassembling WebAssembly bytecode, used by `LibCpp2IL` for handling WebAssembly targets.

- **Target Frameworks**: `net10.0` through `netstandard2.0` [WasmDisassembler/WasmDisassembler.csproj:18-18]().
- **Role**: Zero-dependency disassembler for WASM [WasmDisassembler/WasmDisassembler.csproj:17-17]().

Sources: [WasmDisassembler/WasmDisassembler.csproj:1-29]()

### StableNameDotNet

A utility project that provides services for stable naming of entities across different builds. 

- **Key Functionality**: Implements naming logic to create consistent names for obfuscated types and methods.
- **Used By**: `Cpp2IL.Core` for consistent naming during the processing phase [Cpp2IL.Core/Cpp2IL.Core.csproj:65-65]().

Sources: [Cpp2IL.Core/Cpp2IL.Core.csproj:65-65]()

## Dependencies and Relationships

The following table outlines the main dependency relationships between the core projects:

| Project | Depends On | Description |
|---------|------------|-------------|
| `Cpp2IL` | `Cpp2IL.Core` | Uses Core for processing IL2CPP binaries |
| `Cpp2IL.Core` | `LibCpp2IL`, `StableNameDotNet` | Uses LibCpp2IL for parsing; StableNameDotNet for naming |
| `LibCpp2IL` | `WasmDisassembler` | Uses WasmDisassembler for WebAssembly targets |
| Plugins | `Cpp2IL.Core` | Extend Core functionality via `Cpp2IlPlugin` |

Title: Code Entity Relationship Diagram
```mermaid
flowchart TB
    subgraph "CLI Entry"
        Program["Program.cs"]
        Args["CommandLineArgs.cs"]
    end
    
    subgraph "Core API & Contexts"
        Api["Cpp2IlApi.cs"]
        PluginMgr["Cpp2IlPluginManager.cs"]
        RuntimeArgs["Cpp2IlRuntimeArgs.cs"]
    end
    
    subgraph "LibCpp2IL Parsing"
        Main["LibCpp2IlMain.cs"]
        Builder["LibCpp2IlContextBuilder.cs"]
    end
    
    Program -- "Parses" --> Args
    Program -- "Configures" --> RuntimeArgs
    Program -- "Calls" --> Api
    Api -- "Initializes" --> PluginMgr
    Api -- "Triggers" --> Main
    Main -- "Uses" --> Builder
```

Sources: [Cpp2IL/Program.cs:29-53](), [Cpp2IL.Core/Cpp2IlApi.cs:28-32](), [LibCpp2IL/LibCpp2IlMain.cs:34-42](), [Cpp2IL.Core/Cpp2IlPluginManager.cs:14-40]()

## Plugin Architecture

Cpp2IL supports an extensible plugin system. Plugins are loaded dynamically from a directory [Cpp2IL.Core/Cpp2IlApi.cs:28-32]() and are initialized by the `Cpp2IlPluginManager` [Cpp2IL.Core/Cpp2IlPluginManager.cs:14-110]().

### Plugin Capabilities
Plugins inherit from `Cpp2IlPlugin` [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:8-8]() and can:
- Handle custom game paths (e.g., APK/IPA unpacking) [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:50-50]().
- Register new binary formats [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:32-33]().
- Provide metadata fixup functions for obfuscated games [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:38-42]().

### Available Plugins

| Plugin | Purpose |
|--------|---------|
| `Cpp2IL.Plugin.Mfuscator` | Support for mfuscator-obfuscated metadata using `SortedCollection` [Cpp2IL.Plugin.Mfuscator/SortedCollection.cs:5-147](). |
| `Cpp2IL.Plugin.OrbisPkg` | Support for PlayStation (Orbis) packages. |
| `Cpp2IL.Plugin.Pdb` | PDB file generation for Windows symbols. |
| `Cpp2IL.Plugin.ControlFlowGraph` | Visualization of method control flow. |

Sources: [Cpp2IL.Core/Cpp2IlPluginManager.cs:14-110](), [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:1-69](), [Cpp2IL.Plugin.Mfuscator/SortedCollection.cs:1-148]()

## Test Infrastructure

The solution includes dedicated test projects for ensuring functionality and regression testing, which are integrated into the CI pipeline [github/workflows/dotnet-core.yml:74-114]().

1. **LibCpp2ILTests**: Unit tests for the `LibCpp2IL` library, ensuring metadata and binary parsing correctness.
2. **Cpp2IL.Core.Tests**: Unit tests for the `Cpp2IL.Core` components, including graphing and analysis tests.

Sources: [.github/workflows/dotnet-core.yml:108-114](), [Cpp2IL.Core/Cpp2IlApi.cs:15-15]()

## Build System and Multi-Framework Support

The project uses GitHub Actions to build single-file artifacts for multiple platforms [github/workflows/dotnet-core.yml:11-15]().

| Project | Frameworks |
|---------|------------|
| `Cpp2IL` | `net10.0`, `net472` [Cpp2IL/Cpp2IL.csproj:13]() |
| `Cpp2IL.Core` | `net10.0`, `net9.0`, `net8.0`, `netstandard2.0` [Cpp2IL.Core/Cpp2IL.Core.csproj:19]() |
| `LibCpp2IL` | `net10.0`, `net9.0`, `net8.0`, `net7.0`, `net6.0`, `netstandard2.0` [LibCpp2IL/LibCpp2IL.csproj:20]() |

The `netstandard2.0` target ensures the core logic can be consumed by a wide range of .NET applications.

Sources: [Cpp2IL/Cpp2IL.csproj:13](), [Cpp2IL.Core/Cpp2IL.Core.csproj:19](), [LibCpp2IL/LibCpp2IL.csproj:20](), [.github/workflows/dotnet-core.yml:11-15]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dotnet-core.yml](.github/workflows/dotnet-core.yml)
- [.gitignore](.gitignore)
- [Cpp2IL.Core/Cpp2IL.Core.csproj](Cpp2IL.Core/Cpp2IL.Core.csproj)
- [Cpp2IL/Cpp2IL.csproj](Cpp2IL/Cpp2IL.csproj)
- [LibCpp2IL/LibCpp2IL.csproj](LibCpp2IL/LibCpp2IL.csproj)
- [StableNameDotNet/StableNameDotNet.csproj](StableNameDotNet/StableNameDotNet.csproj)
- [WasmDisassembler/WasmDisassembler.csproj](WasmDisassembler/WasmDisassembler.csproj)
- [do-release.ps1](do-release.ps1)

</details>



This document describes how the Cpp2IL project is built, released, and published. It covers the build configuration, target frameworks, CI/CD pipelines, and release processes. For information about the project structure and organization, see [Project Structure](1.1).

## Target Frameworks and Build Configurations

Cpp2IL is built on .NET using a multi-targeted approach to support different runtime environments. The solution consists of several projects, each targeting specific .NET frameworks. The CLI application is designed to run on both modern .NET (net10.0) and legacy .NET Framework (net472).

Title: Framework Targeting and Project Relations
```mermaid
flowchart TD
    subgraph "Framework Targeting"
        A["CLI Application (Cpp2IL.csproj)"]
        B["Core Libraries (Cpp2IL.Core.csproj, LibCpp2IL.csproj)"]
        C["Plugins (Cpp2IL.Plugin.*)"]
        
        A --> A1["net10.0"]
        A --> A2["net472 (Framework)"]
        
        B --> B11["net10.0"]
        B --> B12["netstandard2.0"]
        
        C --> C1["net10.0"]
    end
```

Sources: [.github/workflows/dotnet-core.yml:50](), [.github/workflows/dotnet-core.yml:68](), [Cpp2IL.Core/Cpp2IL.Core.csproj:19](), [LibCpp2IL/LibCpp2IL.csproj:20](), [Cpp2IL/Cpp2IL.csproj:13]()

### Build Properties

The build system utilizes several important MSBuild properties across projects to control artifact generation and compatibility:

| Property | Purpose | Source Example |
|----------|---------|---------|
| `VersionPrefix` | Base version for all packages (e.g., 2022.1.0) | [Cpp2IL.Core/Cpp2IL.Core.csproj:21]() |
| `VersionSuffix` | Used for CI/PR identification | [.github/workflows/dotnet-core.yml:47]() |
| `GeneratePackageOnBuild` | Automatically creates NuGet packages | [LibCpp2IL/LibCpp2IL.csproj:13]() |
| `PublishSingleFile` | Bundles application into a single executable | [Cpp2IL/Cpp2IL.csproj:12]() |
| `EnableCompressionInSingleFile` | Compresses the single-file artifact | [Cpp2IL/Cpp2IL.csproj:7]() |

Sources: [Cpp2IL.Core/Cpp2IL.Core.csproj:7-21](), [LibCpp2IL/LibCpp2IL.csproj:7-13](), [Cpp2IL/Cpp2IL.csproj:7-14]()

## CI/CD Pipeline

Cpp2IL uses GitHub Actions for continuous integration and delivery, defined in `.github/workflows/dotnet-core.yml`. The workflow is triggered on pushes and pull requests to the `new-analysis` and `development` branches [[.github/workflows/dotnet-core.yml:4-7]()].

Title: GitHub Actions Workflow (dotnet-core.yml)
```mermaid
flowchart TB
    subgraph "CI/CD Pipeline"
        trigger["Push/PR to development/new-analysis"]
        
        trigger --> parallel["Parallel Jobs"]
        
        parallel --> build_artifacts["release-net9"]
        parallel --> build_netfx["release-netframework"]
        parallel --> run_tests["tests (Run Tests & Publish)"]
        
        build_artifacts --> matrix["Matrix: win/linux/osx x64/arm64"]
        
        matrix --> build_step["dotnet publish -c Release -f net10.0"]
        build_step --> upload["Upload Artifact"]
        
        run_tests --> test_run["dotnet test -c Release"]
        test_run --> coveralls["Upload to Coveralls"]
        test_run --> nuget_push["dotnet nuget push (on push)"]
    end
```

Sources: [.github/workflows/dotnet-core.yml:1-132]()

### Versioning in CI/CD

The pipeline dynamically generates version strings based on the git state using `actions/github-script`:
- **Pattern**: `{gitRef}.{runNumber}+{gitHash}` [[.github/workflows/dotnet-core.yml:43]()]
- **PR Handling**: Pull requests are prefixed with `pr-` followed by the PR number [[.github/workflows/dotnet-core.yml:41]()].
- **Application**: The version is passed via `/p:VersionSuffix` during `dotnet restore`, `build`, and `publish` commands [[.github/workflows/dotnet-core.yml:47-50]()].

Sources: [.github/workflows/dotnet-core.yml:23-45](), [.github/workflows/dotnet-core.yml:83-103]()

### Artifact Generation

The pipeline builds and uploads the following:
1. **Single-File Executables**: Generated for `linux-x64`, `linux-arm64`, `osx-x64`, `osx-arm64`, `win-x64`, and `win-arm64` using .NET 10 [[.github/workflows/dotnet-core.yml:14-15]()].
2. **Legacy Support**: A Windows .NET Framework 4.7.2 zip containing all dependencies [[.github/workflows/dotnet-core.yml:56-73]()].
3. **NuGet Packages**: Pushed to `https://nuget.samboy.dev/v3/index.json` on successful pushes to tracked branches for projects like `LibCpp2IL`, `Cpp2IL.Core`, and `StableNameDotNet` [[.github/workflows/dotnet-core.yml:115-132]()].

Sources: [.github/workflows/dotnet-core.yml:11-73](), [.github/workflows/dotnet-core.yml:115-132]()

## Manual Release Process

Official releases are managed via `do-release.ps1`. This script automates the cleanup, multi-platform building, and artifact organization into an `artifacts/` directory.

Title: do-release.ps1 Execution Flow
```mermaid
flowchart TD
    subgraph "do-release.ps1 Logic"
        start["do-release.ps1 -version {suffix}"]
        start --> clean["Remove bin/ and artifacts/"]
        
        clean --> build_nuget["Build NuGet Packages"]
        build_nuget --> nupkg_loop["For: Cpp2IL.Core, LibCpp2IL, StableNameDotNet, WasmDisassembler"]
        
        nupkg_loop --> build_cli["Build CLI Executables"]
        build_cli --> pub_net9["dotnet publish net9.0 (Multiple RIDs)"]
        build_cli --> pub_net472["dotnet publish net472 (win-x64)"]
        
        pub_net9 --> rename["CopyAndRename() to artifacts/"]
        pub_net472 --> zip_fx["ZipAndRename() (Windows-Netframework472.zip)"]
        
        rename --> build_plugins["Build Plugins"]
        build_plugins --> plugin_loop["For: BuildReport, OrbisPkg, Pdb, StrippedCodeRegSupport"]
        plugin_loop --> zip_complex["Zip complex plugins (ControlFlowGraph)"]
    end
```

Sources: [do-release.ps1:1-218]()

### Release Artifact Naming
The script follows a strict naming convention for the `artifacts/` folder:
- **Executables**: `Cpp2IL-{fullVersion}-{Platform}{extension}` (e.g., `Cpp2IL-2022.1.0-v1-Windows.exe`) [[do-release.ps1:138-141]()].
- **Framework Zip**: `Cpp2IL-{fullVersion}-Windows-Netframework472.zip` [[do-release.ps1:152-155]()].
- **Plugins**: Simple plugins are copied as `.dll` [[do-release.ps1:188-193]()], while complex ones like `ControlFlowGraph` are zipped via `Compress-Archive` with their dependencies [[do-release.ps1:212-216]()].

Sources: [do-release.ps1:128-167](), [do-release.ps1:172-216]()

## Project Dependencies

Cpp2IL utilizes internal project references and external packages to handle disassembly and assembly generation.

Title: Solution Dependency Graph
```mermaid
flowchart LR
    subgraph "Internal Solution"
        CLI["Cpp2IL (Exe)"]
        CORE["Cpp2IL.Core"]
        LIB["LibCpp2IL"]
        WASM["WasmDisassembler"]
        STABLE["StableNameDotNet"]
        
        CLI --> CORE
        CORE --> LIB
        CORE --> STABLE
        LIB --> WASM
    end
    
    subgraph "External Dependencies"
        CORE --> AR["AsmResolver.DotNet"]
        CORE --> ICED["Iced (x86)"]
        CORE --> DISARM["Disarm (ARM64)"]
        LIB --> AR_PRIM["AssetRipper.Primitives"]
    end
```

Sources: [Cpp2IL/Cpp2IL.csproj:43](), [Cpp2IL.Core/Cpp2IL.Core.csproj:43-65](), [LibCpp2IL/LibCpp2IL.csproj:34-39]()

## Testing Infrastructure

Tests are integrated into the build system and executed during CI to ensure stability:
- **Test Execution**: The CI pipeline runs `dotnet test -c Release` across the solution [[.github/workflows/dotnet-core.yml:109]()].
- **Code Coverage**: Collected via `coverlet` in `lcov` format and uploaded to Coveralls [[.github/workflows/dotnet-core.yml:109-114]()].
- **Exclusions**: Methods or classes marked with `LibCpp2IL.Coverage.NoCoverageAttribute` are excluded from coverage metrics during the test run [[.github/workflows/dotnet-core.yml:109]()].

Sources: [.github/workflows/dotnet-core.yml:108-114]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core/Cpp2IlApi.cs](Cpp2IL.Core/Cpp2IlApi.cs)
- [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs](Cpp2IL.Core/Cpp2IlRuntimeArgs.cs)
- [Cpp2IL.Core/Extensions/MiscExtensions.cs](Cpp2IL.Core/Extensions/MiscExtensions.cs)
- [Cpp2IL.Core/Utils/MiscUtils.cs](Cpp2IL.Core/Utils/MiscUtils.cs)
- [Cpp2IL/CommandLineArgs.cs](Cpp2IL/CommandLineArgs.cs)
- [Cpp2IL/Program.cs](Cpp2IL/Program.cs)
- [LibCpp2IL/LibCpp2IlMain.cs](LibCpp2IL/LibCpp2IlMain.cs)
- [README.md](README.md)

</details>



This page provides guidance on installing and using Cpp2IL to reverse engineer IL2CPP-compiled Unity games back into managed .NET assemblies. It covers installation, basic usage patterns, and supported game formats.

## Installation

Cpp2IL is distributed as self-contained executables for Windows, Linux, and macOS. No installation is required.

### Download Options

You can obtain Cpp2IL through one of the following methods:

1.  **Release Builds**: Download stable milestone releases from the [GitHub Releases page](https://github.com/SamboyCoding/Cpp2IL/releases).
2.  **CI Builds**: For the latest development builds, CI builds for developers can be obtained from the project's NuGet feed [README.md:32-32]().
3.  **NuGet Package**: The core logic is available as `Samboy063.Cpp2IL.Core` on NuGet for integration into other projects [README.md:3-3]().

Sources: [README.md:3-3](), [README.md:32-32]()

## Basic Usage

Cpp2IL works by analyzing IL2CPP-compiled game binaries and their associated metadata to reconstruct the original .NET code structure. 

### High-Level Workflow
The following diagram bridges the user-facing command-line inputs to the internal `Cpp2IlRuntimeArgs` and the primary execution flow in `Program.cs`.

**Title: CLI to Runtime Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        GP["--game-path"]
        OA["--output-as"]
        UP["--use-processor"]
        LMM["--low-memory-mode"]
    end

    subgraph "Code Entity Space (Cpp2IL/Program.cs)"
        CLA["CommandLineArgs"]
        RPA["ResolvePathsFromCommandLine()"]
        CRA["Cpp2IlRuntimeArgs"]
        API["Cpp2IlApi.InitializeLibCpp2Il()"]
    end

    GP --> CLA
    OA --> CLA
    UP --> CLA
    LMM --> CLA
    CLA --> RPA
    RPA --> CRA
    CRA --> API
```
Sources: [Cpp2IL/CommandLineArgs.cs:10-74](), [Cpp2IL/Program.cs:29-53](), [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs:7-26]()

### Command Line Structure

The basic syntax for using Cpp2IL is:
`Cpp2IL --game-path=PATH [options]`

For example, to process a Windows game and generate dummy DLLs:
`Cpp2IL --game-path="C:\Games\MyUnityGame" --output-as=dll`

The simplest usage for a Windows x86 or x64 game involves providing just the `--game-path`, which triggers automatic detection of the Unity version and necessary files [README.md:62-67]().

For a full reference of arguments, see [Command Line Interface](#2.1).

Sources: [README.md:62-67](), [Cpp2IL/CommandLineArgs.cs:12-13]()

## Supported Game Formats

Cpp2IL features a robust path resolution system in `Program.cs` that can handle various platforms and container formats automatically.

**Title: Path Resolution Heuristics**
```mermaid
graph TD
    subgraph "Format Detection (Program.cs)"
        START["ResolvePathsFromCommandLine"]
        MAC["HandleMacOSGamePath"]
        LINUX["HandleLinuxGamePath"]
        WIN["HandleWindowsGamePath"]
        APK["HandleSingleApk"]
        XAPK["HandleXapk"]
        IPA["HandleIpa"]
        PLUGIN["Cpp2IlPluginManager.TryProcessGamePath"]
    end

    subgraph "Target Context (Cpp2IlRuntimeArgs)"
        GA_DLL["PathToAssembly"]
        META["PathToMetadata"]
        UV["UnityVersion"]
    end

    START -->|Contains GameAssembly.dylib| MAC
    START -->|Contains GameAssembly.so| LINUX
    START -->|Directory| WIN
    START -->|.apk extension| APK
    START -->|.xapk extension| XAPK
    START -->|.ipa extension| IPA
    START -->|Unknown| PLUGIN

    MAC --> GA_DLL
    LINUX --> GA_DLL
    WIN --> GA_DLL
    APK --> GA_DLL
    
    MAC --> META
    LINUX --> META
    WIN --> META
    APK --> META
```
Sources: [Cpp2IL/Program.cs:29-53](), [Cpp2IL/Program.cs:55-120](), [Cpp2IL/Program.cs:122-164](), [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs:13-15]()

For detailed information on how specific formats are extracted and where temporary files are stored, see [Working with Game Files](#2.2).

### Summary of Platform Handling
*   **Windows**: Detects `GameAssembly.dll` and metadata in the `_Data` folder [Cpp2IL/Program.cs:175-200]().
*   **macOS**: Handles `.app` bundles, locating the dylib in `Contents/Frameworks` [Cpp2IL/Program.cs:58-60]().
*   **Linux**: Looks for `GameAssembly.so` and identifies the ELF executable [Cpp2IL/Program.cs:125-130]().
*   **Mobile**: Supports direct processing of `.apk`, `.xapk`/`.apkm`, and `.ipa`/`.tipa` files [Cpp2IL/Program.cs:42-47]().
*   **Plugins**: Third-party formats (like Orbis PKG) are handled via `Cpp2IlPluginManager.TryProcessGamePath` [Cpp2IL/Program.cs:50-51]().

## Processing Layers and Output Formats

The modern version of Cpp2IL uses a flexible system of output formats and processing layers.

### Processing Layers
Layers perform transformations on the code context before output. 
*   **Example**: The `attributeinjector` layer (enabled via `--use-processor`) restores attributes to the generated classes [README.md:42-44]().
*   **Usage**: `--use-processor=attributeinjector` [Cpp2IL/CommandLineArgs.cs:34-35]().

### Output Formats
Formats define the final product of the execution.
*   **Example**: `dll_il_recovery` enables analysis and generates managed assemblies with recovered IL [README.md:40-41]().
*   **Usage**: `--output-as=dll_il_recovery` [Cpp2IL/CommandLineArgs.cs:45-46]().

## Troubleshooting & Performance

*   **Low Memory Mode**: For extremely large games, use `--low-memory-mode`. This instructs the engine to reduce memory usage at the cost of performance [Cpp2IL/CommandLineArgs.cs:56-57](). This flag is passed to the `Cpp2IlApi` and `ApplicationAnalysisContext` [Cpp2IL.Core/Cpp2IlApi.cs:25-25]().
*   **WASM Support**: WebAssembly games may require a framework file to resolve function exports. Use `--wasm-framework-file` to provide the `*.framework.js` path [Cpp2IL/CommandLineArgs.cs:59-60]().
*   **Verbose Logging**: If analysis fails, use `--verbose` to see internal state changes and path resolution details [Cpp2IL/CommandLineArgs.cs:53-54]().
*   **Unity Version Detection**: If automatic detection fails, Cpp2IL attempts to read the version from `globalgamemanagers` or `data.unity3d` via `LibCpp2IlMain` [LibCpp2IL/LibCpp2IlMain.cs:52-77](). You can override this using `--force-unity-version` [Cpp2IL/CommandLineArgs.cs:26-27]().

Sources: [Cpp2IL/CommandLineArgs.cs:26-60](), [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs:25-26](), [LibCpp2IL/LibCpp2IlMain.cs:52-77](), [Cpp2IL.Core/Cpp2IlApi.cs:25-25]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core/Cpp2IlApi.cs](Cpp2IL.Core/Cpp2IlApi.cs)
- [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs](Cpp2IL.Core/Cpp2IlRuntimeArgs.cs)
- [Cpp2IL.Core/Extensions/MiscExtensions.cs](Cpp2IL.Core/Extensions/MiscExtensions.cs)
- [Cpp2IL.Core/Utils/MiscUtils.cs](Cpp2IL.Core/Utils/MiscUtils.cs)
- [Cpp2IL/CommandLineArgs.cs](Cpp2IL/CommandLineArgs.cs)
- [Cpp2IL/ConsoleLogger.cs](Cpp2IL/ConsoleLogger.cs)
- [Cpp2IL/Program.cs](Cpp2IL/Program.cs)
- [LibCpp2IL/LibCpp2IlMain.cs](LibCpp2IL/LibCpp2IlMain.cs)
- [LibCpp2IL/Reflection/Il2CppFieldReflectionData.cs](LibCpp2IL/Reflection/Il2CppFieldReflectionData.cs)
- [README.md](README.md)

</details>



This page documents the command-line interface (CLI) of Cpp2IL, explaining all available command-line arguments and how to use them effectively when reverse engineering IL2CPP-compiled games. For information about programmatically using the Cpp2IL API in your own projects, see [Cpp2IL API](#3.1).

## Overview

The Cpp2IL command-line interface provides a convenient way to invoke the IL2CPP reverse engineering functionality without writing code. The CLI acts as a wrapper around the core library, handling path resolution, file extraction, unity version detection, and coordinating the processing layers and output formats.

The CLI implementation is primarily contained within `Cpp2IL/Program.cs`, which utilizes the `CommandLine` library to map user input to a `CommandLineArgs` object [Cpp2IL/Program.cs:9-13]().

Title: CLI Data Flow and System Interaction
```mermaid
flowchart TD
    A["CommandLineArgs (User Input)"] --> B["CommandLineParser"]
    B --> C["CommandLineArgs Object"]
    C --> D["ResolvePathsFromCommandLine"]
    D --> E["Cpp2IlRuntimeArgs Object"]
    E --> F["Cpp2IlApi.InitializeLibCpp2Il"]
    F --> G["ProcessingLayerRegistry"]
    G --> H["OutputFormatRegistry"]
    H --> I["Final Artifacts"]
    
    subgraph "Platform-Specific Path Resolution"
        D1["HandleMacOSGamePath"]
        D2["HandleLinuxGamePath"]
        D3["HandleWindowsGamePath"] 
        D4["HandleSingleApk"]
        D5["HandleXapk"]
        D6["HandleIpa"]
        D7["Cpp2IlPluginManager.TryProcessGamePath"]
    end
    
    D --> D1 & D2 & D3 & D4 & D5 & D6 & D7
```

Sources: [Cpp2IL/Program.cs:29-53](), [Cpp2IL/CommandLineArgs.cs:10-74](), [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs:7-26](), [Cpp2IL.Core/Cpp2IlApi.cs:79-102]()

## Basic Usage

At minimum, you need to specify a game path for Cpp2IL to analyze. The CLI will attempt to identify the platform and locate the `global-metadata.dat` and the IL2CPP binary automatically.

```bash
Cpp2IL --game-path="C:\Path\To\Your\Game"
```

This will automatically:
1. Detect the game platform (Windows, macOS, Linux) via `ResolvePathsFromCommandLine` [Cpp2IL/Program.cs:29-53]().
2. Locate the necessary binary and metadata files.
3. Determine the Unity version via `Cpp2IlApi.DetermineUnityVersion` [Cpp2IL.Core/Cpp2IlApi.cs:34-35]().
4. Generate output in the default location (`cpp2il_out` in the current directory) [Cpp2IL/CommandLineArgs.cs:48-49]().

For packaged games (APK, XAPK, IPA), you can directly pass the package file [Cpp2IL/Program.cs:42-47]().

Sources: [README.md:62-71](), [Cpp2IL/Program.cs:29-53](), [Cpp2IL.Core/Cpp2IlApi.cs:34-35]()

## Command Line Arguments

The `CommandLineArgs` class defines the schema for all supported options.

| Argument | Description | Code Reference |
|----------|-------------|----------------|
| `--game-path` | Path to the game folder or package file. | [Cpp2IL/CommandLineArgs.cs:12-13]() |
| `--exe-name` | Override the Unity executable name if auto-detection fails. | [Cpp2IL/CommandLineArgs.cs:15-16]() |
| `--verbose` | Enable verbose logging via `Logger.VerboseLog`. | [Cpp2IL/CommandLineArgs.cs:53-54]() |
| `--list-processors` | List available processing layers and exit. | [Cpp2IL/CommandLineArgs.cs:31-32]() |
| `--use-processor` | Specify a processing layer ID (comma-separated). | [Cpp2IL/CommandLineArgs.cs:34-35]() |
| `--processor-config` | Configure processors with `key=value` (backtick-separated). | [Cpp2IL/CommandLineArgs.cs:37-38]() |
| `--list-output-formats` | List available output formats and exit. | [Cpp2IL/CommandLineArgs.cs:42-43]() |
| `--output-as` | Specify the ID of the output format to use. | [Cpp2IL/CommandLineArgs.cs:45-46]() |
| `--output-to` | Specify the output directory (defaults to `cpp2il_out`). | [Cpp2IL/CommandLineArgs.cs:48-49]() |
| `--low-memory-mode` | Enable performance trade-offs to reduce memory usage. | [Cpp2IL/CommandLineArgs.cs:56-57]() |
| `--wasm-framework-file` | Path to WebAssembly framework JS file. | [Cpp2IL/CommandLineArgs.cs:59-60]() |
| `--force-binary-path` | Manually specify the IL2CPP binary path. | [Cpp2IL/CommandLineArgs.cs:20-21]() |
| `--force-metadata-path` | Manually specify the metadata file path. | [Cpp2IL/CommandLineArgs.cs:23-24]() |
| `--force-unity-version` | Manually specify the Unity version string. | [Cpp2IL/CommandLineArgs.cs:26-27]() |

Sources: [Cpp2IL/CommandLineArgs.cs:10-74](), [README.md:72-90]()

### Force Options

The force options allow bypassing the heuristic path resolution. They are validated via the `AreForceOptionsValid` property, which requires all three force arguments (`ForcedBinaryPath`, `ForcedMetadataPath`, and `ForcedUnityVersion`) to be present if any are used [Cpp2IL/CommandLineArgs.cs:62-74]().

```bash
Cpp2IL --force-binary-path="GameAssembly.dll" --force-metadata-path="global-metadata.dat" --force-unity-version="2019.4.3"
```

Sources: [Cpp2IL/CommandLineArgs.cs:62-74]()

## Processing Layers and Output Formats

Cpp2IL uses a modular system where `Cpp2IlProcessingLayer` and `Cpp2IlOutputFormat` are selected via CLI and then instantiated by the core engine.

### Processing Layers

Processing layers perform transformations on the `ApplicationAnalysisContext`. You can list them using `--list-processors` [Cpp2IL/CommandLineArgs.cs:31-32]().

To use specific processors:
```bash
Cpp2IL --game-path="path/to/game" --use-processor=attributeinjector
```

Multiple processors are executed in the order specified in the comma-separated list [Cpp2IL/CommandLineArgs.cs:34-35](). Common processors include `attributeinjector` for restoring IL2CPP attributes [README.md:42-44]().

Sources: [Cpp2IL/CommandLineArgs.cs:31-35](), [README.md:42-44]()

### Output Formats

Output formats determine the final file generation (e.g., `dll_il_recovery` or `dummydll`). Use `--list-output-formats` to see what is currently supported by the installed plugins [Cpp2IL/CommandLineArgs.cs:42-43]().

```bash
Cpp2IL --game-path="path/to/game" --output-as=dll_il_recovery
```

Sources: [Cpp2IL/CommandLineArgs.cs:42-46](), [README.md:45-47]()

## Path Resolution Logic

The `ResolvePathsFromCommandLine` function serves as the entry point for determining the game structure and assigning paths to the `Cpp2IlRuntimeArgs` [Cpp2IL/Program.cs:29-53]().

Title: Path Resolution Heuristics
```mermaid
flowchart TD
    Start["ResolvePathsFromCommandLine"] --> CheckType{"Path Type?"}
    
    CheckType -->|macOS Bundle| MacOS["HandleMacOSGamePath"]
    CheckType -->|Linux Directory| Linux["HandleLinuxGamePath"]
    CheckType -->|Windows Directory| Win["HandleWindowsGamePath"]
    CheckType -->|APK File| APK["HandleSingleApk"]
    CheckType -->|XAPK/APKM File| XAPK["HandleXapk"]
    CheckType -->|IPA/TIPA File| IPA["HandleIpa"]
    CheckType -->|Unknown| Plugin["Cpp2IlPluginManager.TryProcessGamePath"]
    
    MacOS --> Res["Set Cpp2IlRuntimeArgs"]
    Linux --> Res
    Win --> Res
    APK --> Res
    XAPK --> Res
    IPA --> Res
    Plugin --> Res
    
    subgraph "Validation"
        Res --> Verify["Verify Binary/Metadata Existence"]
        Verify --> UV["Cpp2IlApi.DetermineUnityVersion"]
    end
```

### Platform Details

*   **Windows**: Searches for `GameAssembly.dll` and identifies the metadata at `{ExeName}_Data/il2cpp_data/Metadata/global-metadata.dat` [Cpp2IL/Program.cs:181-196]().
*   **macOS**: Searches for `Contents/Frameworks/GameAssembly.dylib` and metadata at `Contents/Resources/Data/il2cpp_data/Metadata/global-metadata.dat` [Cpp2IL/Program.cs:55-71]().
*   **Linux**: Searches for `GameAssembly.so` and identifies metadata relative to the executable name [Cpp2IL/Program.cs:122-141]().
*   **WebAssembly**: Utilizes `WasmFrameworkJsFile` if provided via `--wasm-framework-file` to resolve obfuscated exports [Cpp2IL/CommandLineArgs.cs:59-60]().

Sources: [Cpp2IL/Program.cs:55-196](), [Cpp2IL/CommandLineArgs.cs:59-60]()

## Memory Management

The `--low-memory-mode` flag triggers specific optimizations in the `Cpp2IlApi`:
1.  Sets `Cpp2IlApi.LowMemoryMode` to `true`, which is checked by various components to reduce memory footprints at the cost of performance [Cpp2IL.Core/Cpp2IlApi.cs:25-25]().
2.  The CLI maps this from `CommandLineArgs.LowMemoryMode` to `Cpp2IlRuntimeArgs.LowMemoryMode` [Cpp2IL/CommandLineArgs.cs:56-57](), [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs:25-25]().

Sources: [Cpp2IL.Core/Cpp2IlApi.cs:25-25](), [Cpp2IL/CommandLineArgs.cs:56-57](), [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs:25-25]()

## Configuration Syntax

The `--processor-config` argument uses a specific delimiter strategy to pass arbitrary data to plugins:
*   **Key/Value Pair**: `key=value`
*   **Multiple Options**: Separated by the backtick (`` ` ``) character [Cpp2IL/CommandLineArgs.cs:37-38]().

Example:
```bash
--processor-config "opt1=val1`opt2=val2"
```

These are parsed into the `ProcessingLayerConfigurationOptions` dictionary in `Cpp2IlRuntimeArgs` [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs:20-20]().

Sources: [Cpp2IL/CommandLineArgs.cs:37-38](), [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs:20-20]()

---

# Page: Working with Game Files

# Working with Game Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core/Api/PluginLogger.cs](Cpp2IL.Core/Api/PluginLogger.cs)
- [Cpp2IL.Core/Cpp2IlApi.cs](Cpp2IL.Core/Cpp2IlApi.cs)
- [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs](Cpp2IL.Core/Cpp2IlRuntimeArgs.cs)
- [Cpp2IL.Core/Extensions/MiscExtensions.cs](Cpp2IL.Core/Extensions/MiscExtensions.cs)
- [Cpp2IL.Core/Logging/Logger.cs](Cpp2IL.Core/Logging/Logger.cs)
- [Cpp2IL.Core/Utils/MiscUtils.cs](Cpp2IL.Core/Utils/MiscUtils.cs)
- [Cpp2IL.Plugin.BuildReport/BuildReportPlugin.cs](Cpp2IL.Plugin.BuildReport/BuildReportPlugin.cs)
- [Cpp2IL.Plugin.Mfuscator/Cpp2IL.Plugin.Mfuscator.csproj](Cpp2IL.Plugin.Mfuscator/Cpp2IL.Plugin.Mfuscator.csproj)
- [Cpp2IL.Plugin.Mfuscator/MfuscatorSupportPlugin.cs](Cpp2IL.Plugin.Mfuscator/MfuscatorSupportPlugin.cs)
- [Cpp2IL.slnx](Cpp2IL.slnx)
- [Cpp2IL/CommandLineArgs.cs](Cpp2IL/CommandLineArgs.cs)
- [Cpp2IL/Program.cs](Cpp2IL/Program.cs)
- [LibCpp2IL/LibCpp2IlMain.cs](LibCpp2IL/LibCpp2IlMain.cs)
- [README.md](README.md)
- [StableNameDotNet/Extensions.cs](StableNameDotNet/Extensions.cs)

</details>



This page documents how Cpp2IL locates, extracts, and processes IL2CPP game files from various platforms and package formats. It covers the supported game formats, their internal structure, path resolution heuristics, and temporary file management.

## Supported Game Formats and Structures

Cpp2IL supports multiple gaming platforms and their corresponding package formats through a centralized resolution logic in `Program.ResolvePathsFromCommandLine` [Cpp2IL/Program.cs:29-53]().

Title: Supported Game Formats
```mermaid
flowchart TD
    GameFiles["Game Files"] --> Windows["Windows Games (.exe)"]
    GameFiles --> MacOS["macOS Games (.app)"]
    GameFiles --> Linux["Linux Games (.so)"]
    GameFiles --> Android["Android Games"]
    GameFiles --> iOS["iOS Games"]
    GameFiles --> Console["Console Games"]
    
    Android --> APK[".apk Files"]
    Android --> XAPK[".xapk/.apkm Files"]
    iOS --> IPA[".ipa/.tipa Files"]
    Console --> Orbis["PS4/PS5 .pkg (via Plugin)"]
```

For each platform, Cpp2IL needs to locate two critical components to populate `Cpp2IlRuntimeArgs`:
1. **IL2CPP Binary** (`PathToAssembly`): Contains the compiled machine code [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs:14]().
2. **IL2CPP Metadata** (`PathToMetadata`): Contains type information, usually `global-metadata.dat` [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs:15]().

Sources: [Cpp2IL/Program.cs:29-53](), [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs:7-26]()

## Platform-Specific File Structures

### Windows Games
The handler `HandleWindowsGamePath` searches for `GameAssembly.dll`. It identifies the executable by looking for `.exe` files that are not blacklisted (e.g., `UnityCrashHandler64.exe`) [Cpp2IL/Program.cs:202-212]().
- **Metadata Path**: `[GameName]_Data/il2cpp_data/Metadata/global-metadata.dat` [Cpp2IL/Program.cs:224]().

### macOS Games
The handler `HandleMacOSGamePath` expects a `.app` bundle structure [Cpp2IL/Program.cs:55-58]().
- **Binary Path**: `Contents/Frameworks/GameAssembly.dylib` [Cpp2IL/Program.cs:58]().
- **Executable Path**: `Contents/MacOS/[Executable]` [Cpp2IL/Program.cs:69]().
- **Metadata Path**: `Contents/Resources/Data/il2cpp_data/Metadata/global-metadata.dat` [Cpp2IL/Program.cs:71]().

### Linux Games
The handler `HandleLinuxGamePath` looks for `GameAssembly.so` [Cpp2IL/Program.cs:122-125]().
- **Binary Path**: `GameAssembly.so` [Cpp2IL/Program.cs:125]().
- **Metadata Path**: `[GameName]_Data/il2cpp_data/Metadata/global-metadata.dat` [Cpp2IL/Program.cs:141]().

Sources: [Cpp2IL/Program.cs:55-120](), [Cpp2IL/Program.cs:122-148](), [Cpp2IL/Program.cs:202-226](), [Cpp2IL.Core/Utils/MiscUtils.cs:234-242]()

## Working with Packaged Game Formats

For compressed formats, Cpp2IL extracts files to a temporary directory and tracks them in `PathsToDeleteOnExit` for cleanup [Cpp2IL/Program.cs:25-29]().

### Android APK / XAPK / APKM
- **Single APK**: `HandleSingleApk` extracts `libil2cpp.so` from the `lib/` directory, prioritizing architectures in the order: `arm64-v8a`, `armeabi-v7a`, `x86_64`, `x86` [Cpp2IL/Program.cs:268-295]().
- **Split APKs (XAPK/APKM)**: `HandleXapk` iterates through all contained APKs. It typically finds the metadata in the "base" or "main" APK and the binary in a "config" or architecture-specific APK [Cpp2IL/Program.cs:335-376]().

### iOS IPA / TIPA
The `HandleIpa` function extracts the contents of the `.ipa` (a zip archive). It locates the `.app` bundle inside the `Payload/` directory. The binary is usually found within `Frameworks/UnityFramework.framework/UnityFramework` [Cpp2IL/Program.cs:424-445]().

Sources: [Cpp2IL/Program.cs:268-306](), [Cpp2IL/Program.cs:335-422](), [Cpp2IL/Program.cs:424-488]()

## Path Resolution and Code Entities

The following diagram maps the natural language requirements for game file handling to the specific methods and classes in `Cpp2IL/Program.cs`.

Title: Path Resolution Code Entities
```mermaid
classDiagram
    class Program {
        <<static>>
        +ResolvePathsFromCommandLine(gamePath, inputExeName, args)
        -HandleMacOSGamePath(gamePath, exeName, args)
        -HandleLinuxGamePath(gamePath, exeName, args)
        -HandleWindowsGamePath(gamePath, exeName, args)
        -HandleSingleApk(gamePath, args)
        -HandleXapk(gamePath, args)
        -HandleIpa(gamePath, args)
    }
    class Cpp2IlRuntimeArgs {
        +string PathToAssembly
        +string PathToMetadata
        +UnityVersion UnityVersion
        +bool Valid
    }
    class Cpp2IlApi {
        <<static>>
        +DetermineUnityVersion(exePath, dataPath)
        +GetVersionFromGlobalGameManagers(bytes)
        +GetVersionFromDataUnity3D(stream)
    }

    Program ..> Cpp2IlRuntimeArgs : populates
    Program ..> Cpp2IlApi : calls for versioning
```

Sources: [Cpp2IL/Program.cs:29-53](), [Cpp2IL/Program.cs:81-114](), [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs:7-26](), [Cpp2IL.Core/Cpp2IlApi.cs:19-42]()

## Unity Version Detection

Cpp2IL requires the Unity version to correctly parse the metadata and binary registration structures. The detection heuristic follows a fallback chain:

1. **Binary Analysis**: `Cpp2IlApi.DetermineUnityVersion` attempts to find the version string within the Unity player executable or `GameAssembly` [Cpp2IL.Core/Cpp2IlApi.cs:34-35]().
2. **Metadata Files**: If binary analysis fails, it attempts to read from:
    - `globalgamemanagers` via `Cpp2IlApi.GetVersionFromGlobalGameManagers` [Cpp2IL.Core/Cpp2IlApi.cs:37-38]().
    - `data.unity3d` via `Cpp2IlApi.GetVersionFromDataUnity3D` [Cpp2IL.Core/Cpp2IlApi.cs:40-41]().
3. **User Prompt**: If automated methods fail (common on non-Windows platforms without assets), the CLI prompts for manual input [Cpp2IL/Program.cs:86-94]().

Sources: [Cpp2IL/Program.cs:81-118](), [Cpp2IL.Core/Cpp2IlApi.cs:34-42](), [LibCpp2IL/LibCpp2IlMain.cs:48-93]()

## Advanced Metadata Handling

### Obfuscated Metadata Support
Cpp2IL supports fixing mangled or encrypted metadata files through plugins. The `MfuscatorSupportPlugin` registers a metadata fixup function `TryFixupMfuscatorMetadata` [Cpp2IL.Plugin.Mfuscator/MfuscatorSupportPlugin.cs:51-54]().
- **XOR Key Derivation**: It derives keys by looking for known zero-byte patterns in the header [Cpp2IL.Plugin.Mfuscator/MfuscatorSupportPlugin.cs:78-103]().
- **Header Decryption**: Decrypts the metadata header using cyclic XOR rotations [Cpp2IL.Plugin.Mfuscator/MfuscatorSupportPlugin.cs:105-164]().
- **Section Reconstruction**: Heuristically finds paths through the metadata to reconstruct mangled section offsets [Cpp2IL.Plugin.Mfuscator/MfuscatorSupportPlugin.cs:166-170]().

Sources: [Cpp2IL.Plugin.Mfuscator/MfuscatorSupportPlugin.cs:51-170](), [Cpp2IL.Core/Cpp2IlApi.cs:51-74]()

## Plugin-Based File Handling

The resolution logic is extensible. If no built-in handler matches, Cpp2IL invokes `Cpp2IlPluginManager.TryProcessGamePath` [Cpp2IL/Program.cs:50]().

### Example: Orbis PKG (PS4/PS5)
The `OrbisPkgPlugin` (implemented in the `Cpp2IL.Plugin.OrbisPkg` project) handles PlayStation 4/5 package files.
- **Detection**: Checks for the Orbis PKG magic header.
- **Extraction**: Decrypts and extracts the necessary `global-metadata.dat` and the PRX binary to temporary paths.

Sources: [Cpp2IL/Program.cs:50-52](), [Cpp2IL.slnx:22]()

## Temporary File Management

When processing packaged formats (APK, IPA, PKG), Cpp2IL manages extracted files via `PathsToDeleteOnExit`.

1. **Extraction**: Files are extracted into temporary locations using `Path.GetTempFileName()` or dedicated temp directories.
2. **Tracking**: Extracted paths are added to the `PathsToDeleteOnExit` list [Cpp2IL/Program.cs:25]().
3. **Cleanup**: At application exit, Cpp2IL iterates through the list to delete all temporary artifacts.

Title: Temporary File Lifecycle
```mermaid
sequenceDiagram
    participant CLI as Program.cs
    participant Plugin as OrbisPkgPlugin
    participant Zip as System.IO.Compression
    participant FS as FileSystem

    CLI->>FS: Create Temp Directory/File
    alt Package is ZIP-based (APK/IPA)
        CLI->>Zip: Open Package
        Zip->>FS: Extract Binary & Metadata
    else Package is Plugin-handled (PKG)
        CLI->>Plugin: HandleGamePath()
        Plugin->>FS: Extract Binary & Metadata
    end
    CLI->>CLI: Add paths to PathsToDeleteOnExit
    Note over CLI: Run Analysis Pipeline
    CLI->>FS: Delete files in PathsToDeleteOnExit
```

Sources: [Cpp2IL/Program.cs:25-30]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core/Cpp2IlApi.cs](Cpp2IL.Core/Cpp2IlApi.cs)
- [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs](Cpp2IL.Core/Cpp2IlRuntimeArgs.cs)
- [Cpp2IL.Core/Extensions/MiscExtensions.cs](Cpp2IL.Core/Extensions/MiscExtensions.cs)
- [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/AssemblyAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/AssemblyAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/HasCustomAttributes.cs](Cpp2IL.Core/Model/Contexts/HasCustomAttributes.cs)
- [Cpp2IL.Core/Utils/MiscUtils.cs](Cpp2IL.Core/Utils/MiscUtils.cs)
- [Cpp2IL/CommandLineArgs.cs](Cpp2IL/CommandLineArgs.cs)
- [Cpp2IL/Program.cs](Cpp2IL/Program.cs)
- [LibCpp2IL/LibCpp2IlMain.cs](LibCpp2IL/LibCpp2IlMain.cs)
- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the core architecture of Cpp2IL, focusing on the fundamental components that enable it to analyze IL2CPP-compiled game code and reconstruct the original .NET assemblies. We cover the main API interface, the context hierarchy system, and how these components interact with the IL2CPP binary and metadata parsers.

For information about how the processing layers analyze code after initial parsing, see [Processing Layers](#6). For details on generating output files from the analysis, see [Output Formats](#7).

## System Overview

Cpp2IL's architecture follows a hierarchical pattern where IL2CPP-compiled binaries and metadata are processed through several layers to reconstruct the original .NET code structure. The system bridges the gap between raw machine code/metadata and a structured .NET model.

```mermaid
graph TD
    A["Cpp2IlApi"] --> B["LibCpp2IL"]
    A --> C["ApplicationAnalysisContext"]
    B --> D["Il2CppMetadata"]
    B --> E["Il2CppBinary"]
    E --> F["Platform-Specific Binary Parsers"]
    F --> G["PE (Windows)"]
    F --> H["ELF (Linux/Android)"]
    F --> I["Mach-O (macOS/iOS)"]
    F --> J["NSO (Nintendo Switch)"]
    F --> K["WASM (WebAssembly)"]
    C --> L["AssemblyAnalysisContext"]
    L --> M["TypeAnalysisContext"]
    M --> N["MethodAnalysisContext"]
    M --> O["FieldAnalysisContext"]
    M --> P["PropertyAnalysisContext"]
    M --> Q["EventAnalysisContext"]
    N --> R["ISIL (Instruction Set Independent Language)"]
```

Sources:
- [Cpp2IL.Core/Cpp2IlApi.cs:19-21]()
- [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:23-58]()

## Core API Interface

The `Cpp2IlApi` class serves as the primary entry point for initializing and using Cpp2IL functionality. It manages the current application state and provides methods for loading and processing IL2CPP binaries.

```mermaid
classDiagram
    class Cpp2IlApi {
        +CurrentAppContext: ApplicationAnalysisContext
        +RuntimeOptions: Cpp2IlRuntimeArgs
        +Init(pluginsDir: string)
        +DetermineUnityVersion(unityPlayerPath, gameDataPath)
        +ConfigureLib(allowUserToInputAddresses)
        +InitializeLibCpp2Il(assemblyPath, metadataPath, unityVersion)
        +ResetInternalState()
    }
```

Key methods include:
- `Init`: Initializes the API and loads plugins via `Cpp2IlPluginManager` [Cpp2IL.Core/Cpp2IlApi.cs:28-32]().
- `DetermineUnityVersion`: Attempts to identify the Unity version from binaries by calling into `LibCpp2IlMain` [Cpp2IL.Core/Cpp2IlApi.cs:34-35]().
- `InitializeLibCpp2Il`: Loads and initializes the IL2CPP binary and metadata, then triggers `OnLibInitialized` to create the application model [Cpp2IL.Core/Cpp2IlApi.cs:80-102]().
- `ResetInternalState`: Clears all loaded data and state, including `SharedState`, `MiscUtils`, and `AsmResolverUtils` [Cpp2IL.Core/Cpp2IlApi.cs:136-145]().

For details, see [Cpp2IL API](#3.1).

Sources:
- [Cpp2IL.Core/Cpp2IlApi.cs:19-176]()

## Initialization Flow

The following sequence diagram illustrates how Cpp2IL initializes and sets up its analysis environment, bridging the "Natural Language Space" (files on disk) to the "Code Entity Space" (Context objects).

```mermaid
sequenceDiagram
    participant Program as "Program.cs"
    participant Api as "Cpp2IlApi"
    participant Lib as "LibCpp2IlMain"
    participant AppCtx as "ApplicationAnalysisContext"
    
    Program->>Api: "InitializeLibCpp2Il(assemblyPath, metadataPath, unityVersion)"
    Api->>Api: "ConfigureLib()"
    Api->>Lib: "LoadFromFileAsContext(assemblyPath, metadataPath, unityVersion)"
    Lib-->>Api: "LibCpp2IlContext"
    Api->>Api: "OnLibInitialized(libContext)"
    Api->>AppCtx: "new ApplicationAnalysisContext(libContext)"
    AppCtx->>AppCtx: "Populate Assemblies & MethodsByAddress"
    Api-->>Program: "CurrentAppContext initialized"
```

Sources:
- [Cpp2IL/Program.cs:81-96]()
- [Cpp2IL.Core/Cpp2IlApi.cs:80-134]()
- [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:108-139]()

## Context Hierarchy

Cpp2IL uses a hierarchy of context objects to represent the IL2CPP application structure. This provides a type-safe, navigable representation that closely resembles the original .NET structure.

For a deep dive into the context types and their resolution logic, see [Analysis Context System](#3.2).

### Analysis Context Hierarchy

The hierarchy mirrors the structure of a managed application, starting from the `ApplicationAnalysisContext` down to individual parameters.

```mermaid
classDiagram
    class ApplicationAnalysisContext {
        +Binary: Il2CppBinary
        +Metadata: Il2CppMetadata
        +InstructionSet: Cpp2IlInstructionSet
        +Assemblies: List~AssemblyAnalysisContext~
        +MethodsByAddress: Dictionary~ulong, List~MethodAnalysisContext~~
        +ResolveContextForType(typeDef)
    }
    
    class AssemblyAnalysisContext {
        +Definition: Il2CppAssemblyDefinition
        +Types: List~TypeAnalysisContext~
        +ManifestModule: ModuleAnalysisContext
    }
    
    class TypeAnalysisContext {
        +Definition: Il2CppTypeDefinition
        +Methods: List~MethodAnalysisContext~
        +Fields: List~FieldAnalysisContext~
    }
    
    class MethodAnalysisContext {
        +UnderlyingPointer: ulong
        +Parameters: List~ParameterAnalysisContext~
    }
    
    ApplicationAnalysisContext "1" --> "*" AssemblyAnalysisContext
    AssemblyAnalysisContext "1" --> "*" TypeAnalysisContext
    TypeAnalysisContext "1" --> "*" MethodAnalysisContext
```

Sources:
- [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:23-95]()
- [Cpp2IL.Core/Model/Contexts/AssemblyAnalysisContext.cs:15-47]()
- [Cpp2IL.Core/Model/Contexts/HasCustomAttributes.cs:18-53]()

### Injected and Specialized Contexts

Cpp2IL supports specialized contexts for metadata that isn't a direct 1:1 mapping of a simple type definition, or for data injected during analysis.

- **Custom Attributes**: Handled via `HasCustomAttributes`, which manages the transition between pre-v29 generator functions and v29+ metadata blobs [Cpp2IL.Core/Model/Contexts/HasCustomAttributes.cs:18-53]().
- **Generic Instantiation**: Handled via `ConcreteGenericMethodAnalysisContext` for specific instantiations of generic methods [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:89]().
- **System Types**: The `SystemTypesContext` provides quick access to core types like `System.Object` or `System.String` [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:58]().

Sources:
- [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:144-188]()
- [Cpp2IL.Core/Model/Contexts/HasCustomAttributes.cs:88-150]()

## Method Analysis and Instruction Sets

The `ApplicationAnalysisContext` determines the `InstructionSet` based on the binary's `InstructionSetId` using the `InstructionSetRegistry` [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:114](). This architecture allows Cpp2IL to support multiple CPU architectures (x86, ARM, WASM) through a unified interface.

The system uses this to:
- Detect function boundaries and starts via `MiscUtils.InitFunctionStarts` [Cpp2IL.Core/Utils/MiscUtils.cs:144-153]().
- Resolve pointers for methods, including concrete generics [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:144-158]().
- Execute analysis in parallel or serial modes via `MiscUtils.ExecuteParallel` [Cpp2IL.Core/Utils/MiscUtils.cs:212-232]().

For details on the API and execution models, see [Cpp2IL API](#3.1).

Sources:
- [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:111-122]()
- [Cpp2IL.Core/Utils/MiscUtils.cs:156-202]()

## Summary

The core architecture of Cpp2IL provides a robust foundation for IL2CPP reverse engineering through:

1. A comprehensive API interface (`Cpp2IlApi`) for lifecycle management [Cpp2IL.Core/Cpp2IlApi.cs:19]().
2. A hierarchical context system (`ApplicationAnalysisContext` and children) for representing application structure [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:23]().
3. A flexible custom attribute system that adapts to IL2CPP version changes [Cpp2IL.Core/Model/Contexts/HasCustomAttributes.cs:94-105]().
4. Architecture-independent analysis abstraction via the `InstructionSet` system [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:53]().

---

# Page: Cpp2IL API

# Cpp2IL API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core/Cpp2IlApi.cs](Cpp2IL.Core/Cpp2IlApi.cs)
- [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs](Cpp2IL.Core/Cpp2IlRuntimeArgs.cs)
- [Cpp2IL.Core/Exceptions/DllSaveException.cs](Cpp2IL.Core/Exceptions/DllSaveException.cs)
- [Cpp2IL.Core/Exceptions/InstructionSetHandlerNotRegisteredException.cs](Cpp2IL.Core/Exceptions/InstructionSetHandlerNotRegisteredException.cs)
- [Cpp2IL.Core/Exceptions/LibCpp2ILInitializationException.cs](Cpp2IL.Core/Exceptions/LibCpp2ILInitializationException.cs)
- [Cpp2IL.Core/Exceptions/NodeConditionCalculationException.cs](Cpp2IL.Core/Exceptions/NodeConditionCalculationException.cs)
- [Cpp2IL.Core/Extensions/MiscExtensions.cs](Cpp2IL.Core/Extensions/MiscExtensions.cs)
- [Cpp2IL.Core/Model/Contexts/HasApplicationContext.cs](Cpp2IL.Core/Model/Contexts/HasApplicationContext.cs)
- [Cpp2IL.Core/SharedState.cs](Cpp2IL.Core/SharedState.cs)
- [Cpp2IL.Core/Utils/MiscUtils.cs](Cpp2IL.Core/Utils/MiscUtils.cs)
- [Cpp2IL/CommandLineArgs.cs](Cpp2IL/CommandLineArgs.cs)
- [Cpp2IL/Program.cs](Cpp2IL/Program.cs)
- [LibCpp2IL/InstructionSetId.cs](LibCpp2IL/InstructionSetId.cs)
- [LibCpp2IL/LibCpp2IlMain.cs](LibCpp2IL/LibCpp2IlMain.cs)
- [LibCpp2IL/Metadata/Il2CppEventDefinition.cs](LibCpp2IL/Metadata/Il2CppEventDefinition.cs)
- [LibCpp2IL/Metadata/Il2CppFieldRef.cs](LibCpp2IL/Metadata/Il2CppFieldRef.cs)
- [LibCpp2IL/Metadata/Il2CppPropertyDefinition.cs](LibCpp2IL/Metadata/Il2CppPropertyDefinition.cs)
- [README.md](README.md)

</details>



The Cpp2IL API provides the core programmatic interface for initializing, configuring, and interacting with the Cpp2IL reverse engineering system. It acts as the orchestration layer between the low-level binary parsing of `LibCpp2IL` and the high-level analysis contexts used for code recovery.

## Overview

The `Cpp2IlApi` class is the primary entry point. It manages the lifecycle of the analysis session, including plugin loading, Unity version detection, and the creation of the `ApplicationAnalysisContext`.

```mermaid
graph TD
    subgraph "Cpp2IL.Core.Cpp2IlApi"
        A["Cpp2IlApi"]
        B["Initialization Functions"]
        C["Version Detection"]
        D["Configuration"]
        E["State Management"]
        F["Execution Models"]
        
        A --> B
        A --> C
        A --> D
        A --> E
        A --> F
        
        B --> B1["Init()"]
        B --> B2["InitializeLibCpp2Il()"]
        
        C --> C1["DetermineUnityVersion()"]
        C --> C2["GetVersionFromGlobalGameManagers()"]
        
        D --> D1["ConfigureLib()"]
        
        E --> E1["CurrentAppContext"]
        E --> E2["ResetInternalState()"]

        F --> F1["ExecuteSerial()"]
        F --> F2["ExecuteParallel()"]
    end
```

Sources: [Cpp2IL.Core/Cpp2IlApi.cs:19-176](), [Cpp2IL.Core/Utils/MiscUtils.cs:204-232]()

## Key Components

### Application Context and Shared State
The `CurrentAppContext` property holds the `ApplicationAnalysisContext`, which represents the entire state of the loaded IL2CPP application [Cpp2IL.Core/Cpp2IlApi.cs:21](). During initialization, `Cpp2IlApi` populates `SharedState` with critical binary data, such as custom attribute generator start addresses extracted from the binary [Cpp2IL.Core/Cpp2IlApi.cs:127-128]().

```mermaid
graph LR
    subgraph "Data Flow: Code Entity Space"
        API["Cpp2IlApi.OnLibInitialized()"]
        BIN["LibCpp2IlContext.Binary"]
        META["LibCpp2IlContext.Metadata"]
        STATE["SharedState.AttributeGeneratorStarts"]
        CTX["ApplicationAnalysisContext"]

        API --> BIN
        API --> META
        BIN --> STATE
        API --> CTX
    end
```

Sources: [Cpp2IL.Core/Cpp2IlApi.cs:21](), [Cpp2IL.Core/Cpp2IlApi.cs:125-134](), [Cpp2IL.Core/SharedState.cs:11]()

### Initialization Lifecycle
Initialization occurs in two phases:
1.  **System Init**: `Init()` loads plugins from a specified directory (defaulting to "Plugins") via `Cpp2IlPluginManager` and initializes them [Cpp2IL.Core/Cpp2IlApi.cs:28-32]().
2.  **Library Init**: `InitializeLibCpp2Il()` configures global settings, loads the metadata and binary files via `LibCpp2IlMain.LoadFromFileAsContext` (or from byte arrays), and triggers `OnLibInitialized()` to build the `ApplicationAnalysisContext` [Cpp2IL.Core/Cpp2IlApi.cs:79-122]().

Sources: [Cpp2IL.Core/Cpp2IlApi.cs:28-32](), [Cpp2IL.Core/Cpp2IlApi.cs:79-134]()

## Utility Helpers (`MiscUtils`)

`MiscUtils` provides static helpers for low-level analysis tasks and execution flow management.

### Function Boundary Detection
Cpp2IL determines function boundaries by collecting all known entry points and sorting them. Entry points include Method Pointers from metadata, Concrete Generic Implementations, and Attribute Generators. `GetAddressOfNextFunctionStart` uses a binary search to find the end of a function by looking for the start of the next one in the binary.

| Method | Purpose |
| :--- | :--- |
| `InitFunctionStarts` | Aggregates `methodDefs`, `ConcreteGenericImplementations`, and `AttributeGeneratorStarts` [Cpp2IL.Core/Utils/MiscUtils.cs:144-153](). |
| `GetAddressOfNextFunctionStart` | Performs a binary search on `_allKnownFunctionStarts` to find the nearest subsequent address [Cpp2IL.Core/Utils/MiscUtils.cs:156-202](). |

Sources: [Cpp2IL.Core/Utils/MiscUtils.cs:144-202]()

### Execution Models
The API supports two execution models for processing large collections of data:
-   **Serial**: `ExecuteSerial<T>` processes items one by one using a standard `foreach` loop [Cpp2IL.Core/Utils/MiscUtils.cs:204-210]().
-   **Parallel**: `ExecuteParallel<T>` uses PLINQ (`AsParallel`) for multi-threaded analysis. In `DEBUG` mode with a debugger attached, it falls back to serial execution to simplify debugging [Cpp2IL.Core/Utils/MiscUtils.cs:212-232]().

Sources: [Cpp2IL.Core/Utils/MiscUtils.cs:204-232](), [Cpp2IL.Core/Cpp2IlApi.cs:25]()

## API Reference

### Version Detection
These methods wrap `LibCpp2IlMain` logic to identify the Unity version, which is required for correct metadata parsing.

-   `DetermineUnityVersion(unityPlayerPath, gameDataPath)`: Heuristic detection from engine binaries or assets [Cpp2IL.Core/Cpp2IlApi.cs:34-35](), [LibCpp2IL/LibCpp2IlMain.cs:49-94]().
-   `GetVersionFromGlobalGameManagers(ggmBytes)`: Extracts version strings from Unity's `globalgamemanagers` file [Cpp2IL.Core/Cpp2IlApi.cs:37-38](), [LibCpp2IL/LibCpp2IlMain.cs:101-127]().
-   `GetVersionFromDataUnity3D(fileStream)`: Extracts version from the `data.unity3d` bundle header [Cpp2IL.Core/Cpp2IlApi.cs:40-41](), [LibCpp2IL/LibCpp2IlMain.cs:135-166]().

### Configuration and State
-   `ConfigureLib(bool allowUserToInputAddresses)`: Sets global `LibCpp2IlMain.Settings`, including `MetadataFixupFunc` for plugin-based metadata decryption and attaching the `LibLogWriter` [Cpp2IL.Core/Cpp2IlApi.cs:43-77]().
-   `ResetInternalState()`: Clears `SharedState`, `MiscUtils` function caches, and `AsmResolverUtils` caches. This is essential when switching between game files or resetting the environment [Cpp2IL.Core/Cpp2IlApi.cs:136-145]().

### Miscellaneous Utilities
-   `TryGetLiteralAt(Il2CppBinary, ulong)`: Attempts to read a null-terminated UTF-8 or Unicode string from a raw virtual address in the binary [Cpp2IL.Core/Utils/MiscUtils.cs:78-106]().
-   `GetSlotNum(int offset, float version, bool is32Bit)`: Calculates a vtable slot index from a class offset based on the IL2CPP version [Cpp2IL.Core/Utils/MiscUtils.cs:108-123]().

## Error Handling

The API encapsulates initialization errors into specific exception types:
-   `LibCpp2ILInitializationException`: Thrown when `LibCpp2IlMain` fails to load the provided files, wrapping the inner exception [Cpp2IL.Core/Cpp2IlApi.cs:98-121]().
-   `SoftException`: Used in `Program.cs` for user-facing errors during path resolution or version detection [Cpp2IL/Program.cs:32-51]().

Sources: [Cpp2IL.Core/Exceptions/LibCpp2ILInitializationException.cs:5-6](), [Cpp2IL/Program.cs:32-51]()

## See Also
- [Analysis Context System](3.2)
- [Binary Parsers](4.2)
- [Plugin System](8)

---

# Page: Analysis Context System

# Analysis Context System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/ArrayTypeAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/ArrayTypeAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/AssemblyAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/AssemblyAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/AttributeGeneratorMethodAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/AttributeGeneratorMethodAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/BoxedTypeAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/BoxedTypeAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/ByRefTypeAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/ByRefTypeAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/ConcreteGenericMethodAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/ConcreteGenericMethodAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/CustomModifierTypeAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/CustomModifierTypeAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/EventAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/EventAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/FieldAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/FieldAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/GenericInstanceTypeAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/GenericInstanceTypeAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/GenericParameterTypeAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/GenericParameterTypeAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/HasCustomAttributes.cs](Cpp2IL.Core/Model/Contexts/HasCustomAttributes.cs)
- [Cpp2IL.Core/Model/Contexts/HasCustomAttributesAndName.cs](Cpp2IL.Core/Model/Contexts/HasCustomAttributesAndName.cs)
- [Cpp2IL.Core/Model/Contexts/InjectedAssemblyAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/InjectedAssemblyAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/InjectedMethodAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/InjectedMethodAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/InjectedParameterAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/InjectedParameterAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/InjectedTypeAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/InjectedTypeAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/NativeMethodAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/NativeMethodAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/ParameterAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/ParameterAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/PinnedTypeAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/PinnedTypeAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/PointerTypeAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/PointerTypeAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/PropertyAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/PropertyAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/ReferencedTypeAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/ReferencedTypeAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/SentinelTypeAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/SentinelTypeAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/SzArrayTypeAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/SzArrayTypeAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/TypeAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/TypeAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/WrappedTypeAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/WrappedTypeAnalysisContext.cs)
- [Cpp2IL.Core/Model/MultiAssemblyInjectedType.cs](Cpp2IL.Core/Model/MultiAssemblyInjectedType.cs)

</details>



The Analysis Context System is the core model that represents the structure of a loaded IL2CPP application within Cpp2IL. It provides a hierarchical, object-oriented representation of assemblies, types, methods, fields, properties, and events extracted from the metadata and binary. This system serves as the primary in-memory model used by processing layers and output formats to reason about the code.

## Overview

The system is rooted in the `ApplicationAnalysisContext`, which contains a collection of `AssemblyAnalysisContext` objects. Each assembly contains `TypeAnalysisContext` objects, which in turn contain members like `MethodAnalysisContext` and `FieldAnalysisContext`.

### Context Hierarchy Diagram

```mermaid
classDiagram
    class ApplicationAnalysisContext {
        +Il2CppBinary Binary
        +Il2CppMetadata Metadata
        +List~AssemblyAnalysisContext~ Assemblies
        +SystemTypesContext SystemTypes
        +ResolveContextForType(Il2CppTypeDefinition)
        +ResolveContextForMethod(Il2CppMethodDefinition)
    }
    
    class AssemblyAnalysisContext {
        +Il2CppAssemblyDefinition Definition
        +List~TypeAnalysisContext~ Types
        +Il2CppCodeGenModule CodeGenModule
        +ResolveIl2CppType(Il2CppType)
    }
    
    class TypeAnalysisContext {
        +Il2CppTypeDefinition Definition
        +List~MethodAnalysisContext~ Methods
        +List~FieldAnalysisContext~ Fields
        +List~PropertyAnalysisContext~ Properties
        +List~EventAnalysisContext~ Events
        +TypeAnalysisContext BaseType
    }
    
    class MethodAnalysisContext {
        +Il2CppMethodDefinition Definition
        +List~ParameterAnalysisContext~ Parameters
        +BinarySlice RawBytes
        +ISILControlFlowGraph ControlFlowGraph
    }

    ApplicationAnalysisContext "1" --> "*" AssemblyAnalysisContext : "Assemblies"
    AssemblyAnalysisContext "1" --> "*" TypeAnalysisContext : "Types"
    TypeAnalysisContext "1" --> "*" MethodAnalysisContext : "Methods"
    TypeAnalysisContext "1" --> "*" FieldAnalysisContext : "Fields"
    TypeAnalysisContext "1" --> "*" PropertyAnalysisContext : "Properties"
    TypeAnalysisContext "1" --> "*" EventAnalysisContext : "Events"
    MethodAnalysisContext "1" --> "*" ParameterAnalysisContext : "Parameters"
```
Sources: [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:23-63](), [Cpp2IL.Core/Model/Contexts/AssemblyAnalysisContext.cs:15-35](), [Cpp2IL.Core/Model/Contexts/TypeAnalysisContext.cs:17-49](), [Cpp2IL.Core/Model/Contexts/MethodAnalysisContext.cs:20-75]()

## Base Classes and Common Functionality

Most context classes inherit from `HasCustomAttributesAndName`, which provides standardized handling for metadata tokens, naming (including overrides), and custom attribute parsing.

| Class | Purpose | Key Properties |
| :--- | :--- | :--- |
| `HasToken` | Base for anything with a metadata token. | `Token`, `AppContext` |
| `HasCustomAttributes` | Manages raw attribute blobs and analyzed attributes. | `RawIl2CppCustomAttributeData`, `CustomAttributes` |
| `HasCustomAttributesAndName` | Adds name support with potential for renaming. | `Name`, `DefaultName`, `OverrideName` |

Sources: [Cpp2IL.Core/Model/Contexts/HasCustomAttributes.cs:18-53](), [Cpp2IL.Core/Model/Contexts/HasCustomAttributesAndName.cs:1-25]()

### Custom Attribute Initialization
The `InitCustomAttributeData` method in `HasCustomAttributes` handles the differences between IL2CPP versions. In v29+, it reads attribute blobs directly from the metadata using `GetV29BlobOffsets`. In older versions, it resolves the `Il2CppCustomAttributeTypeRange` and identifies the generator function.

Sources: [Cpp2IL.Core/Model/Contexts/HasCustomAttributes.cs:88-122](), [Cpp2IL.Core/Model/Contexts/HasCustomAttributes.cs:124-149]()

## Application and Assembly Contexts

### ApplicationAnalysisContext
The root context initializes the entire tree. It detects the `InstructionSet` via the `InstructionSetRegistry` and iterates through `Metadata.AssemblyDefinitions` to populate the `Assemblies` list. It also maintains a `MethodsByAddress` dictionary to facilitate looking up method contexts from binary addresses, including concrete generic methods.

Sources: [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:97-128](), [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:133-170]()

### AssemblyAnalysisContext
Represents a single DLL. It manages `TypeAnalysisContext` creation for every `Il2CppTypeDefinition` in its associated image. It also tracks the `Il2CppCodeGenModule` (for v24.2+) which contains pointers to method implementations and custom attribute generators.

Sources: [Cpp2IL.Core/Model/Contexts/AssemblyAnalysisContext.cs:180-201](), [Cpp2IL.Core/Model/Contexts/AssemblyAnalysisContext.cs:42-47]()

## Type and Member Contexts

### TypeAnalysisContext
This context represents a managed type. It lazily loads its `InterfaceContexts` and `GenericParameters`. It provides helper properties like `NamespaceAsSubdirs` for file system output and `UltimateDeclaringType` for resolving nesting hierarchies.

Sources: [Cpp2IL.Core/Model/Contexts/TypeAnalysisContext.cs:95-114](), [Cpp2IL.Core/Model/Contexts/TypeAnalysisContext.cs:183-195]()

### MethodAnalysisContext
Represents a method implementation. It provides access to:
- **RawBytes**: The machine code for the method, fetched as a `BinarySlice`.
- **BaseMethod**: Found by traversing the VTable of the declaring type's base types.
- **ISIL**: Stores the `ConvertedIsil` and `ControlFlowGraph` after analysis.

Sources: [Cpp2IL.Core/Model/Contexts/MethodAnalysisContext.cs:44-64](), [Cpp2IL.Core/Model/Contexts/MethodAnalysisContext.cs:160-194]()

### Field, Property, and Event Contexts
These contexts wrap their respective metadata definitions. `FieldAnalysisContext` manages the field's memory offset and constant values. `PropertyAnalysisContext` and `EventAnalysisContext` resolve their constituent methods (getters, setters, adders, etc.) from the declaring type.

Sources: [Cpp2IL.Core/Model/Contexts/FieldAnalysisContext.cs:56-64](), [Cpp2IL.Core/Model/Contexts/PropertyAnalysisContext.cs:87-96](), [Cpp2IL.Core/Model/Contexts/EventAnalysisContext.cs:87-97]()

## Generic Instantiation

Generic types and methods are represented by specialized contexts that "wrap" a base definition with concrete type arguments.

### ConcreteGenericMethodAnalysisContext
When a generic method is instantiated (e.g., `List<int>.Add`), a `ConcreteGenericMethodAnalysisContext` is created. It takes a `BaseMethodContext` and applies `GenericInstantiation.Instantiate` to the return type and parameters based on the provided `typeGenericParameters` and `methodGenericParameters`.

Sources: [Cpp2IL.Core/Model/Contexts/ConcreteGenericMethodAnalysisContext.cs:98-123]()

### Generic Mapping Logic

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserRef["'List of Strings'"]
    end

    subgraph "Code Entity Space"
        TypeRef["Il2CppType (IL2CPP_TYPE_GENERICINST)"]
        GITA["GenericInstanceTypeAnalysisContext"]
        BaseType["TypeAnalysisContext (List`1)"]
        ArgType["TypeAnalysisContext (String)"]
    end

    UserRef -->|Resolved by| TypeRef
    TypeRef -->|Instantiates| GITA
    GITA -->|Wraps| BaseType
    GITA -->|Arguments| ArgType
```
Sources: [Cpp2IL.Core/Model/Contexts/GenericInstanceTypeAnalysisContext.cs:11-41](), [Cpp2IL.Core/Model/Contexts/GenericInstanceTypeAnalysisContext.cs:83-96]()

## Injected Contexts

Cpp2IL allows "injecting" new types, methods, and fields that do not exist in the original metadata. These are used for attribute restoration or providing helper metadata.

- **InjectedTypeAnalysisContext**: A type created programmatically.
- **InjectedMethodAnalysisContext**: A method with an `UnderlyingPointer` of 0.
- **InjectedParameterAnalysisContext**: Parameters for injected methods.

Sources: [Cpp2IL.Core/Model/Contexts/InjectedMethodAnalysisContext.cs:6-30](), [Cpp2IL.Core/Model/Contexts/InjectedParameterAnalysisContext.cs:5-14]()

## Resolution API

The `ApplicationAnalysisContext` provides a suite of `ResolveContextFor*` methods to map LibCpp2IL metadata definitions back to their high-level analysis contexts.

### Context Resolution Mapping

```mermaid
flowchart LR
    subgraph "Metadata Definitions (LibCpp2IL)"
        ImgDef["Il2CppImageDefinition"]
        TypeDef["Il2CppTypeDefinition"]
        MethDef["Il2CppMethodDefinition"]
    end

    subgraph "Analysis Contexts (Cpp2IL.Core)"
        AsmCtx["AssemblyAnalysisContext"]
        TypeCtx["TypeAnalysisContext"]
        MethCtx["MethodAnalysisContext"]
    end

    ImgDef -->|ResolveContextForAssembly| AsmCtx
    TypeDef -->|ResolveContextForType| TypeCtx
    MethDef -->|ResolveContextForMethod| MethCtx
```
Sources: [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:190-213]()

### Key Resolution Functions
- **ResolveContextForAssembly**: Uses `AssembliesByImageDefinition` lookup.
- **ResolveContextForType**: Finds the declaring assembly and calls `GetTypeByDefinition`.
- **ResolveIl2CppType**: Converts a raw `Il2CppType` into a `TypeAnalysisContext`, handling pointers, arrays, and generic instances.

Sources: [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:190-195](), [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:208-213](), [Cpp2IL.Core/Utils/Il2CppTypeToContext.cs:15-50]()

---

# Page: LibCpp2IL

# LibCpp2IL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibCpp2IL/ClassReadingBinaryReader.cs](LibCpp2IL/ClassReadingBinaryReader.cs)
- [LibCpp2IL/Elf/ElfFile.cs](LibCpp2IL/Elf/ElfFile.cs)
- [LibCpp2IL/Il2CppBinary.cs](LibCpp2IL/Il2CppBinary.cs)
- [LibCpp2IL/LibCpp2IlUtils.cs](LibCpp2IL/LibCpp2IlUtils.cs)
- [LibCpp2IL/Metadata/Il2CppMetadata.cs](LibCpp2IL/Metadata/Il2CppMetadata.cs)
- [LibCpp2IL/Metadata/Il2CppMethodDefinition.cs](LibCpp2IL/Metadata/Il2CppMethodDefinition.cs)
- [LibCpp2IL/Metadata/Il2CppTypeDefinition.cs](LibCpp2IL/Metadata/Il2CppTypeDefinition.cs)
- [LibCpp2IL/NintendoSwitch/NsoFile.cs](LibCpp2IL/NintendoSwitch/NsoFile.cs)
- [LibCpp2IL/PE/PE.cs](LibCpp2IL/PE/PE.cs)
- [LibCpp2IL/Reflection/Il2CppParameterReflectionData.cs](LibCpp2IL/Reflection/Il2CppParameterReflectionData.cs)

</details>



LibCpp2IL is the core parsing library in the Cpp2IL project responsible for loading, analyzing, and extracting data from IL2CPP-compiled binaries and their associated metadata (`global-metadata.dat`). It provides a platform-agnostic interface for examining IL2CPP binaries across various formats while managing version-specific differences in the IL2CPP format (v23 through v108+).

For details on the metadata structures, see [Metadata System](#4.1). For details on specific file formats, see [Binary Parsers](#4.2).

## Library Architecture

The following diagram illustrates the relationship between the base reading classes, the format-specific binary parsers, and the metadata management system.

**LibCpp2IL Core Class Hierarchy**
```mermaid
classDiagram
    direction TB
    class ClassReadingBinaryReader {
        <<abstract>>
        +bool is32Bit
        +ulong PointerSize
        +ReadPrimitive(Type type)
        +ReadUnityCompressedUIntAtRawAddr()
    }
    class Il2CppBinary {
        <<abstract>>
        +InstructionSetId InstructionSetId
        +Init(LibCpp2IlContext context)
        +MapVirtualAddressToRaw(ulong uiAddr)
        +GetMethodPointer(int methodIndex, ...)
    }
    class Il2CppMetadata {
        +Il2CppTypeDefinition[] typeDefs
        +Il2CppMethodDefinition[] methodDefs
        +ReadFrom(byte[] bytes, UnityVersion unityVersion)$
        +GetStringFromIndex(int index)
    }
    class LibCpp2IlContext {
        +Il2CppBinary Binary
        +Il2CppMetadata Metadata
        +Initialize()
    }

    ClassReadingBinaryReader <|-- Il2CppBinary
    ClassReadingBinaryReader <|-- Il2CppMetadata
    Il2CppBinary <|-- PE
    Il2CppBinary <|-- ElfFile
    Il2CppBinary <|-- NsoFile
    
    LibCpp2IlContext o-- Il2CppBinary : manages
    LibCpp2IlContext o-- Il2CppMetadata : manages
    Il2CppBinary ..> Il2CppMetadata : references during Init
```
Sources: [LibCpp2IL/ClassReadingBinaryReader.cs:11-35](), [LibCpp2IL/Il2CppBinary.cs:13-73](), [LibCpp2IL/Metadata/Il2CppMetadata.cs:15-76](), [LibCpp2IL/PE/PE.cs:10-12](), [LibCpp2IL/Elf/ElfFile.cs:12-13](), [LibCpp2IL/NintendoSwitch/NsoFile.cs:11-12]().

## Core Components

### Binary Registration Structs
The library initializes by locating the `Il2CppCodeRegistration` and `Il2CppMetadataRegistration` structures within the binary. These structures act as the entry point for linking metadata definitions to actual executable code.

- **Initialization**: The `Init` method in `Il2CppBinary` triggers the search for these structs and populates internal caches like `_genericInsts` and `_methodPointers`. [LibCpp2IL/Il2CppBinary.cs:78-120]()
- **Fallback**: If standard search heuristics fail, the `OnRegistrationStructLocationFailure` event allows plugins to provide the addresses. [LibCpp2IL/Il2CppBinary.cs:108-113]()

Sources: [LibCpp2IL/Il2CppBinary.cs:15-120]().

### ClassReadingBinaryReader
This is the base class for all IL2CPP-related readers. It extends `EndianAwareBinaryReader` to provide support for:
- **Architecture Awareness**: Handles 32-bit vs 64-bit pointer sizes via `is32Bit` and `PointerSize`. [LibCpp2IL/ClassReadingBinaryReader.cs:20-23]()
- **Unity Compression**: Implements `ReadUnityCompressedUIntAtRawAddr` for reading variable-length integers used in metadata blobs and `ReadUnityCompressedIntAtRawAddr` for signed variants. [LibCpp2IL/ClassReadingBinaryReader.cs:80-157]()
- **Versioned Reading**: Supports reading objects that inherit from `ReadableClass`, allowing fields to be conditionally read based on the `MetadataVersion` using the `VersionAttribute`. [LibCpp2IL/ClassReadingBinaryReader.cs:164-181]()

Sources: [LibCpp2IL/ClassReadingBinaryReader.cs:11-200]().

## Data Representation

LibCpp2IL represents IL2CPP structures using classes that mirror the underlying C++ structs but add high-level properties for navigation.

| Class | Purpose | Key Property |
| :--- | :--- | :--- |
| `Il2CppTypeDefinition` | Represents a managed class/struct definition in metadata. | `Namespace`, `VTable`, `IsValueType` |
| `Il2CppMethodDefinition` | Represents a managed method definition. | `MethodPointer`, `Parameters`, `ReturnType` |
| `Il2CppParameterDefinition` | Represents a method parameter in metadata. | `typeIndex`, `nameIndex` |
| `Il2CppFieldDefinition` | Represents a class field in metadata. | `typeIndex`, `nameIndex` |

**Metadata to Binary Mapping**
```mermaid
graph LR
    subgraph "Metadata Space (global-metadata.dat)"
        MD["Il2CppMethodDefinition"]
        TD["Il2CppTypeDefinition"]
        MD_IDX["MethodIndex (Global)"]
    end

    subgraph "Code Entity Space (Binary)"
        MP["Method Implementation (Code Address)"]
        CGM["Il2CppCodeGenModule"]
        CR["Il2CppCodeRegistration"]
    end

    MD -- "MethodPointer (getter)" --> MP
    MD -- "token" --> CGM
    MD_IDX -- "Lookup in CodeGenModule" --> MP
    CR -- "genericMethodPointers" --> MP
    TD -- "CodeGenModule (getter)" --> CGM
```
Sources: [LibCpp2IL/Metadata/Il2CppMethodDefinition.cs:47-74](), [LibCpp2IL/Metadata/Il2CppTypeDefinition.cs:136-150](), [LibCpp2IL/Il2CppBinary.cs:130-140]().

## Version Compatibility

The library handles significant format shifts across Unity versions:
- **v24.2**: Introduced `Il2CppCodeGenModule`, moving method pointers from a single global array to per-assembly arrays. [LibCpp2IL/Metadata/Il2CppMetadata.cs:125]()
- **v27**: Removed `metadataUsageLists` and moved them to the binary. [LibCpp2IL/Metadata/Il2CppMetadata.cs:35-58]()
- **v29**: Overhauled custom attributes, moving from `Il2CppCustomAttributeTypeRange` to `Il2CppCustomAttributeDataRange`. [LibCpp2IL/Metadata/Il2CppMetadata.cs:33-51]()
- **v31**: Added `returnParameterToken` to the `Il2CppMethodDefinition` structure. [LibCpp2IL/Metadata/Il2CppMethodDefinition.cs:14]()
- **v108+**: Introduced variable-width indexing (`Il2CppVariableWidthIndex<T>`) and moved `methodSpecs` and `genericMethodTables` into the metadata file. [LibCpp2IL/Metadata/Il2CppMetadata.cs:40-55]()

Sources: [LibCpp2IL/Metadata/Il2CppMetadata.cs:15-154](), [LibCpp2IL/Metadata/Il2CppMethodDefinition.cs:9-28]().

## Reflection Helpers

The `LibCpp2ILUtils` class provides static methods to convert raw metadata indices and structures into human-readable or reflection-ready data.

- **Type Naming**: `GetTypeName` resolves `Il2CppType` or `Il2CppTypeDefinition` into strings, including generic parameters and namespace handling. [LibCpp2IL/LibCpp2ILUtils.cs:55-172]()
- **Default Values**: `GetDefaultValue` parses the raw data blob associated with fields or parameters to return actual objects (strings, primitives, etc.). [LibCpp2IL/LibCpp2ILUtils.cs:159-204]()

Sources: [LibCpp2IL/LibCpp2ILUtils.cs:12-204]().

---

# Page: Metadata System

# Metadata System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibCpp2IL/BinaryReaderHelpers.cs](LibCpp2IL/BinaryReaderHelpers.cs)
- [LibCpp2IL/BinaryStructures/Il2CppCodeRegistration.cs](LibCpp2IL/BinaryStructures/Il2CppCodeRegistration.cs)
- [LibCpp2IL/BinaryStructures/Il2CppMetadataRegistration.cs](LibCpp2IL/BinaryStructures/Il2CppMetadataRegistration.cs)
- [LibCpp2IL/BinaryStructures/Il2CppMethodSpec.cs](LibCpp2IL/BinaryStructures/Il2CppMethodSpec.cs)
- [LibCpp2IL/BinaryStructures/Il2CppRGCTXDefinition.cs](LibCpp2IL/BinaryStructures/Il2CppRGCTXDefinition.cs)
- [LibCpp2IL/BinaryStructures/Il2CppType.cs](LibCpp2IL/BinaryStructures/Il2CppType.cs)
- [LibCpp2IL/BinaryStructures/Il2CppTypeEnum.cs](LibCpp2IL/BinaryStructures/Il2CppTypeEnum.cs)
- [LibCpp2IL/ClassReadingBinaryReader.cs](LibCpp2IL/ClassReadingBinaryReader.cs)
- [LibCpp2IL/Cpp2IlMethodRef.cs](LibCpp2IL/Cpp2IlMethodRef.cs)
- [LibCpp2IL/EndianAwareBinaryReader.cs](LibCpp2IL/EndianAwareBinaryReader.cs)
- [LibCpp2IL/IIl2CppTokenProvider.cs](LibCpp2IL/IIl2CppTokenProvider.cs)
- [LibCpp2IL/LibCpp2IlContext.cs](LibCpp2IL/LibCpp2IlContext.cs)
- [LibCpp2IL/LibCpp2IlUtils.cs](LibCpp2IL/LibCpp2IlUtils.cs)
- [LibCpp2IL/Metadata/Il2CppAssemblyDefinition.cs](LibCpp2IL/Metadata/Il2CppAssemblyDefinition.cs)
- [LibCpp2IL/Metadata/Il2CppAssemblyNameDefinition.cs](LibCpp2IL/Metadata/Il2CppAssemblyNameDefinition.cs)
- [LibCpp2IL/Metadata/Il2CppCustomAttributeDataRange.cs](LibCpp2IL/Metadata/Il2CppCustomAttributeDataRange.cs)
- [LibCpp2IL/Metadata/Il2CppFieldDefaultValue.cs](LibCpp2IL/Metadata/Il2CppFieldDefaultValue.cs)
- [LibCpp2IL/Metadata/Il2CppGenericContainer.cs](LibCpp2IL/Metadata/Il2CppGenericContainer.cs)
- [LibCpp2IL/Metadata/Il2CppGenericParameter.cs](LibCpp2IL/Metadata/Il2CppGenericParameter.cs)
- [LibCpp2IL/Metadata/Il2CppGlobalMetadataHeader.cs](LibCpp2IL/Metadata/Il2CppGlobalMetadataHeader.cs)
- [LibCpp2IL/Metadata/Il2CppImageDefinition.cs](LibCpp2IL/Metadata/Il2CppImageDefinition.cs)
- [LibCpp2IL/Metadata/Il2CppInterfaceOffset.cs](LibCpp2IL/Metadata/Il2CppInterfaceOffset.cs)
- [LibCpp2IL/Metadata/Il2CppMetadata.cs](LibCpp2IL/Metadata/Il2CppMetadata.cs)
- [LibCpp2IL/Metadata/Il2CppMethodDefinition.cs](LibCpp2IL/Metadata/Il2CppMethodDefinition.cs)
- [LibCpp2IL/Metadata/Il2CppParameterDefaultValue.cs](LibCpp2IL/Metadata/Il2CppParameterDefaultValue.cs)
- [LibCpp2IL/Metadata/Il2CppParameterDefinition.cs](LibCpp2IL/Metadata/Il2CppParameterDefinition.cs)
- [LibCpp2IL/Metadata/Il2CppTypeDefinition.cs](LibCpp2IL/Metadata/Il2CppTypeDefinition.cs)
- [LibCpp2IL/Metadata/Il2CppVariableWidthIndex.cs](LibCpp2IL/Metadata/Il2CppVariableWidthIndex.cs)
- [LibCpp2IL/MetadataUsage.cs](LibCpp2IL/MetadataUsage.cs)
- [LibCpp2IL/MetadataUsageType.cs](LibCpp2IL/MetadataUsageType.cs)
- [LibCpp2IL/ReadableClass.cs](LibCpp2IL/ReadableClass.cs)
- [LibCpp2IL/Reflection/Il2CppParameterReflectionData.cs](LibCpp2IL/Reflection/Il2CppParameterReflectionData.cs)
- [LibCpp2IL/Reflection/Il2CppTypeReflectionData.cs](LibCpp2IL/Reflection/Il2CppTypeReflectionData.cs)
- [LibCpp2IL/Reflection/LibCpp2IlReflection.cs](LibCpp2IL/Reflection/LibCpp2IlReflection.cs)

</details>



The Metadata System is a critical component of Cpp2IL responsible for parsing, storing, and providing access to IL2CPP metadata. IL2CPP (Intermediate Language to C++) is Unity's technology that converts .NET assemblies to native C++ code. The metadata, typically found in `global-metadata.dat`, contains essential information about types, methods, fields, properties, and other .NET constructs, serving as the foundation for reconstructing original C# assemblies.

## Core Metadata Representation

The system is built around `Il2CppMetadata`, which inherits from `ClassReadingBinaryReader`. It represents the entire `global-metadata.dat` file in memory after parsing.

### Key Metadata Structures

```mermaid
classDiagram
    class "Il2CppMetadata" {
        +Il2CppGlobalMetadataHeader metadataHeader
        +Il2CppTypeDefinition[] typeDefs
        +Il2CppMethodDefinition[] methodDefs
        +Il2CppFieldDefinition[] fieldDefs
        +Il2CppStringLiteral[] stringLiterals
        +ReadFrom(byte[] bytes, UnityVersion unityVersion)$
    }
    
    class "Il2CppTypeDefinition" {
        +int NameIndex
        +int NamespaceIndex
        +uint Flags
        +ushort MethodCount
        +Il2CppVariableWidthIndex~Il2CppMethodDefinition~ FirstMethodIdx
        +IsValueType() bool
        +IsEnumType() bool
    }
    
    class "Il2CppMethodDefinition" {
        +int nameIndex
        +Il2CppVariableWidthIndex~Il2CppTypeDefinition~ declaringTypeIdx
        +Il2CppVariableWidthIndex~Il2CppType~ returnTypeIdx
        +ushort parameterCount
        +ulong MethodPointer
    }

    class "ReadableClass" {
        <<abstract>>
        +float MetadataVersion
        +Read(ClassReadingBinaryReader reader)*
    }
    
    "Il2CppMetadata" --|> "ClassReadingBinaryReader"
    "Il2CppTypeDefinition" --|> "ReadableClass"
    "Il2CppMethodDefinition" --|> "ReadableClass"
    "Il2CppMetadata" o-- "Il2CppTypeDefinition"
    "Il2CppMetadata" o-- "Il2CppMethodDefinition"
```

Sources:
- [LibCpp2IL/Metadata/Il2CppMetadata.cs:15-55]()
- [LibCpp2IL/Metadata/Il2CppTypeDefinition.cs:9-49]()
- [LibCpp2IL/Metadata/Il2CppMethodDefinition.cs:9-28]()
- [LibCpp2IL/ReadableClass.cs:1-10]()

## Variable-Width Indexing (v38+)

Starting with metadata version 38, IL2CPP introduced variable-width indices to save space. Instead of fixed 32-bit integers, indices into arrays (like `typeDefs` or `methodDefs`) can be 8, 16, or 32 bits wide depending on the total element count in that section [LibCpp2IL/Metadata/Il2CppVariableWidthIndex.cs:7-15]().

The `Il2CppVariableWidthIndex<T>` structure handles this transparently. It determines the byte size required to represent the count of a specific metadata section using `Il2CppMetadata.GetIndexWidth` [LibCpp2IL/Metadata/Il2CppMetadata.cs:85-93]().

- **v38**: Dynamic widths for `TypeDefinition`, `GenericContainer`, and `Type`.
- **v39**: Extended to `ParameterDefinition`.
- **v104**: Extended to `InterfaceIndex`, `EventIndex`, `PropertyIndex`, and `NestedTypeIndex`.
- **v105**: Extended to `MethodIndex`.

Sources:
- [LibCpp2IL/Metadata/Il2CppVariableWidthIndex.cs:1-105]()
- [LibCpp2IL/Metadata/Il2CppMetadata.cs:85-93]()

## Metadata Versioning Logic

IL2CPP metadata versions do not always increment linearly with Unity versions. `Il2CppMetadata.ReadFrom` contains complex heuristics to determine the "Actual Version" (e.g., 24.1, 24.2, 27.1) based on the Unity version string and internal version field [LibCpp2IL/Metadata/Il2CppMetadata.cs:95-165]().

| Version | Notable Change | Source |
| :--- | :--- | :--- |
| **v24.2** | RGCTX Definitions moved from metadata to binary | [LibCpp2IL/Metadata/Il2CppMetadata.cs:37]() |
| **v27** | Metadata Usage lists/pairs removed; moved to binary | [LibCpp2IL/Metadata/Il2CppMetadata.cs:35-36]() |
| **v29** | Custom Attribute Type Ranges replaced by `AttributeDataRanges` | [LibCpp2IL/Metadata/Il2CppMetadata.cs:33-51]() |
| **v31** | Added `returnParameterToken` to `Il2CppMethodDefinition` | [LibCpp2IL/Metadata/Il2CppMethodDefinition.cs:14]() |
| **v108** | RGCTX ranges and values moved back to metadata | [LibCpp2IL/Metadata/Il2CppMetadata.cs:43-45]() |

Sources:
- [LibCpp2IL/Metadata/Il2CppMetadata.cs:95-200]()

## Parsing and Representation

### ClassReadingBinaryReader
This specialized reader provides methods for reading Unity-specific data types, such as compressed integers (`ReadUnityCompressedIntAtRawAddr`) and variable-width indices [LibCpp2IL/ClassReadingBinaryReader.cs:81-157](). It maintains a `Position` and handles `EndianAwareBinaryReader` logic [LibCpp2IL/ClassReadingBinaryReader.cs:11-35](). It uses `InternalReadReadableClass<T>` to instantiate and initialize `ReadableClass` objects [LibCpp2IL/ClassReadingBinaryReader.cs:164-181]().

### Metadata Sections
`Il2CppMetadata` populates internal arrays representing the metadata's relational structure defined in `Il2CppGlobalMetadataHeader` [LibCpp2IL/Metadata/Il2CppGlobalMetadataHeader.cs:10-70]():
- **Images & Assemblies**: Scopes for types [LibCpp2IL/Metadata/Il2CppMetadata.cs:22-23]().
- **Type Definitions**: The core class/struct/enum data [LibCpp2IL/Metadata/Il2CppMetadata.cs:24]().
- **Member Definitions**: Methods, Fields, Properties, and Events [LibCpp2IL/Metadata/Il2CppMetadata.cs:27-32]().
- **Custom Attribute Data**: v29+ blob-based attribute data via `AttributeDataRanges` [LibCpp2IL/Metadata/Il2CppMetadata.cs:51]().

Sources:
- [LibCpp2IL/ClassReadingBinaryReader.cs:81-181]()
- [LibCpp2IL/Metadata/Il2CppMetadata.cs:21-70]()
- [LibCpp2IL/Metadata/Il2CppGlobalMetadataHeader.cs:10-70]()

## LibCpp2ILUtils Reflection Helpers

`LibCpp2ILUtils` provides static utility methods to bridge the gap between raw metadata indices and human-readable reflection data.

- **Type Naming**: `GetTypeName` resolves `Il2CppType` or `Il2CppTypeDefinition` into a string, handling namespaces, declaring types, and generic parameters [LibCpp2IL/LibCpp2IlUtils.cs:55-89]().
- **Default Values**: `GetDefaultValue` reads constant values for fields and parameters from the metadata's data blob, handling various `Il2CppTypeEnum` types like Booleans, Integers, and Strings [LibCpp2IL/LibCpp2IlUtils.cs:174-234]().
- **Reflection Data**: `GetTypeReflectionData` creates an `Il2CppTypeReflectionData` object used by higher-level Analysis Contexts.

Sources:
- [LibCpp2IL/LibCpp2IlUtils.cs:12-234]()

## Metadata Usage System

Metadata usages are points in the code where a metadata entity (like a `Type`, `MethodDef`, or `StringLiteral`) is referenced. 

```mermaid
flowchart TD
    subgraph "MetadataUsage.DecodeMetadataUsage"
        A["Encoded ulong"] --> B["Extract Type (bits 29-31)"]
        B --> C["Extract Index (bits 0-28)"]
        C --> D{"Version >= 27?"}
        D -- "Yes" --> E["Index >> 1"]
        D -- "No" --> F["Use raw Index"]
    end
    
    F & E --> G["Create MetadataUsage object"]
    
    G --> H["AsType()"]
    G --> I["AsMethod()"]
    G --> J["AsLiteral()"]
    
    H --> K["LibCpp2IlContext.Binary.GetType"]
    I --> L["LibCpp2IlContext.Metadata.GetMethodDefinitionFromIndex"]
    J --> M["LibCpp2IlContext.Metadata.GetStringLiteralFromIndex"]
```

In modern IL2CPP (v27+), these usages are often resolved via the `metadataUsageDic` or found in the binary's `MetadataRegistration` structure [LibCpp2IL/Metadata/Il2CppMetadata.cs:58]().

Sources:
- [LibCpp2IL/MetadataUsage.cs:157-183]()
- [LibCpp2IL/Metadata/Il2CppMetadata.cs:58]()

## Relationship with Binary System

While the metadata defines the *structure*, the `Il2CppBinary` defines the *implementation*. For example, `Il2CppMethodDefinition.MethodPointer` is resolved by calling into the binary using the method's index and the assembly's codegen module [LibCpp2IL/Metadata/Il2CppMethodDefinition.cs:47-74]().

```mermaid
sequenceDiagram
    participant M as "Il2CppMethodDefinition"
    participant B as "Il2CppBinary"
    participant Meta as "Il2CppMetadata"
    
    M->>M: get_MethodPointer()
    M->>B: GetCodegenModuleIndexByName(AsmName)
    B-->>M: asmIdx
    M->>B: GetMethodPointer(methodIndex, MethodIndex, asmIdx, token)
    B-->>M: 0xVirtualAddress
```

Sources:
- [LibCpp2IL/Metadata/Il2CppMethodDefinition.cs:47-74]()
- [LibCpp2IL/Metadata/Il2CppTypeDefinition.cs:136-138]()

---

# Page: Binary Parsers

# Binary Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibCpp2IL/BinarySearcher.cs](LibCpp2IL/BinarySearcher.cs)
- [LibCpp2IL/BinaryStructures/Il2CppArrayType.cs](LibCpp2IL/BinaryStructures/Il2CppArrayType.cs)
- [LibCpp2IL/BinaryStructures/Il2CppCodeGenModule.cs](LibCpp2IL/BinaryStructures/Il2CppCodeGenModule.cs)
- [LibCpp2IL/BinaryStructures/Il2CppGenericClass.cs](LibCpp2IL/BinaryStructures/Il2CppGenericClass.cs)
- [LibCpp2IL/BinaryStructures/Il2CppGenericContext.cs](LibCpp2IL/BinaryStructures/Il2CppGenericContext.cs)
- [LibCpp2IL/BinaryStructures/Il2CppGenericInst.cs](LibCpp2IL/BinaryStructures/Il2CppGenericInst.cs)
- [LibCpp2IL/Elf/ElfDynamicSymbol32.cs](LibCpp2IL/Elf/ElfDynamicSymbol32.cs)
- [LibCpp2IL/Elf/ElfDynamicSymbol64.cs](LibCpp2IL/Elf/ElfDynamicSymbol64.cs)
- [LibCpp2IL/Elf/ElfDynamicType.cs](LibCpp2IL/Elf/ElfDynamicType.cs)
- [LibCpp2IL/Elf/ElfFile.cs](LibCpp2IL/Elf/ElfFile.cs)
- [LibCpp2IL/Elf/ElfRelaEntry.cs](LibCpp2IL/Elf/ElfRelaEntry.cs)
- [LibCpp2IL/Elf/ElfSectionHeaderEntry.cs](LibCpp2IL/Elf/ElfSectionHeaderEntry.cs)
- [LibCpp2IL/Elf/IElfDynamicSymbol.cs](LibCpp2IL/Elf/IElfDynamicSymbol.cs)
- [LibCpp2IL/Extensions.cs](LibCpp2IL/Extensions.cs)
- [LibCpp2IL/Il2CppBinary.cs](LibCpp2IL/Il2CppBinary.cs)
- [LibCpp2IL/LibCpp2IlBinaryRegistry.cs](LibCpp2IL/LibCpp2IlBinaryRegistry.cs)
- [LibCpp2IL/MachO/MachOCpuSubtype.cs](LibCpp2IL/MachO/MachOCpuSubtype.cs)
- [LibCpp2IL/MachO/MachOCpuType.cs](LibCpp2IL/MachO/MachOCpuType.cs)
- [LibCpp2IL/MachO/MachODyldChainedFixupsHeader.cs](LibCpp2IL/MachO/MachODyldChainedFixupsHeader.cs)
- [LibCpp2IL/MachO/MachODyldChainedPtr.cs](LibCpp2IL/MachO/MachODyldChainedPtr.cs)
- [LibCpp2IL/MachO/MachODyldChainedPtr64Rebase.cs](LibCpp2IL/MachO/MachODyldChainedPtr64Rebase.cs)
- [LibCpp2IL/MachO/MachODyldChainedStartsInSegment.cs](LibCpp2IL/MachO/MachODyldChainedStartsInSegment.cs)
- [LibCpp2IL/MachO/MachODynamicLinkerCommand.cs](LibCpp2IL/MachO/MachODynamicLinkerCommand.cs)
- [LibCpp2IL/MachO/MachOExportEntry.cs](LibCpp2IL/MachO/MachOExportEntry.cs)
- [LibCpp2IL/MachO/MachOExportTrie.cs](LibCpp2IL/MachO/MachOExportTrie.cs)
- [LibCpp2IL/MachO/MachOFile.cs](LibCpp2IL/MachO/MachOFile.cs)
- [LibCpp2IL/MachO/MachOFileType.cs](LibCpp2IL/MachO/MachOFileType.cs)
- [LibCpp2IL/MachO/MachOHeader.cs](LibCpp2IL/MachO/MachOHeader.cs)
- [LibCpp2IL/MachO/MachOHeaderFlags.cs](LibCpp2IL/MachO/MachOHeaderFlags.cs)
- [LibCpp2IL/MachO/MachOLinkEditDataCommand.cs](LibCpp2IL/MachO/MachOLinkEditDataCommand.cs)
- [LibCpp2IL/MachO/MachOLoadCommand.cs](LibCpp2IL/MachO/MachOLoadCommand.cs)
- [LibCpp2IL/MachO/MachOSection.cs](LibCpp2IL/MachO/MachOSection.cs)
- [LibCpp2IL/MachO/MachOSectionFlags.cs](LibCpp2IL/MachO/MachOSectionFlags.cs)
- [LibCpp2IL/MachO/MachOSegmentCommand.cs](LibCpp2IL/MachO/MachOSegmentCommand.cs)
- [LibCpp2IL/MachO/MachOSymtabCommand.cs](LibCpp2IL/MachO/MachOSymtabCommand.cs)
- [LibCpp2IL/MachO/MachOUniversalFile.cs](LibCpp2IL/MachO/MachOUniversalFile.cs)
- [LibCpp2IL/MachO/MachOUniversalFileEntry.cs](LibCpp2IL/MachO/MachOUniversalFileEntry.cs)
- [LibCpp2IL/MachO/MachOUniversalHeader.cs](LibCpp2IL/MachO/MachOUniversalHeader.cs)
- [LibCpp2IL/Metadata/Il2CppCustomAttributeTypeRange.cs](LibCpp2IL/Metadata/Il2CppCustomAttributeTypeRange.cs)
- [LibCpp2IL/NintendoSwitch/NsoFile.cs](LibCpp2IL/NintendoSwitch/NsoFile.cs)
- [LibCpp2IL/NintendoSwitch/NsoHeader.cs](LibCpp2IL/NintendoSwitch/NsoHeader.cs)
- [LibCpp2IL/NintendoSwitch/NsoModHeader.cs](LibCpp2IL/NintendoSwitch/NsoModHeader.cs)
- [LibCpp2IL/PE/PE.cs](LibCpp2IL/PE/PE.cs)
- [LibCpp2IL/Wasm/WasmFile.cs](LibCpp2IL/Wasm/WasmFile.cs)
- [LibCpp2IL/Wasm/WasmMemoryBlock.cs](LibCpp2IL/Wasm/WasmMemoryBlock.cs)

</details>



## Introduction and Purpose

The Binary Parsers component in Cpp2IL is responsible for loading and analyzing platform-specific executable formats that contain IL2CPP-compiled code. This subsystem provides a unified interface for working with different binary formats while handling their individual peculiarities, such as endianness, pointer sizes, and memory layouts.

Binary Parsers serve as the foundation for extracting compiled code and data from IL2CPP applications with responsibilities including:

- Parsing platform-specific executable formats (PE, ELF, Mach-O, NSO, WASM).
- Mapping between virtual addresses (used at runtime) and raw file offsets.
- Locating IL2CPP `Il2CppCodeRegistration` and `Il2CppMetadataRegistration` structures using heuristics.
- Extracting method pointers, field offsets, and type information.
- Providing raw binary data for instruction disassembly.

Sources: [LibCpp2IL/Il2CppBinary.cs:13-49](), [LibCpp2IL/LibCpp2IlBinaryRegistry.cs:19-46]()

## Architecture Overview

The binary parser architecture is centered around the abstract `Il2CppBinary` class, which inherits from `ClassReadingBinaryReader`. This ensures that all parsers have built-in capabilities for structured data reading and endianness management.

### Class Hierarchy and Entity Mapping

The following diagram bridges the natural language concepts of platform formats to the specific code entities in the `LibCpp2IL` namespace.

```mermaid
classDiagram
    class Il2CppBinary {
        <<abstract>>
        +is32Bit: bool
        +InstructionSetId: InstructionSetId
        +Reader: ClassReadingBinaryReader
        +MapVirtualAddressToRaw(addr): long
        +MapRawAddressToVirtual(offset): ulong
        +Init(pCodeReg, pMetaReg, metadata): void
        +GetMethodPointer(method, methodIndex, imageIndex, methodToken): ulong
    }
    
    Il2CppBinary <|-- PE : "Windows (.dll/.exe)"
    Il2CppBinary <|-- ElfFile : "Linux/Android (.so)"
    Il2CppBinary <|-- MachOFile : "macOS/iOS (Mach-O)"
    Il2CppBinary <|-- NsoFile : "Nintendo Switch (NSO)"
    Il2CppBinary <|-- WasmFile : "WebAssembly (.wasm)"

    class PE {
        [LibCpp2IL.PE.PE]
    }
    class ElfFile {
        [LibCpp2IL.Elf.ElfFile]
    }
    class MachOFile {
        [LibCpp2IL.MachO.MachOFile]
    }
    class NsoFile {
        [LibCpp2IL.NintendoSwitch.NsoFile]
    }
    class WasmFile {
        [LibCpp2IL.Wasm.WasmFile]
    }
```

Sources: [LibCpp2IL/Il2CppBinary.cs:13-22](), [LibCpp2IL/PE/PE.cs:10-10](), [LibCpp2IL/Elf/ElfFile.cs:12-12](), [LibCpp2IL/MachO/MachOFile.cs:10-10](), [LibCpp2IL/NintendoSwitch/NsoFile.cs:11-11]()

## Supported Binary Formats

### PE (Windows)
The `LibCpp2IL.PE.PE` parser handles Windows Portable Executable files. It determines bitness (32/64) via the `fileHeader.Machine` field (`0x014c` for x86, `0x8664` for AMD64) [LibCpp2IL/PE/PE.cs:47-59](). It maps addresses by iterating through `peSectionHeaders` to find the section containing the target address [LibCpp2IL/PE/PE.cs:100-110](). It also supports loading the PE export table via `LoadPeExportTable` to resolve named functions [LibCpp2IL/PE/PE.cs:126-162]().

### ELF (Linux/Android)
The `LibCpp2IL.Elf.ElfFile` parser supports various architectures including x86, x64, ARM_V7, and ARM_V8 [LibCpp2IL/Elf/ElfFile.cs:160-167](). It handles complex ELF features like:
- **Relocations**: Processed via `ProcessRelocations()` to ensure pointers are correct in memory [LibCpp2IL/Elf/ElfFile.cs:108-113]().
- **Dynamic Section**: Reads the `PT_DYNAMIC` segment to find symbol tables and string tables [LibCpp2IL/Elf/ElfFile.cs:99-106]().
- **Initializers**: Processes `DT_INIT` and `DT_INIT_ARRAY` via `ProcessInitializers()` [LibCpp2IL/Elf/ElfFile.cs:132-137]().

### Mach-O (macOS/iOS)
The `LibCpp2IL.MachO.MachOFile` parser handles Apple's format. It includes support for **Chained Fixups** via `ApplyChainedFixups`, which is required for modern iOS/macOS binaries where pointers are encoded in a linked list format [LibCpp2IL/MachO/MachOFile.cs:90-92](). It resolves exports using `MachODynamicLinkerCommand` (DYLD info) [LibCpp2IL/MachO/MachOFile.cs:78-88]().

### NSO (Nintendo Switch)
The `LibCpp2IL.NintendoSwitch.NsoFile` parser handles Switch binaries. It specifically checks for compression flags in the `NsoHeader` (`_isTextCompressed`, etc.) and can decompress segments [LibCpp2IL/NintendoSwitch/NsoFile.cs:43-47](). It also locates the `NsoModHeader` to find the dynamic section and symbol tables [LibCpp2IL/NintendoSwitch/NsoFile.cs:98-121]().

### WASM (WebAssembly)
The `LibCpp2IL.Wasm.WasmFile` parser handles WebAssembly files. It utilizes a `WasmMemoryBlock` to simulate a linear memory space from the WASM data sections [LibCpp2IL/Wasm/WasmMemoryBlock.cs:14-35](). A critical feature is the `CalculateDynCallOffsets` function, which analyzes WASM function bodies to determine coefficients for `dynCall` wrappers, allowing Cpp2IL to map indirect calls back to IL2CPP method indices [LibCpp2IL/Wasm/WasmFile.cs:115-152]().

## Binary Searcher and Heuristics

When explicit pointers to registration structures are missing, the `BinarySearcher` class implements heuristics to locate them.

### Registration Location Flow
The `BinarySearcher` uses string and byte pattern matching to find the necessary IL2CPP structures.

```mermaid
flowchart TD
    subgraph "BinarySearcher Heuristics"
        FindMscorlib["FindAllStrings('mscorlib.dll\0')"]
        FindMscorlib --> MapVA["MapRawAddressToVirtual"]
        MapVA --> FindXrefs["FindAllMappedWords (X-Refs)"]
        FindXrefs --> CGMLookup["Find Codegen Module List"]
        CGMLookup --> Backtrack["Backtrack based on Metadata Version"]
        Backtrack --> Verify["Verify with Image Definition Counts"]
    end
```

| Method | Logic | Code Pointer |
| :--- | :--- | :--- |
| **FindCodeRegistrationPre2019** | Searches for the raw byte sequence of the method count. | [LibCpp2IL/BinarySearcher.cs:89-111]() |
| **FindCodeRegistrationPost2019** | Locates `mscorlib.dll` string, finds its `Il2CppCodeGenModule` via X-refs, and backtracks to the global list. | [LibCpp2IL/BinarySearcher.cs:114-155]() |
| **FindSequence** | Implements aligned byte sequence searching in the binary haystack. | [LibCpp2IL/BinarySearcher.cs:19-38]() |

Sources: [LibCpp2IL/BinarySearcher.cs:19-155]()

## Binary Registration and Fallbacks

Binary types are registered in the `LibCpp2IlBinaryRegistry`. When a file is loaded, the registry checks the magic bytes (e.g., `0x5A4D` for PE, `0x464c457f` for ELF) to select the correct parser [LibCpp2IL/LibCpp2IlBinaryRegistry.cs:21-46]().

### Stripped CodeReg Support
When the `Il2CppCodeRegistration` structure has been inlined or stripped by the compiler, the `Il2CppBinary` class provides an event `OnRegistrationStructLocationFailure`. Plugins can subscribe to this to provide fallback registration structures [LibCpp2IL/Il2CppBinary.cs:15-17]().

Sources: [LibCpp2IL/LibCpp2IlBinaryRegistry.cs:48-71](), [LibCpp2IL/Il2CppBinary.cs:108-117]()

## Binary Initialization and Data Flow

The `Init` method in `Il2CppBinary` is responsible for populating the binary's internal state using the registration structures.

```mermaid
flowchart TD
    subgraph "Il2CppBinary.Init"
        Start[FindCodeAndMetadataReg] --> ReadReg[Read Il2CppCodeRegistration & Il2CppMetadataRegistration]
        ReadReg --> GenericInst[Read Il2CppGenericInst Array]
        GenericInst --> GenericPtrs[Read Generic Method Pointers]
        GenericPtrs --> CGM[Read Il2CppCodeGenModules v24.2+]
        CGM --> Types[Read Il2CppType Array]
    end

    subgraph "Address Mapping"
        Types --> VA2Raw[MapVirtualAddressToRaw]
        VA2Raw --> Reader[ClassReadingBinaryReader]
    end
```

### Key Data Structures
- **Il2CppCodeRegistration**: Contains pointers to method pointers, generic method pointers, and `Il2CppCodeGenModule` arrays.
- **Il2CppCodeGenModule**: (v24.2+) Represents a single assembly's code metadata, including its own `methodPointers` and `RGCTXRanges` [LibCpp2IL/BinaryStructures/Il2CppCodeGenModule.cs:5-32]().
- **Il2CppBinary.ConcreteGenericMethods**: A dictionary mapping method definitions to their concrete generic implementations found in the binary [LibCpp2IL/Il2CppBinary.cs:23-24]().

Sources: [LibCpp2IL/Il2CppBinary.cs:78-153](), [LibCpp2IL/BinaryStructures/Il2CppCodeGenModule.cs:51-94]()

## Virtual Address Resolution Implementation

Every parser must implement `MapVirtualAddressToRaw` to allow the core library to read data at runtime addresses.

**Example: PE Parser Logic** [LibCpp2IL/PE/PE.cs:73-111]()
1. **Validation**: Ensure `uiAddr >= peImageBase`.
2. **RVA Calculation**: `addr = uiAddr - peImageBase`.
3. **Section Lookup**: Find the `SectionHeader` where `addr` falls between `VirtualAddress` and `VirtualAddress + VirtualSize`.
4. **Raw Offset**: `return addr - (section.VirtualAddress - section.PointerToRawData)`.

**Example: Mach-O Parser Logic** [LibCpp2IL/MachO/MachOFile.cs:102-113]()
1. **Section Lookup**: Find `MachOSection` where `s.Address <= uiAddr < s.Address + s.Size`.
2. **Raw Offset**: `return (long)(sec.Offset + (uiAddr - sec.Address))`.

Sources: [LibCpp2IL/PE/PE.cs:73-111](), [LibCpp2IL/MachO/MachOFile.cs:102-113](), [LibCpp2IL/Elf/ElfFile.cs:342-360]()

---

# Page: Instruction Set Translation

# Instruction Set Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core/Analysis/LocalVariables.cs](Cpp2IL.Core/Analysis/LocalVariables.cs)
- [Cpp2IL.Core/Analysis/MetadataInitGuardRemover.cs](Cpp2IL.Core/Analysis/MetadataInitGuardRemover.cs)
- [Cpp2IL.Core/Api/Cpp2IlInstructionSet.cs](Cpp2IL.Core/Api/Cpp2IlInstructionSet.cs)
- [Cpp2IL.Core/ISIL/Instruction.cs](Cpp2IL.Core/ISIL/Instruction.cs)
- [Cpp2IL.Core/IlGenerator.cs](Cpp2IL.Core/IlGenerator.cs)
- [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs](Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs)
- [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs](Cpp2IL.Core/InstructionSets/X86InstructionSet.cs)

</details>



The Instruction Set Translation system in Cpp2IL is responsible for converting architecture-specific machine code (x86/x64, ARM64, ARMv7, WebAssembly) into a unified intermediate representation called ISIL (Instruction Set Independent Language). This abstraction layer enables Cpp2IL to analyze IL2CPP-compiled binaries from any platform using a consistent set of algorithms.

For information about the specific ISIL language itself, see [Instruction Set Independent Language (ISIL)](#5.1). For details on how specific CPUs are handled, see [Architecture-Specific Instruction Sets](#5.2).

## System Architecture

The Instruction Set Translation system is built around the abstract `Cpp2IlInstructionSet` class [Cpp2IL.Core/Api/Cpp2IlInstructionSet.cs:10-83](), which defines the interface that all architecture-specific translators must implement. The system follows a clear workflow to convert native instructions to ISIL.

### Translation Workflow
```mermaid
flowchart TD
    A["MethodAnalysisContext [MethodAnalysisContext.cs]"] --> B["Cpp2IlInstructionSet.GetRawBytesForMethod()"]
    B --> C["Native Instructions (Iced/Disarm/WasmDisassembler)"]
    C --> D["Architecture-Specific Translator [NewArmV8InstructionSet.cs]"]
    D --> E["ISIL Instruction [Instruction.cs]"]
    E --> F["Jump Resolution [X86InstructionSet.cs:75-96]"]
    F --> G["Final ISIL Representation"]
    G --> H["Control Flow Graph [ISILControlFlowGraph.cs]"]
```

Sources:
- [Cpp2IL.Core/Api/Cpp2IlInstructionSet.cs:10-35]()
- [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:54-99]()
- [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:139-166]()
- [Cpp2IL.Core/ISIL/Instruction.cs:10-57]()

## Core Components

The translation system consists of several key components that bridge native code to the analysis engine:

### Instruction Translation Class Hierarchy
```mermaid
classDiagram
    class "Cpp2IlInstructionSet" {
        <<abstract>>
        +GetRawBytesForMethod(context, isAttributeGenerator) BinarySlice
        +GetIsilFromMethod(context) List~Instruction~
        +CreateKeyFunctionAddressesInstance() BaseKeyFunctionAddresses
        +PrintAssembly(context) string
    }
    
    class "X86InstructionSet" {
        +GetRawBytesForMethod()
        +GetIsilFromMethod()
        -FormatInstruction()
    }
    
    class "NewArmV8InstructionSet" {
        +GetRawBytesForMethod()
        +GetIsilFromMethod()
        -NormalizeRegister()
    }
    
    class "Instruction" {
        +OpCode OpCode
        +OperandList Operands
        +GetSources()
        +Destination
    }
    
    "Cpp2IlInstructionSet" <|-- "X86InstructionSet"
    "Cpp2IlInstructionSet" <|-- "NewArmV8InstructionSet"
    "X86InstructionSet" ..> "Instruction" : creates
    "NewArmV8InstructionSet" ..> "Instruction" : creates
```

Sources:
- [Cpp2IL.Core/Api/Cpp2IlInstructionSet.cs:10-83]()
- [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:15-167]()
- [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:14-166]()
- [Cpp2IL.Core/ISIL/Instruction.cs:10-134]()

## Translation Process

The translation process involves several steps:

1.  **Raw Byte Extraction**: Retrieving the raw machine code bytes via `GetRawBytesForMethod`. For x86, this uses `X86Utils.GetRawManagedOrCaCacheGenMethodBody` [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:40](). For ARM64, it uses `NewArm64Utils.GetArm64MethodBodyAtVirtualAddress` [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:61]().
2.  **Disassembly**: Converting bytes to native architecture-specific instructions (e.g., using `Iced` for x86 [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:145]() or `Disarm` for ARM64 [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:99]()).
3.  **ISIL Construction**: Mapping each native instruction to ISIL `Instruction` objects with a specific `OpCode` [Cpp2IL.Core/ISIL/Instruction.cs:14-25]().
4.  **Jump Resolution**: Resolving relative jump targets by matching target addresses against the list of disassembled instruction addresses [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:75-96]().
5.  **Local Variable Analysis**: Converting registers and memory operands into `LocalVariable` instances via `LocalVariables.CreateAll` [Cpp2IL.Core/Analysis/LocalVariables.cs:16-69]().
6.  **Metadata Cleanup**: Removing IL2CPP-specific boilerplate like runtime metadata initialization guards using `MetadataInitGuardRemover` [Cpp2IL.Core/Analysis/MetadataInitGuardRemover.cs:13-31]().

## X86/X64 Instruction Translation

The `X86InstructionSet` handles translation for Intel/AMD architectures. It maps complex x86 instructions into simpler ISIL equivalents using the `Iced` library [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:9-15]().

### X86 Mapping Examples
- **Instruction Iteration**: Uses `X86Utils.Iterate(context)` to process native instructions [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:48-59]().
- **Return Handling**: Automatically appends ISIL `Return` instructions if missing, using `rax` or `xmm0` based on the return type [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:63-73]().
- **Calling Conventions**: Uses `X64CallingConventionResolver` to resolve parameter operands [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:19-21, 104-107]().

Sources:
- [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:15-107]()
- [Cpp2IL.Core/Analysis/LocalVariables.cs:150-156]()

## ARM64 Instruction Translation

The `NewArmV8InstructionSet` handles ARM64 (AArch64). It includes sophisticated logic for ARM-specific patterns like `ADRP` (Address Page) and `BL` (Branch with Link) [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:112-126]().

### ARM64 Specifics
- **ADRP Tracking**: The translator uses a `ThreadStatic` dictionary `adrpOffsets` to track page offsets during disassembly [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:16-17, 143-147]().
- **Register Normalization**: Maps various ARM64 register widths (W, X, V, D, S, H, B) to a normalized ISIL register name (e.g., `W0` and `X0` both map to `X0`) [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:26-36]().
- **Throw Helper Inspection**: Scans instruction windows to identify data references and call targets for exception handling analysis [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:81-137]().

Sources:
- [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:14-166]()
- [Cpp2IL.Core/Analysis/LocalVariables.cs:85-146]()

## ISIL Operation Set

ISIL provides a set of universal mnemonics defined in the `OpCode` enum. These cover:
- **Data**: `Move`, `Phi`, `Newobj`, `Box` [Cpp2IL.Core/ISIL/Instruction.cs:94-115]()
- **Arithmetic**: `Add`, `Subtract`, `Multiply`, `Divide`, `Modulo`, `ShiftLeft`, `ShiftRight` [Cpp2IL.Core/ISIL/Instruction.cs:96-102, 159-162]()
- **Logic**: `And`, `Or`, `Xor`, `Not`, `Negate` [Cpp2IL.Core/ISIL/Instruction.cs:103-107]()
- **Control Flow**: `Call`, `CallVoid`, `Return`, `Jump`, `ConditionalJump`, `IndirectJump`, `Throw` [Cpp2IL.Core/ISIL/Instruction.cs:34-41, 123-132]()
- **Comparison**: `CheckEqual`, `CheckGreater`, `CheckLess`, `CheckNotEqual`, `CheckGreaterOrEqual`, `CheckLessOrEqual` [Cpp2IL.Core/ISIL/Instruction.cs:108-113]()

For a full list of opcodes and operand types, see [Instruction Set Independent Language (ISIL)](#5.1).

## Architecture Support Details

The `InstructionSetRegistry` manages the mapping between binary architectures and these translation classes. Each architecture also implements a `BaseKeyFunctionAddresses` class to find critical IL2CPP functions like `il2cpp_codegen_initialize_method` [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:42]().

For details on specific architecture implementations, see [Architecture-Specific Instruction Sets](#5.2).

---

# Page: Instruction Set Independent Language (ISIL)

# Instruction Set Independent Language (ISIL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core.Tests/Graphing/BasicGraph.cs](Cpp2IL.Core.Tests/Graphing/BasicGraph.cs)
- [Cpp2IL.Core.Tests/Graphing/ExceptionThrowingGraph.cs](Cpp2IL.Core.Tests/Graphing/ExceptionThrowingGraph.cs)
- [Cpp2IL.Core/Analysis/KeyFunctionRecovery.cs](Cpp2IL.Core/Analysis/KeyFunctionRecovery.cs)
- [Cpp2IL.Core/Analysis/LocalVariables.cs](Cpp2IL.Core/Analysis/LocalVariables.cs)
- [Cpp2IL.Core/Analysis/RgctxResolver.cs](Cpp2IL.Core/Analysis/RgctxResolver.cs)
- [Cpp2IL.Core/Analysis/SsaForm.cs](Cpp2IL.Core/Analysis/SsaForm.cs)
- [Cpp2IL.Core/Analysis/StackAnalyzer.cs](Cpp2IL.Core/Analysis/StackAnalyzer.cs)
- [Cpp2IL.Core/Analysis/ThrowHelperRecovery.cs](Cpp2IL.Core/Analysis/ThrowHelperRecovery.cs)
- [Cpp2IL.Core/Graphs/BlockType.cs](Cpp2IL.Core/Graphs/BlockType.cs)
- [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs](Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs)
- [Cpp2IL.Core/ISIL/AddressOf.cs](Cpp2IL.Core/ISIL/AddressOf.cs)
- [Cpp2IL.Core/ISIL/Instruction.cs](Cpp2IL.Core/ISIL/Instruction.cs)
- [Cpp2IL.Core/ISIL/OpCode.cs](Cpp2IL.Core/ISIL/OpCode.cs)
- [Cpp2IL.Core/IlGenerator.cs](Cpp2IL.Core/IlGenerator.cs)
- [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs](Cpp2IL.Core/InstructionSets/X86InstructionSet.cs)
- [Cpp2IL.Core/Model/Contexts/RgctxTableTypeAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/RgctxTableTypeAnalysisContext.cs)

</details>



## Purpose and Overview

The Instruction Set Independent Language (ISIL) is the central intermediate representation (IR) used by Cpp2IL to abstract away CPU architecture differences. By translating machine code (x86, ARM, WASM) into a common set of opcodes, the analysis engine can perform high-level tasks—such as control flow graph (CFG) generation, stack analysis, and type propagation—in an architecture-agnostic manner.

Sources: [Cpp2IL.Core/ISIL/OpCode.cs:5-129](), [Cpp2IL.Core/ISIL/Instruction.cs:10-25]()

## ISIL Architecture

The pipeline transforms raw instructions into a structured graph where registers are replaced by locals and memory offsets are resolved to fields.

Title: ISIL Transformation Pipeline
```mermaid
flowchart TD
    subgraph "Translation Layer"
        A["Machine Code"] --> B["InstructionSet.GetIsilFromMethod"]
        B --> C["ISIL Instruction List"]
    end

    subgraph "Graph & Analysis"
        C --> D["ISILControlFlowGraph"]
        D --> E["StackAnalyzer.Analyze"]
        E --> F["SsaForm.Build"]
        F --> G["LocalVariables.CreateAll"]
    end

    subgraph "High-Level Recovery"
        G --> H["KeyFunctionRecovery.Run"]
        H --> I["RgctxResolver.Run"]
    end

    subgraph "Output Layer"
        I --> J["IlGenerator.GenerateIl"]
        I --> K["IsilDumpOutputFormat"]
        I --> L["ControlFlowGraphOutputFormat"]
    end
```
Sources: [Cpp2IL.Core/Analysis/StackAnalyzer.cs:28-53](), [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:48-69](), [Cpp2IL.Core/Analysis/LocalVariables.cs:16-69](), [Cpp2IL.Core/Analysis/SsaForm.cs:28-41](), [Cpp2IL.Core/Analysis/KeyFunctionRecovery.cs:39-59]()

## Core Components

### ISIL Instructions and Opcodes
The `Instruction` class represents a single IR operation. Each instruction consists of an `OpCode` and a list of `Operands`.

- **OpCode**: An enum defining the operation. Key values include `Move`, `Phi`, `Call`, `Add`, `Jump`, `ConditionalJump`, `Newobj`, `Box`, and `Throw`. [Cpp2IL.Core/ISIL/OpCode.cs:9-129]()
- **Operands**: Can be `Register`, `MemoryOperand`, `StackOffset`, `LocalVariable`, or immediate constants (integers, strings, types). [Cpp2IL.Core/ISIL/Instruction.cs:209-215]()
- **Flow Properties**: `IsFallThrough` identifies if execution continues to the next instruction (false for `Return`, `Jump`, `ConditionalJump`, `IndirectJump`, or `Throw`). `IsCall` identifies invocation instructions. [Cpp2IL.Core/ISIL/Instruction.cs:34-41]()

### Operand Types
ISIL uses a flexible operand system to represent various data locations:
- **Register**: Represents a CPU register (e.g., `rax`, `x0`). [Cpp2IL.Core/Analysis/LocalVariables.cs:22-27]()
- **MemoryOperand**: Represents an address calculation `[Base + Index * Scale + Addend]`. [Cpp2IL.Core/Analysis/LocalVariables.cs:50-65]()
- **StackOffset**: A relative offset on the stack, resolved by the `StackAnalyzer` into absolute positions. [Cpp2IL.Core/Analysis/StackAnalyzer.cs:120-136]()
- **LocalVariable**: A high-level representation of a value, often mapped from a register or stack slot. It includes metadata like `IsThis`, `IsReturn`, and `IsMethodInfo`. [Cpp2IL.Core/Analysis/LocalVariables.cs:72-146]()

Sources: [Cpp2IL.Core/ISIL/Instruction.cs:10-108](), [Cpp2IL.Core/Analysis/StackAnalyzer.cs:116-137]()

## Control Flow Analysis

### ISILControlFlowGraph
The `ISILControlFlowGraph` organizes instructions into `Block` objects. It identifies basic block boundaries based on jumps and calls.

- **Block Types**: Blocks are categorized via `BlockType` (e.g., `Entry`, `Exit`, `TailCall`). [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:50-60](), [Cpp2IL.Core/Analysis/StackAnalyzer.cs:166-176]()
- **Graph Cleanup**: The CFG provides methods to `RemoveUnreachableBlocks`, `RemoveNops`, and `RemoveEmptyBlocks` to simplify the representation before higher-level analysis. [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:87-232]()

Sources: [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:8-13](), [Cpp2IL.Core/Analysis/StackAnalyzer.cs:32-37]()

### Analysis Layers
1. **StackAnalyzer**: Simulates stack pointer shifts (`OpCode.ShiftStack`) and frame aliases to resolve `StackOffset` operands. It performs a graph traversal to ensure stack balance. [Cpp2IL.Core/Analysis/StackAnalyzer.cs:57-97](), [Cpp2IL.Core/Analysis/StackAnalyzer.cs:142-183]()
2. **SsaForm**: Converts the graph into minimal Static Single Assignment form using the Cytron et al. algorithm. It inserts `OpCode.Phi` functions at dominance frontiers. [Cpp2IL.Core/Analysis/SsaForm.cs:9-41]()
3. **LocalVariables**: Maps versioned registers and stack slots to `LocalVariable` instances, assigning names based on IL2CPP parameters and return values. [Cpp2IL.Core/Analysis/LocalVariables.cs:30-82]()

Sources: [Cpp2IL.Core/Analysis/StackAnalyzer.cs:9-53](), [Cpp2IL.Core/Analysis/SsaForm.cs:169-200]()

## Advanced Recovery Logic

Title: High-Level ISIL Enrichment
```mermaid
classDiagram
    class KeyFunctionRecovery {
        +Run(MethodAnalysisContext)
        -RewriteObjectNew()
        -RewriteBox()
        -RewriteRaiseException()
    }
    class RgctxResolver {
        +Run(MethodAnalysisContext)
        -ResolveTypeEntry()
        -ResolveMethodEntry()
    }
    class ThrowHelperRecovery {
        +GetThrownException()
        +IsExceptionRaiser()
        +ReadCStringAtVirtualAddress()
    }
    KeyFunctionRecovery ..> ThrowHelperRecovery : uses
    RgctxResolver ..> GenericInstantiation : uses
```

### Key Function Recovery
Maps low-level calls to internal IL2CPP functions to high-level ISIL opcodes:
- `il2cpp_codegen_object_new` -> `OpCode.Newobj`. [Cpp2IL.Core/Analysis/KeyFunctionRecovery.cs:169-178]()
- `il2cpp_raise_exception` -> `OpCode.Throw`. [Cpp2IL.Core/Analysis/KeyFunctionRecovery.cs:67-79]()
- `il2cpp_value_box` -> `OpCode.Box`. [Cpp2IL.Core/Analysis/KeyFunctionRecovery.cs:81-89]()

### RGCTX Resolution
Follows the runtime generic context chain to resolve generic types and methods. It maps memory loads from `MethodInfo` or `Il2CppClass` pointers to `RuntimeClassTypeAnalysisContext` or `MethodRgctxTableTypeAnalysisContext`. [Cpp2IL.Core/Analysis/RgctxResolver.cs:14-69]()

### Throw Helper Recovery
Identifies exception-throwing stubs by scanning for C-strings in the binary that end in "Exception" and tracing call targets to native exception raisers. [Cpp2IL.Core/Analysis/ThrowHelperRecovery.cs:13-29](), [Cpp2IL.Core/Analysis/ThrowHelperRecovery.cs:99-106]()

Sources: [Cpp2IL.Core/Analysis/KeyFunctionRecovery.cs:14-38](), [Cpp2IL.Core/Analysis/RgctxResolver.cs:88-122](), [Cpp2IL.Core/Analysis/ThrowHelperRecovery.cs:33-54]()

## Output Generation

### IlGenerator (CIL)
Translates the enriched ISIL graph into .NET CIL. It maps `LocalVariable` instances to `CilLocalVariable` and emits instructions using `AsmResolver`. [Cpp2IL.Core/IlGenerator.cs:36-67](), [Cpp2IL.Core/IlGenerator.cs:103-118]()

### ISIL Visualization
The IR can be dumped as text for debugging or exported as a Control Flow Graph (DOT format) to visualize block transitions and instruction flow. [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:15-44]()

Sources: [Cpp2IL.Core/IlGenerator.cs:15-34](), [Cpp2IL.Core/IlGenerator.cs:133-160]()

---

# Page: Architecture-Specific Instruction Sets

# Architecture-Specific Instruction Sets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [Cpp2IL.Core/Analysis/LocalVariables.cs](Cpp2IL.Core/Analysis/LocalVariables.cs)
- [Cpp2IL.Core/Analysis/MetadataInitGuardRemover.cs](Cpp2IL.Core/Analysis/MetadataInitGuardRemover.cs)
- [Cpp2IL.Core/Api/Cpp2IlInstructionSet.cs](Cpp2IL.Core/Api/Cpp2IlInstructionSet.cs)
- [Cpp2IL.Core/Graphs/Block.cs](Cpp2IL.Core/Graphs/Block.cs)
- [Cpp2IL.Core/ISIL/Instruction.cs](Cpp2IL.Core/ISIL/Instruction.cs)
- [Cpp2IL.Core/Il2CppApiFunctions/Arm64KeyFunctionAddresses.cs](Cpp2IL.Core/Il2CppApiFunctions/Arm64KeyFunctionAddresses.cs)
- [Cpp2IL.Core/Il2CppApiFunctions/BaseKeyFunctionAddresses.cs](Cpp2IL.Core/Il2CppApiFunctions/BaseKeyFunctionAddresses.cs)
- [Cpp2IL.Core/Il2CppApiFunctions/Il2CppApiFunction.cs](Cpp2IL.Core/Il2CppApiFunctions/Il2CppApiFunction.cs)
- [Cpp2IL.Core/Il2CppApiFunctions/NewArm64KeyFunctionAddresses.cs](Cpp2IL.Core/Il2CppApiFunctions/NewArm64KeyFunctionAddresses.cs)
- [Cpp2IL.Core/Il2CppApiFunctions/WasmKeyFunctionAddresses.cs](Cpp2IL.Core/Il2CppApiFunctions/WasmKeyFunctionAddresses.cs)
- [Cpp2IL.Core/Il2CppApiFunctions/X86KeyFunctionAddresses.cs](Cpp2IL.Core/Il2CppApiFunctions/X86KeyFunctionAddresses.cs)
- [Cpp2IL.Core/IlGenerator.cs](Cpp2IL.Core/IlGenerator.cs)
- [Cpp2IL.Core/InstructionSets/Arm64InstructionSet.cs](Cpp2IL.Core/InstructionSets/Arm64InstructionSet.cs)
- [Cpp2IL.Core/InstructionSets/ArmV7InstructionSet.cs](Cpp2IL.Core/InstructionSets/ArmV7InstructionSet.cs)
- [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs](Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs)
- [Cpp2IL.Core/InstructionSets/WasmInstructionSet.cs](Cpp2IL.Core/InstructionSets/WasmInstructionSet.cs)
- [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs](Cpp2IL.Core/InstructionSets/X86InstructionSet.cs)
- [Cpp2IL.Core/OutputFormats/IsilDumpOutputFormat.cs](Cpp2IL.Core/OutputFormats/IsilDumpOutputFormat.cs)
- [Cpp2IL.Core/Utils/Arm64CallingConventionResolver.cs](Cpp2IL.Core/Utils/Arm64CallingConventionResolver.cs)
- [Cpp2IL.Core/Utils/Arm64Utils.cs](Cpp2IL.Core/Utils/Arm64Utils.cs)
- [Cpp2IL.Core/Utils/ArmV7Utils.cs](Cpp2IL.Core/Utils/ArmV7Utils.cs)
- [Cpp2IL.Core/Utils/BaseCallingConventionResolver.cs](Cpp2IL.Core/Utils/BaseCallingConventionResolver.cs)
- [Cpp2IL.Core/Utils/NewArm64Utils.cs](Cpp2IL.Core/Utils/NewArm64Utils.cs)
- [Cpp2IL.Core/Utils/WasmUtils.cs](Cpp2IL.Core/Utils/WasmUtils.cs)
- [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs](Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs)
- [LibCpp2IL/Wasm/WasmDynCallCoefficients.cs](LibCpp2IL/Wasm/WasmDynCallCoefficients.cs)
- [LibCpp2IL/Wasm/WasmElementSection.cs](LibCpp2IL/Wasm/WasmElementSection.cs)
- [LibCpp2IL/Wasm/WasmElementSegment.cs](LibCpp2IL/Wasm/WasmElementSegment.cs)
- [LibCpp2IL/Wasm/WasmExportEntry.cs](LibCpp2IL/Wasm/WasmExportEntry.cs)
- [LibCpp2IL/Wasm/WasmExternalKind.cs](LibCpp2IL/Wasm/WasmExternalKind.cs)
- [LibCpp2IL/Wasm/WasmFunctionDefinition.cs](LibCpp2IL/Wasm/WasmFunctionDefinition.cs)
- [LibCpp2IL/Wasm/WasmFunctionSection.cs](LibCpp2IL/Wasm/WasmFunctionSection.cs)
- [LibCpp2IL/Wasm/WasmGlobalEntry.cs](LibCpp2IL/Wasm/WasmGlobalEntry.cs)
- [LibCpp2IL/Wasm/WasmGlobalSection.cs](LibCpp2IL/Wasm/WasmGlobalSection.cs)
- [LibCpp2IL/Wasm/WasmImportEntry.cs](LibCpp2IL/Wasm/WasmImportEntry.cs)
- [LibCpp2IL/Wasm/WasmSection.cs](LibCpp2IL/Wasm/WasmSection.cs)
- [LibCpp2IL/Wasm/WasmTableSection.cs](LibCpp2IL/Wasm/WasmTableSection.cs)
- [WasmDisassembler/Disassembler.cs](WasmDisassembler/Disassembler.cs)
- [WasmDisassembler/LEB128.cs](WasmDisassembler/LEB128.cs)
- [WasmDisassembler/WasmInstruction.cs](WasmDisassembler/WasmInstruction.cs)

</details>



## Purpose and Overview

This document describes the architecture-specific instruction set system in Cpp2IL, which enables the tool to analyze and translate machine code from different CPU architectures into a common intermediate representation (ISIL). This subsystem is critical for supporting IL2CPP-compiled games across multiple platforms including Windows (x86/x64), macOS/iOS/Linux (x86/x64/ARM64), WebAssembly, and mobile platforms (ARMv7).

The system is designed around the `InstructionSetRegistry`, which maps architecture identifiers to specific `Cpp2IlInstructionSet` implementations.

Sources: [Cpp2IL.Core/Api/Cpp2IlInstructionSet.cs:10-83](), [Cpp2IL.Core/Api/InstructionSetRegistry.cs:1-40]()

## Architecture Overview

The architecture-specific instruction sets in Cpp2IL form a translation layer between native machine code and ISIL (Instruction Set Independent Language). This design enables Cpp2IL to support multiple CPU architectures while keeping the higher-level analysis and output generation code architecture-agnostic.

### Instruction Set Translation Flow

```mermaid
flowchart LR
    subgraph "Native Machine Code"
        X86["X86/X64 (Iced)"]
        ARM64["ARM64 (Disarm)"]
        WASM["WebAssembly (WasmDisassembler)"]
        ARMV7["ARMv7"]
    end

    subgraph "Architecture-Specific Translators"
        XIS["X86InstructionSet"]
        AVIS["NewArmV8InstructionSet"]
        WIS["WasmInstructionSet"]
        AV7["ArmV7InstructionSet"]
    end

    subgraph "Common Intermediate Layer"
        ISIL["ISIL Instructions"]
    end

    subgraph "Analysis Layer"
        FLOW["ISILControlFlowGraph"]
        CALL["CallAnalysisProcessingLayer"]
    end

    X86 --> XIS
    ARM64 --> AVIS
    WASM --> WIS
    ARMV7 --> AV7
    
    XIS --> ISIL
    AVIS --> ISIL
    WIS --> ISIL
    AV7 --> ISIL
    
    ISIL --> FLOW
    FLOW --> CALL
```

Sources: [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:15-99](), [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:14-153](), [Cpp2IL.Core/InstructionSets/WasmInstructionSet.cs:14-60](), [Cpp2IL.Core/InstructionSets/ArmV7InstructionSet.cs:1-40]()

## Instruction Set Base Class

All architecture-specific instruction sets derive from the abstract `Cpp2IlInstructionSet` base class. This class defines the core interface for byte retrieval, ISIL generation, and key function address detection.

```mermaid
classDiagram
    class Cpp2IlInstructionSet {
        <<abstract>>
        +GetRawBytesForMethod(MethodAnalysisContext, bool) BinarySlice
        +GetIsilFromMethod(MethodAnalysisContext) List~Instruction~
        +CreateKeyFunctionAddressesInstance() BaseKeyFunctionAddresses
        +PrintAssembly(MethodAnalysisContext) string
        +GetThunkTarget(ApplicationAnalysisContext, ulong) ulong
        +CallingConventionResolver BaseCallingConventionResolver
    }
    
    class X86InstructionSet {
        +GetIsilFromMethod(MethodAnalysisContext) List~Instruction~
        -ConvertInstructionStatement(Instruction, List, List, MethodAnalysisContext) void
    }
    
    class NewArmV8InstructionSet {
        +GetIsilFromMethod(MethodAnalysisContext) List~Instruction~
        -ConvertInstructionStatement(Arm64Instruction, List, List, MethodAnalysisContext) void
    }
    
    class WasmInstructionSet {
        +GetRawBytesForMethod(MethodAnalysisContext, bool) BinarySlice
    }
    
    Cpp2IlInstructionSet <|-- X86InstructionSet
    Cpp2IlInstructionSet <|-- NewArmV8InstructionSet
    Cpp2IlInstructionSet <|-- WasmInstructionSet
```

Sources: [Cpp2IL.Core/Api/Cpp2IlInstructionSet.cs:10-83](), [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:15-16](), [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:14-15]()

## X86/X64 Instruction Set

The `X86InstructionSet` uses the `Iced` library to decode and translate x86/x64 machine code.

### Implementation Details
- **Disassembly**: Uses `X86Utils.Iterate` and `Iced.Intel.Decoder` to process bytes [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:48-59]().
- **ISIL Mapping**: `ConvertInstructionStatement` maps `Mnemonic` types to ISIL `OpCode` values. For example, `Mnemonic.Mov`, `Mnemonic.Movzx`, and `Mnemonic.Movaps` are all mapped to `ISIL.OpCode.Move` [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:59-61]().
- **Thunk Detection**: `GetThunkTarget` decodes the start of a function to see if it immediately performs an `UnconditionalBranch` (JMP) to another location [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:109-135]().
- **Internal Call Targets**: `GetInternalCallTarget` scans a method body for a tail-call (unconditional branch) that exits the method's address range [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:137-167]().

Sources: [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:15-195](), [Cpp2IL.Core/Il2CppApiFunctions/X86KeyFunctionAddresses.cs:10-120]()

## ARM64 Instruction Set (NewArmV8InstructionSet)

ARM64 support is powered by the `Disarm` library, providing high-performance disassembly and mnemonic mapping.

### Key Features
- **ADRP Tracking**: Uses a `ThreadStatic` dictionary `adrpOffsets` to track the page addresses loaded by `ADRP` instructions, allowing subsequent `LDR` or `ADD` instructions to resolve absolute virtual addresses [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:16-18]().
- **Register Normalization**: The `NormalizeRegister` method maps various ARM64 register widths (W, X, V, D, S, H, B) to a standardized string format (e.g., `X0`, `V0`) for the ISIL `Register` operand [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:26-36]().
- **Branch Resolution**: After generating ISIL, the set iterates through `Jump` and `ConditionalJump` instructions to replace raw address operands with references to the target ISIL `Instruction` objects [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:166-187]().
- **Throw Helper Inspection**: `InspectPotentialThrowHelper` scans a limited window (48 instructions) to identify `ADRP`/`ADD` data references and `BL` call targets, used to find exception-throwing patterns [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:81-137]().

Sources: [Cpp2IL.Core/InstructionSets/NewArmV8InstructionSet.cs:14-190](), [Cpp2IL.Core/Il2CppApiFunctions/NewArm64KeyFunctionAddresses.cs:79-85]()

## WebAssembly Instruction Set

WebAssembly is handled via the `WasmDisassembler` library. Unlike register-based architectures, WASM is stack-based, which influences how signatures and function bodies are processed.

### Wasm Signature Reconstruction
WASM function exports in IL2CPP use a mangled signature format (e.g., `viffiiii`). `WasmUtils.BuildSignature` reconstructs these signatures from `MethodAnalysisContext` to find the correct WASM function index [Cpp2IL.Core/Utils/WasmUtils.cs:19-24]().

### DynCall Remapping
Some WASM binaries obfuscate exported names. `WasmUtils.ExtractAndParseDynCallRemaps` uses regex to extract remapping logic from the `framework.js` file, mapping obfuscated names back to standard `dynCall_` signatures [Cpp2IL.Core/Utils/WasmUtils.cs:124-147]().

Sources: [Cpp2IL.Core/InstructionSets/WasmInstructionSet.cs:14-60](), [Cpp2IL.Core/Utils/WasmUtils.cs:14-122](), [LibCpp2IL/Wasm/WasmFunctionDefinition.cs:1-20]()

## Key Function Address Detection

Each architecture implements `BaseKeyFunctionAddresses` to locate internal IL2CPP VM functions (e.g., `Object::IsInst`) required for analysis.

| Architecture | Implementation Class | Detection Strategy |
| :--- | :--- | :--- |
| **x86/x64** | `X86KeyFunctionAddresses` | Scans `.text` for `Jmp`/`Call` instructions. Identifies thunks by checking for `0xCC` (INT3) padding [Cpp2IL.Core/Il2CppApiFunctions/X86KeyFunctionAddresses.cs:44-89](). |
| **ARM64** | `NewArm64KeyFunctionAddresses` | Disassembles the entire primary executable section. Identifies function starts by `BL` targets or instructions following a `RET` [Cpp2IL.Core/Il2CppApiFunctions/NewArm64KeyFunctionAddresses.cs:13-44](). |
| **WASM** | `WasmKeyFunctionAddresses` | Uses exported function names and signature matching to identify core VM functions [Cpp2IL.Core/Il2CppApiFunctions/BaseKeyFunctionAddresses.cs:80-128](). |

### Common Detection Heuristics
All architectures share `BaseKeyFunctionAddresses` logic to find `il2cpp_codegen_initialize_runtime_metadata` by inspecting the body of `System.Exception::get_Message`, which typically calls the metadata initialization function as its first operation [Cpp2IL.Core/Il2CppApiFunctions/BaseKeyFunctionAddresses.cs:130-161]().

Sources: [Cpp2IL.Core/Il2CppApiFunctions/BaseKeyFunctionAddresses.cs:15-56](), [Cpp2IL.Core/Il2CppApiFunctions/X86KeyFunctionAddresses.cs:10-120](), [Cpp2IL.Core/Il2CppApiFunctions/NewArm64KeyFunctionAddresses.cs:9-140]()

---

# Page: Processing Layers

# Processing Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core/Cpp2IlApi.cs](Cpp2IL.Core/Cpp2IlApi.cs)
- [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs](Cpp2IL.Core/Cpp2IlRuntimeArgs.cs)
- [Cpp2IL.Core/Extensions/MiscExtensions.cs](Cpp2IL.Core/Extensions/MiscExtensions.cs)
- [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs](Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs)
- [Cpp2IL.Core/ProcessingLayers/NativeMethodDetectionProcessingLayer.cs](Cpp2IL.Core/ProcessingLayers/NativeMethodDetectionProcessingLayer.cs)
- [Cpp2IL.Core/Utils/AttributeInjectionUtils.cs](Cpp2IL.Core/Utils/AttributeInjectionUtils.cs)
- [Cpp2IL.Core/Utils/MiscUtils.cs](Cpp2IL.Core/Utils/MiscUtils.cs)
- [Cpp2IL/CommandLineArgs.cs](Cpp2IL/CommandLineArgs.cs)
- [Cpp2IL/Program.cs](Cpp2IL/Program.cs)
- [LibCpp2IL/LibCpp2IlMain.cs](LibCpp2IL/LibCpp2IlMain.cs)
- [README.md](README.md)

</details>



Processing layers are a fundamental component in Cpp2IL's analysis pipeline. They represent discrete phases of code analysis that transform IL2CPP compiled binaries into enriched metadata and understandable .NET structures. Each layer performs a specific task in the reverse engineering process, building upon the `ApplicationAnalysisContext` populated during the initial load [Cpp2IL.Core/Cpp2IlApi.cs:130-134]().

## Overview

The processing layer system provides a modular approach to IL2CPP analysis. It operates on the analysis context hierarchy (Assemblies, Types, Methods) to inject metadata, resolve cross-references, and handle architecture-specific artifacts.

1.  **Progressive Refinement**: Layers add information like call graphs and attributes.
2.  **Isolation**: Specific concerns (like native method detection) are kept in separate classes.
3.  **Extensibility**: New analysis techniques can be added via the plugin system.

**Analysis Pipeline Mapping**
```mermaid
flowchart TD
    subgraph "Code Entity Space"
        A["ApplicationAnalysisContext"]
        B["AssemblyAnalysisContext"]
        C["TypeAnalysisContext"]
        D["MethodAnalysisContext"]
    end

    A -->|"Contains"| B
    B -->|"Contains"| C
    C -->|"Contains"| D

    subgraph "Natural Language Pipeline"
        P1["PreProcess Phase"]
        P2["Process Phase"]
    end

    D --> P1
    P1 -->|"Layer Registration List"| P2
    
    subgraph "System Processing Layers"
        L1["CallAnalysisProcessingLayer"]
        L2["NativeMethodDetectionProcessingLayer"]
        L3["AttributeInjectorProcessingLayer"]
    end

    P2 --> L1 & L2 & L3
    
    L1 -->|"Injects"| CA["Call Analysis Attributes"]
    L2 -->|"Creates"| NM["NativeMethodAnalysisContext"]
    L3 -->|"Parses"| CAB["Custom Attribute Blobs"]
```
Sources: [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:15-28](), [Cpp2IL.Core/ProcessingLayers/NativeMethodDetectionProcessingLayer.cs:12-18](), [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs:19-20]()

## Two-Pass Architecture

Processing layers are executed in a two-pass system managed by the core engine:

1.  **Pre-processing phase**: Layers can implement `PreProcess` to inspect the environment and potentially modify the list of layers that will run (e.g., adding dependencies or removing redundant layers).
2.  **Main processing phase**: Layers implement `Process` to perform the actual analysis. This often involves iterating over all `MethodAnalysisContext` objects in the `ApplicationAnalysisContext` [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:25-28]().

**Execution Lifecycle**
```mermaid
sequenceDiagram
    participant PC as "Processing Controller"
    participant Layer as "Cpp2IlProcessingLayer"
    participant AppCtx as "ApplicationAnalysisContext"
    
    PC->>Layer: PreProcess(appCtx, layerList)
    Note over Layer: Can add/remove layers from list
    
    loop For each Layer in list
        PC->>Layer: Process(appCtx, progressCallback)
        Layer->>AppCtx: Access Methods/Types
        Layer->>AppCtx: Inject Metadata/Attributes
    end
```
Sources: [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:15-28](), [Cpp2IL.Core/ProcessingLayers/NativeMethodDetectionProcessingLayer.cs:12-51]()

## Key Processing Components

### Call Analysis
The `CallAnalysisProcessingLayer` is responsible for reconstructing the relationship between methods. It uses the `InstructionSet` to get ISIL (Instruction Set Independent Language) for each method [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:72-73]() and identifies `OpCode.Call` or `OpCode.CallVoid` instructions [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:94-99](). It injects attributes such as `CallsAttribute`, `CalledByAttribute`, and `CallerCountAttribute` into the generated metadata [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:32-44]().

For details, see [Call Analysis](#6.1).

### Attribute Injection
Attributes in IL2CPP are stored in complex metadata structures (or generated by code in older versions). The `AttributeInjectorProcessingLayer` handles the injection of technical metadata such as `FieldOffsetAttribute`, `AddressAttribute`, and `TokenAttribute`. It uses `AttributeInjectionUtils` to create the necessary `InjectedTypeAnalysisContext` and `InjectedMethodAnalysisContext` to represent these attributes across all assemblies.

For details, see [Attribute Injection](#6.2).

## System and Generic Resolution
During processing, layers frequently need to resolve types to their context. `SystemTypesContext` provides a central cache for core types (like `System.Object` or `System.Int32`), while `AttributeInjectionUtils` facilitates the application of `AttributeUsageAttribute` to injected types to ensure they are valid for the .NET runtime [Cpp2IL.Core/Utils/AttributeInjectionUtils.cs:92-110]().

**Metadata Injection Logic**
```mermaid
flowchart LR
    subgraph "Injection API"
        A1["appContext.InjectTypeIntoAllAssemblies"] -->|"Creates"| A2["MultiAssemblyInjectedType"]
        A2 -->|"InjectConstructor"| A3["InjectedMethodAnalysisContext"]
        A2 -->|"InjectFieldToAllAssemblies"| A4["InjectedFieldAnalysisContext"]
    end

    subgraph "Metadata Space"
        B1["AttributeInjectionUtils.AddZeroParameterAttribute"] -->|"Uses"| B2["AnalyzedCustomAttribute"]
        B2 -->|"Added to"| B3["MethodAnalysisContext.CustomAttributes"]
    end
```
Sources: [Cpp2IL.Core/Utils/AttributeInjectionUtils.cs:18-35](), [Cpp2IL.Core/Utils/AttributeInjectionUtils.cs:112-118]()

## Standard Processing Layers

| Layer ID | Class Name | Primary Role |
| :--- | :--- | :--- |
| `callanalyzer` | `CallAnalysisProcessingLayer` | Populates `Calls` and `CalledBy` metadata via ISIL analysis [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:18](). |
| `nativemethoddetector` | `NativeMethodDetectionProcessingLayer` | Identifies calls to addresses without metadata and creates `NativeMethodAnalysisContext` [Cpp2IL.Core/ProcessingLayers/NativeMethodDetectionProcessingLayer.cs:16](). |
| `attributeinjector` | `AttributeInjectorProcessingLayer` | Parses custom attribute blobs and applies technical metadata (RVA, Token, Offset) [README.md:42-44](). |

Sources: [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:15-18](), [Cpp2IL.Core/ProcessingLayers/NativeMethodDetectionProcessingLayer.cs:12-16](), [README.md:42-44]()

## Native and Injected Contexts
Not all code in the analysis comes from the IL2CPP metadata. Layers can "inject" new entities:
*   **Native Methods**: Discovered by `NativeMethodDetectionProcessingLayer` when a call target exists in the binary but not in the metadata. It creates a `NativeMethodAnalysisContext` under a synthetic `CppNativeMethods` type [Cpp2IL.Core/ProcessingLayers/NativeMethodDetectionProcessingLayer.cs:40-50]().
*   **Injected Types/Methods**: Created by `AttributeInjectionUtils` to represent synthetic metadata or Cpp2IL-specific markers, such as `DeduplicatedMethodAttribute` [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:34]().

**Context Specialization**
```mermaid
classDiagram
    class MethodAnalysisContext {
        <<abstract>>
        +ulong UnderlyingPointer
        +AnalyzeCustomAttributeData()
    }
    class NativeMethodAnalysisContext {
        +NativeMethodAnalysisContext(TypeAnalysisContext, address, isVoid)
    }
    class InjectedMethodAnalysisContext {
        +bool IsInjected = true
    }

    MethodAnalysisContext <|-- NativeMethodAnalysisContext
    MethodAnalysisContext <|-- InjectedMethodAnalysisContext
```
Sources: [Cpp2IL.Core/ProcessingLayers/NativeMethodDetectionProcessingLayer.cs:45-48](), [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:63-69](), [Cpp2IL.Core/Utils/AttributeInjectionUtils.cs:18-23]()

---

# Page: Call Analysis

# Call Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core.Tests/Analysis/DeadCodeEliminationTests.cs](Cpp2IL.Core.Tests/Analysis/DeadCodeEliminationTests.cs)
- [Cpp2IL.Core.Tests/Analysis/FlagConditionRecoveryTests.cs](Cpp2IL.Core.Tests/Analysis/FlagConditionRecoveryTests.cs)
- [Cpp2IL.Core.Tests/Analysis/SimplifierTests.cs](Cpp2IL.Core.Tests/Analysis/SimplifierTests.cs)
- [Cpp2IL.Core.Tests/Analysis/SsaAndDominators.cs](Cpp2IL.Core.Tests/Analysis/SsaAndDominators.cs)
- [Cpp2IL.Core.Tests/Isil/X86IsilTests.cs](Cpp2IL.Core.Tests/Isil/X86IsilTests.cs)
- [Cpp2IL.Core/Analysis/ArrayRecovery.cs](Cpp2IL.Core/Analysis/ArrayRecovery.cs)
- [Cpp2IL.Core/Analysis/CallArgumentTrimmer.cs](Cpp2IL.Core/Analysis/CallArgumentTrimmer.cs)
- [Cpp2IL.Core/Analysis/ConstantBranchFolder.cs](Cpp2IL.Core/Analysis/ConstantBranchFolder.cs)
- [Cpp2IL.Core/Analysis/ConstantFolder.cs](Cpp2IL.Core/Analysis/ConstantFolder.cs)
- [Cpp2IL.Core/Analysis/CopyCoalescer.cs](Cpp2IL.Core/Analysis/CopyCoalescer.cs)
- [Cpp2IL.Core/Analysis/DeadCodeEliminator.cs](Cpp2IL.Core/Analysis/DeadCodeEliminator.cs)
- [Cpp2IL.Core/Analysis/DelegateInvokeRecovery.cs](Cpp2IL.Core/Analysis/DelegateInvokeRecovery.cs)
- [Cpp2IL.Core/Analysis/EqualityBranchInverter.cs](Cpp2IL.Core/Analysis/EqualityBranchInverter.cs)
- [Cpp2IL.Core/Analysis/FlagConditionRecovery.cs](Cpp2IL.Core/Analysis/FlagConditionRecovery.cs)
- [Cpp2IL.Core/Analysis/FloatLiteralRecovery.cs](Cpp2IL.Core/Analysis/FloatLiteralRecovery.cs)
- [Cpp2IL.Core/Analysis/GenericInstanceFieldLayout.cs](Cpp2IL.Core/Analysis/GenericInstanceFieldLayout.cs)
- [Cpp2IL.Core/Analysis/InjectedCheckRemover.cs](Cpp2IL.Core/Analysis/InjectedCheckRemover.cs)
- [Cpp2IL.Core/Analysis/InterfaceDispatchRecovery.cs](Cpp2IL.Core/Analysis/InterfaceDispatchRecovery.cs)
- [Cpp2IL.Core/Analysis/InternalCallGuardRemover.cs](Cpp2IL.Core/Analysis/InternalCallGuardRemover.cs)
- [Cpp2IL.Core/Analysis/MetadataResolver.cs](Cpp2IL.Core/Analysis/MetadataResolver.cs)
- [Cpp2IL.Core/Analysis/Simplifier.cs](Cpp2IL.Core/Analysis/Simplifier.cs)
- [Cpp2IL.Core/Analysis/SsaSimplifier.cs](Cpp2IL.Core/Analysis/SsaSimplifier.cs)
- [Cpp2IL.Core/Analysis/WriteBarrierRecovery.cs](Cpp2IL.Core/Analysis/WriteBarrierRecovery.cs)
- [Cpp2IL.Core/Graphs/DominatorInfo.cs](Cpp2IL.Core/Graphs/DominatorInfo.cs)
- [Cpp2IL.Core/Model/Contexts/MethodAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/MethodAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/SystemTypesContext.cs](Cpp2IL.Core/Model/Contexts/SystemTypesContext.cs)
- [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs](Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs)
- [Cpp2IL.Core/ProcessingLayers/NativeMethodDetectionProcessingLayer.cs](Cpp2IL.Core/ProcessingLayers/NativeMethodDetectionProcessingLayer.cs)
- [Cpp2IL.Core/Utils/AttributeInjectionUtils.cs](Cpp2IL.Core/Utils/AttributeInjectionUtils.cs)
- [Cpp2IL.Core/Utils/Il2CppTypeToContext.cs](Cpp2IL.Core/Utils/Il2CppTypeToContext.cs)
- [Cpp2IL.Core/Utils/X64CallingConventionResolver.cs](Cpp2IL.Core/Utils/X64CallingConventionResolver.cs)
- [Cpp2IL.Core/Utils/X86Utils.cs](Cpp2IL.Core/Utils/X86Utils.cs)
- [docs/CallAnalyzer.md](docs/CallAnalyzer.md)

</details>



## Purpose and Scope

The Call Analysis processing layer in Cpp2IL analyzes method instructions within IL2CPP-compiled code to build a comprehensive graph of method-to-method call relationships. This analysis enriches generated assemblies with metadata attributes, allowing reverse engineers to see "Called By" and "Calls" information directly in decompiled output.

This layer operates by examining the Instruction Set Independent Language (ISIL) representation of methods after initial disassembly. It handles complex scenarios such as method deduplication (where multiple managed methods point to the same native code), generic instantiations, and calls to native/unmanaged functions.

## Overview

Call Analysis scans all method bodies across all assemblies, identifies call instructions, and uses `AttributeInjectionUtils` to apply metadata. These attributes document what methods are called, what methods call a particular method, and information about calls to unknown or shared methods.

### Call Analysis Workflow
Title: Call Analysis Data Flow
```mermaid
flowchart TD
    subgraph "CallAnalysisProcessingLayer.cs [Call Analysis Process]"
        A["Scan Method Body [m.AnalyzeCustomAttributeData]"]
        B["Identify Call Instructions [OpCode.Call / OpCode.CallVoid]"]
        C["Resolve Target Methods [MethodsByAddress]"]
        D["Build Call Dictionaries [callsDictionary / calledByDictionary]"]
        E["Inject Attributes [AttributeInjectionUtils]"]
        
        A --> B --> C --> D --> E
    end
```

Sources: [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:25-131](), [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:61-63](), [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:96-99]()

## Processing Layer Implementation

The core logic resides in `CallAnalysisProcessingLayer`. It utilizes `SystemTypesContext` to resolve standard types (like `System.Int32`) required for attribute parameters and `AttributeInjectionUtils` to handle the heavy lifting of creating new types in the virtualized assembly environment.

### Key Classes

| Class | Role |
|-------|------|
| `CallAnalysisProcessingLayer` | The main execution entry point for the "callanalyzer" layer. [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:15-18]() |
| `SystemTypesContext` | Provides cached `TypeAnalysisContext` objects for core types (Object, Void, Int32, etc.) used during attribute generation. [Cpp2IL.Core/Model/Contexts/SystemTypesContext.cs:10-32]() |
| `AttributeInjectionUtils` | Helper class to inject new attribute classes and constructors into all assemblies. [Cpp2IL.Core/Utils/AttributeInjectionUtils.cs:12-13]() |
| `NativeMethodDetectionProcessingLayer` | A subsequent layer that uses call data to identify and create contexts for native functions not in metadata. [Cpp2IL.Core/ProcessingLayers/NativeMethodDetectionProcessingLayer.cs:12-16]() |

Sources: [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:15-18](), [Cpp2IL.Core/Model/Contexts/SystemTypesContext.cs:10-32](), [Cpp2IL.Core/Utils/AttributeInjectionUtils.cs:19-24]()

## Analysis Process

The analysis involves examining each method's ISIL representation. The system distinguishes between direct calls to known managed methods and calls to unknown addresses (which might be native code or stripped functions).

1. **ISIL Examination**: For each method, `appContext.InstructionSet.GetIsilFromMethod(m)` is called to get the high-level instruction stream. [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:72]()
2. **Target Resolution**: 
   - If the instruction is a `Call` or `CallVoid`, the first operand is checked for an address. [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:96-101]()
   - The address is looked up in `appContext.MethodsByAddress`. [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:103]()
3. **Deduplication Handling**: If multiple methods exist at the same address, the system attempts to find a common method or marks the call as a "Deduplicated Method" call. [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:106-118]()
4. **Native Detection**: If an address is called that doesn't correspond to a known method and isn't a "Key Function" (like `il2cpp_codegen_initialize_method`), it is flagged for the `NativeMethodDetectionProcessingLayer`. [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:120-123]()

### Call Resolution Logic
Title: Method Call Resolution Logic
```mermaid
flowchart TD
    subgraph "CallAnalysisProcessingLayer.cs [Method Call Resolution]"
        Start["Examine ISIL [instruction.OpCode]"]
        IsCall{"Is Call/CallVoid?"}
        GetAddress["Extract Target Address [instruction.Operands[0]]"]
        FindMethod["Look Up [appContext.MethodsByAddress]"]
        
        MethodFound{"Method Found?"}
        HandleShared{"Count > 1? [Deduplication]"}
        RecordCaller["Add to callsDictionary"]
        
        RecordUnknown["Increment unknownCalls"]
        RecordDeduplicated["Increment deduplicatedCalls"]
        
        Start --> IsCall
        IsCall -->|"No"| NextInstruction
        IsCall -->|"Yes"| GetAddress
        GetAddress --> FindMethod
        FindMethod --> MethodFound
        
        MethodFound -->|"No"| RecordUnknown
        MethodFound -->|"Yes"| HandleShared
        
        HandleShared -->|"Yes"| TryResolve["TryGetCommonMethodFromList"]
        HandleShared -->|"No"| RecordCaller
        
        TryResolve --> CommonFound{"Success?"}
        CommonFound -->|"Yes"| RecordCaller
        CommonFound -->|"No"| RecordDeduplicated
        
        RecordCaller --> NextInstruction["Next Instruction"]
        RecordUnknown --> NextInstruction
        RecordDeduplicated --> NextInstruction
    end
```

Sources: [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:94-130](), [Cpp2IL.Core/ProcessingLayers/NativeMethodDetectionProcessingLayer.cs:64-81]()

## Type Resolution and Generics

When analyzing calls, the system must resolve `Il2CppType` structures to `TypeAnalysisContext`. This is handled by `Il2CppTypeToContext.ResolveIl2CppType`.

### Generic Instance Resolution
For generic types (e.g., `List<int>`), `GenericInstanceTypeAnalysisContext.GetOrCreate` is used. This context wraps the base generic type definition and its specific type arguments. [Cpp2IL.Core/Utils/Il2CppTypeToContext.cs:24-25]()

### Type Context Mapping
Title: IL2CPP Type to Analysis Context Resolution
```mermaid
classDiagram
    class Il2CppTypeToContext {
        +ResolveIl2CppType(ApplicationAnalysisContext, Il2CppType) TypeAnalysisContext
    }
    class GenericInstanceTypeAnalysisContext {
        +TypeAnalysisContext GenericType
        +List~TypeAnalysisContext~ GenericArguments
        +GetOrCreate(Il2CppType, ApplicationAnalysisContext)
    }
    class SystemTypesContext {
        +GetPrimitive(Il2CppTypeEnum) TypeAnalysisContext
    }

    Il2CppTypeToContext ..> GenericInstanceTypeAnalysisContext : "If IL2CPP_TYPE_GENERICINST [ResolveIl2CppType:25]"
    Il2CppTypeToContext ..> SystemTypesContext : "If IsIl2CppPrimitive [ResolveIl2CppType:21]"
```

Sources: [Cpp2IL.Core/Utils/Il2CppTypeToContext.cs:11-27](), [Cpp2IL.Core/Model/Contexts/SystemTypesContext.cs:122-144]()

## Generated Attributes

The layer injects several attributes into the `Cpp2ILInjected.CallAnalysis` namespace. These are created using `AttributeInjectionUtils.InjectZeroParameterAttribute` and `InjectOneParameterAttribute`.

| Attribute | Purpose |
|-----------|---------|
| `DeduplicatedMethodAttribute` | Marks methods sharing a native address. [CallAnalysisProcessingLayer:34]() |
| `CallsAttribute` | Records a specific method called by the current method. [CallAnalysisProcessingLayer:43]() |
| `CalledByAttribute` | Records a specific method that calls the current method. [CallAnalysisProcessingLayer:44]() |
| `CallerCountAttribute` | Total number of direct calls to this method. [CallAnalysisProcessingLayer:41]() |
| `CallsUnknownMethodsAttribute` | Count of calls to addresses with no metadata. [CallAnalysisProcessingLayer:40]() |
| `CallAnalysisNotSupportedAttribute` | Applied if a method has no instructions (e.g. abstract). [CallAnalysisProcessingLayer:37]() |

Sources: [Cpp2IL.Core/ProcessingLayers/CallAnalysisProcessingLayer.cs:34-44]()

## Native Method Detection

After `CallAnalysisProcessingLayer` identifies unknown call targets, the `NativeMethodDetectionProcessingLayer` creates `NativeMethodAnalysisContext` objects for these addresses. It injects a static class `Cpp2ILInjected.CppNativeMethods` into `mscorlib` to act as a container for these discovered native functions.

### Native Detection Flow
Title: Native Method Discovery Pipeline
```mermaid
flowchart LR
    A["CallAnalysisProcessingLayer"] -- "Identifies Unknown Address" --> B["NativeMethodDetectionProcessingLayer"]
    B -- "Injects Method" --> C["CppNativeMethods [Cpp2ILInjected]"]
    C -- "Adds to" --> D["appContext.MethodsByAddress"]
```

Sources: [Cpp2IL.Core/ProcessingLayers/NativeMethodDetectionProcessingLayer.cs:19-24](), [Cpp2IL.Core/ProcessingLayers/NativeMethodDetectionProcessingLayer.cs:39-49]()

## Attribute Injection Helpers

`AttributeInjectionUtils` provides a standardized way to add metadata to the virtualized environment. It handles:
- Creating the attribute type in every assembly (`InjectTypeIntoAllAssemblies`). [Cpp2IL.Core/Utils/AttributeInjectionUtils.cs:19-20]()
- Adding the `AttributeUsageAttribute` to the new type. [Cpp2IL.Core/Utils/AttributeInjectionUtils.cs:93-99]()
- Injecting fields for parameters (e.g., `Count` for `CallerCountAttribute`). [Cpp2IL.Core/Utils/AttributeInjectionUtils.cs:25-30]()
- Generating constructors. [Cpp2IL.Core/Utils/AttributeInjectionUtils.cs:22]()

Sources: [Cpp2IL.Core/Utils/AttributeInjectionUtils.cs:19-36](), [Cpp2IL.Core/Utils/AttributeInjectionUtils.cs:93-99]()

---

# Page: Attribute Injection

# Attribute Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core/Extensions/StreamExtensions.cs](Cpp2IL.Core/Extensions/StreamExtensions.cs)
- [Cpp2IL.Core/Model/Contexts/ConcreteGenericFieldAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/ConcreteGenericFieldAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/ConcreteGenericParameterAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/ConcreteGenericParameterAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/InjectedFieldAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/InjectedFieldAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/ModuleAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/ModuleAnalysisContext.cs)
- [Cpp2IL.Core/Model/CustomAttributes/BaseCustomAttributeParameter.cs](Cpp2IL.Core/Model/CustomAttributes/BaseCustomAttributeParameter.cs)
- [Cpp2IL.Core/Model/CustomAttributes/CustomAttributeArrayParameter.cs](Cpp2IL.Core/Model/CustomAttributes/CustomAttributeArrayParameter.cs)
- [Cpp2IL.Core/Model/CustomAttributes/CustomAttributeEnumParameter.cs](Cpp2IL.Core/Model/CustomAttributes/CustomAttributeEnumParameter.cs)
- [Cpp2IL.Core/Model/CustomAttributes/CustomAttributeParameterKind.cs](Cpp2IL.Core/Model/CustomAttributes/CustomAttributeParameterKind.cs)
- [Cpp2IL.Core/Model/CustomAttributes/CustomAttributePrimitiveParameter.cs](Cpp2IL.Core/Model/CustomAttributes/CustomAttributePrimitiveParameter.cs)
- [Cpp2IL.Core/Model/CustomAttributes/CustomAttributeTypeParameter.cs](Cpp2IL.Core/Model/CustomAttributes/CustomAttributeTypeParameter.cs)
- [Cpp2IL.Core/ProcessingLayers/AttributeAnalysisProcessingLayer.cs](Cpp2IL.Core/ProcessingLayers/AttributeAnalysisProcessingLayer.cs)
- [Cpp2IL.Core/ProcessingLayers/AttributeInjectorProcessingLayer.cs](Cpp2IL.Core/ProcessingLayers/AttributeInjectorProcessingLayer.cs)
- [Cpp2IL.Core/ProcessingLayers/StableRenamingProcessingLayer.cs](Cpp2IL.Core/ProcessingLayers/StableRenamingProcessingLayer.cs)
- [Cpp2IL.Core/Utils/AsmResolver/AsmResolverConstants.cs](Cpp2IL.Core/Utils/AsmResolver/AsmResolverConstants.cs)
- [Cpp2IL.Core/Utils/V29AttributeUtils.cs](Cpp2IL.Core/Utils/V29AttributeUtils.cs)
- [StableNameDotNet/Providers/ByRefTypeInfoProviderWrapper.cs](StableNameDotNet/Providers/ByRefTypeInfoProviderWrapper.cs)
- [StableNameDotNet/Providers/GenericInstanceTypeInfoProviderWrapper.cs](StableNameDotNet/Providers/GenericInstanceTypeInfoProviderWrapper.cs)
- [StableNameDotNet/Providers/GenericParameterTypeInfoProviderWrapper.cs](StableNameDotNet/Providers/GenericParameterTypeInfoProviderWrapper.cs)
- [StableNameDotNet/Providers/IFieldInfoProvider.cs](StableNameDotNet/Providers/IFieldInfoProvider.cs)
- [StableNameDotNet/Providers/ITypeInfoProvider.cs](StableNameDotNet/Providers/ITypeInfoProvider.cs)
- [StableNameDotNet/Providers/PointerTypeInfoProviderWrapper.cs](StableNameDotNet/Providers/PointerTypeInfoProviderWrapper.cs)
- [StableNameDotNet/StableNameGenerator.cs](StableNameDotNet/StableNameGenerator.cs)
- [StableNameDotNet/UniqueIdentifierGenerator.cs](StableNameDotNet/UniqueIdentifierGenerator.cs)

</details>



## Purpose and Overview

The Attribute Injection system is a specialized processing layer in Cpp2IL that injects .NET custom attributes into reconstructed assemblies. While **Call Analysis** focuses on identifying existing attributes from the IL2CPP metadata, **Attribute Injection** is responsible for providing metadata to the generated assemblies that was either lost during compilation or is necessary for Cpp2IL's internal tracking (e.g., memory addresses, original tokens, or renaming maps).

This system handles the transition from raw IL2CPP metadata blobs (v29+) or generator functions (pre-v29) into a structured `AnalyzedCustomAttribute` model that can be consumed by output formats.

Sources: [Cpp2IL.Core/ProcessingLayers/AttributeInjectorProcessingLayer.cs:12-31](), [Cpp2IL.Core/ProcessingLayers/AttributeAnalysisProcessingLayer.cs:8-12]()

## Architecture and Data Flow

Attribute injection is implemented primarily via the `AttributeInjectorProcessingLayer` and the `AttributeAnalysisProcessingLayer`. It interacts with the `HasCustomAttributes` base class, which is inherited by all major analysis contexts (Types, Methods, Fields, etc.).

### Attribute Injection Pipeline

```mermaid
flowchart TD
    subgraph "Metadata Source"
        A["global-metadata.dat (v29+)"] -->|"Compressed Blobs"| B["V29AttributeUtils"]
        C["Binary/C++ Generators (pre-v29)"] -->|"Analysis"| D["AttributeAnalysisProcessingLayer"]
    end

    subgraph "Processing Layers"
        B --> E["AttributeAnalysisProcessingLayer"]
        D --> E
        E -->|"Calls"| F["AnalyzeCustomAttributeData()"]
        G["AttributeInjectorProcessingLayer"] -->|"Injects Synthetic Attributes"| H["Address/Token/FieldOffset"]
    end

    subgraph "Entity Model"
        F --> I["AnalyzedCustomAttribute"]
        I --> J["ConstructorParameters"]
        I --> K["Fields / Properties"]
        H --> I
    end
```

Sources: [Cpp2IL.Core/ProcessingLayers/AttributeInjectorProcessingLayer.cs:12-31](), [Cpp2IL.Core/ProcessingLayers/AttributeAnalysisProcessingLayer.cs:13-37](), [Cpp2IL.Core/Utils/V29AttributeUtils.cs:34-77]()

## Metadata Version Handling

The implementation of attribute injection varies significantly based on the IL2CPP metadata version.

### Pre-v29: Generator Analysis
In versions prior to 29, custom attributes are not stored as data blobs. Instead, IL2CPP generates a C++ function for every member that has attributes. This function, when called at runtime, populates an attribute cache.
- **Mechanism**: The `AttributeAnalysisProcessingLayer` iterates through all assemblies, types, and members to trigger analysis [Cpp2IL.Core/ProcessingLayers/AttributeAnalysisProcessingLayer.cs:18-36]().
- **Context**: The `HasCustomAttributes.AnalyzeCustomAttributeData()` method is the entry point for both version-specific logic [Cpp2IL.Core/ProcessingLayers/AttributeAnalysisProcessingLayer.cs:39-44]().

### v29+: Blob Parsing via V29AttributeUtils
In IL2CPP v29 and later, attributes are stored as compressed binary blobs.
- **Parsing**: `V29AttributeUtils.ReadAttribute` reads the number of constructor arguments, fields, and properties from the stream [Cpp2IL.Core/Utils/V29AttributeUtils.cs:40-42]().
- **Member Resolution**: If an attribute property or field exists on a base type, `ResolveMemberFromIndex` handles the negative index logic and resolves the base type via `context.ResolveIl2CppType` [Cpp2IL.Core/Utils/V29AttributeUtils.cs:79-106]().
- **Compression**: The system uses `ReadUnityCompressedUint` and `ReadUnityCompressedInt` to handle variable-width integers in the metadata [Cpp2IL.Core/Extensions/StreamExtensions.cs:11-73]().

Sources: [Cpp2IL.Core/Utils/V29AttributeUtils.cs:15-77](), [Cpp2IL.Core/Extensions/StreamExtensions.cs:11-73]()

## Custom Attribute Parameter Model

When parsing v29+ blobs, parameters are mapped to a hierarchy of `BaseCustomAttributeParameter` types via `V29AttributeUtils.ConstructParameterForType` [Cpp2IL.Core/Utils/V29AttributeUtils.cs:124-143]().

| Class | Description | Implementation Detail |
| :--- | :--- | :--- |
| `CustomAttributePrimitiveParameter` | Handles `int`, `float`, `string`, etc. | Reads direct values from the blob. |
| `CustomAttributeEnumParameter` | Wraps a primitive with enum type info. | Resolves the underlying primitive type to read the value [Cpp2IL.Core/Model/CustomAttributes/CustomAttributeEnumParameter.cs:17-26](). |
| `CustomAttributeTypeParameter` | Represents a `typeof()` expression. | Reads a compressed `typeIndex` and resolves it via `context.Binary.GetType` [Cpp2IL.Core/Model/CustomAttributes/CustomAttributeTypeParameter.cs:41-51](). |
| `CustomAttributeArrayParameter` | Represents an array of parameters. | Supports null arrays (length -1) and type-prefixed elements for `object[]` [Cpp2IL.Core/Model/CustomAttributes/CustomAttributeArrayParameter.cs:35-74](). |

### Type and Enum Handling
- **Type Parameters**: `CustomAttributeTypeParameter` can represent primitives (e.g., `typeof(int)`) or complex classes [Cpp2IL.Core/Model/CustomAttributes/CustomAttributeTypeParameter.cs:53-68]().
- **Enum Parameters**: `CustomAttributeEnumParameter` attempts to find a matching named field in the enum definition to provide a readable string representation [Cpp2IL.Core/Model/CustomAttributes/CustomAttributeEnumParameter.cs:28-37]().

Sources: [Cpp2IL.Core/Model/CustomAttributes/CustomAttributeArrayParameter.cs:33-75](), [Cpp2IL.Core/Model/CustomAttributes/CustomAttributeTypeParameter.cs:41-69](), [Cpp2IL.Core/Model/CustomAttributes/CustomAttributeEnumParameter.cs:9-38]()

## Synthetic Attribute Injection

The `AttributeInjectorProcessingLayer` injects synthetic attributes to aid reverse engineering. These do not exist in the original IL2CPP metadata.

1. **TokenAttribute**: Injects the original metadata token for types, methods, fields, and properties [Cpp2IL.Core/ProcessingLayers/AttributeInjectorProcessingLayer.cs:99-130]().
2. **AddressAttribute**: Injects the Relative Virtual Address (RVA), raw file offset, and method length for compiled methods [Cpp2IL.Core/ProcessingLayers/AttributeInjectorProcessingLayer.cs:61-97]().
3. **FieldOffsetAttribute**: Injects the memory offset of fields within their parent class [Cpp2IL.Core/ProcessingLayers/AttributeInjectorProcessingLayer.cs:33-59]().
4. **EZ Diff Mode**: If the `attr-injector-use-ez-diff` extra data is set, tokens and RVAs are omitted to make assembly diffing easier [Cpp2IL.Core/ProcessingLayers/AttributeInjectorProcessingLayer.cs:22-29]().

Sources: [Cpp2IL.Core/ProcessingLayers/AttributeInjectorProcessingLayer.cs:12-132]()

## Renaming and Deobfuscation

Attribute injection supports deobfuscation through integration with the `StableNameDotNet` library and the `StableRenamingProcessingLayer`.

### StableNameDotNet Integration
The `StableNameGenerator` produces deterministic names for obfuscated entities based on their structure. It uses providers like `ITypeInfoProvider` to access metadata [StableNameDotNet/Providers/ITypeInfoProvider.cs:6-65]().

**Stable Name Generation Criteria:**
- **Inheritance**: Uses `GetBaseTypeHierarchy` to find the first unobfuscated ancestor [StableNameDotNet/StableNameGenerator.cs:48-55]().
- **Attributes**: Checks for `Abstract`, `Sealed`, and `SpecialName` flags [StableNameDotNet/StableNameGenerator.cs:72-77]().
- **Member Hashing**: Uses `UniqueIdentifierGenerator` to ingest field names, property types, and method signatures [StableNameDotNet/StableNameGenerator.cs:82-154]().

### Renaming Logic Mapping

```mermaid
flowchart LR
    subgraph "Natural Language / User Space"
        A["'Obfuscated Class'"]
        B["'Renamed Method'"]
    end

    subgraph "Code Entity Space"
        C["StableNameGenerator.GetStableNameForType"]
        D["UniqueIdentifierGenerator.GenerateUniqueName"]
        E["ITypeInfoProvider"]
        F["IMethodInfoProvider"]
        G["StableRenamingProcessingLayer"]
    end

    A --> E
    B --> F
    E --> C
    F --> C
    C --> D
    D --> H["'ClassPrivateSealed_Ab12'"]
    G --> C
```

Sources: [StableNameDotNet/StableNameGenerator.cs:38-161](), [StableNameDotNet/Providers/ITypeInfoProvider.cs:6-65](), [Cpp2IL.Core/ProcessingLayers/StableRenamingProcessingLayer.cs:1-20]()

---

# Page: Output Formats

# Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [Cpp2IL.Core/Graphs/Block.cs](Cpp2IL.Core/Graphs/Block.cs)
- [Cpp2IL.Core/Il2CppApiFunctions/WasmKeyFunctionAddresses.cs](Cpp2IL.Core/Il2CppApiFunctions/WasmKeyFunctionAddresses.cs)
- [Cpp2IL.Core/InstructionSets/Arm64InstructionSet.cs](Cpp2IL.Core/InstructionSets/Arm64InstructionSet.cs)
- [Cpp2IL.Core/InstructionSets/ArmV7InstructionSet.cs](Cpp2IL.Core/InstructionSets/ArmV7InstructionSet.cs)
- [Cpp2IL.Core/InstructionSets/WasmInstructionSet.cs](Cpp2IL.Core/InstructionSets/WasmInstructionSet.cs)
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormat.cs](Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormat.cs)
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatDefault.cs](Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatDefault.cs)
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatIlRecovery.cs](Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatIlRecovery.cs)
- [Cpp2IL.Core/OutputFormats/IsilDumpOutputFormat.cs](Cpp2IL.Core/OutputFormats/IsilDumpOutputFormat.cs)
- [Cpp2IL.Core/Utils/WasmUtils.cs](Cpp2IL.Core/Utils/WasmUtils.cs)
- [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs](Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs)

</details>



Output Formats in Cpp2IL determine how the results of the IL2CPP reverse engineering process are presented to users. They represent the final stage in the Cpp2IL pipeline, transforming the analyzed and processed application data into various user-consumable formats. These range from managed .NET assemblies (DLLs) that recreate the structure of the original code to visual representations like control flow graphs or specialized mapping files.

For information about how the data is processed before reaching the output stage, see [Processing Layers](#6).

## Output Format Architecture

The output format system is built on a plugin-based architecture centered around the `Cpp2IlOutputFormat` abstract base class. Each format implements the `DoOutput` method which takes the analyzed `ApplicationAnalysisContext` and generates specific outputs.

### Output Format Class Hierarchy

```mermaid
classDiagram
    class Cpp2IlOutputFormat {
        <<abstract>>
        +string OutputFormatId
        +string OutputFormatName
        +DoOutput(ApplicationAnalysisContext, string)
    }
    
    class AsmResolverDllOutputFormat {
        <<abstract>>
        +BuildAssemblies(ApplicationAnalysisContext)
        #FillMethodBody(MethodDefinition, MethodAnalysisContext)
    }
    
    class AsmResolverDllOutputFormatIlRecovery {
        +string OutputFormatId = "dll_il_recovery"
        #FillMethodBody(MethodDefinition, MethodAnalysisContext)
    }

    class ControlFlowGraphOutputFormat {
        +string OutputFormatId = "cfg"
        +DoOutput(ApplicationAnalysisContext, string)
        +GenerateGraph(ISILControlFlowGraph, MethodAnalysisContext)
    }

    class IsilDumpOutputFormat {
        +string OutputFormatId = "isil"
        +DoOutput(ApplicationAnalysisContext, string)
    }
    
    Cpp2IlOutputFormat <|-- AsmResolverDllOutputFormat
    AsmResolverDllOutputFormat <|-- AsmResolverDllOutputFormatIlRecovery
    AsmResolverDllOutputFormat <|-- AsmResolverDllOutputFormatDefault
    Cpp2IlOutputFormat <|-- ControlFlowGraphOutputFormat
    Cpp2IlOutputFormat <|-- IsilDumpOutputFormat
```

Sources:
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatIlRecovery.cs:19-23]()
- [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:15-18]()
- [Cpp2IL.Core/OutputFormats/IsilDumpOutputFormat.cs:14-17]()
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormat.cs:23-24]()
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatDefault.cs:7-11]()

## Available Output Formats

### Assembly Generation (Managed DLLs)

The primary output format family generates managed .NET assemblies that represent the structure of the original IL2CPP code. It uses the **AsmResolver** library to create these assemblies [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormat.cs:9-11](). Cpp2IL provides several variants of this format depending on how method bodies should be handled:

*   **`dll_il_recovery`**: Attempts to reconstruct CIL instructions from the analyzed ISIL [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatIlRecovery.cs:20-22](). It uses `IlGenerator.GenerateIl` to populate method bodies [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatIlRecovery.cs:67-67]().
*   **`dll_default`**: Uses a minimal implementation for method bodies, effectively stubbing them out [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatDefault.cs:9-16]().
*   **`dll_il_recovery` (Error Handling)**: If decompilation fails, it generates IL that throws a `System.Exception` containing the error detail [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatIlRecovery.cs:90-97]().

For details, see [Assembly Generation](#7.1).

### Control Flow Graph Output

The Control Flow Graph (CFG) output format (`cfg`) generates visual representations of method execution paths. It analyzes the Instruction Set Independent Language (ISIL) of a method to produce DOT files compatible with Graphviz.

*   **`ControlFlowGraphOutputFormat`**: Orchestrates the generation of graph files for every method in the application [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:15-20]().
*   **`Block`**: Represents a basic block in the graph, containing a sequence of ISIL `Instruction` objects [Cpp2IL.Core/Graphs/Block.cs:8-17]().
*   **`BlockType`**: Categorizes blocks (e.g., `OneWay`, `TwoWay`, `TailCall`, `Return`) based on the final instruction's opcode [Cpp2IL.Core/Graphs/Block.cs:39-61]().

For details, see [Control Flow Graph Output](#7.2).

### ISIL Dump

The `isil` format provides a text-based dump of the intermediate representation for every method. This is primarily used for debugging the analysis pipeline and understanding how machine code was translated.

*   **`IsilDumpOutputFormat`**: Iterates through assemblies and types to print both the raw disassembly and the converted ISIL instructions [Cpp2IL.Core/OutputFormats/IsilDumpOutputFormat.cs:14-55]().
*   **Method Analysis**: Each method is analyzed via `method.Analyze()` before dumping the `ConvertedIsil` collection [Cpp2IL.Core/OutputFormats/IsilDumpOutputFormat.cs:57-65]().

## Data Flow: Context to Output

The following diagram illustrates how internal `AnalysisContext` entities are mapped to external output formats and the role of the ISIL conversion.

```mermaid
graph TD
    subgraph "Code Entity Space (Contexts)"
        AAC["ApplicationAnalysisContext"]
        MAC["MethodAnalysisContext"]
    end

    subgraph "Analysis Logic"
        IS["InstructionSet (e.g., WasmInstructionSet)"]
        ISIL["ConvertedIsil (List of Instructions)"]
        CFG["ISILControlFlowGraph"]
    end

    subgraph "Output Formats"
        ILRec["AsmResolverDllOutputFormatIlRecovery"]
        CFGGen["ControlFlowGraphOutputFormat"]
        IsilDump["IsilDumpOutputFormat"]
    end

    subgraph "Final Artifacts"
        DLL[".dll (with recovered IL)"]
        DOT[".dot (GraphViz)"]
        TXT[".txt (ISIL Dump)"]
    end

    AAC --> MAC
    MAC --> IS
    IS --> ISIL
    ISIL --> CFG
    ISIL --> ILRec
    CFG --> CFGGen
    ISIL --> IsilDump

    ILRec --> DLL
    CFGGen --> DOT
    IsilDump --> TXT
```

Sources:
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatIlRecovery.cs:62-67]()
- [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:47-54]()
- [Cpp2IL.Core/OutputFormats/IsilDumpOutputFormat.cs:57-68]()
- [Cpp2IL.Core/InstructionSets/WasmInstructionSet.cs:67-78]()

## Summary Table

| Format ID | Name | Use Case |
| :--- | :--- | :--- |
| `dll_il_recovery` | DLL with IL Recovery | Best for decompilation into C# using tools like dnSpy. |
| `dll_default` | Default DLLs | Fast generation of reference assemblies with minimal method bodies. |
| `cfg` | CFG Dump | Visualizing complex branching logic and block structures via DOT files. |
| `isil` | ISIL Dump | Technical debugging of the ISIL translation and instruction mapping. |

Sources:
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatIlRecovery.cs:20-23]()
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatDefault.cs:9-11]()
- [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:17-18]()
- [Cpp2IL.Core/OutputFormats/IsilDumpOutputFormat.cs:16-17]()

---

# Page: Assembly Generation

# Assembly Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core.Tests/DiffableFieldRvaTests.cs](Cpp2IL.Core.Tests/DiffableFieldRvaTests.cs)
- [Cpp2IL.Core.Tests/FieldRvaTests.cs](Cpp2IL.Core.Tests/FieldRvaTests.cs)
- [Cpp2IL.Core.Tests/GenericTypeArgsTests.cs](Cpp2IL.Core.Tests/GenericTypeArgsTests.cs)
- [Cpp2IL.Core.Tests/PrimitiveTests.cs](Cpp2IL.Core.Tests/PrimitiveTests.cs)
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormat.cs](Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormat.cs)
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatDefault.cs](Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatDefault.cs)
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatEmpty.cs](Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatEmpty.cs)
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatIlRecovery.cs](Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatIlRecovery.cs)
- [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatThrowNull.cs](Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatThrowNull.cs)
- [Cpp2IL.Core/OutputFormats/DiffableCsOutputFormat.cs](Cpp2IL.Core/OutputFormats/DiffableCsOutputFormat.cs)
- [Cpp2IL.Core/Utils/AsmResolver/AsmResolverAssemblyPopulator.cs](Cpp2IL.Core/Utils/AsmResolver/AsmResolverAssemblyPopulator.cs)
- [Cpp2IL.Core/Utils/AsmResolver/AsmResolverUtils.cs](Cpp2IL.Core/Utils/AsmResolver/AsmResolverUtils.cs)
- [Cpp2IL.Core/Utils/AsmResolver/ContextToFieldDescriptor.cs](Cpp2IL.Core/Utils/AsmResolver/ContextToFieldDescriptor.cs)
- [Cpp2IL.Core/Utils/AsmResolver/ContextToMethodDescriptor.cs](Cpp2IL.Core/Utils/AsmResolver/ContextToMethodDescriptor.cs)
- [Cpp2IL.Core/Utils/AsmResolver/ContextToTypeSignature.cs](Cpp2IL.Core/Utils/AsmResolver/ContextToTypeSignature.cs)
- [Cpp2IL.Core/Utils/AsmResolver/TypeDefinitionsAsmResolver.cs](Cpp2IL.Core/Utils/AsmResolver/TypeDefinitionsAsmResolver.cs)
- [Cpp2IL.Core/Utils/CsFileUtils.cs](Cpp2IL.Core/Utils/CsFileUtils.cs)
- [LibCpp2IL/Metadata/Il2CppFieldDefinition.cs](LibCpp2IL/Metadata/Il2CppFieldDefinition.cs)
- [LibCpp2IL/Reflection/LibCpp2IlReflectionCache.cs](LibCpp2IL/Reflection/LibCpp2IlReflectionCache.cs)

</details>



## Overview

Assembly Generation in Cpp2IL is the process of creating managed .NET assemblies (dummy DLLs) from analyzed IL2CPP metadata and binary data. This system transforms the `ApplicationAnalysisContext` hierarchy into a set of functional .NET assemblies using the **AsmResolver** library. These assemblies serve as the primary output for reverse engineering, allowing users to browse the game's structure in tools like ILSpy or dnSpy.

The generation follows a multi-pass pipeline to ensure that dependencies (like base types or generic parameters) are available before they are referenced by other members.

### Pipeline Execution Space
The following diagram maps the high-level generation phases to the specific classes and methods responsible for the transformation.

```mermaid
flowchart TB
    subgraph "AsmResolverDllOutputFormat Pipeline"
        direction TB
        Start["ApplicationAnalysisContext"] --> Pass1["Build Stub Assemblies<br/>(AsmResolverDllOutputFormat.BuildStubAssemblies)"]
        Pass1 --> Pass2["Configure Hierarchy & Generics<br/>(AsmResolverAssemblyPopulator.ConfigureHierarchy)"]
        Pass2 --> Pass3["Copy Members: Fields, Methods, Props<br/>(AsmResolverAssemblyPopulator.CopyDataFromIl2CppToManaged)"]
        Pass3 --> Pass4["Explicit Interface Impls<br/>(AsmResolverAssemblyPopulator.AddExplicitInterfaceImplementations)"]
        Pass4 --> Pass5["Populate Custom Attributes<br/>(AsmResolverAssemblyPopulator.PopulateCustomAttributes)"]
        Pass5 --> Pass6["Fill Method Bodies<br/>(FillMethodBodies)"]
        Pass6 --> End["Write PE Files<br/>(ManagedPEFileBuilder)"]
    end
```

Sources: [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormat.cs:82-141](), [Cpp2IL.Core/Utils/AsmResolver/AsmResolverAssemblyPopulator.cs:14-15]()

## Core Architecture

The assembly generation system is centered around the `AsmResolverDllOutputFormat` abstract class and the `AsmResolverAssemblyPopulator` utility.

### Key Classes and Roles

| Class | Responsibility |
| :--- | :--- |
| `AsmResolverDllOutputFormat` | Orchestrates the multi-pass build process and handles PE file serialization. [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormat.cs:23-27]() |
| `AsmResolverAssemblyPopulator` | The "heavy lifter" that maps `AnalysisContext` objects (Types, Methods, Fields) to AsmResolver definitions. [Cpp2IL.Core/Utils/AsmResolver/AsmResolverAssemblyPopulator.cs:14-15]() |
| `ContextToTypeSignature` | Extension methods for converting `TypeAnalysisContext` and its variants into AsmResolver `TypeSignature` objects. [Cpp2IL.Core/Utils/AsmResolver/ContextToTypeSignature.cs:10-11]() |
| `AsmResolverUtils` | Maintains caches for `TypeDefinition` and `TypeSignature` lookups to prevent redundant imports. [Cpp2IL.Core/Utils/AsmResolver/AsmResolverUtils.cs:13-25]() |
| `TypeDefinitionsAsmResolver` | A static cache of core system types (Object, String, ValueType) used during generation. [Cpp2IL.Core/Utils/AsmResolver/TypeDefinitionsAsmResolver.cs:8-10]() |

Sources: [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormat.cs:23-27](), [Cpp2IL.Core/Utils/AsmResolver/AsmResolverAssemblyPopulator.cs:14-15](), [Cpp2IL.Core/Utils/AsmResolver/ContextToTypeSignature.cs:10-11](), [Cpp2IL.Core/Utils/AsmResolver/AsmResolverUtils.cs:13-25](), [Cpp2IL.Core/Utils/AsmResolver/TypeDefinitionsAsmResolver.cs:8-10]()

## Implementation Detail: The Multi-Pass Pipeline

### 1. Stub Generation
The pipeline begins by creating "Stubs". `BuildStubAssemblies` creates `AssemblyDefinition` and `ModuleDefinition` shells. For every type in the context, a `TypeDefinition` is created and stored in the type's "Extra Data" under the key `"AsmResolverType"`.

Sources: [Cpp2IL.Core/Utils/AsmResolver/AsmResolverAssemblyPopulator.cs:28-28](), [Cpp2IL.Core/Utils/AsmResolver/ContextToTypeSignature.cs:14-14]()

### 2. Hierarchy and Generics
`ConfigureHierarchy` iterates through types to set `BaseType` and populate the `Interfaces` collection [Cpp2IL.Core/Utils/AsmResolver/AsmResolverAssemblyPopulator.cs:21-43](). This pass also handles `PopulateGenericParamsForType`, mapping IL2CPP generic parameters and their constraints to .NET `GenericParameter` objects [Cpp2IL.Core/Utils/AsmResolver/AsmResolverAssemblyPopulator.cs:54-67]().
- **Special Case (v35+):** In metadata version 35 and above, Enums are restructured; the populator explicitly ensures they inherit from `System.Enum` [Cpp2IL.Core/Utils/AsmResolver/AsmResolverAssemblyPopulator.cs:34-36]().

Sources: [Cpp2IL.Core/Utils/AsmResolver/AsmResolverAssemblyPopulator.cs:21-67]()

### 3. Member Population
Members are populated by mapping Cpp2IL analysis contexts to AsmResolver definitions. This includes:
- **Fields:** Mapped using `ContextToFieldDescriptor` to create `FieldDefinition` or `MemberReference` [Cpp2IL.Core/Utils/AsmResolver/ContextToFieldDescriptor.cs:19-33]().
- **Methods:** Mapped using `ContextToMethodDescriptor`, which handles both standard and `ConcreteGenericMethodAnalysisContext` instances [Cpp2IL.Core/Utils/AsmResolver/ContextToMethodDescriptor.cs:25-45]().
- **Signatures:** `ContextToTypeSignature` handles the recursive conversion of parameters, fields, and events [Cpp2IL.Core/Utils/AsmResolver/ContextToTypeSignature.cs:96-115]().

Sources: [Cpp2IL.Core/Utils/AsmResolver/ContextToFieldDescriptor.cs:19-33](), [Cpp2IL.Core/Utils/AsmResolver/ContextToMethodDescriptor.cs:25-45](), [Cpp2IL.Core/Utils/AsmResolver/ContextToTypeSignature.cs:96-115]()

### 4. Custom Attributes
`PopulateCustomAttributes` processes attributes by converting analyzed parameters into `CustomAttributeArgument` objects. This handles:
- **Primitives and Enums:** Via `GetTypeSigFromAttributeArg` [Cpp2IL.Core/Utils/AsmResolver/AsmResolverAssemblyPopulator.cs:69-77]().
- **Arrays:** `BuildArrayArgument` handles nested elements and boxed arguments for object arrays [Cpp2IL.Core/Utils/AsmResolver/AsmResolverAssemblyPopulator.cs:79-119]().
- **Null Arrays:** `BuildEmptyArrayArgument` resolves the required type signature from the owner's member definition [Cpp2IL.Core/Utils/AsmResolver/AsmResolverAssemblyPopulator.cs:121-135]().

Sources: [Cpp2IL.Core/Utils/AsmResolver/AsmResolverAssemblyPopulator.cs:69-135]()

## IL Recovery and Method Bodies

The final stage of the pipeline is `FillMethodBody`. While the base class iterates through methods, specific implementations determine the CIL content.

### Recovery Variant Hierarchy
This diagram shows how different recovery strategies inherit from the base AsmResolver format.

```mermaid
classDiagram
    class AsmResolverDllOutputFormat {
        <<abstract>>
        +FillMethodBody(MethodDefinition, MethodAnalysisContext)*
    }
    class AsmResolverDllOutputFormatDefault {
        +FillMethodBody()
    }
    class AsmResolverDllOutputFormatEmpty {
        +FillMethodBody()
    }
    class AsmResolverDllOutputFormatThrowNull {
        +FillMethodBody()
    }
    class AsmResolverDllOutputFormatIlRecovery {
        +FillMethodBody()
    }

    AsmResolverDllOutputFormat <|-- AsmResolverDllOutputFormatDefault
    AsmResolverDllOutputFormat <|-- AsmResolverDllOutputFormatEmpty
    AsmResolverDllOutputFormat <|-- AsmResolverDllOutputFormatThrowNull
    AsmResolverDllOutputFormat <|-- AsmResolverDllOutputFormatIlRecovery
```

| Variant | Implementation |
| :--- | :--- |
| **Default** | Uses `ReplaceMethodBodyWithMinimalImplementation` to provide basic valid IL. [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormat.cs:32-42]() |
| **Empty** | Creates a new `CilMethodBody` with no instructions. [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatEmpty.cs:13-17]() |
| **ThrowNull** | Injects `CilOpCodes.Ldnull` followed by `CilOpCodes.Throw`. [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatThrowNull.cs:14-23]() |
| **ILRecovery** | Performs full `methodContext.Analyze()` and uses `IlGenerator.GenerateIl` to reconstruct CIL from ISIL. [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatIlRecovery.cs:62-67]() |

Sources: [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormat.cs:32-42](), [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatEmpty.cs:13-17](), [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatThrowNull.cs:14-23](), [Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormatIlRecovery.cs:62-67]()

## Type Signature Resolution

The `ContextToTypeSignature` class provides the mapping logic between Cpp2IL's `AnalysisContext` hierarchy and .NET type signatures.

- **Referenced Types:** Handled via `ReferencedTypeAnalysisContext` [Cpp2IL.Core/Utils/AsmResolver/ContextToTypeSignature.cs:23-34]().
- **Generic Instances:** `ToTypeSignature(GenericInstanceTypeAnalysisContext)` recursively resolves the base generic type and all arguments [Cpp2IL.Core/Utils/AsmResolver/ContextToTypeSignature.cs:36-42]().
- **Wrapped Types:** Supports `SzArray`, `Pointer`, `ByRef`, `Pinned`, `Boxed`, and `CustomModifier` types [Cpp2IL.Core/Utils/AsmResolver/ContextToTypeSignature.cs:49-94]().

Sources: [Cpp2IL.Core/Utils/AsmResolver/ContextToTypeSignature.cs:23-94]()

## PDB Output Support

The `PdbOutputFormat` plugin extends the assembly generation process. It utilizes the analysis data to generate Windows PDB symbol files alongside the generated DLLs, mapping native code locations to the managed structures defined during the AsmResolver pipeline.

Sources: `Cpp2IL.Core/OutputFormats/AsmResolverDllOutputFormat.cs`, `Cpp2IL.Core/Utils/AsmResolver/AsmResolverAssemblyPopulator.cs`

---

# Page: Control Flow Graph Output

# Control Flow Graph Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [Cpp2IL.Core.Tests/DiffableFieldRvaTests.cs](Cpp2IL.Core.Tests/DiffableFieldRvaTests.cs)
- [Cpp2IL.Core.Tests/FieldRvaTests.cs](Cpp2IL.Core.Tests/FieldRvaTests.cs)
- [Cpp2IL.Core.Tests/GenericTypeArgsTests.cs](Cpp2IL.Core.Tests/GenericTypeArgsTests.cs)
- [Cpp2IL.Core.Tests/Graphing/BasicGraph.cs](Cpp2IL.Core.Tests/Graphing/BasicGraph.cs)
- [Cpp2IL.Core.Tests/Graphing/ExceptionThrowingGraph.cs](Cpp2IL.Core.Tests/Graphing/ExceptionThrowingGraph.cs)
- [Cpp2IL.Core/Analysis/SsaForm.cs](Cpp2IL.Core/Analysis/SsaForm.cs)
- [Cpp2IL.Core/Analysis/StackAnalyzer.cs](Cpp2IL.Core/Analysis/StackAnalyzer.cs)
- [Cpp2IL.Core/Graphs/Block.cs](Cpp2IL.Core/Graphs/Block.cs)
- [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs](Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs)
- [Cpp2IL.Core/Il2CppApiFunctions/WasmKeyFunctionAddresses.cs](Cpp2IL.Core/Il2CppApiFunctions/WasmKeyFunctionAddresses.cs)
- [Cpp2IL.Core/InstructionSets/Arm64InstructionSet.cs](Cpp2IL.Core/InstructionSets/Arm64InstructionSet.cs)
- [Cpp2IL.Core/InstructionSets/ArmV7InstructionSet.cs](Cpp2IL.Core/InstructionSets/ArmV7InstructionSet.cs)
- [Cpp2IL.Core/InstructionSets/WasmInstructionSet.cs](Cpp2IL.Core/InstructionSets/WasmInstructionSet.cs)
- [Cpp2IL.Core/OutputFormats/DiffableCsOutputFormat.cs](Cpp2IL.Core/OutputFormats/DiffableCsOutputFormat.cs)
- [Cpp2IL.Core/OutputFormats/IsilDumpOutputFormat.cs](Cpp2IL.Core/OutputFormats/IsilDumpOutputFormat.cs)
- [Cpp2IL.Core/OutputFormats/WasmMappingOutputFormat.cs](Cpp2IL.Core/OutputFormats/WasmMappingOutputFormat.cs)
- [Cpp2IL.Core/Utils/CsFileUtils.cs](Cpp2IL.Core/Utils/CsFileUtils.cs)
- [Cpp2IL.Core/Utils/WasmUtils.cs](Cpp2IL.Core/Utils/WasmUtils.cs)
- [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs](Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs)
- [LibCpp2IL/Metadata/Il2CppFieldDefinition.cs](LibCpp2IL/Metadata/Il2CppFieldDefinition.cs)

</details>



This document describes the Control Flow Graph (CFG) output format in Cpp2IL, which provides a visual representation of a method's execution flow. This format is useful for understanding method structure, analyzing code paths, and debugging the decompilation process.

## Overview

The Control Flow Graph output format generates DOT graph files (compatible with GraphViz) for each analyzed method in the IL2CPP binary. These graphs represent the control flow structure of methods, showing how basic blocks of instructions are connected through branches, jumps, and calls.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NLS1["Method Analysis"]
        NLS2["Visual Graph"]
    end

    subgraph "Code Entity Space"
        CES1["MethodAnalysisContext.Analyze()"]
        CES2["ISILControlFlowGraph"]
        CES3["ControlFlowGraphOutputFormat"]
        CES4["DotNetGraph.Core.DotGraph"]
    end

    NLS1 --> CES1
    CES1 --> CES2
    CES2 --> CES3
    CES3 --> CES4
    CES4 --> NLS2
```

Sources: [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:15-26](), [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:8-13]()

## Architecture

The Control Flow Graph output system integrates with Cpp2IL's core analysis pipeline via the plugin system. It operates as one of the available output formats, processing method analysis results after they've been parsed from IL2CPP binaries and translated into the Instruction Set Independent Language (ISIL).

```mermaid
flowchart LR
    A["ApplicationAnalysisContext"] --> B["MethodAnalysisContext"]
    B -- "Analyze()" --> C["ISILControlFlowGraph"]
    C --> D["ControlFlowGraphOutputFormat"]
    D -- "GenerateGraph()" --> E["DOT Graph Files"]
    
    subgraph "Method Processing Pipeline"
        B
        C
    end
```

Sources: [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:40-67](), [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:48-69]()

## Core Components

### ISILControlFlowGraph

The `ISILControlFlowGraph` class [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:8-8]() is the central data structure that represents a control flow graph. It maintains a collection of `Block` objects and the connections between them.

Key properties and methods:
- `EntryBlock`: The entry point of the CFG [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:10-10]().
- `ExitBlock`: The exit point of the CFG [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:11-11]().
- `Blocks`: List of all blocks in the CFG [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:13-13]().
- `Instructions`: A property that performs a BFS search to return all instructions in the graph [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:15-44]().
- `RemoveUnreachableBlocks()`: Detaches and removes blocks not reachable from the entry point [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:87-134]().
- `RemoveNops()`: Removes NOP instructions that are not branch targets [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:136-191]().

### Block

A `Block` [Cpp2IL.Core/Graphs/Block.cs:8-8]() represents a basic block—a sequence of instructions with a single entry point and a single exit point.

Key properties:
- `BlockType`: The type of block (Entry, Exit, OneWay, TwoWay, etc.) [Cpp2IL.Core/Graphs/Block.cs:10-10]().
- `Predecessors` / `Successors`: Connections to other blocks [Cpp2IL.Core/Graphs/Block.cs:11-12]().
- `Instructions`: The ISIL instructions contained in this block [Cpp2IL.Core/Graphs/Block.cs:17-17]().
- `Use` / `Def`: Lists used for data flow analysis [Cpp2IL.Core/Graphs/Block.cs:14-15]().

### ControlFlowGraphOutputFormat

The `ControlFlowGraphOutputFormat` [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:15-15]() class implements the `Cpp2IlOutputFormat` interface. It iterates through all assemblies and types, calling `Analyze()` on each method [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:47-47]() and converting the resulting `ISILControlFlowGraph` into a `DotGraph` using the `DotNetGraph` library [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:84-150]().

Sources: [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:8-13](), [Cpp2IL.Core/Graphs/Block.cs:8-22](), [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:15-70]()

## Graph Analysis and Optimization

Before outputting the graph, several optimization and analysis passes are performed on the `ISILControlFlowGraph` within the `StackAnalyzer.Analyze` method [Cpp2IL.Core/Analysis/StackAnalyzer.cs:28-53]():

1. **Unreachable Block Removal**: Calls `RemoveUnreachableBlocks()` to clean the graph [Cpp2IL.Core/Analysis/StackAnalyzer.cs:33-33]().
2. **Stack Traversal**: The `TraverseGraph` method calculates the stack state for each block and instruction [Cpp2IL.Core/Analysis/StackAnalyzer.cs:142-184](). If the stack does not settle, a `DecompilerException` is thrown [Cpp2IL.Core/Analysis/StackAnalyzer.cs:183-183]().
3. **Offset Correction**: `CorrectOffsets` converts relative stack offsets into absolute offsets based on the calculated stack size at that instruction [Cpp2IL.Core/Analysis/StackAnalyzer.cs:99-139]().
4. **SSA Form Construction**: The `SsaForm.Build` method converts the graph into minimal SSA form, inserting phi functions and renaming registers [Cpp2IL.Core/Analysis/SsaForm.cs:28-41]().
5. **Nop and Empty Block Removal**: Calls `RemoveNops()` and `RemoveEmptyBlocks()` to simplify the final graph structure [Cpp2IL.Core/Analysis/StackAnalyzer.cs:51-52]().

Sources: [Cpp2IL.Core/Analysis/StackAnalyzer.cs:28-184](), [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:136-232](), [Cpp2IL.Core/Analysis/SsaForm.cs:19-41]()

## Output Organization

The output is organized hierarchically based on the assembly and type structure:
1. **Root**: `CFGDump/` directory [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:22-22]().
2. **Assembly**: Folders named after the cleaned assembly name [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:158-158]().
3. **Namespace**: Subdirectories generated from the namespace split [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:192-192]().
4. **Method Files**: DOT files are written with a filename representing the type hierarchy (handling nested types with `_NestedType_` separators) [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:186-189]().

Sources: [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:152-214]()

## Alternative Output Formats

While the CFG plugin provides DOT files, other formats offer different views of the analyzed code:

| Format | Class | Purpose |
| :--- | :--- | :--- |
| **ISIL Dump** | `IsilDumpOutputFormat` | Generates text files containing the raw disassembly and translated ISIL instructions. |
| **Diffable C#** | `DiffableCsOutputFormat` | Generates C# files optimized for version control diffing (alphabetical sorting, no addresses, constant-line method bodies) [Cpp2IL.Core/OutputFormats/DiffableCsOutputFormat.cs:19-34](). |
| **Wasm Mapping** | `WasmMappingOutputFormat` | Specifically maps WASM function bodies to metadata. |

```mermaid
flowchart TD
    subgraph "Output Selection"
        ID1["--output-as cfg"]
        ID2["--output-as diffable-cs"]
        ID3["--output-as isil"]
    end

    subgraph "Implementation Classes"
        CES1["ControlFlowGraphOutputFormat"]
        CES2["DiffableCsOutputFormat"]
        CES3["IsilDumpOutputFormat"]
    end

    ID1 --> CES1
    ID2 --> CES2
    ID3 --> CES3
```

Sources: [Cpp2IL.Core/OutputFormats/DiffableCsOutputFormat.cs:19-34](), [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:15-18]()

## Block Types and Flow Control

The `Block.CalculateBlockType()` method determines a block's behavior based on its final instruction [Cpp2IL.Core/Graphs/Block.cs:39-61]():

| Block Type | Determining OpCode | Description |
| :--- | :--- | :--- |
| `OneWay` | `OpCode.Jump` | Unconditional branch to a single target [Cpp2IL.Core/Graphs/Block.cs:48-48](). |
| `TwoWay` | `OpCode.ConditionalJump` | Branch with two possible outcomes (True/False) [Cpp2IL.Core/Graphs/Block.cs:49-49](). |
| `TailCall` | `OpCode.IndirectJump` / Call+Exit | Switch statements or a call immediately followed by an exit [Cpp2IL.Core/Graphs/Block.cs:50-59](). |
| `Call` | `OpCode.Call` / `CallVoid` | Finishes with a method call [Cpp2IL.Core/Graphs/Block.cs:51-51](). |
| `Return` | `OpCode.Return` | Finishes with a return instruction [Cpp2IL.Core/Graphs/Block.cs:52-52](). |
| `Fall` | Other | Execution falls through to the next block [Cpp2IL.Core/Graphs/Block.cs:53-53](). |

Sources: [Cpp2IL.Core/Graphs/Block.cs:39-61](), [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:50-60]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core/Api/Cpp2IlPlugin.cs](Cpp2IL.Core/Api/Cpp2IlPlugin.cs)
- [Cpp2IL.Core/Attributes/RegisterCpp2IlPluginAttribute.cs](Cpp2IL.Core/Attributes/RegisterCpp2IlPluginAttribute.cs)
- [Cpp2IL.Core/Cpp2IlCorePlugin.cs](Cpp2IL.Core/Cpp2IlCorePlugin.cs)
- [Cpp2IL.Core/Cpp2IlPluginManager.cs](Cpp2IL.Core/Cpp2IlPluginManager.cs)
- [Cpp2IL.Core/OutputFormats/WasmNameSectionOutputFormat.cs](Cpp2IL.Core/OutputFormats/WasmNameSectionOutputFormat.cs)
- [Cpp2IL.Plugin.Mfuscator/SortedCollection.cs](Cpp2IL.Plugin.Mfuscator/SortedCollection.cs)
- [LibCpp2IL/LibCpp2IlContextBuilder.cs](LibCpp2IL/LibCpp2IlContextBuilder.cs)

</details>



## Purpose and Scope

This document describes the Plugin System of Cpp2IL, which allows developers to extend the functionality of the core application without modifying its source code. The Plugin System enables the addition of new output formats, support for additional binary formats, and enhancements to the analysis process through a modular architecture.

## Overview

The Cpp2IL Plugin System is managed by the `Cpp2IlPluginManager`, which handles the discovery, instantiation, and lifecycle of plugins. Plugins are loaded at runtime from a designated directory and can register for various hooks, such as handling custom game paths or providing fallback logic for binary registration.

Title: Plugin System Overview
```mermaid
flowchart TB
    subgraph "Core Framework [Cpp2IL.Core]"
        Manager["Cpp2IlPluginManager"]
        Base["Cpp2IlPlugin (Base Class)"]
        Args["Cpp2IlRuntimeArgs"]
    end

    subgraph "Plugin Discovery"
        Attr["RegisterCpp2IlPluginAttribute"]
        LoadDir["LoadFromDirectory()"]
        Init["InitAll()"]
    end

    subgraph "Extension Points"
        BinaryReg["LibCpp2IlBinaryRegistry"]
        PathHandler["HandleGamePath()"]
        Fallback["OnRegistrationStructLocationFailure"]
        Fixup["MetadataFixupFuncs"]
    end

    Manager --> LoadDir
    LoadDir --> Attr
    Attr --> Init
    Init --> Base
    Base --> PathHandler
    Base --> BinaryReg
    Base --> Fallback
    Base --> Fixup
```

Sources: [Cpp2IL.Core/Cpp2IlPluginManager.cs:14-110](), [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:8-69]()

## Plugin Architecture

Plugins in Cpp2IL are implemented as separate .NET assemblies. The system uses assembly-level attributes to identify plugin entry points, allowing the `Cpp2IlPluginManager` to instantiate them via reflection.

### Plugin Loading Mechanism

The `Cpp2IlPluginManager` performs two main phases:
1.  **Loading**: `LoadFromDirectory` enumerates `.dll` files in a folder and loads them into the current `AppDomain` using `Assembly.LoadFrom` [Cpp2IL.Core/Cpp2IlPluginManager.cs:21-36]().
2.  **Initialization**: `InitAll` scans all loaded assemblies for the `RegisterCpp2IlPluginAttribute` [Cpp2IL.Core/Cpp2IlPluginManager.cs:38-50](). It creates instances of the specified `PluginType` [Cpp2IL.Core/Cpp2IlPluginManager.cs:52-66]() and invokes their `OnLoad` method [Cpp2IL.Core/Cpp2IlPluginManager.cs:69-81]().

### The Cpp2IlPlugin Base Class

All plugins must inherit from the `Cpp2IlPlugin` abstract class. This class provides utility methods and defines the lifecycle hooks:

| Member | Description |
| --- | --- |
| `Name` / `Description` | Abstract properties for identification [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:27-28](). |
| `OnLoad()` | Abstract method called during plugin initialization [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:30](). |
| `HandleGamePath()` | Virtual method to intercept and process user-provided paths (e.g., extracting APKs) [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:50](). |
| `RegisterBinaryFormat<T>()` | Helper to register new `Il2CppBinary` parsers into `LibCpp2IlBinaryRegistry` [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:32-33](). |
| `RegisterMetadataFixupFunc()` | Adds a function to `Cpp2IlPluginManager.MetadataFixupFuncs` to repair metadata before parsing [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:38-42](). |
| `GetTemporaryFilePath()` | Manages temporary files that are automatically deleted in `CallOnFinish` [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:19-25](). |

Sources: [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:8-69](), [Cpp2IL.Core/Cpp2IlPluginManager.cs:43-66]()

## Key Extension Points

The plugin system bridges the "Natural Language" requirements of a user (e.g., "Analyze this PS4 PKG") to the "Code Entity" space of Cpp2IL.

### Game Path Handling
When a user provides a path to the CLI, the `Cpp2IlPluginManager.TryProcessGamePath` method iterates through all loaded plugins. If a plugin's `HandleGamePath` returns `true`, the path is considered handled, and the `Cpp2IlRuntimeArgs` are populated with the resulting binary and metadata paths [Cpp2IL.Core/Cpp2IlPluginManager.cs:92-101]().

### Binary Parsing & Fallbacks
Plugins can register handlers for when the core library fails to find the `Il2CppCodeRegistration` or `Il2CppMetadataRegistration` structures. This is done via `RegisterBinaryRegistrationFuncFallbackHandler`, which hooks into the `Il2CppBinary.OnRegistrationStructLocationFailure` event [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:35-36]().

### Metadata Fixups
If a `global-metadata.dat` file is obfuscated or non-standard, plugins can register a `MetadataFixupFunc`. The `LibCpp2IlContextBuilder` will attempt to use these registered functions if the initial metadata read fails [LibCpp2IL/LibCpp2IlContextBuilder.cs:34-53]().

Title: User Intent to Code Entity Mapping
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        UserPath["'Analyze my .apk file'"]
        MissingStruct["'Metadata structures are stripped'"]
        CorruptMeta["'The metadata is obfuscated/corrupt'"]
    end

    subgraph "Code Entity Space"
        HandlePath["Cpp2IlPlugin.HandleGamePath()"]
        RuntimeArgs["Cpp2IlRuntimeArgs"]
        FallbackEvent["Il2CppBinary.OnRegistrationStructLocationFailure"]
        FixupFunc["LibCpp2IlMain.MetadataFixupFunc"]
    end

    UserPath -.-> HandlePath
    HandlePath --> RuntimeArgs
    MissingStruct -.-> FallbackEvent
    CorruptMeta -.-> FixupFunc
```

Sources: [Cpp2IL.Core/Cpp2IlPluginManager.cs:92-101](), [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:35-42](), [LibCpp2IL/LibCpp2IlContextBuilder.cs:34-53]()

## Built-in Plugins

Cpp2IL includes several built-in plugins that provide additional functionality out of the box. The core functionality itself is initialized via a special `Cpp2IlCorePlugin` [Cpp2IL.Core/Cpp2IlCorePlugin.cs:15-72]().

| Plugin | Description |
|--------|-------------|
| **ControlFlowGraph** | Generates DOT files for visualizing method logic. |
| **BuildReport** | Produces a JSON report containing analysis statistics and metadata. |
| **StrippedCodeRegSupport** | Reconstructs `CodeRegistration` using string heuristics when it is missing from the binary. |
| **OrbisPkg** | Enables loading of PlayStation 4/5 PKG files. |
| **Pdb** | Generates Windows PDB symbol files for use in debuggers or decompilers. |
| **Mfuscator** | Support for mfuscator-obfuscated metadata files. |

For details, see [Built-in Plugins](#8.1).

## Creating Custom Plugins

Developing a custom plugin involves implementing the `Cpp2IlPlugin` class and using the `RegisterCpp2IlPlugin` assembly attribute [Cpp2IL.Core/Attributes/RegisterCpp2IlPluginAttribute.cs:8-23](). During `OnLoad`, plugins can register:
- **Output Formats**: Via `OutputFormatRegistry.Register<T>()` [Cpp2IL.Core/Cpp2IlCorePlugin.cs:44-52]().
- **Processing Layers**: Via `ProcessingLayerRegistry.Register<T>()` [Cpp2IL.Core/Cpp2IlCorePlugin.cs:56-61]().
- **Instruction Sets**: Via `InstructionSetRegistry.RegisterInstructionSet<T>()` [Cpp2IL.Core/Cpp2IlCorePlugin.cs:28-36]().
- **Binary Formats**: Via `RegisterBinaryFormat<T>()` [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:32-33]().

For details, see [Creating Custom Plugins](#8.2).

## Integration with Core Systems

The plugin system is tightly integrated with the analysis lifecycle, from path resolution to final cleanup.

Title: Plugin Lifecycle Sequence
```mermaid
sequenceDiagram
    participant Manager as Cpp2IlPluginManager
    participant Plugin as CustomPlugin
    participant Registry as LibCpp2IlBinaryRegistry

    Note over Manager: On Startup
    Manager->>Plugin: OnLoad()
    Plugin->>Registry: RegisterBinaryFormat<T>()
    Note over Manager: During Path Resolution
    Manager->>Plugin: HandleGamePath(path, args)
    Plugin-->>Manager: true (args populated)
    Note over Manager: On Shutdown
    Manager->>Plugin: CallOnFinish()
    Plugin->>Plugin: OnFinish() (Clean Temp Files)
```

Sources: [Cpp2IL.Core/Cpp2IlPluginManager.cs:69-81](), [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:50-61](), [Cpp2IL.Core/Cpp2IlPluginManager.cs:103-109]()

---

# Page: Built-in Plugins

# Built-in Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core/Api/PluginLogger.cs](Cpp2IL.Core/Api/PluginLogger.cs)
- [Cpp2IL.Core/Logging/Logger.cs](Cpp2IL.Core/Logging/Logger.cs)
- [Cpp2IL.Plugin.BuildReport/BuildReportPlugin.cs](Cpp2IL.Plugin.BuildReport/BuildReportPlugin.cs)
- [Cpp2IL.Plugin.BuildReport/Cpp2IL.Plugin.BuildReport.csproj](Cpp2IL.Plugin.BuildReport/Cpp2IL.Plugin.BuildReport.csproj)
- [Cpp2IL.Plugin.ControlFlowGraph/Cpp2IL.Plugin.ControlFlowGraph.csproj](Cpp2IL.Plugin.ControlFlowGraph/Cpp2IL.Plugin.ControlFlowGraph.csproj)
- [Cpp2IL.Plugin.Mfuscator/Cpp2IL.Plugin.Mfuscator.csproj](Cpp2IL.Plugin.Mfuscator/Cpp2IL.Plugin.Mfuscator.csproj)
- [Cpp2IL.Plugin.Mfuscator/MfuscatorSupportPlugin.cs](Cpp2IL.Plugin.Mfuscator/MfuscatorSupportPlugin.cs)
- [Cpp2IL.Plugin.OrbisPkg/Cpp2IL.Plugin.OrbisPkg.csproj](Cpp2IL.Plugin.OrbisPkg/Cpp2IL.Plugin.OrbisPkg.csproj)
- [Cpp2IL.Plugin.Pdb/Cpp2IL.Plugin.Pdb.csproj](Cpp2IL.Plugin.Pdb/Cpp2IL.Plugin.Pdb.csproj)
- [Cpp2IL.Plugin.StrippedCodeRegSupport/Cpp2IL.Plugin.StrippedCodeRegSupport.csproj](Cpp2IL.Plugin.StrippedCodeRegSupport/Cpp2IL.Plugin.StrippedCodeRegSupport.csproj)
- [Cpp2IL.Plugin.StrippedCodeRegSupport/StrippedCodeRegSupportPlugin.cs](Cpp2IL.Plugin.StrippedCodeRegSupport/StrippedCodeRegSupportPlugin.cs)
- [Cpp2IL.slnx](Cpp2IL.slnx)
- [LibCpp2ILTests/Tests.cs](LibCpp2ILTests/Tests.cs)
- [StableNameDotNet/Extensions.cs](StableNameDotNet/Extensions.cs)

</details>



This page documents the built-in plugins included with Cpp2IL that extend its core functionality. These plugins provide specialized features such as control flow visualization, support for proprietary console formats, advanced recovery of stripped metadata structures, and de-obfuscation of mangled metadata.

## Overview of the Plugin System

Cpp2IL uses a modular architecture where the `Cpp2IlPluginManager` loads assemblies marked with the `RegisterCpp2IlPlugin` attribute. Built-in plugins are located in the `Cpp2IL.Plugin.*` projects and are bundled with releases.

### Plugin Architecture Mapping

The following diagram bridges the high-level plugin concepts to the specific code entities that implement them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        CFG_Desc["Control Flow Visualization"]
        Obf_Desc["Metadata De-obfuscation"]
        Stripped_Desc["Stripped Binary Recovery"]
        Pkg_Desc["Console Package Support"]
    end

    subgraph "Code Entity Space"
        CFG_Plugin["ControlFlowGraphOutputFormat"]
        Mfusc_Plugin["MfuscatorSupportPlugin"]
        Stripped_Plugin["StrippedCodeRegSupportPlugin"]
        Orbis_Plugin["OrbisPkgPlugin"]
        
        Core_Plugin["Cpp2IlPlugin (Base Class)"]
        Reg_Attr["RegisterCpp2IlPluginAttribute"]
    end

    CFG_Desc --- CFG_Plugin
    Obf_Desc --- Mfusc_Plugin
    Stripped_Desc --- Stripped_Plugin
    Pkg_Desc --- Orbis_Plugin

    CFG_Plugin -- "Inherits" --> Core_Plugin
    Mfusc_Plugin -- "Inherits" --> Core_Plugin
    Stripped_Plugin -- "Inherits" --> Core_Plugin
    Orbis_Plugin -- "Inherits" --> Core_Plugin

    CFG_Plugin -- "Registered via" --> Reg_Attr
    Mfusc_Plugin -- "Registered via" --> Reg_Attr
    Stripped_Plugin -- "Registered via" --> Reg_Attr
    Orbis_Plugin -- "Registered via" --> Reg_Attr
```
Sources: [Cpp2IL.Plugin.StrippedCodeRegSupport/StrippedCodeRegSupportPlugin.cs:8-12](), [Cpp2IL.Plugin.Mfuscator/MfuscatorSupportPlugin.cs:7-12](), [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:1-10]()

## 1. StrippedCodeRegSupport Plugin

The `StrippedCodeRegSupportPlugin` is a critical recovery tool for modern IL2CPP games (Unity 2020.2+) where the `Il2CppCodeRegistration` structure has been inlined or stripped by the compiler, leaving the binary without a direct pointer to method implementations.

### Implementation and Data Flow
The plugin hooks into the `Il2CppBinary` registration failure handler via `RegisterBinaryRegistrationFuncFallbackHandler`. It attempts to reconstruct the `pCodegenModules` pointer, which is the only critical part of `Il2CppCodeRegistration` needed for a successful dump.

```mermaid
sequenceDiagram
    participant B as "Il2CppBinary"
    participant P as "StrippedCodeRegSupportPlugin"
    participant S as "BinarySearcher"

    B->>B: Init() fails to find CodeReg
    B->>P: OnReadFail(binary, metadata, ...)
    P->>S: FindAllStrings("mscorlib.dll\0")
    S-->>P: List of Virtual Addresses
    P->>S: FindAllMappedWords(mscorlibVAs)
    S-->>P: Potential CodeGenModules
    P->>P: TryFindCodeGenModulesListFromMscorlibGoingForward()
    P-->>B: Return Dummy Il2CppCodeRegistration
```
Sources: [Cpp2IL.Plugin.StrippedCodeRegSupport/StrippedCodeRegSupportPlugin.cs:19-22](), [Cpp2IL.Plugin.StrippedCodeRegSupport/StrippedCodeRegSupportPlugin.cs:24-78](), [Cpp2IL.Plugin.StrippedCodeRegSupport/StrippedCodeRegSupportPlugin.cs:107-136]()

### Key Functions
| Function | Description |
| :--- | :--- |
| `OnReadFail` | Entry point for fallback logic. Requires Metadata v27+. [Cpp2IL.Plugin.StrippedCodeRegSupport/StrippedCodeRegSupportPlugin.cs:24-37]() |
| `TryReadCodeGenModuleFromPointer` | Validates if a memory address points to a valid `Il2CppCodeGenModule` by checking the module name string for ASCII characters. [Cpp2IL.Plugin.StrippedCodeRegSupport/StrippedCodeRegSupportPlugin.cs:107-136]() |
| `TryFindCodeGenModulesListFromMscorlibGoingForward` | Iterates forward from a known module pointer until an invalid entry or null is found to determine the bounds of the global `CodeGenModules` array. [Cpp2IL.Plugin.StrippedCodeRegSupport/StrippedCodeRegSupportPlugin.cs:80-105]() |

Sources: [Cpp2IL.Plugin.StrippedCodeRegSupport/StrippedCodeRegSupportPlugin.cs:24-136]()

## 2. ControlFlowGraph Plugin

The `ControlFlowGraphOutputFormat` plugin provides a visual representation of method logic by exporting the `ISILControlFlowGraph` into Graphviz DOT files.

### Technical Detail
This plugin implements `Cpp2IlOutputFormat` with the ID `cfg`. It triggers a full analysis of each `MethodAnalysisContext` to populate the `ControlFlowGraph` property before rendering.

```mermaid
classDiagram
    class ControlFlowGraphOutputFormat {
        +OutputFormatId: "cfg"
        +DoOutput(ApplicationAnalysisContext, outputRoot)
        -GenerateGraph(ISILControlFlowGraph, MethodAnalysisContext) DotGraph
    }
    class ISILControlFlowGraph {
        +List~Block~ Blocks
    }
    class Block {
        +int ID
        +BlockType BlockType
        +List~Block~ Successors
        +ToString() string
    }
    ControlFlowGraphOutputFormat ..> ISILControlFlowGraph : processes
    ISILControlFlowGraph "1" *-- "many" Block : contains
```
Sources: [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:14-19](), [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:78-144]()

### Output Organization
The plugin replicates the assembly and namespace hierarchy on disk, creating a folder structure that mirrors the managed code's organization.
- **Path Generation**: Uses `GetFilePathForMethod` to handle nested types and illegal Windows filename characters. [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:152-192]()
- **Visual Cues**: 
    - **Green Nodes**: Entry points (`BlockType.Entry`). [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:126-130]()
    - **Red Nodes**: Exit points (`BlockType.Exit`). [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:131-135]()
    - **Box Nodes**: Standard basic blocks containing ISIL instructions. [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:136-140]()

Sources: [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:123-147]()

## 3. Mfuscator Support Plugin

The `MfuscatorSupportPlugin` is designed to handle metadata files that have been obfuscated or mangled by "mfuscator". It uses heuristic-based reconstruction to fix encrypted headers and re-align metadata sections.

### Header Decryption Logic
The plugin identifies the encryption parameters by analyzing the relationships between encrypted bytes in the header, assuming top bytes of metadata offsets should be zero.

```mermaid
graph TD
    Data["Encrypted Metadata Span"] --> Derive["DeriveXorKey()"]
    Derive --> IsPlus{"isPlus?"}
    IsPlus -- "Yes" --> PlusRot["(xorKey + offset + i)"]
    IsPlus -- "No" --> MinusRot["(xorKey - (offset + i))"]
    PlusRot --> CyclicXorHeader["CyclicXorHeader()"]
    MinusRot --> CyclicXorHeader
    CyclicXorHeader --> DecHeader["Decrypted Il2CppGlobalMetadataHeader"]
```
Sources: [Cpp2IL.Plugin.Mfuscator/MfuscatorSupportPlugin.cs:56-76](), [Cpp2IL.Plugin.Mfuscator/MfuscatorSupportPlugin.cs:78-103]()

- `DeriveXorKey`: Scans for patterns that look like sequential XORed zero-bytes. [Cpp2IL.Plugin.Mfuscator/MfuscatorSupportPlugin.cs:78-103]()
- `DecryptHeader`: Reconstructs the header fields and identifies the key rotation used for the `stringLiteral` data section. [Cpp2IL.Plugin.Mfuscator/MfuscatorSupportPlugin.cs:105-164]()

### Metadata Fixup
The plugin registers a fixup function via `RegisterMetadataFixupFunc`. It attempts to find valid paths through the mangled metadata by checking the alignment and length of critical sections like `methods`, `fields`, and `stringLiteral`.

Sources: [Cpp2IL.Plugin.Mfuscator/MfuscatorSupportPlugin.cs:51-54](), [Cpp2IL.Plugin.Mfuscator/MfuscatorSupportPlugin.cs:166-170]()

## 4. Pdb Plugin

The `PdbOutputFormat` (ID `pdb`) generates Windows PDB symbol files for the reconstructed assemblies using the `AssetRipper.Bindings.MsPdbCore` library.

- **Integration**: Works alongside the `AsmResolverDllOutputFormat` to provide symbols for the dummy DLLs. [Cpp2IL.Plugin.Pdb/Cpp2IL.Plugin.Pdb.csproj:34]()
- **Functionality**: Maps IL2CPP method virtual addresses to the generated managed methods, allowing debuggers to resolve names when attached to the game process.

Sources: [Cpp2IL.Plugin.Pdb/PdbOutputFormat.cs:1-20]()

## 5. OrbisPkg Plugin

The `OrbisPkg` plugin adds support for loading PlayStation 4 and PlayStation 5 game packages (`.pkg`).

- **Handling**: Uses `LibOrbisPkg.Core` to parse the package structure. [Cpp2IL.Plugin.OrbisPkg/Cpp2IL.Plugin.OrbisPkg.csproj:34-37]()
- **Data Flow**: It extracts the `eboot.bin` and `global-metadata.dat` from the package and passes them to the core `LibCpp2IlContextBuilder`.

Sources: [Cpp2IL.Plugin.OrbisPkg/OrbisPkgPlugin.cs:1-10]()

## 6. BuildReport Plugin

The `BuildReport` plugin generates a JSON-formatted analysis report summarizing the results of the Cpp2IL execution.

- **Data Captured**: Includes metadata and binary versions, success/failure counts for method analysis, and details about the target application.
- **Output Format**: Registered as `buildreport` in the `OutputFormatRegistry`.

Sources: [Cpp2IL.Plugin.BuildReport/BuildReportOutputFormat.cs:1-10](), [Cpp2IL.Plugin.BuildReport/BuildReportPlugin.cs:1-15]()

## Summary Table of Built-in Support

| Plugin | Project Name | Primary Role |
| :--- | :--- | :--- |
| **CFG** | `Cpp2IL.Plugin.ControlFlowGraph` | Visualization of method logic flow via DOT files. |
| **PDB** | `Cpp2IL.Plugin.Pdb` | Generation of Windows symbol files for debuggers. |
| **StrippedCodeReg** | `Cpp2IL.Plugin.StrippedCodeRegSupport` | Fallback recovery of `CodeGenModules` for Unity 2020.2+. |
| **OrbisPkg** | `Cpp2IL.Plugin.OrbisPkg` | Loader for PlayStation 4/5 game packages. |
| **Mfuscator** | `Cpp2IL.Plugin.Mfuscator` | De-obfuscation and reconstruction of mangled metadata. |
| **BuildReport** | `Cpp2IL.Plugin.BuildReport` | Analysis summary and metadata statistics in JSON. |

Sources: [Cpp2IL.Plugin.StrippedCodeRegSupport/StrippedCodeRegSupportPlugin.cs:16-17](), [Cpp2IL.Plugin.ControlFlowGraph/ControlFlowGraphOutputFormat.cs:16-17](), [Cpp2IL.Plugin.Mfuscator/MfuscatorSupportPlugin.cs:49-50]()

---

# Page: Creating Custom Plugins

# Creating Custom Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core/Api/Cpp2IlPlugin.cs](Cpp2IL.Core/Api/Cpp2IlPlugin.cs)
- [Cpp2IL.Core/Attributes/RegisterCpp2IlPluginAttribute.cs](Cpp2IL.Core/Attributes/RegisterCpp2IlPluginAttribute.cs)
- [Cpp2IL.Core/Cpp2IlPluginManager.cs](Cpp2IL.Core/Cpp2IlPluginManager.cs)
- [Cpp2IL.Plugin.Mfuscator/SortedCollection.cs](Cpp2IL.Plugin.Mfuscator/SortedCollection.cs)
- [LibCpp2IL/LibCpp2IlContextBuilder.cs](LibCpp2IL/LibCpp2IlContextBuilder.cs)
- [StableNameDotNet/Providers/ByRefTypeInfoProviderWrapper.cs](StableNameDotNet/Providers/ByRefTypeInfoProviderWrapper.cs)
- [StableNameDotNet/Providers/GenericInstanceTypeInfoProviderWrapper.cs](StableNameDotNet/Providers/GenericInstanceTypeInfoProviderWrapper.cs)
- [StableNameDotNet/Providers/GenericParameterTypeInfoProviderWrapper.cs](StableNameDotNet/Providers/GenericParameterTypeInfoProviderWrapper.cs)
- [StableNameDotNet/Providers/IFieldInfoProvider.cs](StableNameDotNet/Providers/IFieldInfoProvider.cs)
- [StableNameDotNet/Providers/ITypeInfoProvider.cs](StableNameDotNet/Providers/ITypeInfoProvider.cs)
- [StableNameDotNet/Providers/PointerTypeInfoProviderWrapper.cs](StableNameDotNet/Providers/PointerTypeInfoProviderWrapper.cs)
- [StableNameDotNet/StableNameGenerator.cs](StableNameDotNet/StableNameGenerator.cs)
- [StableNameDotNet/UniqueIdentifierGenerator.cs](StableNameDotNet/UniqueIdentifierGenerator.cs)

</details>



This document provides a technical guide for developers extending Cpp2IL's functionality via custom plugins. Plugins allow for the addition of new binary formats, custom processing layers, handling of unique game package formats, and integration with the `StableNameDotNet` renaming engine.

## Plugin System Architecture

The `Cpp2IlPluginManager` is responsible for discovering, instantiating, and initializing plugins. It scans the `Plugins` directory for `.dll` files and loads them into the process [Cpp2IL.Core/Cpp2IlPluginManager.cs:21-36]().

### Plugin Lifecycle and Discovery

Plugins are identified by the `RegisterCpp2IlPluginAttribute` applied at the assembly level [Cpp2IL.Core/Attributes/RegisterCpp2IlPluginAttribute.cs:7-8](). The manager instantiates the plugin class using a parameterless constructor and invokes its `OnLoad` method [Cpp2IL.Core/Cpp2IlPluginManager.cs:38-84]().

### Plugin Interaction Flow

```mermaid
sequenceDiagram
    participant CLI as "Cpp2IL CLI/API"
    participant PM as "Cpp2IlPluginManager"
    participant P as "Custom Cpp2IlPlugin"
    participant R as "Registries"

    CLI->>PM: "LoadFromDirectory(pluginsDir)"
    PM->>PM: "Assembly.LoadFrom(file)"
    CLI->>PM: "InitAll()"
    PM->>P: "Activator.CreateInstance()"
    PM->>P: "OnLoad()"
    P->>R: "OutputFormatRegistry.Register<T>()"
    P->>R: "ProcessingLayerRegistry.Register<T>()"
    CLI->>PM: "TryProcessGamePath(gamePath, args)"
    PM->>P: "HandleGamePath(gamePath, args)"
    CLI->>PM: "CallOnFinish()"
    PM->>P: "OnFinish()"
```
Sources: [Cpp2IL.Core/Cpp2IlPluginManager.cs:14-110](), [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:8-69](), [Cpp2IL.Core/Attributes/RegisterCpp2IlPluginAttribute.cs:7-23]()

## Implementing Cpp2IlPlugin

Every plugin must inherit from the `Cpp2IlPlugin` abstract base class [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:8-9]().

### Key Methods and Properties
*   **`Name` / `Description`**: Metadata used for logging and identification [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:27-28]().
*   **`OnLoad()`**: The primary entry point for registration logic, such as registering instruction sets or output formats [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:30]().
*   **`HandleGamePath(string, ref Cpp2IlRuntimeArgs)`**: Allows a plugin to intercept a raw path (e.g., an APK or a custom container) and extract the necessary paths for the binary and metadata [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:50](), [Cpp2IL.Core/Cpp2IlPluginManager.cs:92-101]().
*   **`OnFinish()`**: Cleanup method called after the application completes its tasks [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:66-68]().

### Temporary File Management
Plugins can use `GetTemporaryFilePath()` to generate and track files that need to be deleted automatically when `CallOnFinish` is triggered [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:19-25]().

Sources: [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:8-69](), [Cpp2IL.Core/Cpp2IlPluginManager.cs:14-110]()

## Registering Extensions

Plugins typically register specialized components during `OnLoad`.

### Binary Formats
Plugins can add support for new executable formats by calling `RegisterBinaryFormat<T>` [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:32-33](). This requires:
1.  A validation `Func<byte[], bool>` to identify the format by header bytes.
2.  A factory `Func<MemoryStream, T>` where `T` inherits from `Il2CppBinary`.

### Metadata Fixups
If a game uses encrypted or obfuscated metadata, plugins can register a `LibCpp2IlMain.MetadataFixupFunc` via `RegisterMetadataFixupFunc` [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:38-42](). This function is called by the `LibCpp2IlContextBuilder` if the initial metadata read fails [LibCpp2IL/LibCpp2IlContextBuilder.cs:34-53]().

### Registration Struct Failure Handlers
For binaries where the `CodeRegistration` or `MetadataRegistration` cannot be found via standard heuristics, plugins can register a fallback handler via `RegisterBinaryRegistrationFuncFallbackHandler` [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:35-36]().

```mermaid
flowchart TD
    subgraph "Extension Points"
        A["Cpp2IlPlugin.OnLoad()"] --> B["OutputFormatRegistry.Register"]
        A --> C["ProcessingLayerRegistry.Register"]
        A --> D["LibCpp2IlBinaryRegistry.Register"]
        A --> E["RegisterMetadataFixupFunc"]
        A --> F["RegisterBinaryRegistrationFuncFallbackHandler"]
    end

    subgraph "Code Entities"
        B --> G["Cpp2IlOutputFormat"]
        C --> H["Cpp2IlProcessingLayer"]
        D --> I["Il2CppBinary"]
        E --> J["MetadataFixupFunc"]
        F --> K["RegistrationStructLocationFailureHandler"]
    end
```
Sources: [Cpp2IL.Core/Api/Cpp2IlPlugin.cs:30-42](), [LibCpp2IL/LibCpp2IlContextBuilder.cs:34-53](), [Cpp2IL.Core/Cpp2IlPluginManager.cs:18-19]()

## StableNameDotNet Integration

For plugins dealing with obfuscated games, `StableNameDotNet` provides a way to generate consistent names based on code structure rather than metadata strings.

### ITypeInfoProvider Implementation
To use the generator, you must wrap your type contexts in an `ITypeInfoProvider` [StableNameDotNet/Providers/ITypeInfoProvider.cs:6-7](). This interface provides the generator with the necessary structural information:
*   **Inheritance Hierarchy**: Provided via `GetBaseTypeHierarchy()` [StableNameDotNet/Providers/ITypeInfoProvider.cs:14]().
*   **Member Information**: Accessed through `FieldInfoProviders`, `MethodInfoProviders`, and `PropertyInfoProviders` [StableNameDotNet/Providers/ITypeInfoProvider.cs:60-64]().

Specialized wrappers exist for complex types:
*   `GenericInstanceTypeInfoProviderWrapper`: For generic instances [StableNameDotNet/Providers/GenericInstanceTypeInfoProviderWrapper.cs:6-9]().
*   `PointerTypeInfoProviderWrapper`: For pointer types [StableNameDotNet/Providers/PointerTypeInfoProviderWrapper.cs:7-9]().
*   `ByRefTypeInfoProviderWrapper`: For by-ref types [StableNameDotNet/Providers/ByRefTypeInfoProviderWrapper.cs:7-9]().

### Consistent Renaming
The `StableNameGenerator` uses these providers to build a unique name based on:
*   **Inheritance**: Depth and first unobfuscated base type [StableNameDotNet/StableNameGenerator.cs:45-55]().
*   **Attributes**: Visibility (via `ClassAccessNames`) and flags like `Abstract`, `Sealed`, or `Interface` [StableNameDotNet/StableNameGenerator.cs:57-78]().
*   **Members**: Signatures of fields, properties, and methods are pushed into a `UniqueIdentifierGenerator` [StableNameDotNet/StableNameGenerator.cs:82-154]().

Plugins can call `GetStableNameForType` to generate a name like `ClassPrivateSealed_Hash` to ensure consistency across game versions [StableNameDotNet/StableNameGenerator.cs:43-161]().

Sources: [StableNameDotNet/StableNameGenerator.cs:12-161](), [StableNameDotNet/Providers/ITypeInfoProvider.cs:6-65](), [StableNameDotNet/Providers/GenericInstanceTypeInfoProviderWrapper.cs:6-30](), [StableNameDotNet/UniqueIdentifierGenerator.cs:1-10]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core.Tests/AccessibilityExtensionsTests.cs](Cpp2IL.Core.Tests/AccessibilityExtensionsTests.cs)
- [Cpp2IL.Core.Tests/Cpp2IL.Core.Tests.csproj](Cpp2IL.Core.Tests/Cpp2IL.Core.Tests.csproj)
- [Cpp2IL.Core.Tests/DllOutputTests.cs](Cpp2IL.Core.Tests/DllOutputTests.cs)
- [Cpp2IL.Core.Tests/MethodOverridesTests.cs](Cpp2IL.Core.Tests/MethodOverridesTests.cs)
- [Cpp2IL.Core.Tests/TypeAnalysisContextExtensions.cs](Cpp2IL.Core.Tests/TypeAnalysisContextExtensions.cs)
- [Cpp2IL.Core/Extensions/AccessibilityExtensions.cs](Cpp2IL.Core/Extensions/AccessibilityExtensions.cs)
- [Cpp2IL.Core/Extensions/EnumerableExtensions.cs](Cpp2IL.Core/Extensions/EnumerableExtensions.cs)
- [Cpp2IL.Core/Extensions/StringExtensions.cs](Cpp2IL.Core/Extensions/StringExtensions.cs)
- [LibCpp2ILTests/LibCpp2ILTests.csproj](LibCpp2ILTests/LibCpp2ILTests.csproj)

</details>



The Cpp2IL project employs a comprehensive test infrastructure designed to validate the parsing of IL2CPP metadata, the accuracy of binary analysis, and the integrity of the generated managed assemblies. The test suite covers multiple Unity versions and architectures to ensure backward compatibility and regression testing across the evolving IL2CPP format.

## Test Infrastructure

Testing is primarily divided into two main projects: `LibCpp2ILTests` (using xUnit) for low-level metadata parsing and `Cpp2IL.Core.Tests` (using NUnit) for high-level analysis and assembly generation. 

### Test Projects and Frameworks

| Project | Test Framework | Primary Purpose |
| :--- | :--- | :--- |
| `LibCpp2ILTests` | xUnit | Validates `LibCpp2IL` metadata parsing, binary readers, and platform-specific headers (PE, ELF, Mach-O). |
| `Cpp2IL.Core.Tests` | NUnit | Validates `Cpp2IL.Core` analysis contexts, ISIL translation, method overrides, and DLL output. |

Both projects utilize `coverlet.msbuild` and `coverlet.collector` to track code coverage during test execution.

Sources: [LibCpp2ILTests/LibCpp2ILTests.csproj:19-26](), [Cpp2IL.Core.Tests/Cpp2IL.Core.Tests.csproj:20-29]()

### Test Game Loader
To facilitate consistent testing across different Unity environments, the `TestGameLoader` class provides helper methods to initialize the `Cpp2IlApi` and load specific "Simple" game projects stored in the repository. These "Simple" games are minimal IL2CPP builds used as ground truth for various analysis scenarios.

| Helper Method | Unity Version | Metadata Version | Target Project |
| :--- | :--- | :--- | :--- |
| `LoadSimple2019Game()` | 2019.4.34f1 | 24 | `Simple_2019_4_34` |
| `LoadSimple2022Game()` | 2022.3.35f1 | 29 | `Simple_2022_3_35` |
| `LoadSimpleV106Game()` | 6000.5.0a6 | 31 (Dynamic Width) | `Simple_6000_5_0_a6` |

Sources: [Cpp2IL.Core.Tests/MethodOverridesTests.cs:10-10](), [Cpp2IL.Core.Tests/AccessibilityExtensionsTests.cs:12-12]()

### Test Data Relationships
The following diagram illustrates how the test infrastructure interacts with the core API to prepare the `ApplicationAnalysisContext` used in almost all test cases.

Title: Test Infrastructure Lifecycle
```mermaid
graph TD
    subgraph "Test_Execution"
        NUnit["NUnit / xUnit Runner"]
        TestClass["e.g., MethodOverridesTests"]
    end

    subgraph "Cpp2IL_Core_Tests"
        TGL["TestGameLoader"]
        Paths["Paths.cs"]
    end

    subgraph "Cpp2IL_Core"
        API["Cpp2IlApi"]
        AAC["ApplicationAnalysisContext"]
    end

    NUnit --> TestClass
    TestClass --> TGL
    TGL --> Paths
    TGL --> API
    API --> AAC
    AAC --> TestClass
```
Sources: [Cpp2IL.Core.Tests/MethodOverridesTests.cs:8-11](), [Cpp2IL.Core.Tests/AccessibilityExtensionsTests.cs:10-15]()

## Unit and Integration Tests

The core test suite validates the semantic correctness of the analysis engine. This includes verifying that type hierarchies are correctly reconstructed and that member accessibility is properly calculated.

*   **Method Overrides**: The `MethodOverridesTests` class verifies that `MethodAnalysisContext` correctly identifies parent methods in the inheritance chain (e.g., `System.Object.GetHashCode`) and properly maps explicit interface implementations in `System.Collections.Generic.List<T>`.
*   **Accessibility Extensions**: `AccessibilityExtensionsTests` validates visibility rules between different `TypeAnalysisContext` instances using the `IsAccessibleTo` extension method, covering public, internal, and nested private visibility.
*   **DLL Output**: `DllOutputTests` ensures that the `AsmResolverDllOutputFormat` can successfully build valid assemblies and that `mscorlib` is correctly identified as its own core library without external references.
*   **Metadata Variants**: Specialized tests for modern IL2CPP features, such as dynamic-width indices in Unity 6000+ (v31 metadata).

For details, see [Unit and Integration Tests](#9.1).

Sources: [Cpp2IL.Core.Tests/MethodOverridesTests.cs:5-48](), [Cpp2IL.Core.Tests/AccessibilityExtensionsTests.cs:7-32](), [Cpp2IL.Core.Tests/DllOutputTests.cs:13-45](), [Cpp2IL.Core/Extensions/AccessibilityExtensions.cs:12-75]()

## Graphing and CFG Tests

Analysis of method bodies and control flow is tested through architecture-specific disassembler tests and graph construction helpers.

*   **Architecture Tests**: The `Arm64Disassembler` contains unit tests for specific instruction categories like `DataProcessingTests`, `LoadStoreTests`, and `SimdTest` to ensure the translation to ISIL is accurate.
*   **Control Flow Graphs**: The system uses `BasicGraph` and `ExceptionThrowingGraph` helpers in the `Cpp2IL.Core.Tests/Graphing` namespace to validate that the `IsilControlFlowGraph` correctly identifies basic block boundaries and handles branching logic.

For details, see [Graphing and CFG Tests](#9.2).

## Core Test Entities
This diagram maps the conceptual test categories to the specific classes and files that implement them.

Title: Test Class Mapping
```mermaid
classDiagram
    class TestGameLoader {
        +LoadSimple2019Game()
        +LoadSimple2022Game()
    }
    class MethodOverridesTests {
        +OverridesTests()
        +InterfaceMethodsShouldNotOverrideAnything()
    }
    class AccessibilityExtensionsTests {
        +AccessibilityTests()
    }
    class DllOutputTests {
        +AllAssembliesBuild()
        +MscorlibIsItsOwnCorLib()
    }
    class AccessibilityExtensions {
        <<internal static>>
        +IsAccessibleTo(TypeAnalysisContext, TypeAnalysisContext)
        +IsAssignableTo(TypeAnalysisContext, TypeAnalysisContext)
    }

    TestGameLoader ..> MethodOverridesTests : provides context
    MethodOverridesTests ..> TypeAnalysisContext : tests
    AccessibilityExtensionsTests ..> AccessibilityExtensions : tests
    DllOutputTests ..> AsmResolverDllOutputFormatDefault : tests
```
Sources: [Cpp2IL.Core.Tests/MethodOverridesTests.cs:5-10](), [Cpp2IL.Core.Tests/AccessibilityExtensionsTests.cs:7-12](), [Cpp2IL.Core.Tests/DllOutputTests.cs:13-20](), [Cpp2IL.Core/Extensions/AccessibilityExtensions.cs:10-15]()

---

# Page: Unit and Integration Tests

# Unit and Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core.Tests/AccessibilityExtensionsTests.cs](Cpp2IL.Core.Tests/AccessibilityExtensionsTests.cs)
- [Cpp2IL.Core.Tests/Analysis/SsaSimplifierTests.cs](Cpp2IL.Core.Tests/Analysis/SsaSimplifierTests.cs)
- [Cpp2IL.Core.Tests/Cpp2IL.Core.Tests.csproj](Cpp2IL.Core.Tests/Cpp2IL.Core.Tests.csproj)
- [Cpp2IL.Core.Tests/Cpp2IlApiTests.cs](Cpp2IL.Core.Tests/Cpp2IlApiTests.cs)
- [Cpp2IL.Core.Tests/DllOutputTests.cs](Cpp2IL.Core.Tests/DllOutputTests.cs)
- [Cpp2IL.Core.Tests/DynamicWidthTests.cs](Cpp2IL.Core.Tests/DynamicWidthTests.cs)
- [Cpp2IL.Core.Tests/IlGeneratorTests.cs](Cpp2IL.Core.Tests/IlGeneratorTests.cs)
- [Cpp2IL.Core.Tests/Isil/IsilFormattingTests.cs](Cpp2IL.Core.Tests/Isil/IsilFormattingTests.cs)
- [Cpp2IL.Core.Tests/MethodOverridesTests.cs](Cpp2IL.Core.Tests/MethodOverridesTests.cs)
- [Cpp2IL.Core.Tests/Paths.cs](Cpp2IL.Core.Tests/Paths.cs)
- [Cpp2IL.Core.Tests/TestGameLoader.cs](Cpp2IL.Core.Tests/TestGameLoader.cs)
- [Cpp2IL.Core.Tests/TypeAnalysisContextExtensions.cs](Cpp2IL.Core.Tests/TypeAnalysisContextExtensions.cs)
- [Cpp2IL.Core.Tests/TypeAnalysisContextTests.cs](Cpp2IL.Core.Tests/TypeAnalysisContextTests.cs)
- [Cpp2IL.Core/Exceptions/UnsupportedInstructionSetException.cs](Cpp2IL.Core/Exceptions/UnsupportedInstructionSetException.cs)
- [Cpp2IL.Core/Extensions/AccessibilityExtensions.cs](Cpp2IL.Core/Extensions/AccessibilityExtensions.cs)
- [Cpp2IL.Core/Extensions/EnumerableExtensions.cs](Cpp2IL.Core/Extensions/EnumerableExtensions.cs)
- [Cpp2IL.Core/Extensions/StringExtensions.cs](Cpp2IL.Core/Extensions/StringExtensions.cs)
- [LibCpp2ILTests/LibCpp2ILTests.csproj](LibCpp2ILTests/LibCpp2ILTests.csproj)
- [TestFiles/Simple_6000_5_0_a6/GameAssembly.dll](TestFiles/Simple_6000_5_0_a6/GameAssembly.dll)
- [TestFiles/Simple_6000_5_0_a6/Simple_6000_5_0_a6_Data/il2cpp_data/Metadata/global-metadata.dat](TestFiles/Simple_6000_5_0_a6/Simple_6000_5_0_a6_Data/il2cpp_data/Metadata/global-metadata.dat)

</details>



The Cpp2IL testing infrastructure is designed to validate the accuracy of IL2CPP metadata parsing, binary analysis, and assembly generation across multiple Unity versions and IL2CPP metadata formats. The test suite combines unit tests for specific logic (e.g., accessibility rules, ISIL formatting) and integration tests that perform full-scale loading of real game files to verify the analysis context and output consistency.

## Test Suites and Frameworks

The repository utilizes two primary testing projects, each targeting different layers of the application:

| Project | Framework | Primary Purpose |
|:---|:---|:---|
| `LibCpp2ILTests` | xUnit | Validates low-level metadata parsing, binary reader operations, and version-specific structure handling in the `LibCpp2IL` library [LibCpp2ILTests/LibCpp2ILTests.csproj:1-32](). |
| `Cpp2IL.Core.Tests` | NUnit | Validates high-level analysis contexts, instruction set translation (ISIL), SSA simplification, and assembly generation [Cpp2IL.Core.Tests/Cpp2IL.Core.Tests.csproj:1-32](). |

Coverage reporting is integrated into the build system using **coverlet** [LibCpp2ILTests/LibCpp2ILTests.csproj:14-17](). To prevent specific non-functional or boilerplate code from skewing metrics, the `NoCoverageAttribute` is applied to relevant members.

**Sources:** [LibCpp2ILTests/LibCpp2ILTests.csproj:1-32](), [Cpp2IL.Core.Tests/Cpp2IL.Core.Tests.csproj:1-32]()

---

## Test Game Infrastructure

To ensure stability across Unity's evolution, the test suite includes a set of "Simple" game builds. These are minimal Unity projects compiled with IL2CPP for various versions.

### Test Data Management (`Paths.cs`)
The `Paths` class centralizes the locations of these test files within the `TestFiles/` directory [Cpp2IL.Core.Tests/Paths.cs:4-8]().

| Game Identifier | Unity Version | Notable Features |
|:---|:---|:---|
| `Simple_2019_4_34` | 2019.4.34f1 | Standard V24 metadata; baseline for inheritance and accessibility tests [Cpp2IL.Core.Tests/Paths.cs:9-16](). |
| `Simple_2022_3_35` | 2022.3.35f1 | V29 metadata; includes complex custom attribute blobs [Cpp2IL.Core.Tests/Paths.cs:18-25](). |
| `Simple_6000_5_0_a6` | 6000.5.0a6 | Unity 6 Alpha; tests dynamic-width metadata indices (v31+) [Cpp2IL.Core.Tests/Paths.cs:27-34](). |

### Automated Loading (`TestGameLoader.cs`)
The `TestGameLoader` helper provides a standardized way to initialize the `Cpp2IlApi` and load these games into an `ApplicationAnalysisContext`. It handles the `Cpp2IlApi.Init()` call and version-specific initialization [Cpp2IL.Core.Tests/TestGameLoader.cs:6-38]().

```mermaid
graph TD
    subgraph "Test Execution"
    T["Test Method"] --> GL["TestGameLoader.LoadSimpleXXXXGame()"]
    end

    subgraph "Cpp2IL.Core API"
    GL --> INIT["Cpp2IlApi.Init()"]
    GL --> LIB["Cpp2IlApi.InitializeLibCpp2Il()"]
    LIB --> AC["ApplicationAnalysisContext Created"]
    end

    subgraph "Filesystem"
    LIB -- Reads --> GA["GameAssembly.dll"]
    LIB -- Reads --> MD["global-metadata.dat"]
    end

    AC --> T
```
**Sources:** [Cpp2IL.Core.Tests/Paths.cs:9-34](), [Cpp2IL.Core.Tests/TestGameLoader.cs:10-37]()

---

## Analysis Context and Logic Validation

### Method Overrides and Interfaces
The `MethodOverridesTests` verify that the `AnalysisContext` correctly identifies base methods and interface implementations.

*   **Simple Overrides:** Verifies that `System.Enum.ToString` identifies its base method [Cpp2IL.Core.Tests/MethodOverridesTests.cs:22-23]().
*   **Interface Mapping:** Checks that `List<T>.get_Count` correctly identifies multiple overrides (e.g., `ICollection`, `ICollection<T>`, `IReadOnlyCollection<T>`) [Cpp2IL.Core.Tests/MethodOverridesTests.cs:26-27]().
*   **Deep Inheritance:** Validates that `OrdinalComparer.GetHashCode` correctly resolves its base method to `System.Object` even if the intermediate `StringComparer` does not override it [Cpp2IL.Core.Tests/MethodOverridesTests.cs:35-37]().
*   **Interface Constraints:** Ensures interface methods themselves do not have base methods or overrides [Cpp2IL.Core.Tests/MethodOverridesTests.cs:39-41](), [Cpp2IL.Core.Tests/MethodOverridesTests.cs:51-106]().

### Type Analysis Contexts
Tests in `TypeAnalysisContextTests.cs` validate core inheritance logic:
*   **Interfaces:** Verifies that interfaces have no base type or default base type [Cpp2IL.Core.Tests/TypeAnalysisContextTests.cs:6-27]().
*   **Static Classes:** Ensures static classes are assigned `System.Object` as their base type [Cpp2IL.Core.Tests/TypeAnalysisContextTests.cs:30-51]().

### Accessibility Extensions
Tests in `AccessibilityExtensionsTests.cs` validate the logic in `Cpp2IL.Core.Extensions` that determines if one type can "see" another based on C# visibility rules.
*   **Nested Access:** Verifies that a private nested type (`WindowsConsole`) is accessible to its parent (`Console`) [Cpp2IL.Core.Tests/AccessibilityExtensionsTests.cs:17-23]().
*   **Cross-Assembly:** Verifies that internal types are not accessible across assembly boundaries [Cpp2IL.Core.Tests/AccessibilityExtensionsTests.cs:29-31]().

**Sources:** [Cpp2IL.Core.Tests/MethodOverridesTests.cs:5-107](), [Cpp2IL.Core.Tests/TypeAnalysisContextTests.cs:3-52](), [Cpp2IL.Core.Tests/AccessibilityExtensionsTests.cs:7-48]()

---

## ISIL and Analysis Pipeline Tests

### ISIL Formatting and SSA
The `IsilFormattingTests` ensure that the intermediate representation (ISIL) correctly stringifies for debugging and output formats, specifically handling hex targets for jumps and calls [Cpp2IL.Core.Tests/Isil/IsilFormattingTests.cs:5-51]().

`SsaSimplifierTests` validate the optimization pass that cleans up ISIL:
*   **Constant Forwarding:** Verifies that constants are forwarded through copy chains, rendering intermediate moves dead [Cpp2IL.Core.Tests/Analysis/SsaSimplifierTests.cs:21-40]().
*   **Load Preservation:** Ensures memory loads are not incorrectly forwarded into subsequent calls to maintain SSA integrity [Cpp2IL.Core.Tests/Analysis/SsaSimplifierTests.cs:43-61]().

### IL Generation
`IlGeneratorTests` verify the translation from ISIL back to CIL (Common Intermediate Language). A key test ensures that static calls do not incorrectly load `MethodInfo` operands as call arguments, and that only actual parameters are emitted as `Ldloc` instructions [Cpp2IL.Core.Tests/IlGeneratorTests.cs:25-87]().

```mermaid
graph LR
    subgraph "ISIL Layer"
        INST["ISIL.Instruction"]
        SSA["SsaSimplifier.Run"]
    end

    subgraph "CIL Generation"
        GEN["IlGenerator.GenerateIl"]
        ASM["AsmResolver.PE.DotNet.Cil"]
    end

    subgraph "Validation"
        ISIL_T["IsilFormattingTests"]
        SSA_T["SsaSimplifierTests"]
        IL_T["IlGeneratorTests"]
    end

    INST -- "Verified by ISIL_T" --> SSA
    SSA -- "Verified by SSA_T" --> GEN
    GEN -- "Verified by IL_T" --> ASM
```

**Sources:** [Cpp2IL.Core.Tests/Isil/IsilFormattingTests.cs:5-51](), [Cpp2IL.Core.Tests/Analysis/SsaSimplifierTests.cs:9-106](), [Cpp2IL.Core.Tests/IlGeneratorTests.cs:15-88]()

---

## Output Format Integration Tests

### DLL Generation (`DllOutputTests.cs`)
These tests verify the `AsmResolverDllOutputFormat` by attempting to build and write real PE files (DLLs) to memory streams.

*   **Build Integrity:** Iterates through all assemblies in a loaded game and attempts a full write using `ManagedPEImageBuilder`. This catches errors where invalid IL or metadata references would prevent assembly emission [Cpp2IL.Core.Tests/DllOutputTests.cs:15-33]().
*   **mscorlib Integrity:** Validates that `mscorlib` is correctly identified as its own Core Library and contains no external assembly or type references [Cpp2IL.Core.Tests/DllOutputTests.cs:35-70]().

### Metadata Versioning
*   **Unity Version Detection:** `Cpp2IlApiTests` verifies that the Unity version is correctly extracted from `globalgamemanagers` files [Cpp2IL.Core.Tests/Cpp2IlApiTests.cs:5-11]().
*   **Dynamic-Width Indices:** Integration tests using `Simple_6000_5_0_a6` validate the `LibCpp2IL` metadata parser's ability to handle variable-width indices introduced in Unity 6 [Cpp2IL.Core.Tests/Paths.cs:27-34]().

**Sources:** [Cpp2IL.Core.Tests/DllOutputTests.cs:13-70](), [Cpp2IL.Core.Tests/Cpp2IlApiTests.cs:3-12](), [Cpp2IL.Core.Tests/TestGameLoader.cs:32-37]()

---

# Page: Graphing and CFG Tests

# Graphing and CFG Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core.Tests/Analysis/DeadCodeEliminationTests.cs](Cpp2IL.Core.Tests/Analysis/DeadCodeEliminationTests.cs)
- [Cpp2IL.Core.Tests/Analysis/FlagConditionRecoveryTests.cs](Cpp2IL.Core.Tests/Analysis/FlagConditionRecoveryTests.cs)
- [Cpp2IL.Core.Tests/Analysis/SimplifierTests.cs](Cpp2IL.Core.Tests/Analysis/SimplifierTests.cs)
- [Cpp2IL.Core.Tests/Analysis/SsaAndDominators.cs](Cpp2IL.Core.Tests/Analysis/SsaAndDominators.cs)
- [Cpp2IL.Core.Tests/Graphing/BasicGraph.cs](Cpp2IL.Core.Tests/Graphing/BasicGraph.cs)
- [Cpp2IL.Core.Tests/Graphing/ExceptionThrowingGraph.cs](Cpp2IL.Core.Tests/Graphing/ExceptionThrowingGraph.cs)
- [Cpp2IL.Core.Tests/Isil/X86IsilTests.cs](Cpp2IL.Core.Tests/Isil/X86IsilTests.cs)
- [Cpp2IL.Core/Analysis/DeadCodeEliminator.cs](Cpp2IL.Core/Analysis/DeadCodeEliminator.cs)
- [Cpp2IL.Core/Analysis/DelegateInvokeRecovery.cs](Cpp2IL.Core/Analysis/DelegateInvokeRecovery.cs)
- [Cpp2IL.Core/Analysis/FloatLiteralRecovery.cs](Cpp2IL.Core/Analysis/FloatLiteralRecovery.cs)
- [Cpp2IL.Core/Analysis/InterfaceDispatchRecovery.cs](Cpp2IL.Core/Analysis/InterfaceDispatchRecovery.cs)
- [Cpp2IL.Core/Analysis/Simplifier.cs](Cpp2IL.Core/Analysis/Simplifier.cs)
- [Cpp2IL.Core/Analysis/SsaForm.cs](Cpp2IL.Core/Analysis/SsaForm.cs)
- [Cpp2IL.Core/Analysis/SsaSimplifier.cs](Cpp2IL.Core/Analysis/SsaSimplifier.cs)
- [Cpp2IL.Core/Analysis/StackAnalyzer.cs](Cpp2IL.Core/Analysis/StackAnalyzer.cs)
- [Cpp2IL.Core/Analysis/WriteBarrierRecovery.cs](Cpp2IL.Core/Analysis/WriteBarrierRecovery.cs)
- [Cpp2IL.Core/Graphs/DominatorInfo.cs](Cpp2IL.Core/Graphs/DominatorInfo.cs)
- [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs](Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs)
- [Cpp2IL.Core/Utils/X64CallingConventionResolver.cs](Cpp2IL.Core/Utils/X64CallingConventionResolver.cs)

</details>



This page documents the infrastructure used to test the Control Flow Graph (CFG) generation, SSA (Static Single Assignment) transformations, and optimization passes within Cpp2IL. The testing suite ensures that Instruction Set Independent Language (ISIL) instructions are correctly grouped into basic blocks and that analysis passes like Dead Code Elimination and Simplification maintain semantic correctness.

## CFG Test Infrastructure

The CFG test infrastructure is located in `Cpp2IL.Core.Tests/Graphing` and focuses on verifying the `ISILControlFlowGraph` class. These tests programmatically create sequences of ISIL instructions to build a graph and verify its structural integrity.

### Key Components

| Class | Role |
| :--- | :--- |
| `ISILControlFlowGraph` | The core graph structure consisting of `Block` nodes and directed edges. [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:8-13]() |
| `Block` | Represents a basic block in the CFG, containing a list of ISIL instructions and references to predecessors/successors. [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:13-15]() |
| `DominatorInfo` | Computes dominance trees, frontiers, and (post-)dominators for a given graph. [Cpp2IL.Core/Graphs/DominatorInfo.cs:6-27]() |
| `SsaForm` | Converts the CFG into minimal SSA form using the Cytron et al. algorithm. [Cpp2IL.Core/Analysis/SsaForm.cs:19-41]() |

### Implementation Flow: Building and Testing a Graph

The following diagram illustrates how the test helpers interact with the core graphing logic to validate CFG construction and SSA conversion.

**CFG Construction and SSA Flow**
```mermaid
graph TD
    subgraph "Test Space (Cpp2IL.Core.Tests)"
        Test["BasicGraph.Setup()"]
        SSATest["SsaAndDominators.DiamondDominatorsAreCorrect()"]
    end

    subgraph "Code Entity Space (Cpp2IL.Core)"
        CFG["ISILControlFlowGraph"]
        Dom["DominatorInfo"]
        SSA["SsaForm.Build()"]
        StackA["StackAnalyzer.Analyze()"]
    end

    Test -->|1. Initialize with Instructions| CFG
    CFG -->|2. Build Blocks| CFG
    SSATest -->|3. Compute Dominance| Dom
    Dom -->|4. Provide Tree/Frontier| SSA
    SSA -->|5. Insert Phi/Rename| CFG
    StackA -->|6. Resolve Stack Offsets| CFG
```
**Sources:** [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:48-69](), [Cpp2IL.Core/Analysis/SsaForm.cs:31-41](), [Cpp2IL.Core/Analysis/StackAnalyzer.cs:28-53](), [Cpp2IL.Core.Tests/Analysis/SsaAndDominators.cs:71-95]()

### Standard Test Helpers

*   **BasicGraph**: Validates standard flow control including conditional jumps and method calls. It verifies that the resulting graph contains the expected number of blocks and that entry/exit block invariants are maintained. [Cpp2IL.Core.Tests/Graphing/BasicGraph.cs:7-50]()
*   **ExceptionThrowingGraph**: Simulates complex scenarios involving stack shifts, interrupts (exceptions), and multiple exit paths. It verifies a more complex structure to ensure the graph builder handles various branch targets correctly. [Cpp2IL.Core.Tests/Graphing/ExceptionThrowingGraph.cs:7-87]()

## Analysis and Optimization Tests

Beyond structural graphing, Cpp2IL includes tests for high-level analysis passes that operate on the ISIL graph.

### Dead Code Elimination (DCE)
The `DeadCodeEliminator` removes pure instructions whose results are never used. This is critical for cleaning up the eager flag computations emitted by architecture lifters (like x86).

*   **Fixpoint Iteration**: DCE iterates until no more instructions are removed, ensuring that removing a dead definition allows its operands to be checked for death in turn. [Cpp2IL.Core/Analysis/DeadCodeEliminator.cs:25-30]()
*   **Removability**: Only specific opcodes (e.g., `Move`, `Phi`, `Add`, `CheckEqual`) are candidates for removal. [Cpp2IL.Core/Analysis/DeadCodeEliminator.cs:127-137]()
*   **SSA Requirement**: DCE must run while the graph is in SSA form so that a global use count of zero is sufficient to prove a definition is dead. [Cpp2IL.Core/Analysis/DeadCodeEliminator.cs:14-18]()

**Sources:** [Cpp2IL.Core/Analysis/DeadCodeEliminator.cs:19-55](), [Cpp2IL.Core.Tests/Analysis/DeadCodeEliminationTests.cs:9-74]()

### Simplification and Propagation
The `Simplifier` handles constant and copy propagation post-SSA. 

| Test Case | Verification Logic |
| :--- | :--- |
| **Join Point Protection** | Ensures that the `Simplifier` does not inline values across control-flow joins if a local has multiple definitions (not in SSA). [Cpp2IL.Core.Tests/Analysis/SimplifierTests.cs:23-65]() |
| **Memory Addend Safety** | Ensures that propagation does not corrupt unrelated constant memory addends during absolute address inlining. [Cpp2IL.Core.Tests/Analysis/SimplifierTests.cs:68-100]() |
| **Memory Base Propagation** | Verifies that copy propagation correctly rewrites memory base registers (e.g., `x := y; z := [x]` becomes `z := [y]`). [Cpp2IL.Core.Tests/Analysis/SimplifierTests.cs:103-130]() |

**Sources:** [Cpp2IL.Core/Analysis/Simplifier.cs:20-47](), [Cpp2IL.Core.Tests/Analysis/SimplifierTests.cs:11-131]()

## Architecture-Specific Instruction Tests

The `Cpp2IL.Core.Tests/Isil` suite contains tests for architecture-specific lifters, such as `X86IsilTests`. These verify that raw bytes are correctly translated into the expected ISIL sequence.

*   **LEA Instruction Tests**: Validates that x86 `lea` instructions are correctly decomposed into `Add`, `Multiply`, or `Move` ISIL instructions based on addressing modes (base, index, scale, displacement). [Cpp2IL.Core.Tests/Isil/X86IsilTests.cs:87-125]()
*   **Simple If Conversion**: Tests the conversion of a full method (e.g., `System.AppDomain.DoDomainUnload`) to ensure branch logic and flag definitions (`ZF`, `CF`, etc.) are preserved. [Cpp2IL.Core.Tests/Isil/X86IsilTests.cs:19-84]()

**Sources:** [Cpp2IL.Core.Tests/Isil/X86IsilTests.cs:19-125]()

## Graph Maintenance Functions

The `ISILControlFlowGraph` class provides several utility methods to clean up the graph after optimization passes:

*   **RemoveUnreachableBlocks**: Performs a BFS from the entry block and detaches any blocks not visited. [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:87-134]()
*   **RemoveNops**: Removes `OpCode.Nop` instructions while preserving those that are targets of jumps to avoid breaking branch logic. [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:136-191]()
*   **RemoveEmptyBlocks**: Slices out blocks with no instructions by redirecting predecessors directly to successors. [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:193-232]()

**Sources:** [Cpp2IL.Core/Graphs/ISILControlFlowGraph.cs:87-232]()

## Adding New Architecture-Level Tests

When adding support for a new architecture (e.g., ARM64), tests should follow this pattern:

1.  **Instruction Simulation**: Manually construct a list of `Instruction` objects representing the architecture's specific patterns using the `Add` helper pattern. [Cpp2IL.Core.Tests/Analysis/SsaAndDominators.cs:29-43]()
2.  **Edge Resolution**: Ensure that jump targets are correctly resolved from numeric offsets to `Instruction` references before building the graph. [Cpp2IL.Core.Tests/Analysis/SsaAndDominators.cs:19-24]()
3.  **SSA Validation**: Verify that `SsaForm` correctly versions registers and inserts `OpCode.Phi` functions at the correct dominance frontiers (e.g., loop headers or diamond joins). [Cpp2IL.Core.Tests/Analysis/SsaAndDominators.cs:98-124]()

**Sources:** [Cpp2IL.Core.Tests/Analysis/SsaAndDominators.cs:17-60](), [Cpp2IL.Core/Analysis/SsaForm.cs:9-19]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core.Tests/PrimitiveTests.cs](Cpp2IL.Core.Tests/PrimitiveTests.cs)
- [Cpp2IL.Core/Analysis/LocalVariables.cs](Cpp2IL.Core/Analysis/LocalVariables.cs)
- [Cpp2IL.Core/Cpp2IlApi.cs](Cpp2IL.Core/Cpp2IlApi.cs)
- [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs](Cpp2IL.Core/Cpp2IlRuntimeArgs.cs)
- [Cpp2IL.Core/Extensions/MiscExtensions.cs](Cpp2IL.Core/Extensions/MiscExtensions.cs)
- [Cpp2IL.Core/ISIL/Instruction.cs](Cpp2IL.Core/ISIL/Instruction.cs)
- [Cpp2IL.Core/IlGenerator.cs](Cpp2IL.Core/IlGenerator.cs)
- [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs](Cpp2IL.Core/InstructionSets/X86InstructionSet.cs)
- [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/AssemblyAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/AssemblyAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/HasCustomAttributes.cs](Cpp2IL.Core/Model/Contexts/HasCustomAttributes.cs)
- [Cpp2IL.Core/Utils/AsmResolver/AsmResolverAssemblyPopulator.cs](Cpp2IL.Core/Utils/AsmResolver/AsmResolverAssemblyPopulator.cs)
- [Cpp2IL.Core/Utils/AsmResolver/AsmResolverUtils.cs](Cpp2IL.Core/Utils/AsmResolver/AsmResolverUtils.cs)
- [Cpp2IL.Core/Utils/AsmResolver/ContextToFieldDescriptor.cs](Cpp2IL.Core/Utils/AsmResolver/ContextToFieldDescriptor.cs)
- [Cpp2IL.Core/Utils/AsmResolver/ContextToMethodDescriptor.cs](Cpp2IL.Core/Utils/AsmResolver/ContextToMethodDescriptor.cs)
- [Cpp2IL.Core/Utils/AsmResolver/ContextToTypeSignature.cs](Cpp2IL.Core/Utils/AsmResolver/ContextToTypeSignature.cs)
- [Cpp2IL.Core/Utils/MiscUtils.cs](Cpp2IL.Core/Utils/MiscUtils.cs)
- [Cpp2IL/CommandLineArgs.cs](Cpp2IL/CommandLineArgs.cs)
- [Cpp2IL/Program.cs](Cpp2IL/Program.cs)
- [LibCpp2IL/BinarySearcher.cs](LibCpp2IL/BinarySearcher.cs)
- [LibCpp2IL/BinaryStructures/Il2CppMetadataRegistration.cs](LibCpp2IL/BinaryStructures/Il2CppMetadataRegistration.cs)
- [LibCpp2IL/BinaryStructures/Il2CppTypeEnum.cs](LibCpp2IL/BinaryStructures/Il2CppTypeEnum.cs)
- [LibCpp2IL/ClassReadingBinaryReader.cs](LibCpp2IL/ClassReadingBinaryReader.cs)
- [LibCpp2IL/Cpp2IlMethodRef.cs](LibCpp2IL/Cpp2IlMethodRef.cs)
- [LibCpp2IL/Elf/ElfFile.cs](LibCpp2IL/Elf/ElfFile.cs)
- [LibCpp2IL/Il2CppBinary.cs](LibCpp2IL/Il2CppBinary.cs)
- [LibCpp2IL/LibCpp2IlMain.cs](LibCpp2IL/LibCpp2IlMain.cs)
- [LibCpp2IL/LibCpp2IlUtils.cs](LibCpp2IL/LibCpp2IlUtils.cs)
- [LibCpp2IL/Metadata/Il2CppMetadata.cs](LibCpp2IL/Metadata/Il2CppMetadata.cs)
- [LibCpp2IL/Metadata/Il2CppMethodDefinition.cs](LibCpp2IL/Metadata/Il2CppMethodDefinition.cs)
- [LibCpp2IL/Metadata/Il2CppTypeDefinition.cs](LibCpp2IL/Metadata/Il2CppTypeDefinition.cs)
- [LibCpp2IL/MetadataUsage.cs](LibCpp2IL/MetadataUsage.cs)
- [LibCpp2IL/MetadataUsageType.cs](LibCpp2IL/MetadataUsageType.cs)
- [LibCpp2IL/NintendoSwitch/NsoFile.cs](LibCpp2IL/NintendoSwitch/NsoFile.cs)
- [LibCpp2IL/PE/PE.cs](LibCpp2IL/PE/PE.cs)
- [LibCpp2IL/Reflection/Il2CppParameterReflectionData.cs](LibCpp2IL/Reflection/Il2CppParameterReflectionData.cs)
- [LibCpp2IL/Reflection/LibCpp2IlReflectionCache.cs](LibCpp2IL/Reflection/LibCpp2IlReflectionCache.cs)
- [LibCpp2IL/Wasm/WasmFile.cs](LibCpp2IL/Wasm/WasmFile.cs)
- [LibCpp2IL/Wasm/WasmMemoryBlock.cs](LibCpp2IL/Wasm/WasmMemoryBlock.cs)
- [README.md](README.md)
- [StableNameDotNet/Providers/ByRefTypeInfoProviderWrapper.cs](StableNameDotNet/Providers/ByRefTypeInfoProviderWrapper.cs)
- [StableNameDotNet/Providers/GenericInstanceTypeInfoProviderWrapper.cs](StableNameDotNet/Providers/GenericInstanceTypeInfoProviderWrapper.cs)
- [StableNameDotNet/Providers/GenericParameterTypeInfoProviderWrapper.cs](StableNameDotNet/Providers/GenericParameterTypeInfoProviderWrapper.cs)
- [StableNameDotNet/Providers/IFieldInfoProvider.cs](StableNameDotNet/Providers/IFieldInfoProvider.cs)
- [StableNameDotNet/Providers/ITypeInfoProvider.cs](StableNameDotNet/Providers/ITypeInfoProvider.cs)
- [StableNameDotNet/Providers/PointerTypeInfoProviderWrapper.cs](StableNameDotNet/Providers/PointerTypeInfoProviderWrapper.cs)
- [StableNameDotNet/StableNameGenerator.cs](StableNameDotNet/StableNameGenerator.cs)
- [StableNameDotNet/UniqueIdentifierGenerator.cs](StableNameDotNet/UniqueIdentifierGenerator.cs)

</details>



This glossary defines technical terms, jargon, and abbreviations specific to the Cpp2IL codebase. It serves as a reference for onboarding engineers to understand the mapping between IL2CPP concepts and the internal Cpp2IL implementation.

## Core Concepts & Analysis Contexts

The analysis context system is the primary abstraction layer used to represent the structure of an IL2CPP application.

### Analysis Context Hierarchy
The codebase uses a hierarchical context system to wrap raw metadata and provide a unified API for analysis.

| Term | Description | Code Pointer |
| :--- | :--- | :--- |
| **ApplicationAnalysisContext** | The root context representing the entire loaded game. It holds references to the binary, metadata, and all assemblies. | [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:23-24]() |
| **AssemblyAnalysisContext** | Represents a single managed assembly (DLL) within the application. | [Cpp2IL.Core/Model/Contexts/AssemblyAnalysisContext.cs:17-18]() |
| **TypeAnalysisContext** | Represents a class, struct, enum, or interface. It tracks methods, fields, and nested types. | [LibCpp2IL/Metadata/Il2CppTypeDefinition.cs:13-14]() |
| **MethodAnalysisContext** | Represents a function body and its metadata. This is where disassembly and ISIL conversion occur. | [LibCpp2IL/Metadata/Il2CppMethodDefinition.cs:11-12]() |
| **SystemTypesContext** | A specialized context containing references to commonly-used System types (e.g., `System.Void`, `System.String`). | [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:56-58]() |

**Sources:** [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:23-63](), [LibCpp2IL/Metadata/Il2CppTypeDefinition.cs:13-14]()

### ISIL (Instruction-Set Independent Language)
An intermediate representation (IR) used to abstract away architecture-specific machine code (x86, ARM, WASM) into a common format for analysis.

*   **OpCode**: The mnemonic representing the operation (e.g., `Move`, `Add`, `Call`). [Cpp2IL.Core/ISIL/Instruction.cs:14-25]()
*   **Instruction**: The core object representing a single ISIL operation, containing an index, opcode, and operands. [Cpp2IL.Core/ISIL/Instruction.cs:10-12]()
*   **ControlFlowGraph**: A graph structure built from ISIL instructions, composed of `Block` entities to facilitate intelligent analysis and IL generation. [Cpp2IL.Core/IlGenerator.cs:133-148]()

**Sources:** [Cpp2IL.Core/ISIL/Instruction.cs:10-57](), [Cpp2IL.Core/IlGenerator.cs:133-150]()

## IL2CPP Specific Terms

### CodeRegistration & MetadataRegistration
These are the two primary structures IL2CPP uses to initialize its runtime.
*   **Il2CppCodeRegistration**: Contains pointers to method bodies, generic method pointers, and custom attribute generators (pre-v27). [LibCpp2IL/Il2CppBinary.cs:30-34]()
*   **Il2CppMetadataRegistration**: Contains pointers to type definitions, field offsets, and generic instances. [LibCpp2IL/Il2CppBinary.cs:29-44]()

### Binary Searcher
A utility used to locate the `CodeRegistration` and `MetadataRegistration` structures within a binary when symbols are stripped. It uses heuristics like searching for the `mscorlib.dll` string or known method counts.

**Sources:** [LibCpp2IL/BinarySearcher.cs:89-111](), [LibCpp2IL/BinarySearcher.cs:114-138]()

### RGCTX (Runtime Generic Context)
Data structures used by IL2CPP to handle generic types and methods at runtime. These were moved from metadata to the binary in v24.2.

**Sources:** [LibCpp2IL/Metadata/Il2CppMetadata.cs:37-46](), [LibCpp2IL/Il2CppBinary.cs:45-46]()

## Code Entity Mapping

The following diagrams bridge the gap between high-level reverse engineering concepts and the specific classes implemented in the Cpp2IL and LibCpp2IL projects.

### Data Flow: From Binary to Managed Contexts
Title: Binary and Metadata Loading Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Game Binary (PE/ELF/Wasm)"]
        B["global-metadata.dat"]
        C["Managed Assemblies"]
    end

    subgraph "Code Entity Space"
        direction LR
        Binary["Il2CppBinary"]
        Metadata["Il2CppMetadata"]
        AppContext["ApplicationAnalysisContext"]
        AsmCtx["AssemblyAnalysisContext"]
        
        Binary -->|Parsed by| BinaryParser["PE/ElfFile/WasmFile"]
        Metadata -->|Parsed by| MetadataParser["Il2CppMetadata.ReadFrom"]
        
        BinaryParser -->|Initializes| Binary
        MetadataParser -->|Initializes| Metadata
        
        Binary --- AppContext
        Metadata --- AppContext
        
        AppContext -->|Iterates| AsmCtx
    end

    A --- Binary
    B --- Metadata
    C --- AsmCtx
```
**Sources:** [LibCpp2IL/Il2CppBinary.cs:13-15](), [LibCpp2IL/Metadata/Il2CppMetadata.cs:95-108](), [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:23-34]()

### Analysis & Output Pipeline
Title: Instruction Translation and Output Generation
```mermaid
graph TD
    subgraph "Code Entity Space"
        MAC["MethodAnalysisContext"]
        ISet["Cpp2IlInstructionSet"]
        ISIL["Instruction"]
        ILGen["IlGenerator"]
        
        MAC -->|Uses| ISet
        ISet -->|Translates to| ISIL
        ISIL -->|Input for| ILGen
        ILGen -->|Produces| CIL["CilMethodBody"]
        
        ISet -->|Impl| X86Set["X86InstructionSet"]
        ILGen -->|Calls| AsmRes["AsmResolverAssemblyPopulator"]
    end

    subgraph "Functional Roles"
        R1["Machine Code Disassembly"]
        R2["Generic IR Analysis"]
        R3["CIL Reconstruction"]
    end

    ISet --- R1
    ISIL --- R2
    ILGen --- R3
```
**Sources:** [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:54-73](), [Cpp2IL.Core/IlGenerator.cs:61-68](), [Cpp2IL.Core/Utils/AsmResolver/AsmResolverAssemblyPopulator.cs:14-21]()

## Technical Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **RVA** | Relative Virtual Address | Address of code/data relative to the base of the binary. [LibCpp2IL/Il2CppBinary.cs:73-74]() |
| **VA** | Virtual Address | The absolute address in memory. [LibCpp2IL/BinarySearcher.cs:78-82]() |
| **ISIL** | Instruction-Set Independent Language | Cpp2IL's internal IR for cross-architecture analysis. [Cpp2IL.Core/ISIL/Instruction.cs:10-12]() |
| **CA** | Custom Attribute | Metadata attributes applied to types/members. [LibCpp2IL/Metadata/Il2CppMetadata.cs:33-34]() |
| **Dummy DLL** | Managed Assembly Stubs | DLLs containing metadata but no real IL code (often `throw null`). [README.md:8-12]() |
| **VWI** | Variable Width Index | Metadata indices that change size (8, 16, or 32-bit) depending on the total count of that element type (v108+ / v24.2+). [LibCpp2IL/Metadata/Il2CppMetadata.cs:85-93]() |

**Sources:** [LibCpp2IL/Il2CppBinary.cs:73-74](), [LibCpp2IL/Metadata/Il2CppMetadata.cs:85-93](), [LibCpp2IL/BinarySearcher.cs:78-82]()