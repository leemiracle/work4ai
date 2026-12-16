<!-- source: DeepWiki mcp.deepwiki.com · repo SamboyCoding/Cpp2IL · page 1 Overview · fetched 2026-11-16 -->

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

