# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [CMakeLists.txt](CMakeLists.txt)
- [INSTALL](INSTALL)
- [README.md](README.md)
- [cmake/FindDotnet.cmake](cmake/FindDotnet.cmake)
- [cmake/FindWix.cmake](cmake/FindWix.cmake)
- [cmake/msbuild2cmake.cmake](cmake/msbuild2cmake.cmake)
- [doc/build.md](doc/build.md)
- [doc/style.md](doc/style.md)
- [src/BuildTargets/BuildTargets.csproj](src/BuildTargets/BuildTargets.csproj)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Core/Core.csproj](src/Core/Core.csproj)
- [src/Core/Types/Field.cs](src/Core/Types/Field.cs)
- [src/Decompiler/Decompiler.csproj](src/Decompiler/Decompiler.csproj)
- [src/Drivers/CmdLine/App.config](src/Drivers/CmdLine/App.config)
- [src/Drivers/CmdLine/CmdLine.csproj](src/Drivers/CmdLine/CmdLine.csproj)
- [src/Drivers/CmdLine/CmdLineListener.cs](src/Drivers/CmdLine/CmdLineListener.cs)
- [src/Drivers/Common.items](src/Drivers/Common.items)
- [src/Drivers/WebSite/website.csproj](src/Drivers/WebSite/website.csproj)
- [src/Drivers/WindowsDecompiler/App.config](src/Drivers/WindowsDecompiler/App.config)
- [src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj](src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj)
- [src/Drivers/reko.config](src/Drivers/reko.config)
- [src/Gui/Forms/IJumpTableDialog.cs](src/Gui/Forms/IJumpTableDialog.cs)
- [src/Gui/JumpVectorNavigator.cs](src/Gui/JumpVectorNavigator.cs)
- [src/Installers/NuGetPackage/NuGetPackage.nuspec](src/Installers/NuGetPackage/NuGetPackage.nuspec)
- [src/Installers/NuGetPackage/reko-files.xml](src/Installers/NuGetPackage/reko-files.xml)
- [src/Native/ArmNative/ArmArchitecture.cpp](src/Native/ArmNative/ArmArchitecture.cpp)
- [src/Native/ArmNative/ArmNative.cpp](src/Native/ArmNative/ArmNative.cpp)
- [src/Native/ArmNative/CMakeLists.txt](src/Native/ArmNative/CMakeLists.txt)
- [src/Native/CMakeLists.txt](src/Native/CMakeLists.txt)
- [src/Native/NativeProxy.csproj](src/Native/NativeProxy.csproj)
- [src/Native/common/CMakeLists.txt](src/Native/common/CMakeLists.txt)
- [src/Native/common/compat.c](src/Native/common/compat.c)
- [src/Native/common/compat.h](src/Native/common/compat.h)
- [src/Native/config.h.in](src/Native/config.h.in)
- [src/Native/reko.cmake](src/Native/reko.cmake)
- [src/Reko-decompiler.slnx](src/Reko-decompiler.slnx)
- [src/UnitTests/Decompiler/Typing/TraitMapping.cs](src/UnitTests/Decompiler/Typing/TraitMapping.cs)
- [src/UnitTests/Mocks/FakeDecompilerEventListener.cs](src/UnitTests/Mocks/FakeDecompilerEventListener.cs)
- [src/UnitTests/UnitTests.csproj](src/UnitTests/UnitTests.csproj)
- [src/UserInterfaces/WindowsForms/WindowsDecompilerEventListener.cs](src/UserInterfaces/WindowsForms/WindowsDecompilerEventListener.cs)
- [src/UserInterfaces/WindowsForms/WindowsForms.csproj](src/UserInterfaces/WindowsForms/WindowsForms.csproj)
- [src/reko.cmake](src/reko.cmake)
- [src/tests/Typing/ExaUsrGlobals_Addr32.exp](src/tests/Typing/ExaUsrGlobals_Addr32.exp)
- [src/tests/Typing/ExaUsrGlobals_Structure_SecondField.exp](src/tests/Typing/ExaUsrGlobals_Structure_SecondField.exp)

</details>



This page explains how to install, build, and run the Reko decompiler. It covers the necessary prerequisites, build configurations, and the different front-end drivers available in the codebase.

## Prerequisites

To build and run Reko, the following software must be installed:

*   **.NET 8.0 SDK**: Required for compiling the C# projects and running the drivers [[README.md:59-61]](), [[README.md:86-86]]().
*   **Visual Studio 2022** (Optional): Recommended IDE for Windows development [[README.md:87-87]]().
*   **CMake**: Required for building native components like `NativeProxy` and architecture-specific native code [[README.md:119-120]]().
*   **WiX Toolset** (Optional): Only required if you intend to build the Windows MSI installer packages [[README.md:104-109]]().

## Build Configurations

Reko supports several build configurations and platforms. The standard MSBuild configurations are:

*   **Debug**: Includes full symbol information and `TRACE` constants for development [[src/Core/Core.csproj:18-20]]().
*   **Release**: Optimized for performance [[src/Core/Core.csproj:13-13]]().
*   **UnixRelease**: A specialized configuration for non-Windows environments [[.gitignore:5-5]]().

The supported target platforms are `x86`, `x64`, and `ARM64` [[src/Drivers/CmdLine/CmdLine.csproj:15-15]](), [[src/UnitTests/UnitTests.csproj:12-12]]().

## Building Reko

### Command Line Build
The preferred way to build Reko from the command line is via the `BuildTargets.csproj` project, which orchestrates both MSBuild and CMake tasks.

```cmd
dotnet msbuild -p:Platform={platform} -p:Configuration={config} -v:m -t:build_solution -m ./src/BuildTargets/BuildTargets.csproj
```
*Replace `{config}` with `Debug` or `Release`, and `{platform}` with `x64` or `x86`* [[README.md:90-93]]().

### Native Components and CMake
Reko utilizes native C++ components for performance-critical tasks (e.g., ARM architecture support). These are integrated via the `NativeProxy.csproj` and `CMakeLists.txt` [[src/Native/NativeProxy.csproj:1-31]](), [[src/CMakeLists.txt:1-19]]().

The `csproj_output_path` function in CMake is used to synchronize the output directories of native binaries with the managed C# output structure [[src/CMakeLists.txt:56-103]]().

Sources: [README.md:82-97](), [src/CMakeLists.txt:1-27](), [src/Core/Core.csproj:13-23]()

## Reko Drivers (Front Ends)

Reko provides multiple entry points (drivers) located in the `src/Drivers` directory.

| Driver | Description | File/Project |
| :--- | :--- | :--- |
| **CLI** | Command-line interface for headless decompilation. | `src/Drivers/CmdLine/CmdLine.csproj` |
| **Windows GUI** | Windows Forms-based graphical interface. | `src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj` |
| **Web** | ASP.NET Core web interface. | `src/Drivers/WebSite/website.csproj` |

### System Entry Points Diagram

This diagram maps the high-level user interfaces to their corresponding code entities and project files.

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["reko.exe (CLI)"]
        WinGUI["WindowsDecompiler.exe (GUI)"]
        WebUI["Reko.WebSite (ASP.NET)"]
    end

    subgraph "Driver Projects"
        CLI_Proj["src/Drivers/CmdLine/CmdLine.csproj"]
        Win_Proj["src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj"]
        Web_Proj["src/Drivers/WebSite/website.csproj"]
    end

    subgraph "Core Engine"
        RekoCore["Reko.Core.dll"]
        RekoDec["Reko.Decompiler.dll"]
    end

    CLI --> CLI_Proj
    WinGUI --> Win_Proj
    WebUI --> Web_Proj

    CLI_Proj --> RekoDec
    Win_Proj --> RekoDec
    Web_Proj --> RekoDec
    RekoDec --> RekoCore
```

Sources: [src/Drivers/CmdLine/CmdLine.csproj:10-14](), [src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj:10-14](), [src/Drivers/WebSite/website.csproj:1-9](), [README.md:133-140]()

## Basic Usage Workflow

The decompilation process typically follows these steps:

1.  **Loading**: The driver uses `reko.config` to identify the correct `ImageLoader` based on the file's magic number [[src/Drivers/reko.config:4-15]]().
2.  **Project Creation**: A `Project` is initialized, which may include metadata to guide analysis [[README.md:19-22]]().
3.  **Analysis**: The engine proceeds through scanning and data flow analysis.
4.  **Output**: The decompiler generates output files, such as `.c` or `.dis` files.

### Data Flow: Loading to Execution

This diagram illustrates how the system transitions from a raw binary file to an active decompilation project using the configuration system.

```mermaid
flowchart LR
    Binary["Binary File"]
    Config["reko.config"]
    LoaderFactory["ImageLoader Discovery"]
    Project["Reko Project"]

    Binary -- "MagicNumber Check" --> Config
    Config -- "Lookup Type" --> LoaderFactory
    
    subgraph "Loader Types"
        MZ["ExeImageLoader"]
        ELF["ElfImageLoader"]
        MachO["MachOLoader"]
    end

    LoaderFactory --> MZ
    LoaderFactory --> ELF
    LoaderFactory --> MachO

    MZ --> Project
    ELF --> Project
    MachO --> Project
```

Sources: [src/Drivers/reko.config:4-55](), [README.md:15-22]()

## Testing the Installation

After building, you can verify the installation by running the unit test suite. The `UnitTests.csproj` project uses NUnit and Moq to validate core engine logic [[src/UnitTests/UnitTests.csproj:31-33]]().

```cmd
dotnet test src/UnitTests/UnitTests.csproj
```

The build system includes a `CopyAllTheFiles` target that ensures all metadata, architecture plugins, and external components are copied to the output directory for the tests and drivers to function correctly [[src/UnitTests/UnitTests.csproj:43-48]]().

Sources: [src/UnitTests/UnitTests.csproj:1-49](), [src/BuildTargets/BuildTargets.csproj:52-62]()

---

# Page: Configuration and Plugin System

# Configuration and Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/guide/plugins.md](doc/guide/plugins.md)
- [src/Core/Configuration/ArchitectureDefinition.cs](src/Core/Configuration/ArchitectureDefinition.cs)
- [src/Core/Configuration/LoaderDefinition.cs](src/Core/Configuration/LoaderDefinition.cs)
- [src/Core/Configuration/PlatformDefinition.cs](src/Core/Configuration/PlatformDefinition.cs)
- [src/Core/Configuration/RekoConfigurationService.cs](src/Core/Configuration/RekoConfigurationService.cs)
- [src/Core/Configuration/RekoConfiguration_v1.cs](src/Core/Configuration/RekoConfiguration_v1.cs)
- [src/Core/Core.csproj](src/Core/Core.csproj)
- [src/Core/Plugins/IPlugin.cs](src/Core/Plugins/IPlugin.cs)
- [src/Core/Plugins/README.md](src/Core/Plugins/README.md)
- [src/Core/Properties/AssemblyInfo.cs](src/Core/Properties/AssemblyInfo.cs)
- [src/Core/Serialization/Project_v2.cs](src/Core/Serialization/Project_v2.cs)
- [src/Decompiler/Decompiler.csproj](src/Decompiler/Decompiler.csproj)
- [src/Drivers/CmdLine/App.config](src/Drivers/CmdLine/App.config)
- [src/Drivers/CmdLine/CmdLine.csproj](src/Drivers/CmdLine/CmdLine.csproj)
- [src/Drivers/Common.items](src/Drivers/Common.items)
- [src/Drivers/WebSite/website.csproj](src/Drivers/WebSite/website.csproj)
- [src/Drivers/WindowsDecompiler/App.config](src/Drivers/WindowsDecompiler/App.config)
- [src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj](src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj)
- [src/Drivers/reko.config](src/Drivers/reko.config)
- [src/Installers/NuGetPackage/.gitignore](src/Installers/NuGetPackage/.gitignore)
- [src/Installers/NuGetPackage/NuGetPackage.nuspec](src/Installers/NuGetPackage/NuGetPackage.nuspec)
- [src/Installers/NuGetPackage/NuGetPackage.template](src/Installers/NuGetPackage/NuGetPackage.template)
- [src/Installers/NuGetPackage/README.md](src/Installers/NuGetPackage/README.md)
- [src/Installers/NuGetPackage/WixInstallerProduct.template](src/Installers/NuGetPackage/WixInstallerProduct.template)
- [src/Installers/NuGetPackage/pack_nuget.bat](src/Installers/NuGetPackage/pack_nuget.bat)
- [src/Installers/NuGetPackage/reko-64x64.png](src/Installers/NuGetPackage/reko-64x64.png)
- [src/Installers/NuGetPackage/reko-files.xml](src/Installers/NuGetPackage/reko-files.xml)
- [src/Installers/NuGetPackage/update_packagers.py](src/Installers/NuGetPackage/update_packagers.py)
- [src/Installers/WixInstaller/Components.wxi.template](src/Installers/WixInstaller/Components.wxi.template)
- [src/Installers/WixInstaller/Product.wxs](src/Installers/WixInstaller/Product.wxs)
- [src/Installers/WixInstaller/Properties.wxi](src/Installers/WixInstaller/Properties.wxi)
- [src/Installers/WixInstaller/WixInstaller.wixproj](src/Installers/WixInstaller/WixInstaller.wixproj)
- [src/UnitTests/Core/Configuration/RekoConfigurationServiceTests.cs](src/UnitTests/Core/Configuration/RekoConfigurationServiceTests.cs)
- [src/UnitTests/Core/Configuration/RekoConfigurationTests.cs](src/UnitTests/Core/Configuration/RekoConfigurationTests.cs)
- [src/UnitTests/Mocks/FakeDecompilerConfiguration.cs](src/UnitTests/Mocks/FakeDecompilerConfiguration.cs)
- [src/UnitTests/UnitTests.csproj](src/UnitTests/UnitTests.csproj)
- [src/WindowsItp/FakeConfigurationService.cs](src/WindowsItp/FakeConfigurationService.cs)
- [src/tools/hunktool/StubConfigurationService.cs](src/tools/hunktool/StubConfigurationService.cs)
- [src/tools/makesigs/Properties/AssemblyInfo.cs](src/tools/makesigs/Properties/AssemblyInfo.cs)
- [src/tools/specGen/Program.cs](src/tools/specGen/Program.cs)
- [src/tools/specGen/ScriptGenerator.cs](src/tools/specGen/ScriptGenerator.cs)
- [src/tools/specGen/WixSpecGen.cs](src/tools/specGen/WixSpecGen.cs)
- [src/tools/xslt/Properties/AssemblyInfo.cs](src/tools/xslt/Properties/AssemblyInfo.cs)

</details>



Reko uses a flexible configuration and plugin-based architecture to manage the discovery and instantiation of its core components, including Image Loaders, Processor Architectures, and Operating System Environments. This system allows the decompiler to be extended without modifying the core engine.

## The Configuration Service

The central authority for runtime discovery is the `IConfigurationService` [src/Core/Configuration/RekoConfigurationService.cs:40-41](). This service acts as a registry, parsing the `reko.config` file to provide definitions for all available plugins and internal components.

### Discovery Mechanism
When Reko starts, it loads `reko.config` [src/Drivers/reko.config:1-3](). This XML file maps binary "Magic Numbers" to specific `ImageLoader` types and defines the relationship between architectures and platforms.

| Entity | Purpose | Config Element |
| :--- | :--- | :--- |
| **ImageLoader** | Identifies and parses binary file formats (ELF, PE, Mach-O). | `<Loader>` [src/Drivers/reko.config:6]() |
| **Architecture** | Defines CPU instruction sets and registers (x86, ARM, Z80). | `<Architecture>` [src/Core/Configuration/ArchitectureDefinition.cs:11]() |
| **Environment** | Models OS-specific behaviors, syscalls, and types (Windows, Linux). | `<Environment>` [src/Core/Configuration/PlatformDefinition.cs:10]() |

### System Discovery Data Flow
The following diagram illustrates how the `RekoConfigurationService` resolves a binary file to its corresponding code entities.

**Configuration Resolution Flow**
```mermaid
graph TD
    A["Binary File"] --> B["RekoConfigurationService"]
    B --> C{"reko.config Lookup"}
    C -- "Magic Number (e.g., 7F454C46)" --> D["LoaderDefinition"]
    D -- "Instantiates" --> E["ElfImageLoader"]
    
    E -- "Metadata" --> F["Architecture Name"]
    F -- "Lookup" --> G["ArchitectureDefinition"]
    G -- "Instantiates" --> H["IProcessorArchitecture"]
    
    E -- "Metadata" --> I["Environment Name"]
    I -- "Lookup" --> J["PlatformDefinition"]
    J -- "Instantiates" --> K["Platform"]

    subgraph "Code Entity Space"
        E
        H
        K
    end
```
Sources: [src/Core/Configuration/RekoConfigurationService.cs:40-165](), [src/Drivers/reko.config:4-15]()

## Plugin Architecture

Reko's extensibility is built on a plugin pattern where assemblies are discovered at runtime.

### IPlugin Interface
Any external component wishing to integrate with Reko must implement the `IPlugin` interface [src/Core/Plugins/IPlugin.cs:10](). However, most plugins (like Architectures or Loaders) are typically discovered via their type definitions in `reko.config` rather than a generic "scan-all-DLLs" approach, ensuring performance and stability.

### Component Discovery
The `RekoConfigurationService` uses the `Type` attribute in the configuration file to locate assemblies. For example:
`Type="Reko.ImageLoaders.Elf.ElfImageLoader,Reko.ImageLoaders.Elf"` [src/Drivers/reko.config:9]().
This string tells the service the fully qualified class name and the assembly name (`Reko.ImageLoaders.Elf.dll`) to load.

**Plugin Loading Entity Map**
```mermaid
classDiagram
    class IConfigurationService {
        <<interface>>
        +GetArchitecture(archLabel)
        +GetImageLoaders()
        +GetEnvironments()
    }
    class RekoConfigurationService {
        -XmlSerializer serializer
        +CreateScriptInterpreter()
    }
    class ArchitectureDefinition {
        +string Name
        +string Type
        +string Description
    }
    class LoaderDefinition {
        +string MagicNumber
        +string Type
        +int Offset
    }

    IConfigurationService <|.. RekoConfigurationService
    RekoConfigurationService --> ArchitectureDefinition : parses
    RekoConfigurationService --> LoaderDefinition : parses
    LoaderDefinition ..> IPlugin : references
```
Sources: [src/Core/Configuration/RekoConfigurationService.cs:40-75](), [src/Core/Configuration/ArchitectureDefinition.cs:11-20](), [src/Core/Configuration/LoaderDefinition.cs:11-20]()

## NuGet Packaging and Distribution

Reko is distributed via NuGet and installers. The build system uses a complex set of `.items` and `.targets` files to ensure all plugins are collected.

1.  **Common.items**: This file [src/Drivers/Common.items:16-106]() lists every architecture and environment project in the solution. It ensures that when a driver (like the CLI or GUI) is built, all plugin projects are referenced and compiled.
2.  **reko-files.xml**: Used by the packaging tools [src/Installers/NuGetPackage/reko-files.xml:1-100]() to define which `.dll` files belong in the final distribution.
3.  **Targeting**: Reko targets `net8.0` [src/Core/Core.csproj:11](), allowing for cross-platform execution.

### Writing a Custom Plugin
To add a new architecture or loader:
1.  **Create a Project**: New projects should reference `Reko.Core` [src/Core/Core.csproj]().
2.  **Implement Interface**: For a loader, implement `IImageLoader`; for an architecture, implement `IProcessorArchitecture`.
3.  **Update reko.config**: Add a new entry in `src/Drivers/reko.config` pointing to your type and assembly.
4.  **Register in Build**: Add the project reference to `src/Drivers/Common.items` [src/Drivers/Common.items:20]() so it is included in the build output.

Sources: [src/Drivers/Common.items:1-20](), [src/Installers/NuGetPackage/reko-files.xml:1-20](), [src/Core/Core.csproj:1-15]()

---

# Page: Decompilation Pipeline

# Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Core/Expressions/Conversion.cs](src/Core/Expressions/Conversion.cs)
- [src/Core/Loading/ILoader.cs](src/Core/Loading/ILoader.cs)
- [src/Core/Program.cs](src/Core/Program.cs)
- [src/Core/Project.cs](src/Core/Project.cs)
- [src/Core/Serialization/ProjectLoader.cs](src/Core/Serialization/ProjectLoader.cs)
- [src/Core/Serialization/ProjectSaver.cs](src/Core/Serialization/ProjectSaver.cs)
- [src/Core/Serialization/Project_v3.cs](src/Core/Serialization/Project_v3.cs)
- [src/Core/Serialization/Project_v4.cs](src/Core/Serialization/Project_v4.cs)
- [src/Core/Serialization/Project_v5.cs](src/Core/Serialization/Project_v5.cs)
- [src/Core/UserData.cs](src/Core/UserData.cs)
- [src/Decompiler/Decompiler.cs](src/Decompiler/Decompiler.cs)
- [src/Decompiler/Loading/Loader.cs](src/Decompiler/Loading/Loader.cs)
- [src/Drivers/CmdLine/CmdLineDriver.cs](src/Drivers/CmdLine/CmdLineDriver.cs)
- [src/Environments/SysV/SysV.csproj](src/Environments/SysV/SysV.csproj)
- [src/Environments/Windows/Windows.csproj](src/Environments/Windows/Windows.csproj)
- [src/Gui/Forms/InitialPageInteractor.cs](src/Gui/Forms/InitialPageInteractor.cs)
- [src/Gui/Forms/MainFormInteractor.cs](src/Gui/Forms/MainFormInteractor.cs)
- [src/Gui/Gui.csproj](src/Gui/Gui.csproj)
- [src/Gui/decompiler-menus.xml](src/Gui/decompiler-menus.xml)
- [src/UnitTests/Core/ProgramTests.cs](src/UnitTests/Core/ProgramTests.cs)
- [src/UnitTests/Core/Serialization/ProjectLoaderTests.cs](src/UnitTests/Core/Serialization/ProjectLoaderTests.cs)
- [src/UnitTests/Core/Serialization/ProjectSerializerTests.cs](src/UnitTests/Core/Serialization/ProjectSerializerTests.cs)
- [src/UnitTests/Core/Serialization/SerializedProjectTests.cs](src/UnitTests/Core/Serialization/SerializedProjectTests.cs)
- [src/UnitTests/Mocks/MockFactory.cs](src/UnitTests/Mocks/MockFactory.cs)
- [src/tests/Core/SudSaveProject.exp](src/tests/Core/SudSaveProject.exp)
- [src/tests/Core/SudWrite.exp](src/tests/Core/SudWrite.exp)
- [subjects/Elf/AVR32/ls.reko/ls.h](subjects/Elf/AVR32/ls.reko/ls.h)
- [subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.c](subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.c)
- [subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.dis](subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.dis)
- [subjects/Elf/x86-64/ls/ls.reko/ls.h](subjects/Elf/x86-64/ls/ls.reko/ls.h)
- [subjects/Elf/x86-64/ls/ls.reko/ls_text.c](subjects/Elf/x86-64/ls/ls.reko/ls_text.c)
- [subjects/Elf/x86-64/ls/ls.reko/ls_text.dis](subjects/Elf/x86-64/ls/ls.reko/ls_text.dis)
- [subjects/MZ-x86/BENCHFN.h](subjects/MZ-x86/BENCHFN.h)
- [subjects/MZ-x86/BENCHFN_0800.c](subjects/MZ-x86/BENCHFN_0800.c)
- [subjects/MZ-x86/BENCHFN_0800.dis](subjects/MZ-x86/BENCHFN_0800.dis)
- [subjects/regression.log](subjects/regression.log)
- [subjects/regressions/reko-90/PP.reko/PP.h](subjects/regressions/reko-90/PP.reko/PP.h)
- [subjects/regressions/reko-90/PP.reko/PP_0800.c](subjects/regressions/reko-90/PP.reko/PP_0800.c)
- [subjects/regressions/reko-90/PP.reko/PP_0800.dis](subjects/regressions/reko-90/PP.reko/PP_0800.dis)
- [subjects/regressions/reko-90/PP.reko/PP_1483.c](subjects/regressions/reko-90/PP.reko/PP_1483.c)
- [subjects/regressions/reko-90/PP.reko/PP_1483.dis](subjects/regressions/reko-90/PP.reko/PP_1483.dis)

</details>



The decompilation pipeline in Reko describes the end-to-end process that transforms a binary executable into a higher-level language representation. This process is driven by the `Decompiler` class [src/Decompiler/Decompiler.cs:47-47](), which orchestrates the transition from raw machine code to structured source code.

## Pipeline Overview

The decompilation process consists of several distinct phases, executed sequentially within the `Decompiler.Decompile` method [src/Decompiler/Decompiler.cs:132-154]().

```mermaid
flowchart TD
    subgraph "Decompiler.Decompile [src/Decompiler/Decompiler.cs:132-154]"
        A["ExtractResources"] --> B["ScanPrograms"]
        B --> C["AnalyzeDataFlow"]
        C --> D["ReconstructTypes"]
        D --> E["StructureProgram"]
        E --> F["WriteDecompilerProducts"]
    end
```
Sources: [src/Decompiler/Decompiler.cs:132-154]()

## Stages of the Decompilation Pipeline

### 1. Binary Loading
The first stage loads the binary file into memory. This is handled by the `Loader` class [src/Decompiler/Loading/Loader.cs:43-43](), which identifies the file format using `ImageLoader` plugins. The result is a `Program` object [src/Core/Program.cs:52-52]() or a `Project` [src/Core/Project.cs:28-28]() containing one or more programs.

For details, see [Binary Loading](#2.1).

```mermaid
flowchart LR
    subgraph "Loading Phase [src/Decompiler/Loading/Loader.cs]"
        Input["ImageLocation"] --> L["Loader.Load"]
        L --> PL["ProjectLoader.LoadProject"]
        PL --> P["Program/Project Object"]
    end
```
Sources: [src/Decompiler/Loading/Loader.cs:139-154](), [src/Core/Serialization/ProjectLoader.cs:157-171]()

### 2. Code Discovery and Scanning
Reko identifies code and data regions by following control flow. The `Scanner` class manages this discovery, starting from `EntryPoints` defined in the `Program` [src/Core/Program.cs:130-130](). It uses a recursive descent approach, creating `BlockWorkitem` objects to disassemble and rewrite instructions into RTL.

For details, see [Code Discovery and Scanning](#2.2).

Sources: [src/Decompiler/Decompiler.cs:137-137](), [src/Core/Program.cs:144-144]()

### 3. Data Flow Analysis
The `AnalyzeDataFlow` method [src/Decompiler/Decompiler.cs:160-187]() transforms the program into Static Single Assignment (SSA) form. This phase includes value propagation, condition code elimination, and call rewriting to determine procedure signatures.

For details, see [Data Flow Analysis](#2.3).

Sources: [src/Decompiler/Decompiler.cs:172-175]()

### 4. Type Analysis and Reconstruction
In the `ReconstructTypes` phase [src/Decompiler/Decompiler.cs:139-139](), Reko infers data types from instruction usage. It uses a `TypeStore` [src/Core/Program.cs:91-91]() and a unification-based type system to reconstruct primitives, pointers, and structures.

For details, see [Type Analysis and Reconstruction](#2.4).

Sources: [src/Decompiler/Decompiler.cs:139-139](), [src/Core/Program.cs:90-91]()

### 5. Program Structuring and Output
The final stages, `StructureProgram` and `WriteDecompilerProducts` [src/Decompiler/Decompiler.cs:140-141](), convert the analyzed intermediate representation (IR) into high-level constructs like loops and conditionals. The results are then written to the file system as `.c`, `.h`, or `.dis` files.

For details, see [Program Structuring and Output](#2.5).

Sources: [src/Decompiler/Decompiler.cs:140-141]()

## Detailed Component Interaction

The `Decompiler` acts as the central driver, coordinating various services and analysis components.

```mermaid
classDiagram
    class Decompiler {
        +Project Project
        +Decompile()
        +ScanPrograms()
        +AnalyzeDataFlow()
        +ReconstructTypes()
        +StructureProgram()
    }
    
    class Program {
        +IProcessorArchitecture Architecture
        +IPlatform Platform
        +ImageMap ImageMap
        +BTreeDictionary Procedures
    }
    
    class Loader {
        +Load(ImageLocation) ILoadedImage
    }

    class ProjectLoader {
        +LoadProject(Stream) Project
    }

    Decompiler o-- Project : contains
    Project "1" *-- "n" Program : contains
    Loader ..> ProjectLoader : uses
    Decompiler ..> Loader : uses for initialization
```
Sources: [src/Decompiler/Decompiler.cs:47-67](), [src/Core/Program.cs:52-95](), [src/Decompiler/Loading/Loader.cs:139-154]()

## Summary of Pipeline Data Transformations

The regression logs [subjects/regression.log]() provide a high-level view of these transformations as they occur in practice:

| Stage | Log Message | Key Code Entity |
|-------|-------------|-----------------|
| Scanning | "Finding procedure candidates" | `Scanner` |
| Rewriting | "Rewriting procedures" | `Rewriter` |
| DFA | "Building expressions" | `DataFlowAnalysis` |
| Typing | "Collecting data types" | `TypeStore` / `Unifier` |
| Structuring | "Rewriting procedures to high-level language" | `StructureAnalysis` |

Sources: [subjects/regression.log:1-7](), [subjects/regression.log:77-89]()

---

# Page: Binary Loading

# Binary Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Arch/Pdp/Memory/Word18BeImageReader.cs](src/Arch/Pdp/Memory/Word18BeImageReader.cs)
- [src/Arch/Pdp/Memory/Word36BeImageReader.cs](src/Arch/Pdp/Memory/Word36BeImageReader.cs)
- [src/Core/AddressCorrelatedException.cs](src/Core/AddressCorrelatedException.cs)
- [src/Core/Analysis/FrameApplicationBuilder.cs](src/Core/Analysis/FrameApplicationBuilder.cs)
- [src/Core/BinaryReaderExtensions.cs](src/Core/BinaryReaderExtensions.cs)
- [src/Core/DispatchProcedure.cs](src/Core/DispatchProcedure.cs)
- [src/Core/Expressions/Conversion.cs](src/Core/Expressions/Conversion.cs)
- [src/Core/FieldAttribute.cs](src/Core/FieldAttribute.cs)
- [src/Core/Loading/ArchiveDirectoryEntry.cs](src/Core/Loading/ArchiveDirectoryEntry.cs)
- [src/Core/Loading/IArchive.cs](src/Core/Loading/IArchive.cs)
- [src/Core/Loading/ILoader.cs](src/Core/Loading/ILoader.cs)
- [src/Core/Loading/ImageSegment.cs](src/Core/Loading/ImageSegment.cs)
- [src/Core/Loading/ImageSymbol.cs](src/Core/Loading/ImageSymbol.cs)
- [src/Core/Memory/ByteImageReader.cs](src/Core/Memory/ByteImageReader.cs)
- [src/Core/Memory/ByteMemoryArea.cs](src/Core/Memory/ByteMemoryArea.cs)
- [src/Core/Memory/EndianImageReader.cs](src/Core/Memory/EndianImageReader.cs)
- [src/Core/Memory/Word16BeImageReader.cs](src/Core/Memory/Word16BeImageReader.cs)
- [src/Core/Memory/Word16LeImageReader.cs](src/Core/Memory/Word16LeImageReader.cs)
- [src/Core/Memory/Word64BeReader.cs](src/Core/Memory/Word64BeReader.cs)
- [src/Core/Output/GlobalObjectTracer.cs](src/Core/Output/GlobalObjectTracer.cs)
- [src/Core/Program.cs](src/Core/Program.cs)
- [src/Core/Project.cs](src/Core/Project.cs)
- [src/Core/Serialization/ProjectLoader.cs](src/Core/Serialization/ProjectLoader.cs)
- [src/Core/Serialization/ProjectSaver.cs](src/Core/Serialization/ProjectSaver.cs)
- [src/Core/Serialization/Project_v3.cs](src/Core/Serialization/Project_v3.cs)
- [src/Core/Serialization/Project_v4.cs](src/Core/Serialization/Project_v4.cs)
- [src/Core/Serialization/Project_v5.cs](src/Core/Serialization/Project_v5.cs)
- [src/Core/UserData.cs](src/Core/UserData.cs)
- [src/Decompiler/Analysis/AdjacentBranchCollector.cs](src/Decompiler/Analysis/AdjacentBranchCollector.cs)
- [src/Decompiler/Decompiler.cs](src/Decompiler/Decompiler.cs)
- [src/Decompiler/Loading/Loader.cs](src/Decompiler/Loading/Loader.cs)
- [src/Decompiler/Loading/NullImageLoader.cs](src/Decompiler/Loading/NullImageLoader.cs)
- [src/Drivers/CmdLine/CmdLineDriver.cs](src/Drivers/CmdLine/CmdLineDriver.cs)
- [src/Environments/.gitignore](src/Environments/.gitignore)
- [src/Environments/AmigaOS/AmigaOS.csproj](src/Environments/AmigaOS/AmigaOS.csproj)
- [src/Environments/AtariTOS/PrgLoader.cs](src/Environments/AtariTOS/PrgLoader.cs)
- [src/Environments/BbcMicro/BbcMicroComputer.cs](src/Environments/BbcMicro/BbcMicroComputer.cs)
- [src/Environments/C64/C64.inc](src/Environments/C64/C64.inc)
- [src/Environments/C64/C64.xml](src/Environments/C64/C64.xml)
- [src/Environments/C64/D64Archive.cs](src/Environments/C64/D64Archive.cs)
- [src/Environments/C64/D64Loader.cs](src/Environments/C64/D64Loader.cs)
- [src/Environments/C64/PrgLoader.cs](src/Environments/C64/PrgLoader.cs)
- [src/Environments/C64/T64Loader.cs](src/Environments/C64/T64Loader.cs)
- [src/Environments/Hpux/HpuxPlatform.cs](src/Environments/Hpux/HpuxPlatform.cs)
- [src/Environments/MacOS/OSX/MacOSXPlatform.cs](src/Environments/MacOS/OSX/MacOSXPlatform.cs)
- [src/Environments/OS2/OS2.csproj](src/Environments/OS2/OS2.csproj)
- [src/Environments/OS2/OS2Platform16.cs](src/Environments/OS2/OS2Platform16.cs)
- [src/Environments/OS2/OS2Platform32.cs](src/Environments/OS2/OS2Platform32.cs)
- [src/Environments/SegaGenesis/SegaGenesisPlatform.cs](src/Environments/SegaGenesis/SegaGenesisPlatform.cs)
- [src/Environments/Snes/Properties/AssemblyInfo.cs](src/Environments/Snes/Properties/AssemblyInfo.cs)
- [src/Environments/Snes/Snes.csproj](src/Environments/Snes/Snes.csproj)
- [src/Environments/Snes/SnesPlatform.cs](src/Environments/Snes/SnesPlatform.cs)
- [src/Environments/SysV/SysV.csproj](src/Environments/SysV/SysV.csproj)
- [src/Environments/Wii/Wii.csproj](src/Environments/Wii/Wii.csproj)
- [src/Environments/Wii/WiiPlatform.cs](src/Environments/Wii/WiiPlatform.cs)
- [src/Environments/Windows/Windows.csproj](src/Environments/Windows/Windows.csproj)
- [src/Environments/ZX81/ZX81.csproj](src/Environments/ZX81/ZX81.csproj)
- [src/Gui/Forms/InitialPageInteractor.cs](src/Gui/Forms/InitialPageInteractor.cs)
- [src/Gui/Forms/MainFormInteractor.cs](src/Gui/Forms/MainFormInteractor.cs)
- [src/Gui/Gui.csproj](src/Gui/Gui.csproj)
- [src/Gui/decompiler-menus.xml](src/Gui/decompiler-menus.xml)
- [src/ImageLoaders/BinHex/BinHex.csproj](src/ImageLoaders/BinHex/BinHex.csproj)
- [src/ImageLoaders/BinHex/BinHexImageLoader.cs](src/ImageLoaders/BinHex/BinHexImageLoader.cs)
- [src/ImageLoaders/BinHex/Cpt/CompactProArchive.cs](src/ImageLoaders/BinHex/Cpt/CompactProArchive.cs)
- [src/ImageLoaders/Coff/Coff.csproj](src/ImageLoaders/Coff/Coff.csproj)
- [src/ImageLoaders/Coff/OptionalHeader.cs](src/ImageLoaders/Coff/OptionalHeader.cs)
- [src/ImageLoaders/Dol/Dol.csproj](src/ImageLoaders/Dol/Dol.csproj)
- [src/ImageLoaders/Dol/DolLoader.cs](src/ImageLoaders/Dol/DolLoader.cs)
- [src/ImageLoaders/Elf/Elf.csproj](src/ImageLoaders/Elf/Elf.csproj)
- [src/ImageLoaders/Elf/Elf32_EHdr.cs](src/ImageLoaders/Elf/Elf32_EHdr.cs)
- [src/ImageLoaders/Elf/Elf32_PHdr.cs](src/ImageLoaders/Elf/Elf32_PHdr.cs)
- [src/ImageLoaders/Elf/Elf32_Sym.cs](src/ImageLoaders/Elf/Elf32_Sym.cs)
- [src/ImageLoaders/Elf/ElfImageLoader.cs](src/ImageLoaders/Elf/ElfImageLoader.cs)
- [src/ImageLoaders/Elf/ElfLoader.cs](src/ImageLoaders/Elf/ElfLoader.cs)
- [src/ImageLoaders/Elf/ElfLoader32.cs](src/ImageLoaders/Elf/ElfLoader32.cs)
- [src/ImageLoaders/Elf/ElfLoader64.cs](src/ImageLoaders/Elf/ElfLoader64.cs)
- [src/ImageLoaders/Elf/ElfMachine.cs](src/ImageLoaders/Elf/ElfMachine.cs)
- [src/ImageLoaders/Elf/ElfObjectLinker.cs](src/ImageLoaders/Elf/ElfObjectLinker.cs)
- [src/ImageLoaders/Elf/ElfSymbol.cs](src/ImageLoaders/Elf/ElfSymbol.cs)
- [src/ImageLoaders/Elf/RelocationContext.cs](src/ImageLoaders/Elf/RelocationContext.cs)
- [src/ImageLoaders/Elf/Relocators/ArmRelocator.cs](src/ImageLoaders/Elf/Relocators/ArmRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/ElfRelocator.cs](src/ImageLoaders/Elf/Relocators/ElfRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/M68kRelocator.cs](src/ImageLoaders/Elf/Relocators/M68kRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/MipsRelocator.cs](src/ImageLoaders/Elf/Relocators/MipsRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/PpcRelocator.cs](src/ImageLoaders/Elf/Relocators/PpcRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/RiscVRelocator.cs](src/ImageLoaders/Elf/Relocators/RiscVRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/Sparc64Relocator.cs](src/ImageLoaders/Elf/Relocators/Sparc64Relocator.cs)
- [src/ImageLoaders/Elf/Relocators/SparcRelocator.cs](src/ImageLoaders/Elf/Relocators/SparcRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/XtensaRelocator.cs](src/ImageLoaders/Elf/Relocators/XtensaRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/x86Relocator.cs](src/ImageLoaders/Elf/Relocators/x86Relocator.cs)
- [src/ImageLoaders/Elf/Relocators/x86_64Relocator.cs](src/ImageLoaders/Elf/Relocators/x86_64Relocator.cs)
- [src/ImageLoaders/Elf/Relocators/zSeriesRelocator.cs](src/ImageLoaders/Elf/Relocators/zSeriesRelocator.cs)
- [src/ImageLoaders/HpSom/HpSomLoader.cs](src/ImageLoaders/HpSom/HpSomLoader.cs)
- [src/ImageLoaders/Hunk/Hunk.csproj](src/ImageLoaders/Hunk/Hunk.csproj)
- [src/ImageLoaders/Hunk/HunkLoader.cs](src/ImageLoaders/Hunk/HunkLoader.cs)
- [src/ImageLoaders/IntelHex/IntelHex.csproj](src/ImageLoaders/IntelHex/IntelHex.csproj)
- [src/ImageLoaders/Llvm/LLVM.csproj](src/ImageLoaders/Llvm/LLVM.csproj)
- [src/ImageLoaders/Llvm/LLVMInstructionTranslator.cs](src/ImageLoaders/Llvm/LLVMInstructionTranslator.cs)
- [src/ImageLoaders/Llvm/LLVMLexer.cs](src/ImageLoaders/Llvm/LLVMLexer.cs)
- [src/ImageLoaders/Llvm/LLVMLoader.cs](src/ImageLoaders/Llvm/LLVMLoader.cs)
- [src/ImageLoaders/Llvm/LLVMParser.Expr.cs](src/ImageLoaders/Llvm/LLVMParser.Expr.cs)
- [src/ImageLoaders/Llvm/LLVMParser.Instructions.cs](src/ImageLoaders/Llvm/LLVMParser.Instructions.cs)
- [src/ImageLoaders/Llvm/LLVMParser.cs](src/ImageLoaders/Llvm/LLVMParser.cs)
- [src/ImageLoaders/Llvm/LLVMSyntax.Expr.cs](src/ImageLoaders/Llvm/LLVMSyntax.Expr.cs)
- [src/ImageLoaders/Llvm/LLVMSyntax.Instructions.cs](src/ImageLoaders/Llvm/LLVMSyntax.Instructions.cs)
- [src/ImageLoaders/Llvm/LLVMSyntax.cs](src/ImageLoaders/Llvm/LLVMSyntax.cs)
- [src/ImageLoaders/Llvm/LLVMType.cs](src/ImageLoaders/Llvm/LLVMType.cs)
- [src/ImageLoaders/Llvm/ProcedureBuilder.cs](src/ImageLoaders/Llvm/ProcedureBuilder.cs)
- [src/ImageLoaders/Llvm/ProgramBuilder.cs](src/ImageLoaders/Llvm/ProgramBuilder.cs)
- [src/ImageLoaders/Llvm/Token.cs](src/ImageLoaders/Llvm/Token.cs)
- [src/ImageLoaders/Llvm/TypeTranslator.cs](src/ImageLoaders/Llvm/TypeTranslator.cs)
- [src/ImageLoaders/MachO/Arch/Arm64Specific.cs](src/ImageLoaders/MachO/Arch/Arm64Specific.cs)
- [src/ImageLoaders/MachO/MachO.csproj](src/ImageLoaders/MachO/MachO.csproj)
- [src/ImageLoaders/MachO/MachOLoader.cs](src/ImageLoaders/MachO/MachOLoader.cs)
- [src/ImageLoaders/MachO/Parser.cs](src/ImageLoaders/MachO/Parser.cs)
- [src/ImageLoaders/MzExe/AbstractPeLoader.cs](src/ImageLoaders/MzExe/AbstractPeLoader.cs)
- [src/ImageLoaders/MzExe/Borland/BorlandType.cs](src/ImageLoaders/MzExe/Borland/BorlandType.cs)
- [src/ImageLoaders/MzExe/Borland/SymbolLoader.cs](src/ImageLoaders/MzExe/Borland/SymbolLoader.cs)
- [src/ImageLoaders/MzExe/ExeImageLoader.cs](src/ImageLoaders/MzExe/ExeImageLoader.cs)
- [src/ImageLoaders/MzExe/ExePackLoader.cs](src/ImageLoaders/MzExe/ExePackLoader.cs)
- [src/ImageLoaders/MzExe/LzExeUnpacker.cs](src/ImageLoaders/MzExe/LzExeUnpacker.cs)
- [src/ImageLoaders/MzExe/MsdosImageLoader.cs](src/ImageLoaders/MzExe/MsdosImageLoader.cs)
- [src/ImageLoaders/MzExe/Msvc/ClassHierarchyDescriptor.cs](src/ImageLoaders/MzExe/Msvc/ClassHierarchyDescriptor.cs)
- [src/ImageLoaders/MzExe/Msvc/CompleteObjectLocator.cs](src/ImageLoaders/MzExe/Msvc/CompleteObjectLocator.cs)
- [src/ImageLoaders/MzExe/Msvc/RttiHelper.cs](src/ImageLoaders/MzExe/Msvc/RttiHelper.cs)
- [src/ImageLoaders/MzExe/Msvc/RttiScanner.cs](src/ImageLoaders/MzExe/Msvc/RttiScanner.cs)
- [src/ImageLoaders/MzExe/Msvc/RttiScannerResults.cs](src/ImageLoaders/MzExe/Msvc/RttiScannerResults.cs)
- [src/ImageLoaders/MzExe/Msvc/TypeDescriptor.cs](src/ImageLoaders/MzExe/Msvc/TypeDescriptor.cs)
- [src/ImageLoaders/MzExe/Msvc/VFTable.cs](src/ImageLoaders/MzExe/Msvc/VFTable.cs)
- [src/ImageLoaders/MzExe/MzExe.csproj](src/ImageLoaders/MzExe/MzExe.csproj)
- [src/ImageLoaders/MzExe/Ne/Os2ResourceType.cs](src/ImageLoaders/MzExe/Ne/Os2ResourceType.cs)
- [src/ImageLoaders/MzExe/Ne/ResourceLoader.cs](src/ImageLoaders/MzExe/Ne/ResourceLoader.cs)
- [src/ImageLoaders/MzExe/NeImageLoader.cs](src/ImageLoaders/MzExe/NeImageLoader.cs)
- [src/ImageLoaders/MzExe/Pdb/PdbFileResolver.cs](src/ImageLoaders/MzExe/Pdb/PdbFileResolver.cs)
- [src/ImageLoaders/MzExe/Pe/PeBinaryImage.cs](src/ImageLoaders/MzExe/Pe/PeBinaryImage.cs)
- [src/ImageLoaders/MzExe/Pe/PeResourceType.cs](src/ImageLoaders/MzExe/Pe/PeResourceType.cs)
- [src/ImageLoaders/MzExe/Pe/PowerPcRelocator.cs](src/ImageLoaders/MzExe/Pe/PowerPcRelocator.cs)
- [src/ImageLoaders/MzExe/PeImageLoader.cs](src/ImageLoaders/MzExe/PeImageLoader.cs)
- [src/ImageLoaders/MzExe/PkLiteUnpacker.cs](src/ImageLoaders/MzExe/PkLiteUnpacker.cs)
- [src/ImageLoaders/MzExe/Te/TeImageLoader.cs](src/ImageLoaders/MzExe/Te/TeImageLoader.cs)
- [src/ImageLoaders/OdbgScript/HelperFunctions.cs](src/ImageLoaders/OdbgScript/HelperFunctions.cs)
- [src/ImageLoaders/OdbgScript/IOdbgScriptHost.cs](src/ImageLoaders/OdbgScript/IOdbgScriptHost.cs)
- [src/ImageLoaders/OdbgScript/OdbgScriptHost.cs](src/ImageLoaders/OdbgScript/OdbgScriptHost.cs)
- [src/ImageLoaders/OdbgScript/OdbgScriptLoader.cs](src/ImageLoaders/OdbgScript/OdbgScriptLoader.cs)
- [src/ImageLoaders/OdbgScript/OllyLangInterpreter.Commands.cs](src/ImageLoaders/OdbgScript/OllyLangInterpreter.Commands.cs)
- [src/ImageLoaders/OdbgScript/OllyLangInterpreter.cs](src/ImageLoaders/OdbgScript/OllyLangInterpreter.cs)
- [src/ImageLoaders/OdbgScript/OllyScript.cs](src/ImageLoaders/OdbgScript/OllyScript.cs)
- [src/ImageLoaders/OdbgScript/OllyScriptParser.cs](src/ImageLoaders/OdbgScript/OllyScriptParser.cs)
- [src/ImageLoaders/OdbgScript/var.cs](src/ImageLoaders/OdbgScript/var.cs)
- [src/ImageLoaders/WebAssembly/Mnemonic.cs](src/ImageLoaders/WebAssembly/Mnemonic.cs)
- [src/ImageLoaders/WebAssembly/Output/CodeSectionRenderer.cs](src/ImageLoaders/WebAssembly/Output/CodeSectionRenderer.cs)
- [src/ImageLoaders/WebAssembly/Output/ExportSectionRenderer.cs](src/ImageLoaders/WebAssembly/Output/ExportSectionRenderer.cs)
- [src/ImageLoaders/WebAssembly/WasmArchitecture.cs](src/ImageLoaders/WebAssembly/WasmArchitecture.cs)
- [src/ImageLoaders/WebAssembly/WasmDisassembler.cs](src/ImageLoaders/WebAssembly/WasmDisassembler.cs)
- [src/ImageLoaders/WebAssembly/WasmEvaluator.cs](src/ImageLoaders/WebAssembly/WasmEvaluator.cs)
- [src/ImageLoaders/WebAssembly/WasmImageReader.cs](src/ImageLoaders/WebAssembly/WasmImageReader.cs)
- [src/ImageLoaders/WebAssembly/WasmInstruction.cs](src/ImageLoaders/WebAssembly/WasmInstruction.cs)
- [src/ImageLoaders/WebAssembly/WasmLoader.cs](src/ImageLoaders/WebAssembly/WasmLoader.cs)
- [src/ImageLoaders/WebAssembly/WasmRewriter.cs](src/ImageLoaders/WebAssembly/WasmRewriter.cs)
- [src/ImageLoaders/WebAssembly/WebAssembly.csproj](src/ImageLoaders/WebAssembly/WebAssembly.csproj)
- [src/ImageLoaders/XexLoader/XexLoader.cs](src/ImageLoaders/XexLoader/XexLoader.cs)
- [src/UnitTests/Core/Output/GlobalObjectTracerTests.cs](src/UnitTests/Core/Output/GlobalObjectTracerTests.cs)
- [src/UnitTests/Core/ProgramTests.cs](src/UnitTests/Core/ProgramTests.cs)
- [src/UnitTests/Core/Serialization/ProjectLoaderTests.cs](src/UnitTests/Core/Serialization/ProjectLoaderTests.cs)
- [src/UnitTests/Core/Serialization/ProjectSerializerTests.cs](src/UnitTests/Core/Serialization/ProjectSerializerTests.cs)
- [src/UnitTests/Core/Serialization/SerializedProjectTests.cs](src/UnitTests/Core/Serialization/SerializedProjectTests.cs)
- [src/UnitTests/Core/StructureReaderTests.cs](src/UnitTests/Core/StructureReaderTests.cs)
- [src/UnitTests/DchexLoader.cs](src/UnitTests/DchexLoader.cs)
- [src/UnitTests/Decompiler/Analysis/UsedRegisterFinderTests.cs](src/UnitTests/Decompiler/Analysis/UsedRegisterFinderTests.cs)
- [src/UnitTests/Decompiler/Loading/LoaderTests.cs](src/UnitTests/Decompiler/Loading/LoaderTests.cs)
- [src/UnitTests/Decompiler/Loading/NullImageLoaderTests.cs](src/UnitTests/Decompiler/Loading/NullImageLoaderTests.cs)
- [src/UnitTests/Environments/BbcMicro/DiscFilingSystemTests.cs](src/UnitTests/Environments/BbcMicro/DiscFilingSystemTests.cs)
- [src/UnitTests/ImageLoaders/Elf/ElfImageLoaderTests.cs](src/UnitTests/ImageLoaders/Elf/ElfImageLoaderTests.cs)
- [src/UnitTests/ImageLoaders/Elf/ElfLoader32Tests.cs](src/UnitTests/ImageLoaders/Elf/ElfLoader32Tests.cs)
- [src/UnitTests/ImageLoaders/Elf/ElfLoader64Tests.cs](src/UnitTests/ImageLoaders/Elf/ElfLoader64Tests.cs)
- [src/UnitTests/ImageLoaders/Elf/ElfObjectLinkerTests.cs](src/UnitTests/ImageLoaders/Elf/ElfObjectLinkerTests.cs)
- [src/UnitTests/ImageLoaders/Elf/ElfTests.cs](src/UnitTests/ImageLoaders/Elf/ElfTests.cs)
- [src/UnitTests/ImageLoaders/Elf/Relocators/MipsRelocatorTests.cs](src/UnitTests/ImageLoaders/Elf/Relocators/MipsRelocatorTests.cs)
- [src/UnitTests/ImageLoaders/Llvm/LlvmLexerTests.cs](src/UnitTests/ImageLoaders/Llvm/LlvmLexerTests.cs)
- [src/UnitTests/ImageLoaders/Llvm/LlvmParserTests.cs](src/UnitTests/ImageLoaders/Llvm/LlvmParserTests.cs)
- [src/UnitTests/ImageLoaders/Llvm/ProgramBuilderTests.cs](src/UnitTests/ImageLoaders/Llvm/ProgramBuilderTests.cs)
- [src/UnitTests/ImageLoaders/MachO/MachOLoaderTests.cs](src/UnitTests/ImageLoaders/MachO/MachOLoaderTests.cs)
- [src/UnitTests/ImageLoaders/MzExe/Borland/SymbolLoaderTests.cs](src/UnitTests/ImageLoaders/MzExe/Borland/SymbolLoaderTests.cs)
- [src/UnitTests/ImageLoaders/MzExe/Msvc/RttiScannerTests.cs](src/UnitTests/ImageLoaders/MzExe/Msvc/RttiScannerTests.cs)
- [src/UnitTests/ImageLoaders/MzExe/NeImageLoaderTests.cs](src/UnitTests/ImageLoaders/MzExe/NeImageLoaderTests.cs)
- [src/UnitTests/ImageLoaders/MzExe/PeImageLoaderTests.cs](src/UnitTests/ImageLoaders/MzExe/PeImageLoaderTests.cs)
- [src/UnitTests/ImageLoaders/OdbgScript/OllyLangInterpreterTests.cs](src/UnitTests/ImageLoaders/OdbgScript/OllyLangInterpreterTests.cs)
- [src/UnitTests/ImageLoaders/OdbgScript/OllyScriptHostTests.cs](src/UnitTests/ImageLoaders/OdbgScript/OllyScriptHostTests.cs)
- [src/UnitTests/ImageLoaders/OdbgScript/OllyScriptParserTests.cs](src/UnitTests/ImageLoaders/OdbgScript/OllyScriptParserTests.cs)
- [src/UnitTests/ImageLoaders/WebAssembly/WasmEvaluatorTests.cs](src/UnitTests/ImageLoaders/WebAssembly/WasmEvaluatorTests.cs)
- [src/UnitTests/ImageLoaders/WebAssembly/WasmLoaderTests.cs](src/UnitTests/ImageLoaders/WebAssembly/WasmLoaderTests.cs)
- [src/UnitTests/ImageLoaders/WebAssembly/WasmRewriterTests.cs](src/UnitTests/ImageLoaders/WebAssembly/WasmRewriterTests.cs)
- [src/UnitTests/Mocks/MockFactory.cs](src/UnitTests/Mocks/MockFactory.cs)
- [src/UserInterfaces/WindowsForms/DecompilerUiService.cs](src/UserInterfaces/WindowsForms/DecompilerUiService.cs)
- [src/tests/Core/SudSaveProject.exp](src/tests/Core/SudSaveProject.exp)
- [src/tests/Core/SudWrite.exp](src/tests/Core/SudWrite.exp)
- [subjects/COFF/ns32k/tar.reko/tar.globals.c](subjects/COFF/ns32k/tar.reko/tar.globals.c)
- [subjects/COFF/ns32k/tar.reko/tar.h](subjects/COFF/ns32k/tar.reko/tar.h)
- [subjects/COFF/ns32k/tar.reko/tar_bss_0000.c](subjects/COFF/ns32k/tar.reko/tar_bss_0000.c)
- [subjects/COFF/ns32k/tar.reko/tar_data.c](subjects/COFF/ns32k/tar.reko/tar_data.c)
- [subjects/COFF/ns32k/tar.reko/tar_text.c](subjects/COFF/ns32k/tar.reko/tar_text.c)
- [subjects/Elf/ARM/switch/switch.reko/switch_ctors.c](subjects/Elf/ARM/switch/switch.reko/switch_ctors.c)
- [subjects/wasm/hello.reko/hello_text_0000.asm](subjects/wasm/hello.reko/hello_text_0000.asm)
- [subjects/wasm/hello.reko/hello_text_0001.asm](subjects/wasm/hello.reko/hello_text_0001.asm)
- [subjects/wasm/hello.reko/hello_text_0002.asm](subjects/wasm/hello.reko/hello_text_0002.asm)
- [subjects/wasm/hello.reko/hello_text_0003.asm](subjects/wasm/hello.reko/hello_text_0003.asm)
- [subjects/wasm/hello.reko/hello_text_0004.asm](subjects/wasm/hello.reko/hello_text_0004.asm)
- [subjects/wasm/life.reko/life_text.asm](subjects/wasm/life.reko/life_text.asm)
- [subjects/wasm/nbody.reko/nbody_text.asm](subjects/wasm/nbody.reko/nbody_text.asm)

</details>



This page documents the binary loading subsystem of the Reko decompiler, which is responsible for reading executable files, object files, and other binary formats into memory and preparing them for decompilation. Binary loading is the first phase of the decompilation pipeline, where files are parsed, their format determined, and initial program structures created.

For information about code discovery and scanning (which follows binary loading), see [Code Discovery and Scanning](#2.2).

## Overview

Binary loading in Reko involves reading a binary file, identifying its format, parsing its headers and sections, loading it into memory, and preparing a `Program` object that contains all the necessary information for subsequent decompilation phases. The loader subsystem handles different executable formats (like ELF, PE, NE, MZ), extracts symbols and metadata, builds a memory map, identifies entry points, and sets up the initial program state.

```mermaid
flowchart TD
    subgraph "Binary Loading Phase"
        InputFile["Binary Input File"] --> Loader["Reko.Loading.Loader"]
        Loader --> FormatDetection["Format Detection"]
        FormatDetection --> SpecificLoader["ImageLoader Plugin"]
        SpecificLoader --> HeaderParsing["Header Parsing"]
        HeaderParsing --> SectionLoading["Section/Segment Loading"]
        SectionLoading --> SymbolExtraction["Symbol & Metadata Extraction"]
        SymbolExtraction --> MemoryMapCreation["Memory Map Creation"]
        MemoryMapCreation --> ProgramCreation["Reko.Core.Program"]
    end
    
    ProgramCreation --> Scanning["Scanning Phase"]
```

Sources: [src/Decompiler/Decompiler.cs:101-113](), [src/Decompiler/Loading/Loader.cs:139-168]()

## Loader Architecture

The Reko loader architecture uses a hierarchy of classes to handle different binary formats. The system is designed around a set of interfaces and abstract classes that are implemented by format-specific loaders.

```mermaid
classDiagram
    class ILoader {
        <<interface>>
        +Load(location, loaderName, addrLoad)
    }
    
    class Loader {
        +DefaultToFormat
        +Load(location, loaderName, addrLoad)
        -ParseBinaryImage(location, image, loader, arch, addrLoad)
    }
    
    class ImageLoader {
        <<abstract>>
        #RawImage
    }
    
    class ProgramImageLoader {
        <<abstract>>
        +PreferredBaseAddress
        +LoadProgram(addrLoad, sPlatformOverride)
    }
    
    class ElfImageLoader {
        +LoadProgram(addrLoad, sPlatformOverride)
        +CreateLoader(binaryImage)
    }
    
    class ElfLoader {
        <<abstract>>
        +BinaryImage
        +LoadFileHeader()
        +LoadSegments()
        +LoadSectionHeaders()
    }
    
    class PeImageLoader {
        +LoadExports(rva, size)
        +LoadCoffSymbols(addrLoad)
    }
    
    ILoader <|.. Loader
    ImageLoader <|-- ProgramImageLoader
    ProgramImageLoader <|-- ElfImageLoader
    ProgramImageLoader <|-- NeImageLoader
    ProgramImageLoader <|-- PeImageLoader
    ElfLoader <|-- ElfLoader32
    ElfLoader <|-- ElfLoader64
```

Sources: [src/Decompiler/Loading/Loader.cs:43-168](), [src/ImageLoaders/Elf/ElfImageLoader.cs:36-52](), [src/ImageLoaders/Elf/ElfLoader.cs:40-112](), [src/ImageLoaders/MzExe/PeImageLoader.cs:44-101]()

### Key Components

1.  **`Loader`**: The central class in `Reko.Loading` that orchestrates the loading process, detects file formats, and delegates to specific loaders [src/Decompiler/Loading/Loader.cs:43]().
2.  **`ImageLoader`**: Base class for all image loaders, providing common functionality for loading binaries [src/Core/Loading/ImageLoader.cs]().
3.  **`ProgramImageLoader`**: Extends `ImageLoader` with functionality specific to program files, defining the `LoadProgram` contract [src/ImageLoaders/Elf/ElfImageLoader.cs:36]().
4.  **Format-specific Loaders**: Specialized loaders for different file formats like `ElfImageLoader` [src/ImageLoaders/Elf/ElfImageLoader.cs:36](), `PeImageLoader` [src/ImageLoaders/MzExe/PeImageLoader.cs:44](), and `NeImageLoader` [src/ImageLoaders/MzExe/NeImageLoader.cs:46]().
5.  **`ElfLoader`**: The base class for ELF format loaders, with architecture-specific implementations for 32-bit and 64-bit binaries [src/ImageLoaders/Elf/ElfLoader.cs:40]().

Sources: [src/Decompiler/Loading/Loader.cs:43-168](), [src/ImageLoaders/Elf/ElfLoader.cs:40-112](), [src/ImageLoaders/MzExe/PeImageLoader.cs:44-101]()

## Loading Process

The binary loading process begins when a user selects a file for decompilation.

```mermaid
sequenceDiagram
    participant User
    participant Decompiler as Reko.Decompiler
    participant Loader as Reko.Loading.Loader
    participant ProjectLoader as Reko.Core.Serialization.ProjectLoader
    participant ImageLoader as Format ImageLoader
    participant Program as Reko.Core.Program
    
    User->>Decompiler: Create(filePath, configPath)
    Decompiler->>Loader: Load(imageLocation)
    
    Loader->>ProjectLoader: LoadProject(imageBytes)
    Note over ProjectLoader: Check for <?xml and Reko namespace
    
    alt Is Project File
        ProjectLoader-->>Loader: Return Project
    else Is Binary File
        Loader->>Loader: ParseBinaryImage(...)
        Loader->>ImageLoader: LoadProgram(...)
        ImageLoader->>Program: new Program(memory, arch, platform)
        ImageLoader-->>Loader: Return Program
    end
    
    Loader-->>Decompiler: Return ILoadedImage
```

Sources: [src/Decompiler/Decompiler.cs:84-113](), [src/Decompiler/Loading/Loader.cs:139-168](), [src/Core/Serialization/ProjectLoader.cs:157-171]()

### Initial Format Detection

The `Loader` first attempts to identify if the file is a Reko Project by checking for XML signatures [src/Core/Serialization/ProjectLoader.cs:125-130](). If not, it attempts to find a matching `ImageLoader` plugin based on file signatures. For ELF files, `ElfImageLoader` checks for the magic number `0x7F454C46` [src/ImageLoaders/Elf/ElfImageLoader.cs:134-136](). For PE files, `PeImageLoader` validates the 'PE' signature at the offset specified in the MZ header [src/ImageLoaders/MzExe/PeImageLoader.cs:88-94]().

Sources: [src/Core/Serialization/ProjectLoader.cs:125-130](), [src/ImageLoaders/Elf/ElfImageLoader.cs:134-136](), [src/ImageLoaders/MzExe/PeImageLoader.cs:88-94]()

## Project Serialization (v3/v4/v5)

Reko supports loading saved project files using `ProjectLoader`. This allows resuming analysis without re-parsing the original binary.

*   **Version Detection**: The loader checks the XML namespace to determine the project version (v4 or v5) [src/Core/Serialization/ProjectLoader.cs:144-148]().
*   **Deserialization**: Uses `XmlSerializer` and a visitor pattern (`Deserializer` class) to convert serialized models (`Project_v4`, `Project_v5`) into the runtime `Project` object [src/Core/Serialization/ProjectLoader.cs:157-184]().
*   **Migration**: Older project versions are migrated to the current internal model during the load process [src/Core/Serialization/ProjectLoader.cs:192-195]().

Sources: [src/Core/Serialization/ProjectLoader.cs:144-184]()

## Data Model: Program and Project

The result of the loading process is either a `Program` or a `Project`.

```mermaid
classDiagram
    class Project {
        +Programs: List~Program~
        +Location: ImageLocation
        +FromSingleProgram(program)
    }
    
    class Program {
        +Architecture: IProcessorArchitecture
        +Platform: IPlatform
        +Memory: IMemory
        +SegmentMap: SegmentMap
        +ImageMap: ImageMap
        +EntryPoints: SortedList~Address, ImageSymbol~
        +ImageSymbols: SortedList~Address, ImageSymbol~
        +NeedsScanning: bool
    }
    
    Project "1" *-- "*" Program
    Program "1" *-- "1" SegmentMap
    Program "1" *-- "1" ImageMap
```

### The Program Class
The `Program` class is the central repository for all information about a single binary [src/Core/Program.cs:43-52](). It contains:
*   **`Memory`**: The raw bytes of the loaded image [src/Core/Program.cs:116]().
*   **`SegmentMap`**: Discovered memory segments (e.g., `.text`, `.data`) [src/Core/Program.cs:117]().
*   **`ImageMap`**: Tracks items discovered during scanning [src/Core/Program.cs:176]().
*   **`Architecture`**: The default CPU architecture (e.g., x86, ARM) [src/Core/Program.cs:161-165]().
*   **`Platform`**: The OS environment (e.g., Windows, Linux) [src/Core/Program.cs:171]().

Sources: [src/Core/Program.cs:52-176](), [src/Core/Project.cs]()

## Format-Specific Details

### ELF Loading
`ElfImageLoader` detects the ELF class (32 or 64-bit) and endianness [src/ImageLoaders/Elf/ElfImageLoader.cs:65-72](). It then creates an `ElfLoader32` or `ElfLoader64` to parse program headers and section headers [src/ImageLoaders/Elf/ElfImageLoader.cs:77-78](). It also extracts symbols from `SHT_SYMTAB` and `SHT_DYNSYM` sections [src/ImageLoaders/Elf/ElfLoader.cs:855-866]().

### PE/NE Loading
*   **PE (Portable Executable)**: `PeImageLoader` parses the COFF and Optional headers [src/ImageLoaders/MzExe/PeImageLoader.cs:98-100](). it loads exports [src/ImageLoaders/MzExe/PeImageLoader.cs:111-142]() and COFF symbols [src/ImageLoaders/MzExe/PeImageLoader.cs:174-184]().
*   **NE (New Executable)**: `NeImageLoader` handles 16-bit Windows binaries, parsing the segment table, resource table, and imported names table [src/ImageLoaders/MzExe/NeImageLoader.cs:154-200]().

Sources: [src/ImageLoaders/Elf/ElfImageLoader.cs:62-117](), [src/ImageLoaders/MzExe/PeImageLoader.cs:83-101](), [src/ImageLoaders/MzExe/NeImageLoader.cs:129-200]()

---

# Page: Code Discovery and Scanning

# Code Discovery and Scanning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Core/Collections/EnumerableEx.cs](src/Core/Collections/EnumerableEx.cs)
- [src/Core/EvaluationContext.cs](src/Core/EvaluationContext.cs)
- [src/Core/Expressions/ExpressionReplacer.cs](src/Core/Expressions/ExpressionReplacer.cs)
- [src/Core/Hll/C/SymbolTable.cs](src/Core/Hll/C/SymbolTable.cs)
- [src/Core/Loading/CHeaderLoader.cs](src/Core/Loading/CHeaderLoader.cs)
- [src/Core/Output/MockGenerator.cs](src/Core/Output/MockGenerator.cs)
- [src/Core/ProcessorState.cs](src/Core/ProcessorState.cs)
- [src/Core/Serialization/MemoryMap_v1.cs](src/Core/Serialization/MemoryMap_v1.cs)
- [src/Core/Serialization/SerializedLibrary.cs](src/Core/Serialization/SerializedLibrary.cs)
- [src/Core/Services/ITypeLibraryLoaderService.cs](src/Core/Services/ITypeLibraryLoaderService.cs)
- [src/Core/TypeLibrary.cs](src/Core/TypeLibrary.cs)
- [src/Core/TypeLibraryDeserializer.cs](src/Core/TypeLibraryDeserializer.cs)
- [src/Core/Types/FunctionType.cs](src/Core/Types/FunctionType.cs)
- [src/Decompiler/Analysis/IntraBlockDeadRegisters.cs](src/Decompiler/Analysis/IntraBlockDeadRegisters.cs)
- [src/Decompiler/Analysis/SparseValuePropagation.cs](src/Decompiler/Analysis/SparseValuePropagation.cs)
- [src/Decompiler/Analysis/SsaEvaluationContext.cs](src/Decompiler/Analysis/SsaEvaluationContext.cs)
- [src/Decompiler/Evaluation/Substitutor.cs](src/Decompiler/Evaluation/Substitutor.cs)
- [src/Decompiler/Loading/UnpackingService.cs](src/Decompiler/Loading/UnpackingService.cs)
- [src/Decompiler/Scanning/AbstractProcedureWorker.cs](src/Decompiler/Scanning/AbstractProcedureWorker.cs)
- [src/Decompiler/Scanning/AbstractScanner.cs](src/Decompiler/Scanning/AbstractScanner.cs)
- [src/Decompiler/Scanning/Backwalker.cs](src/Decompiler/Scanning/Backwalker.cs)
- [src/Decompiler/Scanning/BackwardSlicer.cs](src/Decompiler/Scanning/BackwardSlicer.cs)
- [src/Decompiler/Scanning/BackwardSlicerHost.cs](src/Decompiler/Scanning/BackwardSlicerHost.cs)
- [src/Decompiler/Scanning/BlockCloner.cs](src/Decompiler/Scanning/BlockCloner.cs)
- [src/Decompiler/Scanning/BlockWorker.cs](src/Decompiler/Scanning/BlockWorker.cs)
- [src/Decompiler/Scanning/BlockWorkitem.cs](src/Decompiler/Scanning/BlockWorkitem.cs)
- [src/Decompiler/Scanning/Chunk.cs](src/Decompiler/Scanning/Chunk.cs)
- [src/Decompiler/Scanning/ChunkEnumerator.cs](src/Decompiler/Scanning/ChunkEnumerator.cs)
- [src/Decompiler/Scanning/ChunkWorker.cs](src/Decompiler/Scanning/ChunkWorker.cs)
- [src/Decompiler/Scanning/DataScanner.cs](src/Decompiler/Scanning/DataScanner.cs)
- [src/Decompiler/Scanning/GlobalDataWorkItem.cs](src/Decompiler/Scanning/GlobalDataWorkItem.cs)
- [src/Decompiler/Scanning/HeuristicDisassembler.cs](src/Decompiler/Scanning/HeuristicDisassembler.cs)
- [src/Decompiler/Scanning/HeuristicScanner.cs](src/Decompiler/Scanning/HeuristicScanner.cs)
- [src/Decompiler/Scanning/IdentifierRelocator.cs](src/Decompiler/Scanning/IdentifierRelocator.cs)
- [src/Decompiler/Scanning/ProcedureDetector.cs](src/Decompiler/Scanning/ProcedureDetector.cs)
- [src/Decompiler/Scanning/ProcedureGraphBuilder.cs](src/Decompiler/Scanning/ProcedureGraphBuilder.cs)
- [src/Decompiler/Scanning/ProcedureWorker.cs](src/Decompiler/Scanning/ProcedureWorker.cs)
- [src/Decompiler/Scanning/PromoteBlockWorkItem.cs](src/Decompiler/Scanning/PromoteBlockWorkItem.cs)
- [src/Decompiler/Scanning/RecursiveScanner.cs](src/Decompiler/Scanning/RecursiveScanner.cs)
- [src/Decompiler/Scanning/RtlBlock.cs](src/Decompiler/Scanning/RtlBlock.cs)
- [src/Decompiler/Scanning/ScanResults.cs](src/Decompiler/Scanning/ScanResults.cs)
- [src/Decompiler/Scanning/ScanResultsV2.cs](src/Decompiler/Scanning/ScanResultsV2.cs)
- [src/Decompiler/Scanning/Scanner.cs](src/Decompiler/Scanning/Scanner.cs)
- [src/Decompiler/Scanning/Scanner2.cs](src/Decompiler/Scanning/Scanner2.cs)
- [src/Decompiler/Scanning/ScannerBase.cs](src/Decompiler/Scanning/ScannerBase.cs)
- [src/Decompiler/Scanning/ScannerInLinq.cs](src/Decompiler/Scanning/ScannerInLinq.cs)
- [src/Decompiler/Scanning/ShingleScanner.cs](src/Decompiler/Scanning/ShingleScanner.cs)
- [src/Decompiler/Scanning/ShingledScanner.cs](src/Decompiler/Scanning/ShingledScanner.cs)
- [src/Decompiler/Scanning/ValueSet.cs](src/Decompiler/Scanning/ValueSet.cs)
- [src/Decompiler/Scanning/ValueSetEvaluator.cs](src/Decompiler/Scanning/ValueSetEvaluator.cs)
- [src/Decompiler/Scanning/VarargsFormatScanner.cs](src/Decompiler/Scanning/VarargsFormatScanner.cs)
- [src/Decompiler/Scanning/VectorBuilder.cs](src/Decompiler/Scanning/VectorBuilder.cs)
- [src/Environments/Cpm/cpm_map.xml](src/Environments/Cpm/cpm_map.xml)
- [src/Environments/NeoGeo/NeoGeoPocket.xml](src/Environments/NeoGeo/NeoGeoPocket.xml)
- [src/Environments/SegaGenesis/SegaGenesis.xml](src/Environments/SegaGenesis/SegaGenesis.xml)
- [src/Environments/Trs80/Trs80Rom.xml](src/Environments/Trs80/Trs80Rom.xml)
- [src/Environments/Wii/Wii.xml](src/Environments/Wii/Wii.xml)
- [src/UnitTests/Core/Loading/CHeaderLoaderTests.cs](src/UnitTests/Core/Loading/CHeaderLoaderTests.cs)
- [src/UnitTests/Core/Output/MockGeneratorTests.cs](src/UnitTests/Core/Output/MockGeneratorTests.cs)
- [src/UnitTests/Core/TypeLibraryDeserializerTests.cs](src/UnitTests/Core/TypeLibraryDeserializerTests.cs)
- [src/UnitTests/Decompiler/Analysis/SparseValuePropagationTests.cs](src/UnitTests/Decompiler/Analysis/SparseValuePropagationTests.cs)
- [src/UnitTests/Decompiler/Scanning/AbstractScannerTests.cs](src/UnitTests/Decompiler/Scanning/AbstractScannerTests.cs)
- [src/UnitTests/Decompiler/Scanning/BackwardSlicerTests.cs](src/UnitTests/Decompiler/Scanning/BackwardSlicerTests.cs)
- [src/UnitTests/Decompiler/Scanning/ChunkEnumeratorTests.cs](src/UnitTests/Decompiler/Scanning/ChunkEnumeratorTests.cs)
- [src/UnitTests/Decompiler/Scanning/ProcedureGraphBuilderTests.cs](src/UnitTests/Decompiler/Scanning/ProcedureGraphBuilderTests.cs)
- [src/UnitTests/Decompiler/Scanning/RecursiveScannerTests.cs](src/UnitTests/Decompiler/Scanning/RecursiveScannerTests.cs)
- [src/UnitTests/Decompiler/Scanning/ScannerInLinqTests.cs](src/UnitTests/Decompiler/Scanning/ScannerInLinqTests.cs)
- [src/UnitTests/Decompiler/Scanning/ShingleScannerTests.cs](src/UnitTests/Decompiler/Scanning/ShingleScannerTests.cs)
- [src/UnitTests/Decompiler/Scanning/ShingledScannerTests.cs](src/UnitTests/Decompiler/Scanning/ShingledScannerTests.cs)
- [src/UnitTests/Environments/SegaGenesis/RomLoaderTests.cs](src/UnitTests/Environments/SegaGenesis/RomLoaderTests.cs)
- [subjects/Elf/RiscV/ipcalc/ipcalc_plt.dis](subjects/Elf/RiscV/ipcalc/ipcalc_plt.dis)

</details>



This document describes how Reko discovers and extracts code from binary files, distinguishing it from data and organizing it into procedures. Code discovery is one of the first critical phases in the decompilation pipeline, where Reko analyzes raw binary content to identify executable instructions, control flow, and procedure boundaries.

For information about how Reko loads binary files before scanning, see [Binary Loading](). For details on how Reko analyzes the discovered code, see [Data Flow Analysis]().

## Overview of the Code Discovery Process

The code discovery and scanning process in Reko follows several key steps:

1.  **Initial Scanning**: Starts from known entry points and recursively traverses executable regions.
2.  **Instruction Disassembly**: Disassembles instructions and tracks control flow.
3.  **Code Identification**: Distinguishes code from data using various techniques.
4.  **Block Formation**: Groups instructions into basic blocks.
5.  **Procedure Detection**: Identifies procedure boundaries.
6.  **Jump Table Analysis**: Detects and resolves indirect jumps and calls.

The scanning subsystem uses multiple complementary techniques to maximize code discovery, even in challenging cases where code and data are intermixed or where obscure control flow exists.

### Code Discovery Flow

The following diagram maps the natural language concepts of scanning to the specific code entities responsible for them.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Discovery["Initial Discovery"]
        Recursive["Recursive Traversal"]
        Shingled["Exhaustive Search"]
        Heuristic["Pattern Matching"]
        Resolution["Indirect Flow Resolution"]
    end

    subgraph "Code Entity Space"
        Scanner["Scanner.cs"]
        BlockWorkitem["BlockWorkitem.cs"]
        ShingledScanner["ShingledScanner.cs"]
        HeuristicScanner["HeuristicScanner.cs"]
        BackwardSlicer["BackwardSlicer.cs"]
    end

    Discovery --- Scanner
    Recursive --- BlockWorkitem
    Shingled --- ShingledScanner
    Heuristic --- HeuristicScanner
    Resolution --- BackwardSlicer
```

Sources:
- [src/Decompiler/Scanning/Scanner.cs:44-56]()
- [src/Decompiler/Scanning/ShingledScanner.cs:36-46]()
- [src/Decompiler/Scanning/ProcedureDetector.cs:34-42]()
- [src/Decompiler/Scanning/BackwardSlicer.cs:42-57]()

## Core Scanning Process

The primary scanner implementation in Reko is responsible for discovering code by recursively traversing the executable from known entry points. It builds up a program representation consisting of procedures, basic blocks, and control flow relationships.

### Scanner and Work Items

The main `Scanner` class coordinates the scanning process using a priority queue of `WorkItem` objects. Each work item represents a unit of work to be processed, such as a block to disassemble or a procedure to analyze.

```mermaid
classDiagram
    class Scanner {
        -PriorityQueue~WorkItem~ procQueue
        +EnqueueJumpTarget()
        +EnqueueProcedure()
        +ProcessQueue()
    }
    
    class WorkItem {
        +Address Address
        +Process()*
    }
    
    class BlockWorkitem {
        -Block? blockCur
        -ProcessorState state
        +Process()
        +ProcessRtlCluster()
    }
    
    class ProcedureWorkItem {
        +Process()
    }
    
    WorkItem <|-- BlockWorkitem
    WorkItem <|-- ProcedureWorkItem
    Scanner o-- WorkItem : manages
    BlockWorkitem --> ProcessorState : updates
```

The `Scanner` class manages:
1.  A priority queue of work items with specific priorities for entry points, jump targets, and global data [src/Decompiler/Scanning/Scanner.cs:58-62]().
2.  A map of memory regions to detected blocks via a `BTreeDictionary<Address, BlockRange>` [src/Decompiler/Scanning/Scanner.cs:75]().
3.  State tracking for visited procedures and symbols [src/Decompiler/Scanning/Scanner.cs:78-83]().

The `BlockWorkitem` class is the workhorse that processes a basic block. It disassembles and rewrites instructions linearly until it reaches a branch or a terminating call [src/Decompiler/Scanning/BlockWorkitem.cs:42-48](). It uses an `ExpressionSimplifier` to evaluate instruction effects during the scan [src/Decompiler/Scanning/BlockWorkitem.cs:91-94]().

Sources:
- [src/Decompiler/Scanning/Scanner.cs:52-117]()
- [src/Decompiler/Scanning/BlockWorkitem.cs:49-104]()
- [src/Decompiler/Scanning/BlockWorkitem.cs:113-155]()

### Instruction Processing and Control Flow Analysis

When a `BlockWorkitem` processes a block, it handles different types of instructions through the `RtlInstructionVisitor<bool>` interface [src/Decompiler/Scanning/BlockWorkitem.cs:49]().

1.  **Linear instructions**: RTL assignments are added to the instruction list of the basic block [src/Decompiler/Scanning/BlockWorkitem.cs:107-111]().
2.  **Conditional branches**: The scanner identifies fall-through and target addresses, creating edges in the control flow graph [src/Decompiler/Scanning/BlockWorkitem.cs:141-152]().
3.  **Direct calls**: Identifies target procedures and captures return characteristics to determine if scanning should terminate [src/Decompiler/Scanning/BlockWorkitem.cs:47]().
4.  **Indirect jumps/calls**: Triggers advanced analysis (Backward Slicing) to resolve possible targets.

Sources:
- [src/Decompiler/Scanning/BlockWorkitem.cs:113-155]()
- [src/Decompiler/Scanning/BlockWorkitem.cs:157-172]()

## Advanced Scanning Techniques

While recursive traversal works well for straightforward code, Reko employs several advanced techniques to handle challenging cases.

### Shingled Scanning

The `ShingledScanner` addresses the problem of overlapping instructions in variable-length instruction architectures (like x86). It disassembles all possible instruction locations and discards sequences that result in transitive conflicts [src/Decompiler/Scanning/ShingledScanner.cs:36-40]().

The process involves:
1.  **ScanRange**: Disassembling every byte of a range and marking locations as `MaybeCode` or `Data` [src/Decompiler/Scanning/ShingledScanner.cs:164-180]().
2.  **Conflict Resolution**: Identifying overlapping instructions that cannot both exist in a valid execution path.
3.  **Speculation**: Returning a list of addresses to probable functions based on call destinations [src/Decompiler/Scanning/ShingledScanner.cs:88-92]().

Sources:
- [src/Decompiler/Scanning/ShingledScanner.cs:46-51]()
- [src/Decompiler/Scanning/ShingledScanner.cs:92-104]()
- [src/Decompiler/Scanning/ShingledScanner.cs:146-162]()

### Heuristic Scanner

The `HeuristicScanner` searches address ranges for code sequences that represent valid procedures based on architecture-specific byte patterns [src/Decompiler/Scanning/HeuristicScanner.cs:37-42](). It is primarily used to fill "gaps" in the image map that have not been identified as code or data [src/Decompiler/Scanning/HeuristicScanner.cs:124-130]().

It looks for:
1.  **Procedure Prologues**: Uses an `AhoCorasickSearch` to find byte patterns defined in the platform's heuristics [src/Decompiler/Scanning/HeuristicScanner.cs:158-175]().
2.  **Call Opcodes**: Searches for instructions that perform calls to known procedure addresses [src/Decompiler/Scanning/HeuristicScanner.cs:177-187]().

Sources:
- [src/Decompiler/Scanning/HeuristicScanner.cs:67-78]()
- [src/Decompiler/Scanning/HeuristicScanner.cs:129-134]()

### Procedure Detection

The `ProcedureDetector` uses an interprocedural control flow graph (ICFG) to detect procedure starts [src/Decompiler/Scanning/ProcedureDetector.cs:34-37]().

```mermaid
flowchart TD
    subgraph "ProcedureDetector.DetectProcedures"
        Pre["PreprocessIcfg()"]
        Find["FindClusters()"]
        Build["BuildProcedures()"]
    end
    
    Pre -->|"Remove edges to known procs"| Find
    Find -->|"Group related RtlBlocks"| Build
    Build -->|"Create RtlProcedure objects"| Result["List of RtlProcedure"]
```

A `Cluster` is a proto-procedure consisting of a set of entries and blocks [src/Decompiler/Scanning/ProcedureDetector.cs:130-131](). The detector refines these clusters into `RtlProcedure` objects ready for data flow analysis [src/Decompiler/Scanning/ProcedureDetector.cs:91-93]().

Sources:
- [src/Decompiler/Scanning/ProcedureDetector.cs:42-67]()
- [src/Decompiler/Scanning/ProcedureDetector.cs:96-101]()
- [src/Decompiler/Scanning/ProcedureDetector.cs:130-155]()

## Jump and Call Table Analysis

Resolving indirect control flow is handled by the `BackwardSlicer`, which traces a backward slice in a control flow graph to discover the entries of an indirect call or jump [src/Decompiler/Scanning/BackwardSlicer.cs:42-46]().

### Backward Slicing for Jump Tables

The strategy involves:
1.  Starting at the indirect jump and identifying live registers [src/Decompiler/Scanning/BackwardSlicer.cs:48-49]().
2.  Stepping backward through statements to see how registers are computed [src/Decompiler/Scanning/BackwardSlicer.cs:49-51]().
3.  Building a `JumpTableFormat` expression and determining the `JumpTableIndexInterval` [src/Decompiler/Scanning/BackwardSlicer.cs:51-55]().

The `DiscoverTableExtent` method orchestrates this by using a `SliceState` to track live expressions and potential table structures [src/Decompiler/Scanning/BackwardSlicer.cs:134-142]().

Sources:
- [src/Decompiler/Scanning/BackwardSlicer.cs:57-90]()
- [src/Decompiler/Scanning/BackwardSlicer.cs:134-162]()

## Integration and Results

The results of the scanning phase are encapsulated in the `ScanResults` class, which contains the accumulated knowledge including the ICFG, discovered procedures, and identified padding [src/Decompiler/Scanning/ScanResults.cs:37-42]().

| Property | Description |
| :--- | :--- |
| `ICFG` | Interprocedural control flow graph [src/Decompiler/Scanning/ScanResults.cs:65](). |
| `Procedures` | List of `RtlProcedure` objects identified [src/Decompiler/Scanning/ScanResults.cs:97](). |
| `IndirectJumps` | Addresses of identified indirect jumps [src/Decompiler/Scanning/ScanResults.cs:130](). |
| `FlatInstructions` | All instructions grouped by architecture and address [src/Decompiler/Scanning/ScanResults.cs:104](). |

Sources:
- [src/Decompiler/Scanning/ScanResults.cs:46-57]()
- [src/Decompiler/Scanning/Scanner.cs:122-128]()
- [src/Decompiler/Scanning/ScannerInLinq.cs:77-132]()

---

# Page: Data Flow Analysis

# Data Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Arch/Loongson/LoongArchRewriter.Alu.cs](src/Arch/Loongson/LoongArchRewriter.Alu.cs)
- [src/Arch/Loongson/LoongArchRewriter.Fpu.cs](src/Arch/Loongson/LoongArchRewriter.Fpu.cs)
- [src/Core/Rtl/RtlAssignment.cs](src/Core/Rtl/RtlAssignment.cs)
- [src/Core/Rtl/RtlBranch.cs](src/Core/Rtl/RtlBranch.cs)
- [src/Core/Rtl/RtlCall.cs](src/Core/Rtl/RtlCall.cs)
- [src/Core/Rtl/RtlEmitter.cs](src/Core/Rtl/RtlEmitter.cs)
- [src/Core/Rtl/RtlGoto.cs](src/Core/Rtl/RtlGoto.cs)
- [src/Core/Rtl/RtlIf.cs](src/Core/Rtl/RtlIf.cs)
- [src/Core/Rtl/RtlInstruction.cs](src/Core/Rtl/RtlInstruction.cs)
- [src/Core/Rtl/RtlInstructionMatcher.cs](src/Core/Rtl/RtlInstructionMatcher.cs)
- [src/Core/Rtl/RtlInstructionVisitor.cs](src/Core/Rtl/RtlInstructionVisitor.cs)
- [src/Core/Rtl/RtlInvalid.cs](src/Core/Rtl/RtlInvalid.cs)
- [src/Core/Rtl/RtlLocation.cs](src/Core/Rtl/RtlLocation.cs)
- [src/Core/Rtl/RtlMicroGoto.cs](src/Core/Rtl/RtlMicroGoto.cs)
- [src/Core/Rtl/RtlNop.cs](src/Core/Rtl/RtlNop.cs)
- [src/Core/Rtl/RtlReturn.cs](src/Core/Rtl/RtlReturn.cs)
- [src/Core/Rtl/RtlSideEffect.cs](src/Core/Rtl/RtlSideEffect.cs)
- [src/Core/Rtl/RtlSwitch.cs](src/Core/Rtl/RtlSwitch.cs)
- [src/Core/Serialization/TypeReference_v1.cs](src/Core/Serialization/TypeReference_v1.cs)
- [src/Core/Storage.cs](src/Core/Storage.cs)
- [src/Decompiler/Analysis/CallApplicationBuilder.cs](src/Decompiler/Analysis/CallApplicationBuilder.cs)
- [src/Decompiler/Analysis/CallRewriter.cs](src/Decompiler/Analysis/CallRewriter.cs)
- [src/Decompiler/Analysis/Coalescer.cs](src/Decompiler/Analysis/Coalescer.cs)
- [src/Decompiler/Analysis/ConditionCodeEliminator.cs](src/Decompiler/Analysis/ConditionCodeEliminator.cs)
- [src/Decompiler/Analysis/DataFlow.cs](src/Decompiler/Analysis/DataFlow.cs)
- [src/Decompiler/Analysis/DataFlowAnalysis.cs](src/Decompiler/Analysis/DataFlowAnalysis.cs)
- [src/Decompiler/Analysis/DeadCode.cs](src/Decompiler/Analysis/DeadCode.cs)
- [src/Decompiler/Analysis/EscapedFrameIntervalsFinder.cs](src/Decompiler/Analysis/EscapedFrameIntervalsFinder.cs)
- [src/Decompiler/Analysis/IdentifierReplacer.cs](src/Decompiler/Analysis/IdentifierReplacer.cs)
- [src/Decompiler/Analysis/IndirectCallRewriter.cs](src/Decompiler/Analysis/IndirectCallRewriter.cs)
- [src/Decompiler/Analysis/Interference.cs](src/Decompiler/Analysis/Interference.cs)
- [src/Decompiler/Analysis/LinearInductionVariableFinder.cs](src/Decompiler/Analysis/LinearInductionVariableFinder.cs)
- [src/Decompiler/Analysis/LiveCopyInserter.cs](src/Decompiler/Analysis/LiveCopyInserter.cs)
- [src/Decompiler/Analysis/LongAddRewriter.cs](src/Decompiler/Analysis/LongAddRewriter.cs)
- [src/Decompiler/Analysis/ProcedureFlow.cs](src/Decompiler/Analysis/ProcedureFlow.cs)
- [src/Decompiler/Analysis/ProcedureGraph.cs](src/Decompiler/Analysis/ProcedureGraph.cs)
- [src/Decompiler/Analysis/ProjectionPropagator.cs](src/Decompiler/Analysis/ProjectionPropagator.cs)
- [src/Decompiler/Analysis/SegmentedAccessClassifier.cs](src/Decompiler/Analysis/SegmentedAccessClassifier.cs)
- [src/Decompiler/Analysis/SequenceIdentifierGenerator.cs](src/Decompiler/Analysis/SequenceIdentifierGenerator.cs)
- [src/Decompiler/Analysis/SsaLiveness.cs](src/Decompiler/Analysis/SsaLiveness.cs)
- [src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs](src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs)
- [src/Decompiler/Analysis/SsaTransform.cs](src/Decompiler/Analysis/SsaTransform.cs)
- [src/Decompiler/Analysis/StrengthReduction.cs](src/Decompiler/Analysis/StrengthReduction.cs)
- [src/Decompiler/Analysis/TrashedRegisterFinder.cs](src/Decompiler/Analysis/TrashedRegisterFinder.cs)
- [src/Decompiler/Analysis/UnusedOutValuesRemover.cs](src/Decompiler/Analysis/UnusedOutValuesRemover.cs)
- [src/Decompiler/Analysis/UsedRegisterFinder.cs](src/Decompiler/Analysis/UsedRegisterFinder.cs)
- [src/Decompiler/Analysis/ValuePropagator.cs](src/Decompiler/Analysis/ValuePropagator.cs)
- [src/Decompiler/Analysis/Web.cs](src/Decompiler/Analysis/Web.cs)
- [src/Decompiler/Analysis/WebBuilder.cs](src/Decompiler/Analysis/WebBuilder.cs)
- [src/Decompiler/Evaluation/ExpressionSimplifier.Application.cs](src/Decompiler/Evaluation/ExpressionSimplifier.Application.cs)
- [src/Decompiler/Evaluation/ExpressionSimplifier.BinaryExpression.cs](src/Decompiler/Evaluation/ExpressionSimplifier.BinaryExpression.cs)
- [src/Decompiler/Evaluation/ExpressionSimplifier.MkSequence.cs](src/Decompiler/Evaluation/ExpressionSimplifier.MkSequence.cs)
- [src/Decompiler/Evaluation/ExpressionSimplifier.PhiFunction.cs](src/Decompiler/Evaluation/ExpressionSimplifier.PhiFunction.cs)
- [src/Decompiler/Evaluation/ExpressionSimplifier.Slice.cs](src/Decompiler/Evaluation/ExpressionSimplifier.Slice.cs)
- [src/Decompiler/Evaluation/ExpressionSimplifier.UnaryExpression.cs](src/Decompiler/Evaluation/ExpressionSimplifier.UnaryExpression.cs)
- [src/Decompiler/Evaluation/ExpressionSimplifier.cs](src/Decompiler/Evaluation/ExpressionSimplifier.cs)
- [src/Decompiler/Scanning/BlockConstantPropagator.cs](src/Decompiler/Scanning/BlockConstantPropagator.cs)
- [src/UnitTests/Arch/Loongson/LoongArchRewriterTests.cs](src/UnitTests/Arch/Loongson/LoongArchRewriterTests.cs)
- [src/UnitTests/Core/StorageTests.cs](src/UnitTests/Core/StorageTests.cs)
- [src/UnitTests/Decompiler/Analysis/ConditionCodeEliminatorTests.cs](src/UnitTests/Decompiler/Analysis/ConditionCodeEliminatorTests.cs)
- [src/UnitTests/Decompiler/Analysis/LongAddRewriterTests.cs](src/UnitTests/Decompiler/Analysis/LongAddRewriterTests.cs)
- [src/UnitTests/Decompiler/Evaluation/ExpressionSimplifierTests.cs](src/UnitTests/Decompiler/Evaluation/ExpressionSimplifierTests.cs)
- [src/tests/Analysis/CceAsciiHex.exp](src/tests/Analysis/CceAsciiHex.exp)
- [src/tests/Analysis/CceCmpMock.exp](src/tests/Analysis/CceCmpMock.exp)
- [src/tests/Analysis/CceFrame32.exp](src/tests/Analysis/CceFrame32.exp)
- [src/tests/Analysis/CceWhileLoop.exp](src/tests/Analysis/CceWhileLoop.exp)
- [src/tests/Analysis/Coa3Converge.exp](src/tests/Analysis/Coa3Converge.exp)
- [src/tests/Analysis/CoaAsciiHex.exp](src/tests/Analysis/CoaAsciiHex.exp)
- [src/tests/Analysis/CoaConditionals.exp](src/tests/Analysis/CoaConditionals.exp)
- [src/tests/Analysis/CoaDataConstraint.exp](src/tests/Analysis/CoaDataConstraint.exp)
- [src/tests/Analysis/CoaMemoryTest.exp](src/tests/Analysis/CoaMemoryTest.exp)
- [src/tests/Analysis/CoaReg00002.exp](src/tests/Analysis/CoaReg00002.exp)
- [src/tests/Analysis/CoaSideEffectCalls.exp](src/tests/Analysis/CoaSideEffectCalls.exp)
- [src/tests/Analysis/CoaSmallLoop.exp](src/tests/Analysis/CoaSmallLoop.exp)
- [src/tests/Analysis/CoaWhileGoto.exp](src/tests/Analysis/CoaWhileGoto.exp)
- [src/tests/Analysis/CrwAsciiHex.exp](src/tests/Analysis/CrwAsciiHex.exp)
- [src/tests/Analysis/CrwLeakyLiveness.exp](src/tests/Analysis/CrwLeakyLiveness.exp)
- [src/tests/Analysis/CrwMutual.exp](src/tests/Analysis/CrwMutual.exp)
- [src/tests/Analysis/CrwParameters.exp](src/tests/Analysis/CrwParameters.exp)
- [src/tests/Analysis/Dead3Converge.exp](src/tests/Analysis/Dead3Converge.exp)
- [src/tests/Analysis/DeadCmpMock.exp](src/tests/Analysis/DeadCmpMock.exp)
- [src/tests/Analysis/DfaAsciiHex.exp](src/tests/Analysis/DfaAsciiHex.exp)
- [src/tests/Analysis/DfaMutualTest.exp](src/tests/Analysis/DfaMutualTest.exp)
- [src/tests/Analysis/IcrwInvalidArguments.exp](src/tests/Analysis/IcrwInvalidArguments.exp)
- [src/tests/Analysis/IcrwNoArguments.exp](src/tests/Analysis/IcrwNoArguments.exp)
- [src/tests/Analysis/IcrwOneArgument.exp](src/tests/Analysis/IcrwOneArgument.exp)
- [src/tests/Analysis/IcrwOneArgumentNoFuncs.exp](src/tests/Analysis/IcrwOneArgumentNoFuncs.exp)
- [src/tests/Analysis/IcrwOneArgumentPassEcx.exp](src/tests/Analysis/IcrwOneArgumentPassEcx.exp)
- [src/tests/Analysis/IcrwTwoArguments.exp](src/tests/Analysis/IcrwTwoArguments.exp)
- [src/tests/Analysis/IcrwTwoArgumentsNoFuncs.exp](src/tests/Analysis/IcrwTwoArgumentsNoFuncs.exp)
- [src/tests/Analysis/SltManyIncrements.exp](src/tests/Analysis/SltManyIncrements.exp)
- [src/tests/Analysis/SltWhileGoto.exp](src/tests/Analysis/SltWhileGoto.exp)
- [src/tests/Analysis/WebNestedRepeats.exp](src/tests/Analysis/WebNestedRepeats.exp)
- [src/tests/Analysis/WebWhileLoop.exp](src/tests/Analysis/WebWhileLoop.exp)
- [src/tests/Structure/CccAsciiHex.exp](src/tests/Structure/CccAsciiHex.exp)

</details>



## Purpose and Scope

Data Flow Analysis is a critical phase in the Reko decompilation pipeline that discovers how data moves through a program to understand its behavior. This phase serves as the bridge between the initial scanning of the binary code and the later stages of type reconstruction and control flow structuring.

The primary goals of data flow analysis in Reko are:

1. Discovering register linkage between procedures (which registers are used by called procedures and which modified registers are used by calling procedures) [src/Decompiler/Analysis/DataFlowAnalysis.cs:40-46]().
2. Transforming procedures into Static Single Assignment (SSA) form [src/Decompiler/Analysis/SsaTransform.cs:42-43]().
3. Building complex expression trees from simple machine instructions [src/Decompiler/Analysis/DataFlowAnalysis.cs:122-123]().
4. Eliminating artifacts of the machine-level representation, such as condition codes and flag registers [src/Decompiler/Analysis/ConditionCodeEliminator.cs:40-41]().

For information about the scanning phase that precedes this, see [Code Discovery and Scanning](#2.2). For information about the type analysis that follows, see [Type Analysis and Reconstruction](#2.4).

## Overview of Data Flow Analysis Pipeline

Data flow analysis in Reko follows a structured pipeline, as illustrated in the diagram below:

Title: Data Flow Analysis Pipeline
```mermaid
flowchart TD
    subgraph "DataFlowAnalysis Pipeline"
        direction TB
        A["UntangleProcedures()"] --> B["BuildExpressionTrees()"]
        
        subgraph "1. Untangle Procedures"
            direction TB
            A1["SsaTransform"] --> A2["UsedRegisterFinder"]
            A2 --> A3["UnusedOutValuesRemover"]
            A3 --> A4["CallRewriter"]
        end
        
        subgraph "2. Build Expression Trees"
            direction TB
            B1["ValuePropagator"] --> B2["DeadCode Elimination"]
            B2 --> B3["Coalescer"]
            B3 --> B4["ConditionCodeEliminator"]
            B4 --> B5["LongAddRewriter"]
            B5 --> B6["LinearInductionVariableFinder"]
            B6 --> B7["WebBuilder"]
            B7 --> B8["UnSsaTransform"]
        end

        A --- A1
        B --- B1
    end
```
Sources: [src/Decompiler/Analysis/DataFlowAnalysis.cs:117-123](), [src/Decompiler/Analysis/DataFlowAnalysis.cs:129-177]()

## Untangling Procedures

The first major phase of data flow analysis in Reko is "untangling procedures." This process separates procedures from each other by analyzing their interactions and establishing clear interfaces between them [src/Decompiler/Analysis/DataFlowAnalysis.cs:40-46]().

### Static Single Assignment (SSA) Form

A critical step in untangling procedures is transforming them into Static Single Assignment (SSA) form. In SSA form, each variable is assigned exactly once, which simplifies many analyses.

Title: SSA Transformation Entities
```mermaid
classDiagram
    class SsaTransform {
        +Transform() SsaState
        -ProcessIncompletePhis()
        -RemoveRedundantPhis()
    }
    
    class SsaState {
        +Procedure Procedure
        +SsaIdentifierCollection Identifiers
    }
    
    class SsaIdentifier {
        +Identifier Identifier
        +HashSet~Statement~ Uses
        +Statement DefStatement
    }
    
    SsaTransform --> SsaState : produces
    SsaState --> SsaIdentifier : contains
```
Sources: [src/Decompiler/Analysis/SsaTransform.cs:55-110](), [src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs:43-92]()

The SSA transformation algorithm in Reko is based on "Simple and Efficient Construction of Static Single Assignment Form" by Braun et al. [src/Decompiler/Analysis/SsaTransform.cs:45-49](). It has been augmented with storage alias analysis [src/Decompiler/Analysis/SsaTransform.cs:50]().

Key steps in the SSA transformation process:
1. Visit blocks in Reverse Post-Order (RPO) [src/Decompiler/Analysis/SsaTransform.cs:147-148]().
2. For each statement, the instruction is transformed using the `InstructionTransformer` pattern [src/Decompiler/Analysis/SsaTransform.cs:160]().
3. Phi functions are inserted to handle merging values from different control flow paths [src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs:113-124]().
4. Redundant phis are removed to simplify the graph [src/Decompiler/Analysis/SsaTransform.cs:228]().

### Trashed Register Analysis

The `TrashedRegisterFinder` determines which registers are "trashed" (modified without being preserved) during procedure calls [src/Decompiler/Analysis/TrashedRegisterFinder.cs:42-45](). It handles recursive and mutually recursive functions by assuming stack pointer balance at exit blocks [src/Decompiler/Analysis/TrashedRegisterFinder.cs:108-113]().

Sources: [src/Decompiler/Analysis/TrashedRegisterFinder.cs:69-97](), [src/Decompiler/Analysis/TrashedRegisterFinder.cs:114-164]()

### Detecting Live-Out Values

Reko identifies which values are "live-out" - that is, which register values are potentially used after a procedure returns. The `UsedRegisterFinder` analyzes which identifiers are live-in to a procedure and records the "width" of registers actually used [src/Decompiler/Analysis/UsedRegisterFinder.cs:39-45]().

Sources: [src/Decompiler/Analysis/UsedRegisterFinder.cs:46-80](), [src/Decompiler/Analysis/UsedRegisterFinder.cs:93-121]()

### Removing Unused Out Values

The `UnusedOutValuesRemover` determines which out parameters are not actually used and removes them from both the procedure itself and its callers [src/Decompiler/Analysis/UnusedOutValuesRemover.cs:40-43]().

Sources: [src/Decompiler/Analysis/UnusedOutValuesRemover.cs:69-85](), [src/Decompiler/Analysis/UnusedOutValuesRemover.cs:90-121]()

### Rewriting Procedure Calls

The `CallRewriter` transforms `CallInstruction` objects into `Application` objects with appropriate parameter lists based on the discovered signatures [src/Decompiler/Analysis/CallRewriter.cs:35-39]().

Title: Call Rewriting Logic
```mermaid
flowchart TD
    A["CallRewriter.Rewrite"] --> B["EnsureSignature"]
    B --> C["MakeSignature"]
    C --> D["CallingConventionMatcher.DetermineCallingConvention"]
    A --> E["RewriteCalls"]
    E --> F["Rewrite to Application"]
```
Sources: [src/Decompiler/Analysis/CallRewriter.cs:85-109](), [src/Decompiler/Analysis/CallRewriter.cs:116-156]()

## Building Expression Trees

After untangling procedures, Reko builds complex expression trees from simple machine instructions.

### Value Propagation and Expression Simplification

`ValuePropagator` replaces occurrences of expressions with simpler expressions, folds constants, and flushes out dead expressions [src/Decompiler/Analysis/ValuePropagator.cs:37-46](). It uses `ExpressionSimplifier` to partially evaluate expressions using an `EvaluationContext` [src/Decompiler/Evaluation/ExpressionSimplifier.cs:32-35]().

The `ExpressionSimplifier` applies various rules, such as:
- `ConstConstBin_Rule`: Simplifies binary operations between two constants [src/Decompiler/Evaluation/ExpressionSimplifier.cs:42]().
- `BinOpWithSelf_Rule`: Simplifies operations like `x ^ x` to `0` [src/Decompiler/Evaluation/ExpressionSimplifier.cs:53]().
- `DistributedSliceRule`: Distributes slices over sequences [src/Decompiler/Evaluation/ExpressionSimplifier.cs:58]().

Sources: [src/Decompiler/Analysis/ValuePropagator.cs:70-75](), [src/Decompiler/Evaluation/ExpressionSimplifier.cs:96-108]()

### Condition Code Elimination

The `ConditionCodeEliminator` removes uses and definitions of machine-level condition codes (flags) [src/Decompiler/Analysis/ConditionCodeEliminator.cs:40-41](). It traces reaching definitions of flag groups and attempts to recover the original high-level relational operators [src/Decompiler/Analysis/ConditionCodeEliminator.cs:152-180]().

Sources: [src/Decompiler/Analysis/ConditionCodeEliminator.cs:61-109](), [src/Decompiler/Analysis/ConditionCodeEliminator.cs:114-143]()

### Indirect Call Rewriting

`IndirectCallRewriter` attempts to convert indirect calls into `Application` instructions using user-defined data (e.g., global variables or procedure parameters) [src/Decompiler/Analysis/IndirectCallRewriter.cs:32-35](). It uses an `IndirectCallExpander` to trace back the source of the callee expression [src/Decompiler/Analysis/IndirectCallRewriter.cs:171-183]().

Sources: [src/Decompiler/Analysis/IndirectCallRewriter.cs:55-69](), [src/Decompiler/Analysis/IndirectCallRewriter.cs:77-99](), [src/Decompiler/Analysis/IndirectCallRewriter.cs:119-142]()

## Program Data Flow Model

The `ProgramDataFlow` class maintains the `ProcedureFlow` for every procedure in the program [src/Decompiler/Analysis/DataFlowAnalysis.cs:86]().

| Entity | Role |
| :--- | :--- |
| `ProgramDataFlow` | Container for all procedure-level flow information [src/Decompiler/Analysis/DataFlowAnalysis.cs:74](). |
| `ProcedureFlow` | Stores `BitsUsed` (live-in), `BitsLiveOut`, and `Signature` for a specific procedure [src/Decompiler/Analysis/CallRewriter.cs:97-98](). |
| `Storage` | Encapsulates architecture-dependent locations (Registers, Stack, etc.) [src/Core/Storage.cs:33-37](). |
| `BitRange` | Describes a specific range of bits within a storage location [src/Core/Storage.cs:146-149](). |

Sources: [src/Decompiler/Analysis/DataFlowAnalysis.cs:65-76](), [src/Core/Storage.cs:37-80]()

---

# Page: Type Analysis and Reconstruction

# Type Analysis and Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Core/Expressions/ExpressionTypeAscenderBase.cs](src/Core/Expressions/ExpressionTypeAscenderBase.cs)
- [src/Core/Hll/C/SymbolTable.cs](src/Core/Hll/C/SymbolTable.cs)
- [src/Core/Loading/CHeaderLoader.cs](src/Core/Loading/CHeaderLoader.cs)
- [src/Core/Output/BlockDecorator.cs](src/Core/Output/BlockDecorator.cs)
- [src/Core/Output/TypeFormatter.cs](src/Core/Output/TypeFormatter.cs)
- [src/Core/Output/TypeReferenceFormatter.cs](src/Core/Output/TypeReferenceFormatter.cs)
- [src/Core/Serialization/DataTypeSerializer.cs](src/Core/Serialization/DataTypeSerializer.cs)
- [src/Core/Serialization/ISerializedTypeVisitor.cs](src/Core/Serialization/ISerializedTypeVisitor.cs)
- [src/Core/Serialization/MemoryMap_v1.cs](src/Core/Serialization/MemoryMap_v1.cs)
- [src/Core/Serialization/SerializedEnumType.cs](src/Core/Serialization/SerializedEnumType.cs)
- [src/Core/Serialization/SerializedLibrary.cs](src/Core/Serialization/SerializedLibrary.cs)
- [src/Core/Serialization/SerializedSignature.cs](src/Core/Serialization/SerializedSignature.cs)
- [src/Core/Serialization/SerializedType.cs](src/Core/Serialization/SerializedType.cs)
- [src/Core/Serialization/SerializedTypedef.cs](src/Core/Serialization/SerializedTypedef.cs)
- [src/Core/Services/ITypeLibraryLoaderService.cs](src/Core/Services/ITypeLibraryLoaderService.cs)
- [src/Core/TypeLibrary.cs](src/Core/TypeLibrary.cs)
- [src/Core/TypeLibraryDeserializer.cs](src/Core/TypeLibraryDeserializer.cs)
- [src/Core/Types/ArrayType.cs](src/Core/Types/ArrayType.cs)
- [src/Core/Types/ClassType.cs](src/Core/Types/ClassType.cs)
- [src/Core/Types/CompositeType.cs](src/Core/Types/CompositeType.cs)
- [src/Core/Types/DataType.cs](src/Core/Types/DataType.cs)
- [src/Core/Types/DataTypeComparer.cs](src/Core/Types/DataTypeComparer.cs)
- [src/Core/Types/DataTypeTransformer.cs](src/Core/Types/DataTypeTransformer.cs)
- [src/Core/Types/Domain.cs](src/Core/Types/Domain.cs)
- [src/Core/Types/FunctionType.cs](src/Core/Types/FunctionType.cs)
- [src/Core/Types/MemberPointer.cs](src/Core/Types/MemberPointer.cs)
- [src/Core/Types/PrimitiveType.cs](src/Core/Types/PrimitiveType.cs)
- [src/Core/Types/ReferenceTo.cs](src/Core/Types/ReferenceTo.cs)
- [src/Core/Types/StructureField.cs](src/Core/Types/StructureField.cs)
- [src/Core/Types/StructureType.cs](src/Core/Types/StructureType.cs)
- [src/Core/Types/TypeFactory.cs](src/Core/Types/TypeFactory.cs)
- [src/Core/Types/TypeGraphWriter.cs](src/Core/Types/TypeGraphWriter.cs)
- [src/Core/Types/TypeStore.cs](src/Core/Types/TypeStore.cs)
- [src/Core/Types/TypeVariable.cs](src/Core/Types/TypeVariable.cs)
- [src/Core/Types/Unifier.cs](src/Core/Types/Unifier.cs)
- [src/Core/Types/UnionType.cs](src/Core/Types/UnionType.cs)
- [src/Core/Types/UnknownType.cs](src/Core/Types/UnknownType.cs)
- [src/Decompiler/Loading/UnpackingService.cs](src/Decompiler/Loading/UnpackingService.cs)
- [src/Decompiler/Scanning/DataScanner.cs](src/Decompiler/Scanning/DataScanner.cs)
- [src/Decompiler/Scanning/GlobalDataWorkItem.cs](src/Decompiler/Scanning/GlobalDataWorkItem.cs)
- [src/Decompiler/Scanning/ScannerBase.cs](src/Decompiler/Scanning/ScannerBase.cs)
- [src/Decompiler/Scanning/VarargsFormatScanner.cs](src/Decompiler/Scanning/VarargsFormatScanner.cs)
- [src/Decompiler/Typing/ArrayExpressionMatcher.cs](src/Decompiler/Typing/ArrayExpressionMatcher.cs)
- [src/Decompiler/Typing/ComplexExpressionBuilder.cs](src/Decompiler/Typing/ComplexExpressionBuilder.cs)
- [src/Decompiler/Typing/ComplexTypeNamer.cs](src/Decompiler/Typing/ComplexTypeNamer.cs)
- [src/Decompiler/Typing/DataTypeBuilder.cs](src/Decompiler/Typing/DataTypeBuilder.cs)
- [src/Decompiler/Typing/EquivalenceClassBuilder.cs](src/Decompiler/Typing/EquivalenceClassBuilder.cs)
- [src/Decompiler/Typing/ExpressionNormalizer.cs](src/Decompiler/Typing/ExpressionNormalizer.cs)
- [src/Decompiler/Typing/ExpressionTypeAscender.cs](src/Decompiler/Typing/ExpressionTypeAscender.cs)
- [src/Decompiler/Typing/ExpressionTypeDescender.cs](src/Decompiler/Typing/ExpressionTypeDescender.cs)
- [src/Decompiler/Typing/PtrPrimitiveReplacer.cs](src/Decompiler/Typing/PtrPrimitiveReplacer.cs)
- [src/Decompiler/Typing/TraitCollector.cs](src/Decompiler/Typing/TraitCollector.cs)
- [src/Decompiler/Typing/TypeAnalyzer.cs](src/Decompiler/Typing/TypeAnalyzer.cs)
- [src/Decompiler/Typing/TypeCollector.cs](src/Decompiler/Typing/TypeCollector.cs)
- [src/Decompiler/Typing/TypeTransformer.cs](src/Decompiler/Typing/TypeTransformer.cs)
- [src/Decompiler/Typing/TypedConstantRewriter.cs](src/Decompiler/Typing/TypedConstantRewriter.cs)
- [src/Decompiler/Typing/TypedExpressionRewriter.cs](src/Decompiler/Typing/TypedExpressionRewriter.cs)
- [src/Environments/Cpm/cpm_map.xml](src/Environments/Cpm/cpm_map.xml)
- [src/Environments/NeoGeo/NeoGeoPocket.xml](src/Environments/NeoGeo/NeoGeoPocket.xml)
- [src/Environments/SegaGenesis/SegaGenesis.xml](src/Environments/SegaGenesis/SegaGenesis.xml)
- [src/Environments/Trs80/Trs80Rom.xml](src/Environments/Trs80/Trs80Rom.xml)
- [src/Environments/Wii/Wii.xml](src/Environments/Wii/Wii.xml)
- [src/Environments/Windows/BorlandMangledNamedParser.cs](src/Environments/Windows/BorlandMangledNamedParser.cs)
- [src/Environments/Windows/MsMangledNameParser.cs](src/Environments/Windows/MsMangledNameParser.cs)
- [src/Environments/Windows/SignatureGuesser.cs](src/Environments/Windows/SignatureGuesser.cs)
- [src/UnitTests/Core/Loading/CHeaderLoaderTests.cs](src/UnitTests/Core/Loading/CHeaderLoaderTests.cs)
- [src/UnitTests/Core/TypeLibraryDeserializerTests.cs](src/UnitTests/Core/TypeLibraryDeserializerTests.cs)
- [src/UnitTests/Decompiler/Typing/ArrayExpressionMatcherTests.cs](src/UnitTests/Decompiler/Typing/ArrayExpressionMatcherTests.cs)
- [src/UnitTests/Decompiler/Typing/ExpressionNormalizerTests.cs](src/UnitTests/Decompiler/Typing/ExpressionNormalizerTests.cs)
- [src/UnitTests/Environments/SegaGenesis/RomLoaderTests.cs](src/UnitTests/Environments/SegaGenesis/RomLoaderTests.cs)
- [src/UnitTests/Environments/Windows/BorlandMangledNameParserTests.cs](src/UnitTests/Environments/Windows/BorlandMangledNameParserTests.cs)
- [src/UnitTests/Environments/Windows/MsMangledNameParserTests.cs](src/UnitTests/Environments/Windows/MsMangledNameParserTests.cs)
- [src/UnitTests/TestSerializedTypeRenderer.cs](src/UnitTests/TestSerializedTypeRenderer.cs)
- [src/tests/Typing/DtbGlobalArray.exp](src/tests/Typing/DtbGlobalArray.exp)
- [src/tests/Typing/TrcoFnPointerMock.exp](src/tests/Typing/TrcoFnPointerMock.exp)
- [src/tests/Typing/TrcoGlobalArray.exp](src/tests/Typing/TrcoGlobalArray.exp)
- [src/tests/Typing/TrcoIntelIndexedAddressingMode.exp](src/tests/Typing/TrcoIntelIndexedAddressingMode.exp)
- [src/tests/Typing/TrcoSegmentedMemoryPointer.exp](src/tests/Typing/TrcoSegmentedMemoryPointer.exp)
- [src/tests/Typing/TrcoStaggeredArraysMock.exp](src/tests/Typing/TrcoStaggeredArraysMock.exp)
- [src/tests/Typing/TycoReg00012.exp](src/tests/Typing/TycoReg00012.exp)

</details>



Type Analysis and Reconstruction is a crucial phase in the Reko decompilation pipeline that infers and reconstructs data types from binary code. This process transforms untyped intermediate representations into more readable code with meaningful data structures, allowing the decompiler to generate higher-level constructs like structure field accesses, array indexing, and function parameter types.

For information about the data flow analysis that precedes type analysis, see [Data Flow Analysis](2.3).

## Overview of Type Analysis

Reko's type analysis system infers types from program behavior by observing how values are used in the program. It builds equivalence classes of expressions that must have the same type, collects type constraints, and reconstructs complex data types like structures, arrays, and pointers.

The type analysis process operates in multiple phases, coordinated by the `TypeAnalyzer` [src/Decompiler/Typing/TypeAnalyzer.cs:40-174]():

1.  **Expression normalization**: Standardizing expressions using `ExpressionNormalizer`.
2.  **Equivalence class building**: Grouping expressions that must share a type via `EquivalenceClassBuilder`.
3.  **Type collection and constraint gathering**: Using `TypeCollector` to sweep for hints.
4.  **Type inference and propagation**: Resolving constraints and building `EquivalenceClass` data types.
5.  **Type transformation and reconstruction**: Refining structures and arrays via `TypeTransformer`.
6.  **Program rewriting with inferred types**: Final pass converting machine-level access to HLL-style access via `TypedExpressionRewriter`.

### Type Reconstruction Pipeline

The following diagram bridges the natural language processing stages to the specific code entities in the `Reko.Typing` namespace.

```mermaid
flowchart TD
    Start["Binary Program\n(SSA Representation)"] --> Normalize["ExpressionNormalizer\nStandardizes pointer math"]
    Normalize --> BuildEqClasses["EquivalenceClassBuilder\nUnifies types of related IDs"]
    BuildEqClasses --> CollectTypes["TypeCollector\nSweeps code for usage traits"]
    CollectTypes --> BuildEqClassDataTypes["TypeStore.BuildEquivalenceClassDataTypes\nFinalizes Eq_n types"]
    BuildEqClassDataTypes --> ReplaceTypeVars["TypeVariableReplacer\nIn-place type substitution"]
    ReplaceTypeVars --> TransformTypes["TypeTransformer\nInfers struct/array layouts"]
    TransformTypes --> RewriteProgram["TypedExpressionRewriter\nReplaces Mem[] with -> and []"]
    RewriteProgram --> End["Typed Program"]
```

Sources: [src/Decompiler/Typing/TypeAnalyzer.cs:77-112](), [src/Decompiler/Typing/TypeCollector.cs:70-102]()

## Type System

Reko's type system is built on a hierarchy of `DataType` objects [src/Core/Types/DataType.cs](). Key components include:

*   **`PrimitiveType`**: Machine primitives like integers, floats, and booleans. These are flyweights created via `PrimitiveType.CreateWord` [src/Core/Types/PrimitiveType.cs:146-173]().
*   **`PointerType`**: Encapsulates a `Pointee` type and the bit size of the address [src/Decompiler/Typing/ExpressionTypeDescender.cs:137-143]().
*   **`StructureType`**: A collection of `StructureField` objects at specific offsets [src/Decompiler/Typing/TypeCollector.cs:159-177]().
*   **`FunctionType`**: Models procedure signatures, including `Parameters` and `Outputs` (return values) [src/Core/Types/FunctionType.cs:46-155]().
*   **`UnionType`**: Represents overlapping data where multiple `UnionAlternative` types share memory [src/Decompiler/Typing/TypedExpressionRewriter.cs:139-144]().
*   **`TypeVariable`**: A placeholder used during analysis that eventually resolves to a concrete `DataType` [src/Decompiler/Typing/ExpressionTypeDescender.cs:42-43]().

### Core Type Hierarchy

```mermaid
classDiagram
    class DataType {
        +Domain domain
        +int BitSize
        +Accept(IDataTypeVisitor)
    }
    
    class PrimitiveType {
        +bool IsWord
        +CreateWord(int bitSize)
        +Create(Domain dom, int bitSize)
    }
    
    class PointerType {
        +DataType Pointee
    }
    
    class CompositeType {
    }
    
    class StructureType {
        +List~StructureField~ Fields
    }
    
    class FunctionType {
        +Identifier[] Parameters
        +Identifier[] Outputs
        +bool IsVariadic
    }
    
    class TypeVariable {
        +DataType DataType
        +DataType OriginalDataType
    }
    
    DataType <|-- PrimitiveType
    DataType <|-- PointerType
    DataType <|-- CompositeType
    CompositeType <|-- StructureType
    CompositeType <|-- FunctionType
    DataType <|-- TypeVariable
```

Sources: [src/Core/Types/PrimitiveType.cs:38-40](), [src/Core/Types/FunctionType.cs:46-47](), [src/Decompiler/Typing/ExpressionTypeDescender.cs:137-140]()

## Bidirectional Type Inference

Reko employs a bidirectional approach to propagate type information through expression trees.

### 1. Bottom-up (Ascender)
The `ExpressionTypeAscender` [src/Decompiler/Typing/ExpressionTypeAscender.cs]() pulls type information from the leaves (constants, identifiers) up to the root. For example, if an expression is `a + b`, and `a` is a `PointerType`, the result `a + b` is likely also a `PointerType` [src/Core/Expressions/ExpressionTypeAscenderBase.cs:126-144]().

### 2. Top-down (Descender)
The `ExpressionTypeDescender` [src/Decompiler/Typing/ExpressionTypeDescender.cs:32-43]() pushes type information from the root down to the leaves. If the result of an assignment is known to be a `char*`, then the source expression is forced to meet that type requirement via `MeetDataType` [src/Decompiler/Typing/ExpressionTypeDescender.cs:113-135]().

Sources: [src/Core/Expressions/ExpressionTypeAscenderBase.cs:28-37](), [src/Decompiler/Typing/ExpressionTypeDescender.cs:32-41]()

## Type Collection and Unification

The `TypeCollector` visits every instruction in the program to gather traits [src/Decompiler/Typing/TypeCollector.cs:78-100](). It uses:

*   **`TypeLibrary`**: Imported metadata about external functions and globals [src/Core/TypeLibrary.cs]().
*   **`TypeLibraryDeserializer`**: Loads `.xml` or `.inc` files to populate the `TypeStore` with known signatures [src/Core/TypeLibraryDeserializer.cs:37-80]().
*   **`Unifier`**: Determines if two types are compatible [src/Core/Types/Unifier.cs:34-74](). If they are not exactly the same but compatible (e.g., a specific pointer and a generic word), it determines the most specific type.

### External Metadata Integration

```mermaid
flowchart LR
    XML["Type Definitions (.xml)"] --> Deser["TypeLibraryDeserializer"]
    Deser --> Lib["TypeLibrary"]
    Lib --> Store["TypeStore"]
    Store --> Collector["TypeCollector"]
    Collector --> Asc["ExpressionTypeAscender"]
    Collector --> Dsc["ExpressionTypeDescender"]
    Asc --"Unify Traits"--> Unifier["Unifier"]
    Dsc --"Unify Traits"--> Unifier
```

Sources: [src/Core/TypeLibraryDeserializer.cs:70-80](), [src/Decompiler/Typing/TypeCollector.cs:53-65](), [src/Core/Types/Unifier.cs:74-90]()

## Complex Type Reconstruction

Reko reconstructs structures and arrays by observing memory access patterns. This logic is centered in the `ComplexExpressionBuilder` [src/Decompiler/Typing/ComplexExpressionBuilder.cs]().

### Structure Field Access
When the decompiler sees `Mem[ptr + offset]`, where `offset` is a constant, it infers that `ptr` points to a structure and `offset` identifies a field [src/Decompiler/Typing/ComplexExpressionBuilder.cs:30-41]().

### Array Access
When it sees `Mem[ptr + (index * scale)]`, it infers an array access `ptr[index]` [src/Decompiler/Typing/ComplexExpressionBuilder.cs:71-73]().

### Member Pointers and Unions
Reko also handles more complex C++ constructs. If a type is a `UnionType`, the rewriter uses `UnionAlternativeChooser` to select the most likely field being accessed [src/Decompiler/Typing/TypedExpressionRewriter.cs:163-172]().

Sources: [src/Decompiler/Typing/ComplexExpressionBuilder.cs:30-46](), [src/Decompiler/Typing/TypedExpressionRewriter.cs:130-156]()

## Program Rewriting

The `TypedExpressionRewriter` is the final step of type analysis [src/Decompiler/Typing/TypedExpressionRewriter.cs:41-108](). It performs the following transformations:

1.  **Identifier Typing**: Sets the `DataType` property of `Identifier` objects (parameters, locals) based on the resolved `TypeVariable` [src/Decompiler/Typing/TypedExpressionRewriter.cs:110-122]().
2.  **Constant Rewriting**: Uses `TypedConstantRewriter` to turn raw hex values into enum members, strings, or procedure addresses based on context [src/Decompiler/Typing/TypedConstantRewriter.cs:85-108]().
3.  **Instruction Transformation**:
    *   Converts `Assignment` to `Store` if the destination is a dereference [src/Decompiler/Typing/TypedExpressionRewriter.cs:130-161]().
    *   Injects `Cast` expressions when types are incompatible but assignable [src/Decompiler/Typing/TypedExpressionRewriter.cs:149-155]().
    *   Resolves variadic arguments via `VarargsFormatScanner` [src/Decompiler/Scanning/VarargsFormatScanner.cs:91-106]().

| Original Instruction | Rewritten (Typical C Output) | Component Responsible |
| :--- | :--- | :--- |
| `Mem32[eax + 0x08] = 1` | `ptr->field_8 = 1` | `ComplexExpressionBuilder` |
| `eax = Mem8[0x401000]` | `eax = global_string[0]` | `TypedConstantRewriter` |
| `f(0x01)` | `f(true)` | `TypedExpressionRewriter` (Boolean context) |

Sources: [src/Decompiler/Typing/TypedExpressionRewriter.cs:130-161](), [src/Decompiler/Typing/TypedConstantRewriter.cs:35-47](), [src/Decompiler/Scanning/VarargsFormatScanner.cs:42-43]()

---

# Page: Program Structuring and Output

# Program Structuring and Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Core/Block.cs](src/Core/Block.cs)
- [src/Core/NamingPolicy.cs](src/Core/NamingPolicy.cs)
- [src/Core/Output/Formatter.cs](src/Core/Output/Formatter.cs)
- [src/Core/Output/GlobalDataWriter.cs](src/Core/Output/GlobalDataWriter.cs)
- [src/Core/Output/IndentingTextWriter.cs](src/Core/Output/IndentingTextWriter.cs)
- [src/Core/Output/JsonFormatter.cs](src/Core/Output/JsonFormatter.cs)
- [src/Core/Output/JsonWriter.cs](src/Core/Output/JsonWriter.cs)
- [src/Core/Output/LlvmFormatter.cs](src/Core/Output/LlvmFormatter.cs)
- [src/Core/Output/OutputFilePolicy.cs](src/Core/Output/OutputFilePolicy.cs)
- [src/Core/Output/ProcedureFormatter.cs](src/Core/Output/ProcedureFormatter.cs)
- [src/Core/Output/SegmentFilePolicy.cs](src/Core/Output/SegmentFilePolicy.cs)
- [src/Core/Output/SingleFilePolicy.cs](src/Core/Output/SingleFilePolicy.cs)
- [src/Core/Output/TextFormatter.cs](src/Core/Output/TextFormatter.cs)
- [src/Core/TypeNamingPolicy.cs](src/Core/TypeNamingPolicy.cs)
- [src/Decompiler/Analysis/UnreachableBlockRemover.cs](src/Decompiler/Analysis/UnreachableBlockRemover.cs)
- [src/Decompiler/Services/IDecompiledFileService.cs](src/Decompiler/Services/IDecompiledFileService.cs)
- [src/Decompiler/Structure/AbsynStatementEmitter.cs](src/Decompiler/Structure/AbsynStatementEmitter.cs)
- [src/Decompiler/Structure/CompoundConditionCoalescer.cs](src/Decompiler/Structure/CompoundConditionCoalescer.cs)
- [src/Decompiler/Structure/ControlFlowGraphCleaner.cs](src/Decompiler/Structure/ControlFlowGraphCleaner.cs)
- [src/Decompiler/Structure/LoopFinder.cs](src/Decompiler/Structure/LoopFinder.cs)
- [src/Decompiler/Structure/Region.cs](src/Decompiler/Structure/Region.cs)
- [src/Decompiler/Structure/RegionFactory.cs](src/Decompiler/Structure/RegionFactory.cs)
- [src/Decompiler/Structure/ReverseGraph.cs](src/Decompiler/Structure/ReverseGraph.cs)
- [src/Decompiler/Structure/StructureAnalysis.cs](src/Decompiler/Structure/StructureAnalysis.cs)
- [src/Drivers/WebSite/WebDecompilerHost.cs](src/Drivers/WebSite/WebDecompilerHost.cs)
- [src/Environments/MacOS/Classic/A5Relocator.cs](src/Environments/MacOS/Classic/A5Relocator.cs)
- [src/Environments/MacOS/Classic/ResourceFork.cs](src/Environments/MacOS/Classic/ResourceFork.cs)
- [src/Environments/Windows/ModuleDefinitionLoader.cs](src/Environments/Windows/ModuleDefinitionLoader.cs)
- [src/Environments/Windows/WineSpecFileLoader.cs](src/Environments/Windows/WineSpecFileLoader.cs)
- [src/Environments/Xbox/Xbox/xboxkernel.def](src/Environments/Xbox/Xbox/xboxkernel.def)
- [src/Environments/Xbox/Xbox360/xbox360krnl.def](src/Environments/Xbox/Xbox360/xbox360krnl.def)
- [src/UnitTests/Core/Output/GlobalDataWriterTests.cs](src/UnitTests/Core/Output/GlobalDataWriterTests.cs)
- [src/UnitTests/Core/Output/SegmentFilePolicyTests.cs](src/UnitTests/Core/Output/SegmentFilePolicyTests.cs)
- [src/UnitTests/Environments/MacOS/Classic/A5RelocatorTests.cs](src/UnitTests/Environments/MacOS/Classic/A5RelocatorTests.cs)
- [src/UnitTests/Environments/Windows/ModuleDefinitionLoaderTests.cs](src/UnitTests/Environments/Windows/ModuleDefinitionLoaderTests.cs)
- [src/UnitTests/Environments/Windows/Win32PlatformTests.cs](src/UnitTests/Environments/Windows/Win32PlatformTests.cs)
- [src/UnitTests/Environments/Windows/WineSpecFileLoaderTests.cs](src/UnitTests/Environments/Windows/WineSpecFileLoaderTests.cs)
- [src/UnitTests/Gui/Design/ImageMapSegmentDesignerTests.cs](src/UnitTests/Gui/Design/ImageMapSegmentDesignerTests.cs)
- [src/UnitTests/Mocks/FakeDecompilerHost.cs](src/UnitTests/Mocks/FakeDecompilerHost.cs)
- [src/tests/Analysis/DeadPushPop.exp](src/tests/Analysis/DeadPushPop.exp)
- [src/tests/Analysis/DfaReg00001.exp](src/tests/Analysis/DfaReg00001.exp)
- [src/tests/Analysis/DfaReg00009.exp](src/tests/Analysis/DfaReg00009.exp)
- [src/tests/Analysis/DfaReg00282.exp](src/tests/Analysis/DfaReg00282.exp)
- [src/tests/Fragments/regressions/r00013.asm](src/tests/Fragments/regressions/r00013.asm)
- [src/tests/Fragments/regressions/r00282.asm](src/tests/Fragments/regressions/r00282.asm)
- [src/tests/Structure/CccComplexText.exp](src/tests/Structure/CccComplexText.exp)
- [src/tests/Structure/CccTest1.exp](src/tests/Structure/CccTest1.exp)
- [src/tests/Structure/CccTest2.exp](src/tests/Structure/CccTest2.exp)
- [src/tests/Structure/CfgcForkedLoop.exp](src/tests/Structure/CfgcForkedLoop.exp)
- [src/tests/Structure/CfgcIf.exp](src/tests/Structure/CfgcIf.exp)
- [src/tests/Structure/CfgcNestedIf.exp](src/tests/Structure/CfgcNestedIf.exp)
- [src/tests/Structure/StrFactorial.exp](src/tests/Structure/StrFactorial.exp)
- [src/tests/Structure/StrFactorialReg.exp](src/tests/Structure/StrFactorialReg.exp)
- [src/tests/Structure/StrForkInLoop.exp](src/tests/Structure/StrForkInLoop.exp)
- [src/tests/Structure/StrIf.exp](src/tests/Structure/StrIf.exp)
- [src/tests/Structure/StrManyIncrements.exp](src/tests/Structure/StrManyIncrements.exp)
- [src/tests/Structure/StrNestedIf.exp](src/tests/Structure/StrNestedIf.exp)
- [src/tests/Structure/StrNestedLoop.exp](src/tests/Structure/StrNestedLoop.exp)
- [src/tests/Structure/StrReg00006.exp](src/tests/Structure/StrReg00006.exp)
- [src/tests/Structure/StrReg00013.exp](src/tests/Structure/StrReg00013.exp)
- [src/tests/Structure/StrWhileBreak.exp](src/tests/Structure/StrWhileBreak.exp)
- [src/tests/Structure/StrWhileGoto.exp](src/tests/Structure/StrWhileGoto.exp)
- [src/tests/Structure/StrWhileRepeat.exp](src/tests/Structure/StrWhileRepeat.exp)

</details>



The final stage of the Reko decompilation pipeline involves converting the low-level Intermediate Representation (IR) into high-level structured code and writing the results to disk. This process encompasses structural analysis (reconstructing control flow constructs like loops and conditionals) and the application of output policies to format the resulting code into `.c`, `.h`, or disassembly files.

## Structural Analysis

The `StructureAnalysis` class is responsible for transforming a procedure's Control Flow Graph (CFG) of basic blocks into a tree of high-level statements (`AbsynStatement`). It utilizes an iterative algorithm inspired by "Native x86 Decompilation using Semantics-Preserving Structural Analysis and Iterative Control-Flow Structuring" [src/Decompiler/Structure/StructureAnalysis.cs:42-47]().

### The Structuring Pipeline

Structuring is performed in several discrete steps within `StructureAnalysis.Structure()` [src/Decompiler/Structure/StructureAnalysis.cs:84-109]():

1.  **CFG Cleaning**: The `ControlFlowGraphCleaner` applies the `CLEAN` algorithm to simplify the graph, coalescing linear blocks and removing redundant jumps [src/Decompiler/Structure/ControlFlowGraphCleaner.cs:34-46]().
2.  **Condition Coalescing**: The `CompoundConditionCoalescer` merges simple boolean branches into compound conditions (e.g., `&&` and `||`).
3.  **Core Structuring**: The `Execute()` method iteratively reduces the CFG by matching subgraphs against known acyclic and cyclic schemas [src/Decompiler/Structure/StructureAnalysis.cs:114-137]().
4.  **Post-processing**:
    *   `IfCascadeToSwitchRewriter`: Converts chains of `if-else` statements into `switch` blocks [src/Decompiler/Structure/StructureAnalysis.cs:99-100]().
    *   `DeclarationInserter`: Places variable declarations at the appropriate scope [src/Decompiler/Structure/StructureAnalysis.cs:101-102]().
    *   `ForLoopRewriter`: Identifies `while` loops that can be represented as `for` loops [src/Decompiler/Structure/StructureAnalysis.cs:103-104]().
    *   `ProcedurePrettifier`: Final cosmetic adjustments to the generated Abstract Syntax Tree (AST) [src/Decompiler/Structure/StructureAnalysis.cs:107-108]().

### Data Flow: From CFG to Structured AST

The following diagram illustrates how raw basic blocks are processed into structured regions and finally into high-level C-like statements.

**Structuring Data Flow**
```mermaid
graph TD
    subgraph "CFG Space"
        B1["Block (Entry)"] --> B2["Block (Body)"]
        B2 --> B3["Block (Condition)"]
        B3 -- "True" --> B2
        B3 -- "False" --> B4["Block (Exit)"]
    end

    subgraph "Code Entity Space"
        SA["StructureAnalysis.Execute()"]
        LF["LoopFinder"]
        AE["AbsynStatementEmitter"]
    end

    subgraph "AST Space"
        WH["AbsynWhile"]
        AS["AbsynAssignment"]
        RET["AbsynReturn"]
    end

    B1 --> SA
    SA --> LF
    LF -->|"Identifies cyclic regions"| SA
    SA --> AE
    AE -->|"Emits"| WH
    AE -->|"Emits"| AS
    AE -->|"Emits"| RET
```
**Sources:** [src/Decompiler/Structure/StructureAnalysis.cs:137-177](), [src/Decompiler/Structure/LoopFinder.cs:48-61](), [src/Decompiler/Structure/AbsynStatementEmitter.cs:35-50]().

## Output Generation

Once the AST is constructed, Reko uses a series of formatters and policies to generate the final output files.

### Global Data Writing
The `GlobalDataWriter` traverses the program's global memory segments to emit initialized variables. It uses a `DataTypeVisitor` to handle different types (arrays, pointers, structures) and ensures that pointers are "chased" to identify and name the targets they reference [src/Core/Output/GlobalDataWriter.cs:34-58]().

### Output File Policies
Reko supports different strategies for organizing output files via the `OutputFilePolicy` base class.

| Policy | Description |
|:---|:---|
| `SingleFilePolicy` | Writes all decompiled code into a single output file. |
| `SegmentFilePolicy` | Subdivides output into files named after the binary's internal segments (e.g., `prog_TEXT.c`, `prog_DATA.c`). Large segments are automatically split into chunks [src/Core/Output/SegmentFilePolicy.cs:35-54](). |

**Sources:** [src/Core/Output/GlobalDataWriter.cs:95-106](), [src/Core/Output/SegmentFilePolicy.cs:160-176]().

## System Components and Entities

This diagram bridges the conceptual "Output Generation" with the specific classes that implement the logic.

**Output Component Mapping**
```mermaid
classDiagram
    class Formatter {
        <<interface>>
        +Write(string)
        +Terminate()
    }
    class TextFormatter {
        +Indentation
        +UseTabs
    }
    class GlobalDataWriter {
        -Program program
        -CodeFormatter codeFormatter
        +Write()
        +WriteGlobalVariable()
    }
    class SegmentFilePolicy {
        +MaxChunkSize
        +GetObjectPlacements()
        +DetermineFilename()
    }
    class AbsynCodeFormatter {
        +VisitIf()
        +VisitWhile()
    }

    Formatter <|-- TextFormatter
    GlobalDataWriter --> Formatter : "sinks output to"
    GlobalDataWriter --> AbsynCodeFormatter : "uses for expressions"
    SegmentFilePolicy --|> OutputFilePolicy : "determines file structure"
```
**Sources:** [src/Core/Output/GlobalDataWriter.cs:34-58](), [src/Core/Output/TextFormatter.cs:95-99](), [src/Core/Output/SegmentFilePolicy.cs:35-54](), [src/Core/Output/GlobalDataWriter.cs:66-67]().

## Implementation Details

### Loop Discovery
The `LoopFinder<T>` class identifies nodes belonging to a loop by finding back-edges in the CFG. It uses a two-pass coloring algorithm:
1.  **BackwardVisit**: Marks all nodes reachable from a back-edge predecessor via reversed edges as `Gray` [src/Decompiler/Structure/LoopFinder.cs:111-129]().
2.  **ForwardVisit**: Traverses from the suspected loop entry, marking all `Gray` nodes as `Black` to confirm they are part of the loop body [src/Decompiler/Structure/LoopFinder.cs:136-151]().

### Statement Emission
The `AbsynStatementEmitter` implements the `InstructionVisitor` and `IAbsynVisitor` interfaces. It converts IR instructions (like `Assignment`, `CallInstruction`, `ReturnInstruction`) into high-level AST nodes (like `AbsynAssignment`, `AbsynSideEffect`, `AbsynReturn`) [src/Decompiler/Structure/AbsynStatementEmitter.cs:35-107]().

**Sources:** [src/Decompiler/Structure/LoopFinder.cs:30-41](), [src/Decompiler/Structure/AbsynStatementEmitter.cs:68-107]().

---

# Page: Architecture Support

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Arch/Cil/CilInstruction.cs](src/Arch/Cil/CilInstruction.cs)
- [src/Arch/Loongson/LoongArchRewriter.Alu.cs](src/Arch/Loongson/LoongArchRewriter.Alu.cs)
- [src/Arch/Loongson/LoongArchRewriter.Fpu.cs](src/Arch/Loongson/LoongArchRewriter.Fpu.cs)
- [src/Arch/Mips/MipsProcessorState.cs](src/Arch/Mips/MipsProcessorState.cs)
- [src/Arch/Mos6502/Disassembler.cs](src/Arch/Mos6502/Disassembler.cs)
- [src/Arch/Mos6502/FlagM.cs](src/Arch/Mos6502/FlagM.cs)
- [src/Arch/Mos6502/Instruction.cs](src/Arch/Mos6502/Instruction.cs)
- [src/Arch/Mos6502/Mos6502ProcessorState.cs](src/Arch/Mos6502/Mos6502ProcessorState.cs)
- [src/Arch/Mos6502/Rewriter.cs](src/Arch/Mos6502/Rewriter.cs)
- [src/Arch/PowerPC/PowerPcDisassembler.Decoders.cs](src/Arch/PowerPC/PowerPcDisassembler.Decoders.cs)
- [src/Arch/PowerPC/PowerPcInstruction.cs](src/Arch/PowerPC/PowerPcInstruction.cs)
- [src/Arch/PowerPC/PowerPcState.cs](src/Arch/PowerPC/PowerPcState.cs)
- [src/Arch/Sparc/SparcInstruction.cs](src/Arch/Sparc/SparcInstruction.cs)
- [src/Arch/Sparc/SparcProcessorState.cs](src/Arch/Sparc/SparcProcessorState.cs)
- [src/Arch/X86/ProcessorMode.cs](src/Arch/X86/ProcessorMode.cs)
- [src/Arch/X86/Registers.cs](src/Arch/X86/Registers.cs)
- [src/Arch/X86/X86ProcessorArchitecture.cs](src/Arch/X86/X86ProcessorArchitecture.cs)
- [src/Arch/X86/X86State.cs](src/Arch/X86/X86State.cs)
- [src/Core/IProcessorArchitecture.cs](src/Core/IProcessorArchitecture.cs)
- [src/Core/Machine/BitfieldDecoder.cs](src/Core/Machine/BitfieldDecoder.cs)
- [src/Core/Machine/ConditionalDecoder.cs](src/Core/Machine/ConditionalDecoder.cs)
- [src/Core/Machine/Decoder.cs](src/Core/Machine/Decoder.cs)
- [src/Core/Machine/DisassemblerBase.cs](src/Core/Machine/DisassemblerBase.cs)
- [src/Core/Machine/MachineInstruction.cs](src/Core/Machine/MachineInstruction.cs)
- [src/Core/Machine/MachineOperand.cs](src/Core/Machine/MachineOperand.cs)
- [src/Core/Machine/MaskDecoder.cs](src/Core/Machine/MaskDecoder.cs)
- [src/Core/Machine/Mutator.cs](src/Core/Machine/Mutator.cs)
- [src/Core/Machine/NyiDecoder.cs](src/Core/Machine/NyiDecoder.cs)
- [src/Core/Rtl/RtlAssignment.cs](src/Core/Rtl/RtlAssignment.cs)
- [src/Core/Rtl/RtlBranch.cs](src/Core/Rtl/RtlBranch.cs)
- [src/Core/Rtl/RtlCall.cs](src/Core/Rtl/RtlCall.cs)
- [src/Core/Rtl/RtlEmitter.cs](src/Core/Rtl/RtlEmitter.cs)
- [src/Core/Rtl/RtlGoto.cs](src/Core/Rtl/RtlGoto.cs)
- [src/Core/Rtl/RtlIf.cs](src/Core/Rtl/RtlIf.cs)
- [src/Core/Rtl/RtlInstruction.cs](src/Core/Rtl/RtlInstruction.cs)
- [src/Core/Rtl/RtlInstructionMatcher.cs](src/Core/Rtl/RtlInstructionMatcher.cs)
- [src/Core/Rtl/RtlInstructionVisitor.cs](src/Core/Rtl/RtlInstructionVisitor.cs)
- [src/Core/Rtl/RtlInvalid.cs](src/Core/Rtl/RtlInvalid.cs)
- [src/Core/Rtl/RtlLocation.cs](src/Core/Rtl/RtlLocation.cs)
- [src/Core/Rtl/RtlMicroGoto.cs](src/Core/Rtl/RtlMicroGoto.cs)
- [src/Core/Rtl/RtlNop.cs](src/Core/Rtl/RtlNop.cs)
- [src/Core/Rtl/RtlReturn.cs](src/Core/Rtl/RtlReturn.cs)
- [src/Core/Rtl/RtlSideEffect.cs](src/Core/Rtl/RtlSideEffect.cs)
- [src/Core/Rtl/RtlSwitch.cs](src/Core/Rtl/RtlSwitch.cs)
- [src/Decompiler/Scanning/BlockConstantPropagator.cs](src/Decompiler/Scanning/BlockConstantPropagator.cs)
- [src/Environments/C64/C64Basic.cs](src/Environments/C64/C64Basic.cs)
- [src/Environments/C64/C64BasicInstruction.cs](src/Environments/C64/C64BasicInstruction.cs)
- [src/Environments/C64/C64BasicReader.cs](src/Environments/C64/C64BasicReader.cs)
- [src/Environments/C64/C64BasicRewriter.cs](src/Environments/C64/C64BasicRewriter.cs)
- [src/Environments/C64/DirectoryEntry.cs](src/Environments/C64/DirectoryEntry.cs)
- [src/ImageLoaders/MachO/Arch/ArchSpecific.cs](src/ImageLoaders/MachO/Arch/ArchSpecific.cs)
- [src/ImageLoaders/MachO/Arch/ArmSpecific.cs](src/ImageLoaders/MachO/Arch/ArmSpecific.cs)
- [src/ImageLoaders/MachO/Arch/M68kSpecific.cs](src/ImageLoaders/MachO/Arch/M68kSpecific.cs)
- [src/ImageLoaders/MachO/Arch/MipsSpecific.cs](src/ImageLoaders/MachO/Arch/MipsSpecific.cs)
- [src/ImageLoaders/MachO/Arch/PowerPCSpecific.cs](src/ImageLoaders/MachO/Arch/PowerPCSpecific.cs)
- [src/ImageLoaders/MachO/Arch/X86Specific.cs](src/ImageLoaders/MachO/Arch/X86Specific.cs)
- [src/UnitTests/Arch/Loongson/LoongArchRewriterTests.cs](src/UnitTests/Arch/Loongson/LoongArchRewriterTests.cs)
- [src/UnitTests/Arch/Mos6502/RewriterTests.cs](src/UnitTests/Arch/Mos6502/RewriterTests.cs)
- [src/UnitTests/Core/ProcedureStateTests.cs](src/UnitTests/Core/ProcedureStateTests.cs)
- [src/UnitTests/Environments/C64/C64BasicRewriterTests.cs](src/UnitTests/Environments/C64/C64BasicRewriterTests.cs)
- [src/UnitTests/Mocks/FakeArchitecture.cs](src/UnitTests/Mocks/FakeArchitecture.cs)
- [src/UnitTests/Mocks/FakeInstruction.cs](src/UnitTests/Mocks/FakeInstruction.cs)

</details>



This page provides an overview of how Reko supports multiple CPU architectures through a common interface. It describes the architecture abstraction model and explains how processor-specific details are encapsulated to enable the decompiler to work with binaries from different hardware platforms.

## Architecture Interface

At the heart of Reko's architecture support is the `IProcessorArchitecture` interface [src/Core/IProcessorArchitecture.cs:43-195](). This interface defines the contract that all processor architecture implementations must satisfy, providing a uniform way for the decompiler to interact with architecture-specific code.

### Code Entity Space: Architecture Abstraction
The following diagram maps the high-level architecture concepts to the specific C# interfaces and base classes used in the codebase.

```mermaid
classDiagram
    class IProcessorArchitecture {
        <<interface>>
        +CreateDisassembler(imageReader)
        +CreateRewriter(rdr, state, binder, host)
        +CreateProcessorState()
        +CreatePointerScanner(map, rdr, known, flags)
        +WordWidth: PrimitiveType
        +Endianness: EndianServices
        +StackRegister: RegisterStorage
    }
    
    class ProcessorArchitecture {
        <<abstract>>
        +CarryFlag: FlagGroupStorage
        +DefaultBase: int
        +Description: string
        +InstructionBitSize: int
        +PointerType: PrimitiveType
    }
    
    class IntelArchitecture {
        +mode: ProcessorMode
        +Registers: RegisterBank
        +CreateDisassembler()
        +CreateRewriter()
    }
    
    class FakeArchitecture {
        +rewriters: RtlTraceBuilder
        +CreateRewriter()
        +Test_AddTrace(trace)
    }
    
    IProcessorArchitecture <|.. ProcessorArchitecture
    ProcessorArchitecture <|-- IntelArchitecture
    ProcessorArchitecture <|-- FakeArchitecture
```
Sources: [src/Core/IProcessorArchitecture.cs:43-195](), [src/Arch/X86/X86ProcessorArchitecture.cs:66-88](), [src/UnitTests/Mocks/FakeArchitecture.cs:45-85]()

The `IProcessorArchitecture` interface exposes properties and methods that provide:
- **Processor characteristics**: Native word width (`WordWidth`), endianness (`Endianness`), and instruction alignment (`InstructionBitSize`) [src/Core/IProcessorArchitecture.cs:66-141]().
- **Instruction Stream**: Methods to create disassemblers and rewriters [src/Core/IProcessorArchitecture.cs:155-175]().
- **State Management**: Creation of `ProcessorState` objects to track register and flag values [src/Core/IProcessorArchitecture.cs:162-162]().

## Disassembler and Rewriter Pattern

Reko uses a two-stage process to convert raw bytes into a machine-independent intermediate representation (IR).

### 1. Disassembler
The disassembler converts machine code bytes into architecture-specific `MachineInstruction` objects [src/Core/Machine/MachineInstruction.cs:1-20](). Architectures typically implement `DisassemblerBase<TInstr, TMnemonic>` [src/Core/Machine/DisassemblerBase.cs:39-42]() and use `Decoder` classes to handle opcode bit-masking [src/Core/Machine/Decoder.cs:35-38]().
- For details, see [x86 Architecture](#3.1) and [ARM Architecture](#3.2).

### 2. Rewriter
The rewriter translates `MachineInstruction` objects into `RtlInstruction` clusters [src/Core/Rtl/RtlInstruction.cs:32-37](). This translation is performed via the `CreateRewriter` method [src/Core/IProcessorArchitecture.cs:170-174](). The rewriter uses an `RtlEmitter` to generate machine-independent operations like `Assign`, `Branch`, and `Call` [src/Core/Rtl/RtlEmitter.cs:31-165]().

### Code Entity Space: Translation Pipeline
This diagram illustrates how data flows from raw memory through the architecture-specific decoders into the common RTL IR.

```mermaid
flowchart LR
    subgraph "Native Layer"
        Rdr["EndianImageReader"]
        Dasm["DisassemblerBase"]
        Dec["Decoder.Decode()"]
        MInstr["MachineInstruction"]
    end

    subgraph "Intermediate Layer (RTL)"
        Rewriter["IRewriter / X86Rewriter"]
        Emit["RtlEmitter"]
        Cluster["RtlInstructionCluster"]
    end

    Rdr --> Dasm
    Dasm --> Dec
    Dec --> MInstr
    MInstr --> Rewriter
    Rewriter --> Emit
    Emit --> Cluster
```
Sources: [src/Core/IProcessorArchitecture.cs:155-175](), [src/Core/Machine/Decoder.cs:40-45](), [src/Core/Rtl/RtlEmitter.cs:48-61](), [src/Arch/X86/X86ProcessorArchitecture.cs:168-171]()

## Register and Flag Representation

Registers are abstracted as `RegisterStorage` objects, which define a name, a hardware index, and a `DataType` [src/Arch/X86/Registers.cs:32-150](). Flags are handled through `FlagGroupStorage`, allowing the decompiler to reason about condition codes (e.g., Carry, Zero, Sign) independently of the specific CPU status register layout [src/Core/IProcessorArchitecture.cs:50-50]().

- **Stack Pointer**: Accessed via `StackRegister` [src/Core/IProcessorArchitecture.cs:136-136]().
- **Floating Point**: Handled via `FpuStackRegister` where applicable [src/Core/IProcessorArchitecture.cs:71-71]().

Sources: [src/Core/IProcessorArchitecture.cs:43-141](), [src/Arch/X86/Registers.cs:32-150](), [src/UnitTests/Mocks/FakeArchitecture.cs:73-85]()

## Specific Architecture Support

Reko supports a wide variety of architectures, each implemented as a plugin or a built-in module.

- **[x86 Architecture](#3.1)**: Supports 16-bit (Real/Segmented), 32-bit (Flat), and 64-bit modes. It utilizes a `ProcessorMode` abstraction to handle the vast differences between these execution environments [src/Arch/X86/ProcessorMode.cs:39-45]().
- **[ARM Architecture](#3.2)**: Supports AArch32 (ARM/Thumb) and AArch64.
- **[Other Architectures](#3.3)**: Includes support for PowerPC, MIPS, RISC-V, 6502, and more. These follow the same `IProcessorArchitecture` patterns, often using `MaskDecoder` or `BitfieldDecoder` for efficient instruction matching [src/Arch/PowerPC/PowerPcDisassembler.Decoders.cs:81-115]().

Sources: [src/Arch/X86/X86ProcessorArchitecture.cs:66-88](), [src/Arch/PowerPC/PowerPcDisassembler.Decoders.cs:36-44](), [src/UnitTests/Mocks/FakeArchitecture.cs:45-60]()

---

# Page: x86 Architecture

# x86 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Arch/Mips/MipsProcessorState.cs](src/Arch/Mips/MipsProcessorState.cs)
- [src/Arch/Mos6502/Mos6502ProcessorState.cs](src/Arch/Mos6502/Mos6502ProcessorState.cs)
- [src/Arch/Pdp/Output/Word36MemoryFormatter.cs](src/Arch/Pdp/Output/Word36MemoryFormatter.cs)
- [src/Arch/PowerPC/PowerPcCallingConvention.cs](src/Arch/PowerPC/PowerPcCallingConvention.cs)
- [src/Arch/PowerPC/PowerPcState.cs](src/Arch/PowerPC/PowerPcState.cs)
- [src/Arch/RiscV/RiscVCallingConvention.cs](src/Arch/RiscV/RiscVCallingConvention.cs)
- [src/Arch/Sparc/SparcProcessorState.cs](src/Arch/Sparc/SparcProcessorState.cs)
- [src/Arch/X86/Analysis/FstswAnalysis.cs](src/Arch/X86/Analysis/FstswAnalysis.cs)
- [src/Arch/X86/Analysis/StrcpyChainRewriter.cs](src/Arch/X86/Analysis/StrcpyChainRewriter.cs)
- [src/Arch/X86/Analysis/X86AnalysisFactory.cs](src/Arch/X86/Analysis/X86AnalysisFactory.cs)
- [src/Arch/X86/Analysis/X86FrameApplicationBuilder.cs](src/Arch/X86/Analysis/X86FrameApplicationBuilder.cs)
- [src/Arch/X86/Assembler/X86Assembler.cs](src/Arch/X86/Assembler/X86Assembler.cs)
- [src/Arch/X86/AttAssemblyRenderer.cs](src/Arch/X86/AttAssemblyRenderer.cs)
- [src/Arch/X86/Disassembler/InstructionSet.cs](src/Arch/X86/Disassembler/InstructionSet.cs)
- [src/Arch/X86/Disassembler/X86Disassembler.Decoders.cs](src/Arch/X86/Disassembler/X86Disassembler.Decoders.cs)
- [src/Arch/X86/Disassembler/X86Disassembler.Groups.cs](src/Arch/X86/Disassembler/X86Disassembler.Groups.cs)
- [src/Arch/X86/Disassembler/X86Disassembler.OneByte.cs](src/Arch/X86/Disassembler/X86Disassembler.OneByte.cs)
- [src/Arch/X86/Disassembler/X86Disassembler.TwoByte.cs](src/Arch/X86/Disassembler/X86Disassembler.TwoByte.cs)
- [src/Arch/X86/Disassembler/X86Disassembler.cs](src/Arch/X86/Disassembler/X86Disassembler.cs)
- [src/Arch/X86/Emulator/X86Emulator.cs](src/Arch/X86/Emulator/X86Emulator.cs)
- [src/Arch/X86/Emulator/X86Protected32Emulator.cs](src/Arch/X86/Emulator/X86Protected32Emulator.cs)
- [src/Arch/X86/Emulator/X86RealModeEmulator.cs](src/Arch/X86/Emulator/X86RealModeEmulator.cs)
- [src/Arch/X86/Mnemonic.cs](src/Arch/X86/Mnemonic.cs)
- [src/Arch/X86/ProcessorMode.cs](src/Arch/X86/ProcessorMode.cs)
- [src/Arch/X86/Registers.cs](src/Arch/X86/Registers.cs)
- [src/Arch/X86/Rewriter/X86Rewriter.Alu.cs](src/Arch/X86/Rewriter/X86Rewriter.Alu.cs)
- [src/Arch/X86/Rewriter/X86Rewriter.Control.cs](src/Arch/X86/Rewriter/X86Rewriter.Control.cs)
- [src/Arch/X86/Rewriter/X86Rewriter.Ext.cs](src/Arch/X86/Rewriter/X86Rewriter.Ext.cs)
- [src/Arch/X86/Rewriter/X86Rewriter.Fpu.cs](src/Arch/X86/Rewriter/X86Rewriter.Fpu.cs)
- [src/Arch/X86/Rewriter/X86Rewriter.Mask.cs](src/Arch/X86/Rewriter/X86Rewriter.Mask.cs)
- [src/Arch/X86/Rewriter/X86Rewriter.Sse.cs](src/Arch/X86/Rewriter/X86Rewriter.Sse.cs)
- [src/Arch/X86/Rewriter/X86Rewriter.StringIntrinsics.cs](src/Arch/X86/Rewriter/X86Rewriter.StringIntrinsics.cs)
- [src/Arch/X86/Rewriter/X86Rewriter.cs](src/Arch/X86/Rewriter/X86Rewriter.cs)
- [src/Arch/X86/ThisCallConvention.cs](src/Arch/X86/ThisCallConvention.cs)
- [src/Arch/X86/X86AssemblyRenderer.cs](src/Arch/X86/X86AssemblyRenderer.cs)
- [src/Arch/X86/X86CallingConvention.cs](src/Arch/X86/X86CallingConvention.cs)
- [src/Arch/X86/X86Instruction.cs](src/Arch/X86/X86Instruction.cs)
- [src/Arch/X86/X86ProcessorArchitecture.cs](src/Arch/X86/X86ProcessorArchitecture.cs)
- [src/Arch/X86/X86State.cs](src/Arch/X86/X86State.cs)
- [src/Core/AddressRange.cs](src/Core/AddressRange.cs)
- [src/Core/Analysis/README.md](src/Core/Analysis/README.md)
- [src/Core/Graphs/GraphValidator.cs](src/Core/Graphs/GraphValidator.cs)
- [src/Core/IProcessorArchitecture.cs](src/Core/IProcessorArchitecture.cs)
- [src/Core/Machine/IRewriterHost.cs](src/Core/Machine/IRewriterHost.cs)
- [src/Core/Output/Dumper.cs](src/Core/Output/Dumper.cs)
- [src/Core/Output/FormatterInstructionWriter.cs](src/Core/Output/FormatterInstructionWriter.cs)
- [src/Core/Output/IMemoryFormatterOutput.cs](src/Core/Output/IMemoryFormatterOutput.cs)
- [src/Core/Output/MemoryFormatter.cs](src/Core/Output/MemoryFormatter.cs)
- [src/Core/Output/TextMemoryFormatterOutput.cs](src/Core/Output/TextMemoryFormatterOutput.cs)
- [src/Core/Services/ITestGenerationService.cs](src/Core/Services/ITestGenerationService.cs)
- [src/Decompiler/Analysis/SccWorker.cs](src/Decompiler/Analysis/SccWorker.cs)
- [src/Decompiler/Analysis/SsaMutator.cs](src/Decompiler/Analysis/SsaMutator.cs)
- [src/Decompiler/Services/TestGenerationService.cs](src/Decompiler/Services/TestGenerationService.cs)
- [src/Environments/AtariTOS/TOSCallingConvention.cs](src/Environments/AtariTOS/TOSCallingConvention.cs)
- [src/Environments/RT11/Rt11CallingConvention.cs](src/Environments/RT11/Rt11CallingConvention.cs)
- [src/Environments/SysV/ArchSpecific/ArmCallingConvention.cs](src/Environments/SysV/ArchSpecific/ArmCallingConvention.cs)
- [src/Environments/SysV/ArchSpecific/M68kCallingConvention.cs](src/Environments/SysV/ArchSpecific/M68kCallingConvention.cs)
- [src/Environments/SysV/ArchSpecific/PowerPcCallingConvention.cs](src/Environments/SysV/ArchSpecific/PowerPcCallingConvention.cs)
- [src/Environments/SysV/ArchSpecific/SparcCallingConvention.cs](src/Environments/SysV/ArchSpecific/SparcCallingConvention.cs)
- [src/Environments/SysV/ArchSpecific/X86_64CallingConvention.cs](src/Environments/SysV/ArchSpecific/X86_64CallingConvention.cs)
- [src/Gui/Services/ILowLevelViewService.cs](src/Gui/Services/ILowLevelViewService.cs)
- [src/UnitTests/Arch/Pdp/Memory/Word36MemoryAreaTests.cs](src/UnitTests/Arch/Pdp/Memory/Word36MemoryAreaTests.cs)
- [src/UnitTests/Arch/UnitTestGenerationService.cs](src/UnitTests/Arch/UnitTestGenerationService.cs)
- [src/UnitTests/Arch/X86/Analysis/FstswAnalysisTests.cs](src/UnitTests/Arch/X86/Analysis/FstswAnalysisTests.cs)
- [src/UnitTests/Arch/X86/Assembler/AssembleFragmentTests.cs](src/UnitTests/Arch/X86/Assembler/AssembleFragmentTests.cs)
- [src/UnitTests/Arch/X86/Assembler/AssemblerBasic.cs](src/UnitTests/Arch/X86/Assembler/AssemblerBasic.cs)
- [src/UnitTests/Arch/X86/Assembler/IntelCodeAssemblerTests.cs](src/UnitTests/Arch/X86/Assembler/IntelCodeAssemblerTests.cs)
- [src/UnitTests/Arch/X86/Disassembler/X86DisassemblerTests.cs](src/UnitTests/Arch/X86/Disassembler/X86DisassemblerTests.cs)
- [src/UnitTests/Arch/X86/Disassembler/X86Disassembler_8086_Tests.cs](src/UnitTests/Arch/X86/Disassembler/X86Disassembler_8086_Tests.cs)
- [src/UnitTests/Arch/X86/Disassembler/X86Disassembler_apx_Tests.cs](src/UnitTests/Arch/X86/Disassembler/X86Disassembler_apx_Tests.cs)
- [src/UnitTests/Arch/X86/Rewriter/X86Rewriter_32bitTests.cs](src/UnitTests/Arch/X86/Rewriter/X86Rewriter_32bitTests.cs)
- [src/UnitTests/Arch/X86/Rewriter/X86Rewriter_64bitTests.cs](src/UnitTests/Arch/X86/Rewriter/X86Rewriter_64bitTests.cs)
- [src/UnitTests/Core/Output/DumperTests.cs](src/UnitTests/Core/Output/DumperTests.cs)
- [src/UnitTests/Core/ProcedureStateTests.cs](src/UnitTests/Core/ProcedureStateTests.cs)
- [src/UnitTests/Decompiler/Scanning/Scanner.M68kTests.cs](src/UnitTests/Decompiler/Scanning/Scanner.M68kTests.cs)
- [src/UnitTests/Mocks/FakeArchitecture.cs](src/UnitTests/Mocks/FakeArchitecture.cs)
- [src/UserInterfaces/WindowsForms/Controls/ImageMapView.Painter.cs](src/UserInterfaces/WindowsForms/Controls/ImageMapView.Painter.cs)
- [src/UserInterfaces/WindowsForms/Controls/ImageMapView.cs](src/UserInterfaces/WindowsForms/Controls/ImageMapView.cs)
- [src/UserInterfaces/WindowsForms/Controls/MemoryControl.cs](src/UserInterfaces/WindowsForms/Controls/MemoryControl.cs)
- [src/tests/Fragments/regressions/r00568.asm](src/tests/Fragments/regressions/r00568.asm)

</details>



This page documents the x86 processor architecture implementation in the Reko decompiler. It covers the core components, addressing models, register sets, and instruction handling specific to the Intel x86 family of processors (16, 32, and 64-bit).

## Core Components

The x86 architecture implementation in Reko is based on a hierarchical structure that supports different processor modes (16-bit, 32-bit, and 64-bit), addressing models, and instruction set extensions. The primary components are:

```mermaid
classDiagram
    class IProcessorArchitecture {
        <<interface>>
        +CreateDisassembler(imageReader)
        +CreateRewriter(rdr, state, binder, host)
        +CreateAssembler(asmDialect)
        +GetRegisters()
    }
    
    class ProcessorArchitecture {
        <<abstract>>
        +Endianness
        +FramePointerType
        +PointerType
        +WordWidth
    }
    
    class IntelArchitecture {
        -ProcessorMode mode
        -Decoder[] rootDecoders
        +Registers RegisterBank
        +CreateDisassemblerImpl()
        +CreateEmulator()
    }
    
    class ProcessorMode {
        <<abstract>>
        +WordWidth
        +FramePointerType
        +PointerType
        +CreateDisassembler()
        +CreateStackAccess()
        +CreateOperandRewriter()
    }
    
    class RealMode
    class FlatMode32
    class FlatMode64
    
    IProcessorArchitecture <|.. ProcessorArchitecture
    ProcessorArchitecture <|-- IntelArchitecture
    ProcessorMode <|-- RealMode
    ProcessorMode <|-- FlatMode32
    ProcessorMode <|-- FlatMode64
    IntelArchitecture *-- ProcessorMode
```

The `IntelArchitecture` class is the main entry point for x86 support. It leverages the `ProcessorMode` hierarchy to specialize behavior for different modes (e.g., `RealMode` for 16-bit, `FlatMode64` for x64). It implements `IProcessorArchitecture` to provide the core services required by the decompiler pipeline.

Sources: [src/Core/IProcessorArchitecture.cs:43-174](), [src/Arch/X86/X86ProcessorArchitecture.cs:66-90](), [src/Arch/X86/ProcessorMode.cs:39-44]()

## Processor Modes and Addressing

The x86 architecture supports multiple operating modes that affect addressing capabilities, register availability, and instruction behavior. Reko implements these as `ProcessorMode` subclasses:

| Mode | Word Width | Pointer Type | Implementation Class |
|------|------------|--------------|----------------------|
| Real Mode | 16-bit | Ptr16 | `RealMode` |
| Protected 32-bit | 32-bit | Ptr32 | `FlatMode32` |
| Protected 64-bit | 64-bit | Ptr64 | `FlatMode64` |

### Address Calculation
Address calculation varies significantly between modes. The `ProcessorMode` class provides methods to resolve segmented or linear addresses:
*   `MakeAddressFromSegOffset`: Used in segmented modes to calculate an address from a segment register and an offset [src/Arch/X86/ProcessorMode.cs:63-66]().
*   `CreateStackAccess`: Generates an `Expression` representing a stack memory access, often involving segment registers like `ss` in 16/32-bit modes [src/Arch/X86/ProcessorMode.cs:93-100]().

Sources: [src/Arch/X86/ProcessorMode.cs:39-74](), [src/Arch/X86/ProcessorMode.cs:93-100](), [src/Arch/X86/X86ProcessorArchitecture.cs:72-88]()

## Register Sets

Reko models the extensive evolution of x86 registers, from the 8-bit registers of the 8086 to the 512-bit ZMM registers of AVX-512. Registers are managed via the `RegisterBank` and `Registers` classes.

```mermaid
graph TD
    subgraph "General Purpose (GPR)"
        RAX["RAX / EAX / AX / AL / AH"]
        RBX["RBX / EBX / BX / BL / BH"]
        RCX["RCX / ECX / CX / CL / CH"]
        RDX["RDX / EDX / DX / DL / DH"]
        RSI["RSI / ESI / SI"]
        RDI["RDI / EDI / DI"]
        RSP["RSP / ESP / SP"]
        RBP["RBP / EBP / BP"]
        R8_15["R8 - R15 (x64)"]
    end
    
    subgraph "Segment & Special"
        SEG["CS, DS, ES, SS, FS, GS"]
        CR["CR0 - CR8 (Control)"]
        DR["DR0 - DR7 (Debug)"]
        FLAGS["EFLAGS / RFLAGS"]
    end
    
    subgraph "SIMD / Vector"
        XMM["XMM0 - XMM31 (128-bit)"]
        YMM["YMM0 - YMM31 (256-bit)"]
        ZMM["ZMM0 - ZMM31 (512-bit)"]
    end
```

The `X86State` class tracks the values of these registers during analysis, using `ulong[]` for standard registers and `BigInteger[]` for vector (XMM/YMM) registers to accommodate large widths [src/Arch/X86/X86State.cs:36-41]().

Sources: [src/Arch/X86/Registers.cs:34-150](), [src/Arch/X86/X86State.cs:34-54](), [src/Arch/X86/X86ProcessorArchitecture.cs:90-90]()

## Instruction Disassembly and Rewriting

The x86 implementation uses a two-stage process to convert binary machine code into Reko's intermediate representation (RTL).

### 1. Disassembly
The `X86Disassembler` decodes bytes into `X86Instruction` objects. These objects store the `Mnemonic`, `DataWidth`, `AddressWidth`, and any prefixes (like `rep` or EVEX masks) [src/Arch/X86/X86Instruction.cs:30-62]().

### 2. Rewriting
The `X86Rewriter` translates `X86Instruction` objects into `RtlInstructionCluster`s. It handles:
*   **ALU Operations**: Standard arithmetic (ADD, SUB, ADC) [src/Arch/X86/Rewriter/X86Rewriter.cs:101-103]().
*   **SIMD/Vector**: SSE and AVX operations (ADDPS, VADDSS) [src/Arch/X86/Rewriter/X86Rewriter.cs:104-111]().
*   **Intrinsics**: Complex instructions like AES encryption or string operations [src/Arch/X86/Rewriter/X86Rewriter.cs:115-121]().
*   **Condition Codes**: Updates the `eflags` register based on instruction results [src/Arch/X86/X86Instruction.cs:113-186]().

Sources: [src/Arch/X86/X86Instruction.cs:30-77](), [src/Arch/X86/Rewriter/X86Rewriter.cs:42-140](), [src/Arch/X86/X86ProcessorArchitecture.cs:168-171]()

## Floating Point Unit (FPU)

The x87 FPU implementation handles the stack-based register model (ST(0)-ST(7)).
*   **Stack Access**: The FPU stack is modeled using a virtual `Top` register and the `ST` memory identifier [src/Arch/X86/X86ProcessorArchitecture.cs:184-200]().
*   **Status Flags**: FPU-specific condition codes (C0, C1, C2, C3) are modeled for instructions like `FSTSW` [src/Arch/X86/Registers.cs:88-91]().

Sources: [src/Arch/X86/X86ProcessorArchitecture.cs:184-200](), [src/Arch/X86/Registers.cs:85-91]()

## x86 Assembler

Reko includes a `X86Assembler` capable of generating x86 machine code. This is used for:
1.  **Code Mutation/Patching**: Modifying existing binaries (e.g., replacing code with NOPs) [src/Arch/X86/Assembler/X86Assembler.cs:94-117]().
2.  **Binary Generation**: Creating a `Program` instance from scratch [src/Arch/X86/Assembler/X86Assembler.cs:133-146]().

The assembler supports different dialects (Intel, AT&T, NASM) via the `X86AssemblyRenderer` [src/Arch/X86/X86Instruction.cs:95-108]().

Sources: [src/Arch/X86/Assembler/X86Assembler.cs:40-146](), [src/Arch/X86/X86Instruction.cs:89-108](), [src/Arch/X86/X86ProcessorArchitecture.cs:103-106]()

## Calling Conventions

The architecture provides specialized support for various x86 calling conventions via `ICallingConvention` and `X86FrameApplicationBuilder`. Supported conventions include:
*   `cdecl`, `stdcall`, `fastcall`.
*   `ThisCallConvention`: Used for C++ member functions [src/Arch/X86/ThisCallConvention.cs]().
*   `X86_64CallingConvention`: The System V AMD64 ABI [src/Environments/SysV/ArchSpecific/X86_64CallingConvention.cs]().

Sources: [src/Arch/X86/X86ProcessorArchitecture.cs:130-133](), [src/Arch/X86/X86CallingConvention.cs]()

---

# Page: ARM Architecture

# ARM Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Arch/Arm/AArch32/A32Disassembler.Decoders.cs](src/Arch/Arm/AArch32/A32Disassembler.Decoders.cs)
- [src/Arch/Arm/AArch32/A32Disassembler.cs](src/Arch/Arm/AArch32/A32Disassembler.cs)
- [src/Arch/Arm/AArch32/AArch32Instruction.cs](src/Arch/Arm/AArch32/AArch32Instruction.cs)
- [src/Arch/Arm/AArch32/AArch32Operand.cs](src/Arch/Arm/AArch32/AArch32Operand.cs)
- [src/Arch/Arm/AArch32/ArmRewriter.Alu.cs](src/Arch/Arm/AArch32/ArmRewriter.Alu.cs)
- [src/Arch/Arm/AArch32/ArmRewriter.System.cs](src/Arch/Arm/AArch32/ArmRewriter.System.cs)
- [src/Arch/Arm/AArch32/ArmRewriter.Vector.cs](src/Arch/Arm/AArch32/ArmRewriter.Vector.cs)
- [src/Arch/Arm/AArch32/ArmRewriter.cs](src/Arch/Arm/AArch32/ArmRewriter.cs)
- [src/Arch/Arm/AArch32/ArmVectorData.cs](src/Arch/Arm/AArch32/ArmVectorData.cs)
- [src/Arch/Arm/AArch32/T32Disassembler.Decoder.cs](src/Arch/Arm/AArch32/T32Disassembler.Decoder.cs)
- [src/Arch/Arm/AArch32/T32Disassembler.cs](src/Arch/Arm/AArch32/T32Disassembler.cs)
- [src/Arch/Arm/AArch64.cs](src/Arch/Arm/AArch64.cs)
- [src/Arch/Arm/AArch64/A64Rewriter.Alu.cs](src/Arch/Arm/AArch64/A64Rewriter.Alu.cs)
- [src/Arch/Arm/AArch64/A64Rewriter.Control.cs](src/Arch/Arm/AArch64/A64Rewriter.Control.cs)
- [src/Arch/Arm/AArch64/A64Rewriter.Fpu.cs](src/Arch/Arm/AArch64/A64Rewriter.Fpu.cs)
- [src/Arch/Arm/AArch64/A64Rewriter.System.cs](src/Arch/Arm/AArch64/A64Rewriter.System.cs)
- [src/Arch/Arm/AArch64/A64Rewriter.Vector.cs](src/Arch/Arm/AArch64/A64Rewriter.Vector.cs)
- [src/Arch/Arm/AArch64/A64Rewriter.cs](src/Arch/Arm/AArch64/A64Rewriter.cs)
- [src/Arch/Arm/AArch64/AArch64Disassembler.Decoders.cs](src/Arch/Arm/AArch64/AArch64Disassembler.Decoders.cs)
- [src/Arch/Arm/AArch64/AArch64Disassembler.cs](src/Arch/Arm/AArch64/AArch64Disassembler.cs)
- [src/Arch/Arm/AArch64/AArch64Instruction.cs](src/Arch/Arm/AArch64/AArch64Instruction.cs)
- [src/Arch/Arm/AArch64/BarrierOperand.cs](src/Arch/Arm/AArch64/BarrierOperand.cs)
- [src/Arch/Arm/AArch64/MemoryOperand.cs](src/Arch/Arm/AArch64/MemoryOperand.cs)
- [src/Arch/Arm/AArch64/Mnemonic.cs](src/Arch/Arm/AArch64/Mnemonic.cs)
- [src/Arch/Arm/AArch64/VectorMultipleRegisterOperand.cs](src/Arch/Arm/AArch64/VectorMultipleRegisterOperand.cs)
- [src/Arch/Arm/AArch64/VectorRegisterOperand.cs](src/Arch/Arm/AArch64/VectorRegisterOperand.cs)
- [src/Arch/Arm/Arm.csproj](src/Arch/Arm/Arm.csproj)
- [src/Arch/Arm/Arm32Architecture.cs](src/Arch/Arm/Arm32Architecture.cs)
- [src/Arch/Arm/ThumbProcessorArchitecture.cs](src/Arch/Arm/ThumbProcessorArchitecture.cs)
- [src/Arch/Sparc/SparcArchitecture.cs](src/Arch/Sparc/SparcArchitecture.cs)
- [src/Gui/Controls/IComboBox.cs](src/Gui/Controls/IComboBox.cs)
- [src/Native/ArmNative/Arm32Disassembler.cpp](src/Native/ArmNative/Arm32Disassembler.cpp)
- [src/Native/ArmNative/ArmRewriter.Alu.cpp](src/Native/ArmNative/ArmRewriter.Alu.cpp)
- [src/Native/ArmNative/ArmRewriter.System.cpp](src/Native/ArmNative/ArmRewriter.System.cpp)
- [src/Native/ArmNative/ArmRewriter.Vector.cpp](src/Native/ArmNative/ArmRewriter.Vector.cpp)
- [src/Native/ArmNative/ArmRewriter.cpp](src/Native/ArmNative/ArmRewriter.cpp)
- [src/Native/ArmNative/ArmRewriter.h](src/Native/ArmNative/ArmRewriter.h)
- [src/Native/ArmNative/NativeInstruction.h](src/Native/ArmNative/NativeInstruction.h)
- [src/Native/ArmNative/ThumbArchitecture.cpp](src/Native/ArmNative/ThumbArchitecture.cpp)
- [src/Native/ArmNative/ThumbDisassembler.cpp](src/Native/ArmNative/ThumbDisassembler.cpp)
- [src/Native/ArmNative/ThumbRewriter.Alu.cpp](src/Native/ArmNative/ThumbRewriter.Alu.cpp)
- [src/Native/ArmNative/ThumbRewriter.System.cpp](src/Native/ArmNative/ThumbRewriter.System.cpp)
- [src/Native/ArmNative/ThumbRewriter.cpp](src/Native/ArmNative/ThumbRewriter.cpp)
- [src/Native/ArmNative/ThumbRewriter.h](src/Native/ArmNative/ThumbRewriter.h)
- [src/Native/ArmNative/functions.h](src/Native/ArmNative/functions.h)
- [src/Native/ArmNative/stdafx.cpp](src/Native/ArmNative/stdafx.cpp)
- [src/UnitTests/Arch/Arm/A32DisassemblerTests.cs](src/UnitTests/Arch/Arm/A32DisassemblerTests.cs)
- [src/UnitTests/Arch/Arm/A64RewriterTests.cs](src/UnitTests/Arch/Arm/A64RewriterTests.cs)
- [src/UnitTests/Arch/Arm/AArch64DisassemblerTests.cs](src/UnitTests/Arch/Arm/AArch64DisassemblerTests.cs)
- [src/UnitTests/Arch/Arm/ArmRewriterTests.cs](src/UnitTests/Arch/Arm/ArmRewriterTests.cs)
- [src/UnitTests/Arch/Arm/T32DisassemblerTests.cs](src/UnitTests/Arch/Arm/T32DisassemblerTests.cs)
- [src/UnitTests/Arch/Arm/T32RewriterTests.cs](src/UnitTests/Arch/Arm/T32RewriterTests.cs)
- [src/UserInterfaces/WindowsForms/PropertyOptionsGridAdapter.cs](src/UserInterfaces/WindowsForms/PropertyOptionsGridAdapter.cs)
- [src/UserInterfaces/WindowsForms/ToolStripComboBoxWrapper.cs](src/UserInterfaces/WindowsForms/ToolStripComboBoxWrapper.cs)

</details>



This document provides a comprehensive overview of how the Reko decompiler supports ARM-based architectures. It covers the implementation of ARM32 (AArch32), Thumb (T32), and ARM64 (AArch64) instruction sets, detailing the components responsible for disassembly, rewriting, and architecture-specific features. For information about general decompilation flow, see [Decompilation Pipeline](#2).

## ARM Architecture Support Overview

Reko implements support for three main ARM variants through the `IProcessorArchitecture` interface [src/Arch/Arm/Arm32Architecture.cs:47-47]().

```mermaid
graph TD
    subgraph "ARM Architecture Support"
        ArmArch["ARM Architecture"]

        subgraph "AArch32 (ARM32)"
            Arm32Arch["Arm32Architecture"]
            A32Dasm["A32Disassembler"]
            A32Inst["A32Instruction"]
            ArmRw["ArmRewriter"]
        end

        subgraph "Thumb (T32)"
            ThumbArch["ThumbArchitecture"]
            T32Dasm["T32Disassembler"]
            T32Inst["T32Instruction"]
            ThumbRw["ArmRewriter (for Thumb)"]
        end

        subgraph "AArch64 (ARM64)"
            Arm64Arch["Arm64Architecture"]
            A64Dasm["AArch64Disassembler"]
            A64Inst["AArch64Instruction"]
            A64Rw["A64Rewriter"]
        end

        ArmArch --> Arm32Arch
        ArmArch --> ThumbArch
        ArmArch --> Arm64Arch

        Arm32Arch --> A32Dasm
        A32Dasm --> A32Inst
        Arm32Arch --> ArmRw
        A32Inst --> ArmRw

        ThumbArch --> T32Dasm
        T32Dasm --> T32Inst
        ThumbArch --> ThumbRw
        T32Inst --> ThumbRw

        Arm64Arch --> A64Dasm
        A64Dasm --> A64Inst
        Arm64Arch --> A64Rw
        A64Inst --> A64Rw
    end
```

Sources:
- [src/Arch/Arm/Arm32Architecture.cs:47-47]()
- [src/Arch/Arm/ThumbProcessorArchitecture.cs:33-33]()
- [src/Arch/Arm/AArch64.cs:34-34]()
- [src/Arch/Arm/Arm.csproj:7-8]()

## Architecture Implementations

Reko provides separate architecture implementations for each ARM variant. Each implements the `IProcessorArchitecture` interface with specialized functionality.

```mermaid
classDiagram
    class IProcessorArchitecture {
        <<interface>>
        +CreateDisassembler()
        +CreateRewriter()
        +GetRegisters()
        +GetCallingConvention()
    }
    
    class Arm32Architecture {
        +CreateDisassembler()
        +CreateRewriter()
    }
    
    class ThumbArchitecture {
        +CreateDisassembler()
        +CreateRewriter()
    }
    
    class Arm64Architecture {
        +CreateDisassembler()
        +CreateRewriter()
    }
    
    IProcessorArchitecture <|.. Arm32Architecture
    IProcessorArchitecture <|.. ThumbArchitecture
    IProcessorArchitecture <|.. Arm64Architecture
    
    class Disassembler {
        <<interface>>
        +DisassembleInstruction()
    }
    
    class A32Disassembler {
        +DisassembleInstruction()
    }
    
    class T32Disassembler {
        +DisassembleInstruction()
    }
    
    class AArch64Disassembler {
        +DisassembleInstruction()
    }
    
    Disassembler <|.. A32Disassembler
    Disassembler <|.. T32Disassembler
    Disassembler <|.. AArch64Disassembler
    
    Arm32Architecture --> A32Disassembler : creates
    ThumbArchitecture --> T32Disassembler : creates
    Arm64Architecture --> AArch64Disassembler : creates
```

### ARM32 Architecture (Arm32Architecture)

The 32-bit ARM architecture implementation provides the entry point for AArch32 analysis. It creates the `A32Disassembler` [src/Arch/Arm/AArch32/A32Disassembler.cs:52-57]() and `ArmRewriter` [src/Arch/Arm/AArch32/ArmRewriter.cs:49-51]().

Sources:
- [src/Arch/Arm/Arm32Architecture.cs:47-47]()
- [src/Arch/Arm/AArch32/A32Disassembler.cs:52-57]()
- [src/Arch/Arm/AArch32/ArmRewriter.cs:49-51]()

### Thumb Architecture (ThumbArchitecture)

The Thumb architecture implementation builds upon AArch32 concepts but utilizes a specialized `T32Disassembler` [src/Arch/Arm/AArch32/T32Disassembler.cs:59-66]() to handle the variable-length (16-bit and 32-bit) instruction encodings. It specifically handles Thumb-specific features like `it` (If-Then) blocks [src/Arch/Arm/AArch32/T32Disassembler.cs:85-91]().

Sources:
- [src/Arch/Arm/ThumbProcessorArchitecture.cs:33-33]()
- [src/Arch/Arm/AArch32/T32Disassembler.cs:59-66]()

### ARM64 Architecture (Arm64Architecture)

The 64-bit ARM architecture implementation handles AArch64 binaries, providing access to 64-bit registers (X0-X30) and NEON vector registers (V0-V31). It creates the `AArch64Disassembler` [src/Arch/Arm/AArch64/AArch64Disassembler.cs:51-56]() and `A64Rewriter` [src/Arch/Arm/AArch64/A64Rewriter.cs:41-47]().

Sources:
- [src/Arch/Arm/AArch64.cs:34-34]()
- [src/Arch/Arm/AArch64/AArch64Disassembler.cs:51-56]()

## Instruction Representation

Reko uses a hierarchy of instruction classes to represent ARM instructions:

```mermaid
classDiagram
    class MachineInstruction {
        +Address
        +Length
        +InstructionClass
    }
    
    class AArch32Instruction {
        +Mnemonic
        +Operands[]
        +Condition
        +SetFlags
    }
    
    class A32Instruction {
        +ShiftType
        +ShiftValue
        +Writeback
        +UserStmLdm
        +vector_data
    }
    
    class T32Instruction {
        +Wide
    }
    
    class AArch64Instruction {
        +Mnemonic
        +Operands[]
        +ShiftCode
        +ShiftAmount
        +VectorData
    }
    
    MachineInstruction <|-- AArch32Instruction
    AArch32Instruction <|-- A32Instruction
    AArch32Instruction <|-- T32Instruction
    MachineInstruction <|-- AArch64Instruction
```

Sources:
- [src/Arch/Arm/AArch32/AArch32Instruction.cs:31-31]()
- [src/Arch/Arm/AArch64/AArch64Instruction.cs:33-33]()

## Disassembly Process

The disassembly process converts binary code to architecture-specific instruction objects using a decoder-based approach.

```mermaid
sequenceDiagram
    participant Binary as "Binary Code"
    participant Arch as "Architecture"
    participant Disasm as "Disassembler"
    participant Decoder as "Decoder"
    participant State as "DasmState"
    participant Instr as "Instruction"
    
    Binary->>Arch: Load
    Arch->>Disasm: Create Disassembler
    
    loop For each instruction
        Binary->>Disasm: Read bytes
        Disasm->>State: Create new state
        Disasm->>Decoder: Decode bytes
        Decoder->>State: Populate state (ops, flags, etc.)
        State->>Instr: Create instruction
        Instr->>Disasm: Return instruction
    end
```

### Decoder Architecture

All ARM disassemblers use a `Decoder` system to handle complex encodings:

1. **MaskDecoder**: Matches bit patterns to select sub-decoders [src/Arch/Arm/AArch32/A32Disassembler.Decoders.cs:92-96]().
2. **InstrDecoder**: Creates instructions with specific mnemonics and operands [src/Arch/Arm/AArch32/A32Disassembler.Decoders.cs:58-71]().
3. **PcDecoder**: Special decoder for when a 4-bit field represents the PC register (0xF) [src/Arch/Arm/AArch32/A32Disassembler.Decoders.cs:107-120]().

For example, in `A32Disassembler`:
```csharp
public override AArch32Instruction? DisassembleInstruction()
{
    this.addr = rdr.Address;
    if (!rdr.TryReadUInt32(out uint wInstr))
        return null;
    this.state = new DasmState();
    var instr = rootDecoder.Decode(wInstr, this);
    instr.Address = this.addr;
    instr.Length = 4;
    return instr;
}
```
[src/Arch/Arm/AArch32/A32Disassembler.cs:59-71]()

Sources:
- [src/Arch/Arm/AArch32/A32Disassembler.cs:59-71]()
- [src/Arch/Arm/AArch32/A32Disassembler.Decoders.cs:58-142]()
- [src/Arch/Arm/AArch32/T32Disassembler.cs:68-93]()
- [src/Arch/Arm/AArch64/AArch64Disassembler.cs:58-69]()

### State Management

Disassemblers use a `DasmState` object to build up instruction components during disassembly:

```csharp
public class DasmState
{
    public InstrClass iclass;
    public Mnemonic mnemonic;
    public List<MachineOperand> ops = new List<MachineOperand>();
    public bool updateFlags = false;
    public bool writeback = false;
    // ...
    public AArch32Instruction MakeInstruction() { /* ... */ }
}
```
[src/Arch/Arm/AArch32/A32Disassembler.cs:78-126]()

Sources:
- [src/Arch/Arm/AArch32/A32Disassembler.cs:78-126]()
- [src/Arch/Arm/AArch32/T32Disassembler.cs:105-136]()
- [src/Arch/Arm/AArch64/AArch64Disassembler.cs:76-117]()

## Rewriting Process

The rewriting process converts instructions to RTL (Register Transfer Language). Each variant has specialized rewriters.

```mermaid
sequenceDiagram
    participant Arch as "Architecture"
    participant Disasm as "Disassembler"
    participant Instr as "Instruction"
    participant Rewriter as "Rewriter"
    participant RTL as "RTL Instructions"
    
    Arch->>Disasm: Disassemble
    loop For each instruction
        Disasm->>Instr: Create instruction
        Arch->>Rewriter: Feed instruction
        Rewriter->>Instr: Analyze instruction
        alt Based on mnemonic
            Rewriter->>Rewriter: RewriteAdd()
            Rewriter->>Rewriter: RewriteSub()
            Rewriter->>Rewriter: RewriteLdr()
        end
        Rewriter->>RTL: Generate RTL instructions
    end
```

### ARM Rewriter (ArmRewriter)

The `ArmRewriter` handles AArch32 and Thumb instructions. It translates mnemonics to RTL operations:

```csharp
switch (instr.Mnemonic)
{
    case Mnemonic.adc: RewriteAdcSbc(CommonOps.IAddC, false); break;
    case Mnemonic.add: RewriteBinOp(m.IAdd); break;
    case Mnemonic.b: RewriteB(false); break;
    // ...
}
```
[src/Arch/Arm/AArch32/ArmRewriter.cs:154-161]()

Sources:
- [src/Arch/Arm/AArch32/ArmRewriter.cs:36-174]()
- [src/Arch/Arm/AArch32/ArmRewriter.Alu.cs:31-57]()
- [src/Arch/Arm/AArch32/ArmRewriter.Vector.cs:30-96]()

### AArch64 Rewriter (A64Rewriter)

The `A64Rewriter` handles 64-bit ARM instruction semantics, including advanced SIMD operations [src/Arch/Arm/AArch64/A64Rewriter.Vector.cs]().

Sources:
- [src/Arch/Arm/AArch64/A64Rewriter.cs:41-63]()
- [src/Arch/Arm/AArch64/A64Rewriter.Alu.cs:38-62]()

## ARM-Specific Features

### Conditional Execution

ARM32 instructions are often conditional. `ArmRewriter` uses `ConditionalSkip` to emit a branch if the instruction's condition is not met [src/Arch/Arm/AArch32/ArmRewriter.cs:78-78]().

### Thumb IT Blocks

`T32Disassembler` maintains `itState` and `itCondition` to apply conditions to instructions within an `it` block [src/Arch/Arm/AArch32/T32Disassembler.cs:85-91]().

### SIMD and Vector Operations

Both AArch32 and AArch64 support NEON/SIMD. Reko models these using vector data types (e.g., `ArmVectorData.I8`, `ArmVectorData.F32`) [src/Arch/Arm/AArch32/A32Disassembler.cs:128-149]().

## Testing and Validation

Reko includes extensive unit tests to ensure correct disassembly and rewriting:

| Test Class | Target | Source |
|---|---|---|
| `ArmRewriterTests` | AArch32 Rewriting | [src/UnitTests/Arch/Arm/ArmRewriterTests.cs]() |
| `A32DisassemblerTests` | AArch32 Disassembly | [src/UnitTests/Arch/Arm/A32DisassemblerTests.cs]() |
| `T32RewriterTests` | Thumb Rewriting | [src/UnitTests/Arch/Arm/T32RewriterTests.cs]() |
| `A64RewriterTests` | AArch64 Rewriting | [src/UnitTests/Arch/Arm/A64RewriterTests.cs]() |
| `AArch64DisassemblerTests` | AArch64 Disassembly | [src/UnitTests/Arch/Arm/AArch64DisassemblerTests.cs]() |

Sources:
- [src/UnitTests/Arch/Arm/ArmRewriterTests.cs:29-30]()
- [src/UnitTests/Arch/Arm/A32DisassemblerTests.cs:115-116]()
- [src/UnitTests/Arch/Arm/T32RewriterTests.cs:35-35]()
- [src/UnitTests/Arch/Arm/A64RewriterTests.cs:31-31]()
- [src/UnitTests/Arch/Arm/AArch64DisassemblerTests.cs:30-30]()

---

# Page: Other Architectures

# Other Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Arch/Alpha/Alpha.csproj](src/Arch/Alpha/Alpha.csproj)
- [src/Arch/Alpha/AlphaArchitecture.cs](src/Arch/Alpha/AlphaArchitecture.cs)
- [src/Arch/Alpha/AlphaDisassembler.cs](src/Arch/Alpha/AlphaDisassembler.cs)
- [src/Arch/Alpha/AlphaInstruction.cs](src/Arch/Alpha/AlphaInstruction.cs)
- [src/Arch/Alpha/AlphaRewriter.Alu.cs](src/Arch/Alpha/AlphaRewriter.Alu.cs)
- [src/Arch/Alpha/AlphaRewriter.Control.cs](src/Arch/Alpha/AlphaRewriter.Control.cs)
- [src/Arch/Alpha/AlphaRewriter.Fpu.cs](src/Arch/Alpha/AlphaRewriter.Fpu.cs)
- [src/Arch/Alpha/AlphaRewriter.System.cs](src/Arch/Alpha/AlphaRewriter.System.cs)
- [src/Arch/Alpha/AlphaRewriter.cs](src/Arch/Alpha/AlphaRewriter.cs)
- [src/Arch/Alpha/MemoryOperand.cs](src/Arch/Alpha/MemoryOperand.cs)
- [src/Arch/Alpha/Registers.cs](src/Arch/Alpha/Registers.cs)
- [src/Arch/Arc/ARCompactArchitecture.cs](src/Arch/Arc/ARCompactArchitecture.cs)
- [src/Arch/Arc/ArcCondition.cs](src/Arch/Arc/ArcCondition.cs)
- [src/Arch/Arc/ArcDisassembler.cs](src/Arch/Arc/ArcDisassembler.cs)
- [src/Arch/Arc/ArcInstruction.cs](src/Arch/Arc/ArcInstruction.cs)
- [src/Arch/Arc/MemoryOperand.cs](src/Arch/Arc/MemoryOperand.cs)
- [src/Arch/Arc/Mnemonic.cs](src/Arch/Arc/Mnemonic.cs)
- [src/Arch/Arc/Registers.cs](src/Arch/Arc/Registers.cs)
- [src/Arch/Arm/AArch32/IndexedOperand.cs](src/Arch/Arm/AArch32/IndexedOperand.cs)
- [src/Arch/Arm/AArch32/MultiRegisterOperand.cs](src/Arch/Arm/AArch32/MultiRegisterOperand.cs)
- [src/Arch/Avr/Avr.csproj](src/Arch/Avr/Avr.csproj)
- [src/Arch/Avr/Avr32/Avr32Disassembler.cs](src/Arch/Avr/Avr32/Avr32Disassembler.cs)
- [src/Arch/Avr/Avr32/Avr32Instruction.cs](src/Arch/Avr/Avr32/Avr32Instruction.cs)
- [src/Arch/Avr/Avr32/Avr32Rewriter.cs](src/Arch/Avr/Avr32/Avr32Rewriter.cs)
- [src/Arch/Avr/Avr32/MemoryOperand.cs](src/Arch/Avr/Avr32/MemoryOperand.cs)
- [src/Arch/Avr/Avr32/Mnemonic.cs](src/Arch/Avr/Avr32/Mnemonic.cs)
- [src/Arch/Avr/Avr32/RegisterImmediateOperand.cs](src/Arch/Avr/Avr32/RegisterImmediateOperand.cs)
- [src/Arch/Avr/Avr32/Registers.cs](src/Arch/Avr/Avr32/Registers.cs)
- [src/Arch/Avr/Avr32Architecture.cs](src/Arch/Avr/Avr32Architecture.cs)
- [src/Arch/Avr/Avr8Architecture.cs](src/Arch/Avr/Avr8Architecture.cs)
- [src/Arch/Cil/Cil.csproj](src/Arch/Cil/Cil.csproj)
- [src/Arch/IA64/Completer.cs](src/Arch/IA64/Completer.cs)
- [src/Arch/IA64/IA64Architecture.cs](src/Arch/IA64/IA64Architecture.cs)
- [src/Arch/IA64/IA64Bundle.cs](src/Arch/IA64/IA64Bundle.cs)
- [src/Arch/IA64/IA64Disassembler.BDecoders.cs](src/Arch/IA64/IA64Disassembler.BDecoders.cs)
- [src/Arch/IA64/IA64Disassembler.FDecoders.cs](src/Arch/IA64/IA64Disassembler.FDecoders.cs)
- [src/Arch/IA64/IA64Disassembler.IDecoders.cs](src/Arch/IA64/IA64Disassembler.IDecoders.cs)
- [src/Arch/IA64/IA64Disassembler.MDecoders.cs](src/Arch/IA64/IA64Disassembler.MDecoders.cs)
- [src/Arch/IA64/IA64Disassembler.XDecoders.cs](src/Arch/IA64/IA64Disassembler.XDecoders.cs)
- [src/Arch/IA64/IA64Disassembler.cs](src/Arch/IA64/IA64Disassembler.cs)
- [src/Arch/IA64/IA64Instruction.cs](src/Arch/IA64/IA64Instruction.cs)
- [src/Arch/IA64/IA64Rewriter.Alu.cs](src/Arch/IA64/IA64Rewriter.Alu.cs)
- [src/Arch/IA64/IA64Rewriter.Control.cs](src/Arch/IA64/IA64Rewriter.Control.cs)
- [src/Arch/IA64/IA64Rewriter.Fpu.cs](src/Arch/IA64/IA64Rewriter.Fpu.cs)
- [src/Arch/IA64/IA64Rewriter.cs](src/Arch/IA64/IA64Rewriter.cs)
- [src/Arch/IA64/MemoryOperand.cs](src/Arch/IA64/MemoryOperand.cs)
- [src/Arch/IA64/Mnemonic.cs](src/Arch/IA64/Mnemonic.cs)
- [src/Arch/IA64/Registers.cs](src/Arch/IA64/Registers.cs)
- [src/Arch/MSP430/MSP430.csproj](src/Arch/MSP430/MSP430.csproj)
- [src/Arch/MSP430/MSP430Architecture.cs](src/Arch/MSP430/MSP430Architecture.cs)
- [src/Arch/MSP430/MSP430Disassembler.cs](src/Arch/MSP430/MSP430Disassembler.cs)
- [src/Arch/MSP430/MSP430Instruction.cs](src/Arch/MSP430/MSP430Instruction.cs)
- [src/Arch/MSP430/MemoryOperand.cs](src/Arch/MSP430/MemoryOperand.cs)
- [src/Arch/MSP430/Msp430Rewriter.cs](src/Arch/MSP430/Msp430Rewriter.cs)
- [src/Arch/MSP430/Registers.cs](src/Arch/MSP430/Registers.cs)
- [src/Arch/Microchip/Common/PICArchitecture.cs](src/Arch/Microchip/Common/PICArchitecture.cs)
- [src/Arch/Microchip/Common/PICArchitectureOptions.cs](src/Arch/Microchip/Common/PICArchitectureOptions.cs)
- [src/Arch/Microchip/Common/PICProcessorModel.cs](src/Arch/Microchip/Common/PICProcessorModel.cs)
- [src/Arch/Microchip/Common/PICProgramPostprocessor.cs](src/Arch/Microchip/Common/PICProgramPostprocessor.cs)
- [src/Arch/Microchip/Common/PICRegisterBitFieldStorage.cs](src/Arch/Microchip/Common/PICRegisterBitFieldStorage.cs)
- [src/Arch/Microchip/Common/PICRegisterContent.cs](src/Arch/Microchip/Common/PICRegisterContent.cs)
- [src/Arch/Microchip/Common/PICRegisterSizedUniqueAddress.cs](src/Arch/Microchip/Common/PICRegisterSizedUniqueAddress.cs)
- [src/Arch/Microchip/Common/PICRegisterStorage.cs](src/Arch/Microchip/Common/PICRegisterStorage.cs)
- [src/Arch/Microchip/Common/PICRegisterTraits.cs](src/Arch/Microchip/Common/PICRegisterTraits.cs)
- [src/Arch/Microchip/Common/PICRegisterUniqueAddress.cs](src/Arch/Microchip/Common/PICRegisterUniqueAddress.cs)
- [src/Arch/Microchip/Common/PICRegisters.cs](src/Arch/Microchip/Common/PICRegisters.cs)
- [src/Arch/Microchip/MicrochipPIC.csproj](src/Arch/Microchip/MicrochipPIC.csproj)
- [src/Arch/Microchip/PIC16/Basic/PIC16BasicRegisters.cs](src/Arch/Microchip/PIC16/Basic/PIC16BasicRegisters.cs)
- [src/Arch/Microchip/PIC16/Enhanced/PIC16EnhdRegisters.cs](src/Arch/Microchip/PIC16/Enhanced/PIC16EnhdRegisters.cs)
- [src/Arch/Microchip/PIC16/FullFeatured/PIC16FullRegisters.cs](src/Arch/Microchip/PIC16/FullFeatured/PIC16FullRegisters.cs)
- [src/Arch/Microchip/PIC16/PIC16MemoryDescriptor.cs](src/Arch/Microchip/PIC16/PIC16MemoryDescriptor.cs)
- [src/Arch/Microchip/PIC16/PIC16Registers.cs](src/Arch/Microchip/PIC16/PIC16Registers.cs)
- [src/Arch/Microchip/PIC16/PIC16State.cs](src/Arch/Microchip/PIC16/PIC16State.cs)
- [src/Arch/Microchip/PIC18/Egg/PIC18EggRegisters.cs](src/Arch/Microchip/PIC18/Egg/PIC18EggRegisters.cs)
- [src/Arch/Microchip/PIC18/Enhanced/PIC18EnhancedRegisters.cs](src/Arch/Microchip/PIC18/Enhanced/PIC18EnhancedRegisters.cs)
- [src/Arch/Microchip/PIC18/Legacy/PIC18LegacyRegisters.cs](src/Arch/Microchip/PIC18/Legacy/PIC18LegacyRegisters.cs)
- [src/Arch/Microchip/PIC18/PIC18MemoryDescriptor.cs](src/Arch/Microchip/PIC18/PIC18MemoryDescriptor.cs)
- [src/Arch/Mips/Decoder.cs](src/Arch/Mips/Decoder.cs)
- [src/Arch/Mips/DecoderFactory.cs](src/Arch/Mips/DecoderFactory.cs)
- [src/Arch/Mips/Mips.csproj](src/Arch/Mips/Mips.csproj)
- [src/Arch/Mips/MipsDisassembler.cs](src/Arch/Mips/MipsDisassembler.cs)
- [src/Arch/Mips/MipsInstruction.cs](src/Arch/Mips/MipsInstruction.cs)
- [src/Arch/Mips/MipsRewriter.Alu.cs](src/Arch/Mips/MipsRewriter.Alu.cs)
- [src/Arch/Mips/MipsRewriter.Control.cs](src/Arch/Mips/MipsRewriter.Control.cs)
- [src/Arch/Mips/MipsRewriter.Fpu.cs](src/Arch/Mips/MipsRewriter.Fpu.cs)
- [src/Arch/Mips/MipsRewriter.System.cs](src/Arch/Mips/MipsRewriter.System.cs)
- [src/Arch/Mips/MipsRewriter.cs](src/Arch/Mips/MipsRewriter.cs)
- [src/Arch/Mips/NanoMipsDisassembler.cs](src/Arch/Mips/NanoMipsDisassembler.cs)
- [src/Arch/Mos6502/Assembler.cs](src/Arch/Mos6502/Assembler.cs)
- [src/Arch/Mos6502/Mos6502.csproj](src/Arch/Mos6502/Mos6502.csproj)
- [src/Arch/Mos6502/Mos6502Architecture.cs](src/Arch/Mos6502/Mos6502Architecture.cs)
- [src/Arch/Mos6502/Mos6502Emulator.cs](src/Arch/Mos6502/Mos6502Emulator.cs)
- [src/Arch/OpenRISC/Aeon/AeonDisassembler.cs](src/Arch/OpenRISC/Aeon/AeonDisassembler.cs)
- [src/Arch/OpenRISC/Aeon/AeonEmulator.cs](src/Arch/OpenRISC/Aeon/AeonEmulator.cs)
- [src/Arch/OpenRISC/Aeon/AeonInstruction.cs](src/Arch/OpenRISC/Aeon/AeonInstruction.cs)
- [src/Arch/OpenRISC/Aeon/AeonRewriter.cs](src/Arch/OpenRISC/Aeon/AeonRewriter.cs)
- [src/Arch/OpenRISC/Aeon/Assembler/AeonAssembler.cs](src/Arch/OpenRISC/Aeon/Assembler/AeonAssembler.cs)
- [src/Arch/OpenRISC/Aeon/Assembler/AeonTextAssembler.cs](src/Arch/OpenRISC/Aeon/Assembler/AeonTextAssembler.cs)
- [src/Arch/OpenRISC/Aeon/Assembler/AssemblerDiagnostics.cs](src/Arch/OpenRISC/Aeon/Assembler/AssemblerDiagnostics.cs)
- [src/Arch/OpenRISC/Aeon/Assembler/ParsedOperand.cs](src/Arch/OpenRISC/Aeon/Assembler/ParsedOperand.cs)
- [src/Arch/OpenRISC/Aeon/Assembler/Relocation.cs](src/Arch/OpenRISC/Aeon/Assembler/Relocation.cs)
- [src/Arch/OpenRISC/Aeon/MemoryOperand.cs](src/Arch/OpenRISC/Aeon/MemoryOperand.cs)
- [src/Arch/OpenRISC/Aeon/Mnemonic.cs](src/Arch/OpenRISC/Aeon/Mnemonic.cs)
- [src/Arch/OpenRISC/Aeon/MovhiSequenceFuser.cs](src/Arch/OpenRISC/Aeon/MovhiSequenceFuser.cs)
- [src/Arch/OpenRISC/Aeon/Registers.cs](src/Arch/OpenRISC/Aeon/Registers.cs)
- [src/Arch/OpenRISC/AeonArchitecture.cs](src/Arch/OpenRISC/AeonArchitecture.cs)
- [src/Arch/OpenRISC/Or/MemoryOperand.cs](src/Arch/OpenRISC/Or/MemoryOperand.cs)
- [src/Arch/OpenRISC/Or/Mnemonic.cs](src/Arch/OpenRISC/Or/Mnemonic.cs)
- [src/Arch/PaRisc/ConditionOperand.cs](src/Arch/PaRisc/ConditionOperand.cs)
- [src/Arch/PaRisc/ConditionType.cs](src/Arch/PaRisc/ConditionType.cs)
- [src/Arch/PaRisc/PaRiscArchitecture.cs](src/Arch/PaRisc/PaRiscArchitecture.cs)
- [src/Arch/PaRisc/PaRiscDisassembler.cs](src/Arch/PaRisc/PaRiscDisassembler.cs)
- [src/Arch/PaRisc/PaRiscInstruction.cs](src/Arch/PaRisc/PaRiscInstruction.cs)
- [src/Arch/PaRisc/PaRiscRewriter.Alu.cs](src/Arch/PaRisc/PaRiscRewriter.Alu.cs)
- [src/Arch/PaRisc/PaRiscRewriter.Control.cs](src/Arch/PaRisc/PaRiscRewriter.Control.cs)
- [src/Arch/PaRisc/PaRiscRewriter.Fpu.cs](src/Arch/PaRisc/PaRiscRewriter.Fpu.cs)
- [src/Arch/PaRisc/PaRiscRewriter.System.cs](src/Arch/PaRisc/PaRiscRewriter.System.cs)
- [src/Arch/PaRisc/PaRiscRewriter.cs](src/Arch/PaRisc/PaRiscRewriter.cs)
- [src/Arch/PaRisc/PaRiscState.cs](src/Arch/PaRisc/PaRiscState.cs)
- [src/Arch/PaRisc/Registers.cs](src/Arch/PaRisc/Registers.cs)
- [src/Arch/Pdp/Pdp11/Assembler/Pdp11TextAssembler.cs](src/Arch/Pdp/Pdp11/Assembler/Pdp11TextAssembler.cs)
- [src/Arch/PowerPC/InstructionSet.cs](src/Arch/PowerPC/InstructionSet.cs)
- [src/Arch/PowerPC/Mnemonic.cs](src/Arch/PowerPC/Mnemonic.cs)
- [src/Arch/PowerPC/PowerPC.csproj](src/Arch/PowerPC/PowerPC.csproj)
- [src/Arch/PowerPC/PowerPcArchitecture.cs](src/Arch/PowerPC/PowerPcArchitecture.cs)
- [src/Arch/PowerPC/PowerPcDisassembler.cs](src/Arch/PowerPC/PowerPcDisassembler.cs)
- [src/Arch/PowerPC/PowerPcEmulator.cs](src/Arch/PowerPC/PowerPcEmulator.cs)
- [src/Arch/PowerPC/PowerPcRewriter.Alu.cs](src/Arch/PowerPC/PowerPcRewriter.Alu.cs)
- [src/Arch/PowerPC/PowerPcRewriter.Control.cs](src/Arch/PowerPC/PowerPcRewriter.Control.cs)
- [src/Arch/PowerPC/PowerPcRewriter.Fpu.cs](src/Arch/PowerPC/PowerPcRewriter.Fpu.cs)
- [src/Arch/PowerPC/PowerPcRewriter.Mem.cs](src/Arch/PowerPC/PowerPcRewriter.Mem.cs)
- [src/Arch/PowerPC/PowerPcRewriter.System.cs](src/Arch/PowerPC/PowerPcRewriter.System.cs)
- [src/Arch/PowerPC/PowerPcRewriter.Vector.cs](src/Arch/PowerPC/PowerPcRewriter.Vector.cs)
- [src/Arch/PowerPC/PowerPcRewriter.cs](src/Arch/PowerPC/PowerPcRewriter.cs)
- [src/Arch/PowerPC/XenonInstructionSet.cs](src/Arch/PowerPC/XenonInstructionSet.cs)
- [src/Arch/Qualcomm/HexagonDisassembler.cs](src/Arch/Qualcomm/HexagonDisassembler.cs)
- [src/Arch/Qualcomm/HexagonInstruction.cs](src/Arch/Qualcomm/HexagonInstruction.cs)
- [src/Arch/Qualcomm/HexagonRewriter.cs](src/Arch/Qualcomm/HexagonRewriter.cs)
- [src/Arch/RiscV/InstructionSet.cs](src/Arch/RiscV/InstructionSet.cs)
- [src/Arch/RiscV/MemoryOperand.cs](src/Arch/RiscV/MemoryOperand.cs)
- [src/Arch/RiscV/Mnemonic.cs](src/Arch/RiscV/Mnemonic.cs)
- [src/Arch/RiscV/RiscV.csproj](src/Arch/RiscV/RiscV.csproj)
- [src/Arch/RiscV/RiscVArchitecture.cs](src/Arch/RiscV/RiscVArchitecture.cs)
- [src/Arch/RiscV/RiscVAssemblyRenderer.cs](src/Arch/RiscV/RiscVAssemblyRenderer.cs)
- [src/Arch/RiscV/RiscVDisassembler.cs](src/Arch/RiscV/RiscVDisassembler.cs)
- [src/Arch/RiscV/RiscVInstruction.cs](src/Arch/RiscV/RiscVInstruction.cs)
- [src/Arch/RiscV/RiscVRewriter.Alu.cs](src/Arch/RiscV/RiscVRewriter.Alu.cs)
- [src/Arch/RiscV/RiscVRewriter.Control.cs](src/Arch/RiscV/RiscVRewriter.Control.cs)
- [src/Arch/RiscV/RiscVRewriter.Fpu.cs](src/Arch/RiscV/RiscVRewriter.Fpu.cs)
- [src/Arch/RiscV/RiscVRewriter.cs](src/Arch/RiscV/RiscVRewriter.cs)
- [src/Arch/RiscV/RiscVState.cs](src/Arch/RiscV/RiscVState.cs)
- [src/Arch/Sparc/ConditionCodeOperand.cs](src/Arch/Sparc/ConditionCodeOperand.cs)
- [src/Arch/Sparc/InstructionSet.cs](src/Arch/Sparc/InstructionSet.cs)
- [src/Arch/Sparc/Mnemonic.cs](src/Arch/Sparc/Mnemonic.cs)
- [src/Arch/Sparc/Registers.cs](src/Arch/Sparc/Registers.cs)
- [src/Arch/Sparc/Sparc.csproj](src/Arch/Sparc/Sparc.csproj)
- [src/Arch/Sparc/SparcDisassembler.cs](src/Arch/Sparc/SparcDisassembler.cs)
- [src/Arch/Sparc/SparcRewriter.Alu.cs](src/Arch/Sparc/SparcRewriter.Alu.cs)
- [src/Arch/Sparc/SparcRewriter.Control.cs](src/Arch/Sparc/SparcRewriter.Control.cs)
- [src/Arch/Sparc/SparcRewriter.Fpu.cs](src/Arch/Sparc/SparcRewriter.Fpu.cs)
- [src/Arch/Sparc/SparcRewriter.cs](src/Arch/Sparc/SparcRewriter.cs)
- [src/Arch/SuperH/InstructionSet.cs](src/Arch/SuperH/InstructionSet.cs)
- [src/Arch/SuperH/MemoryOperand.cs](src/Arch/SuperH/MemoryOperand.cs)
- [src/Arch/SuperH/Mnemonic.cs](src/Arch/SuperH/Mnemonic.cs)
- [src/Arch/SuperH/Registers.cs](src/Arch/SuperH/Registers.cs)
- [src/Arch/SuperH/SuperH.csproj](src/Arch/SuperH/SuperH.csproj)
- [src/Arch/SuperH/SuperHArchitecture.cs](src/Arch/SuperH/SuperHArchitecture.cs)
- [src/Arch/SuperH/SuperHDisassembler.cs](src/Arch/SuperH/SuperHDisassembler.cs)
- [src/Arch/SuperH/SuperHInstruction.cs](src/Arch/SuperH/SuperHInstruction.cs)
- [src/Arch/SuperH/SuperHRewriter.cs](src/Arch/SuperH/SuperHRewriter.cs)
- [src/Arch/Tlcs/Tlcs.csproj](src/Arch/Tlcs/Tlcs.csproj)
- [src/Arch/Tlcs/Tlcs90/Registers.cs](src/Arch/Tlcs/Tlcs90/Registers.cs)
- [src/Arch/Tlcs/Tlcs90/Tlcs90Disassembler.cs](src/Arch/Tlcs/Tlcs90/Tlcs90Disassembler.cs)
- [src/Arch/Tlcs/Tlcs90/Tlcs90Disassembler.dst.cs](src/Arch/Tlcs/Tlcs90/Tlcs90Disassembler.dst.cs)
- [src/Arch/Tlcs/Tlcs90/Tlcs90Disassembler.reg.cs](src/Arch/Tlcs/Tlcs90/Tlcs90Disassembler.reg.cs)
- [src/Arch/Tlcs/Tlcs90/Tlcs90Disassembler.src.cs](src/Arch/Tlcs/Tlcs90/Tlcs90Disassembler.src.cs)
- [src/Arch/Tlcs/Tlcs90/Tlcs90Instruction.cs](src/Arch/Tlcs/Tlcs90/Tlcs90Instruction.cs)
- [src/Arch/Tlcs/Tlcs90/Tlcs90Rewriter.Alu.cs](src/Arch/Tlcs/Tlcs90/Tlcs90Rewriter.Alu.cs)
- [src/Arch/Tlcs/Tlcs90/Tlcs90Rewriter.Control.cs](src/Arch/Tlcs/Tlcs90/Tlcs90Rewriter.Control.cs)
- [src/Arch/Tlcs/Tlcs90/Tlcs90Rewriter.cs](src/Arch/Tlcs/Tlcs90/Tlcs90Rewriter.cs)
- [src/Arch/Tlcs/Tlcs900/Tlcs900Disassembler.cs](src/Arch/Tlcs/Tlcs900/Tlcs900Disassembler.cs)
- [src/Arch/Tlcs/Tlcs900/Tlcs900Disassembler.dst.cs](src/Arch/Tlcs/Tlcs900/Tlcs900Disassembler.dst.cs)
- [src/Arch/Tlcs/Tlcs900/Tlcs900Disassembler.mem.cs](src/Arch/Tlcs/Tlcs900/Tlcs900Disassembler.mem.cs)
- [src/Arch/Tlcs/Tlcs900/Tlcs900Disassembler.reg.cs](src/Arch/Tlcs/Tlcs900/Tlcs900Disassembler.reg.cs)
- [src/Arch/Tlcs/Tlcs900/Tlcs900Instruction.cs](src/Arch/Tlcs/Tlcs900/Tlcs900Instruction.cs)
- [src/Arch/Tlcs/Tlcs900/Tlcs900Registers.cs](src/Arch/Tlcs/Tlcs900/Tlcs900Registers.cs)
- [src/Arch/Tlcs/Tlcs900/Tlcs900Rewriter.Alu.cs](src/Arch/Tlcs/Tlcs900/Tlcs900Rewriter.Alu.cs)
- [src/Arch/Tlcs/Tlcs900/Tlcs900Rewriter.Control.cs](src/Arch/Tlcs/Tlcs900/Tlcs900Rewriter.Control.cs)
- [src/Arch/Tlcs/Tlcs900/Tlcs900Rewriter.System.cs](src/Arch/Tlcs/Tlcs900/Tlcs900Rewriter.System.cs)
- [src/Arch/Tlcs/Tlcs900/Tlcs900Rewriter.cs](src/Arch/Tlcs/Tlcs900/Tlcs900Rewriter.cs)
- [src/Arch/Tlcs/Tlcs900Architecture.cs](src/Arch/Tlcs/Tlcs900Architecture.cs)
- [src/Arch/Tlcs/Tlcs90Architecture.cs](src/Arch/Tlcs/Tlcs90Architecture.cs)
- [src/Arch/Vax/MemoryOperand.cs](src/Arch/Vax/MemoryOperand.cs)
- [src/Arch/Vax/Registers.cs](src/Arch/Vax/Registers.cs)
- [src/Arch/Vax/Vax.csproj](src/Arch/Vax/Vax.csproj)
- [src/Arch/Vax/VaxArchitecture.cs](src/Arch/Vax/VaxArchitecture.cs)
- [src/Arch/Vax/VaxDisassembler.OneByte.cs](src/Arch/Vax/VaxDisassembler.OneByte.cs)
- [src/Arch/Vax/VaxDisassembler.TwoByte.cs](src/Arch/Vax/VaxDisassembler.TwoByte.cs)
- [src/Arch/Vax/VaxDisassembler.cs](src/Arch/Vax/VaxDisassembler.cs)
- [src/Arch/Vax/VaxInstruction.cs](src/Arch/Vax/VaxInstruction.cs)
- [src/Arch/Vax/VaxRewriter.Alu.cs](src/Arch/Vax/VaxRewriter.Alu.cs)
- [src/Arch/Vax/VaxRewriter.Control.cs](src/Arch/Vax/VaxRewriter.Control.cs)
- [src/Arch/Vax/VaxRewriter.Fpu.cs](src/Arch/Vax/VaxRewriter.Fpu.cs)
- [src/Arch/Vax/VaxRewriter.Misc.cs](src/Arch/Vax/VaxRewriter.Misc.cs)
- [src/Arch/Vax/VaxRewriter.cs](src/Arch/Vax/VaxRewriter.cs)
- [src/Arch/Xtensa/Mnemonic.cs](src/Arch/Xtensa/Mnemonic.cs)
- [src/Arch/Xtensa/Registers.cs](src/Arch/Xtensa/Registers.cs)
- [src/Arch/Xtensa/Xtensa.csproj](src/Arch/Xtensa/Xtensa.csproj)
- [src/Arch/Xtensa/XtensaArchitecture.cs](src/Arch/Xtensa/XtensaArchitecture.cs)
- [src/Arch/Xtensa/XtensaDisassembler.cs](src/Arch/Xtensa/XtensaDisassembler.cs)
- [src/Arch/Xtensa/XtensaInstruction.cs](src/Arch/Xtensa/XtensaInstruction.cs)
- [src/Arch/Xtensa/XtensaRewriter.Alu.cs](src/Arch/Xtensa/XtensaRewriter.Alu.cs)
- [src/Arch/Xtensa/XtensaRewriter.Control.cs](src/Arch/Xtensa/XtensaRewriter.Control.cs)
- [src/Arch/Xtensa/XtensaRewriter.System.cs](src/Arch/Xtensa/XtensaRewriter.System.cs)
- [src/Arch/Xtensa/XtensaRewriter.cs](src/Arch/Xtensa/XtensaRewriter.cs)
- [src/Arch/i8051/BitOperand.cs](src/Arch/i8051/BitOperand.cs)
- [src/Arch/i8051/MemoryOperand.cs](src/Arch/i8051/MemoryOperand.cs)
- [src/Arch/i8051/Registers.cs](src/Arch/i8051/Registers.cs)
- [src/Arch/i8051/i8051.csproj](src/Arch/i8051/i8051.csproj)
- [src/Arch/i8051/i8051Architecture.cs](src/Arch/i8051/i8051Architecture.cs)
- [src/Arch/i8051/i8051Disassembler.cs](src/Arch/i8051/i8051Disassembler.cs)
- [src/Arch/i8051/i8051Instruction.cs](src/Arch/i8051/i8051Instruction.cs)
- [src/Arch/i8051/i8051Rewriter.cs](src/Arch/i8051/i8051Rewriter.cs)
- [src/Arch/zSeries/MemoryOperand.cs](src/Arch/zSeries/MemoryOperand.cs)
- [src/Arch/zSeries/Mnemonic.cs](src/Arch/zSeries/Mnemonic.cs)
- [src/Arch/zSeries/Registers.cs](src/Arch/zSeries/Registers.cs)
- [src/Arch/zSeries/zSeries.csproj](src/Arch/zSeries/zSeries.csproj)
- [src/Arch/zSeries/zSeriesArchitecture.cs](src/Arch/zSeries/zSeriesArchitecture.cs)
- [src/Arch/zSeries/zSeriesDisassembler.cs](src/Arch/zSeries/zSeriesDisassembler.cs)
- [src/Arch/zSeries/zSeriesInstruction.cs](src/Arch/zSeries/zSeriesInstruction.cs)
- [src/Arch/zSeries/zSeriesRewriter.Alu.cs](src/Arch/zSeries/zSeriesRewriter.Alu.cs)
- [src/Arch/zSeries/zSeriesRewriter.Control.cs](src/Arch/zSeries/zSeriesRewriter.Control.cs)
- [src/Arch/zSeries/zSeriesRewriter.Decimal.cs](src/Arch/zSeries/zSeriesRewriter.Decimal.cs)
- [src/Arch/zSeries/zSeriesRewriter.Fpu.cs](src/Arch/zSeries/zSeriesRewriter.Fpu.cs)
- [src/Arch/zSeries/zSeriesRewriter.System.cs](src/Arch/zSeries/zSeriesRewriter.System.cs)
- [src/Arch/zSeries/zSeriesRewriter.cs](src/Arch/zSeries/zSeriesRewriter.cs)
- [src/Arch/zSeries/zSeriesState.cs](src/Arch/zSeries/zSeriesState.cs)
- [src/Core/Assemblers/Emitter.cs](src/Core/Assemblers/Emitter.cs)
- [src/Core/Emulation/DefaultPlatformEmulator.cs](src/Core/Emulation/DefaultPlatformEmulator.cs)
- [src/Core/Emulation/IPlatformEmulator.cs](src/Core/Emulation/IPlatformEmulator.cs)
- [src/Core/Machine/RegisterRange.cs](src/Core/Machine/RegisterRange.cs)
- [src/Core/NativeInterface/NativeMachineInstruction.cs](src/Core/NativeInterface/NativeMachineInstruction.cs)
- [src/Core/StorageFactory.cs](src/Core/StorageFactory.cs)
- [src/Core/StorageVisitor.cs](src/Core/StorageVisitor.cs)
- [src/Environments/C64/C64Emulator.cs](src/Environments/C64/C64Emulator.cs)
- [src/Environments/Msdos/MsdosEmulator.cs](src/Environments/Msdos/MsdosEmulator.cs)
- [src/Environments/SysV/ArchSpecific/AeonCallingConvention.cs](src/Environments/SysV/ArchSpecific/AeonCallingConvention.cs)
- [src/Environments/Windows/Win32Emulator.cs](src/Environments/Windows/Win32Emulator.cs)
- [src/Environments/Windows/WinAlphaPlatform.cs](src/Environments/Windows/WinAlphaPlatform.cs)
- [src/ImageLoaders/Elf/Relocators/Msp430Relocator.cs](src/ImageLoaders/Elf/Relocators/Msp430Relocator.cs)
- [src/UnitTests/Arch/Alpha/AlphaDisassemblerTests.cs](src/UnitTests/Arch/Alpha/AlphaDisassemblerTests.cs)
- [src/UnitTests/Arch/Alpha/AlphaRewriterTests.cs](src/UnitTests/Arch/Alpha/AlphaRewriterTests.cs)
- [src/UnitTests/Arch/Arc/ArcDisassemblerTests.cs](src/UnitTests/Arch/Arc/ArcDisassemblerTests.cs)
- [src/UnitTests/Arch/Avr/Avr32DisassemblerTests.cs](src/UnitTests/Arch/Avr/Avr32DisassemblerTests.cs)
- [src/UnitTests/Arch/Avr/Avr32RewriterTests.cs](src/UnitTests/Arch/Avr/Avr32RewriterTests.cs)
- [src/UnitTests/Arch/Avr/Avr8DisassemblerTests.cs](src/UnitTests/Arch/Avr/Avr8DisassemblerTests.cs)
- [src/UnitTests/Arch/Avr/Avr8RewriterTests.cs](src/UnitTests/Arch/Avr/Avr8RewriterTests.cs)
- [src/UnitTests/Arch/DisassemblerTestBase.cs](src/UnitTests/Arch/DisassemblerTestBase.cs)
- [src/UnitTests/Arch/EmulatorTestBase.cs](src/UnitTests/Arch/EmulatorTestBase.cs)
- [src/UnitTests/Arch/IA64/IA64DisassemblerTests.cs](src/UnitTests/Arch/IA64/IA64DisassemblerTests.cs)
- [src/UnitTests/Arch/IA64/IA64RewriterTests.cs](src/UnitTests/Arch/IA64/IA64RewriterTests.cs)
- [src/UnitTests/Arch/MSP430/MSP430DisassemblerTests.cs](src/UnitTests/Arch/MSP430/MSP430DisassemblerTests.cs)
- [src/UnitTests/Arch/MSP430/Msp430RewriterTests.cs](src/UnitTests/Arch/MSP430/Msp430RewriterTests.cs)
- [src/UnitTests/Arch/Microchip/Common/DeviceConfigDefsTests.cs](src/UnitTests/Arch/Microchip/Common/DeviceConfigDefsTests.cs)
- [src/UnitTests/Arch/Microchip/Common/MemoryMapTests.cs](src/UnitTests/Arch/Microchip/Common/MemoryMapTests.cs)
- [src/UnitTests/Arch/Microchip/Common/PICRegisterAccessTests.cs](src/UnitTests/Arch/Microchip/Common/PICRegisterAccessTests.cs)
- [src/UnitTests/Arch/Microchip/Common/PICRegisterContentTests.cs](src/UnitTests/Arch/Microchip/Common/PICRegisterContentTests.cs)
- [src/UnitTests/Arch/Microchip/Common/PICRegisterTraitsTests.cs](src/UnitTests/Arch/Microchip/Common/PICRegisterTraitsTests.cs)
- [src/UnitTests/Arch/Microchip/PIC16/PIC16ArchitectureTests.cs](src/UnitTests/Arch/Microchip/PIC16/PIC16ArchitectureTests.cs)
- [src/UnitTests/Arch/Microchip/PIC18/PIC18ArchitectureTests.cs](src/UnitTests/Arch/Microchip/PIC18/PIC18ArchitectureTests.cs)
- [src/UnitTests/Arch/Mips/MipsDisassemblerTests.cs](src/UnitTests/Arch/Mips/MipsDisassemblerTests.cs)
- [src/UnitTests/Arch/Mips/MipsRewriterTests.cs](src/UnitTests/Arch/Mips/MipsRewriterTests.cs)
- [src/UnitTests/Arch/Mips/NanoMipsDisassemblerTests.cs](src/UnitTests/Arch/Mips/NanoMipsDisassemblerTests.cs)
- [src/UnitTests/Arch/Mos6502/EmulatorTests.cs](src/UnitTests/Arch/Mos6502/EmulatorTests.cs)
- [src/UnitTests/Arch/OpenRISC/AeonAssemblerTests.cs](src/UnitTests/Arch/OpenRISC/AeonAssemblerTests.cs)
- [src/UnitTests/Arch/OpenRISC/AeonDisassemblerTests.cs](src/UnitTests/Arch/OpenRISC/AeonDisassemblerTests.cs)
- [src/UnitTests/Arch/OpenRISC/AeonRewriterTests.cs](src/UnitTests/Arch/OpenRISC/AeonRewriterTests.cs)
- [src/UnitTests/Arch/PaRisc/PaRiscDisassemblerTests.cs](src/UnitTests/Arch/PaRisc/PaRiscDisassemblerTests.cs)
- [src/UnitTests/Arch/PaRisc/PaRiscRewriterTests.cs](src/UnitTests/Arch/PaRisc/PaRiscRewriterTests.cs)
- [src/UnitTests/Arch/PowerPC/PowerPcDisassemblerTests.Xenon.cs](src/UnitTests/Arch/PowerPC/PowerPcDisassemblerTests.Xenon.cs)
- [src/UnitTests/Arch/PowerPC/PowerPcDisassemblerTests.cs](src/UnitTests/Arch/PowerPC/PowerPcDisassemblerTests.cs)
- [src/UnitTests/Arch/PowerPC/PowerPcEmulatorTests.cs](src/UnitTests/Arch/PowerPC/PowerPcEmulatorTests.cs)
- [src/UnitTests/Arch/PowerPC/PowerPcRewriterTests.cs](src/UnitTests/Arch/PowerPC/PowerPcRewriterTests.cs)
- [src/UnitTests/Arch/Qualcomm/HexagonDisassemblerTests.cs](src/UnitTests/Arch/Qualcomm/HexagonDisassemblerTests.cs)
- [src/UnitTests/Arch/Qualcomm/HexagonRewriterTests.cs](src/UnitTests/Arch/Qualcomm/HexagonRewriterTests.cs)
- [src/UnitTests/Arch/RewriterTestBase.cs](src/UnitTests/Arch/RewriterTestBase.cs)
- [src/UnitTests/Arch/RiscV/RiscVDisassemblerTests.cs](src/UnitTests/Arch/RiscV/RiscVDisassemblerTests.cs)
- [src/UnitTests/Arch/RiscV/RiscVRewriterTests.cs](src/UnitTests/Arch/RiscV/RiscVRewriterTests.cs)
- [src/UnitTests/Arch/Sparc/Sparc64DisassemblerTests.cs](src/UnitTests/Arch/Sparc/Sparc64DisassemblerTests.cs)
- [src/UnitTests/Arch/Sparc/Sparc64RewriterTests.cs](src/UnitTests/Arch/Sparc/Sparc64RewriterTests.cs)
- [src/UnitTests/Arch/Sparc/SparcDisassemblerTests.cs](src/UnitTests/Arch/Sparc/SparcDisassemblerTests.cs)
- [src/UnitTests/Arch/Sparc/SparcRewriterTests.cs](src/UnitTests/Arch/Sparc/SparcRewriterTests.cs)
- [src/UnitTests/Arch/SuperH/SuperHDisassemblerTests.cs](src/UnitTests/Arch/SuperH/SuperHDisassemblerTests.cs)
- [src/UnitTests/Arch/SuperH/SuperHRewriterTests.cs](src/UnitTests/Arch/SuperH/SuperHRewriterTests.cs)
- [src/UnitTests/Arch/Tlcs/Tlcs900DisassemblerTests.cs](src/UnitTests/Arch/Tlcs/Tlcs900DisassemblerTests.cs)
- [src/UnitTests/Arch/Tlcs/Tlcs900RewriterTests.cs](src/UnitTests/Arch/Tlcs/Tlcs900RewriterTests.cs)
- [src/UnitTests/Arch/Tlcs/Tlcs90DisassemblerTests.cs](src/UnitTests/Arch/Tlcs/Tlcs90DisassemblerTests.cs)
- [src/UnitTests/Arch/Tlcs/Tlcs90RewriterTests.cs](src/UnitTests/Arch/Tlcs/Tlcs90RewriterTests.cs)
- [src/UnitTests/Arch/Vax/VaxDisassemblerTests.cs](src/UnitTests/Arch/Vax/VaxDisassemblerTests.cs)
- [src/UnitTests/Arch/Vax/VaxRewriterTests.cs](src/UnitTests/Arch/Vax/VaxRewriterTests.cs)
- [src/UnitTests/Arch/X86/X86ArchitectureTests.cs](src/UnitTests/Arch/X86/X86ArchitectureTests.cs)
- [src/UnitTests/Arch/Xtensa/XtensaDisassemblerTests.cs](src/UnitTests/Arch/Xtensa/XtensaDisassemblerTests.cs)
- [src/UnitTests/Arch/Xtensa/XtensaRewriterTests.cs](src/UnitTests/Arch/Xtensa/XtensaRewriterTests.cs)
- [src/UnitTests/Arch/i8051/i8051DisassemblerTests.cs](src/UnitTests/Arch/i8051/i8051DisassemblerTests.cs)
- [src/UnitTests/Arch/i8051/i8051RewriterTests.cs](src/UnitTests/Arch/i8051/i8051RewriterTests.cs)
- [src/UnitTests/Arch/zSeries/zSeriesDisassemblerTests.cs](src/UnitTests/Arch/zSeries/zSeriesDisassemblerTests.cs)
- [src/UnitTests/Arch/zSeries/zSeriesRewriterTests.cs](src/UnitTests/Arch/zSeries/zSeriesRewriterTests.cs)
- [src/UnitTests/Core/Assemblers/EmitterTests.cs](src/UnitTests/Core/Assemblers/EmitterTests.cs)
- [subjects/Elf/AVR/test1.elf.asm](subjects/Elf/AVR/test1.elf.asm)
- [subjects/Elf/AVR/test1.elf.dis](subjects/Elf/AVR/test1.elf.dis)
- [subjects/Elf/AVR32/ls.reko/ls.globals.c](subjects/Elf/AVR32/ls.reko/ls.globals.c)
- [subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.asm](subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.asm)
- [subjects/Elf/Hexagon/factorial_example.reko/factorial_example_fini.asm](subjects/Elf/Hexagon/factorial_example.reko/factorial_example_fini.asm)
- [subjects/Elf/Hexagon/factorial_example.reko/factorial_example_fini.dis](subjects/Elf/Hexagon/factorial_example.reko/factorial_example_fini.dis)
- [subjects/Elf/Hexagon/factorial_example.reko/factorial_example_init.asm](subjects/Elf/Hexagon/factorial_example.reko/factorial_example_init.asm)
- [subjects/Elf/Hexagon/factorial_example.reko/factorial_example_init.dis](subjects/Elf/Hexagon/factorial_example.reko/factorial_example_init.dis)
- [subjects/Elf/Hexagon/factorial_example.reko/factorial_example_start.asm](subjects/Elf/Hexagon/factorial_example.reko/factorial_example_start.asm)
- [subjects/Elf/Hexagon/factorial_example.reko/factorial_example_start.dis](subjects/Elf/Hexagon/factorial_example.reko/factorial_example_start.dis)
- [subjects/Elf/Hexagon/factorial_example.reko/factorial_example_text.asm](subjects/Elf/Hexagon/factorial_example.reko/factorial_example_text.asm)
- [subjects/Elf/Hexagon/factorial_example.reko/factorial_example_text.dis](subjects/Elf/Hexagon/factorial_example.reko/factorial_example_text.dis)
- [subjects/Elf/Hexagon/libhexagon_nn_skel.reko/libhexagon_nn_skel_fini.asm](subjects/Elf/Hexagon/libhexagon_nn_skel.reko/libhexagon_nn_skel_fini.asm)
- [subjects/Elf/Hexagon/libhexagon_nn_skel.reko/libhexagon_nn_skel_init.asm](subjects/Elf/Hexagon/libhexagon_nn_skel.reko/libhexagon_nn_skel_init.asm)
- [subjects/Elf/Hexagon/libhexagon_nn_skel.reko/libhexagon_nn_skel_plt.asm](subjects/Elf/Hexagon/libhexagon_nn_skel.reko/libhexagon_nn_skel_plt.asm)
- [subjects/Elf/Hexagon/libhexagon_nn_skel.reko/libhexagon_nn_skel_rodata.asm](subjects/Elf/Hexagon/libhexagon_nn_skel.reko/libhexagon_nn_skel_rodata.asm)
- [subjects/Elf/Hexagon/libhexagon_nn_skel.reko/libhexagon_nn_skel_text_0000.asm](subjects/Elf/Hexagon/libhexagon_nn_skel.reko/libhexagon_nn_skel_text_0000.asm)
- [subjects/Elf/Hexagon/libhexagon_nn_skel.reko/libhexagon_nn_skel_text_0000.dis](subjects/Elf/Hexagon/libhexagon_nn_skel.reko/libhexagon_nn_skel_text_0000.dis)
- [subjects/Elf/Hexagon/libhexagon_nn_skel.reko/libhexagon_nn_skel_text_0001.asm](subjects/Elf/Hexagon/libhexagon_nn_skel.reko/libhexagon_nn_skel_text_0001.asm)
- [subjects/Elf/Hexagon/libhexagon_nn_skel.reko/libhexagon_nn_skel_text_0001.dis](subjects/Elf/Hexagon/libhexagon_nn_skel.reko/libhexagon_nn_skel_text_0001.dis)
- [subjects/Elf/RiscV/ipcalc/ipcalc_plt.asm](subjects/Elf/RiscV/ipcalc/ipcalc_plt.asm)
- [subjects/Elf/RiscV/ipcalc/ipcalc_text.asm](subjects/Elf/RiscV/ipcalc/ipcalc_text.asm)
- [subjects/Elf/superH/netbsd-ls/ls.dcproject](subjects/Elf/superH/netbsd-ls/ls.dcproject)
- [subjects/Elf/superH/netbsd-ls/ls.reko/ls_text.asm](subjects/Elf/superH/netbsd-ls/ls.reko/ls_text.asm)
- [subjects/Microchip/C18/PIC18/subject.cmd](subjects/Microchip/C18/PIC18/subject.cmd)
- [subjects/Microchip/C18/PIC18Extd/subject.cmd](subjects/Microchip/C18/PIC18Extd/subject.cmd)
- [subjects/PE/m68k/hello_m68k.globals.c](subjects/PE/m68k/hello_m68k.globals.c)
- [subjects/i8051/reko-825/ledwith8051.dcproject](subjects/i8051/reko-825/ledwith8051.dcproject)
- [subjects/i8051/reko-825/ledwith8051.hex](subjects/i8051/reko-825/ledwith8051.hex)
- [subjects/i8051/reko-825/ledwith8051.reko/ledwith8051.asm](subjects/i8051/reko-825/ledwith8051.reko/ledwith8051.asm)
- [subjects/i8051/reko-825/ledwith8051.reko/ledwith8051.c](subjects/i8051/reko-825/ledwith8051.reko/ledwith8051.c)
- [subjects/i8051/reko-825/ledwith8051.reko/ledwith8051.dis](subjects/i8051/reko-825/ledwith8051.reko/ledwith8051.dis)
- [subjects/i8051/reko-825/ledwith8051.reko/ledwith8051.h](subjects/i8051/reko-825/ledwith8051.reko/ledwith8051.h)
- [subjects/i8051/rtl8188efw.h](subjects/i8051/rtl8188efw.h)

</details>



## Purpose and Scope

This page provides an overview of the additional processor architectures supported by Reko beyond the main x86 and ARM architectures (covered in sections [3.1]() and [3.2]()). Reko's architecture implementation system is designed to be extensible, allowing for the support of diverse instruction set architectures through a common interface. This page explores implementations of PowerPC, MIPS, RISC-V, VAX, Sparc, and OpenRISC/Aeon architectures, showing how Reko's architecture abstraction enables the decompilation of programs targeting different processors.

## Architecture Support System

At the core of Reko's multi-architecture support is the `IProcessorArchitecture` interface, which defines the contract that all processor architecture implementations must fulfill. This interface abstracts the specifics of each processor architecture, allowing the rest of the decompiler to work with machine code regardless of the underlying hardware.

### Architecture Hierarchy

```mermaid
classDiagram
    class IProcessorArchitecture {
        <<interface>>
        +CreateDisassembler()
        +CreateRewriter()
        +GetRegisters()
        +GetCallingConvention()
        +StackRegister
        +WordWidth
        +Endianness
    }
    
    class ProcessorArchitecture {
        <<abstract>>
        #services: IServiceProvider
        #RegistersByName: Dictionary<string, RegisterStorage>
        +CreateImageReader()
        +CreateAssembler()
    }
    
    class PowerPcArchitecture {
        -regs: RegisterStorage[]
        -fpRegs: RegisterStorage[]
        -CreateDisassemblerImpl()
        +LoadUserOptions()
    }
    
    class MipsArchitecture {
        -GeneralRegs: RegisterStorage[]
        -fpuRegs: RegisterStorage[]
        +CreateDisassembler()
    }
    
    class AeonArchitecture {
        -CreateDisassemblerImpl()
        +CreateRewriter()
    }
    
    class RiscVArchitecture {
        +WordWidth
        +CreateDisassembler()
    }
    
    IProcessorArchitecture <|.. ProcessorArchitecture
    ProcessorArchitecture <|-- PowerPcArchitecture
    ProcessorArchitecture <|-- MipsArchitecture
    ProcessorArchitecture <|-- AeonArchitecture
    ProcessorArchitecture <|-- RiscVArchitecture
```
Sources: [src/Arch/PowerPC/PowerPcArchitecture.cs:42-86](), [src/Arch/Mips/MipsDisassembler.cs:30-42](), [src/Arch/OpenRISC/AeonArchitecture.cs:21-40](), [src/Arch/RiscV/RiscVArchitecture.cs:25-45]()

## Architecture Implementation Pattern

Each processor architecture in Reko follows a similar implementation pattern, consisting of these key components:

```mermaid
flowchart TD
    subgraph "Architecture Implementation"
        ArchClass["Architecture Class\n(implements IProcessorArchitecture)"]
        RegClass["Register Definitions"]
        Disasm["Disassembler"]
        Rewriter["Rewriter"]
        InstrClass["Instruction Class"]
        Instr["Instruction Implementation"]
        Decoder["Instruction Decoders"]
    end
    
    ArchClass --> RegClass
    ArchClass --> Disasm
    ArchClass --> Rewriter
    Disasm --> Decoder
    Decoder --> Instr
    Rewriter --> Instr
    InstrClass --> Instr
    
    subgraph "Common Interface"
        IProcessorArch["IProcessorArchitecture"]
        StorageBinder["IStorageBinder"]
        RewriterHost["IRewriterHost"]
    end
    
    IProcessorArch <-- ArchClass
    StorageBinder <-- Rewriter
    RewriterHost <-- Rewriter
```
Sources: [src/Arch/OpenRISC/Aeon/AeonDisassembler.cs:37-53](), [src/Arch/OpenRISC/Aeon/AeonRewriter.cs:38-64](), [src/Arch/Mips/MipsRewriter.cs:39-69]()

## PowerPC Architecture

Reko provides support for PowerPC processors, with implementations for both 32-bit and 64-bit variants. The PowerPC implementation is structured to handle the various PowerPC instruction formats and addressing modes:

*   **Disassembler**: Uses a table-driven approach with `primaryDecoders` indexed by the upper 6 bits of the 32-bit instruction word [src/Arch/PowerPC/PowerPcDisassembler.cs:42-63]().
*   **Rewriter**: Translates PowerPC instructions into RTL. It handles complex side effects like the `setsCR0` flag, which indicates if an instruction updates Condition Register field 0 [src/Arch/PowerPC/PowerPcDisassembler.cs:88-90]().
*   **Variants**: Supports Big-Endian 32-bit (`PowerPcBe32Architecture`), 64-bit (`PowerPcBe64Architecture`), and Little-Endian 64-bit (`PowerPcLe64Architecture`) [src/UnitTests/Arch/PowerPC/PowerPcRewriterTests.cs:47-49]().

Sources: [src/Arch/PowerPC/PowerPcDisassembler.cs:37-70](), [src/Arch/PowerPC/PowerPcRewriter.cs:37-82](), [src/UnitTests/Arch/PowerPC/PowerPcRewriterTests.cs:32-62]()

## MIPS Architecture

The MIPS implementation supports MIPS32 and MIPS64, including Big-Endian and Little-Endian variants.

*   **Instruction Decoding**: MIPS instructions are fixed 32-bit length. The `MipsDisassembler` uses a `rootDecoder` to parse the `wInstr` word [src/Arch/Mips/MipsDisassembler.cs:60-72]().
*   **RTL Rewriting**: The `MipsRewriter` handles branch delay slots, a characteristic feature of MIPS, and translates them into `RtlInstructionCluster` objects [src/Arch/Mips/MipsRewriter.cs:39-77]().
*   **Intrinsics**: Uses `MipsIntrinsics` for specialized operations like `cache` or `load_linked`/`store_conditional` [src/Arch/Mips/MipsRewriter.cs:101-125]().

Sources: [src/Arch/Mips/MipsDisassembler.cs:34-72](), [src/Arch/Mips/MipsRewriter.cs:39-85](), [src/UnitTests/Arch/Mips/MipsRewriterTests.cs:35-49]()

## OpenRISC/Aeon Architecture

The Aeon architecture variant of OpenRISC demonstrates support for variable-length instructions (16, 24, or 32 bits).

*   **Disassembly**: `AeonDisassembler` reads the high 16 bits first to determine the instruction length and uses `rootDecoder.Decode(us, this)` [src/Arch/OpenRISC/Aeon/AeonDisassembler.cs:65-72]().
*   **Mutators**: Uses `Mutator` functions to extract operands from bitfields, such as `RegisterFromField` which reads 5 bits for general-purpose registers [src/Arch/OpenRISC/Aeon/AeonDisassembler.cs:117-126]().
*   **RTL Generation**: The `AeonRewriter` translates mnemonics like `bg_abs__` to RTL intrinsics like `CommonOps.Abs` [src/Arch/OpenRISC/Aeon/AeonRewriter.cs:73-80]().

Sources: [src/Arch/OpenRISC/Aeon/AeonDisassembler.cs:37-88](), [src/Arch/OpenRISC/Aeon/AeonRewriter.cs:38-95](), [src/Arch/OpenRISC/Aeon/Mnemonic.cs:23-48]()

## Other Supported Architectures

Reko includes implementations for a wide variety of other architectures, following the same `Disassembler`/`Rewriter` pattern:

| Architecture | Key Classes | Features |
| :--- | :--- | :--- |
| **RISC-V** | `RiscVDisassembler`, `RiscVRewriter` | Support for base integer sets (RV32I/RV64I). |
| **VAX** | `VaxDisassembler`, `VaxRewriter` | Complex variable-length instruction set. |
| **Sparc** | `SparcDisassembler`, `SparcRewriter` | Support for register windows and delay slots. |
| **IA-64** | `IA64Disassembler` | Support for VLIW (Very Long Instruction Word) bundles. |
| **SuperH** | `SuperHDisassembler` | 16-bit fixed-length instructions (SH-2/SH-4). |
| **MSP430** | `MSP430Disassembler`, `Msp430Rewriter` | 16-bit RISC microcontroller architecture. |
| **MOS 6502** | `Mos6502Emulator`, `Assembler` | Support for 8-bit classic gaming/embedded systems. |

Sources: [src/Arch/RiscV/RiscVDisassembler.cs:28-40](), [src/Arch/Vax/VaxDisassembler.cs:29-45](), [src/Arch/Sparc/SparcDisassembler.cs:27-40](), [src/Arch/IA64/IA64Disassembler.cs:26-40](), [src/Arch/SuperH/SuperHDisassembler.cs:25-40]()

## Architecture Testing Framework

Reko uses a standardized testing approach for all architectures, ensuring that disassembly and rewriting are consistent.

1.  **Disassembler Tests**: Inherit from `DisassemblerTestBase<TInstruction>`. These tests verify that a hex string of bytes results in the correct mnemonic and operands [src/UnitTests/Arch/OpenRISC/AeonDisassemblerTests.cs:31-54]().
2.  **Rewriter Tests**: Inherit from `RewriterTestBase`. These tests verify that the generated RTL matches the expected semantic behavior of the instruction [src/UnitTests/Arch/OpenRISC/AeonRewriterTests.cs:8-29]().

Sources: [src/UnitTests/Arch/OpenRISC/AeonDisassemblerTests.cs:31-70](), [src/UnitTests/Arch/OpenRISC/AeonRewriterTests.cs:8-40](), [src/UnitTests/Arch/Mips/MipsRewriterTests.cs:35-55]()

---

# Page: Static Analysis System

# Static Analysis System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Core/Output/TypeFormatter.cs](src/Core/Output/TypeFormatter.cs)
- [src/Core/Output/TypeReferenceFormatter.cs](src/Core/Output/TypeReferenceFormatter.cs)
- [src/Core/Serialization/DataTypeSerializer.cs](src/Core/Serialization/DataTypeSerializer.cs)
- [src/Core/Storage.cs](src/Core/Storage.cs)
- [src/Core/Types/ArrayType.cs](src/Core/Types/ArrayType.cs)
- [src/Core/Types/ClassType.cs](src/Core/Types/ClassType.cs)
- [src/Core/Types/CompositeType.cs](src/Core/Types/CompositeType.cs)
- [src/Core/Types/DataType.cs](src/Core/Types/DataType.cs)
- [src/Core/Types/DataTypeComparer.cs](src/Core/Types/DataTypeComparer.cs)
- [src/Core/Types/DataTypeTransformer.cs](src/Core/Types/DataTypeTransformer.cs)
- [src/Core/Types/Domain.cs](src/Core/Types/Domain.cs)
- [src/Core/Types/MemberPointer.cs](src/Core/Types/MemberPointer.cs)
- [src/Core/Types/PrimitiveType.cs](src/Core/Types/PrimitiveType.cs)
- [src/Core/Types/ReferenceTo.cs](src/Core/Types/ReferenceTo.cs)
- [src/Core/Types/StructureField.cs](src/Core/Types/StructureField.cs)
- [src/Core/Types/StructureType.cs](src/Core/Types/StructureType.cs)
- [src/Core/Types/TypeFactory.cs](src/Core/Types/TypeFactory.cs)
- [src/Core/Types/TypeGraphWriter.cs](src/Core/Types/TypeGraphWriter.cs)
- [src/Core/Types/TypeStore.cs](src/Core/Types/TypeStore.cs)
- [src/Core/Types/TypeVariable.cs](src/Core/Types/TypeVariable.cs)
- [src/Core/Types/Unifier.cs](src/Core/Types/Unifier.cs)
- [src/Core/Types/UnionType.cs](src/Core/Types/UnionType.cs)
- [src/Core/Types/UnknownType.cs](src/Core/Types/UnknownType.cs)
- [src/Decompiler/Analysis/CallApplicationBuilder.cs](src/Decompiler/Analysis/CallApplicationBuilder.cs)
- [src/Decompiler/Analysis/CallRewriter.cs](src/Decompiler/Analysis/CallRewriter.cs)
- [src/Decompiler/Analysis/ConditionCodeEliminator.cs](src/Decompiler/Analysis/ConditionCodeEliminator.cs)
- [src/Decompiler/Analysis/DataFlow.cs](src/Decompiler/Analysis/DataFlow.cs)
- [src/Decompiler/Analysis/DataFlowAnalysis.cs](src/Decompiler/Analysis/DataFlowAnalysis.cs)
- [src/Decompiler/Analysis/EscapedFrameIntervalsFinder.cs](src/Decompiler/Analysis/EscapedFrameIntervalsFinder.cs)
- [src/Decompiler/Analysis/LongAddRewriter.cs](src/Decompiler/Analysis/LongAddRewriter.cs)
- [src/Decompiler/Analysis/ProcedureFlow.cs](src/Decompiler/Analysis/ProcedureFlow.cs)
- [src/Decompiler/Analysis/ProjectionPropagator.cs](src/Decompiler/Analysis/ProjectionPropagator.cs)
- [src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs](src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs)
- [src/Decompiler/Analysis/SsaTransform.cs](src/Decompiler/Analysis/SsaTransform.cs)
- [src/Decompiler/Analysis/TrashedRegisterFinder.cs](src/Decompiler/Analysis/TrashedRegisterFinder.cs)
- [src/Decompiler/Analysis/UnusedOutValuesRemover.cs](src/Decompiler/Analysis/UnusedOutValuesRemover.cs)
- [src/Decompiler/Analysis/UsedRegisterFinder.cs](src/Decompiler/Analysis/UsedRegisterFinder.cs)
- [src/Decompiler/Analysis/ValuePropagator.cs](src/Decompiler/Analysis/ValuePropagator.cs)
- [src/Decompiler/Evaluation/ExpressionSimplifier.cs](src/Decompiler/Evaluation/ExpressionSimplifier.cs)
- [src/Decompiler/Typing/ComplexExpressionBuilder.cs](src/Decompiler/Typing/ComplexExpressionBuilder.cs)
- [src/Decompiler/Typing/ComplexTypeNamer.cs](src/Decompiler/Typing/ComplexTypeNamer.cs)
- [src/Decompiler/Typing/DataTypeBuilder.cs](src/Decompiler/Typing/DataTypeBuilder.cs)
- [src/Decompiler/Typing/EquivalenceClassBuilder.cs](src/Decompiler/Typing/EquivalenceClassBuilder.cs)
- [src/Decompiler/Typing/PtrPrimitiveReplacer.cs](src/Decompiler/Typing/PtrPrimitiveReplacer.cs)
- [src/Decompiler/Typing/TraitCollector.cs](src/Decompiler/Typing/TraitCollector.cs)
- [src/Decompiler/Typing/TypeAnalyzer.cs](src/Decompiler/Typing/TypeAnalyzer.cs)
- [src/Decompiler/Typing/TypeCollector.cs](src/Decompiler/Typing/TypeCollector.cs)
- [src/Decompiler/Typing/TypeTransformer.cs](src/Decompiler/Typing/TypeTransformer.cs)
- [src/Decompiler/Typing/TypedConstantRewriter.cs](src/Decompiler/Typing/TypedConstantRewriter.cs)
- [src/Decompiler/Typing/TypedExpressionRewriter.cs](src/Decompiler/Typing/TypedExpressionRewriter.cs)
- [src/UnitTests/Core/StorageTests.cs](src/UnitTests/Core/StorageTests.cs)
- [src/UnitTests/Decompiler/Analysis/ConditionCodeEliminatorTests.cs](src/UnitTests/Decompiler/Analysis/ConditionCodeEliminatorTests.cs)
- [src/UnitTests/Decompiler/Analysis/LongAddRewriterTests.cs](src/UnitTests/Decompiler/Analysis/LongAddRewriterTests.cs)

</details>



The Static Analysis System in Reko is responsible for transforming the low-level decompiled machine code into higher-level representations that are easier to understand and reason about. This system operates on the intermediate representation (IR) of a program after initial disassembly and works through several phases to progressively improve the representation by eliminating machine-specific details, identifying data types, simplifying expressions, and restructuring control flow.

For information about architecture-specific support, see [Architecture Support](#3). For details on the overall decompilation pipeline, see [Decompilation Pipeline](#2).

## System Overview

```mermaid
flowchart TD
    subgraph Phase1["Phase 1: Control Flow and SSA"]
        IR["Initial IR"] --> SSA["SsaTransform"]
        SSA --> IDRS["IntraBlockDeadRegisters"]
        IDRS --> ABC["AdjacentBranchCollector"]
    end
    
    subgraph Phase2["Phase 2: Expression Analysis"]
        ABC --> VP["ValuePropagator"]
        VP --> CCE["ConditionCodeEliminator"]
        CCE --> LAR["LongAddRewriter"]
        LAR --> URF["UsedRegisterFinder"]
    end
    
    subgraph Phase3["Phase 3: Type Analysis and Structure"]
        URF --> CR["CallRewriter"]
        CR --> TA["TypeAnalyzer"]
        TA --> ECB["EquivalenceClassBuilder"]
        ECB --> TC["TypeCollector"]
        TC --> TER["TypedExpressionRewriter"]
        TER --> CEB["ComplexExpressionBuilder"]
    end
    
    CEB --> Final["Structured Code"]
```

Sources: [src/Decompiler/Analysis/DataFlowAnalysis.cs:117-123](), [src/Decompiler/Analysis/DataFlowAnalysis.cs:129-177](), [src/Decompiler/Typing/TypeAnalyzer.cs:71-85]()

## Static Single Assignment (SSA) Transformation

SSA form is a program representation where each variable is assigned exactly once, making data dependencies explicit. Reko implements an algorithm for SSA transformation that doesn't require calculation of the dominator graph, based on the paper "Simple and Efficient Construction of Static Single Assignment Form" by Braun et al. [src/Decompiler/Analysis/SsaTransform.cs:41-53]().

For details, see [SSA Transformation](#4.1).

### SSA Transformation Process

```mermaid
flowchart TD
    subgraph SSATransform["SsaTransform.Transform"]
        Input["Procedure IR"] --> RPO["DfsIterator: ReversePostOrder"]
        RPO --> Visit["Visit Block Statements"]
        Visit --> Accept["Instruction.Accept(SsaTransform)"]
        Accept --> PHI["ProcessIncompletePhis"]
        PHI --> Red["RemoveRedundantPhis"]
        Red --> Dead["RemoveDeadSsaIdentifiers"]
    end
```

The transformation visits blocks in Reverse Post Order to ensure predecessors are processed before their successors where possible [src/Decompiler/Analysis/SsaTransform.cs:144-148](). It uses an `IdentifierTransformer` to handle different `Storage` types during the renaming process [src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs:43-92]().

Sources: [src/Decompiler/Analysis/SsaTransform.cs:135-170](), [src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs:124-158]()

### Storage System in SSA

The SSA transformation works with various types of storage locations, represented by the `Storage` class hierarchy. These encapsulate architecture-dependent locations for `Identifier`s [src/Core/Storage.cs:31-37]().

| Storage Type | Description |
| :--- | :--- |
| `RegisterStorage` | Machine registers (e.g., `eax`, `r0`) |
| `FlagGroupStorage` | Processor flags (e.g., carry, zero) |
| `FpuStackStorage` | Floating-point stack registers |
| `MemoryStorage` | Global or local memory locations |
| `StackStorage` | Stack-relative locations |
| `SequenceStorage` | A sequence of related storage locations |

Sources: [src/Core/Storage.cs:37-80](), [src/Decompiler/Analysis/ConditionCodeEliminator.cs:148-151]()

## Data Flow Analysis

The `DataFlowAnalysis` component discovers register linkage between procedures [src/Decompiler/Analysis/DataFlowAnalysis.cs:39-46](). It identifies which registers are used as inputs (`LiveIn`) and which are modified and used by callers (`LiveOut`).

### Data Flow Analysis Pipeline

The `AnalyzeProgram` method drives the high-level analysis [src/Decompiler/Analysis/DataFlowAnalysis.cs:117-123]():
1. **Untangle Procedures**: Summarizes net effects on registers and removes trashed registers [src/Decompiler/Analysis/DataFlowAnalysis.cs:129-177]().
2. **SSA Rewrite**: Invokes `RewriteProceduresToSsa` to perform the transformation across the call graph [src/Decompiler/Analysis/DataFlowAnalysis.cs:179-187]().
3. **Unused Out Values**: `UnusedOutValuesRemover` deletes values that are not live-out at call sites [src/Decompiler/Analysis/DataFlowAnalysis.cs:155-161]().
4. **Call Rewriting**: `CallRewriter` converts low-level calls into high-level applications [src/Decompiler/Analysis/CallRewriter.cs:35-44]().

Sources: [src/Decompiler/Analysis/DataFlowAnalysis.cs:117-177](), [src/Decompiler/Analysis/CallRewriter.cs:85-109]()

## Expression Analysis and Simplification

Reko employs several specialized analyzers to simplify the IR after SSA transformation.

### Value Propagation
The `ValuePropagator` iteratively replaces occurrences of expressions with simpler ones, performing constant folding and propagation [src/Decompiler/Analysis/ValuePropagator.cs:37-46](). It uses an `ExpressionSimplifier` to evaluate expressions within an `SsaEvaluationContext` [src/Decompiler/Analysis/ValuePropagator.cs:105-106]().

### Condition Code Elimination
The `ConditionCodeEliminator` removes definitions and uses of processor flags [src/Decompiler/Analysis/ConditionCodeEliminator.cs:39-41](). It traces the closure of statements using a flag group (like `sidGrf`) and transforms them into high-level Boolean expressions [src/Decompiler/Analysis/ConditionCodeEliminator.cs:151-179]().

### Trashed Register Finder
The `TrashedRegisterFinder` computes which registers are trashed by procedures in a Strongly Connected Component (SCC) [src/Decompiler/Analysis/TrashedRegisterFinder.cs:41-44](). It handles recursive functions by assuming stack pointer stability across branches [src/Decompiler/Analysis/TrashedRegisterFinder.cs:103-113]().

Sources: [src/Decompiler/Analysis/ValuePropagator.cs:112-143](), [src/Decompiler/Analysis/ConditionCodeEliminator.cs:151-180](), [src/Decompiler/Analysis/TrashedRegisterFinder.cs:114-164]()

## Type System

Reko's type system performs type inference and reconstruction. It maps low-level bit-widths to high-level types like pointers, structures, and arrays.

For details, see [Type System](#4.2).

### Type Reconstruction Workflow

```mermaid
flowchart LR
    subgraph TypeReconstruction["Type Reconstruction"]
        ECB["EquivalenceClassBuilder"] --> TC["TypeCollector"]
        TC --> TER["TypedExpressionRewriter"]
        TER --> TCR["TypedConstantRewriter"]
    end
```

The `TypedExpressionRewriter` uses information in a `TypeStore` to update the data types of identifiers and rewrite expressions accordingly [src/Decompiler/Typing/TypedExpressionRewriter.cs:34-41](). Constants are refined by the `TypedConstantRewriter`, which can convert machine words into field accesses or pointer offsets [src/Decompiler/Typing/TypedConstantRewriter.cs:32-35]().

Sources: [src/Decompiler/Typing/TypedExpressionRewriter.cs:80-108](), [src/Decompiler/Typing/TypedConstantRewriter.cs:85-108]()

### Primitive Types
The `PrimitiveType` class represents machine data types with no internal structure (integers, booleans, floats) [src/Core/Types/PrimitiveType.cs:29-37](). These are implemented as flyweights to save memory [src/Core/Types/PrimitiveType.cs:36-37]().

Sources: [src/Core/Types/PrimitiveType.cs:38-54](), [src/Core/Types/PrimitiveType.cs:146-173]()

---

# Page: SSA Transformation

# SSA Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Core/Emulation/README.md](src/Core/Emulation/README.md)
- [src/Core/Expressions/ArrayAccess.cs](src/Core/Expressions/ArrayAccess.cs)
- [src/Core/Expressions/BigConstant.cs](src/Core/Expressions/BigConstant.cs)
- [src/Core/Expressions/BinaryExpression.cs](src/Core/Expressions/BinaryExpression.cs)
- [src/Core/Expressions/Cast.cs](src/Core/Expressions/Cast.cs)
- [src/Core/Expressions/Constant.cs](src/Core/Expressions/Constant.cs)
- [src/Core/Expressions/ExpressionEmitter.cs](src/Core/Expressions/ExpressionEmitter.cs)
- [src/Core/Expressions/ExpressionMatcher.cs](src/Core/Expressions/ExpressionMatcher.cs)
- [src/Core/Expressions/FieldAccess.cs](src/Core/Expressions/FieldAccess.cs)
- [src/Core/Expressions/Identifier.cs](src/Core/Expressions/Identifier.cs)
- [src/Core/Expressions/InvalidConstant.cs](src/Core/Expressions/InvalidConstant.cs)
- [src/Core/Expressions/MemberPointerSelector.cs](src/Core/Expressions/MemberPointerSelector.cs)
- [src/Core/Expressions/MemoryAccess.cs](src/Core/Expressions/MemoryAccess.cs)
- [src/Core/Expressions/MkSequence.cs](src/Core/Expressions/MkSequence.cs)
- [src/Core/Expressions/PhiFunction.cs](src/Core/Expressions/PhiFunction.cs)
- [src/Core/Expressions/ProcedureConstant.cs](src/Core/Expressions/ProcedureConstant.cs)
- [src/Core/Expressions/ScopeResolution.cs](src/Core/Expressions/ScopeResolution.cs)
- [src/Core/Expressions/Slice.cs](src/Core/Expressions/Slice.cs)
- [src/Core/Expressions/StringConstant.cs](src/Core/Expressions/StringConstant.cs)
- [src/Core/Expressions/TestCondition.cs](src/Core/Expressions/TestCondition.cs)
- [src/Core/Expressions/UnaryExpression.cs](src/Core/Expressions/UnaryExpression.cs)
- [src/Core/ExternalProcedure.cs](src/Core/ExternalProcedure.cs)
- [src/Core/Frame.cs](src/Core/Frame.cs)
- [src/Core/IRFormat/ParserException.cs](src/Core/IRFormat/ParserException.cs)
- [src/Core/IStorageBinder.cs](src/Core/IStorageBinder.cs)
- [src/Core/IntrinsicProcedure.cs](src/Core/IntrinsicProcedure.cs)
- [src/Core/Intrinsics/SimdIntrinsic.cs](src/Core/Intrinsics/SimdIntrinsic.cs)
- [src/Core/Loading/README.md](src/Core/Loading/README.md)
- [src/Core/Machine/README.md](src/Core/Machine/README.md)
- [src/Core/Memory/README.md](src/Core/Memory/README.md)
- [src/Core/Output/CodeFormatter.cs](src/Core/Output/CodeFormatter.cs)
- [src/Core/Procedure.cs](src/Core/Procedure.cs)
- [src/Core/ProcedureBase.cs](src/Core/ProcedureBase.cs)
- [src/Core/Provenance.cs](src/Core/Provenance.cs)
- [src/Core/README.md](src/Core/README.md)
- [src/Core/SegmentMap.cs](src/Core/SegmentMap.cs)
- [src/Core/Serialization/Json/JsonProcedureSerializer.cs](src/Core/Serialization/Json/JsonProcedureSerializer.cs)
- [src/Core/Serialization/Json/JsonProjectSerializer.cs](src/Core/Serialization/Json/JsonProjectSerializer.cs)
- [src/Core/Serialization/SerializedService.cs](src/Core/Serialization/SerializedService.cs)
- [src/Core/Statement.cs](src/Core/Statement.cs)
- [src/Core/Storage.cs](src/Core/Storage.cs)
- [src/Core/StorageBinder.cs](src/Core/StorageBinder.cs)
- [src/Core/SystemService.cs](src/Core/SystemService.cs)
- [src/Decompiler/Analysis/CallApplicationBuilder.cs](src/Decompiler/Analysis/CallApplicationBuilder.cs)
- [src/Decompiler/Analysis/CallRewriter.cs](src/Decompiler/Analysis/CallRewriter.cs)
- [src/Decompiler/Analysis/ConditionCodeEliminator.cs](src/Decompiler/Analysis/ConditionCodeEliminator.cs)
- [src/Decompiler/Analysis/DataFlow.cs](src/Decompiler/Analysis/DataFlow.cs)
- [src/Decompiler/Analysis/DataFlowAnalysis.cs](src/Decompiler/Analysis/DataFlowAnalysis.cs)
- [src/Decompiler/Analysis/EscapedFrameIntervalsFinder.cs](src/Decompiler/Analysis/EscapedFrameIntervalsFinder.cs)
- [src/Decompiler/Analysis/LongAddRewriter.cs](src/Decompiler/Analysis/LongAddRewriter.cs)
- [src/Decompiler/Analysis/ProcedureFlow.cs](src/Decompiler/Analysis/ProcedureFlow.cs)
- [src/Decompiler/Analysis/ProjectionPropagator.cs](src/Decompiler/Analysis/ProjectionPropagator.cs)
- [src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs](src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs)
- [src/Decompiler/Analysis/SsaTransform.cs](src/Decompiler/Analysis/SsaTransform.cs)
- [src/Decompiler/Analysis/TrashedRegisterFinder.cs](src/Decompiler/Analysis/TrashedRegisterFinder.cs)
- [src/Decompiler/Analysis/UnusedOutValuesRemover.cs](src/Decompiler/Analysis/UnusedOutValuesRemover.cs)
- [src/Decompiler/Analysis/UsedRegisterFinder.cs](src/Decompiler/Analysis/UsedRegisterFinder.cs)
- [src/Decompiler/Analysis/ValuePropagator.cs](src/Decompiler/Analysis/ValuePropagator.cs)
- [src/Decompiler/Evaluation/ExpressionSimplifier.cs](src/Decompiler/Evaluation/ExpressionSimplifier.cs)
- [src/Decompiler/Typing/AddressTraitCollector.cs](src/Decompiler/Typing/AddressTraitCollector.cs)
- [src/Environments/Windows/oleaut32.xml](src/Environments/Windows/oleaut32.xml)
- [src/Environments/Xbox/Xbox360Platform.cs](src/Environments/Xbox/Xbox360Platform.cs)
- [src/Environments/Xbox/XboxPlatform.cs](src/Environments/Xbox/XboxPlatform.cs)
- [src/ImageLoaders/Xbe/Structures.cs](src/ImageLoaders/Xbe/Structures.cs)
- [src/ImageLoaders/Xbe/XbeLoader.cs](src/ImageLoaders/Xbe/XbeLoader.cs)
- [src/UnitTests/Core/Expressions/BigConstantTests.cs](src/UnitTests/Core/Expressions/BigConstantTests.cs)
- [src/UnitTests/Core/IntrinsicProcedureTests.cs](src/UnitTests/Core/IntrinsicProcedureTests.cs)
- [src/UnitTests/Core/Intrinsics/SimdIntrinsicTests.cs](src/UnitTests/Core/Intrinsics/SimdIntrinsicTests.cs)
- [src/UnitTests/Core/ProcedureTests.cs](src/UnitTests/Core/ProcedureTests.cs)
- [src/UnitTests/Core/Serialization/Json/JsonProcedureSerializerTests.cs](src/UnitTests/Core/Serialization/Json/JsonProcedureSerializerTests.cs)
- [src/UnitTests/Core/Serialization/Json/JsonProjectSerializerTests.cs](src/UnitTests/Core/Serialization/Json/JsonProjectSerializerTests.cs)
- [src/UnitTests/Core/Serialization/SerializedServiceTests.cs](src/UnitTests/Core/Serialization/SerializedServiceTests.cs)
- [src/UnitTests/Core/StorageTests.cs](src/UnitTests/Core/StorageTests.cs)
- [src/UnitTests/Decompiler/Analysis/ConditionCodeEliminatorTests.cs](src/UnitTests/Decompiler/Analysis/ConditionCodeEliminatorTests.cs)
- [src/UnitTests/Decompiler/Analysis/LongAddRewriterTests.cs](src/UnitTests/Decompiler/Analysis/LongAddRewriterTests.cs)
- [src/UnitTests/Environments/Msdos/MsdosPlatformTests.cs](src/UnitTests/Environments/Msdos/MsdosPlatformTests.cs)
- [src/UnitTests/Mocks/ProcedureBuilder.cs](src/UnitTests/Mocks/ProcedureBuilder.cs)
- [src/UnitTests/Mocks/SsaProcedureBuilder.cs](src/UnitTests/Mocks/SsaProcedureBuilder.cs)

</details>



This page documents the Static Single Assignment (SSA) transformation system in Reko, which is a fundamental step in the decompilation pipeline. SSA form is an intermediate representation where each variable is assigned exactly once, making data flow analysis more efficient and enabling many important program optimizations.

## Overview

The SSA transformation in Reko converts a procedure's intermediate representation to Static Single Assignment form where:

1. Each variable is assigned exactly once
2. Every variable is defined before it is used
3. Special φ (phi) functions are introduced at control flow merge points

Reko implements an SSA algorithm based on the paper "Simple and Efficient Construction of Static Single Assignment Form" by Matthias Braun, Sebastian Buchwald, Sebastian Hack, Roland LeiЯa, Christoph Mallon, and Andreas Zwinkau, which notably does not require calculating the dominator graph. This algorithm has been augmented with storage alias analysis.
[src/Decompiler/Analysis/SsaTransform.cs:43-52]()

## Position in the Decompilation Pipeline

SSA transformation occurs in the Data Flow Analysis phase, after the program has been disassembled and basic blocks have been established, but before advanced analysis like value propagation.

```mermaid
flowchart TD
    subgraph "Decompilation Pipeline"
        direction LR
        Disassembler["Disassembler"] --> ControlFlowGraph["Control Flow Graph"]
        ControlFlowGraph --> SsaTransform["SSA Transformation"]
        SsaTransform --> ValuePropagation["Value Propagation"]
        ValuePropagation --> ConditionCodeElimination["Condition Code Elimination"] 
        ConditionCodeElimination --> TypeAnalysis["Type Analysis"]
        TypeAnalysis --> StructureAnalysis["Structure Analysis"]
        StructureAnalysis --> CodeGen["Code Generation"]
    end
```
The `DataFlowAnalysis.AnalyzeProgram` method orchestrates the various analysis passes, including `IntraBlockDeadRegisters`, `AdjacentBranchCollector`, `RewriteProceduresToSsa` (which performs the SSA transformation), `UserSignatureBuilder`, `UnusedOutValuesRemover`, and `CallRewriter`.
[src/Decompiler/Analysis/DataFlowAnalysis.cs:117-162]()

Sources: [src/Decompiler/Analysis/DataFlowAnalysis.cs:117-162](), [src/Decompiler/Analysis/SsaTransform.cs:38-54]()

## Key Components

### SsaTransform Class

The `SsaTransform` class [src/Decompiler/Analysis/SsaTransform.cs:53-55]() is the primary entry point for performing the SSA transformation on a `Procedure`. It inherits from `InstructionTransformer` [src/Decompiler/Analysis/SsaTransform.cs:53](), allowing it to visit and modify instructions.

Key fields of `SsaTransform` include:
- `arch`: The `IProcessorArchitecture` of the procedure.
- `program`: The `IReadOnlyProgram` being analyzed.
- `programFlow`: A `ProgramDataFlow` object containing data flow summaries for all procedures.
- `blockstates`: A dictionary mapping `Block` objects to `SsaBlockState` objects, which store the current SSA identifiers defined within each block.
- `ssa`: An `SsaState` object that holds the resulting SSA form of the procedure.
- `factory`: A `TransformerFactory` [src/Decompiler/Analysis/SsaTransform.cs:105]() used to create specialized `IdentifierTransformer` instances.
- `incompletePhis`: A `HashSet<SsaIdentifier>` [src/Decompiler/Analysis/SsaTransform.cs:106]() used during phi function processing.
- `sidsToRemove`: A `HashSet<SsaIdentifier>` [src/Decompiler/Analysis/SsaTransform.cs:107]() for identifiers marked for removal.
- `m`: An `ExpressionEmitter` [src/Decompiler/Analysis/SsaTransform.cs:108]() for creating new expressions.

Sources: [src/Decompiler/Analysis/SsaTransform.cs:53-110]()

### SsaState

The `SsaState` class [src/Decompiler/Analysis/SsaTransform.cs:119-120]() represents a procedure in SSA form and contains:
- A reference to the original `Procedure`.
- A collection of `SsaIdentifier` objects that represent variables.
- Methods for modifying and analyzing the SSA form.

### SsaIdentifier

`SsaIdentifier` objects represent variables in SSA form with unique definitions. Each identifier knows:
- Its original `Identifier` (before SSA transformation).
- The `Statement` that defines it.
- All `Statement`s that use it.

### Phi Functions

Phi functions (represented by `PhiAssignment` class) are special assignments that merge values coming from different control flow paths. They're inserted at the beginning of blocks with multiple predecessors.

```mermaid
graph TD
    subgraph "SSA Components"
        SsaState["SsaState"] -->|"contains"| SsaIdentifier["SsaIdentifier"]
        SsaState -->|"contains"| PhiAssignment["PhiAssignment"]
        SsaIdentifier -->|"has"| DefStatement["Definition Statement"]
        SsaIdentifier -->|"has"| UseStatements["Use Statements"]
        PhiAssignment -->|"merges"| Values["Values from different paths"]
    end
```

Sources: [src/Decompiler/Analysis/SsaTransform.cs:54-111]()

## Transformation Algorithm

The `SsaTransform.Transform()` method [src/Decompiler/Analysis/SsaTransform.cs:135]() orchestrates the SSA conversion. The algorithm operates in several phases:

### 1. Traversal of Blocks in Reverse Post-Order

Blocks are processed in reverse post-order using a `DfsIterator` [src/Decompiler/Analysis/SsaTransform.cs:147]() to ensure a block with predecessors is always visited after them. This simplifies the process of finding reaching definitions.
[src/Decompiler/Analysis/SsaTransform.cs:147-148]()

```mermaid
flowchart TD
    subgraph "Block Processing Order"
        EntryBlock["Entry Block"] -->|"first"| Block1["Block 1"]
        EntryBlock -->|"then"| Block2["Block 2"]
        Block1 -->|"later"| Block3["Block 3 (merge point)"]
        Block2 -->|"later"| Block3
    end
```

### 2. Transforming Instructions and Identifiers

For each statement `s` in a block `b`, the `SsaTransform` visits the instruction `s.Instruction` [src/Decompiler/Analysis/SsaTransform.cs:157-158]() and applies transformations. This involves:
1. **Creating new SSA identifiers for definitions**: When an `Assignment` [src/Decompiler/Analysis/SsaTransform.cs:250]() or `CallInstruction` [src/Decompiler/Analysis/SsaTransform.cs:554]() defines a value, a new `SsaIdentifier` is created.
2. **Finding reaching definitions for uses**: For each `Identifier` used in an expression, the `ReadVariable` method of the appropriate `IdentifierTransformer` [src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs:124]() is called to find the `SsaIdentifier` that defines it. This involves looking up local definitions first, then recursively checking predecessor blocks.
3. **Inserting φ functions**: At control flow merge points (blocks with multiple predecessors), `PhiAssignment` instructions are inserted to merge the different `SsaIdentifier`s that could reach the block. This is handled by `ReadVariableRecursive` [src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs:155]() and `AddPhiFunction` [src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs:200]().

Sources: [src/Decompiler/Analysis/SsaTransform.cs:122-162](), [src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs:120-153]()

### 3. Optimization of SSA Form

After the initial transformation, several optimization steps occur:
- `ProcessIncompletePhis()`: Completes any phi functions that were initially created without all their arguments.
- `RemoveRedundantPhis()`: Eliminates phi functions where all incoming values are the same, or where the phi function assigns a variable to itself.
- `RemoveDeadSsaIdentifiers()`: Removes `SsaIdentifier`s that are defined but never used.
- `RemoveOrphanedBlocks()`: Removes basic blocks that become unreachable after transformations.

Sources: [src/Decompiler/Analysis/SsaTransform.cs:164-241](), [src/Decompiler/Analysis/SsaTransform.cs:313-341]()

## Storage Types and Transformers

The SSA transformation handles different types of storage (registers, memory locations, etc.) through specialized transformer classes derived from `IdentifierTransformer` [src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs:43]().

```mermaid
classDiagram
    class IdentifierTransformer {
        <<abstract>>
        +WriteVariable(SsaBlockState bs, SsaIdentifier sid) Identifier
        +ReadVariable(SsaBlockState bs) SsaIdentifier
        +ReadBlockLocalVariable(SsaBlockState bs) SsaIdentifier
    }
    IdentifierTransformer <|-- RegisterTransformer
    IdentifierTransformer <|-- FlagGroupTransformer
    IdentifierTransformer <|-- StackTransformer
    IdentifierTransformer <|-- SequenceTransformer
    IdentifierTransformer <|-- FpuStackTransformer
    IdentifierTransformer <|-- MemoryTransformer
    
    class SsaTransform {
        -blockstates: Dictionary<Block, SsaBlockState>
        -incompletePhis: HashSet<SsaIdentifier>
        -sidsToRemove: HashSet<SsaIdentifier>
        +Transform(): SsaState
        +RemoveDeadSsaIdentifiers(): void
        +RemoveRedundantPhis(): void
    }
    
    SsaTransform --> IdentifierTransformer : creates
```

Each `IdentifierTransformer` [src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs:43-62]() knows how to create and track SSA identifiers for its specific storage type, handling the unique properties of each (e.g., aliasing between registers, memory accesses). The `Storage` base class [src/Core/Storage.cs:34]() defines the abstract interface for different storage types, including `RegisterStorage`, `MemoryStorage`, `StackStorage`, and `FlagGroupStorage`.
[src/Core/Storage.cs:267-415]()

Sources: [src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs:43-62](), [src/Core/Storage.cs:37-196]()

## Handling Special Cases

### Call Instructions

SSA transformation handles procedure calls by:
1. Creating `SsaIdentifier`s for input parameters (uses) by calling `ReadVariable` for each argument.
2. Creating `SsaIdentifier`s for output parameters (definitions) by calling `WriteVariable` for each return value.
3. Analyzing `ProcedureFlow` summaries to determine which registers are preserved or modified across calls. This is crucial for `TrashedRegisterFinder` [src/Decompiler/Analysis/TrashedRegisterFinder.cs:40]() and `CallRewriter` [src/Decompiler/Analysis/CallRewriter.cs:45]().

Sources: [src/Decompiler/Analysis/SsaTransform.cs:554-616](), [src/Decompiler/Analysis/TrashedRegisterFinder.cs:40](), [src/Decompiler/Analysis/CallRewriter.cs:45]()

### Memory Aliases and Flag Registers

The transformation includes specialized handling for:
- **Memory accesses**: `MemoryTransformer` handles `MemoryAccess` expressions, ensuring that writes to memory locations are properly tracked and reads retrieve the correct version.
- **Flag registers**: `FlagGroupTransformer` manages `FlagGroupStorage` [src/Core/Storage.cs:34]() and individual flags within them, which are often defined as groups (e.g., condition codes).
- **Register overlaps**: `RegisterTransformer` accounts for aliasing between registers of different sizes (e.g., EAX, AX, AL on x86).

Sources: [src/Decompiler/Analysis/SsaTransform.cs:554-616](), [src/Core/Storage.cs:267-415]()

## Integration with Other Analysis Components

SSA transformation is tightly integrated with several other components in the `DataFlowAnalysis` pipeline:

### Value Propagator

After SSA transformation, the `ValuePropagator` [src/Decompiler/Analysis/ValuePropagator.cs:47]() uses the SSA form to propagate constants and simplified expressions. It uses an `ExpressionSimplifier` [src/Decompiler/Evaluation/ExpressionSimplifier.cs:32]() and `SsaEvaluationContext` [src/Decompiler/Analysis/ValuePropagator.cs:105]() to evaluate expressions and replace them with simpler forms, making the code more readable and enabling further optimizations.
[src/Decompiler/Analysis/ValuePropagator.cs:47-67]()

### Condition Code Eliminator

The `ConditionCodeEliminator` [src/Decompiler/Analysis/ConditionCodeEliminator.cs:40]() uses SSA information to identify and eliminate flag registers, replacing them with more direct boolean or arithmetic expressions. This simplifies the control flow and makes the code more high-level.
[src/Decompiler/Analysis/ConditionCodeEliminator.cs:55-79]()

### Unused Out Values Remover

The `UnusedOutValuesRemover` [src/Decompiler/Analysis/UnusedOutValuesRemover.cs:31]() analyzes SSA use-def chains to identify and remove output values (e.g., return registers) that are defined by a procedure but never actually used by its callers. This helps in generating cleaner function signatures.
[src/Decompiler/Analysis/DataFlowAnalysis.cs:154-161]()

### Call Rewriter

The `CallRewriter` [src/Decompiler/Analysis/CallRewriter.cs:45]() uses the SSA form and `ProcedureFlow` summaries to convert generic `CallInstruction`s into `Application` expressions with proper parameter lists and return values, based on inferred calling conventions.
[src/Decompiler/Analysis/CallRewriter.cs:85-108]()

```mermaid
flowchart TD
    SsaTransformation["SsaTransform"] -->|"enables"| ValuePropagator["ValuePropagator"]
    SsaTransformation -->|"enables"| ConditionCodeEliminator["ConditionCodeEliminator"]
    SsaTransformation -->|"enables"| LongAddRewriter["LongAddRewriter"]
    SsaTransformation -->|"enables"| UnusedOutValuesRemover["UnusedOutValuesRemover"]
    SsaTransformation -->|"enables"| CallRewriter["CallRewriter"]
```

Sources: [src/Decompiler/Analysis/DataFlowAnalysis.cs:219-274](), [src/Decompiler/Analysis/ValuePropagator.cs:47-67](), [src/Decompiler/Analysis/ConditionCodeEliminator.cs:55-79]()

## Example of SSA Transformation

Below is a simplified example of how code is transformed into SSA form:

**Original Code:**
```
x = 5
if (condition)
    x = x + 1
else
    x = x * 2
y = x + 3
```

**SSA Form:**
```
x₁ = 5
if (condition)
    x₂ = x₁ + 1
else
    x₃ = x₁ * 2
x₄ = φ(x₂, x₃)
y₁ = x₄ + 3
```

Notice how each variable is assigned exactly once, and the phi function (x₄) merges the values of x from different paths.

## De-SSA

After all SSA-based analyses and optimizations are complete, Reko performs a "de-SSA" step. This involves converting the SSA form back into a more traditional intermediate representation suitable for structuring and code generation. The `SsaTransform.DeSsa()` method [src/Decompiler/Analysis/SsaTransform.cs:343]() is responsible for this process. It removes `PhiAssignment`s and renames `SsaIdentifier`s back to their original `Identifier`s where possible, effectively collapsing the SSA versions.

Sources: [src/Decompiler/Analysis/SsaTransform.cs:343-344]()

## Conclusion

The SSA transformation is a crucial step in Reko's decompilation pipeline, enabling precise data flow analysis and several important optimizations. It uses an efficient algorithm that doesn't require dominator calculation and handles various storage types and special cases through specialized transformers.

The resulting SSA form serves as the foundation for subsequent analysis phases like value propagation, condition code elimination, and type analysis, ultimately leading to more readable decompiled code.

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Core/Expressions/ExpressionTypeAscenderBase.cs](src/Core/Expressions/ExpressionTypeAscenderBase.cs)
- [src/Core/Hll/C/SymbolTable.cs](src/Core/Hll/C/SymbolTable.cs)
- [src/Core/Loading/CHeaderLoader.cs](src/Core/Loading/CHeaderLoader.cs)
- [src/Core/Output/TypeFormatter.cs](src/Core/Output/TypeFormatter.cs)
- [src/Core/Output/TypeReferenceFormatter.cs](src/Core/Output/TypeReferenceFormatter.cs)
- [src/Core/Serialization/ArgumentDeserializer.cs](src/Core/Serialization/ArgumentDeserializer.cs)
- [src/Core/Serialization/ArgumentSerializer.cs](src/Core/Serialization/ArgumentSerializer.cs)
- [src/Core/Serialization/DataTypeSerializer.cs](src/Core/Serialization/DataTypeSerializer.cs)
- [src/Core/Serialization/MemoryMap_v1.cs](src/Core/Serialization/MemoryMap_v1.cs)
- [src/Core/Serialization/ProcedureSerializer.cs](src/Core/Serialization/ProcedureSerializer.cs)
- [src/Core/Serialization/ProjectPersister.cs](src/Core/Serialization/ProjectPersister.cs)
- [src/Core/Serialization/SerializedLibrary.cs](src/Core/Serialization/SerializedLibrary.cs)
- [src/Core/Services/IFileSystemService.cs](src/Core/Services/IFileSystemService.cs)
- [src/Core/Services/ITypeLibraryLoaderService.cs](src/Core/Services/ITypeLibraryLoaderService.cs)
- [src/Core/TypeLibrary.cs](src/Core/TypeLibrary.cs)
- [src/Core/TypeLibraryDeserializer.cs](src/Core/TypeLibraryDeserializer.cs)
- [src/Core/Types/ArrayType.cs](src/Core/Types/ArrayType.cs)
- [src/Core/Types/ClassType.cs](src/Core/Types/ClassType.cs)
- [src/Core/Types/CompositeType.cs](src/Core/Types/CompositeType.cs)
- [src/Core/Types/DataType.cs](src/Core/Types/DataType.cs)
- [src/Core/Types/DataTypeComparer.cs](src/Core/Types/DataTypeComparer.cs)
- [src/Core/Types/DataTypeTransformer.cs](src/Core/Types/DataTypeTransformer.cs)
- [src/Core/Types/Domain.cs](src/Core/Types/Domain.cs)
- [src/Core/Types/FunctionType.cs](src/Core/Types/FunctionType.cs)
- [src/Core/Types/MemberPointer.cs](src/Core/Types/MemberPointer.cs)
- [src/Core/Types/PrimitiveType.cs](src/Core/Types/PrimitiveType.cs)
- [src/Core/Types/ReferenceTo.cs](src/Core/Types/ReferenceTo.cs)
- [src/Core/Types/StructureField.cs](src/Core/Types/StructureField.cs)
- [src/Core/Types/StructureType.cs](src/Core/Types/StructureType.cs)
- [src/Core/Types/TypeFactory.cs](src/Core/Types/TypeFactory.cs)
- [src/Core/Types/TypeGraphWriter.cs](src/Core/Types/TypeGraphWriter.cs)
- [src/Core/Types/TypeStore.cs](src/Core/Types/TypeStore.cs)
- [src/Core/Types/TypeVariable.cs](src/Core/Types/TypeVariable.cs)
- [src/Core/Types/Unifier.cs](src/Core/Types/Unifier.cs)
- [src/Core/Types/UnionType.cs](src/Core/Types/UnionType.cs)
- [src/Core/Types/UnknownType.cs](src/Core/Types/UnknownType.cs)
- [src/Decompiler/Analysis/ConstDivisionImplementedByMultiplication.cs](src/Decompiler/Analysis/ConstDivisionImplementedByMultiplication.cs)
- [src/Decompiler/Loading/UnpackingService.cs](src/Decompiler/Loading/UnpackingService.cs)
- [src/Decompiler/Scanning/DataScanner.cs](src/Decompiler/Scanning/DataScanner.cs)
- [src/Decompiler/Scanning/GlobalDataWorkItem.cs](src/Decompiler/Scanning/GlobalDataWorkItem.cs)
- [src/Decompiler/Scanning/ScannerBase.cs](src/Decompiler/Scanning/ScannerBase.cs)
- [src/Decompiler/Scanning/VarargsFormatScanner.cs](src/Decompiler/Scanning/VarargsFormatScanner.cs)
- [src/Decompiler/Typing/ArrayExpressionMatcher.cs](src/Decompiler/Typing/ArrayExpressionMatcher.cs)
- [src/Decompiler/Typing/ComplexExpressionBuilder.cs](src/Decompiler/Typing/ComplexExpressionBuilder.cs)
- [src/Decompiler/Typing/ComplexTypeNamer.cs](src/Decompiler/Typing/ComplexTypeNamer.cs)
- [src/Decompiler/Typing/DataTypeBuilder.cs](src/Decompiler/Typing/DataTypeBuilder.cs)
- [src/Decompiler/Typing/EquivalenceClassBuilder.cs](src/Decompiler/Typing/EquivalenceClassBuilder.cs)
- [src/Decompiler/Typing/ExpressionNormalizer.cs](src/Decompiler/Typing/ExpressionNormalizer.cs)
- [src/Decompiler/Typing/ExpressionTypeAscender.cs](src/Decompiler/Typing/ExpressionTypeAscender.cs)
- [src/Decompiler/Typing/ExpressionTypeDescender.cs](src/Decompiler/Typing/ExpressionTypeDescender.cs)
- [src/Decompiler/Typing/PtrPrimitiveReplacer.cs](src/Decompiler/Typing/PtrPrimitiveReplacer.cs)
- [src/Decompiler/Typing/TraitCollector.cs](src/Decompiler/Typing/TraitCollector.cs)
- [src/Decompiler/Typing/TypeAnalyzer.cs](src/Decompiler/Typing/TypeAnalyzer.cs)
- [src/Decompiler/Typing/TypeCollector.cs](src/Decompiler/Typing/TypeCollector.cs)
- [src/Decompiler/Typing/TypeTransformer.cs](src/Decompiler/Typing/TypeTransformer.cs)
- [src/Decompiler/Typing/TypedConstantRewriter.cs](src/Decompiler/Typing/TypedConstantRewriter.cs)
- [src/Decompiler/Typing/TypedExpressionRewriter.cs](src/Decompiler/Typing/TypedExpressionRewriter.cs)
- [src/Environments/Cpm/cpm_map.xml](src/Environments/Cpm/cpm_map.xml)
- [src/Environments/NeoGeo/NeoGeoPocket.xml](src/Environments/NeoGeo/NeoGeoPocket.xml)
- [src/Environments/SegaGenesis/SegaGenesis.xml](src/Environments/SegaGenesis/SegaGenesis.xml)
- [src/Environments/Trs80/Trs80Rom.xml](src/Environments/Trs80/Trs80Rom.xml)
- [src/Environments/Wii/Wii.xml](src/Environments/Wii/Wii.xml)
- [src/Environments/Windows/msvcrt.inc](src/Environments/Windows/msvcrt.inc)
- [src/Gui/MruList.cs](src/Gui/MruList.cs)
- [src/UnitTests/Arch/PowerPC/PowerPcCallingConventionTests.cs](src/UnitTests/Arch/PowerPC/PowerPcCallingConventionTests.cs)
- [src/UnitTests/Core/Loading/CHeaderLoaderTests.cs](src/UnitTests/Core/Loading/CHeaderLoaderTests.cs)
- [src/UnitTests/Core/Serialization/ArgumentSerializerTests.cs](src/UnitTests/Core/Serialization/ArgumentSerializerTests.cs)
- [src/UnitTests/Core/Serialization/ProcedureSerializerTests.cs](src/UnitTests/Core/Serialization/ProcedureSerializerTests.cs)
- [src/UnitTests/Core/Serialization/ProjectPersisterTests.cs](src/UnitTests/Core/Serialization/ProjectPersisterTests.cs)
- [src/UnitTests/Core/Serialization/SerializedLibraryTests.cs](src/UnitTests/Core/Serialization/SerializedLibraryTests.cs)
- [src/UnitTests/Core/Serialization/SerializedSequenceTests.cs](src/UnitTests/Core/Serialization/SerializedSequenceTests.cs)
- [src/UnitTests/Core/Serialization/SerializedSignatureTests.cs](src/UnitTests/Core/Serialization/SerializedSignatureTests.cs)
- [src/UnitTests/Core/TypeLibraryDeserializerTests.cs](src/UnitTests/Core/TypeLibraryDeserializerTests.cs)
- [src/UnitTests/Decompiler/Typing/ArrayExpressionMatcherTests.cs](src/UnitTests/Decompiler/Typing/ArrayExpressionMatcherTests.cs)
- [src/UnitTests/Decompiler/Typing/ExpressionNormalizerTests.cs](src/UnitTests/Decompiler/Typing/ExpressionNormalizerTests.cs)
- [src/UnitTests/Environments/SegaGenesis/RomLoaderTests.cs](src/UnitTests/Environments/SegaGenesis/RomLoaderTests.cs)
- [src/UnitTests/Environments/Windows/MipsCallingConventionTests.cs](src/UnitTests/Environments/Windows/MipsCallingConventionTests.cs)
- [src/UnitTests/Environments/Windows/X86_64CallingConventionTests.cs](src/UnitTests/Environments/Windows/X86_64CallingConventionTests.cs)
- [src/tests/Typing/DtbGlobalArray.exp](src/tests/Typing/DtbGlobalArray.exp)
- [src/tests/Typing/TrcoFnPointerMock.exp](src/tests/Typing/TrcoFnPointerMock.exp)
- [src/tests/Typing/TrcoGlobalArray.exp](src/tests/Typing/TrcoGlobalArray.exp)
- [src/tests/Typing/TrcoIntelIndexedAddressingMode.exp](src/tests/Typing/TrcoIntelIndexedAddressingMode.exp)
- [src/tests/Typing/TrcoSegmentedMemoryPointer.exp](src/tests/Typing/TrcoSegmentedMemoryPointer.exp)
- [src/tests/Typing/TrcoStaggeredArraysMock.exp](src/tests/Typing/TrcoStaggeredArraysMock.exp)
- [src/tests/Typing/TycoReg00012.exp](src/tests/Typing/TycoReg00012.exp)

</details>



## Purpose and Scope

The Reko Type System is responsible for inferring data types from the binary code during the decompilation process. It plays a critical role in transforming low-level memory accesses and operations into high-level language constructs like structs, arrays, and function calls. This page describes the architecture of Reko's type system, including its components, type inference algorithms, and the process of rewriting expressions with type information.

For details about the Static Single Assignment (SSA) transformation that precedes type analysis, see [SSA Transformation](#4.1).

## Core Concepts

The type system builds on several fundamental concepts:

### Type Variables and Equivalence Classes

Each expression in the program is assigned a type variable that represents its inferred type. Type variables that must have the same type are grouped into equivalence classes through unification.

```mermaid
graph TD
    subgraph "Type Variables & Classes"
        TV["TypeVariable"] --> |"belongs to"| EC["EquivalenceClass"]
        Expression --> |"has"| TV
        TV2["TypeVariable"] --> |"belongs to"| EC
        Expression2["Another Expression"] --> |"has"| TV2
        EC --> |"has representative"| TV3["Representative TypeVariable"]
        EC --> |"has DataType"| DT["DataType"]
    end
```

Sources: [src/Decompiler/Typing/EquivalenceClassBuilder.cs:36-396](), [src/Decompiler/Typing/TypeCollector.cs:33-284]()

### Data Type Hierarchy

Reko's type system supports a rich hierarchy of data types:

```mermaid
classDiagram
    class DataType {
        +BitSize: int
        +Domain: Domain
        +IsWord: bool
        +IsPointer: bool
        +Accept(IDataTypeVisitor)
        +Accept<T>(IDataTypeVisitor<T>) T
        +Clone(IDictionary<DataType, DataType>) DataType
    }
    class PrimitiveType {
        +Create(Domain, int) PrimitiveType
        +CreateWord(int) PrimitiveType
    }
    class PointerType {
        +Pointee: DataType
    }
    class MemberPointer {
        +Pointee: DataType
    }
    class StructureType {
        +Fields: List<StructureField>
    }
    class ArrayType {
        +ElementType: DataType
    }
    class UnionType {
        +Alternatives: List<UnionAlternative>
    }
    class FunctionType {
        +Outputs: Identifier[]
        +Parameters: Identifier[]
        +IsVariadic: bool
    }
    class EnumType {
        +UnderlyingType: PrimitiveType
    }
    class TypeVariable {
        +DataType: DataType
        +OriginalDataType: DataType
    }
    class EquivalenceClass {
        +Representative: TypeVariable
        +DataType: DataType
    }
    
    DataType <|-- PrimitiveType
    DataType <|-- PointerType
    DataType <|-- MemberPointer
    DataType <|-- StructureType
    DataType <|-- ArrayType
    DataType <|-- UnionType
    DataType <|-- FunctionType
    DataType <|-- EnumType
    DataType <|-- TypeVariable
    DataType <|-- EquivalenceClass
    
    StructureType --> "many" StructureField
    StructureField --> "1" DataType

    PointerType --> "1" DataType: pointee
    ArrayType --> "1" DataType: elementType
    UnionType --> "many" DataType: alternatives
    FunctionType --> "1" Identifier: ReturnValue
    FunctionType --> "many" Identifier: Parameters
```
The `DataType` class is the abstract base for all types [src/Core/Types/DataType.cs:38-100](). `PrimitiveType` represents basic machine types like integers, floats, and booleans [src/Core/Types/PrimitiveType.cs:38-54](). `PointerType` and `MemberPointer` represent pointers, with `Pointee` indicating the type they point to [src/Core/Types/PointerType.cs:38-54](). `StructureType` and `UnionType` model aggregate data types, containing `StructureField`s or `UnionAlternative`s respectively [src/Core/Types/StructureType.cs:38-54](), [src/Core/Types/UnionType.cs:38-54](). `ArrayType` represents arrays with an `ElementType` [src/Core/Types/ArrayType.cs:38-54](). `FunctionType` describes function signatures, including `Outputs` (return values) and `Parameters` [src/Core/Types/FunctionType.cs:46-77](). `TypeVariable` and `EquivalenceClass` are internal types used during type inference [src/Core/Types/TypeVariable.cs:38-54](), [src/Core/Types/EquivalenceClass.cs:38-54]().

Sources: [src/Core/Types/PrimitiveType.cs:38-54](), [src/Core/Types/DataType.cs:38-100](), [src/Core/Types/PointerType.cs:38-54](), [src/Core/Types/MemberPointer.cs:38-54](), [src/Core/Types/StructureType.cs:38-54](), [src/Core/Types/ArrayType.cs:38-54](), [src/Core/Types/UnionType.cs:38-54](), [src/Core/Types/FunctionType.cs:46-77](), [src/Core/Types/TypeVariable.cs:38-54](), [src/Core/Types/EquivalenceClass.cs:38-54]()

## Type Inference Process

The type inference process is divided into several phases that work together to build a complete picture of the program's types:

```mermaid
flowchart TB
    subgraph "Type Inference Pipeline"
        Start["Program with Instructions"] --> AEN[("ExpressionNormalizer.Transform()\n(Normalize expressions)")]
        AEN --> ECB["EquivalenceClassBuilder.Build()\n(Build equivalence classes)"]
        ECB --> TC["TypeCollector.CollectTypes()\n(Collect data types)"]
        TC --> BECDT["TypeStore.BuildEquivalenceClassDataTypes()\n(Build eq. class data types)"]
        BECDT --> TVR["TypeVariableReplacer.ReplaceTypeVariables()\n(Replace type variables)"]
        TVR --> PPR["PtrPrimitiveReplacer.ReplaceAll()\n(Replace primitive types)"]
        PPR --> TT["TypeTransformer.Transform()\n(Transform data types)"]
        TT --> CTN["ComplexTypeNamer.RenameAllTypes()\n(Rename data types)"]
        CTN --> TER["TypedExpressionRewriter.RewriteProgram()\n(Rewrite Program with type information)"]
        TER --> End["Program with High-Level Types"]
    end

    subgraph "Core Algorithms"
        ETA["ExpressionTypeAscender\n(Bottom-up inference)"]
        ETD["ExpressionTypeDescender\n(Top-down propagation)"]
        TC --- ETA
        TC --- ETD
    end
```

Sources: [src/Decompiler/Typing/TypeAnalyzer.cs:41-167](), [src/Decompiler/Typing/TypeCollector.cs:33-284]()

### Equivalence Class Building

The first phase builds equivalence classes by analyzing expressions and instructions. When two expressions must have the same type (e.g., in an assignment), their type variables are merged into the same equivalence class. The `EquivalenceClassBuilder` is responsible for this process [src/Decompiler/Typing/EquivalenceClassBuilder.cs:36-396](). It iterates through all statements and expressions, ensuring that each expression has a `TypeVariable` and merging `TypeVariable`s when type constraints are identified.

```mermaid
graph LR
    subgraph "Equivalence Class Building"
        a["Assignment: x = y + 1"] --> |"EquivalenceClassBuilder.Build()"| b["TypeVar(x) = TypeVar(y + 1)"]
        b --> c["Merge equivalence classes for TypeVar(x) and TypeVar(y + 1)"]
    end
```

Sources: [src/Decompiler/Typing/EquivalenceClassBuilder.cs:36-396]()

### Type Collection 

This phase gathers type information from expressions using two complementary approaches, implemented by `ExpressionTypeAscender` and `ExpressionTypeDescender` within the `TypeCollector` [src/Decompiler/Typing/TypeCollector.cs:63-64]().

1.  **Bottom-up (Ascender)**: `ExpressionTypeAscender` [src/Decompiler/Typing/ExpressionTypeAscender.cs:36-70]() collects type information from the leaves of expression trees and propagates upward to their roots. It determines the type of an expression based on the types of its operands. For example, the type of `a + b` is inferred from the types of `a` and `b`.
2.  **Top-down (Descender)**: `ExpressionTypeDescender` [src/Decompiler/Typing/ExpressionTypeDescender.cs:40-984]() pushes type information from the roots of expressions down to their leaves. This is crucial for propagating known types (e.g., from function signatures or explicit casts) to their sub-expressions. The `MeetDataType` method [src/Decompiler/Typing/ExpressionTypeDescender.cs:113-116]() is central to this, attempting to unify the current type of an expression with a new, more specific type.

```mermaid
graph TD
    subgraph "Type Collection"
        AscFlow["ExpressionTypeAscender\n(Bottom-up)"]
        DescFlow["ExpressionTypeDescender\n(Top-down)"]
        
        AscFlow --> |"collects"| PrimTypes["Primitive types\nPointer relations\nArithmetic constraints"]
        DescFlow --> |"propagates"| TypeInfo["Type information to\ncomponent expressions"]
    end
```

Sources: [src/Decompiler/Typing/ExpressionTypeAscender.cs:36-70](), [src/Core/Expressions/ExpressionTypeAscenderBase.cs:37-491](), [src/Decompiler/Typing/ExpressionTypeDescender.cs:40-984](), [src/Decompiler/Typing/TypeCollector.cs:63-64]()

### Type Transformation

After collecting and propagating type information, the system transforms primitive types into more complex types like structures, arrays, and function pointers. This is handled by the `TypeTransformer` [src/Decompiler/Typing/TypeTransformer.cs:36-100](), which uses a `DataTypeBuilder` [src/Decompiler/Typing/DataTypeBuilder.cs:40-190]() to construct these complex types.

Sources: [src/Decompiler/Typing/DataTypeBuilder.cs:40-190](), [src/Decompiler/Typing/TypeTransformer.cs:36-100]()

## Structure and Array Detection

One of the most powerful aspects of Reko's type system is its ability to detect structures and arrays from memory access patterns:

```mermaid
flowchart TD
    subgraph "Structure and Array Detection"
        MA["Memory Access\nMem[base + offset]"] --> FD["Field Detection\n(ExpressionTypeDescender.VisitMemAccess)"]
        FD --> SF["Structure Field"]
        
        AI["Array Index\nMem[base + i * size]"] --> AD["Array Detection\n(ArrayExpressionMatcher)"]
        AD --> AT["Array Type"]
    end
```

### Memory Access Analysis

When analyzing memory accesses like `Mem[base + offset]`, the type system can:

1.  Detect structure fields at specific offsets: The `ExpressionTypeDescender.VisitMemAccess` method [src/Decompiler/Typing/ExpressionTypeDescender.cs:211-262]() attempts to identify field accesses within structures.
2.  Identify array accesses with indexed elements: The `ArrayExpressionMatcher` [src/Decompiler/Typing/ArrayExpressionMatcher.cs:36-100]() is used to recognize patterns indicative of array access.
3.  Recognize nested structures and arrays.

Sources: [src/Decompiler/Typing/ExpressionTypeDescender.cs:211-262](), [src/Decompiler/Typing/TraitCollector.cs:99-105](), [src/Decompiler/Typing/ArrayExpressionMatcher.cs:36-100]()

## Expression Rewriting

After type inference, expressions are rewritten to use high-level constructs:

```mermaid
flowchart LR
    subgraph "Expression Rewriting"
        MemAccess["Memory Access\nMem[base + offset]"] --> |"Rewrite"| StructAccess["Structure Access\nstruct->field"]
        ArrayIdx["Mem[base + i * size]"] --> |"Rewrite"| ArrayAccess["Array Access\narray[i]"]
        PtrAdd["ptr + offset"] --> |"Rewrite"| FieldPtr["&struct->field"]
    end
```

### Complex Expression Builder

The `ComplexExpressionBuilder` [src/Decompiler/Typing/ComplexExpressionBuilder.cs:45-519]() transforms complex expressions with inferred types into higher-level language constructs. It handles various scenarios:

-   Converts raw memory accesses to structure field accesses (e.g., `VisitStructure` [src/Decompiler/Typing/ComplexExpressionBuilder.cs:200-240]()).
-   Transforms pointer arithmetic to array accesses (e.g., `VisitArray` [src/Decompiler/Typing/ComplexExpressionBuilder.cs:242-282]()).
-   Handles segment/offset addressing in segmented architectures.

Sources: [src/Decompiler/Typing/ComplexExpressionBuilder.cs:45-519](), [src/Decompiler/Typing/ComplexExpressionBuilder.cs:200-240](), [src/Decompiler/Typing/ComplexExpressionBuilder.cs:242-282]()

### Typed Expression Rewriter

The `TypedExpressionRewriter` [src/Decompiler/Typing/TypedExpressionRewriter.cs:41-484]() is the final phase that rewrites all expressions in the program based on the inferred type information. It iterates through all instructions in the program and transforms them. Key functionalities include:

-   Applying appropriate casts when types don't exactly match (e.g., `MakeAssignment` [src/Decompiler/Typing/TypedExpressionRewriter.cs:131-161]()).
-   Handling special cases like string constants using `TypedConstantRewriter` [src/Decompiler/Typing/TypedConstantRewriter.cs:37-539]().
-   Maintaining type information throughout the transformation.

Sources: [src/Decompiler/Typing/TypedExpressionRewriter.cs:41-484](), [src/Decompiler/Typing/TypedConstantRewriter.cs:37-539](), [src/Decompiler/Typing/TypedExpressionRewriter.cs:131-161]()

## Type System Architecture

The overall architecture of the type system consists of multiple collaborating components:

```mermaid
classDiagram
    class TypeAnalyzer {
        +RewriteProgram(Program program)
    }
    
    class TypeStore {
        +GetTypeVariable(Expression exp) TypeVariable
        +MergeClasses(TypeVariable tv1, TypeVariable tv2)
        +BuildEquivalenceClassDataTypes(TypeFactory factory, IEventListener eventListener)
    }
    
    class EquivalenceClassBuilder {
        +Build(Program program)
        +EnsureTypeVariable(Expression exp) TypeVariable
    }
    
    class TypeCollector {
        +CollectTypes()
        +CollectGlobalType()
    }
    
    class ExpressionTypeAscender {
        +VisitAddress(Address addr) DataType
        +RecordDataType(DataType dt, Expression exp) DataType
    }
    
    class ExpressionTypeDescender {
        +VisitAddress(Address addr, TypeVariable tv) bool
        +MeetDataType(Expression exp, DataType dt)
    }
    
    class TypedExpressionRewriter {
        +RewriteProgram(Program program)
        +TransformAssignment(Assignment a) Instruction
    }
    
    class ComplexExpressionBuilder {
        +BuildComplex(DataType dtResult) Expression
        +VisitStructure(StructureType dt) Expression
        +VisitArray(ArrayType dt) Expression
    }

    class Unifier {
        +AreCompatible(DataType a, DataType b) bool
        +Unify(DataType a, DataType b) DataType
    }

    class TypeLibraryDeserializer {
        +Load(SerializedLibrary sLib) TypeLibrary
        +LoadType(SerializedType sType) DataType
    }
    
    TypeAnalyzer --> EquivalenceClassBuilder: uses
    TypeAnalyzer --> TypeCollector: uses
    TypeAnalyzer --> TypedExpressionRewriter: uses
    TypeAnalyzer --> TypeStore: manages
    
    TypeCollector --> ExpressionTypeAscender: uses
    TypeCollector --> ExpressionTypeDescender: uses
    
    TypedExpressionRewriter --> ComplexExpressionBuilder: uses
    TypedExpressionRewriter --> TypedConstantRewriter: uses
    
    EquivalenceClassBuilder --> TypeStore: updates
    TypeCollector --> TypeStore: updates
    ExpressionTypeDescender --> Unifier: uses
    TypeLibraryDeserializer --> TypeLibrary: populates
    TypeCollector --> TypeLibraryDeserializer: uses for user-defined types
```

Sources: [src/Decompiler/Typing/TypeAnalyzer.cs:41-167](), [src/Core/Types/TypeStore.cs:38-54](), [src/Decompiler/Typing/EquivalenceClassBuilder.cs:36-396](), [src/Decompiler/Typing/TypeCollector.cs:33-284](), [src/Decompiler/Typing/ExpressionTypeAscender.cs:36-70](), [src/Decompiler/Typing/ExpressionTypeDescender.cs:40-984](), [src/Decompiler/Typing/TypedExpressionRewriter.cs:41-484](), [src/Decompiler/Typing/ComplexExpressionBuilder.cs:45-519](), [src/Core/Types/Unifier.cs:35-70](), [src/Core/TypeLibraryDeserializer.cs:37-63]()

## Type Inference Algorithms

### Unification-based Type Inference

Reko's type system uses unification to ensure consistency across type variables. The `Unifier` class [src/Core/Types/Unifier.cs:35-70]() is responsible for this. When two expressions must have the same type, their type variables are unified, which means:

1.  If both have concrete types, they must be compatible (`AreCompatible` method [src/Core/Types/Unifier.cs:74-77]()).
2.  If one has a concrete type and the other doesn't, the concrete type is propagated.
3.  If neither has a concrete type, they are linked so future type assignments affect both.
The `Unify` method [src/Core/Types/Unifier.cs:216-220]() attempts to find a common, most general type for two given types.

Sources: [src/Core/Types/Unifier.cs:35-70](), [src/Core/Types/Unifier.cs:74-77](), [src/Core/Types/Unifier.cs:216-220]()

### Pointer and Structure Analysis

Analyzing pointer operations helps determine structure layouts:

-   Adding a constant to a pointer often indicates field access. The `ExpressionTypeDescender.VisitBinaryExpression` method [src/Decompiler/Typing/ExpressionTypeDescender.cs:196-264]() specifically looks for patterns like `ptr + offset` to infer structure fields.
-   Using a variable index with a pointer suggests array access.
-   The size of memory accesses helps determine field types.

Sources: [src/Decompiler/Typing/ExpressionTypeDescender.cs:196-264]()

## Type Libraries

Reko uses type libraries to provide predefined type information, which can significantly aid the decompilation process. The `TypeLibrary` class [src/Core/TypeLibrary.cs:38-54]() stores collections of types, procedures, globals, and annotations.

The `TypeLibraryDeserializer` [src/Core/TypeLibraryDeserializer.cs:37-63]() is responsible for loading serialized type libraries (typically from XML files, often generated by the `c2xml` tool). It populates a `TypeLibrary` instance with `DataType`s, `Procedure`s, and `GlobalVariable`s. This allows Reko to recognize standard library functions and data structures, improving the quality of the decompiled output.

Sources: [src/Core/TypeLibrary.cs:38-54](), [src/Core/TypeLibraryDeserializer.cs:37-63]()

## Example Type Transformations

| Low-level code | Inferred type | High-level code |
|----------------|---------------|-----------------|
| `Mem[p + 4]` | Structure field | `p->field` |
| `Mem[p + i*4]` | Array access | `p[i]` |
| `p + 4` | Structure field pointer | `&p->field` |
| `*(p + 4)` | Structure field access | `p->field` |
| `Mem[0x10001000]` | Global variable | `global_var` |

## Conclusion

The Reko Type System is a sophisticated component that plays a crucial role in transforming low-level binary code into high-level, readable code. Through a multi-phase process of type variable creation, equivalence class building, type inference, and expression rewriting, it enables the decompiler to recover complex data structures and produce output that more closely resembles the original source code.

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Core/Expressions/Conversion.cs](src/Core/Expressions/Conversion.cs)
- [src/Core/Loading/ILoader.cs](src/Core/Loading/ILoader.cs)
- [src/Core/Program.cs](src/Core/Program.cs)
- [src/Core/Project.cs](src/Core/Project.cs)
- [src/Core/Serialization/ProjectLoader.cs](src/Core/Serialization/ProjectLoader.cs)
- [src/Core/Serialization/ProjectSaver.cs](src/Core/Serialization/ProjectSaver.cs)
- [src/Core/Serialization/Project_v3.cs](src/Core/Serialization/Project_v3.cs)
- [src/Core/Serialization/Project_v4.cs](src/Core/Serialization/Project_v4.cs)
- [src/Core/Serialization/Project_v5.cs](src/Core/Serialization/Project_v5.cs)
- [src/Core/UserData.cs](src/Core/UserData.cs)
- [src/Decompiler/Decompiler.cs](src/Decompiler/Decompiler.cs)
- [src/Decompiler/Loading/Loader.cs](src/Decompiler/Loading/Loader.cs)
- [src/Drivers/AvaloniaShell/AvaloniaShell.csproj](src/Drivers/AvaloniaShell/AvaloniaShell.csproj)
- [src/Drivers/CmdLine/CmdLineDriver.cs](src/Drivers/CmdLine/CmdLineDriver.cs)
- [src/Drivers/CmdLine/CmdLineListener.cs](src/Drivers/CmdLine/CmdLineListener.cs)
- [src/Environments/SysV/SysV.csproj](src/Environments/SysV/SysV.csproj)
- [src/Environments/Windows/Windows.csproj](src/Environments/Windows/Windows.csproj)
- [src/Gui/Controls/KeyEventArgs.cs](src/Gui/Controls/KeyEventArgs.cs)
- [src/Gui/Forms/IJumpTableDialog.cs](src/Gui/Forms/IJumpTableDialog.cs)
- [src/Gui/Forms/IMainForm.cs](src/Gui/Forms/IMainForm.cs)
- [src/Gui/Forms/ISegmentEditorDialog.cs](src/Gui/Forms/ISegmentEditorDialog.cs)
- [src/Gui/Forms/InitialPageInteractor.cs](src/Gui/Forms/InitialPageInteractor.cs)
- [src/Gui/Forms/MainFormInteractor.cs](src/Gui/Forms/MainFormInteractor.cs)
- [src/Gui/Gui.csproj](src/Gui/Gui.csproj)
- [src/Gui/ICommandTarget.cs](src/Gui/ICommandTarget.cs)
- [src/Gui/Images/info.png](src/Gui/Images/info.png)
- [src/Gui/JumpVectorNavigator.cs](src/Gui/JumpVectorNavigator.cs)
- [src/Gui/Services/IStatusBarService.cs](src/Gui/Services/IStatusBarService.cs)
- [src/Gui/ViewModels/Tools/ProcedureListViewModel.cs](src/Gui/ViewModels/Tools/ProcedureListViewModel.cs)
- [src/Gui/decompiler-menus.xml](src/Gui/decompiler-menus.xml)
- [src/UnitTests/Core/ProgramTests.cs](src/UnitTests/Core/ProgramTests.cs)
- [src/UnitTests/Core/Serialization/ProjectLoaderTests.cs](src/UnitTests/Core/Serialization/ProjectLoaderTests.cs)
- [src/UnitTests/Core/Serialization/ProjectSerializerTests.cs](src/UnitTests/Core/Serialization/ProjectSerializerTests.cs)
- [src/UnitTests/Core/Serialization/SerializedProjectTests.cs](src/UnitTests/Core/Serialization/SerializedProjectTests.cs)
- [src/UnitTests/Gui/Design/ProgramDesignerTests.cs](src/UnitTests/Gui/Design/ProgramDesignerTests.cs)
- [src/UnitTests/Mocks/FakeDecompilerEventListener.cs](src/UnitTests/Mocks/FakeDecompilerEventListener.cs)
- [src/UnitTests/Mocks/FakeStatusBarService.cs](src/UnitTests/Mocks/FakeStatusBarService.cs)
- [src/UnitTests/Mocks/MockFactory.cs](src/UnitTests/Mocks/MockFactory.cs)
- [src/UserInterfaces/AvaloniaUI/App.axaml.cs](src/UserInterfaces/AvaloniaUI/App.axaml.cs)
- [src/UserInterfaces/AvaloniaUI/Assets/App.ico](src/UserInterfaces/AvaloniaUI/Assets/App.ico)
- [src/UserInterfaces/AvaloniaUI/AvaloniaUI.csproj](src/UserInterfaces/AvaloniaUI/AvaloniaUI.csproj)
- [src/UserInterfaces/AvaloniaUI/Services/AvaloniaEventListener.cs](src/UserInterfaces/AvaloniaUI/Services/AvaloniaEventListener.cs)
- [src/UserInterfaces/AvaloniaUI/Services/AvaloniaServiceFactory.cs](src/UserInterfaces/AvaloniaUI/Services/AvaloniaServiceFactory.cs)
- [src/UserInterfaces/AvaloniaUI/Services/AvaloniaStatusBarService.cs](src/UserInterfaces/AvaloniaUI/Services/AvaloniaStatusBarService.cs)
- [src/UserInterfaces/AvaloniaUI/Services/AvaloniaTabControlHostService.cs](src/UserInterfaces/AvaloniaUI/Services/AvaloniaTabControlHostService.cs)
- [src/UserInterfaces/AvaloniaUI/Services/AvaloniaUiPreferencesService.cs](src/UserInterfaces/AvaloniaUI/Services/AvaloniaUiPreferencesService.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/CommandItem.cs](src/UserInterfaces/AvaloniaUI/ViewModels/CommandItem.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/CommandItemAdapter.cs](src/UserInterfaces/AvaloniaUI/ViewModels/CommandItemAdapter.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/DockFactory.cs](src/UserInterfaces/AvaloniaUI/ViewModels/DockFactory.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/Documents/SegmentListViewModel.cs](src/UserInterfaces/AvaloniaUI/ViewModels/Documents/SegmentListViewModel.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/MainViewModel.cs](src/UserInterfaces/AvaloniaUI/ViewModels/MainViewModel.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/MenuStatusSetter.cs](src/UserInterfaces/AvaloniaUI/ViewModels/MenuStatusSetter.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/MenuSystem.cs](src/UserInterfaces/AvaloniaUI/ViewModels/MenuSystem.cs)
- [src/UserInterfaces/AvaloniaUI/Views/Documents/SegmentListView.axaml](src/UserInterfaces/AvaloniaUI/Views/Documents/SegmentListView.axaml)
- [src/UserInterfaces/AvaloniaUI/Views/MainView.axaml](src/UserInterfaces/AvaloniaUI/Views/MainView.axaml)
- [src/UserInterfaces/AvaloniaUI/Views/MainView.axaml.cs](src/UserInterfaces/AvaloniaUI/Views/MainView.axaml.cs)
- [src/UserInterfaces/AvaloniaUI/Views/MainWindow.axaml](src/UserInterfaces/AvaloniaUI/Views/MainWindow.axaml)
- [src/UserInterfaces/AvaloniaUI/Views/MainWindow.axaml.cs](src/UserInterfaces/AvaloniaUI/Views/MainWindow.axaml.cs)
- [src/UserInterfaces/AvaloniaUI/Views/Tools/DiagnosticsView.axaml.cs](src/UserInterfaces/AvaloniaUI/Views/Tools/DiagnosticsView.axaml.cs)
- [src/UserInterfaces/AvaloniaUI/Views/Tools/ProcedureListToolView.axaml](src/UserInterfaces/AvaloniaUI/Views/Tools/ProcedureListToolView.axaml)
- [src/UserInterfaces/AvaloniaUI/Views/Tools/ProcedureListToolView.axaml.cs](src/UserInterfaces/AvaloniaUI/Views/Tools/ProcedureListToolView.axaml.cs)
- [src/UserInterfaces/WindowsForms/Controls/CommandMenuItem.cs](src/UserInterfaces/WindowsForms/Controls/CommandMenuItem.cs)
- [src/UserInterfaces/WindowsForms/Controls/MenuStatusSetter.cs](src/UserInterfaces/WindowsForms/Controls/MenuStatusSetter.cs)
- [src/UserInterfaces/WindowsForms/Forms/MainForm.Designer.cs](src/UserInterfaces/WindowsForms/Forms/MainForm.Designer.cs)
- [src/UserInterfaces/WindowsForms/Forms/MainForm.cs](src/UserInterfaces/WindowsForms/Forms/MainForm.cs)
- [src/UserInterfaces/WindowsForms/Forms/MainForm.resx](src/UserInterfaces/WindowsForms/Forms/MainForm.resx)
- [src/UserInterfaces/WindowsForms/Forms/SegmentListViewInteractor.cs](src/UserInterfaces/WindowsForms/Forms/SegmentListViewInteractor.cs)
- [src/UserInterfaces/WindowsForms/ProcedureListService.cs](src/UserInterfaces/WindowsForms/ProcedureListService.cs)
- [src/UserInterfaces/WindowsForms/WindowsDecompilerEventListener.cs](src/UserInterfaces/WindowsForms/WindowsDecompilerEventListener.cs)
- [src/UserInterfaces/WindowsForms/WindowsFormsRegistryService.cs](src/UserInterfaces/WindowsForms/WindowsFormsRegistryService.cs)
- [src/UserInterfaces/WindowsForms/WindowsServiceFactory.cs](src/UserInterfaces/WindowsForms/WindowsServiceFactory.cs)
- [src/tests/Core/SudSaveProject.exp](src/tests/Core/SudSaveProject.exp)
- [src/tests/Core/SudWrite.exp](src/tests/Core/SudWrite.exp)

</details>



This page documents the user interface architecture in the Reko decompiler. It covers the different user interfaces supported by Reko, their architecture, how they interact with the core decompiler engine, and their main components.

## Overview

Reko supports multiple user interfaces that provide different ways to interact with the core decompilation engine:

1.  **Windows GUI** - A feature-rich graphical interface based on Windows Forms.
2.  **Avalonia UI** - A modern, cross-platform UI utilizing the MVVM pattern.
3.  **Command Line Interface (CLI)** - A console-based interface for batch processing and scripting.
4.  **Web Interface** - A browser-based interface for remote interaction.

Each interface interacts with the core `Decompiler` class [src/Decompiler/Decompiler.cs:47-48](), which acts as the main driver for loading, scanning, and analyzing binaries.

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["CmdLineDriver"]
        GUI["MainForm (WinForms)"]
        AV["MainViewModel (Avalonia)"]
    end
    
    subgraph "Application Services"
        DS["IDecompilerService"]
        LDR["ILoader"]
        CFG["IConfigurationService"]
        EL["IDecompilerEventListener"]
    end
    
    subgraph "Decompiler Engine"
        DEC["Decompiler"]
    end
    
    CLI --> DS
    GUI --> DS
    AV --> DS
    
    DS --> DEC
    DEC --> LDR
    DEC --> CFG
    DEC --> EL
```

Sources:
- [src/Decompiler/Decompiler.cs:42-154]()
- [src/Drivers/CmdLine/CmdLineDriver.cs:50-73]()
- [src/Gui/Forms/MainFormInteractor.cs:49-138]()

## Service-based Architecture

All user interfaces in Reko use a service-based architecture to interact with the core decompiler. Services are registered with a `ServiceContainer` [src/Drivers/CmdLine/CmdLineDriver.cs:52-70]() and are used to decouple the UI from the core logic.

### Core Services

The following table describes the primary services used across interfaces:

| Service | Interface | Purpose |
|---------|-----------|---------|
| `IDecompilerService` | `IDecompilerService` | Holds the active `Decompiler` instance. |
| `IConfigurationService` | `IConfigurationService` | Manages `reko.config` and plugin discovery. |
| `ILoader` | `ILoader` | Handles loading binaries into `Project` or `Program` objects. |
| `IFileSystemService` | `IFileSystemService` | Provides abstracted file I/O. |
| `IDecompilerEventListener` | `IDecompilerEventListener` | Routes engine events (progress, errors) to the UI. |

Sources:
- [src/Decompiler/Decompiler.cs:58-67]()
- [src/Gui/Forms/MainFormInteractor.cs:154-200]()
- [src/Drivers/CmdLine/CmdLineDriver.cs:52-70]()

## Graphical User Interfaces

Reko provides two primary graphical frontends. For detailed technical information on their implementation, see **[Windows Forms and Avalonia GUI](#5.1)**.

### Windows Forms
The legacy but feature-complete interface. It uses the `MainFormInteractor` [src/Gui/Forms/MainFormInteractor.cs:49-52]() to manage state and communication between the `MainForm` and the decompiler engine. It follows a "Phase" model where the user progresses through `Initial`, `Scanned`, `Analyzed`, and `Final` states [src/Gui/Forms/MainFormInteractor.cs:140-153]().

### Avalonia UI
A cross-platform alternative using the ReactiveUI framework. It relies on `MainViewModel` and a `DockFactory` to provide a flexible, pane-based layout similar to modern IDEs.

Sources:
- [src/Gui/Forms/MainFormInteractor.cs:140-153]()
- [src/UserInterfaces/AvaloniaUI/ViewModels/MainViewModel.cs]()
- [src/UserInterfaces/AvaloniaUI/ViewModels/DockFactory.cs]()

## Command-Line Interface and Scripting

The CLI is driven by the `CmdLineDriver` [src/Drivers/CmdLine/CmdLineDriver.cs:41-42](). It is designed for non-interactive use, automation, and headless environments.

For details on arguments, commands, and the Python scripting integration, see **[Command-Line Interface and Scripting](#5.2)**.

### Execution Flow
The `CmdLineDriver.Execute` method [src/Drivers/CmdLine/CmdLineDriver.cs:88-126]() parses `CmdLineOptions` and dispatches to specific actions:
*   **Decompile**: Invokes the full pipeline via `ldr.Load` and `Decompiler.Decompile` [src/Drivers/CmdLine/CmdLineDriver.cs:181-195]().
*   **Assemble**: Uses `IAssembler` to convert source to binary [src/Drivers/CmdLine/CmdLineDriver.cs:107-109]().
*   **Dump**: Outputs internal metadata or raw information [src/Drivers/CmdLine/CmdLineDriver.cs:110-113]().

Sources:
- [src/Drivers/CmdLine/CmdLineDriver.cs:88-195]()
- [src/Decompiler/Loading/Loader.cs:139-154]()

## Project Serialization

User interfaces interact with the filesystem primarily through Reko Project files (`.dcproject`). These files are serialized versions of the `Project` [src/Core/Project.cs]() class, which aggregates multiple `Program` [src/Core/Program.cs]() objects.

Serialization is handled by:
*   `ProjectLoader`: Deserializes XML into `Project` instances, supporting versions v3, v4, and v5 [src/Core/Serialization/ProjectLoader.cs:144-171]().
*   `ProjectSaver`: Serializes the current state of a `Project` (including user-defined procedures and register values) back to XML [src/Core/Serialization/ProjectSaver.cs:58-82]().

```mermaid
classDiagram
    class Project {
        +List~Program~ Programs
        +TypeLibrary Metadata
    }
    class Program {
        +IMemory Memory
        +IProcessorArchitecture Architecture
        +IPlatform Platform
        +UserData User
    }
    class UserData {
        +List~UserProcedure~ Procedures
        +List~ImageSegment~ Segments
    }
    Project *-- Program
    Program *-- UserData
```

Sources:
- [src/Core/Project.cs]()
- [src/Core/Program.cs:52-121]()
- [src/Core/Serialization/ProjectLoader.cs:157-171]()
- [src/Core/Serialization/ProjectSaver.cs:85-127]()

---

# Page: Windows Forms and Avalonia GUI

# Windows Forms and Avalonia GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Arch/Pdp/Output/Word36MemoryFormatter.cs](src/Arch/Pdp/Output/Word36MemoryFormatter.cs)
- [src/Core/AddressRange.cs](src/Core/AddressRange.cs)
- [src/Core/Output/Dumper.cs](src/Core/Output/Dumper.cs)
- [src/Core/Output/FormatterInstructionWriter.cs](src/Core/Output/FormatterInstructionWriter.cs)
- [src/Core/Output/IMemoryFormatterOutput.cs](src/Core/Output/IMemoryFormatterOutput.cs)
- [src/Core/Output/MemoryFormatter.cs](src/Core/Output/MemoryFormatter.cs)
- [src/Core/Output/TextMemoryFormatterOutput.cs](src/Core/Output/TextMemoryFormatterOutput.cs)
- [src/Drivers/AvaloniaShell/AvaloniaShell.csproj](src/Drivers/AvaloniaShell/AvaloniaShell.csproj)
- [src/Gui/AddressSearchResult.cs](src/Gui/AddressSearchResult.cs)
- [src/Gui/Commands/Cmd_MarkProcedures.cs](src/Gui/Commands/Cmd_MarkProcedures.cs)
- [src/Gui/Commands/Cmd_ViewWhatPointsHere.cs](src/Gui/Commands/Cmd_ViewWhatPointsHere.cs)
- [src/Gui/Controls/ITreeView.cs](src/Gui/Controls/ITreeView.cs)
- [src/Gui/Controls/KeyEventArgs.cs](src/Gui/Controls/KeyEventArgs.cs)
- [src/Gui/Design/ProcedureDesigner.cs](src/Gui/Design/ProcedureDesigner.cs)
- [src/Gui/Forms/AnalyzedPageInteractor.cs](src/Gui/Forms/AnalyzedPageInteractor.cs)
- [src/Gui/Forms/DecompilerPhases.cs](src/Gui/Forms/DecompilerPhases.cs)
- [src/Gui/Forms/FinalPageInteractor.cs](src/Gui/Forms/FinalPageInteractor.cs)
- [src/Gui/Forms/IMainForm.cs](src/Gui/Forms/IMainForm.cs)
- [src/Gui/Forms/ISegmentEditorDialog.cs](src/Gui/Forms/ISegmentEditorDialog.cs)
- [src/Gui/Forms/PhasePageInteractor.cs](src/Gui/Forms/PhasePageInteractor.cs)
- [src/Gui/Forms/PreScanPageInteractor.cs](src/Gui/Forms/PreScanPageInteractor.cs)
- [src/Gui/Forms/ScannedPageInteractor.cs](src/Gui/Forms/ScannedPageInteractor.cs)
- [src/Gui/ICommandTarget.cs](src/Gui/ICommandTarget.cs)
- [src/Gui/Images/info.png](src/Gui/Images/info.png)
- [src/Gui/Services/ILowLevelViewService.cs](src/Gui/Services/ILowLevelViewService.cs)
- [src/Gui/Services/ISearchResultService.cs](src/Gui/Services/ISearchResultService.cs)
- [src/Gui/Services/IStatusBarService.cs](src/Gui/Services/IStatusBarService.cs)
- [src/Gui/TextViewing/MixedCodeDataModel.SpanGenerator.cs](src/Gui/TextViewing/MixedCodeDataModel.SpanGenerator.cs)
- [src/Gui/TextViewing/MixedCodeDataModel.cs](src/Gui/TextViewing/MixedCodeDataModel.cs)
- [src/Gui/ViewModels/Tools/ProcedureListViewModel.cs](src/Gui/ViewModels/Tools/ProcedureListViewModel.cs)
- [src/Gui/Visualizers/AsciiStringVisualizer.cs](src/Gui/Visualizers/AsciiStringVisualizer.cs)
- [src/Gui/Visualizers/CodeDataVisualizer.cs](src/Gui/Visualizers/CodeDataVisualizer.cs)
- [src/Gui/Visualizers/HeatmapVisualizer.cs](src/Gui/Visualizers/HeatmapVisualizer.cs)
- [src/Gui/Visualizers/Visualizer.cs](src/Gui/Visualizers/Visualizer.cs)
- [src/UnitTests/Arch/Pdp/Memory/Word36MemoryAreaTests.cs](src/UnitTests/Arch/Pdp/Memory/Word36MemoryAreaTests.cs)
- [src/UnitTests/Arch/X86/Assembler/AssembleFragmentTests.cs](src/UnitTests/Arch/X86/Assembler/AssembleFragmentTests.cs)
- [src/UnitTests/Arch/X86/Assembler/AssemblerBasic.cs](src/UnitTests/Arch/X86/Assembler/AssemblerBasic.cs)
- [src/UnitTests/Core/Output/DumperTests.cs](src/UnitTests/Core/Output/DumperTests.cs)
- [src/UnitTests/Gui/CodeLocationTests.cs](src/UnitTests/Gui/CodeLocationTests.cs)
- [src/UnitTests/Gui/Commands/Cmd_MarkProcedureTests.cs](src/UnitTests/Gui/Commands/Cmd_MarkProcedureTests.cs)
- [src/UnitTests/Gui/DecompilerServiceTests.cs](src/UnitTests/Gui/DecompilerServiceTests.cs)
- [src/UnitTests/Gui/Design/ProgramDesignerTests.cs](src/UnitTests/Gui/Design/ProgramDesignerTests.cs)
- [src/UnitTests/Gui/Forms/AnalyzedPageInteractorTests.cs](src/UnitTests/Gui/Forms/AnalyzedPageInteractorTests.cs)
- [src/UnitTests/Gui/Forms/InitialPageInteractorTests.cs](src/UnitTests/Gui/Forms/InitialPageInteractorTests.cs)
- [src/UnitTests/Gui/Forms/ScannedPageInteractorTests.cs](src/UnitTests/Gui/Forms/ScannedPageInteractorTests.cs)
- [src/UnitTests/Gui/ProcedureSearchResultTests.cs](src/UnitTests/Gui/ProcedureSearchResultTests.cs)
- [src/UnitTests/ImageLoaders/WebAssembly/WasmDisassemblerTests.cs](src/UnitTests/ImageLoaders/WebAssembly/WasmDisassemblerTests.cs)
- [src/UnitTests/Mocks/FakeStatusBarService.cs](src/UnitTests/Mocks/FakeStatusBarService.cs)
- [src/UnitTests/Mocks/ProgramBuilder.cs](src/UnitTests/Mocks/ProgramBuilder.cs)
- [src/UserInterfaces/AvaloniaUI/App.axaml.cs](src/UserInterfaces/AvaloniaUI/App.axaml.cs)
- [src/UserInterfaces/AvaloniaUI/Assets/App.ico](src/UserInterfaces/AvaloniaUI/Assets/App.ico)
- [src/UserInterfaces/AvaloniaUI/AvaloniaUI.csproj](src/UserInterfaces/AvaloniaUI/AvaloniaUI.csproj)
- [src/UserInterfaces/AvaloniaUI/Controls/VisualizerControl.cs](src/UserInterfaces/AvaloniaUI/Controls/VisualizerControl.cs)
- [src/UserInterfaces/AvaloniaUI/Services/AvaloniaEventListener.cs](src/UserInterfaces/AvaloniaUI/Services/AvaloniaEventListener.cs)
- [src/UserInterfaces/AvaloniaUI/Services/AvaloniaServiceFactory.cs](src/UserInterfaces/AvaloniaUI/Services/AvaloniaServiceFactory.cs)
- [src/UserInterfaces/AvaloniaUI/Services/AvaloniaStatusBarService.cs](src/UserInterfaces/AvaloniaUI/Services/AvaloniaStatusBarService.cs)
- [src/UserInterfaces/AvaloniaUI/Services/AvaloniaTabControlHostService.cs](src/UserInterfaces/AvaloniaUI/Services/AvaloniaTabControlHostService.cs)
- [src/UserInterfaces/AvaloniaUI/Services/AvaloniaUiPreferencesService.cs](src/UserInterfaces/AvaloniaUI/Services/AvaloniaUiPreferencesService.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/CommandItem.cs](src/UserInterfaces/AvaloniaUI/ViewModels/CommandItem.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/CommandItemAdapter.cs](src/UserInterfaces/AvaloniaUI/ViewModels/CommandItemAdapter.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/DockFactory.cs](src/UserInterfaces/AvaloniaUI/ViewModels/DockFactory.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/Documents/SegmentListViewModel.cs](src/UserInterfaces/AvaloniaUI/ViewModels/Documents/SegmentListViewModel.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/MainViewModel.cs](src/UserInterfaces/AvaloniaUI/ViewModels/MainViewModel.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/MenuStatusSetter.cs](src/UserInterfaces/AvaloniaUI/ViewModels/MenuStatusSetter.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/MenuSystem.cs](src/UserInterfaces/AvaloniaUI/ViewModels/MenuSystem.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/Tools/ProjectBrowserViewModel.cs](src/UserInterfaces/AvaloniaUI/ViewModels/Tools/ProjectBrowserViewModel.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/Tools/VisualizerViewModel.cs](src/UserInterfaces/AvaloniaUI/ViewModels/Tools/VisualizerViewModel.cs)
- [src/UserInterfaces/AvaloniaUI/Views/Documents/SegmentListView.axaml](src/UserInterfaces/AvaloniaUI/Views/Documents/SegmentListView.axaml)
- [src/UserInterfaces/AvaloniaUI/Views/MainView.axaml](src/UserInterfaces/AvaloniaUI/Views/MainView.axaml)
- [src/UserInterfaces/AvaloniaUI/Views/MainView.axaml.cs](src/UserInterfaces/AvaloniaUI/Views/MainView.axaml.cs)
- [src/UserInterfaces/AvaloniaUI/Views/MainWindow.axaml](src/UserInterfaces/AvaloniaUI/Views/MainWindow.axaml)
- [src/UserInterfaces/AvaloniaUI/Views/MainWindow.axaml.cs](src/UserInterfaces/AvaloniaUI/Views/MainWindow.axaml.cs)
- [src/UserInterfaces/AvaloniaUI/Views/Tools/DiagnosticsView.axaml.cs](src/UserInterfaces/AvaloniaUI/Views/Tools/DiagnosticsView.axaml.cs)
- [src/UserInterfaces/AvaloniaUI/Views/Tools/ProcedureListToolView.axaml](src/UserInterfaces/AvaloniaUI/Views/Tools/ProcedureListToolView.axaml)
- [src/UserInterfaces/AvaloniaUI/Views/Tools/ProcedureListToolView.axaml.cs](src/UserInterfaces/AvaloniaUI/Views/Tools/ProcedureListToolView.axaml.cs)
- [src/UserInterfaces/AvaloniaUI/Views/Tools/ProjectBrowserView.axaml](src/UserInterfaces/AvaloniaUI/Views/Tools/ProjectBrowserView.axaml)
- [src/UserInterfaces/AvaloniaUI/Views/Tools/ProjectBrowserView.axaml.cs](src/UserInterfaces/AvaloniaUI/Views/Tools/ProjectBrowserView.axaml.cs)
- [src/UserInterfaces/AvaloniaUI/Views/Tools/VisualizerView.axaml](src/UserInterfaces/AvaloniaUI/Views/Tools/VisualizerView.axaml)
- [src/UserInterfaces/AvaloniaUI/Views/Tools/VisualizerView.axaml.cs](src/UserInterfaces/AvaloniaUI/Views/Tools/VisualizerView.axaml.cs)
- [src/UserInterfaces/WindowsForms/CallGraphPane.cs](src/UserInterfaces/WindowsForms/CallGraphPane.cs)
- [src/UserInterfaces/WindowsForms/CfgGraphGenerator.cs](src/UserInterfaces/WindowsForms/CfgGraphGenerator.cs)
- [src/UserInterfaces/WindowsForms/CodeViewInteractor.cs](src/UserInterfaces/WindowsForms/CodeViewInteractor.cs)
- [src/UserInterfaces/WindowsForms/CombinedCodeViewInteractor.cs](src/UserInterfaces/WindowsForms/CombinedCodeViewInteractor.cs)
- [src/UserInterfaces/WindowsForms/Controls/CommandMenuItem.cs](src/UserInterfaces/WindowsForms/Controls/CommandMenuItem.cs)
- [src/UserInterfaces/WindowsForms/Controls/ImageMapView.Painter.cs](src/UserInterfaces/WindowsForms/Controls/ImageMapView.Painter.cs)
- [src/UserInterfaces/WindowsForms/Controls/ImageMapView.cs](src/UserInterfaces/WindowsForms/Controls/ImageMapView.cs)
- [src/UserInterfaces/WindowsForms/Controls/LowLevelView.Designer.cs](src/UserInterfaces/WindowsForms/Controls/LowLevelView.Designer.cs)
- [src/UserInterfaces/WindowsForms/Controls/LowLevelView.cs](src/UserInterfaces/WindowsForms/Controls/LowLevelView.cs)
- [src/UserInterfaces/WindowsForms/Controls/LowLevelView.resx](src/UserInterfaces/WindowsForms/Controls/LowLevelView.resx)
- [src/UserInterfaces/WindowsForms/Controls/MemoryControl.cs](src/UserInterfaces/WindowsForms/Controls/MemoryControl.cs)
- [src/UserInterfaces/WindowsForms/Controls/MenuStatusSetter.cs](src/UserInterfaces/WindowsForms/Controls/MenuStatusSetter.cs)
- [src/UserInterfaces/WindowsForms/Controls/MixedCodeDataControl.cs](src/UserInterfaces/WindowsForms/Controls/MixedCodeDataControl.cs)
- [src/UserInterfaces/WindowsForms/Controls/TreeViewWrapper.cs](src/UserInterfaces/WindowsForms/Controls/TreeViewWrapper.cs)
- [src/UserInterfaces/WindowsForms/Controls/VisualizerControl.cs](src/UserInterfaces/WindowsForms/Controls/VisualizerControl.cs)
- [src/UserInterfaces/WindowsForms/DecompilerShellUiService.cs](src/UserInterfaces/WindowsForms/DecompilerShellUiService.cs)
- [src/UserInterfaces/WindowsForms/DisassemblyViewInteractor.cs](src/UserInterfaces/WindowsForms/DisassemblyViewInteractor.cs)
- [src/UserInterfaces/WindowsForms/Forms/MainForm.Designer.cs](src/UserInterfaces/WindowsForms/Forms/MainForm.Designer.cs)
- [src/UserInterfaces/WindowsForms/Forms/MainForm.cs](src/UserInterfaces/WindowsForms/Forms/MainForm.cs)
- [src/UserInterfaces/WindowsForms/Forms/MainForm.resx](src/UserInterfaces/WindowsForms/Forms/MainForm.resx)
- [src/UserInterfaces/WindowsForms/Forms/ProcedureListPanel.Designer.cs](src/UserInterfaces/WindowsForms/Forms/ProcedureListPanel.Designer.cs)
- [src/UserInterfaces/WindowsForms/Forms/SegmentListViewInteractor.cs](src/UserInterfaces/WindowsForms/Forms/SegmentListViewInteractor.cs)
- [src/UserInterfaces/WindowsForms/LowLevelViewInteractor.cs](src/UserInterfaces/WindowsForms/LowLevelViewInteractor.cs)
- [src/UserInterfaces/WindowsForms/ProcedureListService.cs](src/UserInterfaces/WindowsForms/ProcedureListService.cs)
- [src/UserInterfaces/WindowsForms/SearchResultServiceImpl.cs](src/UserInterfaces/WindowsForms/SearchResultServiceImpl.cs)
- [src/UserInterfaces/WindowsForms/UiTools.cs](src/UserInterfaces/WindowsForms/UiTools.cs)
- [src/UserInterfaces/WindowsForms/WindowsFormsRegistryService.cs](src/UserInterfaces/WindowsForms/WindowsFormsRegistryService.cs)
- [src/UserInterfaces/WindowsForms/WindowsServiceFactory.cs](src/UserInterfaces/WindowsForms/WindowsServiceFactory.cs)
- [src/WindowsItp/FakeDecompilerShellUiService.cs](src/WindowsItp/FakeDecompilerShellUiService.cs)
- [src/tests/Fragments/regressions/r00568.asm](src/tests/Fragments/regressions/r00568.asm)

</details>



This page details the implementation of Reko's graphical user interfaces. Reko employs a dual-UI strategy, maintaining a mature **Windows Forms** implementation for Windows users and a modern, cross-platform **Avalonia** implementation. Both interfaces share a common set of ViewModels and Services to ensure consistent decompiler behavior across platforms.

## The Interactor Pattern

Reko uses an "Interactor" pattern to decouple the UI controls from the underlying domain logic and services. Interactors act as the glue between the View (WinForms/Avalonia) and the Core decompiler services.

*   **`MainFormInteractor`**: Manages the lifecycle of the main application window, handling global commands and state changes [src/UserInterfaces/WindowsForms/Forms/MainForm.cs:41-41]().
*   **`LowLevelViewInteractor`**: Orchestrates the interaction between the `MemoryView`, `DisassemblyView`, and `VisualizerControl` within the low-level analysis pane [src/UserInterfaces/WindowsForms/LowLevelViewInteractor.cs:58-65]().
*   **`CombinedCodeViewInteractor`**: Manages the high-level decompiled code view, including the `MixedCodeDataControl` and graph visualizations [src/UserInterfaces/WindowsForms/CombinedCodeViewInteractor.cs:60-61]().

### Data Flow: User Action to Core Analysis
The following diagram illustrates how a user command (marking a procedure) flows from the UI through an Interactor to the Decompiler Core.

**Sequence: Mark Procedure Command**
```mermaid
sequenceDiagram
    participant U as User (UI)
    participant I as ProcedureDesigner
    participant CF as ICommandFactory
    participant CMD as Cmd_MarkProcedures
    participant DS as IDecompilerService
    participant C as Decompiler Core

    U->>I: Right-Click -> "Mark as Procedure"
    I->>CF: EditSignature(program, addr)
    I->>CMD: ExecuteAsync()
    CMD->>DS: ScanProcedure(paddr, arch)
    DS->>C: Recursive Scanner Start
    C-->>DS: Procedure Found
    DS-->>CMD: Result
    CMD->>U: Refresh Project Browser / Procedure List
```
Sources: [src/Gui/Design/ProcedureDesigner.cs:111-140](), [src/Gui/Commands/Cmd_MarkProcedures.cs:53-83](), [src/Gui/Commands/Cmd_MarkProcedures.cs:85-94]()

---

## Windows Forms Implementation

The WinForms UI is the primary interface for Windows. It utilizes a docking system to manage various tool windows and document panes.

### Key Components and Controls
| Control | Class | Description |
| :--- | :--- | :--- |
| **Main Form** | `MainForm` | The top-level container managing menus, toolbars, and the `TabControl` [src/UserInterfaces/WindowsForms/Forms/MainForm.cs:37-40](). |
| **Memory View** | `MemoryControl` | A custom-drawn hex editor/viewer for inspecting raw binary data [src/UserInterfaces/WindowsForms/Controls/MemoryControl.cs:52-52](). |
| **Project Browser** | `ProjectBrowserService` | Displays the `Program` and `Procedure` hierarchy in a tree view [src/UserInterfaces/WindowsForms/WindowsServiceFactory.cs:140-143](). |
| **Procedure List** | `ProcedureListService` | A searchable list of all discovered procedures in the project [src/UserInterfaces/WindowsForms/ProcedureListService.cs:38-39](). |
| **Visualizers** | `VisualizerControl` | Renders memory ranges using graphical algorithms (e.g., byte-to-color) [src/UserInterfaces/WindowsForms/Controls/VisualizerControl.cs:45-45](). |

### Memory Control and Visualization
The `MemoryControl` is responsible for rendering memory contents. It supports selecting address ranges and interacts with the `ISelectionService` [src/UserInterfaces/WindowsForms/Controls/MemoryControl.cs:119-133]().

The `VisualizerControl` provides an alternative view of memory, inspired by tools like IDACyber. It uses `Visualizer` classes to transform byte buffers into color-coded bitmaps [src/UserInterfaces/WindowsForms/Controls/VisualizerControl.cs:170-203]().

**Entity Mapping: Memory Visualization**
```mermaid
graph TD
    subgraph "Code Entity Space"
        MC["MemoryControl (WinForms)"]
        VC["VisualizerControl (WinForms)"]
        VP["Visualizer (Core)"]
        MA["MemoryArea (Core)"]
        SS["ISelectionService (Gui)"]
    end

    MC -- "queries" --> MA
    VC -- "uses" --> VP
    VP -- "reads" --> MA
    MC -- "updates" --> SS
    VC -- "updates" --> SS
```
Sources: [src/UserInterfaces/WindowsForms/Controls/MemoryControl.cs:64-69](), [src/UserInterfaces/WindowsForms/Controls/VisualizerControl.cs:49-55](), [src/UserInterfaces/WindowsForms/Controls/VisualizerControl.cs:170-183]()

---

## AvaloniaUI and MVVM Architecture

The Avalonia implementation follows a strict **Model-View-ViewModel (MVVM)** pattern to support cross-platform execution (Linux, macOS, Windows).

### Service Factory and DI
Reko uses a `WindowsServiceFactory` and an `AvaloniaServiceFactory` to provide platform-specific implementations of common interfaces [src/UserInterfaces/WindowsForms/WindowsServiceFactory.cs:45-46]().

*   **`AvaloniaServiceFactory`**: Instantiates Avalonia-specific UI services, such as the `AvaloniaUiPreferencesService` and `AvaloniaEventListener`.
*   **`MainViewModel`**: The central state container for the Avalonia shell, managing the collection of open documents and tool windows.

### Document and Tool Management
The Avalonia UI uses a docking manager (via `DockFactory`) to handle the layout of:
1.  **Documents**: Code views, disassembly views, and hex views.
2.  **Tools**: Project Browser, Procedure List, Diagnostics, and Search Results.

---

## Code and Disassembly Views

Reko provides several ways to view the results of analysis:

### 1. Disassembly View
Managed by `DisassemblyViewInteractor`, this view displays the linear disassembly of the binary. It uses the `Dumper` class to format instructions, addresses, and raw bytes into a human-readable text model [src/Core/Output/Dumper.cs:35-46]().

### 2. Combined Code View
The `CombinedCodeView` (and its interactor) is the primary view for decompiled output [src/UserInterfaces/WindowsForms/CombinedCodeViewInteractor.cs:52-54](). It consists of:
*   **Mixed Code Control**: Interleaves disassembly with high-level C-like code.
*   **IR/Graph View**: Allows the user to toggle between the Intermediate Representation (IR) and a Control Flow Graph (CFG) rendered via MSAGL [src/UserInterfaces/WindowsForms/CombinedCodeViewInteractor.cs:56-59]().

### 3. Image Map View
The `ImageMapView` provides a high-level overview of the binary's structure, showing segments, code blocks, and data items as a visual map [src/UserInterfaces/WindowsForms/Controls/ImageMapView.cs]().

---

## Navigation and Selection

Navigation across different views is synchronized through the `ISelectedAddressService` and `IEventBus`.

*   **`NavigationInteractor<Address>`**: Maintains a back/forward history of addresses visited by the user, similar to a web browser [src/UserInterfaces/WindowsForms/LowLevelViewInteractor.cs:147-156]().
*   **Selection Synchronization**: When a user clicks an address in the `DisassemblyView`, the `SelectionChanged` event is fired. The `MainFormInteractor` listens for these events and updates other views (like the `MemoryView`) to keep them in sync [src/UserInterfaces/WindowsForms/LowLevelViewInteractor.cs:60-63]().

Sources:
*   `LowLevelViewInteractor`: [src/UserInterfaces/WindowsForms/LowLevelViewInteractor.cs]()
*   `MemoryControl`: [src/UserInterfaces/WindowsForms/Controls/MemoryControl.cs]()
*   `VisualizerControl`: [src/UserInterfaces/WindowsForms/Controls/VisualizerControl.cs]()
*   `CombinedCodeViewInteractor`: [src/UserInterfaces/WindowsForms/CombinedCodeViewInteractor.cs]()
*   `MainForm`: [src/UserInterfaces/WindowsForms/Forms/MainForm.cs]()
*   `Dumper`: [src/Core/Output/Dumper.cs]()
*   `WindowsServiceFactory`: [src/UserInterfaces/WindowsForms/WindowsServiceFactory.cs]()

---

# Page: Command-Line Interface and Scripting

# Command-Line Interface and Scripting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/guide/usermetadata.md](doc/guide/usermetadata.md)
- [src/Core/Hll/C/CharacteristicsParser.cs](src/Core/Hll/C/CharacteristicsParser.cs)
- [src/Core/Hll/C/NamedDataTypeExtractor.cs](src/Core/Hll/C/NamedDataTypeExtractor.cs)
- [src/Core/Loading/ImageLocation.cs](src/Core/Loading/ImageLocation.cs)
- [src/Core/Scripts/ScriptEvent.cs](src/Core/Scripts/ScriptEvent.cs)
- [src/Core/Scripts/ScriptFile.cs](src/Core/Scripts/ScriptFile.cs)
- [src/Drivers/CmdLine/CmdLineListener.cs](src/Drivers/CmdLine/CmdLineListener.cs)
- [src/Drivers/PreBuild.targets](src/Drivers/PreBuild.targets)
- [src/Environments/Msdos/Msdos386Platform.cs](src/Environments/Msdos/Msdos386Platform.cs)
- [src/Environments/Msdos/dpmi.inc](src/Environments/Msdos/dpmi.inc)
- [src/Environments/Msdos/realmodeintservices.xml](src/Environments/Msdos/realmodeintservices.xml)
- [src/Gui/Commands/Cmd_EditSignature.cs](src/Gui/Commands/Cmd_EditSignature.cs)
- [src/Gui/Design/MetadataFileDesigner.cs](src/Gui/Design/MetadataFileDesigner.cs)
- [src/Gui/Design/ScriptFileDesigner.cs](src/Gui/Design/ScriptFileDesigner.cs)
- [src/Gui/Forms/IJumpTableDialog.cs](src/Gui/Forms/IJumpTableDialog.cs)
- [src/Gui/JumpVectorNavigator.cs](src/Gui/JumpVectorNavigator.cs)
- [src/Native/ArmNative/Arm32Disassembler.h](src/Native/ArmNative/Arm32Disassembler.h)
- [src/Native/ArmNative/Arm64Architecture.cpp](src/Native/ArmNative/Arm64Architecture.cpp)
- [src/Native/ArmNative/Arm64Architecture.h](src/Native/ArmNative/Arm64Architecture.h)
- [src/Native/ArmNative/Arm64Disassembler.cpp](src/Native/ArmNative/Arm64Disassembler.cpp)
- [src/Native/ArmNative/Arm64Disassembler.h](src/Native/ArmNative/Arm64Disassembler.h)
- [src/Native/ArmNative/Arm64Instruction.cpp](src/Native/ArmNative/Arm64Instruction.cpp)
- [src/Native/ArmNative/Arm64Rewriter.cpp](src/Native/ArmNative/Arm64Rewriter.cpp)
- [src/Native/ArmNative/Arm64Rewriter.h](src/Native/ArmNative/Arm64Rewriter.h)
- [src/Native/ArmNative/ArmArchitecture.h](src/Native/ArmNative/ArmArchitecture.h)
- [src/Native/ArmNative/NativeInstruction.cpp](src/Native/ArmNative/NativeInstruction.cpp)
- [src/Native/ArmNative/ThumbArchitecture.h](src/Native/ArmNative/ThumbArchitecture.h)
- [src/Scripts/Python/Python.csproj](src/Scripts/Python/Python.csproj)
- [src/Scripts/Python/PythonAPI.cs](src/Scripts/Python/PythonAPI.cs)
- [src/Scripts/Python/PythonModule.cs](src/Scripts/Python/PythonModule.cs)
- [src/Scripts/Python/RekoEventsAPI.cs](src/Scripts/Python/RekoEventsAPI.cs)
- [src/Scripts/Python/RekoProgramAPI.cs](src/Scripts/Python/RekoProgramAPI.cs)
- [src/Scripts/Python/_program.py](src/Scripts/Python/_program.py)
- [src/Scripts/Python/_reko.py](src/Scripts/Python/_reko.py)
- [src/UnitTests/Arch/X86/Disassembler/V20DisassemblerTests.cs](src/UnitTests/Arch/X86/Disassembler/V20DisassemblerTests.cs)
- [src/UnitTests/Core/Hll/C/CharacteristicsParserTests.cs](src/UnitTests/Core/Hll/C/CharacteristicsParserTests.cs)
- [src/UnitTests/Core/Hll/C/NamedDataTypeExtractorTests.cs](src/UnitTests/Core/Hll/C/NamedDataTypeExtractorTests.cs)
- [src/UnitTests/Mocks/FakeDecompilerEventListener.cs](src/UnitTests/Mocks/FakeDecompilerEventListener.cs)
- [src/UserInterfaces/AvaloniaUI/ViewModels/ProcedureDialogModel.cs](src/UserInterfaces/AvaloniaUI/ViewModels/ProcedureDialogModel.cs)
- [src/UserInterfaces/AvaloniaUI/Views/ProcedureDialog.axaml](src/UserInterfaces/AvaloniaUI/Views/ProcedureDialog.axaml)
- [src/UserInterfaces/WindowsForms/Forms/ProcedureDialog.Designer.cs](src/UserInterfaces/WindowsForms/Forms/ProcedureDialog.Designer.cs)
- [src/UserInterfaces/WindowsForms/Forms/ProcedureDialog.cs](src/UserInterfaces/WindowsForms/Forms/ProcedureDialog.cs)
- [src/UserInterfaces/WindowsForms/Forms/ProcedureDialogInteractor.cs](src/UserInterfaces/WindowsForms/Forms/ProcedureDialogInteractor.cs)
- [src/UserInterfaces/WindowsForms/WindowsDecompilerEventListener.cs](src/UserInterfaces/WindowsForms/WindowsDecompilerEventListener.cs)
- [src/tools/c2xml/Program.cs](src/tools/c2xml/Program.cs)
- [src/tools/c2xml/UnitTests/XmlConverterTests.cs](src/tools/c2xml/UnitTests/XmlConverterTests.cs)
- [src/tools/c2xml/XmlConverter.cs](src/tools/c2xml/XmlConverter.cs)
- [subjects/scripting/pyFuncNames.reko/pySample_data.c](subjects/scripting/pyFuncNames.reko/pySample_data.c)
- [subjects/scripting/pyFuncNames.reko/pySample_text.c](subjects/scripting/pyFuncNames.reko/pySample_text.c)
- [subjects/scripting/py_func_names.py](subjects/scripting/py_func_names.py)
- [subjects/scripting/segmented.bin](subjects/scripting/segmented.bin)
- [subjects/scripting/segmented.dcproject](subjects/scripting/segmented.dcproject)
- [subjects/scripting/segmented.py](subjects/scripting/segmented.py)
- [subjects/scripting/segmented.reko/segmented_code.c](subjects/scripting/segmented.reko/segmented_code.c)

</details>



Reko provides a robust command-line interface (CLI) for headless decompilation and a Python-based scripting engine powered by IronPython. These tools allow for automated analysis, batch processing, and user-defined extensions to the decompilation pipeline.

## Command-Line Interface (CmdLineDriver)

The CLI driver serves as the entry point for non-GUI interactions. It utilizes the `CmdLineListener` to handle decompilation events and provide progress feedback to the console.

### CmdLineListener Implementation
The `CmdLineListener` class implements `IDecompilerEventListener` [src/Drivers/CmdLine/CmdLineListener.cs:33-34](). It translates internal decompiler events into console output, handling information, warnings, and errors [src/Drivers/CmdLine/CmdLineListener.cs:72-160]().

| Method | Role | Implementation Detail |
|:---|:---|:---|
| `Info` | Standard output | Writes messages to `Console.Out` [src/Drivers/CmdLine/CmdLineListener.cs:72-81](). |
| `Warn` | Warning output | Prefixes messages with "Warning:" [src/Drivers/CmdLine/CmdLineListener.cs:94-104](). |
| `Error` | Error reporting | Outputs error messages and stack traces for exceptions [src/Drivers/CmdLine/CmdLineListener.cs:121-160](). |
| `Progress` | Progress tracking | Uses an internal `ProgressIndicator` to update the console [src/Drivers/CmdLine/CmdLineListener.cs:43-43](). |

### Data Flow: CLI Event Handling
This diagram illustrates how the `CmdLineListener` bridges the core engine events to the user's terminal.

**CLI Event Data Flow**
```mermaid
graph TD
    subgraph "Core Engine"
        A["DecompilerEngine"] -- "Fires Event" --> B["IDecompilerEventListener"]
    end

    subgraph "CmdLineDriver Space"
        B -- "Implemented by" --> C["CmdLineListener"]
        C -- "Uses" --> D["ProgressIndicator"]
        C -- "Writes to" --> E["Console.Out / Console.Error"]
    end
    
    Sources:["src/Drivers/CmdLine/CmdLineListener.cs:33-222"]
```
Sources: [src/Drivers/CmdLine/CmdLineListener.cs:33-222]()

---

## Python Scripting Engine

Reko integrates **IronPython** to allow users to manipulate the decompilation project programmatically. The engine is encapsulated in the `PythonModule` class [src/Scripts/Python/PythonModule.cs:38-38]().

### Engine Initialization
The engine is created via `PythonModule.CreateEngine`, which sets a recursion limit to prevent crashes during complex script execution [src/Scripts/Python/PythonModule.cs:167-181](). Scripts are evaluated in a specific scope where a `reko` variable is injected as the primary API entry point [src/Scripts/Python/PythonModule.cs:127-136]().

### Scripting APIs
The interface between Python and C# is handled by several wrapper classes:
*   **`PythonAPI`**: Evaluates core Python definitions (`_program.py`, `_reko.py`) to create user-friendly wrappers [src/Scripts/Python/PythonAPI.cs:34-48]().
*   **`RekoProgramAPI`**: Provides methods to read memory, set comments, and modify procedure signatures [src/Scripts/Python/RekoProgramAPI.cs:36-194]().
*   **`RekoEventsAPI`**: Manages the firing of script events [src/Scripts/Python/RekoEventsAPI.cs]().

### Scripting Events
Scripts can subscribe to various stages of the decompilation pipeline via `ScriptEvent` [src/Core/Scripts/ScriptEvent.cs](). When an event fires, `PythonModule.FireEvent` wraps the C# `Program` object into a `RekoProgramAPI` and executes the corresponding Python callback [src/Scripts/Python/PythonModule.cs:71-93]().

**Scripting Interaction Model**
```mermaid
graph LR
    subgraph "Python Script Space"
        Script["User Script (.py)"] -- "Calls" --> RekoWrap["reko object"]
    end

    subgraph "Reko Scripting Bridge"
        RekoWrap -- "Mapped to" --> PAPI["PythonAPI"]
        PAPI -- "Interacts with" --> RPAPI["RekoProgramAPI"]
        RPAPI -- "Manipulates" --> CoreProg["Reko.Core.Program"]
    end

    subgraph "Execution"
        CoreProg -- "Reads Memory" --> Mem["Memory Image"]
        CoreProg -- "Updates" --> User["User Annotations"]
    end
    
    Sources:["src/Scripts/Python/PythonModule.cs:127-136", "src/Scripts/Python/RekoProgramAPI.cs:36-43"]
```

### Key Scripting Functions
| Function | File:Line | Description |
|:---|:---|:---|
| `ReadByte(Address)` | [src/Scripts/Python/RekoProgramAPI.cs:57-60]() | Reads a single byte from the program memory. |
| `SetUserComment(Address, string)` | [src/Scripts/Python/RekoProgramAPI.cs:105-108]() | Adds a persistent comment to a specific address. |
| `SetUserProcedure(Address, string)` | [src/Scripts/Python/RekoProgramAPI.cs:144-171]() | Renames or re-signatures a procedure using C syntax. |
| `Address(ulong)` | [src/Scripts/Python/RekoProgramAPI.cs:45-48]() | Maps a linear address to a Reko `Address` object. |

Sources: [src/Scripts/Python/PythonModule.cs:32-181](), [src/Scripts/Python/PythonAPI.cs:34-77](), [src/Scripts/Python/RekoProgramAPI.cs:36-215]()

---

## c2xml Tool

The `c2xml` tool is a utility designed to convert ANSI C header files into Reko-compatible XML type libraries. This allows the decompiler to recognize external API signatures and data structures.

### Execution Workflow
1.  **Initialization**: The tool loads the Reko configuration and the specified `IPlatform` and `IProcessorArchitecture` [src/tools/c2xml/Program.cs:75-124]().
2.  **Parsing**: It uses `CLexer` and `CParser` to process preprocessed C code [src/tools/c2xml/XmlConverter.cs:80-95]().
3.  **Symbol Table Generation**: Declarations are added to a `SymbolTable`, which handles mapping C types to Reko `PrimitiveType` or `DataType` objects [src/tools/c2xml/XmlConverter.cs:96-108]().
4.  **Serialization**: The final symbols are serialized into a `SerializedLibrary` and written as XML [src/tools/c2xml/XmlConverter.cs:110-116]().

### Command-Line Arguments
The tool uses `DocoptNet` for argument parsing [src/tools/c2xml/Program.cs:80-88]().
*   `-a <arch>`: Processor architecture (e.g., x86-32).
*   `-e <env>`: Operating environment (e.g., win32).
*   `-d <dialect>`: C dialect (`gcc`, `msvc`, `msvcce`) [src/tools/c2xml/XmlConverter.cs:60-78]().
*   `-p`: Explicitly generate pointer sizes [src/tools/c2xml/Program.cs:153-153]().

### Example Output
The tool generates XML structures like `<struct>` and `<typedef>` [src/tools/c2xml/UnitTests/XmlConverterTests.cs:166-198]():
```xml
<library xmlns="http://schemata.jklnet.org/Decompiler">
  <Types>
    <struct name="tagPoint" size="8">
      <field offset="0" name="x"><prim domain="SignedInt" size="4" /></field>
      <field offset="4" name="y"><prim domain="SignedInt" size="4" /></field>
    </struct>
  </Types>
</library>
```

Sources: [src/tools/c2xml/Program.cs:40-164](), [src/tools/c2xml/XmlConverter.cs:41-147](), [src/tools/c2xml/UnitTests/XmlConverterTests.cs:131-200]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/linux/Dockerfile](.ci/linux/Dockerfile)
- [.ci/linux_arm64/Dockerfile](.ci/linux_arm64/Dockerfile)
- [.ci/windows/Dockerfile](.ci/windows/Dockerfile)
- [.cirrus.yml](.cirrus.yml)
- [.github/workflows/reko.yml](.github/workflows/reko.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/FindDotnet.cmake](cmake/FindDotnet.cmake)
- [cmake/FindSevenZip.cmake](cmake/FindSevenZip.cmake)
- [cmake/FindWix.cmake](cmake/FindWix.cmake)
- [cmake/msbuild2cmake.cmake](cmake/msbuild2cmake.cmake)
- [src/BuildTargets/BuildTargets.csproj](src/BuildTargets/BuildTargets.csproj)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Core/Core.csproj](src/Core/Core.csproj)
- [src/Core/Properties/AssemblyInfo.cs](src/Core/Properties/AssemblyInfo.cs)
- [src/Decompiler/Decompiler.csproj](src/Decompiler/Decompiler.csproj)
- [src/Decompiler/Scanning/Trie.cs](src/Decompiler/Scanning/Trie.cs)
- [src/Drivers/CmdLine/App.config](src/Drivers/CmdLine/App.config)
- [src/Drivers/CmdLine/CmdLine.csproj](src/Drivers/CmdLine/CmdLine.csproj)
- [src/Drivers/Common.items](src/Drivers/Common.items)
- [src/Drivers/CommonBuildProperties.items](src/Drivers/CommonBuildProperties.items)
- [src/Drivers/WebSite/website.csproj](src/Drivers/WebSite/website.csproj)
- [src/Drivers/WindowsDecompiler/App.config](src/Drivers/WindowsDecompiler/App.config)
- [src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj](src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj)
- [src/Drivers/reko.config](src/Drivers/reko.config)
- [src/Environments/Windows/Arch/AlphaCallingConvention.cs](src/Environments/Windows/Arch/AlphaCallingConvention.cs)
- [src/Environments/Windows/Arch/M68kCallingConvention.cs](src/Environments/Windows/Arch/M68kCallingConvention.cs)
- [src/Environments/Windows/Arch/MipsCallingConvention.cs](src/Environments/Windows/Arch/MipsCallingConvention.cs)
- [src/Environments/Windows/Arch/PowerPcCallingConvention.cs](src/Environments/Windows/Arch/PowerPcCallingConvention.cs)
- [src/Installers/NuGetPackage/.gitignore](src/Installers/NuGetPackage/.gitignore)
- [src/Installers/NuGetPackage/NuGetPackage.nuspec](src/Installers/NuGetPackage/NuGetPackage.nuspec)
- [src/Installers/NuGetPackage/NuGetPackage.template](src/Installers/NuGetPackage/NuGetPackage.template)
- [src/Installers/NuGetPackage/README.md](src/Installers/NuGetPackage/README.md)
- [src/Installers/NuGetPackage/WixInstallerProduct.template](src/Installers/NuGetPackage/WixInstallerProduct.template)
- [src/Installers/NuGetPackage/pack_nuget.bat](src/Installers/NuGetPackage/pack_nuget.bat)
- [src/Installers/NuGetPackage/reko-64x64.png](src/Installers/NuGetPackage/reko-64x64.png)
- [src/Installers/NuGetPackage/reko-files.xml](src/Installers/NuGetPackage/reko-files.xml)
- [src/Installers/NuGetPackage/update_packagers.py](src/Installers/NuGetPackage/update_packagers.py)
- [src/Installers/Runtime/Runtime.csproj](src/Installers/Runtime/Runtime.csproj)
- [src/Installers/WixInstaller/Components.wxi.template](src/Installers/WixInstaller/Components.wxi.template)
- [src/Installers/WixInstaller/Product.wxs](src/Installers/WixInstaller/Product.wxs)
- [src/Installers/WixInstaller/Properties.wxi](src/Installers/WixInstaller/Properties.wxi)
- [src/Installers/WixInstaller/WixInstaller.wixproj](src/Installers/WixInstaller/WixInstaller.wixproj)
- [src/Native/ArmNative/ArmArchitecture.cpp](src/Native/ArmNative/ArmArchitecture.cpp)
- [src/Native/ArmNative/ArmNative.cpp](src/Native/ArmNative/ArmNative.cpp)
- [src/Native/ArmNative/CMakeLists.txt](src/Native/ArmNative/CMakeLists.txt)
- [src/Native/CMakeLists.txt](src/Native/CMakeLists.txt)
- [src/Native/NativeProxy.csproj](src/Native/NativeProxy.csproj)
- [src/Native/common/CMakeLists.txt](src/Native/common/CMakeLists.txt)
- [src/Native/common/compat.c](src/Native/common/compat.c)
- [src/Native/common/compat.h](src/Native/common/compat.h)
- [src/Native/config.h.in](src/Native/config.h.in)
- [src/Native/reko.cmake](src/Native/reko.cmake)
- [src/UnitTests/UnitTests.csproj](src/UnitTests/UnitTests.csproj)
- [src/UserInterfaces/WindowsForms/Forms/CommentFormInteractor.cs](src/UserInterfaces/WindowsForms/Forms/CommentFormInteractor.cs)
- [src/UserInterfaces/WindowsForms/Forms/DeclarationFormInteractor.cs](src/UserInterfaces/WindowsForms/Forms/DeclarationFormInteractor.cs)
- [src/UserInterfaces/WindowsForms/WindowsForms.csproj](src/UserInterfaces/WindowsForms/WindowsForms.csproj)
- [src/reko.cmake](src/reko.cmake)
- [src/tests/Typing/ExaUsrGlobals_Structure_SecondField.exp](src/tests/Typing/ExaUsrGlobals_Structure_SecondField.exp)
- [src/tools/makesigs/Properties/AssemblyInfo.cs](src/tools/makesigs/Properties/AssemblyInfo.cs)
- [src/tools/regressionTests/Program.cs](src/tools/regressionTests/Program.cs)
- [src/tools/regressionTests/regressionTests.csproj](src/tools/regressionTests/regressionTests.csproj)
- [src/tools/specGen/Program.cs](src/tools/specGen/Program.cs)
- [src/tools/specGen/ScriptGenerator.cs](src/tools/specGen/ScriptGenerator.cs)
- [src/tools/specGen/WixSpecGen.cs](src/tools/specGen/WixSpecGen.cs)
- [src/tools/xslt/Properties/AssemblyInfo.cs](src/tools/xslt/Properties/AssemblyInfo.cs)
- [subjects/regressionTests.bat](subjects/regressionTests.bat)

</details>



This page documents the Reko decompiler's build system architecture, which combines MSBuild/dotnet CLI with CMake to create a cross-platform build process. The system handles building managed C# code, native code components, packaging, testing, and deployment across Windows, Linux, and macOS platforms.

## Overview

Reko uses a hybrid build approach that leverages both MSBuild and CMake to manage the complexity of cross-platform managed code and high-performance native disassemblers.

### Build Architecture and Tooling

```mermaid
flowchart TB
    subgraph "Build Tools"
        MSBuild["MSBuild/.NET SDK 8.0"]
        CMake["CMake"]
        WiX["WiX Toolset (Windows)"]
        NuGet["NuGet"]
    end
    
    subgraph "Build Targets"
        CSharp["C# Projects (.csproj)"]
        Native["Native Code (C/C++)"]
        Packaging["Packaging (NuGet/MSI)"]
        Testing["Testing (NUnit)"]
    end
    
    MSBuild --> CSharp
    MSBuild --> Packaging
    MSBuild --> Testing
    
    CMake --> Native
    CMake -.-> CSharp
    
    WiX --> Packaging
    NuGet --> Packaging
    
    subgraph "Special Components"
        BuildTargets["BuildTargets.csproj"]
        CommonItems["Common.items"]
        UpdateGitHash["UpdateGitHash.tasks"]
    end
    
    BuildTargets --> MSBuild
    BuildTargets --> CMake
    CommonItems --> MSBuild
    UpdateGitHash --> CSharp
```

Sources: [src/BuildTargets/BuildTargets.csproj:1-104](), [src/Drivers/Common.items:1-14](), [src/CMakeLists.txt:1-19](), [src/Core/Core.csproj:3-4]()

## Core Build Components

### Solution Structure

The Reko solution contains numerous projects organized by function. Managed projects target `net8.0` [src/Core/Core.csproj:11-11](), while specialized Windows drivers target `net8.0-windows` to support Windows Forms [src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj:6-6]().

```mermaid
graph TD
    Solution["Reko-decompiler.sln"]
    
    subgraph "Core Libraries"
        Core["Reko.Core.dll"]
        Decompiler["Reko.Decompiler.dll"]
        Gui["Reko.Gui.dll"]
    end
    
    subgraph "Architectures"
        Arch["Arch/X86, Arch/Arm, Arch/Mips, etc."]
    end
    
    subgraph "Environments"
        Env["Environments/Windows, Environments/SysV, etc."]
    end
    
    subgraph "Drivers (Frontends)"
        WindowsUI["WindowsDecompiler.exe"]
        CmdLine["reko.exe (CLI)"]
        Web["Reko.WebSite.dll"]
    end
    
    subgraph "Native"
        NativeProxy["NativeProxy.csproj"]
        ArmNative["ArmNative C++"]
    end
    
    Solution --> Core
    Solution --> Decompiler
    Solution --> Arch
    Solution --> Env
    Solution --> WindowsUI
    Solution --> CmdLine
    Solution --> Web
    Solution --> NativeProxy
    
    Core --> Decompiler
    Decompiler --> Arch
    Decompiler --> Env
    
    WindowsUI --> Gui
    WindowsUI --> WindowsForms["Reko.UserInterfaces.WindowsForms.dll"]
```

Sources: [src/Core/Core.csproj:8-11](), [src/Decompiler/Decompiler.csproj:9-11](), [src/Drivers/CmdLine/CmdLine.csproj:10-14](), [src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj:10-13](), [src/Drivers/Common.items:20-78]()

### Common Items and Shared Properties

Reko uses shared MSBuild files to maintain consistency across its 100+ projects:
*   **`Common.items`**: Defines the `ProjectReference` list for all architectures (e.g., Alpha, Arm, X86) and environments (e.g., AmigaOS, Msdos, Windows) [src/Drivers/Common.items:20-106]().
*   **`CommonBuildProperties.items`**: Imported by core projects to set global compiler settings [src/Core/Core.csproj:3-3]().
*   **`UpdateGitHash.tasks`**: A custom MSBuild task used by `Reko.Core` to inject the current git commit hash into the assembly metadata via `AssemblyData.Extra.cs` [src/Core/Core.csproj:43-49]().

### Metadata Management

During the build of the `UnitTests` project, a custom target `CopyAllTheFiles` ensures that architecture definitions, decompiler metadata, and external components are copied to the output directory [src/UnitTests/UnitTests.csproj:43-48]().

## BuildTargets Orchestration

The `BuildTargets.csproj` project is the primary entry point for CI/CD and automated workflows. It bypasses MSBuild's limitations regarding generated files and intra-project build orders by providing explicit targets [src/CMakeLists.txt:3-17]().

| Target | Description |
| :--- | :--- |
| `build_solution` | Compiles the managed solution and native components. |
| `run_unit_tests` | Executes NUnit tests using the `Microsoft.NET.Test.Sdk` [src/UnitTests/UnitTests.csproj:30-33](). |
| `run_regressions` | Runs the `regressionTests.exe` tool against the `subjects/` directory. |
| `create_runtime_nupkg` | Packages the decompiler for NuGet consumption. |
| `create_msi_wix` | Generates the Windows Installer using WiX [src/Installers/WixInstaller/WixInstaller.wixproj:1-10](). |
| `create_release` | Bundles the binaries into platform-specific ZIP archives. |

Sources: [.github/workflows/reko.yml:51-70](), [.cirrus.yml:12-20]()

## Native Code and CMake Integration

Reko uses CMake to manage native C++ components, particularly for performance-critical disassembly engines like Capstone integration or custom ARM rewriters.

### MSBuild to CMake Bridge

The `csproj_output_path` function in `src/CMakeLists.txt` is used to synchronize output directories between the .NET `bin/` structure and CMake's build artifacts [src/CMakeLists.txt:56-103]().

```mermaid
flowchart TD
    subgraph "Managed Space"
        NP["NativeProxy.csproj"]
        HdrGen["hdrgen tool"]
    end
    
    subgraph "Native Space (CMake)"
        CM["src/Native/CMakeLists.txt"]
        ArmN["ArmNative/CMakeLists.txt"]
        CommonN["common/CMakeLists.txt"]
    end
    
    NP -- "Executes" --> HdrGen
    HdrGen -- "Produces" --> CHeaders["C++ Interop Headers"]
    
    NP -- "Triggers" --> CM
    CM --> ArmN
    CM --> CommonN
    
    ArmN -- "Compiles" --> ArmDll["ArmNative.dll / .so"]
    CommonN -- "Compiles" --> CommonLib["common.lib"]
```

Sources: [src/Native/NativeProxy.csproj:1-31](), [src/Native/CMakeLists.txt:1-20](), [src/Native/ArmNative/CMakeLists.txt:1-5]()

## CI/CD Pipelines

Reko employs two primary CI providers to ensure cross-platform compatibility:

### GitHub Actions (`reko.yml`)
Targets Windows, Ubuntu, and Intel-based macOS. It executes the full pipeline from `build_solution` to `create_release` [.github/workflows/reko.yml:13-28]().
*   **Windows**: Uses `Release` configuration and builds the `.msi` installer [.github/workflows/reko.yml:28-28]().
*   **Unix**: Uses `UnixRelease` configuration [.github/workflows/reko.yml:21-26]().

### Cirrus CI (`.cirrus.yml`)
Provides coverage for ARM64 architectures:
*   **Linux ARM64**: Uses a custom Dockerfile [.cirrus.yml:9-9]().
*   **macOS ARM64 (Apple Silicon)**: Installs dependencies via Homebrew (capstone, pkg-config, cmake) [.cirrus.yml:54-54]().

Sources: [.github/workflows/reko.yml:1-82](), [.cirrus.yml:1-112]()

## Packaging and Installers

### NuGet Packaging
The system generates a runtime NuGet package based on `NuGetPackage.nuspec` and a file mapping defined in `reko-files.xml` [src/Installers/NuGetPackage/reko-files.xml:2-16](). This mapping translates MSBuild variables like `$SolutionDir$` and `$TargetDir$` into the final package structure.

### Windows Installer (WiX)
The `WixInstaller.wixproj` uses the WiX Toolset to create a Windows MSI. It consumes components defined in `Product.wxs` and `Components.wxi.template`.
*   **Platform Support**: Built for x86, x64, and ARM64 platforms [src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj:15-15]().
*   **Dependencies**: Bundles architecture-specific design-time assemblies like `Reko.Arch.X86.Design.dll` [src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj:32-32]().

Sources: [src/Installers/NuGetPackage/reko-files.xml:1-20](), [src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj:29-35](), [.github/workflows/reko.yml:63-65]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/linux/Dockerfile](.ci/linux/Dockerfile)
- [.ci/linux_arm64/Dockerfile](.ci/linux_arm64/Dockerfile)
- [.ci/windows/Dockerfile](.ci/windows/Dockerfile)
- [.cirrus.yml](.cirrus.yml)
- [.github/workflows/reko.yml](.github/workflows/reko.yml)
- [cmake/FindSevenZip.cmake](cmake/FindSevenZip.cmake)
- [src/Core/Core.csproj](src/Core/Core.csproj)
- [src/Decompiler/Decompiler.csproj](src/Decompiler/Decompiler.csproj)
- [src/Decompiler/Scanning/Trie.cs](src/Decompiler/Scanning/Trie.cs)
- [src/Drivers/CmdLine/App.config](src/Drivers/CmdLine/App.config)
- [src/Drivers/CmdLine/CmdLine.csproj](src/Drivers/CmdLine/CmdLine.csproj)
- [src/Drivers/Common.items](src/Drivers/Common.items)
- [src/Drivers/CommonBuildProperties.items](src/Drivers/CommonBuildProperties.items)
- [src/Drivers/WebSite/website.csproj](src/Drivers/WebSite/website.csproj)
- [src/Drivers/WindowsDecompiler/App.config](src/Drivers/WindowsDecompiler/App.config)
- [src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj](src/Drivers/WindowsDecompiler/WindowsDecompiler.csproj)
- [src/Drivers/reko.config](src/Drivers/reko.config)
- [src/Environments/Windows/Arch/AlphaCallingConvention.cs](src/Environments/Windows/Arch/AlphaCallingConvention.cs)
- [src/Environments/Windows/Arch/M68kCallingConvention.cs](src/Environments/Windows/Arch/M68kCallingConvention.cs)
- [src/Environments/Windows/Arch/MipsCallingConvention.cs](src/Environments/Windows/Arch/MipsCallingConvention.cs)
- [src/Environments/Windows/Arch/PowerPcCallingConvention.cs](src/Environments/Windows/Arch/PowerPcCallingConvention.cs)
- [src/Gui/Forms/SymbolSourceInteractor.cs](src/Gui/Forms/SymbolSourceInteractor.cs)
- [src/ImageLoaders/OdbgScript/OdbgScript.csproj](src/ImageLoaders/OdbgScript/OdbgScript.csproj)
- [src/Installers/NuGetPackage/NuGetPackage.nuspec](src/Installers/NuGetPackage/NuGetPackage.nuspec)
- [src/Installers/NuGetPackage/reko-files.xml](src/Installers/NuGetPackage/reko-files.xml)
- [src/Installers/Runtime/Runtime.csproj](src/Installers/Runtime/Runtime.csproj)
- [src/UnitTests/Arch/ArchTestBase.cs](src/UnitTests/Arch/ArchTestBase.cs)
- [src/UnitTests/Decompiler/Scanning/BlockWorkitem.X86Tests.cs](src/UnitTests/Decompiler/Scanning/BlockWorkitem.X86Tests.cs)
- [src/UnitTests/UnitTests.csproj](src/UnitTests/UnitTests.csproj)
- [src/UserInterfaces/WindowsForms/Forms/CommentFormInteractor.cs](src/UserInterfaces/WindowsForms/Forms/CommentFormInteractor.cs)
- [src/UserInterfaces/WindowsForms/Forms/DeclarationFormInteractor.cs](src/UserInterfaces/WindowsForms/Forms/DeclarationFormInteractor.cs)
- [src/UserInterfaces/WindowsForms/Forms/SymbolSourceDialog.Designer.cs](src/UserInterfaces/WindowsForms/Forms/SymbolSourceDialog.Designer.cs)
- [src/UserInterfaces/WindowsForms/Forms/SymbolSourceDialog.cs](src/UserInterfaces/WindowsForms/Forms/SymbolSourceDialog.cs)
- [src/UserInterfaces/WindowsForms/Forms/SymbolSourceDialog.resx](src/UserInterfaces/WindowsForms/Forms/SymbolSourceDialog.resx)
- [src/UserInterfaces/WindowsForms/LabelWrapper.cs](src/UserInterfaces/WindowsForms/LabelWrapper.cs)
- [src/UserInterfaces/WindowsForms/ListViewWrapper.cs](src/UserInterfaces/WindowsForms/ListViewWrapper.cs)
- [src/UserInterfaces/WindowsForms/ListboxWrapper.cs](src/UserInterfaces/WindowsForms/ListboxWrapper.cs)
- [src/WindowsItp/ItpForm.Designer.cs](src/WindowsItp/ItpForm.Designer.cs)
- [src/WindowsItp/ItpForm.cs](src/WindowsItp/ItpForm.cs)
- [src/WindowsItp/RewriterPerformanceDialog.Designer.cs](src/WindowsItp/RewriterPerformanceDialog.Designer.cs)
- [src/WindowsItp/RewriterPerformanceDialog.cs](src/WindowsItp/RewriterPerformanceDialog.cs)
- [src/WindowsItp/RewriterPerformanceDialog.resx](src/WindowsItp/RewriterPerformanceDialog.resx)
- [src/WindowsItp/WindowsItp.csproj](src/WindowsItp/WindowsItp.csproj)
- [src/tests/Analysis/CceAsciiHex.exp](src/tests/Analysis/CceAsciiHex.exp)
- [src/tests/Analysis/CceCmpMock.exp](src/tests/Analysis/CceCmpMock.exp)
- [src/tests/Analysis/CceFrame32.exp](src/tests/Analysis/CceFrame32.exp)
- [src/tests/Analysis/CceWhileLoop.exp](src/tests/Analysis/CceWhileLoop.exp)
- [src/tests/Analysis/Coa3Converge.exp](src/tests/Analysis/Coa3Converge.exp)
- [src/tests/Analysis/CoaAsciiHex.exp](src/tests/Analysis/CoaAsciiHex.exp)
- [src/tests/Analysis/CoaConditionals.exp](src/tests/Analysis/CoaConditionals.exp)
- [src/tests/Analysis/CoaDataConstraint.exp](src/tests/Analysis/CoaDataConstraint.exp)
- [src/tests/Analysis/CoaMemoryTest.exp](src/tests/Analysis/CoaMemoryTest.exp)
- [src/tests/Analysis/CoaReg00002.exp](src/tests/Analysis/CoaReg00002.exp)
- [src/tests/Analysis/CoaSideEffectCalls.exp](src/tests/Analysis/CoaSideEffectCalls.exp)
- [src/tests/Analysis/CoaSmallLoop.exp](src/tests/Analysis/CoaSmallLoop.exp)
- [src/tests/Analysis/CoaWhileGoto.exp](src/tests/Analysis/CoaWhileGoto.exp)
- [src/tests/Analysis/CrwAsciiHex.exp](src/tests/Analysis/CrwAsciiHex.exp)
- [src/tests/Analysis/CrwLeakyLiveness.exp](src/tests/Analysis/CrwLeakyLiveness.exp)
- [src/tests/Analysis/CrwMutual.exp](src/tests/Analysis/CrwMutual.exp)
- [src/tests/Analysis/CrwParameters.exp](src/tests/Analysis/CrwParameters.exp)
- [src/tests/Analysis/Dead3Converge.exp](src/tests/Analysis/Dead3Converge.exp)
- [src/tests/Analysis/DeadCmpMock.exp](src/tests/Analysis/DeadCmpMock.exp)
- [src/tests/Analysis/DeadPushPop.exp](src/tests/Analysis/DeadPushPop.exp)
- [src/tests/Analysis/DfaAsciiHex.exp](src/tests/Analysis/DfaAsciiHex.exp)
- [src/tests/Analysis/DfaMutualTest.exp](src/tests/Analysis/DfaMutualTest.exp)
- [src/tests/Analysis/DfaReg00001.exp](src/tests/Analysis/DfaReg00001.exp)
- [src/tests/Analysis/DfaReg00009.exp](src/tests/Analysis/DfaReg00009.exp)
- [src/tests/Analysis/DfaReg00282.exp](src/tests/Analysis/DfaReg00282.exp)
- [src/tests/Analysis/SltManyIncrements.exp](src/tests/Analysis/SltManyIncrements.exp)
- [src/tests/Analysis/SltWhileGoto.exp](src/tests/Analysis/SltWhileGoto.exp)
- [src/tests/Fragments/regressions/r00013.asm](src/tests/Fragments/regressions/r00013.asm)
- [src/tests/Fragments/regressions/r00282.asm](src/tests/Fragments/regressions/r00282.asm)
- [src/tests/Structure/CccAsciiHex.exp](src/tests/Structure/CccAsciiHex.exp)
- [src/tests/Structure/CccComplexText.exp](src/tests/Structure/CccComplexText.exp)
- [src/tests/Structure/CccTest1.exp](src/tests/Structure/CccTest1.exp)
- [src/tests/Structure/CccTest2.exp](src/tests/Structure/CccTest2.exp)
- [src/tests/Structure/CfgcForkedLoop.exp](src/tests/Structure/CfgcForkedLoop.exp)
- [src/tests/Structure/CfgcIf.exp](src/tests/Structure/CfgcIf.exp)
- [src/tests/Structure/CfgcNestedIf.exp](src/tests/Structure/CfgcNestedIf.exp)
- [src/tests/Structure/StrFactorial.exp](src/tests/Structure/StrFactorial.exp)
- [src/tests/Structure/StrFactorialReg.exp](src/tests/Structure/StrFactorialReg.exp)
- [src/tests/Structure/StrForkInLoop.exp](src/tests/Structure/StrForkInLoop.exp)
- [src/tests/Structure/StrIf.exp](src/tests/Structure/StrIf.exp)
- [src/tests/Structure/StrManyIncrements.exp](src/tests/Structure/StrManyIncrements.exp)
- [src/tests/Structure/StrNestedIf.exp](src/tests/Structure/StrNestedIf.exp)
- [src/tests/Structure/StrNestedLoop.exp](src/tests/Structure/StrNestedLoop.exp)
- [src/tests/Structure/StrReg00006.exp](src/tests/Structure/StrReg00006.exp)
- [src/tests/Structure/StrReg00013.exp](src/tests/Structure/StrReg00013.exp)
- [src/tests/Structure/StrWhileBreak.exp](src/tests/Structure/StrWhileBreak.exp)
- [src/tests/Structure/StrWhileGoto.exp](src/tests/Structure/StrWhileGoto.exp)
- [src/tests/Structure/StrWhileRepeat.exp](src/tests/Structure/StrWhileRepeat.exp)
- [src/tools/regressionTests/Program.cs](src/tools/regressionTests/Program.cs)
- [src/tools/regressionTests/regressionTests.csproj](src/tools/regressionTests/regressionTests.csproj)
- [subjects/Elf/AVR32/ls.reko/ls.h](subjects/Elf/AVR32/ls.reko/ls.h)
- [subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.c](subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.c)
- [subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.dis](subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.dis)
- [subjects/Elf/x86-64/ls/ls.reko/ls.h](subjects/Elf/x86-64/ls/ls.reko/ls.h)
- [subjects/Elf/x86-64/ls/ls.reko/ls_text.c](subjects/Elf/x86-64/ls/ls.reko/ls_text.c)
- [subjects/Elf/x86-64/ls/ls.reko/ls_text.dis](subjects/Elf/x86-64/ls/ls.reko/ls_text.dis)
- [subjects/MZ-x86/BENCHFN.h](subjects/MZ-x86/BENCHFN.h)
- [subjects/MZ-x86/BENCHFN_0800.c](subjects/MZ-x86/BENCHFN_0800.c)
- [subjects/MZ-x86/BENCHFN_0800.dis](subjects/MZ-x86/BENCHFN_0800.dis)
- [subjects/regression.log](subjects/regression.log)
- [subjects/regressionTests.bat](subjects/regressionTests.bat)
- [subjects/regressions/reko-90/PP.reko/PP.h](subjects/regressions/reko-90/PP.reko/PP.h)
- [subjects/regressions/reko-90/PP.reko/PP_0800.c](subjects/regressions/reko-90/PP.reko/PP_0800.c)
- [subjects/regressions/reko-90/PP.reko/PP_0800.dis](subjects/regressions/reko-90/PP.reko/PP_0800.dis)
- [subjects/regressions/reko-90/PP.reko/PP_1483.c](subjects/regressions/reko-90/PP.reko/PP_1483.c)
- [subjects/regressions/reko-90/PP.reko/PP_1483.dis](subjects/regressions/reko-90/PP.reko/PP_1483.dis)

</details>



The Reko testing framework provides a multi-layered infrastructure to ensure the correctness of decompilation logic, architecture implementations, and binary loading. It combines standard unit testing with a comprehensive regression suite that validates end-to-end decompilation against "golden" reference files.

## Overview

Reko's testing strategy is divided into isolated unit tests for internal components and integration-level regression tests that process real-world binaries.

### Testing Architecture

The following diagram maps the testing infrastructure to the codebase entities.

**Testing System to Code Entity Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UT["Unit Tests"]
        RT["Regression Tests"]
        CI["CI Pipeline"]
    end
    
    subgraph "Code Entity Space"
        subgraph "src/UnitTests"
            NUnit["NUnit 3.13.3"]
            Moq["Moq 4.18.4"]
            ArchBase["ArchTestBase.cs"]
            ScannerTests["BlockWorkitem.X86Tests.cs"]
        end
        
        subgraph "src/tools/regressionTests"
            RegRunner["Program.cs (Regression Runner)"]
            RegProj["regressionTests.csproj"]
        end
        
        subgraph "subjects/"
            Binaries["Binary Samples"]
            ExpFiles[".exp Golden Files"]
            Log["regression.log"]
        end

        subgraph ".github/workflows"
            Workflow["reko.yml"]
        end
    end
    
    UT -.-> NUnit
    UT -.-> ArchBase
    RT -.-> RegRunner
    RT -.-> ExpFiles
    CI -.-> Workflow
    Workflow -- "run_unit_tests" --> NUnit
    Workflow -- "run_regressions" --> RegRunner
```
Sources: [src/UnitTests/UnitTests.csproj:30-33](), [src/tools/regressionTests/Program.cs:1-10](), [.github/workflows/reko.yml:52-57](), [src/UnitTests/Arch/ArchTestBase.cs:1-10]()

## Unit Testing Infrastructure

The unit testing project `Reko.UnitTests` targets `.NET 8.0` and serves as the primary validation for individual class behaviors.

### Key Frameworks and Dependencies
*   **NUnit**: The primary test runner and assertion framework [src/UnitTests/UnitTests.csproj:32]().
*   **Moq**: Used for mocking interfaces like `IProcessorArchitecture` or `IImageReader` to isolate components during testing [src/UnitTests/UnitTests.csproj:31]().
*   **Coverlet**: Integrated for code coverage metrics [src/UnitTests/UnitTests.csproj:34]().

### Specialized Test Bases
Reko uses base classes to simplify testing complex components:
*   **ArchTestBase**: Provides a foundation for testing architecture-specific rewriters and disassemblers [src/UnitTests/Arch/ArchTestBase.cs:1-10]().
*   **Architecture Metadata**: The `CopyAllTheFiles` MSBuild target ensures that `.reko` metadata and architecture plugins are available in the test execution directory [src/UnitTests/UnitTests.csproj:43-48]().

Sources: [src/UnitTests/UnitTests.csproj:1-49](), [src/UnitTests/Arch/ArchTestBase.cs]()

## Regression Testing System

The regression system validates the entire decompilation pipeline by comparing current output against known good "golden" files.

### Data Flow and Validation
The regression runner (located in `src/tools/regressionTests`) iterates through the `subjects/` directory, which contains binaries for every supported architecture and format.

**Regression Execution Flow**
```mermaid
flowchart LR
    Binary["subjects/Elf/x86-64/ls"] --> Decompiler["Reko.Decompiler"]
    Decompiler --> ActualOutput["Actual: ls_text.c / ls.h"]
    GoldenFiles["subjects/.../ls.reko/*.exp"] --> Comparator["Regression Runner"]
    ActualOutput --> Comparator
    Comparator --> Result{"Match?"}
    Result -- No --> Fail["Update regression.log"]
    Result -- Yes --> Pass["Success"]
```
Sources: [src/tools/regressionTests/Program.cs:1-10](), [subjects/regression.log:1-21](), [subjects/Elf/x86-64/ls/ls.reko/ls.h:1-10]()

### Golden File (.exp) Tests
Reko uses `.exp` files to store expected output for specific analysis phases. These are often found in `src/tests/` for specific subsystems:
*   **Structure Analysis**: Validates loop and conditional reconstruction (e.g., `StrNestedLoop.exp`) [src/tests/Structure/StrNestedLoop.exp:1-5]().
*   **Condition Code Elimination (CCE)**: Validates that architecture-specific flags are correctly optimized away (e.g., `CceFrame32.exp`) [src/tests/Analysis/CceFrame32.exp:1-5]().

### Regression Log Analysis
The `regression.log` file tracks the status of the entire suite. It captures warnings that don't necessarily fail the test but indicate degradation in analysis quality, such as:
*   **Array Sizing**: `warning: Expected sizes of arrays to have been determined by now` [subjects/regression.log:8-13]().
*   **Structure Progress**: `warning: Structure analysis stopped making progress` [subjects/regression.log:87-88]().
*   **Invalid Targets**: `warning: Call target address XXXX is invalid` [subjects/regression.log:79-81]().

Sources: [subjects/regression.log:1-151](), [src/tests/Analysis/CceFrame32.exp](), [src/tests/Structure/StrNestedLoop.exp]()

## Continuous Integration (CI)

Reko utilizes GitHub Actions to automate the testing process across Windows, Linux, and macOS.

### Workflow Configuration (`reko.yml`)
The CI pipeline executes the following sequence:
1.  **Build**: Compiles the solution using `BuildTargets.csproj` [ .github/workflows/reko.yml:51]().
2.  **Unit Tests**: Runs `dotnet msbuild -t:run_unit_tests` [ .github/workflows/reko.yml:54]().
3.  **Regression Tests**: Runs `dotnet msbuild -t:run_regressions` [ .github/workflows/reko.yml:57]().
4.  **Artifact Upload**: Uploads the `regression.log` for debugging failures [ .github/workflows/reko.yml:81]().

### Build Matrices
The framework is tested against multiple platforms:
| OS | Build Configuration |
| :--- | :--- |
| `ubuntu-latest` | `UnixRelease` |
| `windows-latest` | `Release` |
| `macos-15-intel` | `UnixRelease` |

Sources: [.github/workflows/reko.yml:12-28](), [.github/workflows/reko.yml:51-82]()

## Mocking and MockGenerator

To handle the high complexity of the `IProcessorArchitecture` and `IProgram` interfaces, Reko uses `Moq` extensively.

*   **MockGenerator**: While not explicitly a standalone tool in the provided snippets, the `UnitTests.csproj` includes references to `Moq` to dynamically generate implementations of internal interfaces [src/UnitTests/UnitTests.csproj:31]().
*   **Subject-Based Testing**: The decompiler's scanner is tested by providing mock memory streams and verifying the resulting `BlockWorkitem` instances in architecture-specific tests like `BlockWorkitem.X86Tests.cs` [src/UnitTests/Decompiler/Scanning/BlockWorkitem.X86Tests.cs:1-10]().

Sources: [src/UnitTests/UnitTests.csproj:31](), [src/UnitTests/Decompiler/Scanning/BlockWorkitem.X86Tests.cs]()

---

# Page: Environments and Platforms

# Environments and Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Arch/PowerPC/PowerPcCallingConvention.cs](src/Arch/PowerPC/PowerPcCallingConvention.cs)
- [src/Arch/RiscV/RiscVCallingConvention.cs](src/Arch/RiscV/RiscVCallingConvention.cs)
- [src/Arch/X86/ThisCallConvention.cs](src/Arch/X86/ThisCallConvention.cs)
- [src/Arch/X86/X86CallingConvention.cs](src/Arch/X86/X86CallingConvention.cs)
- [src/Core/Output/BlockDecorator.cs](src/Core/Output/BlockDecorator.cs)
- [src/Core/Output/GlobalDataWriter.cs](src/Core/Output/GlobalDataWriter.cs)
- [src/Core/Platform.cs](src/Core/Platform.cs)
- [src/Core/Serialization/ArgumentDeserializer.cs](src/Core/Serialization/ArgumentDeserializer.cs)
- [src/Core/Serialization/ArgumentSerializer.cs](src/Core/Serialization/ArgumentSerializer.cs)
- [src/Core/Serialization/ISerializedTypeVisitor.cs](src/Core/Serialization/ISerializedTypeVisitor.cs)
- [src/Core/Serialization/ProcedureSerializer.cs](src/Core/Serialization/ProcedureSerializer.cs)
- [src/Core/Serialization/ProjectPersister.cs](src/Core/Serialization/ProjectPersister.cs)
- [src/Core/Serialization/SerializedEnumType.cs](src/Core/Serialization/SerializedEnumType.cs)
- [src/Core/Serialization/SerializedSignature.cs](src/Core/Serialization/SerializedSignature.cs)
- [src/Core/Serialization/SerializedType.cs](src/Core/Serialization/SerializedType.cs)
- [src/Core/Serialization/SerializedTypedef.cs](src/Core/Serialization/SerializedTypedef.cs)
- [src/Core/Services/IFileSystemService.cs](src/Core/Services/IFileSystemService.cs)
- [src/Decompiler/Analysis/ConstDivisionImplementedByMultiplication.cs](src/Decompiler/Analysis/ConstDivisionImplementedByMultiplication.cs)
- [src/Environments/AmigaOS/AmigaOSPlatform.cs](src/Environments/AmigaOS/AmigaOSPlatform.cs)
- [src/Environments/AtariTOS/TOSCallingConvention.cs](src/Environments/AtariTOS/TOSCallingConvention.cs)
- [src/Environments/C64/C64Platform.cs](src/Environments/C64/C64Platform.cs)
- [src/Environments/Cpm/CpmPlatform.cs](src/Environments/Cpm/CpmPlatform.cs)
- [src/Environments/Msdos/MsdosPlatform.cs](src/Environments/Msdos/MsdosPlatform.cs)
- [src/Environments/NeoGeo/PocketRomLoader.cs](src/Environments/NeoGeo/PocketRomLoader.cs)
- [src/Environments/Ps3/Ps3Platform.cs](src/Environments/Ps3/Ps3Platform.cs)
- [src/Environments/RT11/LdaFileLoader.cs](src/Environments/RT11/LdaFileLoader.cs)
- [src/Environments/RT11/Rt11CallingConvention.cs](src/Environments/RT11/Rt11CallingConvention.cs)
- [src/Environments/RT11/SavFileLoader.cs](src/Environments/RT11/SavFileLoader.cs)
- [src/Environments/RiscOS/RiscOSPlatform.cs](src/Environments/RiscOS/RiscOSPlatform.cs)
- [src/Environments/SegaGenesis/RomLoader.cs](src/Environments/SegaGenesis/RomLoader.cs)
- [src/Environments/Snes/SnesParser.cs](src/Environments/Snes/SnesParser.cs)
- [src/Environments/SysV/ArchSpecific/ArchSpecificFactory.cs](src/Environments/SysV/ArchSpecific/ArchSpecificFactory.cs)
- [src/Environments/SysV/ArchSpecific/ArmCallingConvention.cs](src/Environments/SysV/ArchSpecific/ArmCallingConvention.cs)
- [src/Environments/SysV/ArchSpecific/M68kCallingConvention.cs](src/Environments/SysV/ArchSpecific/M68kCallingConvention.cs)
- [src/Environments/SysV/ArchSpecific/PowerPcCallingConvention.cs](src/Environments/SysV/ArchSpecific/PowerPcCallingConvention.cs)
- [src/Environments/SysV/ArchSpecific/SparcCallingConvention.cs](src/Environments/SysV/ArchSpecific/SparcCallingConvention.cs)
- [src/Environments/SysV/ArchSpecific/TrampolineFinder.cs](src/Environments/SysV/ArchSpecific/TrampolineFinder.cs)
- [src/Environments/SysV/ArchSpecific/X86_64CallingConvention.cs](src/Environments/SysV/ArchSpecific/X86_64CallingConvention.cs)
- [src/Environments/SysV/GccMangledNameParser.cs](src/Environments/SysV/GccMangledNameParser.cs)
- [src/Environments/SysV/SysVPlatform.cs](src/Environments/SysV/SysVPlatform.cs)
- [src/Environments/SysV/libc.so.inc](src/Environments/SysV/libc.so.inc)
- [src/Environments/SysV/sysvcharacteristics.xml](src/Environments/SysV/sysvcharacteristics.xml)
- [src/Environments/Trs80/Dmk/Sector.cs](src/Environments/Trs80/Dmk/Sector.cs)
- [src/Environments/Trs80/Dmk/Track.cs](src/Environments/Trs80/Dmk/Track.cs)
- [src/Environments/Trs80/DmkLoader.cs](src/Environments/Trs80/DmkLoader.cs)
- [src/Environments/Trs80/Trs80.csproj](src/Environments/Trs80/Trs80.csproj)
- [src/Environments/Windows/BorlandMangledNamedParser.cs](src/Environments/Windows/BorlandMangledNamedParser.cs)
- [src/Environments/Windows/ModuleDefinitionLoader.cs](src/Environments/Windows/ModuleDefinitionLoader.cs)
- [src/Environments/Windows/MsMangledNameParser.cs](src/Environments/Windows/MsMangledNameParser.cs)
- [src/Environments/Windows/SignatureGuesser.cs](src/Environments/Windows/SignatureGuesser.cs)
- [src/Environments/Windows/Win16Platform.cs](src/Environments/Windows/Win16Platform.cs)
- [src/Environments/Windows/Win32MipsPlatform.cs](src/Environments/Windows/Win32MipsPlatform.cs)
- [src/Environments/Windows/Win32Platform.cs](src/Environments/Windows/Win32Platform.cs)
- [src/Environments/Windows/Win32ThumbPlatform.cs](src/Environments/Windows/Win32ThumbPlatform.cs)
- [src/Environments/Windows/Win_x86_64_Platform.cs](src/Environments/Windows/Win_x86_64_Platform.cs)
- [src/Environments/Windows/WineSpecFileLoader.cs](src/Environments/Windows/WineSpecFileLoader.cs)
- [src/Environments/Windows/msvcrt.inc](src/Environments/Windows/msvcrt.inc)
- [src/Environments/Xbox/Xbox/xboxkernel.def](src/Environments/Xbox/Xbox/xboxkernel.def)
- [src/Environments/Xbox/Xbox360/xbox360krnl.def](src/Environments/Xbox/Xbox360/xbox360krnl.def)
- [src/Environments/ZX81/ZX81Environment.cs](src/Environments/ZX81/ZX81Environment.cs)
- [src/Gui/MruList.cs](src/Gui/MruList.cs)
- [src/ImageLoaders/IntelHex/IntelHexLoader.cs](src/ImageLoaders/IntelHex/IntelHexLoader.cs)
- [src/ImageLoaders/IntelHex/IntelHexReader.cs](src/ImageLoaders/IntelHex/IntelHexReader.cs)
- [src/ImageLoaders/Llvm/LLVMPlatform.cs](src/ImageLoaders/Llvm/LLVMPlatform.cs)
- [src/ImageLoaders/TekHex/TekHexLoader.cs](src/ImageLoaders/TekHex/TekHexLoader.cs)
- [src/ImageLoaders/VmsExe/VmsExe.csproj](src/ImageLoaders/VmsExe/VmsExe.csproj)
- [src/UnitTests/Arch/PowerPC/PowerPcCallingConventionTests.cs](src/UnitTests/Arch/PowerPC/PowerPcCallingConventionTests.cs)
- [src/UnitTests/Core/Output/GlobalDataWriterTests.cs](src/UnitTests/Core/Output/GlobalDataWriterTests.cs)
- [src/UnitTests/Core/Serialization/ArgumentSerializerTests.cs](src/UnitTests/Core/Serialization/ArgumentSerializerTests.cs)
- [src/UnitTests/Core/Serialization/ProcedureSerializerTests.cs](src/UnitTests/Core/Serialization/ProcedureSerializerTests.cs)
- [src/UnitTests/Core/Serialization/ProjectPersisterTests.cs](src/UnitTests/Core/Serialization/ProjectPersisterTests.cs)
- [src/UnitTests/Core/Serialization/SerializedLibraryTests.cs](src/UnitTests/Core/Serialization/SerializedLibraryTests.cs)
- [src/UnitTests/Core/Serialization/SerializedSequenceTests.cs](src/UnitTests/Core/Serialization/SerializedSequenceTests.cs)
- [src/UnitTests/Core/Serialization/SerializedSignatureTests.cs](src/UnitTests/Core/Serialization/SerializedSignatureTests.cs)
- [src/UnitTests/Environments/RT11/LdaFileLoaderTests.cs](src/UnitTests/Environments/RT11/LdaFileLoaderTests.cs)
- [src/UnitTests/Environments/SysV/GccMangledNameParserTests.cs](src/UnitTests/Environments/SysV/GccMangledNameParserTests.cs)
- [src/UnitTests/Environments/Windows/BorlandMangledNameParserTests.cs](src/UnitTests/Environments/Windows/BorlandMangledNameParserTests.cs)
- [src/UnitTests/Environments/Windows/MipsCallingConventionTests.cs](src/UnitTests/Environments/Windows/MipsCallingConventionTests.cs)
- [src/UnitTests/Environments/Windows/ModuleDefinitionLoaderTests.cs](src/UnitTests/Environments/Windows/ModuleDefinitionLoaderTests.cs)
- [src/UnitTests/Environments/Windows/MsMangledNameParserTests.cs](src/UnitTests/Environments/Windows/MsMangledNameParserTests.cs)
- [src/UnitTests/Environments/Windows/Win32PlatformTests.cs](src/UnitTests/Environments/Windows/Win32PlatformTests.cs)
- [src/UnitTests/Environments/Windows/WineSpecFileLoaderTests.cs](src/UnitTests/Environments/Windows/WineSpecFileLoaderTests.cs)
- [src/UnitTests/Environments/Windows/X86_64CallingConventionTests.cs](src/UnitTests/Environments/Windows/X86_64CallingConventionTests.cs)
- [src/UnitTests/Gui/Design/ImageMapSegmentDesignerTests.cs](src/UnitTests/Gui/Design/ImageMapSegmentDesignerTests.cs)
- [src/UnitTests/Mocks/FakePlatform.cs](src/UnitTests/Mocks/FakePlatform.cs)
- [src/UnitTests/TestSerializedTypeRenderer.cs](src/UnitTests/TestSerializedTypeRenderer.cs)
- [subjects/Elf/MIPS/redir/redir.reko/redir_data.c](subjects/Elf/MIPS/redir/redir.reko/redir_data.c)
- [subjects/Elf/MIPS/redir/redir.reko/redir_got.c](subjects/Elf/MIPS/redir/redir.reko/redir_got.c)
- [subjects/Elf/MIPS/redir/redir.reko/redir_rodata.c](subjects/Elf/MIPS/redir/redir.reko/redir_rodata.c)
- [subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls.globals.c](subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls.globals.c)
- [subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls.h](subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls.h)
- [subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_stubs.c](subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_stubs.c)
- [subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_stubs.dis](subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_stubs.dis)
- [subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_text.c](subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_text.c)
- [subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_text.dis](subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_text.dis)

</details>



A **Platform** in Reko is an abstraction of the operating environment in which a binary program executes. While the `IProcessorArchitecture` defines the instruction set and registers, the `IPlatform` defines how that architecture is utilized by an operating system, including application binary interfaces (ABIs), system call mechanisms, and external library metadata [src/Core/Platform.cs:45-50]().

## The Platform Abstraction

The `Platform` base class provides a unified interface for Reko's analysis engines to query environment-specific details. Key responsibilities include:

*   **Calling Conventions**: Defining how parameters are passed (stack vs. registers) and how the stack is cleaned up [src/Core/Platform.cs:62-69]().
*   **Memory Layout**: Mapping well-known absolute addresses, such as interrupt vectors or BIOS data areas [src/Core/Platform.cs:93-97]().
*   **Register Usage**: Identifying which registers are "trashed" (volatile) or "preserved" (non-volatile) across function calls according to the platform's ABI [src/Core/Platform.cs:116-138]().
*   **System Services**: Resolving system calls (e.g., `int 21h` on MS-DOS or `syscall` on Linux) to named procedures [src/Core/Platform.cs:175-180]().
*   **Name Mangling**: Providing parsers to decode symbol names produced by specific compilers (e.g., MSVC or GCC) [src/Environments/Windows/MsMangledNameParser.cs:1-20]().

### Platform to Code Entity Mapping

The following diagram shows how high-level platform concepts map to specific classes within the Reko codebase.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        OS["Operating System Environment"]
        ABI["Calling Convention / ABI"]
        SysCall["System Services / Syscalls"]
        Metadata["Type Libraries / Headers"]
    end

    subgraph "Code Entity Space"
        IPlatform["IPlatform Interface"]
        BasePlatform["Platform (Base Class)"]
        CC["ICallingConvention"]
        Svc["SystemService"]
        TLib["TypeLibrary"]
    end

    OS --> IPlatform
    IPlatform --> BasePlatform
    ABI --> CC
    SysCall --> Svc
    Metadata --> TLib

    BasePlatform -.->|defines| CC
    BasePlatform -.->|manages| TLib
    TLib -.->|contains| Svc
```
**Sources:** [src/Core/Platform.cs:49-180](), [src/Core/Types/TypeLibrary.cs:1-50](), [src/Environments/SysV/SysVPlatform.cs:40-45]()

---

## Supported Environments

Reko implements several concrete platforms, each tailoring the analysis to a specific OS:

| Platform | Class | Key Characteristics |
| :--- | :--- | :--- |
| **Windows (32-bit)** | `Win32Platform` | Supports `stdcall`, `cdecl`, `fastcall`, and `thiscall`. Uses MSVC keywords [src/Environments/Windows/Win32Platform.cs:40-114](). |
| **Windows (16-bit)** | `Win16Platform` | 16-bit segmented architecture, defaults to `pascal` calling convention [src/Environments/Windows/Win16Platform.cs:38-52](). |
| **System V (ELF)** | `SysVPlatform` | Generic platform for Linux/Unix-like systems. Uses `ArchSpecificFactory` to handle variations across CPU types [src/Environments/SysV/SysVPlatform.cs:40-54](). |
| **MS-DOS** | `MsdosPlatform` | Real-mode environment with heavy reliance on interrupt-based services (e.g., `int 21h`) [src/Environments/Msdos/MsdosPlatform.cs:46-65](). |
| **AmigaOS** | `AmigaOSPlatform` | M68k-based environment using `a6` register as a library base pointer for service calls [src/Environments/AmigaOS/AmigaOSPlatform.cs:48-73](). |

### Environment Implementation Relationships

This diagram illustrates how specific platforms inherit from the base `Platform` class and interact with architecture-specific factories.

```mermaid
graph BT
    subgraph "Platform Implementations"
        Win32["Win32Platform"]
        Win16["Win16Platform"]
        MSDOS["MsdosPlatform"]
        SysV["SysVPlatform"]
        Amiga["AmigaOSPlatform"]
    end

    Win32 --> Platform
    Win16 --> Platform
    MSDOS --> Platform
    SysV --> Platform
    Amiga --> Platform

    subgraph "Factories and Helpers"
        ArchFact["ArchSpecificFactory"]
        CC_X86["X86CallingConvention"]
    end

    SysV -.-> ArchFact
    Win32 -.-> CC_X86
    ArchFact -.-> CC_X86
```
**Sources:** [src/Environments/Windows/Win32Platform.cs:40-41](), [src/Environments/SysV/SysVPlatform.cs:40-41](), [src/Environments/SysV/ArchSpecific/ArchSpecificFactory.cs:32-47]()

---

## Calling Conventions
Calling conventions define how data is passed between procedures. Reko uses the `ICallingConvention` interface to model stack cleanup (caller vs. callee), register allocation, and parameter ordering. For details, see [Calling Conventions](#8.1).

**Sources:** [src/Core/Platform.cs:62-69](), [src/Environments/Windows/Win32Platform.cs:152-194]()

---

## Type Libraries and Metadata
To identify external functions (like `printf` or `WinMain`), Reko uses type libraries stored in `.xml` or `.inc` files. These libraries contain signatures and system call metadata that the `Platform` loads during analysis. For details, see [Type Libraries and Metadata](#8.2).

**Sources:** [src/Core/Platform.cs:167-171](), [src/Environments/SysV/libc.so.inc:1-100](), [src/UnitTests/Core/Serialization/SerializedLibraryTests.cs:71-93]()

---

## Name Mangling
Compilers often encode type information into symbol names (e.g., `?foo@@YAHH@Z`). Reko includes specific parsers to decode these strings:
*   **Microsoft Mangling**: Handled by `MsMangledNameParser` for MSVC binaries [src/Environments/Windows/MsMangledNameParser.cs:1-20]().
*   **GCC/Itanium Mangling**: Handled by `GccMangledNameParser` for ELF binaries [src/Environments/SysV/GccMangledNameParser.cs:1-20]().

**Sources:** [src/Environments/Windows/MsMangledNameParser.cs:1-20](), [src/Environments/SysV/GccMangledNameParser.cs:1-20]()

---

# Page: Calling Conventions

# Calling Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Arch/PowerPC/PowerPcCallingConvention.cs](src/Arch/PowerPC/PowerPcCallingConvention.cs)
- [src/Arch/RiscV/RiscVCallingConvention.cs](src/Arch/RiscV/RiscVCallingConvention.cs)
- [src/Arch/X86/ThisCallConvention.cs](src/Arch/X86/ThisCallConvention.cs)
- [src/Arch/X86/X86CallingConvention.cs](src/Arch/X86/X86CallingConvention.cs)
- [src/Core/Platform.cs](src/Core/Platform.cs)
- [src/Core/Serialization/ArgumentDeserializer.cs](src/Core/Serialization/ArgumentDeserializer.cs)
- [src/Core/Serialization/ArgumentSerializer.cs](src/Core/Serialization/ArgumentSerializer.cs)
- [src/Core/Serialization/ProcedureSerializer.cs](src/Core/Serialization/ProcedureSerializer.cs)
- [src/Core/Serialization/ProjectPersister.cs](src/Core/Serialization/ProjectPersister.cs)
- [src/Core/Services/IFileSystemService.cs](src/Core/Services/IFileSystemService.cs)
- [src/Decompiler/Analysis/ConstDivisionImplementedByMultiplication.cs](src/Decompiler/Analysis/ConstDivisionImplementedByMultiplication.cs)
- [src/Environments/AmigaOS/AmigaOSPlatform.cs](src/Environments/AmigaOS/AmigaOSPlatform.cs)
- [src/Environments/AtariTOS/TOSCallingConvention.cs](src/Environments/AtariTOS/TOSCallingConvention.cs)
- [src/Environments/C64/C64Platform.cs](src/Environments/C64/C64Platform.cs)
- [src/Environments/Cpm/CpmPlatform.cs](src/Environments/Cpm/CpmPlatform.cs)
- [src/Environments/Msdos/MsdosPlatform.cs](src/Environments/Msdos/MsdosPlatform.cs)
- [src/Environments/Ps3/Ps3Platform.cs](src/Environments/Ps3/Ps3Platform.cs)
- [src/Environments/RT11/Rt11CallingConvention.cs](src/Environments/RT11/Rt11CallingConvention.cs)
- [src/Environments/RiscOS/RiscOSPlatform.cs](src/Environments/RiscOS/RiscOSPlatform.cs)
- [src/Environments/SysV/ArchSpecific/ArchSpecificFactory.cs](src/Environments/SysV/ArchSpecific/ArchSpecificFactory.cs)
- [src/Environments/SysV/ArchSpecific/ArmCallingConvention.cs](src/Environments/SysV/ArchSpecific/ArmCallingConvention.cs)
- [src/Environments/SysV/ArchSpecific/M68kCallingConvention.cs](src/Environments/SysV/ArchSpecific/M68kCallingConvention.cs)
- [src/Environments/SysV/ArchSpecific/PowerPcCallingConvention.cs](src/Environments/SysV/ArchSpecific/PowerPcCallingConvention.cs)
- [src/Environments/SysV/ArchSpecific/SparcCallingConvention.cs](src/Environments/SysV/ArchSpecific/SparcCallingConvention.cs)
- [src/Environments/SysV/ArchSpecific/TrampolineFinder.cs](src/Environments/SysV/ArchSpecific/TrampolineFinder.cs)
- [src/Environments/SysV/ArchSpecific/X86_64CallingConvention.cs](src/Environments/SysV/ArchSpecific/X86_64CallingConvention.cs)
- [src/Environments/SysV/SysVPlatform.cs](src/Environments/SysV/SysVPlatform.cs)
- [src/Environments/Windows/Win16Platform.cs](src/Environments/Windows/Win16Platform.cs)
- [src/Environments/Windows/Win32MipsPlatform.cs](src/Environments/Windows/Win32MipsPlatform.cs)
- [src/Environments/Windows/Win32Platform.cs](src/Environments/Windows/Win32Platform.cs)
- [src/Environments/Windows/Win32ThumbPlatform.cs](src/Environments/Windows/Win32ThumbPlatform.cs)
- [src/Environments/Windows/Win_x86_64_Platform.cs](src/Environments/Windows/Win_x86_64_Platform.cs)
- [src/Environments/Windows/msvcrt.inc](src/Environments/Windows/msvcrt.inc)
- [src/Environments/ZX81/ZX81Environment.cs](src/Environments/ZX81/ZX81Environment.cs)
- [src/Gui/MruList.cs](src/Gui/MruList.cs)
- [src/ImageLoaders/Llvm/LLVMPlatform.cs](src/ImageLoaders/Llvm/LLVMPlatform.cs)
- [src/UnitTests/Arch/PowerPC/PowerPcCallingConventionTests.cs](src/UnitTests/Arch/PowerPC/PowerPcCallingConventionTests.cs)
- [src/UnitTests/Core/Serialization/ArgumentSerializerTests.cs](src/UnitTests/Core/Serialization/ArgumentSerializerTests.cs)
- [src/UnitTests/Core/Serialization/ProcedureSerializerTests.cs](src/UnitTests/Core/Serialization/ProcedureSerializerTests.cs)
- [src/UnitTests/Core/Serialization/ProjectPersisterTests.cs](src/UnitTests/Core/Serialization/ProjectPersisterTests.cs)
- [src/UnitTests/Core/Serialization/SerializedLibraryTests.cs](src/UnitTests/Core/Serialization/SerializedLibraryTests.cs)
- [src/UnitTests/Core/Serialization/SerializedSequenceTests.cs](src/UnitTests/Core/Serialization/SerializedSequenceTests.cs)
- [src/UnitTests/Core/Serialization/SerializedSignatureTests.cs](src/UnitTests/Core/Serialization/SerializedSignatureTests.cs)
- [src/UnitTests/Environments/Windows/MipsCallingConventionTests.cs](src/UnitTests/Environments/Windows/MipsCallingConventionTests.cs)
- [src/UnitTests/Environments/Windows/X86_64CallingConventionTests.cs](src/UnitTests/Environments/Windows/X86_64CallingConventionTests.cs)
- [src/UnitTests/Mocks/FakePlatform.cs](src/UnitTests/Mocks/FakePlatform.cs)

</details>



In Reko, calling conventions model the binary interface between procedures, defining how arguments are passed, how return values are retrieved, and how the stack is managed. This modeling is essential for the decompiler to transform low-level register and stack manipulations back into high-level function signatures.

## Implementation Overview

Calling conventions are primarily managed through the `ICallingConvention` interface, which provides strategies for register allocation and stack cleanup. The `IPlatform` implementation for a specific operating environment (e.g., `Win32Platform`, `SysVPlatform`) is responsible for providing the correct `ICallingConvention` instance based on the architecture and metadata [src/Core/Platform.cs:62-85]().

### Core Components

| Entity | Role |
|:---|:---|
| `ICallingConvention` | Interface for determining argument and return value storage [src/Environments/SysV/ArchSpecific/ArchSpecificFactory.cs:97-100](). |
| `Platform` | Base class that delegates calling convention lookup to architecture-specific factories [src/Core/Platform.cs:49-69](). |
| `ProcedureSerializer` | Handles the mapping of serialized signatures to concrete machine storages (registers/stack) [src/Core/Serialization/ProcedureSerializer.cs:33-53](). |
| `ArgumentDeserializer` | Logic for walking through parameters and assigning them to the next available storage based on the convention [src/Core/Serialization/ArgumentDeserializer.cs:1-20](). |

### Calling Convention Data Flow
This diagram shows how a platform resolves a calling convention name to a concrete implementation.

**Calling Convention Resolution**
```mermaid
graph TD
    subgraph "Code Entity Space"
        P["Win32Platform"]
        ASF["ArchSpecificFactory"]
        X86CC["X86CallingConvention"]
        TCC["ThisCallConvention"]
        FCC["FastcallConvention"]
    end

    subgraph "Natural Language Space"
        Name["'stdcall' / 'cdecl' / 'thiscall'"]
    end

    Name --> P
    P -- "GetCallingConvention(ccName)" --> X86CC
    P -- "ccName == 'thiscall'" --> TCC
    P -- "ccName == 'fastcall'" --> FCC
    
    subgraph "SysV Logic"
        SVP["SysVPlatform"]
        SVP -- "GetCallingConvention()" --> ASF
        ASF -- "CreateCallingConvention()" --> ARM["Arm32CallingConvention"]
        ASF -- "CreateCallingConvention()" --> PPC["PowerPcCallingConvention"]
    end
```
Sources: [src/Environments/Windows/Win32Platform.cs:152-194](), [src/Environments/SysV/SysVPlatform.cs:80-86](), [src/Environments/SysV/ArchSpecific/ArchSpecificFactory.cs:97-183]()

## Platform Specifics

### Windows (x86 and x64)
The Windows platform supports several legacy and modern conventions:
*   **cdecl**: Caller cleans the stack.
*   **stdcall**: Callee cleans the stack. Used by the Win32 API.
*   **thiscall**: Used for C++ member functions; `ECX` typically holds the `this` pointer [src/Arch/X86/ThisCallConvention.cs:1-10]().
*   **fastcall**: Arguments passed in `ECX` and `EDX` [src/Environments/Windows/Win32Platform.cs:187-192]().
*   **Win64 ABI**: A single unified convention for x64 where the first four arguments are in `RCX`, `RDX`, `R8`, and `R9` [src/Environments/Windows/Win_x86_64_Platform.cs:44-50]().

### System V (Linux/Unix)
The `SysVPlatform` uses an `ArchSpecificFactory` to instantiate conventions for a wide array of architectures including ARM, MIPS, PowerPC, and RISC-V [src/Environments/SysV/ArchSpecific/ArchSpecificFactory.cs:97-165]().
*   **AMD64**: Follows the System V ABI for x86-64.
*   **ARM AAPCS**: Handled via `Arm32CallingConvention` [src/Environments/SysV/ArchSpecific/ArchSpecificFactory.cs:145-146]().

### Legacy Platforms
*   **MS-DOS**: Supports `cdecl`, `pascal`, and `stdcall`. Real-mode 16-bit pointers are specifically handled [src/Environments/Msdos/MsdosPlatform.cs:101-131]().
*   **AmigaOS**: Uses `M68kCallingConvention` where `D0` and `A0` are typically trashed registers [src/Environments/AmigaOS/AmigaOSPlatform.cs:68-73]().

## Register Allocation and Trashing

Reko maintains sets of **Preserved** and **Trashed** registers for each platform/ABI.
*   **Trashed Registers**: Registers that the "standard" ABI cannot guarantee will survive a call (e.g., `EAX`, `ECX`, `EDX` on Win32) [src/Environments/Windows/Win32Platform.cs:139-150]().
*   **Preserved Registers**: Registers that the ABI guarantees will be saved and restored by the callee (e.g., `EBX`, `ESI`, `EDI` on Win32) [src/Core/Platform.cs:129-138]().

### Signature Deserialization
When loading signatures from type libraries (metadata), the `ProcedureSerializer` uses the platform's calling convention to map abstract parameters to concrete machine locations.

**Signature to Storage Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space"
        PS["ProcedureSerializer"]
        AD["ArgumentDeserializer"]
        FT["FunctionType"]
        SS["SerializedSignature"]
    end

    SS -- "Deserialize()" --> PS
    PS -- "Uses" --> AD
    AD -- "Allocate Register/Stack" --> FT
    FT -- "Produces" --> ID["Identifier (Storage)"]
```
Sources: [src/Core/Serialization/ProcedureSerializer.cs:128-146](), [src/Core/Serialization/ArgumentDeserializer.cs:1-20]()

## Architecture-Specific Implementations

| Architecture | Calling Convention Class | Key Characteristics |
|:---|:---|:---|
| **x86** | `X86CallingConvention` | Supports stack delta and reverse argument order (Pascal) [src/Arch/X86/X86CallingConvention.cs:1-20](). |
| **x64** | `X86_64CallingConvention` | 4-register shadow space; specific integer/float register mapping [src/Environments/SysV/ArchSpecific/X86_64CallingConvention.cs:1-15](). |
| **M68k** | `M68kCallingConvention` | Standard Motorola 68000 ABI [src/Environments/SysV/ArchSpecific/M68kCallingConvention.cs:1-10](). |
| **PowerPC** | `PowerPcCallingConvention` | Handles GPR and FPR allocations [src/Environments/SysV/ArchSpecific/PowerPcCallingConvention.cs:1-10](). |

### Stack Cleanup Modeling
Reko models stack cleanup via `StackDelta` in the `FunctionType` [src/Core/Serialization/ProcedureSerializer.cs:103-114](). 
*   In **Caller Cleanup** (cdecl), the `StackDelta` is 0 at the call site after the caller adjusts the pointer.
*   In **Callee Cleanup** (stdcall), the `StackDelta` reflects the number of bytes popped by the `RET n` instruction.

Sources: [src/Core/Platform.cs:49-146](), [src/Environments/Windows/Win32Platform.cs:152-194](), [src/Environments/SysV/SysVPlatform.cs:80-86](), [src/Core/Serialization/ProcedureSerializer.cs:33-114](), [src/Environments/SysV/ArchSpecific/ArchSpecificFactory.cs:97-183]().

---

# Page: Type Libraries and Metadata

# Type Libraries and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Core/Hll/C/CConstantEvaluator.cs](src/Core/Hll/C/CConstantEvaluator.cs)
- [src/Core/Hll/C/CDirectiveLexer.cs](src/Core/Hll/C/CDirectiveLexer.cs)
- [src/Core/Hll/C/CGrammar.cs](src/Core/Hll/C/CGrammar.cs)
- [src/Core/Hll/C/CLexer.cs](src/Core/Hll/C/CLexer.cs)
- [src/Core/Hll/C/CParser.cs](src/Core/Hll/C/CParser.cs)
- [src/Core/Hll/C/CSyntax.cs](src/Core/Hll/C/CSyntax.cs)
- [src/Core/Hll/C/EnumEvaluator.cs](src/Core/Hll/C/EnumEvaluator.cs)
- [src/Core/Hll/C/NameExtractor.cs](src/Core/Hll/C/NameExtractor.cs)
- [src/Core/Hll/C/ParserState.cs](src/Core/Hll/C/ParserState.cs)
- [src/Core/Hll/C/ServiceAttributeParser.cs](src/Core/Hll/C/ServiceAttributeParser.cs)
- [src/Core/Hll/C/SymbolTable.cs](src/Core/Hll/C/SymbolTable.cs)
- [src/Core/Hll/C/TypeSizer.cs](src/Core/Hll/C/TypeSizer.cs)
- [src/Core/Loading/CHeaderLoader.cs](src/Core/Loading/CHeaderLoader.cs)
- [src/Core/Serialization/MemoryMap_v1.cs](src/Core/Serialization/MemoryMap_v1.cs)
- [src/Core/Serialization/SerializedLibrary.cs](src/Core/Serialization/SerializedLibrary.cs)
- [src/Core/Services/ITypeLibraryLoaderService.cs](src/Core/Services/ITypeLibraryLoaderService.cs)
- [src/Core/TypeLibrary.cs](src/Core/TypeLibrary.cs)
- [src/Core/TypeLibraryDeserializer.cs](src/Core/TypeLibraryDeserializer.cs)
- [src/Core/Types/FunctionType.cs](src/Core/Types/FunctionType.cs)
- [src/Decompiler/Loading/UnpackingService.cs](src/Decompiler/Loading/UnpackingService.cs)
- [src/Decompiler/Scanning/DataScanner.cs](src/Decompiler/Scanning/DataScanner.cs)
- [src/Decompiler/Scanning/GlobalDataWorkItem.cs](src/Decompiler/Scanning/GlobalDataWorkItem.cs)
- [src/Decompiler/Scanning/ScannerBase.cs](src/Decompiler/Scanning/ScannerBase.cs)
- [src/Decompiler/Scanning/VarargsFormatScanner.cs](src/Decompiler/Scanning/VarargsFormatScanner.cs)
- [src/Environments/Cpm/cpm_map.xml](src/Environments/Cpm/cpm_map.xml)
- [src/Environments/NeoGeo/NeoGeoPocket.xml](src/Environments/NeoGeo/NeoGeoPocket.xml)
- [src/Environments/SegaGenesis/SegaGenesis.xml](src/Environments/SegaGenesis/SegaGenesis.xml)
- [src/Environments/SysV/libc.so.inc](src/Environments/SysV/libc.so.inc)
- [src/Environments/SysV/sysvcharacteristics.xml](src/Environments/SysV/sysvcharacteristics.xml)
- [src/Environments/Trs80/Trs80Rom.xml](src/Environments/Trs80/Trs80Rom.xml)
- [src/Environments/Wii/Wii.xml](src/Environments/Wii/Wii.xml)
- [src/Native/ArmNative/Arm32Disassembler.h](src/Native/ArmNative/Arm32Disassembler.h)
- [src/Native/ArmNative/Arm64Architecture.cpp](src/Native/ArmNative/Arm64Architecture.cpp)
- [src/Native/ArmNative/Arm64Architecture.h](src/Native/ArmNative/Arm64Architecture.h)
- [src/Native/ArmNative/Arm64Disassembler.cpp](src/Native/ArmNative/Arm64Disassembler.cpp)
- [src/Native/ArmNative/Arm64Disassembler.h](src/Native/ArmNative/Arm64Disassembler.h)
- [src/Native/ArmNative/Arm64Instruction.cpp](src/Native/ArmNative/Arm64Instruction.cpp)
- [src/Native/ArmNative/Arm64Rewriter.cpp](src/Native/ArmNative/Arm64Rewriter.cpp)
- [src/Native/ArmNative/Arm64Rewriter.h](src/Native/ArmNative/Arm64Rewriter.h)
- [src/Native/ArmNative/ArmArchitecture.h](src/Native/ArmNative/ArmArchitecture.h)
- [src/Native/ArmNative/NativeInstruction.cpp](src/Native/ArmNative/NativeInstruction.cpp)
- [src/Native/ArmNative/ThumbArchitecture.h](src/Native/ArmNative/ThumbArchitecture.h)
- [src/UnitTests/Arch/X86/Disassembler/V20DisassemblerTests.cs](src/UnitTests/Arch/X86/Disassembler/V20DisassemblerTests.cs)
- [src/UnitTests/Core/Hll/C/CDirectiveLexerTests.cs](src/UnitTests/Core/Hll/C/CDirectiveLexerTests.cs)
- [src/UnitTests/Core/Hll/C/CLexerTests.cs](src/UnitTests/Core/Hll/C/CLexerTests.cs)
- [src/UnitTests/Core/Hll/C/CParserTests.cs](src/UnitTests/Core/Hll/C/CParserTests.cs)
- [src/UnitTests/Core/Loading/CHeaderLoaderTests.cs](src/UnitTests/Core/Loading/CHeaderLoaderTests.cs)
- [src/UnitTests/Core/TypeLibraryDeserializerTests.cs](src/UnitTests/Core/TypeLibraryDeserializerTests.cs)
- [src/UnitTests/Environments/SegaGenesis/RomLoaderTests.cs](src/UnitTests/Environments/SegaGenesis/RomLoaderTests.cs)
- [src/tools/c2xml/Program.cs](src/tools/c2xml/Program.cs)
- [src/tools/c2xml/UnitTests/XmlConverterTests.cs](src/tools/c2xml/UnitTests/XmlConverterTests.cs)
- [src/tools/c2xml/XmlConverter.cs](src/tools/c2xml/XmlConverter.cs)
- [subjects/Elf/MIPS/redir/redir.reko/redir_data.c](subjects/Elf/MIPS/redir/redir.reko/redir_data.c)
- [subjects/Elf/MIPS/redir/redir.reko/redir_got.c](subjects/Elf/MIPS/redir/redir.reko/redir_got.c)
- [subjects/Elf/MIPS/redir/redir.reko/redir_rodata.c](subjects/Elf/MIPS/redir/redir.reko/redir_rodata.c)
- [subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls.globals.c](subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls.globals.c)
- [subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls.h](subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls.h)
- [subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_stubs.c](subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_stubs.c)
- [subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_stubs.dis](subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_stubs.dis)
- [subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_text.c](subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_text.c)
- [subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_text.dis](subjects/MachO/amd64/MachO-OSX-x64-ls.reko/MachO-OSX-x64-ls_TEXT_text.dis)

</details>



Type libraries in Reko provide the necessary metadata to identify external functions, their signatures, and data structures within a binary. This system bridges the gap between raw binary addresses and high-level programming constructs by using external definition files (typically `.xml` or `.inc`).

## Overview and Data Flow

Reko uses type libraries to resolve symbols during the decompilation process. When a binary calls an external procedure (e.g., `printf` in `libc`), Reko looks up the procedure's signature in its loaded libraries to determine parameter types and return values.

### Type Library Resolution Flow

The following diagram illustrates how C header information is transformed into a format Reko can use at runtime.

**Figure 1: Metadata Transformation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (C Headers)"
        A["C Header Files (.h)"]
        B["Reko Include Files (.inc)"]
    end

    subgraph "Code Entity Space (Reko Tools)"
        C["c2xml tool (Reko.Tools.C2Xml)"]
        D["CParser"]
        E["SymbolTable"]
        F["SerializedLibrary (XML)"]
    end

    subgraph "Decompilation Runtime"
        G["TypeLibraryLoaderService"]
        H["TypeLibraryDeserializer"]
        I["TypeLibrary (Runtime Object)"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```
**Sources:** `src/tools/c2xml/Program.cs:38-50`(), `src/tools/c2xml/XmlConverter.cs:91-117`(), `src/Core/TypeLibraryDeserializer.cs:70-80`()

---

## The c2xml Tool

The `c2xml` tool is a utility used to convert ANSI C header files into Reko's internal XML metadata format. It leverages the Reko C parser to extract type definitions and function prototypes.

### Key Components
*   **`Program`**: The entry point that handles command-line arguments such as architecture (`-a`) and environment (`-e`) `[src/tools/c2xml/Program.cs:40-50]()`.
*   **`XmlConverter`**: Orchestrates the conversion by invoking the `CLexer` and `CParser` `[src/tools/c2xml/XmlConverter.cs:91-95]()`.
*   **`SymbolTable`**: Collects the parsed declarations and maps them to `SerializedType` and `Procedure_v1` objects `[src/tools/c2xml/XmlConverter.cs:119-146]()`.

**Sources:** `src/tools/c2xml/Program.cs:71-164`(), `src/tools/c2xml/XmlConverter.cs:35-147`()

---

## Type Library Deserialization

At runtime, the `TypeLibraryDeserializer` is responsible for populating a `TypeLibrary` instance from a `SerializedLibrary` (the XML representation).

### Implementation Details
The deserializer implements `ISerializedTypeVisitor<DataType>`, allowing it to traverse and reconstruct complex types like structures and unions `[src/Core/TypeLibraryDeserializer.cs:37-38]()`.

**Figure 2: Deserialization Logic**
```mermaid
sequenceDiagram
    participant S as SerializedLibrary
    participant D as TypeLibraryDeserializer
    participant L as TypeLibrary

    S->>D: Load(sLib)
    activate D
    D->>D: LoadTypes(sLib)
    D->>D: LoadProcedures(sLib)
    D->>D: LoadGlobals(sLib)
    D->>L: Add to GlobalsByAddress / ImportedGlobals
    D->>L: Add to Signatures
    deactivate D
    D-->>S: Return TypeLibrary
```

### Key Functions
*   **`Load(SerializedLibrary sLib)`**: The main entry point that iterates through types, procedures, globals, and segments `[src/Core/TypeLibraryDeserializer.cs:70-80]()`.
*   **`LoadProcedure(Procedure_v1 sProc)`**: Converts a serialized procedure into a `FunctionType` and adds it to the library's signatures `[src/Core/TypeLibraryDeserializer.cs:178-180]()`.
*   **`LoadGlobals(SerializedLibrary sLib)`**: Maps global names to `DataType` and addresses to `UserGlobal` objects `[src/Core/TypeLibraryDeserializer.cs:93-126]()`.

**Sources:** `src/Core/TypeLibraryDeserializer.cs:37-126`(), `src/Core/TypeLibrary.cs:35-96`()

---

## Data Structures

### TypeLibrary
The `TypeLibrary` class is the central repository for metadata during analysis. It maintains several dictionaries:
*   **`Types`**: Maps names to `DataType` `[src/Core/TypeLibrary.cs:111]()`.
*   **`Signatures`**: Maps names to `FunctionType` `[src/Core/TypeLibrary.cs:116]()`.
*   **`GlobalsByAddress`**: Maps `Address` to `UserGlobal` `[src/Core/TypeLibrary.cs:106]()`.
*   **`Modules`**: Maps module names to `ModuleDescriptor` `[src/Core/TypeLibrary.cs:131]()`.

### FunctionType
Models a function's signature, including parameters and return values.
*   **`Parameters`**: An array of `Identifier` representing inputs `[src/Core/Types/FunctionType.cs:149]()`.
*   **`Outputs`**: An array of `Identifier` where the first element is usually the return value `[src/Core/Types/FunctionType.cs:131]()`.
*   **`IsVariadic`**: Boolean flag for functions like `printf` `[src/Core/Types/FunctionType.cs:126]()`.

**Sources:** `src/Core/TypeLibrary.cs:35-141`(), `src/Core/Types/FunctionType.cs:46-160`()

---

## Metadata in the Decompilation Pipeline

Metadata is utilized during the **Scanning** phase to identify known functions and during **Type Analysis** to propagate type information.

### Global Data Discovery
The `GlobalDataWorkItem` uses type information to discover further code or data. For example, if a global variable is identified as a `PointerType` pointing to a `FunctionType`, the scanner will enqueue the target address for procedure analysis `[src/Decompiler/Scanning/GlobalDataWorkItem.cs:130-139]()`.

### Variadic Function Handling
The `VarargsFormatScanner` uses the `FunctionType.IsVariadic` property to trigger specialized scanning of format strings (e.g., in `printf`). It attempts to parse the format string to identify the types of additional arguments passed on the stack or in registers `[src/Decompiler/Scanning/VarargsFormatScanner.cs:142-148]()`.

**Sources:** `src/Decompiler/Scanning/GlobalDataWorkItem.cs:109-139`(), `src/Decompiler/Scanning/VarargsFormatScanner.cs:91-148`()

---

## Platform-Specific Metadata

Reko includes pre-compiled `.inc` and `.xml` files for various environments:
*   **`libc.so.inc`**: Contains standard C library definitions for SysV environments, including `FILE`, `stat`, and common functions like `malloc` and `free` `[src/Environments/SysV/libc.so.inc:1-202]()`.
*   **`sysvcharacteristics.xml`**: Defines procedure characteristics (e.g., whether a function returns or its purity) for the SysV environment.

The `ITypeLibraryLoaderService` manages the discovery and loading of these files based on the project's configuration `[src/Core/Services/ITypeLibraryLoaderService.cs:31-57]()`.

**Sources:** `src/Environments/SysV/libc.so.inc:1-202`(), `src/Core/Services/ITypeLibraryLoaderService.cs:62-102`()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Arch/Loongson/LoongArchRewriter.Alu.cs](src/Arch/Loongson/LoongArchRewriter.Alu.cs)
- [src/Arch/Loongson/LoongArchRewriter.Fpu.cs](src/Arch/Loongson/LoongArchRewriter.Fpu.cs)
- [src/Arch/Mips/MipsProcessorState.cs](src/Arch/Mips/MipsProcessorState.cs)
- [src/Arch/Mos6502/Mos6502ProcessorState.cs](src/Arch/Mos6502/Mos6502ProcessorState.cs)
- [src/Arch/PowerPC/PowerPcState.cs](src/Arch/PowerPC/PowerPcState.cs)
- [src/Arch/Sparc/SparcProcessorState.cs](src/Arch/Sparc/SparcProcessorState.cs)
- [src/Arch/X86/ProcessorMode.cs](src/Arch/X86/ProcessorMode.cs)
- [src/Arch/X86/Registers.cs](src/Arch/X86/Registers.cs)
- [src/Arch/X86/X86ProcessorArchitecture.cs](src/Arch/X86/X86ProcessorArchitecture.cs)
- [src/Arch/X86/X86State.cs](src/Arch/X86/X86State.cs)
- [src/Core/Collections/EnumerableEx.cs](src/Core/Collections/EnumerableEx.cs)
- [src/Core/EvaluationContext.cs](src/Core/EvaluationContext.cs)
- [src/Core/Expressions/ExpressionReplacer.cs](src/Core/Expressions/ExpressionReplacer.cs)
- [src/Core/IProcessorArchitecture.cs](src/Core/IProcessorArchitecture.cs)
- [src/Core/Output/MockGenerator.cs](src/Core/Output/MockGenerator.cs)
- [src/Core/Output/TypeFormatter.cs](src/Core/Output/TypeFormatter.cs)
- [src/Core/Output/TypeReferenceFormatter.cs](src/Core/Output/TypeReferenceFormatter.cs)
- [src/Core/Platform.cs](src/Core/Platform.cs)
- [src/Core/ProcessorState.cs](src/Core/ProcessorState.cs)
- [src/Core/Rtl/RtlAssignment.cs](src/Core/Rtl/RtlAssignment.cs)
- [src/Core/Rtl/RtlBranch.cs](src/Core/Rtl/RtlBranch.cs)
- [src/Core/Rtl/RtlCall.cs](src/Core/Rtl/RtlCall.cs)
- [src/Core/Rtl/RtlEmitter.cs](src/Core/Rtl/RtlEmitter.cs)
- [src/Core/Rtl/RtlGoto.cs](src/Core/Rtl/RtlGoto.cs)
- [src/Core/Rtl/RtlIf.cs](src/Core/Rtl/RtlIf.cs)
- [src/Core/Rtl/RtlInstruction.cs](src/Core/Rtl/RtlInstruction.cs)
- [src/Core/Rtl/RtlInstructionMatcher.cs](src/Core/Rtl/RtlInstructionMatcher.cs)
- [src/Core/Rtl/RtlInstructionVisitor.cs](src/Core/Rtl/RtlInstructionVisitor.cs)
- [src/Core/Rtl/RtlInvalid.cs](src/Core/Rtl/RtlInvalid.cs)
- [src/Core/Rtl/RtlLocation.cs](src/Core/Rtl/RtlLocation.cs)
- [src/Core/Rtl/RtlMicroGoto.cs](src/Core/Rtl/RtlMicroGoto.cs)
- [src/Core/Rtl/RtlNop.cs](src/Core/Rtl/RtlNop.cs)
- [src/Core/Rtl/RtlReturn.cs](src/Core/Rtl/RtlReturn.cs)
- [src/Core/Rtl/RtlSideEffect.cs](src/Core/Rtl/RtlSideEffect.cs)
- [src/Core/Rtl/RtlSwitch.cs](src/Core/Rtl/RtlSwitch.cs)
- [src/Core/Serialization/DataTypeSerializer.cs](src/Core/Serialization/DataTypeSerializer.cs)
- [src/Core/Storage.cs](src/Core/Storage.cs)
- [src/Core/Types/ArrayType.cs](src/Core/Types/ArrayType.cs)
- [src/Core/Types/ClassType.cs](src/Core/Types/ClassType.cs)
- [src/Core/Types/CompositeType.cs](src/Core/Types/CompositeType.cs)
- [src/Core/Types/DataType.cs](src/Core/Types/DataType.cs)
- [src/Core/Types/DataTypeComparer.cs](src/Core/Types/DataTypeComparer.cs)
- [src/Core/Types/DataTypeTransformer.cs](src/Core/Types/DataTypeTransformer.cs)
- [src/Core/Types/Domain.cs](src/Core/Types/Domain.cs)
- [src/Core/Types/MemberPointer.cs](src/Core/Types/MemberPointer.cs)
- [src/Core/Types/PrimitiveType.cs](src/Core/Types/PrimitiveType.cs)
- [src/Core/Types/ReferenceTo.cs](src/Core/Types/ReferenceTo.cs)
- [src/Core/Types/StructureField.cs](src/Core/Types/StructureField.cs)
- [src/Core/Types/StructureType.cs](src/Core/Types/StructureType.cs)
- [src/Core/Types/TypeFactory.cs](src/Core/Types/TypeFactory.cs)
- [src/Core/Types/TypeGraphWriter.cs](src/Core/Types/TypeGraphWriter.cs)
- [src/Core/Types/TypeStore.cs](src/Core/Types/TypeStore.cs)
- [src/Core/Types/TypeVariable.cs](src/Core/Types/TypeVariable.cs)
- [src/Core/Types/Unifier.cs](src/Core/Types/Unifier.cs)
- [src/Core/Types/UnionType.cs](src/Core/Types/UnionType.cs)
- [src/Core/Types/UnknownType.cs](src/Core/Types/UnknownType.cs)
- [src/Decompiler/Analysis/CallApplicationBuilder.cs](src/Decompiler/Analysis/CallApplicationBuilder.cs)
- [src/Decompiler/Analysis/CallRewriter.cs](src/Decompiler/Analysis/CallRewriter.cs)
- [src/Decompiler/Analysis/ConditionCodeEliminator.cs](src/Decompiler/Analysis/ConditionCodeEliminator.cs)
- [src/Decompiler/Analysis/DataFlow.cs](src/Decompiler/Analysis/DataFlow.cs)
- [src/Decompiler/Analysis/DataFlowAnalysis.cs](src/Decompiler/Analysis/DataFlowAnalysis.cs)
- [src/Decompiler/Analysis/EscapedFrameIntervalsFinder.cs](src/Decompiler/Analysis/EscapedFrameIntervalsFinder.cs)
- [src/Decompiler/Analysis/LongAddRewriter.cs](src/Decompiler/Analysis/LongAddRewriter.cs)
- [src/Decompiler/Analysis/ProcedureFlow.cs](src/Decompiler/Analysis/ProcedureFlow.cs)
- [src/Decompiler/Analysis/ProjectionPropagator.cs](src/Decompiler/Analysis/ProjectionPropagator.cs)
- [src/Decompiler/Analysis/SparseValuePropagation.cs](src/Decompiler/Analysis/SparseValuePropagation.cs)
- [src/Decompiler/Analysis/SsaEvaluationContext.cs](src/Decompiler/Analysis/SsaEvaluationContext.cs)
- [src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs](src/Decompiler/Analysis/SsaTransform.IdentifierTransformer.cs)
- [src/Decompiler/Analysis/SsaTransform.cs](src/Decompiler/Analysis/SsaTransform.cs)
- [src/Decompiler/Analysis/TrashedRegisterFinder.cs](src/Decompiler/Analysis/TrashedRegisterFinder.cs)
- [src/Decompiler/Analysis/UnusedOutValuesRemover.cs](src/Decompiler/Analysis/UnusedOutValuesRemover.cs)
- [src/Decompiler/Analysis/UsedRegisterFinder.cs](src/Decompiler/Analysis/UsedRegisterFinder.cs)
- [src/Decompiler/Analysis/ValuePropagator.cs](src/Decompiler/Analysis/ValuePropagator.cs)
- [src/Decompiler/Evaluation/ExpressionSimplifier.cs](src/Decompiler/Evaluation/ExpressionSimplifier.cs)
- [src/Decompiler/Scanning/Backwalker.cs](src/Decompiler/Scanning/Backwalker.cs)
- [src/Decompiler/Scanning/BackwardSlicer.cs](src/Decompiler/Scanning/BackwardSlicer.cs)
- [src/Decompiler/Scanning/BackwardSlicerHost.cs](src/Decompiler/Scanning/BackwardSlicerHost.cs)
- [src/Decompiler/Scanning/BlockConstantPropagator.cs](src/Decompiler/Scanning/BlockConstantPropagator.cs)
- [src/Decompiler/Scanning/BlockWorkitem.cs](src/Decompiler/Scanning/BlockWorkitem.cs)
- [src/Decompiler/Scanning/HeuristicDisassembler.cs](src/Decompiler/Scanning/HeuristicDisassembler.cs)
- [src/Decompiler/Scanning/HeuristicScanner.cs](src/Decompiler/Scanning/HeuristicScanner.cs)
- [src/Decompiler/Scanning/ProcedureDetector.cs](src/Decompiler/Scanning/ProcedureDetector.cs)
- [src/Decompiler/Scanning/RtlBlock.cs](src/Decompiler/Scanning/RtlBlock.cs)
- [src/Decompiler/Scanning/ScanResults.cs](src/Decompiler/Scanning/ScanResults.cs)
- [src/Decompiler/Scanning/Scanner.cs](src/Decompiler/Scanning/Scanner.cs)
- [src/Decompiler/Scanning/ScannerInLinq.cs](src/Decompiler/Scanning/ScannerInLinq.cs)
- [src/Decompiler/Scanning/ShingledScanner.cs](src/Decompiler/Scanning/ShingledScanner.cs)
- [src/Decompiler/Scanning/ValueSet.cs](src/Decompiler/Scanning/ValueSet.cs)
- [src/Decompiler/Scanning/ValueSetEvaluator.cs](src/Decompiler/Scanning/ValueSetEvaluator.cs)
- [src/Decompiler/Scanning/VectorBuilder.cs](src/Decompiler/Scanning/VectorBuilder.cs)
- [src/Decompiler/Typing/ComplexExpressionBuilder.cs](src/Decompiler/Typing/ComplexExpressionBuilder.cs)
- [src/Decompiler/Typing/ComplexTypeNamer.cs](src/Decompiler/Typing/ComplexTypeNamer.cs)
- [src/Decompiler/Typing/DataTypeBuilder.cs](src/Decompiler/Typing/DataTypeBuilder.cs)
- [src/Decompiler/Typing/EquivalenceClassBuilder.cs](src/Decompiler/Typing/EquivalenceClassBuilder.cs)
- [src/Decompiler/Typing/PtrPrimitiveReplacer.cs](src/Decompiler/Typing/PtrPrimitiveReplacer.cs)
- [src/Decompiler/Typing/TraitCollector.cs](src/Decompiler/Typing/TraitCollector.cs)
- [src/Decompiler/Typing/TypeAnalyzer.cs](src/Decompiler/Typing/TypeAnalyzer.cs)
- [src/Decompiler/Typing/TypeCollector.cs](src/Decompiler/Typing/TypeCollector.cs)
- [src/Decompiler/Typing/TypeTransformer.cs](src/Decompiler/Typing/TypeTransformer.cs)
- [src/Decompiler/Typing/TypedConstantRewriter.cs](src/Decompiler/Typing/TypedConstantRewriter.cs)
- [src/Decompiler/Typing/TypedExpressionRewriter.cs](src/Decompiler/Typing/TypedExpressionRewriter.cs)
- [src/Environments/AmigaOS/AmigaOSPlatform.cs](src/Environments/AmigaOS/AmigaOSPlatform.cs)
- [src/Environments/C64/C64Platform.cs](src/Environments/C64/C64Platform.cs)
- [src/Environments/Cpm/CpmPlatform.cs](src/Environments/Cpm/CpmPlatform.cs)
- [src/Environments/Msdos/MsdosPlatform.cs](src/Environments/Msdos/MsdosPlatform.cs)
- [src/Environments/Ps3/Ps3Platform.cs](src/Environments/Ps3/Ps3Platform.cs)
- [src/Environments/RiscOS/RiscOSPlatform.cs](src/Environments/RiscOS/RiscOSPlatform.cs)
- [src/Environments/SysV/ArchSpecific/ArchSpecificFactory.cs](src/Environments/SysV/ArchSpecific/ArchSpecificFactory.cs)
- [src/Environments/SysV/ArchSpecific/TrampolineFinder.cs](src/Environments/SysV/ArchSpecific/TrampolineFinder.cs)
- [src/Environments/SysV/SysVPlatform.cs](src/Environments/SysV/SysVPlatform.cs)
- [src/Environments/Windows/Win16Platform.cs](src/Environments/Windows/Win16Platform.cs)
- [src/Environments/Windows/Win32MipsPlatform.cs](src/Environments/Windows/Win32MipsPlatform.cs)
- [src/Environments/Windows/Win32Platform.cs](src/Environments/Windows/Win32Platform.cs)
- [src/Environments/Windows/Win32ThumbPlatform.cs](src/Environments/Windows/Win32ThumbPlatform.cs)
- [src/Environments/Windows/Win_x86_64_Platform.cs](src/Environments/Windows/Win_x86_64_Platform.cs)
- [src/Environments/ZX81/ZX81Environment.cs](src/Environments/ZX81/ZX81Environment.cs)
- [src/ImageLoaders/Elf/Elf.csproj](src/ImageLoaders/Elf/Elf.csproj)
- [src/ImageLoaders/Elf/Elf32_EHdr.cs](src/ImageLoaders/Elf/Elf32_EHdr.cs)
- [src/ImageLoaders/Elf/Elf32_PHdr.cs](src/ImageLoaders/Elf/Elf32_PHdr.cs)
- [src/ImageLoaders/Elf/Elf32_Sym.cs](src/ImageLoaders/Elf/Elf32_Sym.cs)
- [src/ImageLoaders/Elf/ElfImageLoader.cs](src/ImageLoaders/Elf/ElfImageLoader.cs)
- [src/ImageLoaders/Elf/ElfLoader.cs](src/ImageLoaders/Elf/ElfLoader.cs)
- [src/ImageLoaders/Elf/ElfLoader32.cs](src/ImageLoaders/Elf/ElfLoader32.cs)
- [src/ImageLoaders/Elf/ElfLoader64.cs](src/ImageLoaders/Elf/ElfLoader64.cs)
- [src/ImageLoaders/Elf/ElfMachine.cs](src/ImageLoaders/Elf/ElfMachine.cs)
- [src/ImageLoaders/Elf/ElfObjectLinker.cs](src/ImageLoaders/Elf/ElfObjectLinker.cs)
- [src/ImageLoaders/Elf/ElfSymbol.cs](src/ImageLoaders/Elf/ElfSymbol.cs)
- [src/ImageLoaders/Elf/RelocationContext.cs](src/ImageLoaders/Elf/RelocationContext.cs)
- [src/ImageLoaders/Elf/Relocators/ArmRelocator.cs](src/ImageLoaders/Elf/Relocators/ArmRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/ElfRelocator.cs](src/ImageLoaders/Elf/Relocators/ElfRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/M68kRelocator.cs](src/ImageLoaders/Elf/Relocators/M68kRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/MipsRelocator.cs](src/ImageLoaders/Elf/Relocators/MipsRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/PpcRelocator.cs](src/ImageLoaders/Elf/Relocators/PpcRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/RiscVRelocator.cs](src/ImageLoaders/Elf/Relocators/RiscVRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/Sparc64Relocator.cs](src/ImageLoaders/Elf/Relocators/Sparc64Relocator.cs)
- [src/ImageLoaders/Elf/Relocators/SparcRelocator.cs](src/ImageLoaders/Elf/Relocators/SparcRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/XtensaRelocator.cs](src/ImageLoaders/Elf/Relocators/XtensaRelocator.cs)
- [src/ImageLoaders/Elf/Relocators/x86Relocator.cs](src/ImageLoaders/Elf/Relocators/x86Relocator.cs)
- [src/ImageLoaders/Elf/Relocators/x86_64Relocator.cs](src/ImageLoaders/Elf/Relocators/x86_64Relocator.cs)
- [src/ImageLoaders/Elf/Relocators/zSeriesRelocator.cs](src/ImageLoaders/Elf/Relocators/zSeriesRelocator.cs)
- [src/ImageLoaders/Llvm/LLVMPlatform.cs](src/ImageLoaders/Llvm/LLVMPlatform.cs)
- [src/UnitTests/Arch/Loongson/LoongArchRewriterTests.cs](src/UnitTests/Arch/Loongson/LoongArchRewriterTests.cs)
- [src/UnitTests/Core/Output/MockGeneratorTests.cs](src/UnitTests/Core/Output/MockGeneratorTests.cs)
- [src/UnitTests/Core/ProcedureStateTests.cs](src/UnitTests/Core/ProcedureStateTests.cs)
- [src/UnitTests/Core/StorageTests.cs](src/UnitTests/Core/StorageTests.cs)
- [src/UnitTests/Decompiler/Analysis/ConditionCodeEliminatorTests.cs](src/UnitTests/Decompiler/Analysis/ConditionCodeEliminatorTests.cs)
- [src/UnitTests/Decompiler/Analysis/LongAddRewriterTests.cs](src/UnitTests/Decompiler/Analysis/LongAddRewriterTests.cs)
- [src/UnitTests/Decompiler/Analysis/SparseValuePropagationTests.cs](src/UnitTests/Decompiler/Analysis/SparseValuePropagationTests.cs)
- [src/UnitTests/Decompiler/Scanning/BackwardSlicerTests.cs](src/UnitTests/Decompiler/Scanning/BackwardSlicerTests.cs)
- [src/UnitTests/Decompiler/Scanning/ScannerInLinqTests.cs](src/UnitTests/Decompiler/Scanning/ScannerInLinqTests.cs)
- [src/UnitTests/Decompiler/Scanning/ShingledScannerTests.cs](src/UnitTests/Decompiler/Scanning/ShingledScannerTests.cs)
- [src/UnitTests/ImageLoaders/Elf/ElfImageLoaderTests.cs](src/UnitTests/ImageLoaders/Elf/ElfImageLoaderTests.cs)
- [src/UnitTests/ImageLoaders/Elf/ElfLoader32Tests.cs](src/UnitTests/ImageLoaders/Elf/ElfLoader32Tests.cs)
- [src/UnitTests/ImageLoaders/Elf/ElfLoader64Tests.cs](src/UnitTests/ImageLoaders/Elf/ElfLoader64Tests.cs)
- [src/UnitTests/ImageLoaders/Elf/ElfObjectLinkerTests.cs](src/UnitTests/ImageLoaders/Elf/ElfObjectLinkerTests.cs)
- [src/UnitTests/ImageLoaders/Elf/Relocators/MipsRelocatorTests.cs](src/UnitTests/ImageLoaders/Elf/Relocators/MipsRelocatorTests.cs)
- [src/UnitTests/Mocks/FakeArchitecture.cs](src/UnitTests/Mocks/FakeArchitecture.cs)
- [src/UnitTests/Mocks/FakePlatform.cs](src/UnitTests/Mocks/FakePlatform.cs)
- [subjects/Elf/AVR32/ls.reko/ls.h](subjects/Elf/AVR32/ls.reko/ls.h)
- [subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.c](subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.c)
- [subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.dis](subjects/Elf/AVR32/ls.reko/ls_seg00001000_0000.dis)
- [subjects/Elf/RiscV/ipcalc/ipcalc_plt.dis](subjects/Elf/RiscV/ipcalc/ipcalc_plt.dis)
- [subjects/Elf/x86-64/ls/ls.reko/ls.h](subjects/Elf/x86-64/ls/ls.reko/ls.h)
- [subjects/Elf/x86-64/ls/ls.reko/ls_text.c](subjects/Elf/x86-64/ls/ls.reko/ls_text.c)
- [subjects/Elf/x86-64/ls/ls.reko/ls_text.dis](subjects/Elf/x86-64/ls/ls.reko/ls_text.dis)
- [subjects/MZ-x86/BENCHFN.h](subjects/MZ-x86/BENCHFN.h)
- [subjects/MZ-x86/BENCHFN_0800.c](subjects/MZ-x86/BENCHFN_0800.c)
- [subjects/MZ-x86/BENCHFN_0800.dis](subjects/MZ-x86/BENCHFN_0800.dis)
- [subjects/regression.log](subjects/regression.log)
- [subjects/regressions/reko-90/PP.reko/PP.h](subjects/regressions/reko-90/PP.reko/PP.h)
- [subjects/regressions/reko-90/PP.reko/PP_0800.c](subjects/regressions/reko-90/PP.reko/PP_0800.c)
- [subjects/regressions/reko-90/PP.reko/PP_0800.dis](subjects/regressions/reko-90/PP.reko/PP_0800.dis)
- [subjects/regressions/reko-90/PP.reko/PP_1483.c](subjects/regressions/reko-90/PP.reko/PP_1483.c)
- [subjects/regressions/reko-90/PP.reko/PP_1483.dis](subjects/regressions/reko-90/PP.reko/PP_1483.dis)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the Reko decompiler. It serves as a reference for onboarding engineers to understand the internal nomenclature and the associated implementation details.

## Core Domain Concepts

### RTL (Register Transfer Language)
RTL is Reko's low-level intermediate representation (IR). It represents machine instructions as a sequence of side-effect-carrying operations (assignments, transfers, etc.).
*   **Implementation**: Defined in `Reko.Core.Rtl`.
*   **Data Flow**: The `IProcessorArchitecture` rewriter emits `RtlInstructionCluster` objects [src/Decompiler/Scanning/BlockWorkitem.cs:125-130]().
*   **Key Classes**: `RtlInstruction` [src/Decompiler/Scanning/BlockWorkitem.cs:49](), `RtlInstructionCluster` [src/Decompiler/Scanning/BlockWorkitem.cs:58](), and `RtlTransfer` [src/Decompiler/Scanning/BackwardSlicer.cs:134]().

### SSA (Static Single Assignment)
A form of IR where every variable is assigned exactly once. Reko uses a "dominator-free" SSA construction algorithm.
*   **Implementation**: Managed by the `SsaTransform` class [src/Decompiler/Analysis/SsaTransform.cs:55-56]().
*   **Algorithm**: Based on the work by Braun et al. [src/Decompiler/Analysis/SsaTransform.cs:47-49]().
*   **Key Classes**: `SsaState` [src/Decompiler/Analysis/SsaTransform.cs:64](), `SsaIdentifier` [src/Decompiler/Analysis/SsaTransform.cs:66](), and `SsaBlockState` [src/Decompiler/Analysis/SsaTransform.cs:63]().

### Storage
An abstraction of a physical location where data is kept, such as a CPU register, a memory address, or a stack slot.
*   **Implementation**: The base class is `Storage` [src/Core/Storage.cs:37]().
*   **Key Subclasses**: `RegisterStorage` [src/Core/Platform.cs:126]().
*   **Aliasing**: The system handles overlapping storages (e.g., x86 `EAX` vs `AL`) via the `OverlapsWith` and `Covers` methods [src/Core/Storage.cs:118-128]().

### Platform
An abstraction of the operating environment (e.g., MS-DOS, Win32, SysV) that provides context like calling conventions and memory maps.
*   **Implementation**: `IPlatform` interface [src/Core/Platform.cs:49]() and `Platform` base class.
*   **Key Properties**: `Architecture` [src/Core/Platform.cs:59](), `CallingConventions` [src/Core/Platform.cs:64](), and `TrashedRegisters` [src/Core/Platform.cs:126]().

---

## Analysis and Scanning Terms

### Shingle Scanning
A heuristic scanning technique that disassembles every possible byte offset in an executable segment to find valid instruction sequences, even if they aren't reachable via direct control flow.
*   **Implementation**: `ShingledScanner` [src/Decompiler/Scanning/ShingledScanner.cs:46]().
*   **Process**: It classifies bytes as `MaybeCode` or `Data` [src/Decompiler/Scanning/ShingledScanner.cs:48-49]() and builds an Interprocedural Control Flow Graph (ICFG).

### Backward Slicing
The process of starting at a specific instruction (like an indirect jump) and tracing backward through the control flow to find the definitions of registers used in that instruction.
*   **Implementation**: `BackwardSlicer` [src/Decompiler/Scanning/BackwardSlicer.cs:57]().
*   **Purpose**: Primarily used to resolve jump table extents [src/Decompiler/Scanning/BackwardSlicer.cs:134-140]().

### SCC (Strongly Connected Component)
A sub-graph where every vertex is reachable from every other vertex. Reko analyzes the call graph by finding SCCs to handle recursion correctly during data flow analysis.
*   **Usage**: The `DataFlowAnalysis` class processes procedures in SCC order [src/Decompiler/Analysis/DataFlowAnalysis.cs:117-123]().

---

## Technical Mapping Diagrams

### Architecture to RTL Data Flow
This diagram shows how architecture-specific code is transformed into the platform-independent RTL representation used by the scanner.

```mermaid
graph TD
    subgraph "Architecture Space"
        A["IProcessorArchitecture"] -- "GetRewriter()" --> B["Rewriter"]
    end

    subgraph "Scanning Space"
        C["BlockWorkitem"] -- "calls" --> B
        B -- "emits" --> D["RtlInstructionCluster"]
        D -- "contains" --> E["RtlInstruction"]
        C -- "Accepts" --> E
    end

    subgraph "Evaluation Space"
        E -- "visited by" --> F["ExpressionSimplifier"]
        F -- "uses" --> G["EvaluationContext"]
    end
```
**Sources**: [src/Decompiler/Scanning/BlockWorkitem.cs:49-153](), [src/Decompiler/Evaluation/ExpressionSimplifier.cs:36-108]().

### Decompilation Pipeline Logic
This diagram maps the natural language phases of decompilation to the primary classes responsible for those phases.

```mermaid
graph LR
    subgraph "Phase 1: Loading"
        L["ElfLoader / ImageLoader"] -- "creates" --> P["Program"]
    end

    subgraph "Phase 2: Scanning"
        S["Scanner"] -- "uses" --> BW["BlockWorkitem"]
        BW -- "lifts to" --> RTL["RtlBlock"]
        PD["ProcedureDetector"] -- "identifies" --> PROC["Procedure"]
    end

    subgraph "Phase 3: Data Flow"
        DFA["DataFlowAnalysis"] -- "triggers" --> SSA["SsaTransform"]
        SSA -- "simplifies via" --> ES["ExpressionSimplifier"]
    end

    P --> S
    S --> PD
    PD --> DFA
```
**Sources**: [src/Decompiler/Scanning/Scanner.cs:56-128](), [src/Decompiler/Analysis/DataFlowAnalysis.cs:49-187](), [src/Decompiler/Scanning/ProcedureDetector.cs:42-101]().

---

## Terminology Reference Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ICFG** | Interprocedural Control Flow Graph; a graph representing the whole program's control flow. | `ScanResults.ICFG` [src/Decompiler/Scanning/ScanResults.cs]() |
| **ImageMap** | A mapping of binary file offsets to memory addresses. | `Program.ImageMap` [src/Decompiler/Scanning/Scanner.cs:73]() |
| **Rewriter** | Architecture-specific component that translates machine opcodes into RTL. | `IRewriterHost` [src/Decompiler/Scanning/Scanner.cs:56]() |
| **Trashed Register** | A register whose value is not guaranteed to be preserved across a function call according to an ABI. | `IPlatform.TrashedRegisters` [src/Core/Platform.cs:126]() |
| **Unifier** | A component used to solve type equations and perform type inference. | `Unifier` [src/Decompiler/Evaluation/ExpressionSimplifier.cs:70]() |
| **WorkItem** | A task in the scanner's priority queue, usually representing a block to be disassembled. | `WorkItem` [src/Decompiler/Scanning/BlockWorkitem.cs:49]() |

**Sources**: [src/Core/Platform.cs:1-185](), [src/Decompiler/Scanning/Scanner.cs:1-128](), [src/Decompiler/Analysis/SsaTransform.cs:1-170]().