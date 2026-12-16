<!-- source: DeepWiki mcp.deepwiki.com · repo uxmal/reko · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [INSTALL](INSTALL)
- [README.md](README.md)
- [doc/build.md](doc/build.md)
- [doc/style.md](doc/style.md)
- [src/Core/Core.csproj](src/Core/Core.csproj)
- [src/Core/Expressions/Conversion.cs](src/Core/Expressions/Conversion.cs)
- [src/Core/Loading/ILoader.cs](src/Core/Loading/ILoader.cs)
- [src/Core/Program.cs](src/Core/Program.cs)
- [src/Core/Project.cs](src/Core/Project.cs)
- [src/Core/Serialization/ProjectLoader.cs](src/Core/Serialization/ProjectLoader.cs)
- [src/Core/Serialization/ProjectSaver.cs](src/Core/Serialization/ProjectSaver.cs)
- [src/Core/Serialization/Project_v3.cs](src/Core/Serialization/Project_v3.cs)
- [src/Core/Serialization/Project_v4.cs](src/Core/Serialization/Project_v4.cs)
- [src/Core/Serialization/Project_v5.cs](src/Core/Serialization/Project_v5.cs)
- [src/Core/Types/Field.cs](src/Core/Types/Field.cs)
- [src/Core/UserData.cs](src/Core/UserData.cs)
- [src/Decompiler/Decompiler.cs](src/Decompiler/Decompiler.cs)
- [src/Decompiler/Decompiler.csproj](src/Decompiler/Decompiler.csproj)
- [src/Decompiler/Loading/Loader.cs](src/Decompiler/Loading/Loader.cs)
- [src/Drivers/CmdLine/App.config](src/Drivers/CmdLine/App.config)
- [src/Drivers/CmdLine/CmdLine.csproj](src/Drivers/CmdLine/CmdLine.csproj)
- [src/Drivers/CmdLine/CmdLineDriver.cs](src/Drivers/CmdLine/CmdLineDriver.cs)
- [src/Drivers/Common.items](src/Drivers/Common.items)
- [src/Drivers/WebSite/website.csproj](src/Drivers/WebSite/website.csproj)
- [src/Drivers/WindowsDecompiler/App.config](src/Drivers/WindowsDecompiler/App.config)
- [src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj](src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj)
- [src/Drivers/reko.config](src/Drivers/reko.config)
- [src/Environments/SysV/SysV.csproj](src/Environments/SysV/SysV.csproj)
- [src/Environments/Windows/Windows.csproj](src/Environments/Windows/Windows.csproj)
- [src/Gui/Forms/InitialPageInteractor.cs](src/Gui/Forms/InitialPageInteractor.cs)
- [src/Gui/Forms/MainFormInteractor.cs](src/Gui/Forms/MainFormInteractor.cs)
- [src/Gui/Gui.csproj](src/Gui/Gui.csproj)
- [src/Gui/decompiler-menus.xml](src/Gui/decompiler-menus.xml)
- [src/Installers/NuGetPackage/NuGetPackage.nuspec](src/Installers/NuGetPackage/NuGetPackage.nuspec)
- [src/Installers/NuGetPackage/reko-files.xml](src/Installers/NuGetPackage/reko-files.xml)
- [src/Reko-decompiler.slnx](src/Reko-decompiler.slnx)
- [src/UnitTests/Core/ProgramTests.cs](src/UnitTests/Core/ProgramTests.cs)
- [src/UnitTests/Core/Serialization/ProjectLoaderTests.cs](src/UnitTests/Core/Serialization/ProjectLoaderTests.cs)
- [src/UnitTests/Core/Serialization/ProjectSerializerTests.cs](src/UnitTests/Core/Serialization/ProjectSerializerTests.cs)
- [src/UnitTests/Core/Serialization/SerializedProjectTests.cs](src/UnitTests/Core/Serialization/SerializedProjectTests.cs)
- [src/UnitTests/Decompiler/Typing/TraitMapping.cs](src/UnitTests/Decompiler/Typing/TraitMapping.cs)
- [src/UnitTests/Mocks/MockFactory.cs](src/UnitTests/Mocks/MockFactory.cs)
- [src/UnitTests/UnitTests.csproj](src/UnitTests/UnitTests.csproj)
- [src/tests/Core/SudSaveProject.exp](src/tests/Core/SudSaveProject.exp)
- [src/tests/Core/SudWrite.exp](src/tests/Core/SudWrite.exp)
- [src/tests/Typing/ExaUsrGlobals_Addr32.exp](src/tests/Typing/ExaUsrGlobals_Addr32.exp)

</details>



Reko is an open-source binary decompiler that transforms machine code executables back into readable high-level code. It supports a wide range of processor architectures, executable file formats, and operating environments, employing sophisticated static analysis techniques to recover programming constructs and data types from compiled binaries.

This document provides a high-level overview of the Reko decompiler system architecture, core components, and decompilation pipeline.

## Purpose and Scope

Reko aims to assist reverse engineers, security researchers, and software archaeologists by automating the tedious aspects of recovering source code from binaries. It generates readable output that approximates the original source code while preserving program semantics. Unlike disassemblers that produce assembly language, Reko attempts to reconstruct higher-level constructs such as loops, conditionals, functions, and data types.

For details on getting started with installation and basic usage, see [Getting Started](#1.1). For an explanation of how Reko handles discovery and extension, see [Configuration and Plugin System](#1.2).

## System Architecture

The Reko decompiler is designed with a modular architecture that separates concerns and allows for extension. The system consists of several key subsystems:

### Component Relationships
The following diagram maps the high-level system concepts to their respective code entities.

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["CmdLineDriver<br/>(reko.exe)"]
        GUI["MainFormInteractor<br/>(WindowsDecompiler.exe)"]
    end
    
    subgraph "Core Components"
        Decompiler["Decompiler<br/>(Decompiler.cs)"]
        Program["Program<br/>(Program.cs)"]
        Project["Project<br/>(Project.cs)"]
        Scanner["Scanner<br/>(Scanner.cs)"]
        DFA["DataFlowAnalysis<br/>(DataFlowAnalysis.cs)"]
        SSA["SsaTransform<br/>(SsaTransform.cs)"]
    end
    
    subgraph "Architecture Support"
        IPA["IProcessorArchitecture<br/>(Interface)"]
        X86["X86Architecture"]
        ARM["ArmArchitecture"]
        OtherArch["..."]
    end
    
    subgraph "Image Loaders"
        Loader["Loader<br/>(Loader.cs)"]
        ELFLoader["ElfImageLoader"]
        PELoader["ExeImageLoader"]
        COFFLoader["CoffLoader"]
    end
    
    CLI --> Decompiler
    GUI --> Decompiler
    
    Decompiler --> Project
    Project --> Program
    Decompiler --> Scanner
    Decompiler --> DFA
    
    Scanner --> IPA
    DFA --> SSA
    
    IPA --> X86
    IPA --> ARM
    IPA --> OtherArch
    
    Loader --> ELFLoader
    Loader --> PELoader
    Loader --> COFFLoader
```
Sources: [src/Decompiler/Decompiler.cs:47-52](), [src/Core/Program.cs:52-53](), [src/Core/Project.cs:33-35](), [src/Gui/Forms/MainFormInteractor.cs:49-52](), [src/Drivers/CmdLine/CmdLineDriver.cs:44-46]()

## Decompilation Pipeline

The decompilation process follows a pipeline pattern, implemented primarily in `Decompiler.Decompile` [src/Decompiler/Decompiler.cs:132-154](), where the binary is progressively transformed:

```mermaid
flowchart LR
    Binary["Binary File"] -- "Loader.Load" --> Program["Program Object"]
    Program -- "ScanPrograms" --> CFG["Control Flow Graph"]
    CFG -- "AnalyzeDataFlow" --> SSA["SSA Representation"]
    SSA -- "ReconstructTypes" --> TypedIR["Typed IR"]
    TypedIR -- "StructureProgram" --> HLL["High Level Language"]
    HLL -- "WriteDecompilerProducts" --> Output["Decompiled Output (.c)"]
```
Sources: [src/Decompiler/Decompiler.cs:132-142](), [src/Decompiler/Decompiler.cs:160-180]()

### 1. Binary Loading
The `Loader` class [src/Decompiler/Loading/Loader.cs:31-31]() uses the `reko.config` file [src/Drivers/reko.config:1-12]() to map file magic numbers to specific `IImageLoader` implementations. For example:
*   `4D5A` maps to `ExeImageLoader` (MZ/PE) [src/Drivers/reko.config:6-6]().
*   `7F454C46` maps to `ElfImageLoader` (ELF) [src/Drivers/reko.config:9-9]().

### 2. Scanning and Code Discovery
The `ScanPrograms` phase [src/Decompiler/Decompiler.cs:137-137]() uses the `Scanner` to recursively traverse instructions starting from entry points defined in the `Program` object [src/Core/Program.cs:130-131]().

### 3. Data Flow Analysis and SSA
The `AnalyzeDataFlow` method [src/Decompiler/Decompiler.cs:160-180]() transforms the flat instruction stream into **Static Single Assignment (SSA)** form using `SsaTransform`. This allows the decompiler to track value propagation and eliminate redundant register operations.

### 4. Type Reconstruction
The `ReconstructTypes` phase [src/Decompiler/Decompiler.cs:139-139]() attempts to assign high-level types (structs, pointers, primitives) to the SSA variables based on their usage patterns.

### 5. Program Structuring and Output
The final phases, `StructureProgram` and `WriteDecompilerProducts` [src/Decompiler/Decompiler.cs:140-141](), convert the internal IR into structured C code, recovering loops and conditionals.

## Extensible Architecture

### Multi-Architecture Support
The `IProcessorArchitecture` interface defines how Reko interacts with different CPUs. Reko supports a vast array of architectures via separate projects linked in the build system [src/Drivers/Common.items:20-78]().

| Architecture | Key Implementation |
| :--- | :--- |
| **x86** | `Reko.Arch.X86` [src/Drivers/Common.items:74-74]() |
| **ARM** | `Reko.Arch.Arm` [src/Drivers/Common.items:24-24]() |
| **MIPS** | `Reko.Arch.Mips` [src/Drivers/Common.items:49-49]() |
| **PowerPC** | `Reko.Arch.PowerPC` [src/Drivers/Common.items:60-60]() |

### Platform and Environment Support
Reko models the operating environment (e.g., `Windows`, `SysV`, `AmigaOS`) via the `IPlatform` interface [src/Core/Program.cs:168-171](). These platforms define calling conventions and provided system libraries [src/Drivers/Common.items:79-106]().

## User Interfaces

Reko provides several front-ends:
*   **Windows GUI**: Driven by `MainFormInteractor` [src/Gui/Forms/MainFormInteractor.cs:49-49](), providing an interactive project view.
*   **Command Line**: Handled by `CmdLineDriver` [src/Drivers/CmdLine/CmdLineDriver.cs:44-44](), suitable for automation and batch processing.

## Build and Requirements
The project targets **.NET 8.0** [src/Core/Core.csproj:11-11](). The build process uses a combination of MSBuild for C# components and CMake for certain native dependencies.

Sources: [src/Decompiler/Decompiler.csproj:8-8](), [src/UnitTests/UnitTests.csproj:5-5]()

---

