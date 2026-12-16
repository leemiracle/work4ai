# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-frontends.yml](.github/workflows/build-frontends.yml)
- [.github/workflows/build-ilspy.yml](.github/workflows/build-ilspy.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/generate-bom.yml](.github/workflows/generate-bom.yml)
- [.github/workflows/lock.yml](.github/workflows/lock.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [ICSharpCode.Decompiler.TestRunner/ICSharpCode.Decompiler.TestRunner.csproj](ICSharpCode.Decompiler.TestRunner/ICSharpCode.Decompiler.TestRunner.csproj)
- [ICSharpCode.Decompiler.TestRunner/Program.cs](ICSharpCode.Decompiler.TestRunner/Program.cs)
- [ICSharpCode.Decompiler/Disassembler/DisassemblerHelpers.cs](ICSharpCode.Decompiler/Disassembler/DisassemblerHelpers.cs)
- [ICSharpCode.Decompiler/Disassembler/ILParser.cs](ICSharpCode.Decompiler/Disassembler/ILParser.cs)
- [ICSharpCode.Decompiler/Disassembler/ILStructure.cs](ICSharpCode.Decompiler/Disassembler/ILStructure.cs)
- [ICSharpCode.Decompiler/Disassembler/MethodBodyDisassembler.cs](ICSharpCode.Decompiler/Disassembler/MethodBodyDisassembler.cs)
- [ICSharpCode.Decompiler/Disassembler/OpCodeInfo.cs](ICSharpCode.Decompiler/Disassembler/OpCodeInfo.cs)
- [ICSharpCode.Decompiler/Disassembler/ReflectionDisassembler.cs](ICSharpCode.Decompiler/Disassembler/ReflectionDisassembler.cs)
- [ICSharpCode.Decompiler/Metadata/MetadataExtensions.cs](ICSharpCode.Decompiler/Metadata/MetadataExtensions.cs)
- [ICSharpCode.Decompiler/SRMExtensions.cs](ICSharpCode.Decompiler/SRMExtensions.cs)
- [ICSharpCode.Decompiler/TypeSystem/TypeProvider.cs](ICSharpCode.Decompiler/TypeSystem/TypeProvider.cs)
- [ILSpy/DecompilationOptions.cs](ILSpy/DecompilationOptions.cs)
- [ILSpy/ILSpy.csproj](ILSpy/ILSpy.csproj)
- [ILSpy/Languages/CSharpLanguage.cs](ILSpy/Languages/CSharpLanguage.cs)
- [ILSpy/Languages/ILLanguage.cs](ILSpy/Languages/ILLanguage.cs)
- [ILSpy/Languages/Language.cs](ILSpy/Languages/Language.cs)
- [README.md](README.md)
- [global.json](global.json)

</details>



ILSpy is the open-source, cross-platform .NET assembly browser and decompiler [README.md:3](). It is designed to convert compiled .NET assemblies back into readable C# source code [README.md:3](), while also providing a comprehensive metadata explorer [README.md:29]() and assembly analysis tools.

## Purpose and Scope

ILSpy serves as both a standalone application for browsing assemblies and a reusable library for decompilation [README.md:3-17](). The repository supports multiple frontends and integration points:

*   **Core Engine**: The `ICSharpCode.Decompiler` library handles the transformation of IL to C# [README.md:17]().
*   **Cross-Platform Desktop Application**: The primary Avalonia-based interface (`ILSpy`) for interactive assembly browsing, targeting .NET 10.0 [README.md:3](), [ILSpy/ILSpy.csproj:3-4]().
*   **Command Line Interface**: `ilspycmd` for automated and cross-platform decompilation tasks [README.md:15]().
*   **IDE Integration**: Extensions for Visual Studio and Visual Studio Code [README.md:13-14]().
*   **Automation**: PowerShell cmdlets for scripting decompilation workflows [README.md:18]().

Sources:
- [README.md:3-18]()
- [ILSpy/ILSpy.csproj:3-4]()

## High-Level Architecture

The architecture separates low-level metadata reading and IL transformation from high-level UI presentation and workspace management.

```mermaid
graph TD
    subgraph "Presentation Layer"
        MW["MainWindow"]
        DTV["DecompilerTextView"]
        ATV["AssemblyTreeView"]
    end

    subgraph "Application Logic"
        ILSpyX["ICSharpCode.ILSpyX"]
        CSharpLang["CSharpLanguage"]
    end

    subgraph "Decompilation Engine"
        Engine["ICSharpCode.Decompiler"]
        CSharpDec["CSharpDecompiler"]
        TypeSys["DecompilerTypeSystem"]
    end

    subgraph "Metadata & PE Layer"
        SRM["System.Reflection.Metadata"]
        PE["UniversalAssemblyResolver"]
    end

    MW --> DTV
    MW --> ATV
    DTV --> CSharpLang
    ATV --> ILSpyX
    CSharpLang --> CSharpDec
    CSharpDec --> Engine
    Engine --> TypeSys
    TypeSys --> SRM
    SRM --> PE
```
*Figure 1: High-level architecture mapping ILSpy frontends to core decompiler subsystems.*

Sources:
- [ILSpy/ILSpy.csproj:79-102]()
- [ILSpy/Languages/CSharpLanguage.cs:53-56]()

## Key Components

### 1. ICSharpCode.Decompiler (The Engine)
The core library responsible for the decompilation pipeline. It reads IL instructions, transforms them into an intermediate representation (`ILAst`), applies optimization and high-level pattern matching passes, and generates target language syntax (such as C# AST) [README.md:17]().
*   For details, see [Decompilation Engine](#2).

### 2. ICSharpCode.ILSpyX (Cross-Platform Logic)
A platform-agnostic library containing shared logic between the desktop UI, the command-line tool, and other integration frontends [README.md:15,17](). It handles assembly loading, search strategies, and base assembly list management [ILSpy/ILSpy.csproj:128]().
*   For details, see [Repository Structure and Key Projects](#1.2).

### 3. ILSpy (Cross-Platform Frontend)
The Avalonia-based desktop application providing the graphical user interface [README.md:3](). It uses `AvaloniaEdit` for syntax-highlighted code rendering [ILSpy/ILSpy.csproj:93](), `Dock.Avalonia` for workspace docking [ILSpy/ILSpy.csproj:96](), and integrates language plugins like `CSharpLanguage` [ILSpy/Languages/CSharpLanguage.cs:53-56]() for syntax formatting.
*   For details, see [User Interface](#4).

### 4. Assembly Handling and Resolution
ILSpy uses metadata-level abstractions over `System.Reflection.Metadata` to locate dependencies, traverse Portable Executable (PE) structures, and construct type systems across different .NET runtime environments [README.md:25-29]().
*   For details, see [Assembly Handling](#5).

Sources:
- [README.md:3-29]()
- [ILSpy/ILSpy.csproj:79-128]()
- [ILSpy/Languages/CSharpLanguage.cs:53-56]()

## System Flow: From IL to C#

The following diagram bridges the natural language conceptual flow to the concrete classes and entities executing the decompilation pipeline:

```mermaid
graph LR
    subgraph "Input Metadata"
        MD["MetadataFile"]
    end

    subgraph "IL Pipeline"
        IR["ILReader"]
        TR["IILTransform"]
        INL["ILInlining"]
    end

    subgraph "C# Generation"
        SB["StatementBuilder"]
        EB["ExpressionBuilder"]
        OV["CSharpOutputVisitor"]
    end

    MD --> IR
    IR --> TR
    TR --> INL
    INL --> SB
    SB --> EB
    EB --> OV
```
*Figure 2: Decompilation pipeline flow from raw assembly metadata through intermediate representation transforms to C# output visitors.*

Sources:
- [README.md:17-24]()
- [ILSpy/Languages/CSharpLanguage.cs:29-37]()

## Next Steps

To dive deeper into specific areas of the codebase, refer to the following child pages:

*   **[Getting Started](#1.1)**: Environment setup, solution configuration (`ILSpy.slnx`, `ILSpy.Desktop.slnf`, `ILSpy.XPlat.slnf`), SDK requirements, and local execution [README.md:42-76]().
*   **[Repository Structure and Key Projects](#1.2)**: Detailed breakdown of the solution layout, including `ICSharpCode.Decompiler`, `ICSharpCode.ILSpyX`, the Avalonia frontend, command-line tools, source generators, and add-ins [README.md:10-18]().

Sources:
- [README.md:42-76]()
- [.github/workflows/build-ilspy.yml:84-96]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-frontends.yml](.github/workflows/build-frontends.yml)
- [.github/workflows/build-ilspy.yml](.github/workflows/build-ilspy.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/generate-bom.yml](.github/workflows/generate-bom.yml)
- [.github/workflows/lock.yml](.github/workflows/lock.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [BuildTools/pre-commit](BuildTools/pre-commit)
- [ICSharpCode.Decompiler.AotTest/ICSharpCode.Decompiler.AotTest.csproj](ICSharpCode.Decompiler.AotTest/ICSharpCode.Decompiler.AotTest.csproj)
- [ICSharpCode.Decompiler.AotTest/Program.cs](ICSharpCode.Decompiler.AotTest/Program.cs)
- [ICSharpCode.Decompiler.AotTest/README.md](ICSharpCode.Decompiler.AotTest/README.md)
- [ICSharpCode.Decompiler.TestRunner/ICSharpCode.Decompiler.TestRunner.csproj](ICSharpCode.Decompiler.TestRunner/ICSharpCode.Decompiler.TestRunner.csproj)
- [ICSharpCode.Decompiler.TestRunner/Program.cs](ICSharpCode.Decompiler.TestRunner/Program.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/TypeAnalysisTests.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/TypeAnalysisTests.cs)
- [ILSpy.Tests.Windows/Pdb/NativePdbDumperTests.cs](ILSpy.Tests.Windows/Pdb/NativePdbDumperTests.cs)
- [ILSpy.Tests/ResetAppStateAttribute.cs](ILSpy.Tests/ResetAppStateAttribute.cs)
- [ILSpy.Tests/TestApp.axaml.cs](ILSpy.Tests/TestApp.axaml.cs)
- [ILSpy.Tests/TestSettingsFile.cs](ILSpy.Tests/TestSettingsFile.cs)
- [ILSpy.Tests/Updates/UpdatePanelViewModelTests.cs](ILSpy.Tests/Updates/UpdatePanelViewModelTests.cs)
- [ILSpy/Updates/UpdateService.cs](ILSpy/Updates/UpdateService.cs)
- [ILSpy/ViewModels/UpdatePanelViewModel.cs](ILSpy/ViewModels/UpdatePanelViewModel.cs)
- [ILSpy/Views/UpdatePanel.axaml](ILSpy/Views/UpdatePanel.axaml)
- [ILSpy/Views/UpdatePanel.axaml.cs](ILSpy/Views/UpdatePanel.axaml.cs)
- [README.md](README.md)
- [build.ps1](build.ps1)
- [clean.ps1](clean.ps1)
- [global.json](global.json)
- [publishlocaldev.ps1](publishlocaldev.ps1)
- [restore.ps1](restore.ps1)
- [runuitests.ps1](runuitests.ps1)
- [updatedeps.ps1](updatedeps.ps1)

</details>



This page provides technical instructions for setting up the development environment, building the solution, and running ILSpy from source. ILSpy is a .NET assembly browser and decompiler targeting **.NET 10.0** [.github/workflows/build-ilspy.yml:153-153]().

## Environment Prerequisites

To build and develop ILSpy, the following components are required:

### 1. .NET SDK & global.json
The repository is pinned to a specific .NET SDK version via `global.json` to ensure build reproducibility.
*   **SDK Version:** `11.0.0` [global.json:3-3]()
*   **Roll Forward:** `major` [global.json:4-4]()
*   **Allow Prerelease:** `true` [global.json:5-5]()

While the application targets `net10.0`, the build and test environment requires the **.NET 11.0 SDK** [README.md:64-64](), [.github/workflows/build-ilspy.yml:13-13]().

### 2. Visual Studio Requirements (Windows)
*   **Version:** Visual Studio 2022 (v17.x) or Visual Studio 2026 (v18.0) [README.md:49-50]().
*   **Workloads:**
    *   **.NET Desktop Development:** Includes .NET Framework 4.8 SDK, .NET Framework 4.7.2 targeting pack, and .NET 10.0 SDK [README.md:50-50]().
    *   **.Visual Studio extension development:** Required for `ILSpy.VSExtensions.slnx` [README.md:51-51]().
    *   **MSVC v143 C++ Build Tools:** Optional; used by `editbin.exe` to increase the stack size of `ILSpy.exe` from 1MB to 16MB to handle deep recursion during decompilation [README.md:52-53]().

### 3. PowerShell
*   Windows PowerShell 5.0+ or PowerShell 7+ is required for build scripts like `publish.ps1` and `BuildTools/ghactions-install.ps1` [README.md:46-46](), [.github/workflows/build-ilspy.yml:81-81]().

**Sources:** [global.json:1-10](), [README.md:45-66](), [.github/workflows/build-ilspy.yml:12-14]()

---

## Initial Setup

1.  **Clone the Repository:**
    ```bash
    git clone https://github.com/icsharpcode/ILSpy.git
    ```
2.  **Initialize Submodules:**
    The `ILSpy-Tests` submodule is required for the unit test suite [README.md:48-48]().
    ```bash
    git submodule update --init --recursive
    ```
3.  **Install Pre-commit Hook:**
    To maintain code style, copy or symlink the pre-commit script to your local git configuration [BuildTools/pre-commit:3-5]().
    *   **Implementation:** The script `BuildTools/pre-commit` automates the installation of `dotnet-format` version `10.0.100-rtm.25531.102` and runs a whitespace check before commits [BuildTools/pre-commit:9-46]().
    *   **Note:** The build server enforces this via `dotnet-format whitespace --verify-no-changes` [.github/workflows/build-ilspy.yml:97-98]().

**Sources:** [README.md:48-48](), [BuildTools/pre-commit:1-46](), [.github/workflows/build-ilspy.yml:97-98]()

---

## Solution Structure and Filters

ILSpy uses **Solution Files (.slnx)** and **Solution Filters (.slnf)** to allow developers to load only the projects relevant to their current task, reducing IDE overhead and memory usage.

| Filter File | Purpose | Key Projects Included |
| :--- | :--- | :--- |
| `ILSpy.slnx` | Full solution | All projects including core, UI, and tests [.github/workflows/build-ilspy.yml:86-86]() |
| `ILSpy.Desktop.slnf` | Desktop UI | Cross-platform Avalonia UI and its tests [README.md:59-59]() |
| `ILSpy.XPlat.slnf` | Cross-platform tools | CLI (`ilspycmd`) and PowerShell cmdlets [.github/workflows/build-frontends.yml:38-38]() |
| `ILSpy.VSExtensions.slnx` | Visual Studio Extension | `ILSpy.AddIn` for VS 2022/2026 [README.md:61-61]() |

**Sources:** [README.md:59-62](), [.github/workflows/build-ilspy.yml:86-86](), [.github/workflows/build-frontends.yml:38-44]()

---

## Building the Codebase

### Using Visual Studio
1. Open `ILSpy.slnx`.
2. NuGet packages will restore automatically [README.md:55-55]().
3. Set the `ILSpy` project as the Startup Project [README.md:56-56]().
4. Press `F5` to build and run [README.md:56-56]().

### Using Command Line (CLI)
For cross-platform builds or automated environments, use the `dotnet` CLI:
```bash
# Restore and Build the cross-platform tools
dotnet restore ILSpy.XPlat.slnf
dotnet build ILSpy.XPlat.slnf -c Release
```
For the full desktop application on Windows:
```bash
dotnet build ILSpy.slnx -c Release
```

### Versioning Implementation
The build process generates versioning information dynamically. During CI, `BuildTools/ghactions-install.ps1` is used to set environment variables [.github/workflows/build-ilspy.yml:81-82](). The version is also tracked in a `VERSION` file [.github/workflows/build-frontends.yml:52-52]().

**Sources:** [README.md:73-75](), [.github/workflows/build-ilspy.yml:81-95](), [.github/workflows/build-frontends.yml:38-44]()

---

## Development Workflow

### Running Tests
Tests can be executed via the Visual Studio Test Explorer or the CLI:
```bash
dotnet test ILSpy.slnx --configuration Debug
```
The CI pipeline executes tests and uploads `.trx` results and test cases on failure [.github/workflows/build-ilspy.yml:100-120]().

### Build Pipeline Visualized
The following diagram illustrates the relationship between the build tools, solution filters, and the resulting artifacts, linking external configuration inputs to code execution paths.

Title: ILSpy Build and Execution Flow
```mermaid
graph TD
    subgraph "InputSpace"
        globalJson["global.json"] --> dotnetCLI["dotnet CLI"]
        sourceCode["ILSpy.slnx"] --> solutionFilters["Solution Filters"]
        preCommit["BuildTools/pre-commit"] --> gitHooks["Git Hooks"]
    end

    subgraph "BuildEntitySpace"
        dotnetCLI --> dotnetRestore["dotnet restore"]
        dotnetRestore --> dotnetBuild["dotnet build"]
        dotnetBuild --> dotnetTest["dotnet test"]
    end

    subgraph "OutputArtifacts"
        dotnetBuild --> avaloniaUI["ILSpy/ILSpy.csproj"]
        dotnetBuild --> cliTool["ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj"]
        dotnetBuild --> vsExtension["ILSpy.AddIn/ILSpy.AddIn.VS2022.csproj"]
    end

    subgraph "SolutionFilters"
        solutionFilters --> slnFull["ILSpy.slnx"]
        solutionFilters --> slnfXPlat["ILSpy.XPlat.slnf"]
    end

    slnFull --> dotnetRestore
    slnfXPlat --> dotnetRestore
```
**Sources:** [global.json:1-10](), [.github/workflows/build-ilspy.yml:86-176](), [BuildTools/pre-commit:1-46]()

### Repository Component Interaction
This diagram maps the high-level system architecture to specific project entities and dependencies within the solution.

Title: Component Dependency Mapping
```mermaid
graph LR
    subgraph "Frontends"
        ilsPyProj["ILSpy.csproj"]
        ilspyCmdProj["ICSharpCode.ILSpyCmd.csproj"]
        vsExtProj["ILSpy.AddIn.VS2022.csproj"]
    end

    subgraph "LogicLayers"
        ilsPyXProj["ICSharpCode.ILSpyX.csproj"]
        bamlProj["ICSharpCode.BamlDecompiler.csproj"]
    end

    subgraph "CoreEngine"
        decompilerProj["ICSharpCode.Decompiler.csproj"]
    end

    ilsPyProj --> ilsPyXProj
    ilsPyProj --> bamlProj
    ilspyCmdProj --> decompilerProj
    vsExtProj --> decompilerProj
    ilsPyXProj --> decompilerProj
    bamlProj --> decompilerProj
```
**Sources:** [.github/workflows/build-ilspy.yml:163-165](), [README.md:10-20]()

---

# Page: Repository Structure and Key Projects

# Repository Structure and Key Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.BamlDecompiler/ICSharpCode.BamlDecompiler.csproj](ICSharpCode.BamlDecompiler/ICSharpCode.BamlDecompiler.csproj)
- [ICSharpCode.Decompiler.Generators/DecompilerSyntaxTreeGenerator.cs](ICSharpCode.Decompiler.Generators/DecompilerSyntaxTreeGenerator.cs)
- [ICSharpCode.Decompiler.Tests/SingleFileBundleTests.cs](ICSharpCode.Decompiler.Tests/SingleFileBundleTests.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/AstNode.cs](ICSharpCode.Decompiler/CSharp/Syntax/AstNode.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/AstNodeCollection.cs](ICSharpCode.Decompiler/CSharp/Syntax/AstNodeCollection.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/CSharpSlotInfo.cs](ICSharpCode.Decompiler/CSharp/Syntax/CSharpSlotInfo.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Statements/VariableDeclarationStatement.cs](ICSharpCode.Decompiler/CSharp/Syntax/Statements/VariableDeclarationStatement.cs)
- [ICSharpCode.Decompiler/Metadata/Resource.cs](ICSharpCode.Decompiler/Metadata/Resource.cs)
- [ICSharpCode.Decompiler/Properties/AssemblyInfo.cs](ICSharpCode.Decompiler/Properties/AssemblyInfo.cs)
- [ICSharpCode.Decompiler/Properties/DecompilerVersionInfo.template.cs](ICSharpCode.Decompiler/Properties/DecompilerVersionInfo.template.cs)
- [ICSharpCode.Decompiler/SingleFileBundle.cs](ICSharpCode.Decompiler/SingleFileBundle.cs)
- [ICSharpCode.Decompiler/Util/DecompilerAssert.cs](ICSharpCode.Decompiler/Util/DecompilerAssert.cs)
- [ICSharpCode.ILSpyCmd.Tests/DotNetToolUpdateCheckerTests.cs](ICSharpCode.ILSpyCmd.Tests/DotNetToolUpdateCheckerTests.cs)
- [ICSharpCode.ILSpyCmd/DotNetToolUpdateChecker.cs](ICSharpCode.ILSpyCmd/DotNetToolUpdateChecker.cs)
- [ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj](ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj)
- [ICSharpCode.ILSpyX/AssemblyListSnapshot.cs](ICSharpCode.ILSpyX/AssemblyListSnapshot.cs)
- [ICSharpCode.ILSpyX/ICSharpCode.ILSpyX.csproj](ICSharpCode.ILSpyX/ICSharpCode.ILSpyX.csproj)
- [ICSharpCode.ILSpyX/LoadedPackage.cs](ICSharpCode.ILSpyX/LoadedPackage.cs)
- [ILSpy.Tests/LoadedPackageBundleTests.cs](ILSpy.Tests/LoadedPackageBundleTests.cs)
- [ILSpy/Properties/AssemblyInfo.cs](ILSpy/Properties/AssemblyInfo.cs)
- [ILSpy/TreeNodes/PackageFolderTreeNode.cs](ILSpy/TreeNodes/PackageFolderTreeNode.cs)

</details>



This page describes the organizational layout of the ILSpy repository, detailing the functional roles of major projects, their project file configurations, and the dependency graph that connects them. The repository separates the core decompilation engine from platform-specific frontends (Avalonia UI, CLI tool, Visual Studio extension) and specialized format handlers (BAML, ReadyToRun).

## Architectural Overview and Core Dependency Flow

The ILSpy architecture follows a layered dependency model. Core decompilation and syntactic transformations are implemented in `ICSharpCode.Decompiler`, which relies exclusively on foundational metadata libraries like `System.Reflection.Metadata` and `Mono.Cecil`. Frontends and specialized format handlers consume the core engine directly or via the cross-platform platform library `ICSharpCode.ILSpyX`.

**ILSpy Project Dependencies**
```mermaid
graph TD
    subgraph Frontends["Frontends & Integration"]
        ILSpy["ILSpy (Avalonia Frontend)"]
        ILSpyCmd["ICSharpCode.ILSpyCmd"]
        VSAddIn["ILSpy.AddIn"]
    end

    subgraph LogicLayer["Logic & Platform Layer"]
        ILSpyX["ICSharpCode.ILSpyX"]
    end

    subgraph Specialized["Specialized Format Plugins"]
        BamlCore["ICSharpCode.BamlDecompiler"]
        R2RPlug["ILSpy.ReadyToRun"]
    end

    subgraph Core["Core Engine"]
        Decompiler["ICSharpCode.Decompiler"]
        Generators["ICSharpCode.Decompiler.Generators"]
    end

    ILSpy --> ILSpyX
    ILSpy --> Decompiler
    ILSpy --> BamlCore
    
    ILSpyCmd --> ILSpyX [ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj:95]()
    ILSpyCmd --> Decompiler [ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj:96]()
    ILSpyCmd --> BamlCore [ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj:97]()
    
    ILSpyX --> Decompiler [ICSharpCode.ILSpyX/ICSharpCode.ILSpyX.csproj:109]()
    BamlCore --> Decompiler [ICSharpCode.BamlDecompiler/ICSharpCode.BamlDecompiler.csproj:76]()
    
    Decompiler -. "Augmented by" .-> Generators [ICSharpCode.Decompiler.Generators/DecompilerSyntaxTreeGenerator.cs:30]()
```

**Sources:**
- [ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj:95-98]()
- [ICSharpCode.ILSpyX/ICSharpCode.ILSpyX.csproj:109-110]()
- [ICSharpCode.BamlDecompiler/ICSharpCode.BamlDecompiler.csproj:76-77]()
- [ICSharpCode.Decompiler.Generators/DecompilerSyntaxTreeGenerator.cs:30-32]()

---

## Key Projects

### 1. ICSharpCode.Decompiler (Core Engine)
The central engine of the repository responsible for reading metadata, transforming low-level IL into ILAst, optimizing control and data flow, and generating C# syntax trees.
- **Role:** Exposes APIs for type system analysis, instruction decoding, transforms, and source code output generation.
- **Key Classes:** `AstNode` functions as the abstract base class for all C# AST nodes, integrating annotation channels (`AbstractAnnotatable`) and local trivia management via `NodeTrivia` [ICSharpCode.Decompiler/CSharp/Syntax/AstNode.cs:42-82]().

**Sources:**
- [ICSharpCode.Decompiler/CSharp/Syntax/AstNode.cs:42-82]()

### 2. ICSharpCode.Decompiler.Generators (Source Generators)
A Roslyn incremental source generator project that reduces boilerplate in the core engine's AST implementation and configuration subsystems.
- **Implementation:** `DecompilerSyntaxTreeGenerator` inspects classes marked with `[DecompilerAstNode]` to automatically generate pattern-matching logic, visitor dispatchers (`DoMatch`), and typed child slot collections [ICSharpCode.Decompiler.Generators/DecompilerSyntaxTreeGenerator.cs:30-76](). It validates slot invariants to ensure each slot kind maps to a single child element type [ICSharpCode.Decompiler.Generators/DecompilerSyntaxTreeGenerator.cs:39-45]().

**Sources:**
- [ICSharpCode.Decompiler.Generators/DecompilerSyntaxTreeGenerator.cs:30-46]()

### 3. ICSharpCode.ILSpyX (Cross-Platform Logic Layer)
A shared cross-platform library encapsulating UI-agnostic logic, assembly list models, packaging support, instrumentation, and search strategies.
- **Package and Bundle Handling:** Implements container abstractions such as `LoadedPackage` and `SingleFileBundle` to inspect zip archives and single-file executable bundles [ICSharpCode.ILSpyX/LoadedPackage.cs:37-64](), [ICSharpCode.Decompiler/SingleFileBundle.cs:18-36]().
- **Instrumentation:** Exposes event tracing facilities via `ILSpyXEventSource` for tracking package extraction and assembly loading [ICSharpCode.ILSpyX/LoadedPackage.cs:110]().

**Sources:**
- [ICSharpCode.ILSpyX/LoadedPackage.cs:37-64]()
- [ICSharpCode.Decompiler/SingleFileBundle.cs:18-36]()

### 4. ILSpy (Avalonia Frontend)
The cross-platform desktop frontend providing the visual assembly browser, tree view, and text display.
- **Configuration:** Targets net10.0 with server garbage collection enabled via project properties (`<ServerGarbageCollection>true</ServerGarbageCollection>`) to maintain UI responsiveness during intensive tree construction and decompilation passes.
- **Tree Node Hierarchy:** Utilizes specialized tree nodes like `PackageFolderTreeNode` to recursively expand zip entries and single-file bundle folders into manageable assembly and resource elements [ILSpy/TreeNodes/PackageFolderTreeNode.cs:37-48]().

**Sources:**
- [ILSpy/TreeNodes/PackageFolderTreeNode.cs:37-48]()

### 5. ICSharpCode.ILSpyCmd (CLI Tool)
A command-line interface distributed as a .NET tool (`ilspycmd`) providing headless decompilation, project generation, and update checks [ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj:9-17]().
- **Implementation:** Uses `McMaster.Extensions.CommandLineUtils` for argument parsing and integrates `DotNetToolUpdateChecker` to query NuGet flat containers (`https://api.nuget.org/v3-flatcontainer/{0}/index.json`) for available updates [ICSharpCode.ILSpyCmd/DotNetToolUpdateChecker.cs:32-54]().
- **Packaging:** Configured to support Native AOT publishing across runtimes (`win-x64`, `linux-x64`) with symbol stripping enabled [ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj:53-65]().

**Sources:**
- [ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj:9-76]()
- [ICSharpCode.ILSpyCmd/DotNetToolUpdateChecker.cs:32-54]()

### 6. Specialized Format Handlers and Integrations
- **ICSharpCode.BamlDecompiler:** Provides core routines for reading binary XAML (BAML) streams and translating them back into standard XAML markup. Compiled as a strong-named assembly sharing the decompiler's key [ICSharpCode.BamlDecompiler/ICSharpCode.BamlDecompiler.csproj:8-25]().
- **ILSpy.ReadyToRun:** Extends decompilation capabilities to parse and disassemble ReadyToRun (R2R) native compilation headers and compiled methods.
- **Visual Studio Add-In:** A VSIX package integrating ILSpy inspection commands directly into the Visual Studio IDE context menus and tool windows.

**Sources:**
- [ICSharpCode.BamlDecompiler/ICSharpCode.BamlDecompiler.csproj:8-25]()

---

## Data Flow: Package and Bundle Loading Architecture

The following diagram bridges natural language concepts (such as opening zip archives or single-file bundles in the UI/CLI) to the concrete classes and methods responsible for executing them.

**Package Loading Entity Flow**
```mermaid
graph LR
    subgraph Package_Space["Container Handling"]
        Bundle["SingleFileBundle.cs"]
        Pkg["LoadedPackage.cs"]
        Node["PackageFolderTreeNode.cs"]
    end

    subgraph Resolution["Execution & Inspection"]
        IsBnd["SingleFileBundle.IsBundle()"]
        RdManifest["SingleFileBundle.ReadManifest()"]
        FromZip["LoadedPackage.FromZipFile()"]
        LoadChild["PackageFolderTreeNode.LoadChildrenForFolder()"]
    end

    Bundle -- "validates" --> IsBnd [ICSharpCode.Decompiler/SingleFileBundle.cs:23]()
    Bundle -- "parses" --> RdManifest [ICSharpCode.Decompiler/SingleFileBundle.cs:125]()
    Pkg -- "reads archive" --> FromZip [ICSharpCode.ILSpyX/LoadedPackage.cs:104]()
    Node -- "traverses" --> LoadChild [ILSpy/TreeNodes/PackageFolderTreeNode.cs:72]()
```

**Sources:**
- [ICSharpCode.Decompiler/SingleFileBundle.cs:23-125]()
- [ICSharpCode.ILSpyX/LoadedPackage.cs:104-112]()
- [ILSpy/TreeNodes/PackageFolderTreeNode.cs:72-100]()

---

## Build and Versioning System

The repository manages cross-project dependencies and version synchronization via centralized build metadata.

- **Centralized Package Management:** All external NuGet references and framework versions are locked repo-wide via `Directory.Packages.props`.
- **Version Injection Templates:** Version numbers and build metadata are populated at build time using template files such as `DecompilerVersionInfo.template.cs`, which defines constants for `Major`, `Minor`, `Build`, and `Revision` [ICSharpCode.Decompiler/Properties/DecompilerVersionInfo.template.cs:1-13]().

**Sources:**
- [ICSharpCode.Decompiler/Properties/DecompilerVersionInfo.template.cs:1-13]()

---

# Page: Decompilation Engine

# Decompilation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs](ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs)
- [ICSharpCode.Decompiler/CSharp/CallBuilder.cs](ICSharpCode.Decompiler/CSharp/CallBuilder.cs)
- [ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs](ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs)
- [ICSharpCode.Decompiler/CSharp/StatementBuilder.cs](ICSharpCode.Decompiler/CSharp/StatementBuilder.cs)
- [ICSharpCode.Decompiler/CSharp/TranslatedExpression.cs](ICSharpCode.Decompiler/CSharp/TranslatedExpression.cs)
- [ICSharpCode.Decompiler/ICSharpCode.Decompiler.csproj](ICSharpCode.Decompiler/ICSharpCode.Decompiler.csproj)
- [ICSharpCode.Decompiler/IL/BlockBuilder.cs](ICSharpCode.Decompiler/IL/BlockBuilder.cs)
- [ICSharpCode.Decompiler/IL/ILReader.cs](ICSharpCode.Decompiler/IL/ILReader.cs)
- [ICSharpCode.Decompiler/IL/Instructions.cs](ICSharpCode.Decompiler/IL/Instructions.cs)
- [ICSharpCode.Decompiler/IL/Instructions.tt](ICSharpCode.Decompiler/IL/Instructions.tt)
- [ICSharpCode.Decompiler/IL/Instructions/Block.cs](ICSharpCode.Decompiler/IL/Instructions/Block.cs)
- [ICSharpCode.Decompiler/IL/Instructions/BlockContainer.cs](ICSharpCode.Decompiler/IL/Instructions/BlockContainer.cs)
- [ICSharpCode.Decompiler/IL/Instructions/CallInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/CallInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/ILFunction.cs](ICSharpCode.Decompiler/IL/Instructions/ILFunction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/ILInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/ILInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/IfInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/IfInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/InstructionCollection.cs](ICSharpCode.Decompiler/IL/Instructions/InstructionCollection.cs)
- [ICSharpCode.Decompiler/IL/Instructions/SimpleInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/SimpleInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/SwitchInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/SwitchInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/TryInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/TryInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/UnaryInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/UnaryInstruction.cs)
- [ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs](ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs)
- [ICSharpCode.Decompiler/IL/Transforms/ExpressionTransforms.cs](ICSharpCode.Decompiler/IL/Transforms/ExpressionTransforms.cs)
- [ICSharpCode.Decompiler/IL/Transforms/ILInlining.cs](ICSharpCode.Decompiler/IL/Transforms/ILInlining.cs)

</details>



The Decompilation Engine is the core component of ILSpy responsible for transforming .NET assemblies' IL (Intermediate Language) code into human-readable C# source code. This document provides a high-level overview of the architecture and inner workings of the decompilation pipeline, linking to child pages for each major stage.

## High-Level Architecture

The decompilation engine follows a multi-stage pipeline that progressively transforms IL bytecode into higher-level representations until it produces readable C# source code.

Title: Decompilation Pipeline Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["IL Bytecode"]
        Output["C# Source Text"]
    end

    subgraph "Code Entity Space [ICSharpCode.Decompiler]"
        Input --> Reader["ILReader [IL/ILReader.cs]"]
        Reader --> ILAst["ILInstruction Tree [IL/Instructions.cs]"]
        ILAst --> ILTransforms["IILTransform Pipeline [CSharp/CSharpDecompiler.cs]"]
        
        ILTransforms --> StatBuilder["StatementBuilder [CSharp/StatementBuilder.cs]"]
        ILTransforms --> ExprBuilder["ExpressionBuilder [CSharp/ExpressionBuilder.cs]"]
        
        StatBuilder --> CSharpAst["SyntaxTree [CSharp/Syntax]"]
        ExprBuilder --> CSharpAst
        
        CSharpAst --> OutputVisitor["CSharpOutputVisitor [CSharp/OutputVisitor]"]
        OutputVisitor --> Output
    end

    Settings["DecompilerSettings [DecompilerSettings.cs]"] -.-> ILTransforms
    Settings -.-> ExprBuilder
    Settings -.-> OutputVisitor
```

Sources: [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:62-108](), [ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs:76-114](), [ICSharpCode.Decompiler/CSharp/StatementBuilder.cs:38-77](), [ICSharpCode.Decompiler/DecompilerSettings.cs:30-31]()

---

## 2.1. ILAst Generation

The decompilation pipeline begins when `ILReader` reads raw IL bytecodes from metadata and converts them into structured `ILInstruction` trees. During this phase, evaluation stack operations are converted into explicit variables (`ILVariable`), and control flow is grouped into `Block` and `BlockContainer` structures.

For details, see [ILAst Generation](#2.1).

Sources: [ICSharpCode.Decompiler/IL/ILReader.cs:46-168](), [ICSharpCode.Decompiler/IL/Instructions.cs:33-146]()

---

## 2.2. C# AST Generation

Once the ILAst has undergone optimization and simplification transforms, `StatementBuilder` and `ExpressionBuilder` translate the instructions into a C# Abstract Syntax Tree (AST). The `CallBuilder` assists in mapping method calls, constructor invocations, and argument lists to their C# equivalents, which are subsequently serialized by `CSharpOutputVisitor`.

For details, see [C# AST Generation](#2.2).

Sources: [ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs:76-114](), [ICSharpCode.Decompiler/CSharp/StatementBuilder.cs:38-77](), [ICSharpCode.Decompiler/CSharp/CallBuilder.cs:40-210]()

---

## 2.3. Decompiler Settings

Configurable decompilation behavior is managed globally via `DecompilerSettings`. Settings control language versions, feature toggles (such as pattern matching or nullable annotations), and formatting preferences. These settings dynamically influence both the active transform pipeline and the ast builders.

For details, see [Decompiler Settings](#2.3).

Sources: [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:67](), [ICSharpCode.Decompiler/DecompilerSettings.cs:30-183]()

---

## 2.4. Semantic Resolution and Flow Analysis

Semantic resolution and data flow analysis underpin expression translation and type inference. Components such as `CSharpResolver`, `TypeInference`, and `OverloadResolution` ensure correct types and member references are bound, while flow analysis visitors compute definite assignment, reaching definitions, and data dependencies.

For details, see [Semantic Resolution and Flow Analysis](#2.4).

Sources: [ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs:76-114]()

---

## Key Code Entities

| Class | Role | Location |
|-------|------|----------|
| `CSharpDecompiler` | Main entry point for the C# decompilation engine and pipeline orchestrator. | [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:62]() |
| `ILReader` | Converts metadata method bodies into `ILInstruction` trees. | [ICSharpCode.Decompiler/IL/ILReader.cs:46]() |
| `ExpressionBuilder` | Visitor that translates `ILInstruction` to C# `TranslatedExpression`. | [ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs:76]() |
| `StatementBuilder` | Visitor that translates `ILInstruction` to C# `Statement`. | [ICSharpCode.Decompiler/CSharp/StatementBuilder.cs:38]() |
| `CallBuilder` | Specialized logic for reconstructing C# method calls and constructor invocations. | [ICSharpCode.Decompiler/CSharp/CallBuilder.cs:40]() |
| `DecompilerSettings` | Configuration container controlling language features and output options. | [ICSharpCode.Decompiler/DecompilerSettings.cs:30]() |

Sources: [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:62-70](), [ICSharpCode.Decompiler/IL/ILReader.cs:46-50](), [ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs:76-91](), [ICSharpCode.Decompiler/CSharp/StatementBuilder.cs:38-55](), [ICSharpCode.Decompiler/CSharp/CallBuilder.cs:40-45](), [ICSharpCode.Decompiler/DecompilerSettings.cs:30-35]()

---

# Page: ILAst Generation

# ILAst Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs](ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs)
- [ICSharpCode.Decompiler/CSharp/CallBuilder.cs](ICSharpCode.Decompiler/CSharp/CallBuilder.cs)
- [ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs](ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs)
- [ICSharpCode.Decompiler/CSharp/StatementBuilder.cs](ICSharpCode.Decompiler/CSharp/StatementBuilder.cs)
- [ICSharpCode.Decompiler/CSharp/TranslatedExpression.cs](ICSharpCode.Decompiler/CSharp/TranslatedExpression.cs)
- [ICSharpCode.Decompiler/Disassembler/DisassemblerSignatureTypeProvider.cs](ICSharpCode.Decompiler/Disassembler/DisassemblerSignatureTypeProvider.cs)
- [ICSharpCode.Decompiler/ICSharpCode.Decompiler.csproj](ICSharpCode.Decompiler/ICSharpCode.Decompiler.csproj)
- [ICSharpCode.Decompiler/IL/BlockBuilder.cs](ICSharpCode.Decompiler/IL/BlockBuilder.cs)
- [ICSharpCode.Decompiler/IL/ILReader.cs](ICSharpCode.Decompiler/IL/ILReader.cs)
- [ICSharpCode.Decompiler/IL/InstructionOutputExtensions.cs](ICSharpCode.Decompiler/IL/InstructionOutputExtensions.cs)
- [ICSharpCode.Decompiler/IL/Instructions.cs](ICSharpCode.Decompiler/IL/Instructions.cs)
- [ICSharpCode.Decompiler/IL/Instructions.tt](ICSharpCode.Decompiler/IL/Instructions.tt)
- [ICSharpCode.Decompiler/IL/Instructions/Block.cs](ICSharpCode.Decompiler/IL/Instructions/Block.cs)
- [ICSharpCode.Decompiler/IL/Instructions/BlockContainer.cs](ICSharpCode.Decompiler/IL/Instructions/BlockContainer.cs)
- [ICSharpCode.Decompiler/IL/Instructions/Branch.cs](ICSharpCode.Decompiler/IL/Instructions/Branch.cs)
- [ICSharpCode.Decompiler/IL/Instructions/CallInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/CallInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/ILFunction.cs](ICSharpCode.Decompiler/IL/Instructions/ILFunction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/ILInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/ILInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/IfInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/IfInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/InstructionCollection.cs](ICSharpCode.Decompiler/IL/Instructions/InstructionCollection.cs)
- [ICSharpCode.Decompiler/IL/Instructions/Leave.cs](ICSharpCode.Decompiler/IL/Instructions/Leave.cs)
- [ICSharpCode.Decompiler/IL/Instructions/SimpleInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/SimpleInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/SwitchInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/SwitchInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/TryInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/TryInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/UnaryInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/UnaryInstruction.cs)
- [ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs](ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs)
- [ICSharpCode.Decompiler/IL/Transforms/ExpressionTransforms.cs](ICSharpCode.Decompiler/IL/Transforms/ExpressionTransforms.cs)
- [ICSharpCode.Decompiler/IL/Transforms/ILInlining.cs](ICSharpCode.Decompiler/IL/Transforms/ILInlining.cs)

</details>



## Purpose and Scope

This page details the generation of ILAst (Intermediate Language Abstract Syntax Tree) in the ILSpy decompilation engine. ILAst serves as the core intermediate representation, transforming raw .NET IL bytecode read from assembly metadata into a structured, tree-based format that mirrors structured control flow and high-level expressions. This page covers the mechanics of `ILReader`, the `ILInstruction` hierarchy, `BlockContainer`, `ILVariable`, `StackType`, `BlockBuilder`, and the early transformation pipeline. For information on converting refined ILAst into C# AST, see [C# AST Generation](2.2).

## Decompilation Pipeline Position

```mermaid
flowchart LR
    Assembly["".NET IL Assembly""] --> Resolver["UniversalAssemblyResolver"]
    Resolver --> TypeSystem["DecompilerTypeSystem"]
    TypeSystem --> Reader["ILReader / BlockBuilder"]
    Reader --> ILTransforms["IILTransform Passes"]
    ILTransforms --> ExprBuilder["ExpressionBuilder"]
    ExprBuilder --> StatBuilder["StatementBuilder"]
    StatBuilder --> CSharpAst["SyntaxTree"]

    class Reader,ILTransforms,ExprBuilder,StatBuilder typographic;
```

Sources: [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:70-151](), [ICSharpCode.Decompiler/IL/ILReader.cs:46-47]()

## Core Components

The ILAst generation subsystem relies on several key components that work in sequence to ingest raw IL bytecodes and produce an optimized function representation:

1. **`ILReader`**: Ingests `MethodBodyBlock` payloads from metadata, manages an emulated evaluation stack, tracks variable lifetimes, and constructs basic blocks (`ImportedBlock`) [ICSharpCode.Decompiler/IL/ILReader.cs:46-170]().
2. **`BlockBuilder`**: Organizes imported basic blocks into structured control flow containers (`BlockContainer`) and basic blocks (`Block`).
3. **IL Transformations**: Executes a series of `IILTransform` implementations (such as `ControlFlowSimplification`, `SplitVariables`, and `ILInlining`) to normalize the tree before high-level language constructs are detected [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:70-151]().

### ILAst Components Architecture

```mermaid
flowchart TD
    MethodBody["MethodBodyBlock"] --> ILReader["ILReader.ReadInstructions()"]
    ILReader --> ImportedBlocks["ImportedBlock List"]
    ImportedBlocks --> BlockBuilder["BlockBuilder.Build()"]
    BlockBuilder --> ILFunction["ILFunction (Initial)"]
    ILFunction --> EarlyTransforms["ControlFlowSimplification & ILInlining"]
    EarlyTransforms --> OptimizedILAst["ILFunction (Optimized)"]

    class ILReader,BlockBuilder,ILFunction,EarlyTransforms programmatic;
```

Sources: [ICSharpCode.Decompiler/IL/ILReader.cs:46-118](), [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:70-84]()

## IL Reading Process and Stack Simulation

Unlike linear IL bytecode which relies strictly on an evaluation stack, ILAst represents values explicitly as trees. The `ILReader` class simulates the evaluation stack during reading to reconstruct expressions and map stack-based values to local temporary variables or nested instruction trees [ICSharpCode.Decompiler/IL/ILReader.cs:46-156]().

### Stack Simulation and StackType

The `ILReader` tracks types via `StackType` (such as `I4`, `I8`, `F4`, `F8`, `O`, `Ref`, and `Void`), ensuring that instructions are correctly typed and that stack-width discrepancies between various integer representations are normalized [ICSharpCode.Decompiler/IL/Instructions.cs:31-145]().

1. **Initialization**: The `ILReader.Init` method sets up parameters, local variables from method signatures, exception regions, and generic contexts [ICSharpCode.Decompiler/IL/ILReader.cs:169-190]().
2. **Block Importing**: The reader maintains an internal `ImportedBlock` structure that records the incoming evaluation stack (`InputStack`) at every branch target. When multiple control-flow edges merge into a target block, `ImportedBlock.MergeStackTypes` reconciles conflicting stack types and triggers re-imports if widening is required [ICSharpCode.Decompiler/IL/ILReader.cs:51-118]().
3. **Expression Tree Construction**: As instructions are read, operands are pushed onto an internal `expressionStack` or nested directly into parent instructions to form expression trees [ICSharpCode.Decompiler/IL/ILReader.cs:156]().

Sources: [ICSharpCode.Decompiler/IL/ILReader.cs:51-190](), [ICSharpCode.Decompiler/IL/Instructions.cs:31-145]()

## Block Building and Containers

Following instruction decoding, blocks are structured into nested containers.

### ILAst Hierarchy

```mermaid
flowchart TD
    ILFunction["ILFunction"] --> Variables["ILVariable Collection"]
    ILFunction --> EntryPoint["BlockContainer (EntryPoint)"]
    
    BlockContainer["BlockContainer"] --> BlockList["List of Block"]
    
    Block["Block"] --> Instructions["Instruction Collection"]
    Block --> FinalInstruction["FinalInstruction (Branch / Leave / Ret)"]

    class ILFunction,BlockContainer,Block programmatic;
```

- **`ILVariable`**: Represents parameters, local variables, or stack locations. It tracks usage counts (`LoadCount`, `StoreCount`, `AddressCount`) to determine if a variable can be safely eliminated via inlining [ICSharpCode.Decompiler/IL/Transforms/ILInlining.cs:184-194]().
- **`BlockContainer`**: Manages a collection of execution blocks and defines valid jump targets. It evaluates to the value produced by its terminating `Leave` instruction [ICSharpCode.Decompiler/IL/Instructions.tt:58-60]().
- **`Block`**: A sequential list of non-branching instructions terminated by a control flow instruction (`Branch`, `Leave`, or `Return`) [ICSharpCode.Decompiler/IL/Instructions.tt:61-65]().

Sources: [ICSharpCode.Decompiler/IL/Instructions.tt:52-65](), [ICSharpCode.Decompiler/IL/Transforms/ILInlining.cs:184-194]()

## ILAst Instruction Hierarchy

All ILAst nodes inherit from `ILSpy`'s `ILInstruction` base class. The instruction hierarchy is structured and generated using T4 templates [ICSharpCode.Decompiler/IL/Instructions.tt:1-26]().

| Base Class / Category | Purpose / Role | Key Examples |
|-----------------------|----------------|--------------|
| `SimpleInstruction` | Nodes requiring zero arguments and returning void or primitive results. | `Nop`, `Arglist`, `DebugBreak` |
| `UnaryInstruction` | Nodes operating on a single child expression. | `BitNot`, `Conv`, `NullableUnwrap` |
| `BinaryInstruction` | Nodes operating on two child expressions (`Left` and `Right`). | `Comp`, `BinaryNumericInstruction` |
| `CallInstruction` | Nodes executing static, virtual, or indirect method calls with an argument list. | `Call`, `CallVirt`, `NewObj` |
| `CompoundAssignmentInstruction` | Base class for numeric, user-defined, or dynamic compound assignments. | `NumericCompoundAssign`, `UserDefinedCompoundAssign` |

Sources: [ICSharpCode.Decompiler/IL/Instructions.tt:28-43](), [ICSharpCode.Decompiler/IL/Instructions.cs:31-145]()

## Initial IL Transformation Pipeline

Once the raw ILAst is generated by `ILReader` and `BlockBuilder`, it undergoes early normalization and transformation passes managed by `CSharpDecompiler.GetILTransforms()` [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:89-126]().

1. **Control Flow Simplification**: `ControlFlowSimplification` normalizes jumps, removes dead code, and optionally duplicates return blocks to facilitate variable splitting [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:75-80]().
2. **Variable Splitting**: `SplitVariables` breaks single IL local variables into multiple independent `ILVariable` instances if their live ranges do not overlap, enabling effective inlining.
3. **Inlining**: `ILInlining` evaluates variable usage patterns (e.g., single store and single load) and replaces `ldloc`/`stloc` pairs with direct expression trees [ICSharpCode.Decompiler/IL/Transforms/ILInlining.cs:170-194]().

Sources: [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:70-100](), [ICSharpCode.Decompiler/IL/Transforms/ILInlining.cs:170-194]()

---

# Page: C# AST Generation

# C# AST Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler.Tests/Output/CSharpAmbienceTests.cs](ICSharpCode.Decompiler.Tests/Output/CSharpAmbienceTests.cs)
- [ICSharpCode.Decompiler.Tests/Output/EscapeIdentifierTests.cs](ICSharpCode.Decompiler.Tests/Output/EscapeIdentifierTests.cs)
- [ICSharpCode.Decompiler.Tests/Output/TextTokenWriterTests.cs](ICSharpCode.Decompiler.Tests/Output/TextTokenWriterTests.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/StringInterpolation.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/StringInterpolation.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/WellKnownConstants.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/WellKnownConstants.cs)
- [ICSharpCode.Decompiler/CSharp/OutputVisitor/CSharpAmbience.cs](ICSharpCode.Decompiler/CSharp/OutputVisitor/CSharpAmbience.cs)
- [ICSharpCode.Decompiler/CSharp/OutputVisitor/CSharpOutputVisitor.cs](ICSharpCode.Decompiler/CSharp/OutputVisitor/CSharpOutputVisitor.cs)
- [ICSharpCode.Decompiler/CSharp/OutputVisitor/ITokenWriter.cs](ICSharpCode.Decompiler/CSharp/OutputVisitor/ITokenWriter.cs)
- [ICSharpCode.Decompiler/CSharp/OutputVisitor/InsertMissingTokensDecorator.cs](ICSharpCode.Decompiler/CSharp/OutputVisitor/InsertMissingTokensDecorator.cs)
- [ICSharpCode.Decompiler/CSharp/OutputVisitor/InsertRequiredSpacesDecorator.cs](ICSharpCode.Decompiler/CSharp/OutputVisitor/InsertRequiredSpacesDecorator.cs)
- [ICSharpCode.Decompiler/CSharp/OutputVisitor/TextWriterTokenWriter.cs](ICSharpCode.Decompiler/CSharp/OutputVisitor/TextWriterTokenWriter.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/ComposedType.cs](ICSharpCode.Decompiler/CSharp/Syntax/ComposedType.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/DepthFirstAstVisitor.cs](ICSharpCode.Decompiler/CSharp/Syntax/DepthFirstAstVisitor.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/DocumentationReference.cs](ICSharpCode.Decompiler/CSharp/Syntax/DocumentationReference.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Expressions/AnonymousMethodExpression.cs](ICSharpCode.Decompiler/CSharp/Syntax/Expressions/AnonymousMethodExpression.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Expressions/AsExpression.cs](ICSharpCode.Decompiler/CSharp/Syntax/Expressions/AsExpression.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Expressions/AssignmentExpression.cs](ICSharpCode.Decompiler/CSharp/Syntax/Expressions/AssignmentExpression.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Expressions/BinaryOperatorExpression.cs](ICSharpCode.Decompiler/CSharp/Syntax/Expressions/BinaryOperatorExpression.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Expressions/CastExpression.cs](ICSharpCode.Decompiler/CSharp/Syntax/Expressions/CastExpression.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Expressions/ConditionalExpression.cs](ICSharpCode.Decompiler/CSharp/Syntax/Expressions/ConditionalExpression.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Expressions/DirectionExpression.cs](ICSharpCode.Decompiler/CSharp/Syntax/Expressions/DirectionExpression.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Expressions/IdentifierExpression.cs](ICSharpCode.Decompiler/CSharp/Syntax/Expressions/IdentifierExpression.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Expressions/IndexerExpression.cs](ICSharpCode.Decompiler/CSharp/Syntax/Expressions/IndexerExpression.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Expressions/InterpolatedStringExpression.cs](ICSharpCode.Decompiler/CSharp/Syntax/Expressions/InterpolatedStringExpression.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Expressions/InvocationExpression.cs](ICSharpCode.Decompiler/CSharp/Syntax/Expressions/InvocationExpression.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Expressions/IsExpression.cs](ICSharpCode.Decompiler/CSharp/Syntax/Expressions/IsExpression.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Expressions/LambdaExpression.cs](ICSharpCode.Decompiler/CSharp/Syntax/Expressions/LambdaExpression.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Expressions/MemberReferenceExpression.cs](ICSharpCode.Decompiler/CSharp/Syntax/Expressions/MemberReferenceExpression.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Expressions/NamedArgumentExpression.cs](ICSharpCode.Decompiler/CSharp/Syntax/Expressions/NamedArgumentExpression.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Expressions/NamedExpression.cs](ICSharpCode.Decompiler/CSharp/Syntax/Expressions/NamedExpression.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Expressions/PrimitiveExpression.cs](ICSharpCode.Decompiler/CSharp/Syntax/Expressions/PrimitiveExpression.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Expressions/QueryExpression.cs](ICSharpCode.Decompiler/CSharp/Syntax/Expressions/QueryExpression.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Expressions/SwitchExpression.cs](ICSharpCode.Decompiler/CSharp/Syntax/Expressions/SwitchExpression.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Expressions/UnaryOperatorExpression.cs](ICSharpCode.Decompiler/CSharp/Syntax/Expressions/UnaryOperatorExpression.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/FunctionPointerAstType.cs](ICSharpCode.Decompiler/CSharp/Syntax/FunctionPointerAstType.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/GeneralScope/Attribute.cs](ICSharpCode.Decompiler/CSharp/Syntax/GeneralScope/Attribute.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/GeneralScope/AttributeSection.cs](ICSharpCode.Decompiler/CSharp/Syntax/GeneralScope/AttributeSection.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/GeneralScope/Comment.cs](ICSharpCode.Decompiler/CSharp/Syntax/GeneralScope/Comment.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/GeneralScope/DelegateDeclaration.cs](ICSharpCode.Decompiler/CSharp/Syntax/GeneralScope/DelegateDeclaration.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/GeneralScope/PreProcessorDirective.cs](ICSharpCode.Decompiler/CSharp/Syntax/GeneralScope/PreProcessorDirective.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/GeneralScope/TypeDeclaration.cs](ICSharpCode.Decompiler/CSharp/Syntax/GeneralScope/TypeDeclaration.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/GeneralScope/TypeParameterDeclaration.cs](ICSharpCode.Decompiler/CSharp/Syntax/GeneralScope/TypeParameterDeclaration.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/InvocationAstType.cs](ICSharpCode.Decompiler/CSharp/Syntax/InvocationAstType.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/MemberType.cs](ICSharpCode.Decompiler/CSharp/Syntax/MemberType.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/SimpleType.cs](ICSharpCode.Decompiler/CSharp/Syntax/SimpleType.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Statements/ForStatement.cs](ICSharpCode.Decompiler/CSharp/Syntax/Statements/ForStatement.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Statements/IfElseStatement.cs](ICSharpCode.Decompiler/CSharp/Syntax/Statements/IfElseStatement.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/TupleAstType.cs](ICSharpCode.Decompiler/CSharp/Syntax/TupleAstType.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/Accessor.cs](ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/Accessor.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/ConstructorDeclaration.cs](ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/ConstructorDeclaration.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/EntityDeclaration.cs](ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/EntityDeclaration.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/EnumMemberDeclaration.cs](ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/EnumMemberDeclaration.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/EventDeclaration.cs](ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/EventDeclaration.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/ExtensionDeclaration.cs](ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/ExtensionDeclaration.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/FieldDeclaration.cs](ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/FieldDeclaration.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/FixedFieldDeclaration.cs](ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/FixedFieldDeclaration.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/IndexerDeclaration.cs](ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/IndexerDeclaration.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/MethodDeclaration.cs](ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/MethodDeclaration.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/OperatorDeclaration.cs](ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/OperatorDeclaration.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/ParameterDeclaration.cs](ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/ParameterDeclaration.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/PropertyDeclaration.cs](ICSharpCode.Decompiler/CSharp/Syntax/TypeMembers/PropertyDeclaration.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/TypeSystemAstBuilder.cs](ICSharpCode.Decompiler/CSharp/Syntax/TypeSystemAstBuilder.cs)
- [ICSharpCode.Decompiler/CSharp/Transforms/FixNameCollisions.cs](ICSharpCode.Decompiler/CSharp/Transforms/FixNameCollisions.cs)
- [ICSharpCode.Decompiler/Output/IAmbience.cs](ICSharpCode.Decompiler/Output/IAmbience.cs)
- [ICSharpCode.Decompiler/Output/ITextOutput.cs](ICSharpCode.Decompiler/Output/ITextOutput.cs)
- [ICSharpCode.Decompiler/Output/PlainTextOutput.cs](ICSharpCode.Decompiler/Output/PlainTextOutput.cs)
- [ICSharpCode.Decompiler/Output/TextTokenWriter.cs](ICSharpCode.Decompiler/Output/TextTokenWriter.cs)
- [ICSharpCode.Decompiler/TypeSystem/TypeSystemExtensions.cs](ICSharpCode.Decompiler/TypeSystem/TypeSystemExtensions.cs)
- [ILSpy.Tests/Editor/FoldingGroupTests.cs](ILSpy.Tests/Editor/FoldingGroupTests.cs)
- [ILSpy.Tests/Editor/HoverOnlyReferenceTests.cs](ILSpy.Tests/Editor/HoverOnlyReferenceTests.cs)
- [ILSpy/Languages/CSharpHighlightingTokenWriter.cs](ILSpy/Languages/CSharpHighlightingTokenWriter.cs)
- [ILSpy/TextView/DefinitionNewFolding.cs](ILSpy/TextView/DefinitionNewFolding.cs)

</details>



This document describes the process of generating the C# Abstract Syntax Tree (AST) from the refined IL Abstract Syntax Tree (ILAst) in the `ICSharpCode.Decompiler` engine. This stage represents the transition from a low-level instruction-based representation to a high-level, language-specific tree structure, which is subsequently formatted and serialized into readable C# source code or symbols.

## Overview of the C# AST Generation Process

The conversion is primarily handled by the `StatementBuilder` and `ExpressionBuilder` classes. These builders visit the refined ILAst (where control flow like loops and switches has already been detected) and produce corresponding C# Syntax nodes. Type references are resolved and built using `TypeSystemAstBuilder` [ICSharpCode.Decompiler/CSharp/Syntax/TypeSystemAstBuilder.cs:39-43](), and output is serialized via `CSharpOutputVisitor` [ICSharpCode.Decompiler/CSharp/OutputVisitor/CSharpOutputVisitor.cs:37-40]() and token writers [ICSharpCode.Decompiler/Output/TextTokenWriter.cs:34-36]().

### Code Entity Mapping
The following diagram bridges the "Natural Language" concepts of decompilation to the specific "Code Entities" responsible for the transformation.

Title: "ILAst to C# AST Translation Architecture"
```mermaid
flowchart TD
    subgraph "ILAst Space (ICSharpCode.Decompiler.IL)"
        ILFunc["ILFunction"]
        ILBlock["BlockContainer"]
        ILInst["ILInstruction"]
    end

    subgraph "Translation Layer (ICSharpCode.Decompiler.CSharp)"
        SB["StatementBuilder"]
        EB["ExpressionBuilder"]
        TAB["TypeSystemAstBuilder"]
    end

    subgraph "C# AST Space (ICSharpCode.Decompiler.CSharp.Syntax)"
        CSStmt["Statement"]
        CSExpr["Expression"]
        CSType["AstType"]
    end

    ILFunc --> SB
    ILBlock --> SB
    ILInst --> EB
    SB --> EB
    EB --> TAB
    SB --> CSStmt
    EB --> CSExpr
    TAB --> CSType
```

Sources:
- [ICSharpCode.Decompiler/CSharp/Syntax/TypeSystemAstBuilder.cs:39-43]()
- [ICSharpCode.Decompiler/CSharp/OutputVisitor/CSharpOutputVisitor.cs:37-40]()
- [ICSharpCode.Decompiler/Output/TextTokenWriter.cs:34-36]()

## Core Components

### StatementBuilder
The `StatementBuilder` inherits from `ILVisitor<TranslatedStatement>` and is responsible for translating `ILInstruction` objects into C# `Statement` nodes. It handles the structural skeleton of the code, such as `if-else` blocks, `switch` statements, and variable assignments.

*   **Key Function**: Dispatches instructions to the appropriate `Visit` method via the visitor pattern.
*   **Block Handling**: Ensures instructions are wrapped in `BlockStatement` nodes when required by C# syntax rules.
*   **Context Management**: Tracks the current function, result types, and whether the code resides inside an iterator or async state machine.

### ExpressionBuilder
The `ExpressionBuilder` translates `ILInstruction` objects into C# `Expression` nodes. It maintains a `CSharpResolver` and a `TypeSystemAstBuilder` to ensure that generated expressions are semantically valid and correctly typed.

*   **TranslatedExpression**: Every expression returned by the builder is wrapped in a structure pairing the C# `Expression` with its `ResolveResult` and original `ILInstruction`.
*   **Type System Integration**: Relies on `TypeSystemAstBuilder` to convert `IType` instances into `AstType` nodes [ICSharpCode.Decompiler/CSharp/Syntax/TypeSystemAstBuilder.cs:39-43]().
*   **Constant Handling**: Translates literal values and handles conversions or casting for primitive types.

### TypeSystemAstBuilder
The `TypeSystemAstBuilder` class converts types from the decompiler's type system (`IType`) into C# AST `AstType` nodes [ICSharpCode.Decompiler/CSharp/Syntax/TypeSystemAstBuilder.cs:39-43](). 

*   **Configuration Properties**: Controls whether to show accessibility modifiers (`ShowAccessibility`), base types (`ShowBaseTypes`), attributes (`ShowAttributes`), and whether to use keywords for builtin types (`UseKeywordsForBuiltinTypes`) [ICSharpCode.Decompiler/CSharp/Syntax/TypeSystemAstBuilder.cs:71-85]().
*   **Name Resolution**: Manages fully-qualified versus short type names via settings like `AlwaysUseShortTypeNames` [ICSharpCode.Decompiler/CSharp/Syntax/TypeSystemAstBuilder.cs:167-171]().

Sources:
- [ICSharpCode.Decompiler/CSharp/Syntax/TypeSystemAstBuilder.cs:39-186]()
- [ICSharpCode.Decompiler/Output/TextTokenWriter.cs:34-52]()

## Data Flow: From IL to Text

The following diagram illustrates how code entities interact to move a method from the IL representation to serialized source code and token streams.

Title: "Decompilation Output Pipeline"
```mermaid
sequenceDiagram
    participant TS as ICompilation
    participant SB as StatementBuilder
    participant EB as ExpressionBuilder
    participant TAB as TypeSystemAstBuilder
    participant OV as CSharpOutputVisitor
    participant TW as TokenWriter

    TS->>SB: Provide ILFunction
    SB->>EB: Translate ILInstructions
    EB->>TAB: ConvertType(IType)
    TAB-->>EB: AstType
    EB-->>SB: TranslatedExpression
    SB-->>SB: Construct SyntaxTree
    SB->>OV: AcceptVisitor(SyntaxTree)
    OV->>TW: WriteIdentifier / WriteKeyword
    TW-->>TW: Serialize Text / Highlight
```

Sources:
- [ICSharpCode.Decompiler/CSharp/Syntax/TypeSystemAstBuilder.cs:39-68]()
- [ICSharpCode.Decompiler/CSharp/OutputVisitor/CSharpOutputVisitor.cs:37-72]()
- [ICSharpCode.Decompiler/Output/TextTokenWriter.cs:34-52]()
- [ILSpy/Languages/CSharpHighlightingTokenWriter.cs:37-83]()

## Implementation Details

### Serialization Pipeline
Once the `SyntaxTree` is fully built and refined by AST transforms, it is processed by the output generation subsystem:

1.  **CSharpOutputVisitor**: Traverses the C# AST and emits tokens to a `TokenWriter` [ICSharpCode.Decompiler/CSharp/OutputVisitor/CSharpOutputVisitor.cs:37-57](). It manages formatting policies, indentation, and spacing.
2.  **Decorators**: Intermediate token writers like `InsertMissingTokensDecorator` [ICSharpCode.Decompiler/CSharp/OutputVisitor/InsertMissingTokensDecorator.cs:28-48]() or `InsertRequiredSpacesDecorator` wrap the base writer to correct node spans, token locations, and missing syntax elements.
3.  **Token Writers**: 
    *   `TextWriterTokenWriter`: Writes raw text and tracks text locations and indentation [ICSharpCode.Decompiler/CSharp/OutputVisitor/TextWriterTokenWriter.cs:30-58]().
    *   `CSharpHighlightingTokenWriter`: Integrates with AvaloniaEdit syntax highlighting and semantic reference generation [ILSpy/Languages/CSharpHighlightingTokenWriter.cs:37-83]().
    *   `TextTokenWriter`: Maps identifiers and member references back to metadata symbols for navigation and tooltips [ICSharpCode.Decompiler/Output/TextTokenWriter.cs:34-115]().

Sources:
- [ICSharpCode.Decompiler/CSharp/OutputVisitor/CSharpOutputVisitor.cs:37-93]()
- [ICSharpCode.Decompiler/CSharp/OutputVisitor/TextWriterTokenWriter.cs:30-135]()
- [ICSharpCode.Decompiler/CSharp/OutputVisitor/InsertMissingTokensDecorator.cs:28-80]()
- [ILSpy/Languages/CSharpHighlightingTokenWriter.cs:37-83]()
- [ICSharpCode.Decompiler/Output/TextTokenWriter.cs:34-115]()

---

# Page: Decompiler Settings

# Decompiler Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler.Generators/DecompilerSyntaxTreeGenerator.cs](ICSharpCode.Decompiler.Generators/DecompilerSyntaxTreeGenerator.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/AstNode.cs](ICSharpCode.Decompiler/CSharp/Syntax/AstNode.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/AstNodeCollection.cs](ICSharpCode.Decompiler/CSharp/Syntax/AstNodeCollection.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/CSharpSlotInfo.cs](ICSharpCode.Decompiler/CSharp/Syntax/CSharpSlotInfo.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/Statements/VariableDeclarationStatement.cs](ICSharpCode.Decompiler/CSharp/Syntax/Statements/VariableDeclarationStatement.cs)
- [ICSharpCode.Decompiler/DecompilerSettings.cs](ICSharpCode.Decompiler/DecompilerSettings.cs)
- [ICSharpCode.Decompiler/Util/DecompilerAssert.cs](ICSharpCode.Decompiler/Util/DecompilerAssert.cs)
- [ILSpy.Tests/Editor/CaretUsageHighlightTests.cs](ILSpy.Tests/Editor/CaretUsageHighlightTests.cs)
- [ILSpy.Tests/Editor/LocalReferenceHighlightTests.cs](ILSpy.Tests/Editor/LocalReferenceHighlightTests.cs)
- [ILSpy.Tests/Editor/MemberReferenceHighlightTests.cs](ILSpy.Tests/Editor/MemberReferenceHighlightTests.cs)
- [ILSpy/Options/DisplaySettingReactions.cs](ILSpy/Options/DisplaySettingReactions.cs)
- [ILSpy/Options/DisplaySettings.cs](ILSpy/Options/DisplaySettings.cs)
- [ILSpy/Options/DisplaySettingsPanel.axaml](ILSpy/Options/DisplaySettingsPanel.axaml)
- [ILSpy/Properties/Resources.Designer.cs](ILSpy/Properties/Resources.Designer.cs)
- [ILSpy/Properties/Resources.resx](ILSpy/Properties/Resources.resx)

</details>



Decompiler Settings are configuration options that control how the decompiler converts IL code back to C# source code. These settings allow users to customize the output formatting, language features, and behavior of the decompilation process. The settings are primarily managed through the `DecompilerSettings` class, which contains numerous properties that toggle specific C# language features and formatting options.

## Overview of DecompilerSettings

The `DecompilerSettings` class serves as a central configuration hub for the decompilation process. It implements `INotifyPropertyChanged` [ICSharpCode.Decompiler/DecompilerSettings.cs:30-31]() to support UI binding. Unlike visual preferences, these settings directly influence the transformation logic of the decompiler engine.

The class is defined as a `partial class` to leverage the `DecompilerSettingsGenerator` source generator. This generator automatically creates backing fields and logic for version-aware settings based on the `[DecompilerSetting]` attribute [ICSharpCode.Decompiler/DecompilerSettings.cs:76-77]().

Title: **Decompiler Settings Data Flow and Component Architecture**
```mermaid
classDiagram
    class DecompilerSettings {
        +bool NativeIntegers
        +bool NumericIntPtr
        +bool RecordClasses
        +bool RecordStructs
        +bool FunctionPointers
        +bool ScopedRef
        +void SetLanguageVersion(CSharp.LanguageVersion languageVersion)
        +CSharp.LanguageVersion GetMinimumRequiredVersion()
    }
    
    class DisplaySettings {
        +string SelectedFont
        +double SelectedFontSize
        +bool ShowLineNumbers
        +void LoadFromXml(XElement section)
        +XElement SaveToXml()
    }

    class DisplaySettingReactions {
        +Dictionary~string, DisplaySettingReaction~ reactions
        +DisplaySettingReaction For(string propertyName)
    }

    class DecompilerSettingsGenerator {
        <<SourceGenerator>>
        +Execute(GeneratorExecutionContext context)
    }

    DecompilerSettings ..> DecompilerSettingsGenerator : "Augmented by"
    DisplaySettings --> DisplaySettingReactions : "Classified by"
```
Sources: [ICSharpCode.Decompiler/DecompilerSettings.cs:30-77](), [ILSpy/Options/DisplaySettings.cs:34-147](), [ILSpy/Options/DisplaySettingReactions.cs:55-108]()

## The DecompilerSettingsGenerator

To maintain consistency between feature toggles and C# language versions, ILSpy uses a custom source generator, `DecompilerSettingsGenerator`.

### [DecompilerSetting] Attribute
Developers mark partial properties in `DecompilerSettings.cs` with the `[DecompilerSetting]` attribute, specifying the C# version where the feature was introduced [ICSharpCode.Decompiler/DecompilerSettings.cs:76-77]().

### Generated Logic
The generator produces the implementation for:
1.  **Backing Fields**: Standard private fields for the properties.
2.  **SetLanguageVersion**: The implementation of this partial method [ICSharpCode.Decompiler/DecompilerSettings.cs:62](). It iterates through all properties and sets them to `false` if their associated version is higher than the requested version.
3.  **GetMinimumRequiredVersion**: The implementation of this partial method [ICSharpCode.Decompiler/DecompilerSettings.cs:70](). It checks which features are enabled and returns the highest version associated with any active feature.

Sources: [ICSharpCode.Decompiler/DecompilerSettings.cs:56-77]()

## Language Version Controls

The decompiler does not store a "Language Version" state; instead, it stores individual feature flags. The version is a construction shortcut or a derived metadata value.

### SetLanguageVersion
The `SetLanguageVersion` method [ICSharpCode.Decompiler/DecompilerSettings.cs:56-62]() is a one-shot profile initializer. It deactivates language features newer than the target version. Because the version itself is not stored, calling this method is not reversible; a later call with a higher version will not re-enable previously disabled features.

### GetMinimumRequiredVersion
This method [ICSharpCode.Decompiler/DecompilerSettings.cs:64-70]() derives the lowest language version that includes all currently enabled features. This is used during project export to write the correct `<LangVersion>` into the `.csproj` file.

Title: **Language Version Pipeline Mapping**
```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        UserReq["User selects target C# Language Version"]
        ExportReq["Export project with minimum required LangVersion"]
    end

    subgraph CodeSpace["Code Entity Space"]
        SetLang["DecompilerSettings.SetLanguageVersion(CSharp.LanguageVersion)"]
        GetMin["DecompilerSettings.GetMinimumRequiredVersion()"]
        Flags["Feature Flags (bool NativeIntegers, RecordClasses, etc.)"]
        Gen["DecompilerSettingsGenerator Source Generator"]
    end

    UserReq --> SetLang
    SetLang --> Flags
    Gen --> SetLang
    Gen --> GetMin
    Flags --> GetMin
    GetMin --> ExportReq
```
Sources: [ICSharpCode.Decompiler/DecompilerSettings.cs:30-71]()

## Key Feature Toggles

The following table highlights key settings managed by `DecompilerSettings` and their associated C# versions:

| Feature Property | Introduced Version | Description |
| :--- | :--- | :--- |
| `NativeIntegers` | C# 9.0 | Use `nint`/`nuint` types [ICSharpCode.Decompiler/DecompilerSettings.cs:76-77](). |
| `NumericIntPtr` | C# 11.0 | Treat `IntPtr`/`UIntPtr` as `nint`/`nuint` [ICSharpCode.Decompiler/DecompilerSettings.cs:83-84](). |
| `CovariantReturns` | C# 9.0 | Decompile C# 9 covariant return types [ICSharpCode.Decompiler/DecompilerSettings.cs:90-91](). |
| `InitAccessors` | C# 9.0 | Use C# 9 `init;` property accessors [ICSharpCode.Decompiler/DecompilerSettings.cs:97-98](). |
| `RecordClasses` | C# 9.0 | Use C# 9 `record` classes [ICSharpCode.Decompiler/DecompilerSettings.cs:104-105](). |
| `RecordStructs` | C# 10.0 | Use C# 10 `record` structs [ICSharpCode.Decompiler/DecompilerSettings.cs:111-112](). |
| `ScopedRef` | C# 11.0 | Use C# 11 `scoped` modifier [ICSharpCode.Decompiler/DecompilerSettings.cs:147-148](). |

Sources: [ICSharpCode.Decompiler/DecompilerSettings.cs:73-164]()

## UI and Resources Mapping

Settings properties are associated with localized strings via the `[Description]` attribute. These strings are looked up in `Resources.resx` and exposed through `Resources.Designer.cs`.

- **Property Annotation**: `NativeIntegers` has `[Description("DecompilerSettings.NativeIntegers")]` [ICSharpCode.Decompiler/DecompilerSettings.cs:75-77]().
- **Resource Lookup**: The key `DecompilerSettings.NativeIntegers` in `Resources.resx` provides the label displayed in the Options dialog [ILSpy/Properties/Resources.resx:120-154](), accessed via `Resources.ResourceManager` [ILSpy/Properties/Resources.Designer.cs:39-46]().

Sources: [ICSharpCode.Decompiler/DecompilerSettings.cs:73-77](), [ILSpy/Properties/Resources.resx:1-154](), [ILSpy/Properties/Resources.Designer.cs:25-47]()

## Serialization and Display Settings

While `DecompilerSettings` controls the decompilation engine, `DisplaySettings` handles visual preferences and editor behavior, categorized by `DisplaySettingReactions`.

### DisplaySettings
Managed in `ILSpy/Options/DisplaySettings.cs`, this class stores preferences like font families, zoom factors, indentation rules, and line numbers [ILSpy/Options/DisplaySettings.cs:34-116]() and supports XML round-tripping via `LoadFromXml` and `SaveToXml` [ILSpy/Options/DisplaySettings.cs:119-181]().

### DisplaySettingReactions
Every property in `DisplaySettings` is classified by its live reaction requirement (`EditorLive`, `TreeText`, `TreeShape`, `Redecompile`, or `None`) via `DisplaySettingReactions` [ILSpy/Options/DisplaySettingReactions.cs:29-95](). This ensures immediate UI updates without requiring full application restarts.

Sources: [ILSpy/Options/DisplaySettings.cs:34-181](), [ILSpy/Options/DisplaySettingReactions.cs:29-108]()

---

# Page: Semantic Resolution and Flow Analysis

# Semantic Resolution and Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler.Tests/Semantics/ConversionTests.cs](ICSharpCode.Decompiler.Tests/Semantics/ConversionTests.cs)
- [ICSharpCode.Decompiler.Tests/Semantics/ExplicitConversionTest.cs](ICSharpCode.Decompiler.Tests/Semantics/ExplicitConversionTest.cs)
- [ICSharpCode.Decompiler.Tests/Semantics/OverloadResolutionTests.cs](ICSharpCode.Decompiler.Tests/Semantics/OverloadResolutionTests.cs)
- [ICSharpCode.Decompiler.Tests/Semantics/RefAssemblyCompilation.cs](ICSharpCode.Decompiler.Tests/Semantics/RefAssemblyCompilation.cs)
- [ICSharpCode.Decompiler.Tests/Semantics/TypeInferenceTests.cs](ICSharpCode.Decompiler.Tests/Semantics/TypeInferenceTests.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Correctness/OverloadResolution.cs](ICSharpCode.Decompiler.Tests/TestCases/Correctness/OverloadResolution.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Correctness/StackTypes.il](ICSharpCode.Decompiler.Tests/TestCases/Correctness/StackTypes.il)
- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/IndexerAccessorParameterNames.cs](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/IndexerAccessorParameterNames.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/IndexerAccessorParameterNames.il](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/IndexerAccessorParameterNames.il)
- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/ParameterizedPropertyInitializer.cs](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/ParameterizedPropertyInitializer.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/ParameterizedPropertyInitializer.il](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/ParameterizedPropertyInitializer.il)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/NamedArguments.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/NamedArguments.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/NativeInts.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/NativeInts.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/OptionalArguments.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/OptionalArguments.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/TupleTests.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/TupleTests.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/UserDefinedConversions.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/UserDefinedConversions.cs)
- [ICSharpCode.Decompiler.Tests/Util/BitSetTests.cs](ICSharpCode.Decompiler.Tests/Util/BitSetTests.cs)
- [ICSharpCode.Decompiler.Tests/Util/Sha1ForNonSecretPurposesTests.cs](ICSharpCode.Decompiler.Tests/Util/Sha1ForNonSecretPurposesTests.cs)
- [ICSharpCode.Decompiler/CSharp/Disambiguator.cs](ICSharpCode.Decompiler/CSharp/Disambiguator.cs)
- [ICSharpCode.Decompiler/CSharp/Resolver/CSharpConversions.cs](ICSharpCode.Decompiler/CSharp/Resolver/CSharpConversions.cs)
- [ICSharpCode.Decompiler/CSharp/Resolver/CSharpResolver.cs](ICSharpCode.Decompiler/CSharp/Resolver/CSharpResolver.cs)
- [ICSharpCode.Decompiler/CSharp/Resolver/OverloadResolution.cs](ICSharpCode.Decompiler/CSharp/Resolver/OverloadResolution.cs)
- [ICSharpCode.Decompiler/CSharp/Resolver/TypeInference.cs](ICSharpCode.Decompiler/CSharp/Resolver/TypeInference.cs)
- [ICSharpCode.Decompiler/FlowAnalysis/DataFlowVisitor.cs](ICSharpCode.Decompiler/FlowAnalysis/DataFlowVisitor.cs)
- [ICSharpCode.Decompiler/FlowAnalysis/DefiniteAssignmentVisitor.cs](ICSharpCode.Decompiler/FlowAnalysis/DefiniteAssignmentVisitor.cs)
- [ICSharpCode.Decompiler/FlowAnalysis/ReachingDefinitionsVisitor.cs](ICSharpCode.Decompiler/FlowAnalysis/ReachingDefinitionsVisitor.cs)
- [ICSharpCode.Decompiler/IL/Transforms/FixRemainingIncrements.cs](ICSharpCode.Decompiler/IL/Transforms/FixRemainingIncrements.cs)
- [ICSharpCode.Decompiler/IL/Transforms/ILExtraction.cs](ICSharpCode.Decompiler/IL/Transforms/ILExtraction.cs)
- [ICSharpCode.Decompiler/IL/Transforms/NamedArgumentTransform.cs](ICSharpCode.Decompiler/IL/Transforms/NamedArgumentTransform.cs)
- [ICSharpCode.Decompiler/IL/Transforms/RemoveDeadVariableInit.cs](ICSharpCode.Decompiler/IL/Transforms/RemoveDeadVariableInit.cs)
- [ICSharpCode.Decompiler/Semantics/Conversion.cs](ICSharpCode.Decompiler/Semantics/Conversion.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/DecoratedType.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/DecoratedType.cs)
- [ICSharpCode.Decompiler/TypeSystem/NormalizeTypeVisitor.cs](ICSharpCode.Decompiler/TypeSystem/NormalizeTypeVisitor.cs)
- [ICSharpCode.Decompiler/TypeSystem/TupleType.cs](ICSharpCode.Decompiler/TypeSystem/TupleType.cs)
- [ICSharpCode.Decompiler/Util/BitOperations.cs](ICSharpCode.Decompiler/Util/BitOperations.cs)
- [ICSharpCode.Decompiler/Util/BitSet.cs](ICSharpCode.Decompiler/Util/BitSet.cs)
- [ICSharpCode.Decompiler/Util/Sha1ForNonSecretPurposes.cs](ICSharpCode.Decompiler/Util/Sha1ForNonSecretPurposes.cs)

</details>



## Purpose and Scope
This page covers the semantic resolution and flow analysis subsystems within `ICSharpCode.Decompiler`. These components provide type checking, member binding, implicit/explicit conversion evaluation, generic type inference, overload resolution, and data-flow analyses such as definite assignment and reaching definitions. These services enable the decompiler and expression builders to correctly map ILAst constructs back to valid C# semantics.

---

## 1. Semantic Analysis Layer

The semantic analysis layer implements C# specification rules for resolving names, evaluating conversions, inferring generic type arguments, and resolving method overloads.

### 1.1 CSharpResolver
`CSharpResolver` is the central driver for resolving expressions and declarations within a specific type resolve context. It maintains context regarding the current compilation, module, member, using scopes, checked/unchecked overflow context, and local variable scopes.

- **File Citation:** `[ICSharpCode.Decompiler/CSharp/Resolver/CSharpResolver.cs:39-80]()`
- **Key Responsibilities:**
  - Tracks local variable visibility via `localVariableStack` [ICSharpCode.Decompiler/CSharp/Resolver/CSharpResolver.cs:77]().
  - Manages context flags such as `CheckForOverflow` [ICSharpCode.Decompiler/CSharp/Resolver/CSharpResolver.cs:109-121]() and `IsWithinLambdaExpression` [ICSharpCode.Decompiler/CSharp/Resolver/CSharpResolver.cs:125-136]().
  - Provides entry points for resolving syntax nodes and expression trees to `ResolveResult` types.

```mermaid
graph TD
    A["CSharpResolver"] --> B["CSharpTypeResolveContext"]
    A --> C["CSharpConversions"]
    A --> D["TypeDefinitionCache"]
    B --> E["ICompilation"]
    B --> F["UsingScope"]
```
*Sources: [ICSharpCode.Decompiler/CSharp/Resolver/CSharpResolver.cs:39-175]()*

### 1.2 CSharpConversions
`CSharpConversions` determines whether an implicit or explicit conversion exists between two types or from a `ResolveResult` to a target type, strictly following C# specification conversion rules (identity, numeric, reference, boxing/unboxing, user-defined, dynamic, and tuple conversions).

- **File Citation:** `[ICSharpCode.Decompiler/CSharp/Resolver/CSharpConversions.cs:38-65]()`, `[ICSharpCode.Decompiler/CSharp/Resolver/CSharpConversions.cs:145-167]()`
- **Key Mechanisms:**
  - Implements caching via `ConcurrentDictionary<(IType fromType, IType toType), Conversion>` [ICSharpCode.Decompiler/CSharp/Resolver/CSharpConversions.cs:40]() to optimize conversion checks.
  - Retrieves shared instances per compilation using `CSharpConversions.Get(ICompilation compilation)` [ICSharpCode.Decompiler/CSharp/Resolver/CSharpConversions.cs:54-65]().
  - Evaluates special expression conversions such as interpolated strings, default literals, throw expressions, and constant expressions [ICSharpCode.Decompiler/CSharp/Resolver/CSharpConversions.cs:68-132]().

| Conversion Category | Description |
|---|---|
| `IdentityConversion` | Source and target types are identical [ICSharpCode.Decompiler.Tests/Semantics/ConversionTests.cs:142-152]() |
| `ImplicitNumericConversion` | Widening conversions between primitive numeric types |
| `UserDefinedConversion` | Involves user-defined `operator implicit` methods |
| `AnonymousFunctionConversion` | Converts lambda expressions or anonymous methods to delegate types |

*Sources: [ICSharpCode.Decompiler/CSharp/Resolver/CSharpConversions.cs:38-167](), [ICSharpCode.Decompiler.Tests/Semantics/ConversionTests.cs:142-152]()*

### 1.3 TypeInference
`TypeInference` implements C# generic type inference algorithms to deduce method type parameters from passed arguments and parameter types.

- **File Citation:** `[ICSharpCode.Decompiler/CSharp/Resolver/TypeInference.cs:51-96]`, `[ICSharpCode.Decompiler/CSharp/Resolver/TypeInference.cs:117-164]()`
- **Supported Algorithms (`TypeInferenceAlgorithm`)** [ICSharpCode.Decompiler/CSharp/Resolver/TypeInference.cs:32-47]():
  - `CSharp4`: Standard C# 4.0 type inference logic.
  - `Improved`: Extended bounds-fixing logic using `FindTypeInBounds`.
  - `ImprovedReturnAllResults`: Reports all ambiguous results using `IntersectionType`.
- **Primary Method:** `InferTypeArguments(...)` initializes type parameters, executes Phase One (bound accumulation) and Phase Two (fixing bounds), and returns resolved type arguments [ICSharpCode.Decompiler/CSharp/Resolver/TypeInference.cs:117-164]().

*Sources: [ICSharpCode.Decompiler/CSharp/Resolver/TypeInference.cs:32-164]()*

### 1.4 OverloadResolution
`OverloadResolution` selects the best applicable member (method, constructor, or indexer) given a set of argument expressions, parameter types, and optional type arguments.

- **File Citation:** `[ICSharpCode.Decompiler/CSharp/Resolver/OverloadResolution.cs:34-143]`, `[ICSharpCode.Decompiler/CSharp/Resolver/OverloadResolution.cs:156-179]()`
- **Internal Mechanisms:**
  - Defines a nested `Candidate` struct tracking parameters, inferred types, argument-to-parameter mapping, applicability errors, and applied conversions [ICSharpCode.Decompiler/CSharp/Resolver/OverloadResolution.cs:36-143]().
  - Handles expanded forms (`params` arrays), optional arguments, named arguments, and generic constraints [ICSharpCode.Decompiler/CSharp/Resolver/OverloadResolution.cs:83-118]().

*Sources: [ICSharpCode.Decompiler/CSharp/Resolver/OverloadResolution.cs:34-179]()*

```mermaid
graph TD
    A["ExpressionBuilder"] --> B["CSharpResolver"]
    B --> C["CSharpConversions"]
    B --> D["TypeInference"]
    B --> E["OverloadResolution"]
    E --> C
    E --> D
```
*Sources: [ICSharpCode.Decompiler/CSharp/Resolver/CSharpResolver.cs:39-80](), [ICSharpCode.Decompiler/CSharp/Resolver/CSharpConversions.cs:38-65](), [ICSharpCode.Decompiler/CSharp/Resolver/TypeInference.cs:51-96](), [ICSharpCode.Decompiler/CSharp/Resolver/OverloadResolution.cs:34-143]()*

---

## 2. Flow Analysis Layer

The flow analysis subsystem operates on ILAst structures (`ILFunction`, `Block`, `ILInstruction`) to perform data-flow analysis, tracking variable reachability, initialization, and definitions.

### 2.1 DataFlowVisitor & IDataFlowState
`DataFlowVisitor<State>` is a base class that traverses ILAst control flow structures while maintaining and merging lattice states implementing `IDataFlowState<Self>` [ICSharpCode.Decompiler/FlowAnalysis/DataFlowVisitor.cs:43-149]().

- **File Citation:** `[ICSharpCode.Decompiler/FlowAnalysis/DataFlowVisitor.cs:43-149]()`
- **Core Interface Requirements (`IDataFlowState`)** [ICSharpCode.Decompiler/FlowAnalysis/DataFlowVisitor.cs:43-148]():
  - `LessThanOrEqual(Self otherState)`: Partial order check (join-semilattice) [ICSharpCode.Decompiler/FlowAnalysis/DataFlowVisitor.cs:48-65]().
  - `Clone()`: Duplicates state tracking structures [ICSharpCode.Decompiler/FlowAnalysis/DataFlowVisitor.cs:68-79]().
  - `ReplaceWith(Self newContent)`: Mutates state in place to reduce allocations [ICSharpCode.Decompiler/FlowAnalysis/DataFlowVisitor.cs:82-95]().
  - `JoinWith(Self incomingState)`: Combines control flow branch states [ICSharpCode.Decompiler/FlowAnalysis/DataFlowVisitor.cs:98-113]().
  - `TriggerFinally(Self finallyState)`: Merges end-states for `try-finally` blocks [ICSharpCode.Decompiler/FlowAnalysis/DataFlowVisitor.cs:115-125]().
  - `IsBottom`: Identifies unreachable or uninitialized bottom states [ICSharpCode.Decompiler/FlowAnalysis/DataFlowVisitor.cs:127-147]().

*Sources: [ICSharpCode.Decompiler/FlowAnalysis/DataFlowVisitor.cs:43-149]()*

### 2.2 DefiniteAssignmentVisitor
`DefiniteAssignmentVisitor` extends `DataFlowVisitor<DefiniteAssignmentVisitor.State>` to verify whether local variables and parameters are definitely assigned before every read operation.

- **File Citation:** `[ICSharpCode.Decompiler/FlowAnalysis/DefiniteAssignmentVisitor.cs:33-119]`, `[ICSharpCode.Decompiler/FlowAnalysis/DefiniteAssignmentVisitor.cs:128-136]()`
- **State Representation:**
  - Tracks uninitialized variables via an internal `BitSet bits` [ICSharpCode.Decompiler/FlowAnalysis/DefiniteAssignmentVisitor.cs:49]().
  - Initial state sets all bits (nothing definitely assigned); bottom state clears all bits [ICSharpCode.Decompiler/FlowAnalysis/DefiniteAssignmentVisitor.cs:46-47]().
- **Integration:** Used by transforms such as `RemoveDeadVariableInit` to clear the `UsesInitialValue` flag for variables that are overwritten before any read [ICSharpCode.Decompiler/IL/Transforms/RemoveDeadVariableInit.cs:85-96]().

*Sources: [ICSharpCode.Decompiler/FlowAnalysis/DefiniteAssignmentVisitor.cs:33-136](), [ICSharpCode.IL/Transforms/RemoveDeadVariableInit.cs:85-96]()*

### 2.3 ReachingDefinitionsVisitor
`ReachingDefinitionsVisitor` computes reaching definitions for variables across ILAst nodes, establishing which assignment instructions can reach any given read instruction.

- **File Citation:** `[ICSharpCode.Decompiler/FlowAnalysis/ReachingDefinitionsVisitor.cs]()`
- **Role:** Facilitates variable splitting, dead store elimination, and SSA-like transformations in the IL optimization pipeline.

*Sources: [ICSharpCode.Decompiler/FlowAnalysis/ReachingDefinitionsVisitor.cs]()*

### 2.4 BitSet
`BitSet` provides a compact, heap-allocated bit array implementation optimized for set operations (union, intersection, subset checks) required by iterative data flow algorithms.

- **File Citation:** `[ICSharpCode.Decompiler/Util/BitSet.cs]()`
- **Role:** Backs state structs in `DefiniteAssignmentVisitor` and `ReachingDefinitionsVisitor` for high-performance bitwise lattice operations.

*Sources: [ICSharpCode.Decompiler/Util/BitSet.cs]()*

```mermaid
graph TD
    A["DataFlowVisitor"] --> B["IDataFlowState"]
    C["DefiniteAssignmentVisitor"] --> A
    C --> D["State"]
    D --> E["BitSet"]
    F["ReachingDefinitionsVisitor"] --> A
    F --> E
```
*Sources: [ICSharpCode.Decompiler/FlowAnalysis/DataFlowVisitor.cs:43-149](), [ICSharpCode.Decompiler/FlowAnalysis/DefiniteAssignmentVisitor.cs:33-119](), [ICSharpCode.Decompiler/Util/BitSet.cs]()*

---

# Page: IL Transformation System

# IL Transformation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Issue3320.cs](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Issue3320.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Issue3320.il](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Issue3320.il)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/DynamicAwait.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/DynamicAwait.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/DynamicTests.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/DynamicTests.cs)
- [ICSharpCode.Decompiler/CSharp/Transforms/IntroduceUsingDeclarations.cs](ICSharpCode.Decompiler/CSharp/Transforms/IntroduceUsingDeclarations.cs)
- [ICSharpCode.Decompiler/CSharp/Transforms/TransformContext.cs](ICSharpCode.Decompiler/CSharp/Transforms/TransformContext.cs)
- [ICSharpCode.Decompiler/IL/Instructions/DynamicInstructions.cs](ICSharpCode.Decompiler/IL/Instructions/DynamicInstructions.cs)
- [ICSharpCode.Decompiler/IL/Instructions/ExpressionTreeCast.cs](ICSharpCode.Decompiler/IL/Instructions/ExpressionTreeCast.cs)
- [ICSharpCode.Decompiler/IL/Transforms/DynamicCallSiteTransform.cs](ICSharpCode.Decompiler/IL/Transforms/DynamicCallSiteTransform.cs)
- [ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs](ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs)
- [ILSpy/TextView/DebugStepHighlighter.cs](ILSpy/TextView/DebugStepHighlighter.cs)
- [ILSpy/TextView/NodeLookup.cs](ILSpy/TextView/NodeLookup.cs)

</details>



The IL Transformation System is a core component of ILSpy's decompilation pipeline, implemented in namespaces like `ICSharpCode.Decompiler.IL.Transforms` [ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs:33-36](). It processes low-level Intermediate Language (IL) represented as ILAst and applies optimizations, pattern matching, and structural simplifications before the C# AST generation phase.

For details on the preceding stage, see [ILAst Generation](#2.1). For details on the subsequent stage, see [C# AST Generation](#2.2).

## Architecture Overview

The transformation engine operates on an `ILFunction` [ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs:40]() by executing a sequence of `IILTransform` passes defined in `CSharpDecompiler.GetILTransforms()` [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:89-171]().

Title: ILAstPipelineArchitecture
```mermaid
flowchart TD
    subgraph "IL AST Pipeline"
        IL["ILReader"] --> ILAST["Initial ILAst"]
        ILAST --> Transforms["CSharpDecompiler.GetILTransforms()"]
        Transforms --> EnhancedILAST["Refined ILAst"]
        EnhancedILAST --> ExprBuilder["ExpressionBuilder"]
        ExprBuilder --> StatBuilder["StatementBuilder"]
        StatBuilder --> CST["SyntaxTree"]
    end
    
    subgraph "Transform Categories"
        ControlFlow["ControlFlowTransformations"]
        Initializers["TransformCollectionAndObjectInitializers"]
        AsyncIter["AsyncAwaitDecompiler"]
        Variable["ILInlining"]
        Lambdas["TransformDisplayClassUsage"]
    end
    
    Transforms --> ControlFlow
    Transforms --> Initializers
    Transforms --> AsyncIter
    Transforms --> Variable
    Transforms --> Lambdas
```
Sources: [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:62-172](), [ICSharpCode.Decompiler/IL/ILReader.cs:46-146](), [ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs:33-41]()

## Transform Categories and Subsystems

The transformation system is organized into five major categories, each managed by dedicated classes implementing `IILTransform` [ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs:38-41]().

Title: SubsystemToCodeEntityMapping
```mermaid
classDiagram
    class IILTransform {
        <<interface>>
        +Run(ILFunction function, ILTransformContext context)
    }
    class ILInlining {
        +Run(ILFunction function, ILTransformContext context)
    }
    class LoopDetection {
        +Run(ILFunction function, ILTransformContext context)
    }
    class AsyncAwaitDecompiler {
        +Run(ILFunction function, ILTransformContext context)
    }
    class TransformDisplayClassUsage {
        +Run(ILFunction function, ILTransformContext context)
    }
    
    IILTransform <|-- ILInlining
    IILTransform <|-- LoopDetection
    IILTransform <|-- AsyncAwaitDecompiler
    IILTransform <|-- TransformDisplayClassUsage
```
Sources: [ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs:35-41](), [ICSharpCode.Decompiler/IL/Transforms/ILInlining.cs:43-54]()

### 3.1 Variable Handling
Variables are tracked and managed across their live ranges via passes such as `ILInlining`, `SplitVariables`, `AssignVariableNames`, `DeclareVariables`, `CopyPropagation`, and `RemoveDeadVariableInit` [ICSharpCode.Decompiler/IL/Transforms/ILInlining.cs:43-54](). These passes eliminate redundant temporary evaluations and assign clear identifiers to local variables.

For details, see [Variable Handling](#3.1).

Sources: [ICSharpCode.Decompiler/IL/Transforms/ILInlining.cs:43-54](), [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:81-85]()

### 3.2 Control Flow Transformations
Low-level branch instructions (`br`, `brtrue`, `brfalse`) are analyzed and restructured into high-level control constructs using `LoopDetection`, `ConditionDetection`, `SwitchDetection`, `SwitchOnStringTransform`, `HighLevelLoopTransform`, `ReduceNestingTransform`, `ExitPoints`, and `DetectPinnedRegions` [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:112-132]().

For details, see [Control Flow Transformations](#3.2).

Sources: [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:112-132]()

### 3.3 Collection and Object Initializers
Compilers translate modern C# object, collection, and array initializers into sequences of method invocations and field assignments. Transforms like `TransformCollectionAndObjectInitializers` and `TransformArrayInitializers` detect these patterns, recovering initializers, compound assignments, lock/using blocks, and operator replacements [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:153-154]().

For details, see [Collection and Object Initializers](#3.3).

Sources: [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:153-154]()

### 3.4 Async and Iterator Support
Asynchronous methods and iterators are compiled into complex state machines. The `AsyncAwaitDecompiler` and `YieldReturnDecompiler`, aided by `AwaitInCatch/FinallyTransform`, `StateRangeAnalysis`, and `SymbolicExecution`, reconstruct state machine flow back into linear C# control structures featuring `await` and `yield return` [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:100-101]().

For details, see [Async and Iterator Support](#3.4).

Sources: [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:100-101]()

### 3.5 Lambdas, Closures and High-Level C# Features
Closures, anonymous methods, lambdas, and local functions are normalized by transforms including `DelegateConstruction`, `TransformDisplayClassUsage`, `LocalFunctionDecompiler`, and `TransformExpressionTrees` [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:135-150](). Dynamic call sites are resolved via `DynamicCallSiteTransform` [ICSharpCode.Decompiler/IL/Transforms/DynamicCallSiteTransform.cs:30-34]().

For details, see [Lambdas, Closures and High-Level C# Features](#3.5).

Sources: [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:135-150](), [ICSharpCode.Decompiler/IL/Transforms/DynamicCallSiteTransform.cs:30-34]()

## Transform Context and Settings
Each transform execution receives an `ILTransformContext` instance [ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs:40-41](), supplying compilation settings (`DecompilerSettings`) [ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs:51](), debugging info (`IDebugInfoProvider`) [ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs:50](), and type system context (`IDecompilerTypeSystem`) [ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs:49]().

Sources: [ICSharpCode.Decompiler/IL/Transforms/IILTransform.cs:33-76]()

---

# Page: Variable Handling

# Variable Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/RefLocalsAndReturns.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/RefLocalsAndReturns.cs)
- [ICSharpCode.Decompiler/CSharp/OutputVisitor/InsertParenthesesVisitor.cs](ICSharpCode.Decompiler/CSharp/OutputVisitor/InsertParenthesesVisitor.cs)
- [ICSharpCode.Decompiler/CSharp/Transforms/DeclareVariables.cs](ICSharpCode.Decompiler/CSharp/Transforms/DeclareVariables.cs)
- [ICSharpCode.Decompiler/CSharp/Transforms/PatternStatementTransform.cs](ICSharpCode.Decompiler/CSharp/Transforms/PatternStatementTransform.cs)
- [ICSharpCode.Decompiler/IL/ILVariable.cs](ICSharpCode.Decompiler/IL/ILVariable.cs)
- [ICSharpCode.Decompiler/IL/Transforms/CopyPropagation.cs](ICSharpCode.Decompiler/IL/Transforms/CopyPropagation.cs)
- [ICSharpCode.Decompiler/IL/Transforms/SplitVariables.cs](ICSharpCode.Decompiler/IL/Transforms/SplitVariables.cs)

</details>



This page documents how ILSpy manages variables during the decompilation process. It explains the transformation pipeline that converts raw IL stack locations and locals into high-level C# variables with meaningful names and appropriate scopes.

## Overview of the Variable Pipeline

Variable handling is a multi-stage process within the `IILTransform` and `IAstTransform` pipelines. It starts with raw IL instructions and ends with a structured C# AST where variables are declared and used naturally.

Title: "Variable Processing Pipeline and Code Entities"
```mermaid
graph TD
    subgraph "ILAst Stage (ICSharpCode.Decompiler.IL)"
        ILReader["ILReader"] -->|Creates| ILVar["ILVariable\n(ICSharpCode.Decompiler.IL.ILVariable)"]
        SplitVar["SplitVariables\n(ICSharpCode.Decompiler.IL.Transforms.SplitVariables)"] -->|Live-range splitting via UnionFind| ILVar
        Inlining["ILInlining\n(ICSharpCode.Decompiler.IL.Transforms.ILInlining)"] -->|stloc/ldloc collapsing| ILVar
        CopyProp["CopyPropagation\n(ICSharpCode.Decompiler.IL.Transforms.CopyPropagation)"] -->|Removes redundant copies| ILVar
        RemoveDead["RemoveDeadVariableInit\n(ICSharpCode.Decompiler.IL.Transforms.RemoveDeadVariableInit)"] -->|Cleans up dead stores| ILVar
    end

    subgraph "Naming & Scoping Stage (ICSharpCode.Decompiler.IL.Transforms)"
        AssignNames["AssignVariableNames\n(ICSharpCode.Decompiler.IL.Transforms.AssignVariableNames)"] -->|Heuristic naming| ILVar
        DeclareVars["DeclareVariables\n(ICSharpCode.Decompiler.CSharp.Transforms.DeclareVariables)"] -->|Determines Scope| CSharpAST["CSharp Syntax AST\n(ICSharpCode.Decompiler.CSharp.Syntax)"]
    end

    ILReader --> SplitVar
    SplitVar --> Inlining
    Inlining --> CopyProp
    CopyProp --> RemoveDead
    RemoveDead --> AssignNames
    AssignNames --> DeclareVars
```
Sources: [ICSharpCode.Decompiler/IL/ILVariable.cs:116-151](), [ICSharpCode.Decompiler/IL/Transforms/SplitVariables.cs:32-47](), [ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs:39-60](), [ICSharpCode.Decompiler/CSharp/Transforms/DeclareVariables.cs:39-50](), [ICSharpCode.Decompiler/IL/Transforms/RemoveDeadVariableInit.cs:35-45]()

## Variable Detection and Splitting

In IL, a single local variable slot (e.g., `ldloc.0`) might be reused for entirely different purposes in different parts of a method. ILSpy uses `SplitVariables` to separate these into distinct `ILVariable` instances based on their live ranges.

### SplitVariables
This transform uses a Union-Find logic (implemented via `GroupStores`) to group variable loads and stores that belong to the same value flow [ICSharpCode.Decompiler/IL/Transforms/SplitVariables.cs:36-47]().
- **Candidate Selection**: It specifically targets `VariableKind.Local` and certain `StackSlot` variables that were previously locals (e.g., in async functions) [ICSharpCode.Decompiler/IL/Transforms/SplitVariables.cs:49-77]().
- **Address Usage Analysis**: It tracks how `ldloca` (load local address) is used via `DetermineAddressUse` to ensure that variables whose addresses are leaked or used in complex ways are not incorrectly split [ICSharpCode.Decompiler/IL/Transforms/SplitVariables.cs:103-144]().
- **Ref Local Support**: The analysis supports limited forms of ref locals, specifically those initialized with `ldloca target; stloc ref_local` [ICSharpCode.Decompiler/IL/Transforms/SplitVariables.cs:120-140]().

Sources: [ICSharpCode.Decompiler/IL/Transforms/SplitVariables.cs:32-77](), [ICSharpCode.Decompiler/IL/Transforms/SplitVariables.cs:103-144]()

## ILInlining and Dead Code Removal

`ILInlining` attempts to eliminate temporary variables by "inlining" the expression assigned to a variable directly into its point of use. This is complemented by `RemoveDeadVariableInit` and `CopyPropagation`.

### RemoveDeadVariableInit
This transform performs data-flow analysis using `DefiniteAssignmentVisitor` to identify and remove dead stores [ICSharpCode.Decompiler/IL/Transforms/RemoveDeadVariableInit.cs:98]().
- **Uninitialized Usage**: It resets the `UsesInitialValue` flag for variables that are definitely assigned before every use [ICSharpCode.Decompiler/IL/Transforms/RemoveDeadVariableInit.cs:98]().
- **Redundant Initializations**: In `async` or `yield return` methods, it removes useless `null` assignments generated by compilers [ICSharpCode.Decompiler/IL/Transforms/RemoveDeadVariableInit.cs:43-45]().

### Copy Propagation
`CopyPropagation` removes redundant assignments by replacing loads of a variable with the original value if it is safe to do so [ICSharpCode.Decompiler/IL/Transforms/CopyPropagation.cs:37-45]().
- **Safety Checks**: The function `CanPerformCopyPropagation` prevents moving instructions that might throw exceptions (like `LdElema` or `LdFlda`) if `UseRefLocalsForAccurateOrderOfEvaluation` is enabled [ICSharpCode.Decompiler/IL/Transforms/CopyPropagation.cs:118-120]().

Sources: [ICSharpCode.Decompiler/IL/Transforms/RemoveDeadVariableInit.cs:35-98](), [ICSharpCode.Decompiler/IL/Transforms/CopyPropagation.cs:37-98](), [ICSharpCode.Decompiler/IL/Transforms/CopyPropagation.cs:100-144]()

## Variable Name Assignment

The `AssignVariableNames` class provides human-readable names to `ILVariable` instances using a hierarchy of heuristics.

### Naming Heuristics
1. **Metadata Names**: If the IL contains variable names from PDBs, these are prioritized.
2. **Type-Based Defaults**: If no usage-based name is found, a name is chosen based on `typeNameToVariableNameDict` [ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs:40-56]().

| Type | Name | Source |
| :--- | :--- | :--- |
| `System.Boolean` | `flag` | [ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs:41]() |
| `System.Int32` | `num` | [ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs:45]() |
| `System.String` | `text` | [ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs:53]() |
| `System.Object` | `obj` | [ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs:54]() |
| `System.Char` | `c` | [ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs:55]() |

### Loop Counters
Variables used in `for` loops are identified by scanning for increment patterns in `BlockContainer` blocks of kind `For` [ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs:92-100](). These are automatically assigned conventional names like `i`, `j`, `k` up to `n` [ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs:60-61]().

Sources: [ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs:40-56](), [ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs:86-101]()

## Variable Declaration and Scoping

The final placement of variable declarations in the C# output is handled by `DeclareVariables`.

### DeclareVariables Transform
This transform decides where to place the `VariableDeclarationStatement` by analyzing the first use and common parents of all uses.
- **Insertion Points**: It uses an `InsertionPoint` struct to track the nesting level and the node before which a declaration should be inserted [ICSharpCode.Decompiler/CSharp/Transforms/DeclareVariables.cs:46-75]().
- **Default Initialization**: The transform determines if a variable needs a default value (e.g., `int x = 0;`) or a `[SkipLocalsInit]` style declaration based on `ILVariable.UsesInitialValue` [ICSharpCode.Decompiler/CSharp/Transforms/DeclareVariables.cs:124-138]().
- **Collision Resolution**: It resolves name collisions when multiple variables with the same name are moved into the same scope via `ResolveCollisions` [ICSharpCode.Decompiler/CSharp/Transforms/DeclareVariables.cs:159-160]().

Title: "C# Variable Declaration Classes and Mapping"
```mermaid
graph TD
    Root["DeclareVariables.Run(rootNode, context)\n(ICSharpCode.Decompiler.CSharp.Transforms.DeclareVariables)"] --> FindIP["FindInsertionPoints"]
    FindIP --> Resolve["ResolveCollisions"]
    Resolve --> InsertDec["InsertDeconstructionVariableDeclarations"]
    InsertDec --> InsertVar["InsertVariableDeclarations"]
    
    subgraph "VariableToDeclare Entity Mapping"
        VTD["VariableToDeclare\n(ICSharpCode.Decompiler.CSharp.Transforms.DeclareVariables.VariableToDeclare)"]
        VTD --- ILV["ILVariable Reference\n(ICSharpCode.Decompiler.IL.ILVariable)"]
        VTD --- IP["InsertionPoint\n(ICSharpCode.Decompiler.CSharp.Transforms.DeclareVariables.InsertionPoint)"]
        VTD --- Init["VariableInitKind\n(None / NeedsDefaultValue / NeedsSkipInit)"]
    end
```
Sources: [ICSharpCode.Decompiler/CSharp/Transforms/DeclareVariables.cs:39-143](), [ICSharpCode.Decompiler/CSharp/Transforms/DeclareVariables.cs:149-169](), [ICSharpCode.Decompiler/CSharp/Transforms/PatternStatementTransform.cs:40-61]()

---

# Page: Control Flow Transformations

# Control Flow Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler.Tests/TestCases/Correctness/Switch.cs](ICSharpCode.Decompiler.Tests/TestCases/Correctness/Switch.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/GuessAccessors.cs](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/GuessAccessors.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/GuessAccessors.il](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/GuessAccessors.il)
- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Unsafe.cs](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Unsafe.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Unsafe.il](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Unsafe.il)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/ExceptionHandling.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/ExceptionHandling.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/Loops.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/Loops.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/ReduceNesting.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/ReduceNesting.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/Switch.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/Switch.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/SwitchExpressions.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/SwitchExpressions.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/UnsafeCode.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/UnsafeCode.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/VariableNaming.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/VariableNaming.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/VariableNamingWithoutSymbols.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/VariableNamingWithoutSymbols.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/VBPretty/.gitignore](ICSharpCode.Decompiler.Tests/TestCases/VBPretty/.gitignore)
- [ICSharpCode.Decompiler.Tests/TestCases/VBPretty/Async.cs](ICSharpCode.Decompiler.Tests/TestCases/VBPretty/Async.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/VBPretty/Async.vb](ICSharpCode.Decompiler.Tests/TestCases/VBPretty/Async.vb)
- [ICSharpCode.Decompiler.Tests/TestCases/VBPretty/VBCompoundAssign.cs](ICSharpCode.Decompiler.Tests/TestCases/VBPretty/VBCompoundAssign.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/VBPretty/VBCompoundAssign.vb](ICSharpCode.Decompiler.Tests/TestCases/VBPretty/VBCompoundAssign.vb)
- [ICSharpCode.Decompiler/CSharp/Transforms/AddCheckedBlocks.cs](ICSharpCode.Decompiler/CSharp/Transforms/AddCheckedBlocks.cs)
- [ICSharpCode.Decompiler/CSharp/Transforms/IAstTransform.cs](ICSharpCode.Decompiler/CSharp/Transforms/IAstTransform.cs)
- [ICSharpCode.Decompiler/CSharp/Transforms/IntroduceUnsafeModifier.cs](ICSharpCode.Decompiler/CSharp/Transforms/IntroduceUnsafeModifier.cs)
- [ICSharpCode.Decompiler/FlowAnalysis/ControlFlowNode.cs](ICSharpCode.Decompiler/FlowAnalysis/ControlFlowNode.cs)
- [ICSharpCode.Decompiler/IL/ControlFlow/ConditionDetection.cs](ICSharpCode.Decompiler/IL/ControlFlow/ConditionDetection.cs)
- [ICSharpCode.Decompiler/IL/ControlFlow/ControlFlowGraph.cs](ICSharpCode.Decompiler/IL/ControlFlow/ControlFlowGraph.cs)
- [ICSharpCode.Decompiler/IL/ControlFlow/ControlFlowSimplification.cs](ICSharpCode.Decompiler/IL/ControlFlow/ControlFlowSimplification.cs)
- [ICSharpCode.Decompiler/IL/ControlFlow/DetectPinnedRegions.cs](ICSharpCode.Decompiler/IL/ControlFlow/DetectPinnedRegions.cs)
- [ICSharpCode.Decompiler/IL/ControlFlow/ExitPoints.cs](ICSharpCode.Decompiler/IL/ControlFlow/ExitPoints.cs)
- [ICSharpCode.Decompiler/IL/ControlFlow/LoopDetection.cs](ICSharpCode.Decompiler/IL/ControlFlow/LoopDetection.cs)
- [ICSharpCode.Decompiler/IL/ControlFlow/RemoveRedundantReturn.cs](ICSharpCode.Decompiler/IL/ControlFlow/RemoveRedundantReturn.cs)
- [ICSharpCode.Decompiler/IL/ControlFlow/SwitchAnalysis.cs](ICSharpCode.Decompiler/IL/ControlFlow/SwitchAnalysis.cs)
- [ICSharpCode.Decompiler/IL/ControlFlow/SwitchDetection.cs](ICSharpCode.Decompiler/IL/ControlFlow/SwitchDetection.cs)
- [ICSharpCode.Decompiler/IL/PointerArithmeticOffset.cs](ICSharpCode.Decompiler/IL/PointerArithmeticOffset.cs)
- [ICSharpCode.Decompiler/IL/Transforms/HighLevelLoopTransform.cs](ICSharpCode.Decompiler/IL/Transforms/HighLevelLoopTransform.cs)
- [ICSharpCode.Decompiler/IL/Transforms/ReduceNestingTransform.cs](ICSharpCode.Decompiler/IL/Transforms/ReduceNestingTransform.cs)
- [ICSharpCode.Decompiler/IL/Transforms/SwitchOnNullableTransform.cs](ICSharpCode.Decompiler/IL/Transforms/SwitchOnNullableTransform.cs)
- [ICSharpCode.Decompiler/IL/Transforms/SwitchOnStringTransform.cs](ICSharpCode.Decompiler/IL/Transforms/SwitchOnStringTransform.cs)

</details>



## Purpose and Scope

This page documents the control flow reconstruction and transformation system in `ICSharpCode.Decompiler`. During compilation, high-level C# control structures (such as `while`, `for`, `foreach`, `do-while`, `switch`, `if-else`, and `fixed` blocks) are flattened into basic blocks and conditional or unconditional branch instructions in IL. The decompilation pipeline reverses this process, transforming flat ILAst instructions back into structured, readable control flow constructs.

The primary components covered on this page include:
- `LoopDetection` and `HighLevelLoopTransform` (loop reconstruction)
- `ConditionDetection` (conditional branching and short-circuit logic)
- `SwitchDetection`, `SwitchAnalysis`, and `SwitchOnStringTransform` (switch statements and string switches)
- `ReduceNestingTransform` and `ControlFlowSimplification` (nesting reduction and dead-code/branch cleanup)
- `ExitPoints` (termination and control-transfer tracking)
- `DetectPinnedRegions` (reconstruction of `fixed` blocks from pinned local variables)

Sources:
- [ICSharpCode.Decompiler/IL/ControlFlow/LoopDetection.cs:30-45]()
- [ICSharpCode.Decompiler/IL/ControlFlow/ConditionDetection.cs:30-40]()
- [ICSharpCode.Decompiler/IL/ControlFlow/SwitchDetection.cs:32-40]()
- [ICSharpCode.Decompiler/IL/Transforms/SwitchOnStringTransform.cs:31-35]()
- [ICSharpCode.Decompiler/IL/Transforms/HighLevelLoopTransform.cs:29-35]()
- [ICSharpCode.Decompiler/IL/Transforms/ReduceNestingTransform.cs:29-45]()
- [ICSharpCode.Decompiler/IL/ControlFlow/DetectPinnedRegions.cs:30-58]()

---

## Control Flow Transformation Pipeline

The decompilation engine processes ILAst through a sequence of passes designed to elevate raw branches into structured scopes (`BlockContainer` instances with specific `ContainerKind` values).

```mermaid
flowchart TD
    subgraph "ControlFlowPipeline"
        DetectPinnedRegions["DetectPinnedRegions.Run"] --> ControlFlowSimplification["ControlFlowSimplification.Run"]
        ControlFlowSimplification --> LoopDetection["LoopDetection.Run"]
        LoopDetection --> ConditionDetection["ConditionDetection.Run"]
        ConditionDetection --> SwitchDetection["SwitchDetection.Run"]
        SwitchDetection --> SwitchOnStringTransform["SwitchOnStringTransform.Run"]
        SwitchOnStringTransform --> HighLevelLoopTransform["HighLevelLoopTransform.Run"]
        HighLevelLoopTransform --> ReduceNestingTransform["ReduceNestingTransform.Run"]
    end
```

Sources:
- [ICSharpCode.Decompiler/IL/ControlFlow/DetectPinnedRegions.cs:60-94]()
- [ICSharpCode.Decompiler/IL/ControlFlow/ControlFlowSimplification.cs:44-60]()
- [ICSharpCode.Decompiler/IL/ControlFlow/LoopDetection.cs:60-128]()
- [ICSharpCode.Decompiler/IL/ControlFlow/ConditionDetection.cs:58-80]()
- [ICSharpCode.Decompiler/IL/ControlFlow/SwitchDetection.cs:135-167]()
- [ICSharpCode.Decompiler/IL/Transforms/SwitchOnStringTransform.cs:39-129]()
- [ICSharpCode.Decompiler/IL/Transforms/HighLevelLoopTransform.cs:37-54]()
- [ICSharpCode.Decompiler/IL/Transforms/ReduceNestingTransform.cs:46-55]()

---

## Loop Detection and High-Level Loops

### Loop Detection (`LoopDetection.cs`)
The `LoopDetection` class runs early as an `IBlockTransform` over basic blocks [ICSharpCode.Decompiler/IL/ControlFlow/LoopDetection.cs:40-60](). It inspects the Control Flow Graph (CFG) for back-edges where a node `t` branches to a header `h` that dominates `t` [ICSharpCode.Decompiler/IL/ControlFlow/LoopDetection.cs:82-93](). 
- When a natural loop is identified, it constructs a nested `BlockContainer` with `ContainerKind.Loop` [ICSharpCode.Decompiler/IL/ControlFlow/LoopDetection.cs:126-127]().
- `IncludeNestedContainers` ensures that blocks belonging to inner loops or switches are properly encapsulated within outer loops to maintain strict well-nested structures [ICSharpCode.Decompiler/IL/ControlFlow/LoopDetection.cs:143-150]().

### High-Level Loop Reconstruction (`HighLevelLoopTransform.cs`)
Once plain loops are represented as container nodes, `HighLevelLoopTransform` refines them into specific C# constructs [ICSharpCode.Decompiler/IL/Transforms/HighLevelLoopTransform.cs:33-54]():
- **While Loops**: Matches structures where the entry block begins with an `if (!condition) leave loop-container` and inverts the check into a `while (condition)` loop [ICSharpCode.Decompiler/IL/Transforms/HighLevelLoopTransform.cs:56-90]().
- **For Loops**: If settings permit, transforms eligible `while` loops into `for` loops by identifying initializer statements and increment blocks [ICSharpCode.Decompiler/IL/Transforms/HighLevelLoopTransform.cs:47-48]().
- **Do-While Loops**: Identifies conditional branches at the end of the loop body that jump back to the entry point, converting them to `do { ... } while (condition);` [ICSharpCode.Decompiler/IL/Transforms/HighLevelLoopTransform.cs:51,157-180]().

```mermaid
flowchart TD
    subgraph "LoopReconstructionSpace"
        CFG["ControlFlowGraph"] --> LoopDetect["LoopDetection.Run"]
        LoopDetect --> LoopContainer["BlockContainer (ContainerKind.Loop)"]
        LoopContainer --> HighLevel["HighLevelLoopTransform.Run"]
        HighLevel --> While["ContainerKind.While"]
        HighLevel --> DoWhile["ContainerKind.DoWhile"]
        HighLevel --> For["ContainerKind.For"]
    end
```

Sources:
- [ICSharpCode.Decompiler/IL/ControlFlow/LoopDetection.cs:40-150]()
- [ICSharpCode.Decompiler/IL/Transforms/HighLevelLoopTransform.cs:33-180]()

---

## Condition Detection and Short-Circuiting

The `ConditionDetection` class transforms basic blocks into extended basic blocks by analyzing conditional branch patterns (`IfInstruction`) [ICSharpCode.Decompiler/IL/ControlFlow/ConditionDetection.cs:30-80]().

Key mechanisms implemented in `ConditionDetection.cs`:
- **Branch Inlining**: `InlineTrueBranch` and `InlineExitBranch` absorb dominated basic blocks into the `then` or `else` clauses of an `IfInstruction` [ICSharpCode.Decompiler/IL/ControlFlow/ConditionDetection.cs:106-159]().
- **Short-Circuit Introduction**: `IntroduceShortCircuit` collapses nested conditional statements into single boolean expressions using logical operators (`&&`, `||`) [ICSharpCode.Decompiler/IL/ControlFlow/ConditionDetection.cs:92]().
- **Block Exit Selection**: `PickBetterBlockExit` and `OrderIfBlocks` normalize branch ordering to mirror source-level branching logic [ICSharpCode.Decompiler/IL/ControlFlow/ConditionDetection.cs:89-95]().

Sources:
- [ICSharpCode.Decompiler/IL/ControlFlow/ConditionDetection.cs:30-160]()

---

## Switch Reconstruction and String Switches

### Sparse Integer Switches (`SwitchDetection.cs`, `SwitchAnalysis.cs`)
C# switch statements over integers are frequently compiled into sparse comparison trees or jump tables when values are non-contiguous [ICSharpCode.Decompiler/IL/ControlFlow/SwitchDetection.cs:31-38](). 
- `SwitchDetection` uses `SwitchAnalysis` to scan sequences of conditional branches testing a common variable [ICSharpCode.Decompiler/IL/ControlFlow/SwitchAnalysis.cs:11-401]().
- It simplifies these patterns into a unified ILAst `SwitchInstruction` [ICSharpCode.Decompiler/IL/ControlFlow/SwitchDetection.cs:39-45]().
- It uses `LoopContext` to resolve whether branch instructions within switch cases represent `break` or `continue` statements by inspecting the dominator tree [ICSharpCode.Decompiler/IL/ControlFlow/SwitchDetection.cs:58-133]().

### String Switches (`SwitchOnStringTransform.cs`)
C# compiler implementations (legacy CSC, Roslyn, C# 1.0) implement string switches using several distinct patterns:
- **Hashtable initializers**: Legacy patterns using compiler-generated `Hashtable` fields and null checks scanned by `ScanHashtableInitializerBlocks` and matched via `MatchLegacySwitchOnStringWithHashtable` [ICSharpCode.Decompiler/IL/Transforms/SwitchOnStringTransform.cs:67-71,131-162]().
- **Dictionary lookups**: `MatchLegacySwitchOnStringWithDict` [ICSharpCode.Decompiler/IL/Transforms/SwitchOnStringTransform.cs:72-76]().
- **Roslyn String Switches**: `MatchRoslynSwitchOnstring` and `MatchRoslynSwitchOnStringUsingLengthAndChar`, which analyze hash computations and string length checks [ICSharpCode.Decompiler/IL/Transforms/SwitchOnStringTransform.cs:77-86]().

```mermaid
flowchart TD
    subgraph "SwitchTransformationSpace"
        BlockInsts["Block.Instructions"] --> SwitchDetect["SwitchDetection.Run"]
        SwitchDetect --> SwitchAnalysis["SwitchAnalysis.AnalyzeBlock"]
        SwitchAnalysis --> SparseInt["Sparse Integer Switch"]
        BlockInsts --> StringTransform["SwitchOnStringTransform.Run"]
        StringTransform --> RoslynMatch["MatchRoslynSwitchOnString"]
        StringTransform --> DictMatch["MatchLegacySwitchOnStringWithDict"]
        StringTransform --> HashMatch["MatchLegacySwitchOnStringWithHashtable"]
        RoslynMatch --> FinalSwitch["SwitchInstruction"]
        DictMatch --> FinalSwitch
        HashMatch --> FinalSwitch
        SparseInt --> FinalSwitch
    end
```

Sources:
- [ICSharpCode.Decompiler/IL/ControlFlow/SwitchDetection.cs:31-170]()
- [ICSharpCode.Decompiler/IL/Transforms/SwitchOnStringTransform.cs:32-162]()
- [ICSharpCode.Decompiler/IL/ControlFlow/SwitchAnalysis.cs:11-50]()

---

## Nesting Reduction and Optimization

### Reduce Nesting Transform (`ReduceNestingTransform.cs`)
Aggressive inlining during condition and switch detection can lead to excessive indentation (the "arrow anti-pattern") when entire method remainders are placed inside `else` or `default` blocks [ICSharpCode.Decompiler/IL/Transforms/ReduceNestingTransform.cs:29-41]().
- `ReduceNestingTransform` visits `BlockContainer` structures and duplicates keyword exits (`return`, `break`, `continue`) from trailing positions into preceding `if` or `switch` branches [ICSharpCode.Decompiler/IL/Transforms/ReduceNestingTransform.cs:46-119]().
- This allows `else` blocks and default cases to be un-nested and placed sequentially after the conditional construct [ICSharpCode.Decompiler/IL/Transforms/ReduceNestingTransform.cs:32-41]().
- It also handles `EliminateRedundantTryFinally` on exception handling nodes [ICSharpCode.Decompiler/IL/Transforms/ReduceNestingTransform.cs:51-54]().

### Control Flow Simplification (`ControlFlowSimplification.cs`)
Prior to control flow detection, `ControlFlowSimplification` cleans up low-level artifacts:
- Removes `nop` instructions and dead stack stores [ICSharpCode.Decompiler/IL/ControlFlow/ControlFlowSimplification.cs:50-51]().
- Inlines variables in return blocks (`v = <inst>; ret(v)` -> `ret(<inst>)`) [ICSharpCode.Decompiler/IL/ControlFlow/ControlFlowSimplification.cs:114-136]().
- Simplifies chains of branches (`branch -> branch` to direct target jumps) [ICSharpCode.Decompiler/IL/ControlFlow/ControlFlowSimplification.cs:138-161]().

### Exit Points (`ExitPoints.cs`)
The `ExitPoints` helper analysis identifies terminal instructions (`Leave`, `Return`, `Throw`) within blocks to determine valid control-transfer boundaries [ICSharpCode.Decompiler/IL/ControlFlow/ExitPoints.cs:25-50]().

Sources:
- [ICSharpCode.Decompiler/IL/Transforms/ReduceNestingTransform.cs:29-155]()
- [ICSharpCode.Decompiler/IL/ControlFlow/ControlFlowSimplification.cs:40-169]()
- [ICSharpCode.Decompiler/IL/ControlFlow/ExitPoints.cs:25-50]()

---

## Pinned Regions Detection (`DetectPinnedRegions.cs`)

IL uses `pinned` local variables (`VariableKind.PinnedLocal`) to prevent the Garbage Collector from relocating objects referenced in `fixed` statements [ICSharpCode.Decompiler/IL/ControlFlow/DetectPinnedRegions.cs:30-56]().
- Because `fixed` blocks are strictly scoped in C#, `DetectPinnedRegions` runs early (before `LoopDetection`) to identify the span of instructions affected by a pin [ICSharpCode.Decompiler/IL/ControlFlow/DetectPinnedRegions.cs:51-54]().
- `SplitBlocksAtWritesToPinnedLocals` ensures that every write to a pinned local is isolated by unconditional branch boundaries, making region extraction robust [ICSharpCode.Decompiler/IL/ControlFlow/DetectPinnedRegions.cs:100-156]().
- It detects array-to-pointer conversions and custom pinnable reference patterns (`GetPinnableReference`) [ICSharpCode.Decompiler/IL/ControlFlow/DetectPinnedRegions.cs:67,158-168]().

Sources:
- [ICSharpCode.Decompiler/IL/ControlFlow/DetectPinnedRegions.cs:30-168]()

---

## Summary of Control Flow Mappings

| High-Level C# Construct | Underlying IL Pattern / Structure | Principal Transforming Class / Method |
| :--- | :--- | :--- |
| `while (cond) { ... }` | `if (!cond) br exit` at loop head | `HighLevelLoopTransform.MatchWhileLoop` [ICSharpCode.Decompiler/IL/Transforms/HighLevelLoopTransform.cs:45-90]() |
| `do { ... } while (cond);` | Conditional branch at block tail jumping to entry | `HighLevelLoopTransform.MatchDoWhileLoop` [ICSharpCode.Decompiler/IL/Transforms/HighLevelLoopTransform.cs:51,157-180]() |
| `switch (str) { ... }` | Hashtable lookups / helper method hash checks | `SwitchOnStringTransform.Run` [ICSharpCode.Decompiler/IL/Transforms/SwitchOnStringTransform.cs:39-129]() |
| `a && b` | Nested `if` instruction branching to same target | `ConditionDetection.IntroduceShortCircuit` [ICSharpCode.Decompiler/IL/ControlFlow/ConditionDetection.cs:92]() |
| `fixed (int* p = &arr[0]) { ... }` | Pinned local variable assignment and pointer conversion | `DetectPinnedRegions.Run` [ICSharpCode.Decompiler/IL/ControlFlow/DetectPinnedRegions.cs:60-94]() |
| Flattened `else` / `default` | Trailing keyword exit duplication | `ReduceNestingTransform.Run` [ICSharpCode.Decompiler/IL/Transforms/ReduceNestingTransform.cs:46-55]() |

Sources:
- [ICSharpCode.Decompiler/IL/Transforms/HighLevelLoopTransform.cs:45-180]()
- [ICSharpCode.Decompiler/IL/Transforms/SwitchOnStringTransform.cs:39-129]()
- [ICSharpCode.Decompiler/IL/ControlFlow/ConditionDetection.cs:92]()
- [ICSharpCode.Decompiler/IL/ControlFlow/DetectPinnedRegions.cs:60-94]()
- [ICSharpCode.Decompiler/IL/Transforms/ReduceNestingTransform.cs:46-55]()

---

# Page: Collection and Object Initializers

# Collection and Object Initializers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler.Tests/Helpers/RemoveCompilerAttribute.cs](ICSharpCode.Decompiler.Tests/Helpers/RemoveCompilerAttribute.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Correctness/ControlFlow.cs](ICSharpCode.Decompiler.Tests/TestCases/Correctness/ControlFlow.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Correctness/InitializerTests.cs](ICSharpCode.Decompiler.Tests/TestCases/Correctness/InitializerTests.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Correctness/Loops.cs](ICSharpCode.Decompiler.Tests/TestCases/Correctness/Loops.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Correctness/StringConcat.cs](ICSharpCode.Decompiler.Tests/TestCases/Correctness/StringConcat.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Correctness/Using.cs](ICSharpCode.Decompiler.Tests/TestCases/Correctness/Using.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Correctness/ValueTypeCall.cs](ICSharpCode.Decompiler.Tests/TestCases/Correctness/ValueTypeCall.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/CS73_StackAllocInitializers.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/CS73_StackAllocInitializers.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/CompoundAssignmentTest.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/CompoundAssignmentTest.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/InitializerTests.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/InitializerTests.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/Using.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/Using.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/YieldReturn.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/YieldReturn.cs)
- [ICSharpCode.Decompiler/CSharp/Transforms/PrettifyAssignments.cs](ICSharpCode.Decompiler/CSharp/Transforms/PrettifyAssignments.cs)
- [ICSharpCode.Decompiler/CSharp/Transforms/ReplaceMethodCallsWithOperators.cs](ICSharpCode.Decompiler/CSharp/Transforms/ReplaceMethodCallsWithOperators.cs)
- [ICSharpCode.Decompiler/IL/ILTypeExtensions.cs](ICSharpCode.Decompiler/IL/ILTypeExtensions.cs)
- [ICSharpCode.Decompiler/IL/Instructions/BinaryNumericInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/BinaryNumericInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/CompoundAssignmentInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/CompoundAssignmentInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/Conv.cs](ICSharpCode.Decompiler/IL/Instructions/Conv.cs)
- [ICSharpCode.Decompiler/IL/Instructions/LockInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/LockInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/StringToInt.cs](ICSharpCode.Decompiler/IL/Instructions/StringToInt.cs)
- [ICSharpCode.Decompiler/IL/Instructions/UsingInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/UsingInstruction.cs)
- [ICSharpCode.Decompiler/IL/Transforms/LockTransform.cs](ICSharpCode.Decompiler/IL/Transforms/LockTransform.cs)
- [ICSharpCode.Decompiler/IL/Transforms/TransformArrayInitializers.cs](ICSharpCode.Decompiler/IL/Transforms/TransformArrayInitializers.cs)
- [ICSharpCode.Decompiler/IL/Transforms/TransformAssignment.cs](ICSharpCode.Decompiler/IL/Transforms/TransformAssignment.cs)
- [ICSharpCode.Decompiler/IL/Transforms/TransformCollectionAndObjectInitializers.cs](ICSharpCode.Decompiler/IL/Transforms/TransformCollectionAndObjectInitializers.cs)
- [ICSharpCode.Decompiler/IL/Transforms/UsingTransform.cs](ICSharpCode.Decompiler/IL/Transforms/UsingTransform.cs)
- [ICSharpCode.Decompiler/TypeSystem/NullableType.cs](ICSharpCode.Decompiler/TypeSystem/NullableType.cs)
- [ICSharpCode.Decompiler/TypeSystem/TypeUtils.cs](ICSharpCode.Decompiler/TypeSystem/TypeUtils.cs)

</details>



This page documents how ILSpy transforms low-level IL instructions back into high-level C# initializers. It details the logic for reconstructing array, collection, and object initializers, as well as related patterns like compound assignments, `lock`, and `using` statements.

## Overview

Compilers decompose C# initializers into sequences of object creation followed by property setters or method calls. The IL transformation system identifies these patterns and collapses them back into a single high-level expression.

Key transformations covered:
- **Array Initializers**: Reconstructing `new T[] { ... }` from `stelem` sequences or `RuntimeHelpers.InitializeArray`.
- **Object/Collection Initializers**: Reconstructing `new T { Prop = val }` or `new T { val1, val2 }`.
- **Compound Assignments**: Reconstructing `x += y` or `x++`.
- **Resource Management**: Reconstructing `lock` and `using` blocks from `Monitor` calls and `try-finally` structures.

Sources: [ICSharpCode.Decompiler/IL/Transforms/TransformArrayInitializers.cs:34-35](), [ICSharpCode.Decompiler/IL/Transforms/TransformCollectionAndObjectInitializers.cs:33-36](), [ICSharpCode.Decompiler/IL/Transforms/TransformAssignment.cs:34-43]()

## Array Initializers

The `TransformArrayInitializers` class identifies patterns where an array is created and immediately populated.

### Implementation Logic
The transform runs through several specialized detection methods:
1. **`DoTransform`**: Handles single-dimensional arrays populated by `stelem` instructions or `RuntimeHelpers.InitializeArray` [ICSharpCode.Decompiler/IL/Transforms/TransformArrayInitializers.cs:61-62]().
2. **`DoTransformMultiDim`**: Handles multi-dimensional array initializers [ICSharpCode.Decompiler/IL/Transforms/TransformArrayInitializers.cs:48-48]().
3. **`DoTransformStackAllocInitializer`**: Reconstructs initializers for `stackalloc` memory, particularly for C# 7.3+ patterns [ICSharpCode.Decompiler/IL/Transforms/TransformArrayInitializers.cs:50-51]().
4. **`TransformSpanTArrayInitialization`**: Detects modern patterns where a `Span<T>` constructor is called with a pointer to static data and a size [ICSharpCode.Decompiler/IL/Transforms/TransformArrayInitializers.cs:138-149]().

### RuntimeHelpers.InitializeArray
For performance, compilers often store array data in a metadata field (RVA). ILSpy detects `call InitializeArray(array, handle)` and extracts the raw bytes from the PE file using `field.GetInitialValue` to reconstruct the C# literal [ICSharpCode.Decompiler/IL/Transforms/TransformArrayInitializers.cs:67-76](), [ICSharpCode.Decompiler/IL/Transforms/TransformArrayInitializers.cs:145-147]().

Sources: [ICSharpCode.Decompiler/IL/Transforms/TransformArrayInitializers.cs:35-150]()

## Collection and Object Initializers

The `TransformCollectionAndObjectInitializers` class processes `Block` instructions to find `stloc(v, newobj)` patterns followed by mutations of `v`.

### Detection Flow
The transform scans following statements to determine if they belong to the initializer:
- **Object Initializer**: Detected if subsequent instructions are property setters (`callvirt set_Prop`) or field assignments (`stfld`) on the target variable [ICSharpCode.Decompiler/IL/Transforms/TransformCollectionAndObjectInitializers.cs:67-96]().
- **Collection Initializer**: Detected if subsequent instructions are `Add` method calls [ICSharpCode.Decompiler/IL/Transforms/TransformCollectionAndObjectInitializers.cs:72-121]().
- **With Initializer**: Handles C# 9.0 `with` expressions by detecting record clone method calls (`HandleEmptyWith`) [ICSharpCode.Decompiler/IL/Transforms/TransformCollectionAndObjectInitializers.cs:42-61]().

### Initialization Architecture Diagram
The following diagram bridges natural language concepts to the underlying code entities in `TransformCollectionAndObjectInitializers`.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        NL_Obj["Object Initializer"]
        NL_Coll["Collection Initializer"]
        NL_With["Record With-Expression"]
    end

    subgraph "Code Entity Space"
        CE_Transform["TransformCollectionAndObjectInitializers.Run"] --> CE_Match["MatchStLoc(out v, out initInst)"]
        CE_Match --> CE_NewObj["NewObj / DefaultValue"]
        CE_NewObj --> CE_Kind{BlockKind}
        CE_Kind -- "Property Setters" --> CE_ObjBlock["BlockKind.ObjectInitializer"]
        CE_Kind -- "Add() Method Calls" --> CE_CollBlock["BlockKind.CollectionInitializer"]
        CE_Kind -- "Clone / With Pattern" --> CE_WithBlock["BlockKind.WithInitializer"]
    end

    NL_Obj --> CE_ObjBlock
    NL_Coll --> CE_CollBlock
    NL_With --> CE_WithBlock
```

Sources: [ICSharpCode.Decompiler/IL/Transforms/TransformCollectionAndObjectInitializers.cs:35-137]()

## Assignments and Operators

`TransformAssignment` merges separate load, operate, and store instructions into compound assignments or increment/decrement operators.

### Key Functions
- **`TransformInlineAssignmentStObjOrCall`**: Handles inline assignments to fields or properties (e.g., `M(this.field = value)`) by identifying `stobj` or property setter calls [ICSharpCode.Decompiler/IL/Transforms/TransformAssignment.cs:103-179]().
- **`NumericCompoundAssign`**: An instruction type that represents operations like `+=` or `-=`. It tracks the `Operator` (e.g., `BinaryNumericOperator.Add`) and `EvalMode` (NewValue vs OldValue) [ICSharpCode.Decompiler/IL/Instructions/CompoundAssignmentInstruction.cs:130-172]().
- **`ReplaceMethodCallsWithOperators`**: Replaces specific method calls like `String.Concat` with binary operators (`+`) [ICSharpCode.Decompiler/CSharp/Transforms/ReplaceMethodCallsWithOperators.cs:63-102]().

### Implicit Truncation
The transform checks if an assignment implicitly truncates data (e.g., assigning an `int` to a `short`). If truncation changes the value (`ImplicitTruncationResult.ValueChanged`), the compound assignment is aborted to preserve semantic correctness [ICSharpCode.Decompiler/IL/Transforms/TransformAssignment.cs:109-113](), [ICSharpCode.Decompiler/IL/Transforms/TransformAssignment.cs:159-164]().

Sources: [ICSharpCode.Decompiler/IL/Transforms/TransformAssignment.cs:34-179](), [ICSharpCode.Decompiler/IL/Instructions/CompoundAssignmentInstruction.cs:28-172](), [ICSharpCode.Decompiler/CSharp/Transforms/ReplaceMethodCallsWithOperators.cs:37-102]()

## Lock and Using Transforms

These transforms reconstruct high-level block scopes from `try-finally` structures.

### Using Reconstruction
`UsingTransform` identifies `try-finally` blocks where the `finally` block calls `IDisposable.Dispose()` [ICSharpCode.Decompiler/IL/Transforms/UsingTransform.cs:25-52]().
- **Standard Using**: Reconstructs `using (resourceExpression) { ... }` from a `StLoc` followed by a `TryFinally` where the `FinallyBlock` matches the dispose pattern [ICSharpCode.Decompiler/IL/Transforms/UsingTransform.cs:80-121]().
- **VB Using**: Handles VB.NET specific variable initialization placement inside the try block via `TransformUsingVB` [ICSharpCode.Decompiler/IL/Transforms/UsingTransform.cs:149-176]().
- **Async Using**: Handles `await using` by looking for `IAsyncDisposable.DisposeAsync()` patterns [ICSharpCode.Decompiler/IL/Transforms/UsingTransform.cs:46-50]().

### Resource Block Architecture Diagram
The diagram below maps natural language constructs to the corresponding AST transformation classes and instructions.

```mermaid
graph TD
    subgraph "Natural Language Concept"
        NL_Using["using Statement / await using"]
        NL_Lock["lock statement"]
    end

    subgraph "Code Entity Space"
        CE_UsingTransform["UsingTransform.Run"] --> CE_TUsing["TransformUsing"]
        CE_UsingTransform --> CE_TVB["TransformUsingVB"]
        CE_UsingTransform --> CE_TAsync["TransformAsyncUsing"]
        CE_TUsing --> CE_Inst["UsingInstruction"]
        CE_TVB --> CE_Inst
        CE_TAsync --> CE_Inst

        CE_LockTransform["LockTransform"] --> CE_LockInst["LockInstruction"]
    end

    NL_Using --> CE_Inst
    NL_Lock --> CE_LockInst
```

Sources: [ICSharpCode.Decompiler/IL/Transforms/UsingTransform.cs:25-121](), [ICSharpCode.Decompiler/IL/Instructions/UsingInstruction.cs:1-30](), [ICSharpCode.Decompiler/IL/Instructions/LockInstruction.cs:1-30]()

## Nullable and Operator Lifting

ILSpy simplifies null-related logic into modern C# operators through specialized instruction properties:
- **Binary Numeric Lifting**: `BinaryNumericInstruction` supports `IsLifted`, allowing binary operators on `Nullable<T>` types by automatically unwrapping, calculating, and re-wrapping nullable results [ICSharpCode.Decompiler/IL/Instructions/BinaryNumericInstruction.cs:65-77]().
- **Conversion Lifting**: `Conv` supports `IsLifted` for nullable type conversions [ICSharpCode.Decompiler/IL/Instructions/Conv.cs:109-121]().

Sources: [ICSharpCode.Decompiler/IL/Instructions/BinaryNumericInstruction.cs:42-152](), [ICSharpCode.Decompiler/IL/Instructions/Conv.cs:95-121]()

---

# Page: Async and Iterator Support

# Async and Iterator Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler.Tests/TestCases/Correctness/Async.cs](ICSharpCode.Decompiler.Tests/TestCases/Correctness/Async.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/Async.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/Async.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/CustomTaskType.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/CustomTaskType.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/Discards.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/Discards.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/OutVariables.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/OutVariables.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/QualifierTests.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/QualifierTests.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/VBPretty/Issue3659.cs](ICSharpCode.Decompiler.Tests/TestCases/VBPretty/Issue3659.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/VBPretty/Issue3659.vb](ICSharpCode.Decompiler.Tests/TestCases/VBPretty/Issue3659.vb)
- [ICSharpCode.Decompiler/CSharp/Resolver/OverloadResolutionErrors.cs](ICSharpCode.Decompiler/CSharp/Resolver/OverloadResolutionErrors.cs)
- [ICSharpCode.Decompiler/IL/ControlFlow/AsyncAwaitDecompiler.cs](ICSharpCode.Decompiler/IL/ControlFlow/AsyncAwaitDecompiler.cs)
- [ICSharpCode.Decompiler/IL/ControlFlow/AwaitInCatchTransform.cs](ICSharpCode.Decompiler/IL/ControlFlow/AwaitInCatchTransform.cs)
- [ICSharpCode.Decompiler/IL/ControlFlow/AwaitInFinallyTransform.cs](ICSharpCode.Decompiler/IL/ControlFlow/AwaitInFinallyTransform.cs)
- [ICSharpCode.Decompiler/IL/ControlFlow/RuntimeAsyncExceptionRewriteTransform.cs](ICSharpCode.Decompiler/IL/ControlFlow/RuntimeAsyncExceptionRewriteTransform.cs)
- [ICSharpCode.Decompiler/IL/ControlFlow/StateRangeAnalysis.cs](ICSharpCode.Decompiler/IL/ControlFlow/StateRangeAnalysis.cs)
- [ICSharpCode.Decompiler/IL/ControlFlow/SymbolicExecution.cs](ICSharpCode.Decompiler/IL/ControlFlow/SymbolicExecution.cs)
- [ICSharpCode.Decompiler/IL/ControlFlow/YieldReturnDecompiler.cs](ICSharpCode.Decompiler/IL/ControlFlow/YieldReturnDecompiler.cs)
- [ICSharpCode.Decompiler/IL/Instructions/PatternMatching.cs](ICSharpCode.Decompiler/IL/Instructions/PatternMatching.cs)
- [ICSharpCode.Decompiler/IL/Transforms/DetectCatchWhenConditionBlocks.cs](ICSharpCode.Decompiler/IL/Transforms/DetectCatchWhenConditionBlocks.cs)
- [ICSharpCode.Decompiler/Semantics/OutVarResolveResult.cs](ICSharpCode.Decompiler/Semantics/OutVarResolveResult.cs)
- [ICSharpCode.Decompiler/Util/Interval.cs](ICSharpCode.Decompiler/Util/Interval.cs)

</details>



This page describes the technical implementation of ILSpy's recognition and decompilation of C# `async`/`await` and `yield return` state machines. These language features are lowered by compilers into complex state machine classes or structs containing dispatch loops, state fields, and explicit exception handling tables. ILSpy transforms this lowered IL back into high-level C# constructs.

## Overview and Architecture

The decompilation subsystem for async and iterator patterns resides primarily in the `ICSharpCode.Decompiler.IL.ControlFlow` namespace. It relies on pattern matching, symbolic execution, and state range analysis to map flattened control flow back into structured blocks, `try-catch-finally` constructs, and asynchronous statements.

Title: Async and Iterator Transform Architecture
```mermaid
flowchart TB
    subgraph "ICSharpCode.Decompiler.IL.ControlFlow"
        direction TB
        AAD["AsyncAwaitDecompiler"]
        YRD["YieldReturnDecompiler"]
        SRA["StateRangeAnalysis"]
        SE["SymbolicExecution"]
        AIC["AwaitInCatchTransform"]
        AIF["AwaitInFinallyTransform"]
        RAERT["RuntimeAsyncExceptionRewriteTransform"]
    end

    subgraph "ICSharpCode.Decompiler.IL"
        direction TB
        Function["ILFunction"] --> MatchAsync["AsyncAwaitDecompiler.Run"]
        Function --> MatchYield["YieldReturnDecompiler.Run"]
        MatchAsync --> SRA
        MatchYield --> SRA
        SRA --> SE
        Function --> AIC
        Function --> AIF
        Function --> RAERT
    end

    AAD --> MatchAsync
    YRD --> MatchYield
    SRA --> AVS["StateRangeAnalysisMode"]
```
Sources: [ICSharpCode.Decompiler/IL/ControlFlow/AsyncAwaitDecompiler.cs:38-158](), [ICSharpCode.Decompiler/IL/ControlFlow/YieldReturnDecompiler.cs:32-155](), [ICSharpCode.Decompiler/IL/ControlFlow/StateRangeAnalysis.cs:32-38]()

---

## Async/Await Decompilation (`AsyncAwaitDecompiler`)

The `AsyncAwaitDecompiler` class implements `IILTransform` and handles the detection and restructuring of C# 5+ async methods and C# 8+ asynchronous streams (`IAsyncEnumerable<T>` and `IAsyncEnumerator<T>`) [ICSharpCode.Decompiler/IL/ControlFlow/AsyncAwaitDecompiler.cs:38-41].

### Recognized Async Method Types
The decompiler categorizes async methods into the `AsyncMethodType` internal enum:
* `Void`: `async void` methods.
* `Task`: `async Task` methods.
* `TaskOfT`: `async Task<T>` methods.
* `AsyncEnumerator`: C# 8.0 `IAsyncEnumerator<T>` implementation.
* `AsyncEnumerable`: C# 8.0 `IAsyncEnumerable<T>` implementation.

Sources: [ICSharpCode.Decompiler/IL/ControlFlow/AsyncAwaitDecompiler.cs:89-96]()

### Transformation Pipeline
When `AsyncAwaitDecompiler.Run` executes, it performs the following steps:
1. **Pattern Detection**: `MatchTaskCreationPattern` checks whether the method initializes a compiler-generated state machine struct/class and invokes its builder (e.g., `AsyncTaskMethodBuilder.Start`).
2. **MoveNext Analysis**: `AnalyzeMoveNext` inspects the generated `MoveNext()` method on the state machine type, locating the state field, cached state variables, result variables, and try-catch structures.
3. **Control Flow Inlining**: The instructions from `MoveNext()` are integrated back into the original method body, mapping state-machine field loads/stores back to local variables representing parameters and local state.
4. **Exception and Finally Handling**: Specialized transforms like `AwaitInCatchTransform`, `AwaitInFinallyTransform`, and `RuntimeAsyncExceptionRewriteTransform` clean up the lowered exception dispatch patterns.

Sources: [ICSharpCode.Decompiler/IL/ControlFlow/AsyncAwaitDecompiler.cs:138-171]()

Title: Async Method Inlining Flow
```mermaid
graph TD
    subgraph "AsyncMethodExecution"
        Entry["ILFunction Entry"] --> MatchPattern["AsyncAwaitDecompiler.MatchTaskCreationPattern"]
        MatchPattern --> ValidStateMachine{"Is State Machine?"}
        ValidStateMachine -- Yes --> AnalyzeMove["AsyncAwaitDecompiler.AnalyzeMoveNext"]
        ValidStateMachine -- No --> ManualTransform["RuntimeAsyncManualAwaitTransform"]
        AnalyzeMove --> StateAnalysis["StateRangeAnalysis"]
        StateAnalysis --> InlineBody["InlineBodyOfMoveNext"]
        InlineBody --> Output["Structured C# AST"]
    end
```
Sources: [ICSharpCode.Decompiler/IL/ControlFlow/AsyncAwaitDecompiler.cs:149-165]()

---

## Iterator Decompilation (`YieldReturnDecompiler`)

The `YieldReturnDecompiler` transforms state machines implementing `IEnumerator<T>` or `IEnumerable<T>` back into iterator blocks containing `yield return` and `yield break` statements [ICSharpCode.Decompiler/IL/ControlFlow/YieldReturnDecompiler.cs:32-35].

### Core Phases of Iterator Transformation
1. **Enumerator Creation Matching**: `MatchEnumeratorCreationPattern` verifies that the method instantiates a compiler-generated enumerator class and calls its constructor, capturing parameter mappings [ICSharpCode.Decompiler/IL/ControlFlow/YieldReturnDecompiler.cs:143-153].
2. **Constructor and Property Analysis**: `AnalyzeCtor` and `AnalyzeCurrentProperty` identify the state field and the backing field of the `Current` property [ICSharpCode.Decompiler/IL/ControlFlow/YieldReturnDecompiler.cs:148-149].
3. **Exception Table Construction**: `ConstructExceptionTable` analyzes the `Dispose()` method of the enumerator to map state ranges to `try-finally` blocks [ICSharpCode.Decompiler/IL/ControlFlow/YieldReturnDecompiler.cs:151].
4. **MoveNext Reconstruction**: `AnalyzeMoveNext` reconstructs the loop structure and replaces state-switching branches with sequential blocks and yield points [ICSharpCode.Decompiler/IL/ControlFlow/YieldReturnDecompiler.cs:152].

Sources: [ICSharpCode.Decompiler/IL/ControlFlow/YieldReturnDecompiler.cs:121-155]()

---

## State Range Analysis and Symbolic Execution

Because both async and iterator state machines route execution via a central `state` field and a `switch` instruction, ILSpy uses symbolic execution to determine which blocks are reachable for specific state values [ICSharpCode.Decompiler/IL/ControlFlow/StateRangeAnalysis.cs:41-52].

### StateRangeAnalysis and Modes
The `StateRangeAnalysis` class tracks state ranges across basic blocks. It operates under the `StateRangeAnalysisMode` enumeration [ICSharpCode.Decompiler/IL/ControlFlow/StateRangeAnalysis.cs:32-38]:
* `IteratorMoveNext`: Analyzing state transitions within an enumerator's `MoveNext()` method.
* `IteratorDispose`: Analyzing state transitions during enumerator disposal.
* `AsyncMoveNext`: Analyzing state transitions in an async state machine's `MoveNext()` method.
* `AwaitInFinally`: Tracing states across `finally` blocks containing `await`.

Key methods like `AssignStateRanges` propagate `LongSet` value ranges through instructions, evaluating conditional jumps and switch sections [ICSharpCode.Decompiler/IL/ControlFlow/StateRangeAnalysis.cs:115-164].

Sources: [ICSharpCode.Decompiler/IL/ControlFlow/StateRangeAnalysis.cs:32-164](), [ICSharpCode.Decompiler/IL/ControlFlow/SymbolicExecution.cs:1-50]()

Title: State Range Propagation
```mermaid
flowchart TB
    subgraph "ICSharpCode.Decompiler.IL.ControlFlow"
        direction TB
        SRA["StateRangeAnalysis.AssignStateRanges"]
        SEC["SymbolicEvaluationContext"]
        LS["LongSet (State Intervals)"]
        CFG["ControlFlowGraph / Basic Blocks"]
    end

    Start["Input ILInstruction & LongSet"] --> SRA
    SRA --> SEC
    SEC --> Eval["Evaluate Expressions (state + Constant)"]
    Eval --> LS
    LS --> CFG
    CFG --> TargetBlocks["Determine Reachable Block Targets"]
```
Sources: [ICSharpCode.Decompiler/IL/ControlFlow/StateRangeAnalysis.cs:115-164]()

---

## Advanced Transforms: Await in Catch/Finally and Runtime Async

Standard C# compilers lower `await` expressions inside `catch` and `finally` blocks into complex exception-dispatch flags and object-storage fields. ILSpy provides dedicated transforms to unwrap these constructs.

### Await in Catch and Finally Transforms
* **`AwaitInCatchTransform`**: Identifies where exceptions are stored in temporary variables across await yield points within catch blocks, re-establishing proper `try-catch` nesting and eliminating synthetic jump tables [ICSharpCode.Decompiler/IL/ControlFlow/AwaitInCatchTransform.cs:29-100].
* **`AwaitInFinallyTransform`**: Detects state machine patterns where `finally` execution is deferred or split across await boundaries, reconstructing clean `try-finally` blocks [ICSharpCode.Decompiler/IL/ControlFlow/AwaitInFinallyTransform.cs:28-120].
* **`RuntimeAsyncExceptionRewriteTransform`**: Reverses Roslyn's runtime-async lowering for try-catch-with-await and try-finally-with-await. It normalizes runtime-async catch filters, strips captured-object prefix machinery, and rewrites flag-based early returns back into structured control flow [ICSharpCode.Decompiler/IL/ControlFlow/RuntimeAsyncExceptionRewriteTransform.cs:29-124].

Sources: [ICSharpCode.Decompiler/IL/ControlFlow/AwaitInCatchTransform.cs:29-70](), [ICSharpCode.Decompiler/IL/ControlFlow/AwaitInFinallyTransform.cs:28-40](), [ICSharpCode.Decompiler/IL/ControlFlow/RuntimeAsyncExceptionRewriteTransform.cs:29-124]()

---

# Page: Lambdas, Closures and High-Level C# Features

# Lambdas, Closures and High-Level C# Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler.Tests/TestCases/Correctness/DeconstructionTests.cs](ICSharpCode.Decompiler.Tests/TestCases/Correctness/DeconstructionTests.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Correctness/NullPropagation.cs](ICSharpCode.Decompiler.Tests/TestCases/Correctness/NullPropagation.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/ConstructorInitializers.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/ConstructorInitializers.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/DeconstructionTests.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/DeconstructionTests.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/DelegateConstruction.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/DelegateConstruction.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/ExpressionTrees.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/ExpressionTrees.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/FixProxyCalls.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/FixProxyCalls.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/IndexRangeTest.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/IndexRangeTest.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/Issue3452.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/Issue3452.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/Issue3610.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/Issue3610.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/Issue3965.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/Issue3965.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/LiftedOperators.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/LiftedOperators.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/LocalFunctions.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/LocalFunctions.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/NullPropagation.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/NullPropagation.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/PatternMatching.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/PatternMatching.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/QueryExpressions.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/QueryExpressions.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/Records.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/Records.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Ugly/AggressiveScalarReplacementOfAggregates.Expected.cs](ICSharpCode.Decompiler.Tests/TestCases/Ugly/AggressiveScalarReplacementOfAggregates.Expected.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Ugly/AggressiveScalarReplacementOfAggregates.cs](ICSharpCode.Decompiler.Tests/TestCases/Ugly/AggressiveScalarReplacementOfAggregates.cs)
- [ICSharpCode.Decompiler/CSharp/RecordDecompiler.cs](ICSharpCode.Decompiler/CSharp/RecordDecompiler.cs)
- [ICSharpCode.Decompiler/CSharp/Transforms/CombineQueryExpressions.cs](ICSharpCode.Decompiler/CSharp/Transforms/CombineQueryExpressions.cs)
- [ICSharpCode.Decompiler/CSharp/Transforms/IntroduceQueryExpressions.cs](ICSharpCode.Decompiler/CSharp/Transforms/IntroduceQueryExpressions.cs)
- [ICSharpCode.Decompiler/CSharp/Transforms/TransformFieldAndConstructorInitializers.cs](ICSharpCode.Decompiler/CSharp/Transforms/TransformFieldAndConstructorInitializers.cs)
- [ICSharpCode.Decompiler/IL/Instructions/Comp.cs](ICSharpCode.Decompiler/IL/Instructions/Comp.cs)
- [ICSharpCode.Decompiler/IL/Instructions/DeconstructInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/DeconstructInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/DeconstructResultInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/DeconstructResultInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/MatchInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/MatchInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/NullCoalescingInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/NullCoalescingInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/NullableInstructions.cs](ICSharpCode.Decompiler/IL/Instructions/NullableInstructions.cs)
- [ICSharpCode.Decompiler/IL/Transforms/CachedDelegateInitialization.cs](ICSharpCode.Decompiler/IL/Transforms/CachedDelegateInitialization.cs)
- [ICSharpCode.Decompiler/IL/Transforms/DeconstructionTransform.cs](ICSharpCode.Decompiler/IL/Transforms/DeconstructionTransform.cs)
- [ICSharpCode.Decompiler/IL/Transforms/DelegateConstruction.cs](ICSharpCode.Decompiler/IL/Transforms/DelegateConstruction.cs)
- [ICSharpCode.Decompiler/IL/Transforms/EarlyExpressionTransforms.cs](ICSharpCode.Decompiler/IL/Transforms/EarlyExpressionTransforms.cs)
- [ICSharpCode.Decompiler/IL/Transforms/IndexRangeTransform.cs](ICSharpCode.Decompiler/IL/Transforms/IndexRangeTransform.cs)
- [ICSharpCode.Decompiler/IL/Transforms/LocalFunctionDecompiler.cs](ICSharpCode.Decompiler/IL/Transforms/LocalFunctionDecompiler.cs)
- [ICSharpCode.Decompiler/IL/Transforms/NullCoalescingTransform.cs](ICSharpCode.Decompiler/IL/Transforms/NullCoalescingTransform.cs)
- [ICSharpCode.Decompiler/IL/Transforms/NullPropagationTransform.cs](ICSharpCode.Decompiler/IL/Transforms/NullPropagationTransform.cs)
- [ICSharpCode.Decompiler/IL/Transforms/NullableLiftingTransform.cs](ICSharpCode.Decompiler/IL/Transforms/NullableLiftingTransform.cs)
- [ICSharpCode.Decompiler/IL/Transforms/PatternMatchingTransform.cs](ICSharpCode.Decompiler/IL/Transforms/PatternMatchingTransform.cs)
- [ICSharpCode.Decompiler/IL/Transforms/ProxyCallReplacer.cs](ICSharpCode.Decompiler/IL/Transforms/ProxyCallReplacer.cs)
- [ICSharpCode.Decompiler/IL/Transforms/TransformDisplayClassUsage.cs](ICSharpCode.Decompiler/IL/Transforms/TransformDisplayClassUsage.cs)
- [ICSharpCode.Decompiler/IL/Transforms/TransformExpressionTrees.cs](ICSharpCode.Decompiler/IL/Transforms/TransformExpressionTrees.cs)
- [ICSharpCode.Decompiler/Semantics/CSharpInvocationResolveResult.cs](ICSharpCode.Decompiler/Semantics/CSharpInvocationResolveResult.cs)
- [ICSharpCode.Decompiler/Semantics/DynamicInvocationResolveResult.cs](ICSharpCode.Decompiler/Semantics/DynamicInvocationResolveResult.cs)
- [ICSharpCode.Decompiler/Semantics/DynamicMemberResolveResult.cs](ICSharpCode.Decompiler/Semantics/DynamicMemberResolveResult.cs)
- [ICSharpCode.Decompiler/Semantics/ILVariableResolveResult.cs](ICSharpCode.Decompiler/Semantics/ILVariableResolveResult.cs)
- [ICSharpCode.Decompiler/Semantics/LambdaResolveResult.cs](ICSharpCode.Decompiler/Semantics/LambdaResolveResult.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/SyntheticRangeIndexer.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/SyntheticRangeIndexer.cs)

</details>



## Purpose and Scope
This document details how ILSpy decompiles complex, high-level C# language features from intermediate language (IL). It covers the transformation of anonymous methods and lambdas (`DelegateConstruction`), closure state management (`TransformDisplayClassUsage`), local functions (`LocalFunctionDecompiler`), and LINQ expression trees (`TransformExpressionTrees`). Furthermore, it explains modern C# syntax reconstruction mechanisms, including records, pattern matching, deconstruction, null propagation, query expressions, index and range operators, and dynamic call sites.

---

## 1. Anonymous Functions, Delegates, and Closures

The decompilation pipeline reconstructs lambdas and anonymous methods by identifying delegate construction patterns in the ILAst, lifting the target methods into nested `ILFunction` structures, and performing scalar replacement of aggregates (SROA) on compiler-generated display classes.

### Delegate Construction
Anonymous methods and lambda expressions compiled into static or instance methods are instantiated in IL via `newobj` instructions pointing to a delegate constructor, combined with `ldftn`, `ldvirtfcn`, or an inner `ILFunction`. The `DelegateConstruction` class scans the instruction tree for these patterns [ICSharpCode.Decompiler/IL/Transforms/DelegateConstruction.cs:32-77]().

When `MatchDelegateConstruction` encounters a matching `NewObj` or `LdVirtDelegate`, it extracts the target method and the receiver object [ICSharpCode.Decompiler/IL/Transforms/DelegateConstruction.cs:87-115](). If the target method is compiler-generated or matches an anonymous method signature, it wraps the referenced body into a nested `ILFunction` [ICSharpCode.Decompiler/IL/Transforms/DelegateConstruction.cs:117-177]().

### Display Class Transformation (Closures)
When variables are captured by lambdas or local functions, the C# compiler generates a display class (`[CompilerGenerated]` type) to hold the captured state as fields. `TransformDisplayClassUsage` runs as a post-processing step to eliminate these display class allocations and map field accesses back to standard local variables [ICSharpCode.Decompiler/IL/Transforms/TransformDisplayClassUsage.cs:33-47]().

The analysis phase scans variables initialized by empty constructors that are never passed as arguments or invoked directly [ICSharpCode.Decompiler/IL/Transforms/TransformDisplayClassUsage.cs:40-47](). It tracks field reads and writes on the display class instance and replaces them with dedicated `ILVariable` instances of kind `VariableKind.Local` or `VariableKind.DisplayClassLocal`, rewriting field accesses into local variable loads and stores [ICSharpCode.Decompiler/IL/Transforms/TransformDisplayClassUsage.cs:78-87]().

### Local Functions
C# 7.0+ local functions are recognized by `LocalFunctionDecompiler` [ICSharpCode.Decompiler/IL/Transforms/LocalFunctionDecompiler.cs:36-39](). Because local functions can be declared anywhere within a method body but are represented as separate private methods in metadata, the decompiler:
1. Collects all use-sites across the parent function (`call`, `callvirt`, and `ldftn`) [ICSharpCode.Decompiler/IL/Transforms/LocalFunctionDecompiler.cs:93-95]().
2. Replaces references to display class `this` pointers with compatible parent arguments [ICSharpCode.Decompiler/IL/Transforms/LocalFunctionDecompiler.cs:96-102]().
3. Computes the innermost common capture and declaration scopes [ICSharpCode.Decompiler/IL/Transforms/LocalFunctionDecompiler.cs:97]().
4. Injects the local function definitions into their respective C# AST containers.

```mermaid
graph TD
    A["ILInstruction"] -->|MatchDelegateConstruction| B[DelegateConstruction.cs]
    B -->|Extracts targetMethod| C[ILFunction]
    C -->|AnalyzeVariable| D[TransformDisplayClassUsage.cs]
    D -->|Scalar Replacement SROA| E["Local Variables"]
    F["LocalFunctionDecompiler.cs"] -->|Collects UseSites| G["Local Function Definition"]
    G -->|Determines Scope| H["C# AST BlockContainer"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Closure and Local Function Pipeline Mapping*

**Sources:**
- `ICSharpCode.Decompiler/IL/Transforms/DelegateConstruction.cs`
- `ICSharpCode.Decompiler/IL/Transforms/TransformDisplayClassUsage.cs`
- `ICSharpCode.Decompiler/IL/Transforms/LocalFunctionDecompiler.cs`

---

## 2. LINQ Expression Trees

LINQ Expression Trees are constructed at runtime via API calls to `System.Linq.Expressions.Expression`. When decompiling assemblies that build expression trees, the statements contain complex invocation graphs of factory methods (`Expression.Parameter`, `Expression.Lambda`, `Expression.Constant`, etc.).

### Expression Tree Lowering
The `TransformExpressionTrees` class acts as an `IStatementTransform` that detects blocks initializing expression trees [ICSharpCode.Decompiler/IL/Transforms/TransformExpressionTrees.cs:36-42](). 

1. **Pre-filtering**: `MightBeExpressionTree` identifies calls to `Expression.Lambda` with expected parameter array initializers [ICSharpCode.Decompiler/IL/Transforms/TransformExpressionTrees.cs:53-64]().
2. **Parameter Resolution**: `MatchParameterVariableAssignment` matches local variable assignments containing `Expression.Parameter(...)` invocations with explicit types and names [ICSharpCode.Decompiler/IL/Transforms/TransformExpressionTrees.cs:91-114]().
3. **Tree Reconstruction**: The transform evaluates the instruction graph recursively, translating node-creation calls back into native `ILFunction` representations that the C# decompiler formats as lambda expressions.

```mermaid
graph TD
    A[Statement] -->|MightBeExpressionTree| B[TransformExpressionTrees.cs]
    B -->|MatchParameterVariableAssignment| C["ParameterExpression Variable"]
    B -->|Reconstructs Lambda Body| D["ILFunction Representation"]
    D -->|Output Generation| E["C# Lambda Expression"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Expression Tree Transformation Flow*

**Sources:**
- `ICSharpCode.Decompiler/IL/Transforms/TransformExpressionTrees.cs`

---

## 3. High-Level Language Constructs (Records, Pattern Matching, and Deconstruction)

Modern C# constructs rely on synthesized backing members and specific IL instruction patterns. The decompiler reverses these patterns into concise language features.

### Records
Records generate various synthesized members, including primary constructors, equality contracts, `ToString()`, copy constructors, and backing fields for auto-properties. The `RecordDecompiler` analyzes type definitions to detect these patterns [ICSharpCode.Decompiler/CSharp/RecordDecompiler.cs:36-52]().

- **Automatic Property Detection**: `DetectAutomaticProperties` correlates getter/setter method bodies with compiler-generated backing fields matching the naming convention `\<{propertyName}\>k__BackingField` [ICSharpCode.Decompiler/CSharp/RecordDecompiler.cs:68-113]().
- **Primary Constructors**: `DetectPrimaryConstructor` identifies parameters passed from constructor chains to base initializers or fields, restructuring them into record parameter declarations [ICSharpCode.Decompiler/CSharp/RecordDecompiler.cs:165-186]().

### Pattern Matching
Pattern matching is represented in ILAst using specialized instructions such as `MatchInstruction` and conditional jump structures [ICSharpCode.Decompiler/IL/Transforms/PatternMatchingTransform.cs:1-30](). The `PatternMatchingTransform` collapses complex chains of `is` checks, type tests, and property patterns into concise C# pattern syntax.

### Deconstruction
Deconstruction assignments rely on `DeconstructInstruction` and `DeconstructResultInstruction` within the ILAst [ICSharpCode.Decompiler/IL/Instructions/DeconstructInstruction.cs:1-30](). The `DeconstructionTransform` identifies tuple-assignment patterns and temporary variable assignments, converting them into native C# deconstruction statements like `(int a, string b) = GetPair();`.

```mermaid
graph TD
    A[TypeDefinition] -->|RecordDecompiler.cs| B["Primary Ctor & Auto-Properties"]
    C[ILAst Instructions] -->|PatternMatchingTransform.cs| D["C# Pattern Matching Syntax"]
    E[DeconstructInstruction] -->|DeconstructionTransform.cs| F["Tuple Deconstruction Assignment"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 3: High-Level Language Construct Transforms*

**Sources:**
- `ICSharpCode.Decompiler/CSharp/RecordDecompiler.cs`
- `ICSharpCode.Decompiler/IL/Transforms/PatternMatchingTransform.cs`
- `ICSharpCode.Decompiler/IL/Transforms/DeconstructionTransform.cs`

---

## 4. Nullability, Index/Range, and Query Expressions

### Null Propagation and Lifting
Null-conditional operators (`?.`), null-coalescing (`??`), and lifted operators are processed by dedicated transforms:
- **`NullPropagationTransform`**: Converts conditional expressions of the form `v != null ? v.M() : null` into `v?.M()` [ICSharpCode.Decompiler/IL/Transforms/NullPropagationTransform.cs:29-33](). It evaluates reference types, nullable value types (`HasValue` checks), and unconstrained generic types [ICSharpCode.Decompiler/IL/Transforms/NullPropagationTransform.cs:51-69]().
- **`NullableLiftingTransform`**: Reconstructs lifted arithmetic/comparison operators and conditional expressions operating on `Nullable<T>` [ICSharpCode.Decompiler/IL/Transforms/NullableLiftingTransform.cs:28-41]().

### Index and Range Operators
C# `index` (`^1`) and `range` (`1..^1`) expressions compile into constructor calls for `System.Index` and `System.Range`, utilizing helper methods like `GetSubArray`. The `IndexRangeTransform` recognizes these construction sequences and emits native C# index and range syntax [ICSharpCode.Decompiler/IL/Transforms/IndexRangeTransform.cs:1-35]().

### Query Expressions
LINQ query syntax (`from x in ... select ...`) is translated by the compiler into standard method chains (`Select`, `Where`, `SelectMany`, etc.). 
- **`IntroduceQueryExpressions`**: Detects standard query operator invocation patterns [ICSharpCode.Decompiler/CSharp/Transforms/IntroduceQueryExpressions.cs:1-40]().
- **`CombineQueryExpressions`**: Merges nested or chained query clauses into unified query expressions [ICSharpCode.Decompiler/CSharp/Transforms/CombineQueryExpressions.cs:1-35]().

| Feature | Primary Decompiler/Transform Class | Key IL / AST Signatures |
| :--- | :--- | :--- |
| **Null Propagation** | `NullPropagationTransform` [ICSharpCode.Decompiler/IL/Transforms/NullPropagationTransform.cs:29]() | `comp(testedVar == null)`, `HasValue` checks |
| **Nullable Lifting** | `NullableLiftingTransform` [ICSharpCode.Decompiler/IL/Transforms/NullableLiftingTransform.cs:28]() | `IfInstruction`, `GetValueOrDefault()` |
| **Index & Range** | `IndexRangeTransform` [ICSharpCode.Decompiler/IL/Transforms/IndexRangeTransform.cs:1]() | `System.Index`, `System.Range` constructors |
| **Query Expressions** | `IntroduceQueryExpressions` [ICSharpCode.Decompiler/CSharp/Transforms/IntroduceQueryExpressions.cs:1]() | `Select`, `Where`, `SelectMany` method calls |

**Sources:**
- `ICSharpCode.Decompiler/IL/Transforms/NullPropagationTransform.cs`
- `ICSharpCode.Decompiler/IL/Transforms/NullableLiftingTransform.cs`
- `ICSharpCode.Decompiler/IL/Transforms/IndexRangeTransform.cs`
- `ICSharpCode.Decompiler/CSharp/Transforms/IntroduceQueryExpressions.cs`
- `ICSharpCode.Decompiler/CSharp/Transforms/CombineQueryExpressions.cs`

---

## 5. Dynamic Call Sites and Binding

When C# code uses the `dynamic` keyword, Roslyn emits sites containing calls to binder initialization factories (`CallSite<T>.Create`) and invocation sites using cached `CallSite` delegates.

### Semantic Resolution
The semantic resolution layer maps dynamic calls to specialized resolve results:
- **`DynamicInvocationResolveResult`**: Represents resolved dynamic method or delegate invocations [ICSharpCode.Decompiler/Semantics/DynamicInvocationResolveResult.cs:1-30]().
- **`DynamicMemberResolveResult`**: Represents dynamic property, field, or method member access bindings [ICSharpCode.Decompiler/Semantics/DynamicMemberResolveResult.cs:1-30]().

The output visitor formats these nodes using dynamic typing conventions, omitting explicit cast requirements on the consuming call sites.

**Sources:**
- `ICSharpCode.Decompiler/Semantics/DynamicInvocationResolveResult.cs`
- `ICSharpCode.Decompiler/Semantics/DynamicMemberResolveResult.cs`

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ILSpy.Tests/Docking/DockWorkspaceTests.cs](ILSpy.Tests/Docking/DockWorkspaceTests.cs)
- [ILSpy.Tests/Docking/DocumentTabContextMenuTests.cs](ILSpy.Tests/Docking/DocumentTabContextMenuTests.cs)
- [ILSpy.Tests/Docking/LayoutPersistenceTests.cs](ILSpy.Tests/Docking/LayoutPersistenceTests.cs)
- [ILSpy.Tests/Docking/SetActiveDockableTests.cs](ILSpy.Tests/Docking/SetActiveDockableTests.cs)
- [ILSpy.Tests/MainWindow/LanguageVersionPersistenceTests.cs](ILSpy.Tests/MainWindow/LanguageVersionPersistenceTests.cs)
- [ILSpy.Tests/MainWindow/MainMenuTests.cs](ILSpy.Tests/MainWindow/MainMenuTests.cs)
- [ILSpy.Tests/MainWindow/MainWindowTests.cs](ILSpy.Tests/MainWindow/MainWindowTests.cs)
- [ILSpy.Tests/MainWindow/StartupBindingErrorTests.cs](ILSpy.Tests/MainWindow/StartupBindingErrorTests.cs)
- [ILSpy.Tests/MainWindow/WindowMenuOpenDocumentsTests.cs](ILSpy.Tests/MainWindow/WindowMenuOpenDocumentsTests.cs)
- [ILSpy.Tests/Resources/IconCompositionTests.cs](ILSpy.Tests/Resources/IconCompositionTests.cs)
- [ILSpy/App.axaml](ILSpy/App.axaml)
- [ILSpy/App.axaml.cs](ILSpy/App.axaml.cs)
- [ILSpy/Assets/Icons/ViewCode.svg](ILSpy/Assets/Icons/ViewCode.svg)
- [ILSpy/Commands/WindowCommands.cs](ILSpy/Commands/WindowCommands.cs)
- [ILSpy/Controls/GrayscaleAwareImage.cs](ILSpy/Controls/GrayscaleAwareImage.cs)
- [ILSpy/Docking/ILSpyDockFactory.cs](ILSpy/Docking/ILSpyDockFactory.cs)
- [ILSpy/Docking/ILSpyDockJson.cs](ILSpy/Docking/ILSpyDockJson.cs)
- [ILSpy/Images.cs](ILSpy/Images.cs)
- [ILSpy/Languages/LanguageService.cs](ILSpy/Languages/LanguageService.cs)
- [ILSpy/Themes/BoolToBrushConverter.cs](ILSpy/Themes/BoolToBrushConverter.cs)
- [ILSpy/Themes/PreviewTabClassBehavior.cs](ILSpy/Themes/PreviewTabClassBehavior.cs)
- [ILSpy/Themes/PreviewTabContextMenuBehavior.cs](ILSpy/Themes/PreviewTabContextMenuBehavior.cs)
- [ILSpy/Themes/PreviewTabFreezeButtonBehavior.cs](ILSpy/Themes/PreviewTabFreezeButtonBehavior.cs)
- [ILSpy/ViewModels/ContentTabPage.cs](ILSpy/ViewModels/ContentTabPage.cs)
- [ILSpy/ViewModels/MainWindowViewModel.cs](ILSpy/ViewModels/MainWindowViewModel.cs)
- [ILSpy/ViewModels/TabPageMenuItem.cs](ILSpy/ViewModels/TabPageMenuItem.cs)
- [ILSpy/ViewModels/ToolPaneModel.cs](ILSpy/ViewModels/ToolPaneModel.cs)
- [ILSpy/Views/MainMenu.axaml.cs](ILSpy/Views/MainMenu.axaml.cs)
- [ILSpy/Views/MainToolBar.axaml](ILSpy/Views/MainToolBar.axaml)
- [ILSpy/Views/MainToolBar.axaml.cs](ILSpy/Views/MainToolBar.axaml.cs)
- [ILSpy/Views/MainWindow.axaml](ILSpy/Views/MainWindow.axaml)
- [ILSpy/Views/MainWindow.axaml.cs](ILSpy/Views/MainWindow.axaml.cs)

</details>



This page provides an overview of the Avalonia-based UI architecture of ILSpy [ILSpy/App.axaml:1-21](). It covers the main application shell, docking system, assembly tree, decompiler text view, and supporting subsystems, linking to child pages for technical details.

## Overview of UI Architecture

ILSpy follows an MVVM pattern paired with a MEF-based composition model using `System.Composition` [ILSpy/App.axaml.cs:42-68](). The top-level UI container is `MainWindow`, bound to `MainWindowViewModel`, which hosts tool panes and document tabs via the `Dock.Avalonia` layout engine [ILSpy/Views/MainWindow.axaml:12-62]().

### UI Component and Class Mapping

```mermaid
graph TD
    subgraph "Application Shell [ILSpy/Views/]"
        MainWindow["MainWindow"]
        MainWindowViewModel["MainWindowViewModel"]
        MainToolBar["MainToolBar"]
    end

    subgraph "Docking Subsystem [ILSpy/Docking/]"
        DockWorkspace["DockWorkspace"]
        ILSpyDockFactory["ILSpyDockFactory"]
        ToolPaneModel["ToolPaneModel"]
        ContentTabPage["ContentTabPage"]
    end

    MainWindow --> MainWindowViewModel
    MainWindowViewModel --> DockWorkspace
    DockWorkspace --> ILSpyDockFactory
    ILSpyDockFactory --> ContentTabPage
    ILSpyDockFactory --> ToolPaneModel
```

Sources:
* [ILSpy/Views/MainWindow.axaml:12-62]()
* [ILSpy/Docking/ILSpyDockFactory.cs:35-49]()
* [ILSpy/ViewModels/ToolPaneModel.cs:44-54]()

## Main Window and Docking Layout

The `MainWindow` class initializes core input routing, command key bindings (such as `Ctrl+R` for analysis and browser navigation pointers), and theme application [ILSpy/Views/MainWindow.axaml.cs:38-86](). Layout persistence is handled by `ILSpyDockFactory`, which serializes the docking tree and ensures tool panes map back to their singleton MEF instances upon reload [ILSpy.Tests/Docking/LayoutPersistenceTests.cs:39-47]().

```mermaid
graph TD
    subgraph "Layout Persistence [ILSpy/Docking/]"
        SaveLayout["ILSpyDockFactory.SaveLayout"]
        LoadLayout["ILSpyDockFactory.LoadLayout"]
        DockWorkspace["DockWorkspace"]
    end

    subgraph "State Management"
        SessionSettings["SettingsService"]
    end

    DockWorkspace --> SaveLayout
    SaveLayout --> SessionSettings
    SessionSettings --> LoadLayout
    LoadLayout --> DockWorkspace
```

Sources:
* [ILSpy/Views/MainWindow.axaml.cs:38-86]()
* [ILSpy.Tests/Docking/LayoutPersistenceTests.cs:39-47]()

## Subsystems and Child Pages

The user interface is partitioned into several major functional areas. Detailed documentation for each subsystem is available on its respective child page:

- **Assembly Tree View**: For details on how the assembly tree is constructed and interacted with using `AssemblyTreeNode`, `AssemblyListTreeNode`, member tree nodes, resource nodes, `SharpTreeView`, `AssemblyTreeModel`, `DockWorkspace`, and `NavigationHistory`, see [Assembly Tree View](#4.1).
- **Decompiled Code Display**: For details on how decompiled code is rendered using `DecompilerTextView`, `AvaloniaEditTextOutput`, `ReferenceSegment`, syntax highlighting, folding, themes, and tooltips, see [Decompiled Code Display](#4.2).
- **Application Flow**: For documentation on application lifecycle, command-line handling, single-instance communication, session settings, assembly list management, options dialogs, and MEF extensibility, see [Application Flow](#4.3).
- **Metadata and PE Viewer**: For documentation on the PE/metadata explorer UI including `MetadataTreeNode`, PE header nodes, metadata tables, filtering, and token navigation, see [Metadata and PE Viewer](#4.4).

Sources:
* [ILSpy/App.axaml:1-21]()
* [ILSpy/Views/MainWindow.axaml:1-64]()

---

# Page: Assembly Tree View

# Assembly Tree View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler.Tests/Util/AvaloniaResourcesFileTests.cs](ICSharpCode.Decompiler.Tests/Util/AvaloniaResourcesFileTests.cs)
- [ICSharpCode.Decompiler/Util/AvaloniaResourcesFile.cs](ICSharpCode.Decompiler/Util/AvaloniaResourcesFile.cs)
- [ICSharpCode.ILSpyX/AssemblyList.cs](ICSharpCode.ILSpyX/AssemblyList.cs)
- [ICSharpCode.ILSpyX/AssemblyListManager.cs](ICSharpCode.ILSpyX/AssemblyListManager.cs)
- [ICSharpCode.ILSpyX/TreeView/FlatListTreeNode.cs](ICSharpCode.ILSpyX/TreeView/FlatListTreeNode.cs)
- [ICSharpCode.ILSpyX/TreeView/SharpTreeNode.cs](ICSharpCode.ILSpyX/TreeView/SharpTreeNode.cs)
- [ICSharpCode.ILSpyX/TreeView/SharpTreeNodeCollection.cs](ICSharpCode.ILSpyX/TreeView/SharpTreeNodeCollection.cs)
- [ICSharpCode.ILSpyX/TreeView/TreeFlattener.cs](ICSharpCode.ILSpyX/TreeView/TreeFlattener.cs)
- [ICSharpCode.ILSpyX/TreeView/TreeThreadAffinity.cs](ICSharpCode.ILSpyX/TreeView/TreeThreadAffinity.cs)
- [ILSpy.Tests/Analyzers/AnalyzerAutoExpandTests.cs](ILSpy.Tests/Analyzers/AnalyzerAutoExpandTests.cs)
- [ILSpy.Tests/Analyzers/AnalyzerTreeContextMenuTests.cs](ILSpy.Tests/Analyzers/AnalyzerTreeContextMenuTests.cs)
- [ILSpy.Tests/Analyzers/AnalyzerTreeKeyboardTests.cs](ILSpy.Tests/Analyzers/AnalyzerTreeKeyboardTests.cs)
- [ILSpy.Tests/AssemblyList/NamespaceTreeNodeTests.cs](ILSpy.Tests/AssemblyList/NamespaceTreeNodeTests.cs)
- [ILSpy.Tests/AssemblyList/NestedNamespaceTreeTests.cs](ILSpy.Tests/AssemblyList/NestedNamespaceTreeTests.cs)
- [ILSpy.Tests/AssemblyList/SelectAllDeleteBatchingTests.cs](ILSpy.Tests/AssemblyList/SelectAllDeleteBatchingTests.cs)
- [ILSpy.Tests/AssemblyList/TypeSystemStalenessTests.cs](ILSpy.Tests/AssemblyList/TypeSystemStalenessTests.cs)
- [ILSpy.Tests/AssemblyTree/AssemblyTreeModelTests.cs](ILSpy.Tests/AssemblyTree/AssemblyTreeModelTests.cs)
- [ILSpy.Tests/ContextMenus/CreateDiagramContextMenuTests.cs](ILSpy.Tests/ContextMenus/CreateDiagramContextMenuTests.cs)
- [ILSpy.Tests/ContextMenus/ReferenceScopeAndNewTabTests.cs](ILSpy.Tests/ContextMenus/ReferenceScopeAndNewTabTests.cs)
- [ILSpy.Tests/Controls/FlatListTreeNodeTests.cs](ILSpy.Tests/Controls/FlatListTreeNodeTests.cs)
- [ILSpy.Tests/Controls/SharpTreeViewTests.cs](ILSpy.Tests/Controls/SharpTreeViewTests.cs)
- [ILSpy.Tests/Controls/TreeThreadAffinityTests.cs](ILSpy.Tests/Controls/TreeThreadAffinityTests.cs)
- [ILSpy.Tests/Metadata/MetadataProtocolHandlerDrillDownTests.cs](ILSpy.Tests/Metadata/MetadataProtocolHandlerDrillDownTests.cs)
- [ILSpy.Tests/Resources/ResourceFactoryTests.cs](ILSpy.Tests/Resources/ResourceFactoryTests.cs)
- [ILSpy.Tests/Resources/TextResourceDetectionTests.cs](ILSpy.Tests/Resources/TextResourceDetectionTests.cs)
- [ILSpy.Tests/TestCaptureExtensions.cs](ILSpy.Tests/TestCaptureExtensions.cs)
- [ILSpy.Tests/TreeNodes/TypeSystemSharingTests.cs](ILSpy.Tests/TreeNodes/TypeSystemSharingTests.cs)
- [ILSpy.Tests/TreeThreadAffinityGuard.cs](ILSpy.Tests/TreeThreadAffinityGuard.cs)
- [ILSpy.Tests/WindowExtensions.cs](ILSpy.Tests/WindowExtensions.cs)
- [ILSpy/Analyzers/AnalyzerTreeView.axaml](ILSpy/Analyzers/AnalyzerTreeView.axaml)
- [ILSpy/Analyzers/AnalyzerTreeView.axaml.cs](ILSpy/Analyzers/AnalyzerTreeView.axaml.cs)
- [ILSpy/Analyzers/AnalyzerTreeViewModel.cs](ILSpy/Analyzers/AnalyzerTreeViewModel.cs)
- [ILSpy/AssemblyTree/TreeNodeLocator.cs](ILSpy/AssemblyTree/TreeNodeLocator.cs)
- [ILSpy/Assets/Icons/ExportOverlay.svg](ILSpy/Assets/Icons/ExportOverlay.svg)
- [ILSpy/Assets/Icons/MetadataTable.svg](ILSpy/Assets/Icons/MetadataTable.svg)
- [ILSpy/Assets/Icons/ReferenceOverlay.svg](ILSpy/Assets/Icons/ReferenceOverlay.svg)
- [ILSpy/Commands/CopyFullyQualifiedNameContextMenuEntry.cs](ILSpy/Commands/CopyFullyQualifiedNameContextMenuEntry.cs)
- [ILSpy/Commands/FilePickers.cs](ILSpy/Commands/FilePickers.cs)
- [ILSpy/Commands/IProtocolHandler.cs](ILSpy/Commands/IProtocolHandler.cs)
- [ILSpy/Commands/SearchMsdnContextMenuEntry.cs](ILSpy/Commands/SearchMsdnContextMenuEntry.cs)
- [ILSpy/Controls/TreeLines.cs](ILSpy/Controls/TreeLines.cs)
- [ILSpy/Controls/TreeView/AvaloniaPlatformRoutedEventArgs.cs](ILSpy/Controls/TreeView/AvaloniaPlatformRoutedEventArgs.cs)
- [ILSpy/Controls/TreeView/SharpTreeView.axaml](ILSpy/Controls/TreeView/SharpTreeView.axaml)
- [ILSpy/Controls/TreeView/SharpTreeView.cs](ILSpy/Controls/TreeView/SharpTreeView.cs)
- [ILSpy/Controls/TreeView/SharpTreeViewItem.cs](ILSpy/Controls/TreeView/SharpTreeViewItem.cs)
- [ILSpy/Controls/TreeView/TreeContextMenuController.cs](ILSpy/Controls/TreeView/TreeContextMenuController.cs)
- [ILSpy/Controls/TreeView/TreeIndentConverter.cs](ILSpy/Controls/TreeView/TreeIndentConverter.cs)
- [ILSpy/Controls/TreeView/TreeSelectionBinder.cs](ILSpy/Controls/TreeView/TreeSelectionBinder.cs)
- [ILSpy/Metadata/MetadataNavigator.cs](ILSpy/Metadata/MetadataNavigator.cs)
- [ILSpy/Metadata/MetadataProtocolHandler.cs](ILSpy/Metadata/MetadataProtocolHandler.cs)
- [ILSpy/Search/ScopeSearchToAssemblyContextMenuEntry.cs](ILSpy/Search/ScopeSearchToAssemblyContextMenuEntry.cs)
- [ILSpy/Search/ScopeSearchToNamespaceContextMenuEntry.cs](ILSpy/Search/ScopeSearchToNamespaceContextMenuEntry.cs)
- [ILSpy/TextView/HighlightingService.cs](ILSpy/TextView/HighlightingService.cs)
- [ILSpy/TreeNodes/AssemblyListTreeNode.cs](ILSpy/TreeNodes/AssemblyListTreeNode.cs)
- [ILSpy/TreeNodes/AssemblyReferenceReferencedTypesTreeNode.cs](ILSpy/TreeNodes/AssemblyReferenceReferencedTypesTreeNode.cs)
- [ILSpy/TreeNodes/AssemblyReferenceTreeNode.cs](ILSpy/TreeNodes/AssemblyReferenceTreeNode.cs)
- [ILSpy/TreeNodes/AssemblyTreeNode.cs](ILSpy/TreeNodes/AssemblyTreeNode.cs)
- [ILSpy/TreeNodes/AvaloniaResourcesFileTreeNode.cs](ILSpy/TreeNodes/AvaloniaResourcesFileTreeNode.cs)
- [ILSpy/TreeNodes/BaseTypesEntryNode.cs](ILSpy/TreeNodes/BaseTypesEntryNode.cs)
- [ILSpy/TreeNodes/BaseTypesTreeNode.cs](ILSpy/TreeNodes/BaseTypesTreeNode.cs)
- [ILSpy/TreeNodes/DerivedTypesEntryNode.cs](ILSpy/TreeNodes/DerivedTypesEntryNode.cs)
- [ILSpy/TreeNodes/DerivedTypesTreeNode.cs](ILSpy/TreeNodes/DerivedTypesTreeNode.cs)
- [ILSpy/TreeNodes/EventTreeNode.cs](ILSpy/TreeNodes/EventTreeNode.cs)
- [ILSpy/TreeNodes/ExportedTypeTreeNode.cs](ILSpy/TreeNodes/ExportedTypeTreeNode.cs)
- [ILSpy/TreeNodes/FieldTreeNode.cs](ILSpy/TreeNodes/FieldTreeNode.cs)
- [ILSpy/TreeNodes/ILSpyTreeNode.cs](ILSpy/TreeNodes/ILSpyTreeNode.cs)
- [ILSpy/TreeNodes/ImageListResourceEntryNode.cs](ILSpy/TreeNodes/ImageListResourceEntryNode.cs)
- [ILSpy/TreeNodes/MemberReferenceTreeNode.cs](ILSpy/TreeNodes/MemberReferenceTreeNode.cs)
- [ILSpy/TreeNodes/MethodTreeNode.cs](ILSpy/TreeNodes/MethodTreeNode.cs)
- [ILSpy/TreeNodes/ModuleReferenceTreeNode.cs](ILSpy/TreeNodes/ModuleReferenceTreeNode.cs)
- [ILSpy/TreeNodes/NamespaceTreeNode.cs](ILSpy/TreeNodes/NamespaceTreeNode.cs)
- [ILSpy/TreeNodes/PropertyTreeNode.cs](ILSpy/TreeNodes/PropertyTreeNode.cs)
- [ILSpy/TreeNodes/ReferenceFolderTreeNode.cs](ILSpy/TreeNodes/ReferenceFolderTreeNode.cs)
- [ILSpy/TreeNodes/ResourceEntryNode.cs](ILSpy/TreeNodes/ResourceEntryNode.cs)
- [ILSpy/TreeNodes/ResourceListTreeNode.cs](ILSpy/TreeNodes/ResourceListTreeNode.cs)
- [ILSpy/TreeNodes/ResourceTreeNode.cs](ILSpy/TreeNodes/ResourceTreeNode.cs)
- [ILSpy/TreeNodes/ResourcesFileTreeNode.cs](ILSpy/TreeNodes/ResourcesFileTreeNode.cs)
- [ILSpy/TreeNodes/TextResourceDetector.cs](ILSpy/TreeNodes/TextResourceDetector.cs)
- [ILSpy/TreeNodes/TypeReferenceTreeNode.cs](ILSpy/TreeNodes/TypeReferenceTreeNode.cs)
- [ILSpy/TreeNodes/TypeTreeNode.cs](ILSpy/TreeNodes/TypeTreeNode.cs)

</details>



The Assembly Tree View is the primary navigation interface of ILSpy, responsible for constructing and displaying the hierarchical structure of loaded assemblies. It leverages a specialized tree model to represent .NET metadata entities—assemblies, namespaces, types, and members—and coordinates with the decompilation engine to display source code. In the Avalonia-based cross-platform version, it utilizes `SharpTreeView` for high-performance rendering of deep hierarchies.

## Core Architecture

The tree view architecture separates the visual representation (`SharpTreeView` controls) from the logical tree structure (`ILSpyTreeNode` implementations and subclasses). The `AssemblyTreeModel` serves as the central coordinator for selection, navigation history, and assembly list management.

### Component Relationship Diagram

```mermaid
graph TD
    subgraph "UI Layer (Avalonia)"
        STV["SharpTreeView\n(ICSharpCode.ILSpy.Controls.TreeView.SharpTreeView)"]
        ALP["AssemblyListPane\n(ICSharpCode.ILSpy.AssemblyTree)"]
    end

    subgraph "ViewModel Layer"
        ATM["AssemblyTreeModel\n(ICSharpCode.ILSpy.AssemblyTree)"]
        DW["DockWorkspace\n(ICSharpCode.ILSpy.Docking)"]
        NH["NavigationHistory\n(ICSharpCode.ILSpy)"]
        TSB["TreeSelectionBinder\n(ICSharpCode.ILSpy.Controls.TreeView.TreeSelectionBinder)"]
    end

    subgraph "Model Layer (Nodes)"
        ALN["AssemblyListTreeNode\n(ICSharpCode.ILSpy.TreeNodes.AssemblyListTreeNode)"]
        ATN["AssemblyTreeNode\n(ICSharpCode.ILSpy.TreeNodes.AssemblyTreeNode)"]
        TTN["TypeTreeNode\n(ICSharpCode.ILSpy.TreeNodes.TypeTreeNode)"]
        MTN["MethodTreeNode\n(ICSharpCode.ILSpy.TreeNodes.MethodTreeNode)"]
    end

    ALP -->|"DataContext"| ATM
    ATM -->|"Root"| ALN
    ALP -->|"Syncs selection"| TSB
    TSB -->|"Binds"| STV
    DW -->|"Manages"| NH
    STV -->|"Renders"| ALN
    ALN --> ATN
    ATN --> TTN
    TTN --> MTN
```

Sources: [ILSpy/AssemblyTree/AssemblyTreeModel.cs:49-76](), [ILSpy/AssemblyTree/AssemblyListPane.axaml.cs:40-42](), [ILSpy/Docking/DockWorkspace.cs:70-74](), [ILSpy/TreeNodes/AssemblyTreeNode.cs:54-56]()

## Key Classes and Implementation

### AssemblyTreeModel and SharpTreeView
The `AssemblyTreeModel` is a MEF-exported component that manages the state of the assembly tree [ILSpy/AssemblyTree/AssemblyTreeModel.cs:49-52](). It handles selection tracking (`SelectedItem` and `SelectedItems`), atomic selection updates via `SelectNodes`, and active assembly list management [ILSpy/AssemblyTree/AssemblyTreeModel.cs:75-147](). 

`SharpTreeView` is a custom virtualizing tree control built on top of Avalonia's `ListBox` [ILSpy/Controls/TreeView/SharpTreeView.cs:47-48](). It uses `TreeFlattener` to flatten the hierarchical `SharpTreeNode` structure into a linear list bound directly to `ListBox.ItemsSource`, supporting high-performance virtualization and multi-selection mode (`SelectionMode.Multiple`) [ILSpy/Controls/TreeView/SharpTreeView.cs:47-73]().

Sources: [ILSpy/AssemblyTree/AssemblyTreeModel.cs:49-147](), [ILSpy/Controls/TreeView/SharpTreeView.cs:47-86]()

### AssemblyListTreeNode and AssemblyTreeNode
- **`AssemblyListTreeNode`**: Represents the root node of an assembly list [ILSpy/TreeNodes/AssemblyListTreeNode.cs:29-30](). It observes collection changes on the underlying `AssemblyList` (`Add`, `Remove`, `Move`, `Reset`) and synchronizes the child node collection accordingly [ILSpy/TreeNodes/AssemblyListTreeNode.cs:42-62](). It also acts as a drop target for reordering or dropping external assembly files [ILSpy/TreeNodes/AssemblyListTreeNode.cs:96-127]().
- **`AssemblyTreeNode`**: Represents an individual .NET assembly or package entry (`PackageEntry`) [ILSpy/TreeNodes/AssemblyTreeNode.cs:54-74](). It manages lazy loading of namespaces and type dictionaries, handles drag-and-drop payloads, and coordinates with `LoadedAssembly` status [ILSpy/TreeNodes/AssemblyTreeNode.cs:64-138]().

Sources: [ILSpy/TreeNodes/AssemblyListTreeNode.cs:29-128](), [ILSpy/TreeNodes/AssemblyTreeNode.cs:54-138]()

## Node Hierarchy and Data Flow

The tree is composed of specialized `ILSpyTreeNode` implementations. Nodes utilize lazy loading via the `LazyLoading` property to defer child creation until expansion [ILSpy/TreeNodes/AssemblyTreeNode.cs:130](), [ILSpy/TreeNodes/TypeTreeNode.cs:61]().

| Node Class | Represents | Key Functionality |
| :--- | :--- | :--- |
| `AssemblyListTreeNode` | The root of the tree | Manages the collection of `LoadedAssembly` objects and synchronization with `AssemblyList` events [ILSpy/TreeNodes/AssemblyListTreeNode.cs:29-57](). |
| `AssemblyTreeNode` | A single .NET Assembly | Manages `LoadedAssembly` state, handles drag-drop, and detects `PackageKind` (NuGet ZIP or .NET single-file bundle) [ILSpy/TreeNodes/AssemblyTreeNode.cs:54-89](). |
| `TypeTreeNode` | Class, Struct, Interface, Enum | Resolves `ITypeDefinition` lazily. Loads nested types, base types, derived types, and members [ILSpy/TreeNodes/TypeTreeNode.cs:36-62](), [ILSpy/TreeNodes/TypeTreeNode.cs:124-171](). |
| `MethodTreeNode` | Method, Ctor, Operator | Provides specialized icons for operators, constructors, P/Invoke, and extension methods [ILSpy/TreeNodes/MethodTreeNode.cs:31-77](). |
| `PropertyTreeNode` | Property / Indexer | Contains child `MethodTreeNode`s for accessors and identifies indexers or extension properties [ILSpy/TreeNodes/PropertyTreeNode.cs:31-64](). |
| `FieldTreeNode` | Field / Constant | Handles specific icons for enum values, constants, and readonly fields [ILSpy/TreeNodes/FieldTreeNode.cs:31-67](). |
| `EventTreeNode` | .NET Event | Represents the event metadata and its associated add/remove accessors [ILSpy/TreeNodes/EventTreeNode.cs:31-46](). |
| `ReferenceFolderTreeNode` | References Folder | Lists assembly references (`AssemblyReferenceTreeNode`) and module references for an assembly [ILSpy/TreeNodes/ReferenceFolderTreeNode.cs:35-60](). |

### Decompilation Data Flow

When a node is selected in the tree view, the active document context triggers a decompilation workflow that converts code entities into formatted text output.

```mermaid
sequenceDiagram
    participant User
    participant ATM as AssemblyTreeModel
    participant STV as SharpTreeView
    participant Node as ILSpyTreeNode
    participant Lang as Language
    participant DTV as DecompilerTextView

    User->>STV: Click / Select Node
    STV->>ATM: SelectedItem Changed
    ATM->>Node: Decompile(language, output, options)
    Note over Node, Lang: Node dispatches to Language implementation
    Node->>Lang: DecompileType / DecompileMethod
    Lang-->>Node: Write to ITextOutput
    Node-->>DTV: Render Syntax Highlighting & Text
```

Sources: [ILSpy/TreeNodes/TypeTreeNode.cs:89-90](), [ILSpy/TreeNodes/MethodTreeNode.cs:81-92](), [ILSpy/TreeNodes/ILSpyTreeNode.cs:136-139](), [ILSpy/AssemblyTree/AssemblyTreeModel.cs:75-87]()

Sources: [ILSpy/TreeNodes/AssemblyListTreeNode.cs:29-128](), [ILSpy/TreeNodes/AssemblyTreeNode.cs:54-138](), [ILSpy/TreeNodes/TypeTreeNode.cs:36-62](), [ILSpy/TreeNodes/MethodTreeNode.cs:31-77](), [ILSpy/TreeNodes/PropertyTreeNode.cs:31-64](), [ILSpy/TreeNodes/FieldTreeNode.cs:31-67](), [ILSpy/TreeNodes/EventTreeNode.cs:31-46](), [ILSpy/TreeNodes/ReferenceFolderTreeNode.cs:35-60]()

## Visual Representation, Icons, and Filtering

Nodes determine their visual presentation by overriding `Text` and `Icon`.
- **Metadata Tokens**: `ILSpyTreeNode` implements `GetSuffixString` to append metadata tokens in hex or decimal format when `DisplaySettings.ShowMetadataTokens` is enabled [ILSpy/TreeNodes/ILSpyTreeNode.cs:93-112]().
- **Icon Resolution**: Icons are resolved via the `Images` helper, combining base glyphs with accessibility overlays (Public, Private, Internal, Protected) and modifiers (Static, Virtual, Extension) [ILSpy/TreeNodes/TypeTreeNode.cs:67-85](), [ILSpy/TreeNodes/MethodTreeNode.cs:51-77]().
- **API Level Filtering**: Nodes implement `Filter(LanguageSettings settings)` to support visibility controls like Public API filtering or searching [ILSpy/TreeNodes/TypeTreeNode.cs:97-112](), [ILSpy/TreeNodes/MethodTreeNode.cs:99-121]().

Sources: [ILSpy/TreeNodes/ILSpyTreeNode.cs:86-112](), [ILSpy/TreeNodes/TypeTreeNode.cs:67-112](), [ILSpy/TreeNodes/MethodTreeNode.cs:51-121]()

---

# Page: Decompiled Code Display

# Decompiled Code Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler.Tests/DebugStepRecordingTests.cs](ICSharpCode.Decompiler.Tests/DebugStepRecordingTests.cs)
- [ICSharpCode.Decompiler.Tests/Helpers/StepperTesting.cs](ICSharpCode.Decompiler.Tests/Helpers/StepperTesting.cs)
- [ICSharpCode.Decompiler/DebugSteps/Stepper.cs](ICSharpCode.Decompiler/DebugSteps/Stepper.cs)
- [ICSharpCode.Decompiler/Metadata/OperandType.cs](ICSharpCode.Decompiler/Metadata/OperandType.cs)
- [ILSpy.Tests/AssemblyList/AssemblyTreeDragReorderTests.cs](ILSpy.Tests/AssemblyList/AssemblyTreeDragReorderTests.cs)
- [ILSpy.Tests/AssemblyList/AssemblyTreeFileDropTests.cs](ILSpy.Tests/AssemblyList/AssemblyTreeFileDropTests.cs)
- [ILSpy.Tests/Editor/AreSameReferenceTests.cs](ILSpy.Tests/Editor/AreSameReferenceTests.cs)
- [ILSpy.Tests/Editor/CaretHighlightAdornerTests.cs](ILSpy.Tests/Editor/CaretHighlightAdornerTests.cs)
- [ILSpy.Tests/Editor/DocumentationLinkTests.cs](ILSpy.Tests/Editor/DocumentationLinkTests.cs)
- [ILSpy.Tests/Editor/DocumentationRendererThemeTests.cs](ILSpy.Tests/Editor/DocumentationRendererThemeTests.cs)
- [ILSpy.Tests/Editor/DocumentationRendererTooltipWidthTests.cs](ILSpy.Tests/Editor/DocumentationRendererTooltipWidthTests.cs)
- [ILSpy.Tests/Editor/EditorScrollIncrementTests.cs](ILSpy.Tests/Editor/EditorScrollIncrementTests.cs)
- [ILSpy.Tests/Editor/EditorZoomTests.cs](ILSpy.Tests/Editor/EditorZoomTests.cs)
- [ILSpy.Tests/Editor/MarginCursorTests.cs](ILSpy.Tests/Editor/MarginCursorTests.cs)
- [ILSpy.Tests/Editor/SystemScrollSettingsTests.cs](ILSpy.Tests/Editor/SystemScrollSettingsTests.cs)
- [ILSpy.Tests/EntityReferenceResolveTests.cs](ILSpy.Tests/EntityReferenceResolveTests.cs)
- [ILSpy.Tests/Options/DisplaySettingsReactionTests.cs](ILSpy.Tests/Options/DisplaySettingsReactionTests.cs)
- [ILSpy.Tests/Themes/DoubleDarkConversionTests.cs](ILSpy.Tests/Themes/DoubleDarkConversionTests.cs)
- [ILSpy.Tests/Themes/ThemeAwareHighlightingColorizerTests.cs](ILSpy.Tests/Themes/ThemeAwareHighlightingColorizerTests.cs)
- [ILSpy.Tests/Views/DebugStepsFilterStateTests.cs](ILSpy.Tests/Views/DebugStepsFilterStateTests.cs)
- [ILSpy.Tests/Views/DebugStepsTests.cs](ILSpy.Tests/Views/DebugStepsTests.cs)
- [ILSpy/AssemblyTree/AssemblyListPane.axaml](ILSpy/AssemblyTree/AssemblyListPane.axaml)
- [ILSpy/AssemblyTree/AssemblyListPane.axaml.cs](ILSpy/AssemblyTree/AssemblyListPane.axaml.cs)
- [ILSpy/AssemblyTree/AssemblyRowDropHandler.cs](ILSpy/AssemblyTree/AssemblyRowDropHandler.cs)
- [ILSpy/AssemblyTree/AssemblyTreeModel.cs](ILSpy/AssemblyTree/AssemblyTreeModel.cs)
- [ILSpy/Commands/DecompileInNewViewCommand.cs](ILSpy/Commands/DecompileInNewViewCommand.cs)
- [ILSpy/ContextMenuEntry.cs](ILSpy/ContextMenuEntry.cs)
- [ILSpy/Controls/TreeView/AvaloniaDragDrop.cs](ILSpy/Controls/TreeView/AvaloniaDragDrop.cs)
- [ILSpy/Docking/DockWorkspace.cs](ILSpy/Docking/DockWorkspace.cs)
- [ILSpy/EntityReference.cs](ILSpy/EntityReference.cs)
- [ILSpy/ExtensionMethods.cs](ILSpy/ExtensionMethods.cs)
- [ILSpy/Languages/CSharpILMixedLanguage.cs](ILSpy/Languages/CSharpILMixedLanguage.cs)
- [ILSpy/Languages/CSharpLanguage.DebugSteps.cs](ILSpy/Languages/CSharpLanguage.DebugSteps.cs)
- [ILSpy/Languages/TypedILLanguage.cs](ILSpy/Languages/TypedILLanguage.cs)
- [ILSpy/TextView/AvaloniaEditTextOutput.cs](ILSpy/TextView/AvaloniaEditTextOutput.cs)
- [ILSpy/TextView/CaretHighlightAdorner.cs](ILSpy/TextView/CaretHighlightAdorner.cs)
- [ILSpy/TextView/DecompilerTabPageModel.cs](ILSpy/TextView/DecompilerTabPageModel.cs)
- [ILSpy/TextView/DecompilerTextArea.cs](ILSpy/TextView/DecompilerTextArea.cs)
- [ILSpy/TextView/DecompilerTextEditor.cs](ILSpy/TextView/DecompilerTextEditor.cs)
- [ILSpy/TextView/DecompilerTextView.axaml](ILSpy/TextView/DecompilerTextView.axaml)
- [ILSpy/TextView/DecompilerTextView.axaml.cs](ILSpy/TextView/DecompilerTextView.axaml.cs)
- [ILSpy/TextView/DocumentationRenderer.cs](ILSpy/TextView/DocumentationRenderer.cs)
- [ILSpy/TextView/EditorZoom.cs](ILSpy/TextView/EditorZoom.cs)
- [ILSpy/TextView/ILAsm-Mode.xshd](ILSpy/TextView/ILAsm-Mode.xshd)
- [ILSpy/TextView/ISmartTextOutput.cs](ILSpy/TextView/ISmartTextOutput.cs)
- [ILSpy/TextView/ReferenceElementGenerator.cs](ILSpy/TextView/ReferenceElementGenerator.cs)
- [ILSpy/TextView/ReferenceSegment.cs](ILSpy/TextView/ReferenceSegment.cs)
- [ILSpy/TextView/SystemScrollSettings.cs](ILSpy/TextView/SystemScrollSettings.cs)
- [ILSpy/TextView/ThemeAwareHighlightingColorizer.cs](ILSpy/TextView/ThemeAwareHighlightingColorizer.cs)
- [ILSpy/TextView/VisualLineReferenceText.cs](ILSpy/TextView/VisualLineReferenceText.cs)
- [ILSpy/TextView/ZoomButtons.axaml](ILSpy/TextView/ZoomButtons.axaml)
- [ILSpy/TextView/ZoomButtons.axaml.cs](ILSpy/TextView/ZoomButtons.axaml.cs)
- [ILSpy/Themes/SyntaxColor.cs](ILSpy/Themes/SyntaxColor.cs)
- [ILSpy/Themes/SyntaxColorPalettes.cs](ILSpy/Themes/SyntaxColorPalettes.cs)
- [ILSpy/Themes/ThemeManager.cs](ILSpy/Themes/ThemeManager.cs)
- [ILSpy/ViewModels/DebugStepsPaneModel.cs](ILSpy/ViewModels/DebugStepsPaneModel.cs)
- [ILSpy/ViewModels/StepNodeViewModel.cs](ILSpy/ViewModels/StepNodeViewModel.cs)
- [ILSpy/Views/DebugSteps.axaml](ILSpy/Views/DebugSteps.axaml)
- [ILSpy/Views/DebugSteps.axaml.cs](ILSpy/Views/DebugSteps.axaml.cs)

</details>



The Decompiled Code Display system in ILSpy is responsible for rendering, formatting, and presenting decompiled .NET code to the user. This subsystem handles converting abstract syntax trees into formatted, syntax-highlighted text via AvaloniaEdit, manages interactive features like tooltips, navigation links, code folding, themes, zoom levels, bookmarks, and provides visual debugging steps and progress feedback during background operations.

## Architecture Overview

The Decompiled Code Display subsystem centers around `DecompilerTextView` (an Avalonia `UserControl`), which wraps an instance of `DecompilerTextEditor` (an AvaloniaEdit `TextEditor`) [ILSpy/TextView/DecompilerTextView.axaml.cs:58-125](). It binds to `DecompilerTabPageModel`, which coordinates asynchronous background decompilation tasks, manages document text, syntax extensions, highlighting models, and folding ranges [ILSpy/TextView/DecompilerTabPageModel.cs:59-115]().

### Code-to-System Mapping

The following diagram associates the functional UI concepts of the display system with their concrete code implementations in the repository.

```mermaid
graph TD
    subgraph "UI Layer (Avalonia)"
        DTV["DecompilerTextView (ILSpy/TextView/DecompilerTextView.axaml.cs)"]
        Editor["DecompilerTextEditor (ILSpy/TextView/DecompilerTextEditor.cs)"]
        WA["WaitAdorner (ILSpy/TextView/DecompilerTextView.axaml)"]
    end

    subgraph "State Management"
        DTPM["DecompilerTabPageModel (ILSpy/TextView/DecompilerTabPageModel.cs)"]
        DS["DisplaySettings (ILSpy/Options/DisplaySettings.cs)"]
    end

    subgraph "Visual Extensions & Margins"
        BHR["BracketHighlightRenderer (ILSpy/TextView/DecompilerTextView.axaml.cs)"]
        FM["FoldingManager (AvaloniaEdit.Folding)"]
        REG["ReferenceElementGenerator (ILSpy/TextView/ReferenceElementGenerator.cs)"]
        BMM["BookmarkMargin (ILSpy/Bookmarks/BookmarkMargin.cs)"]
    end

    DTV -- "DataContext" --> DTPM
    DTV -- "Hosts" --> Editor
    DTV -- "Overlays" --> WA
    Editor -- "Visuals" --> REG
    Editor -- "Brackets" --> BHR
    Editor -- "Bookmarks" --> BMM
    DTPM -- "Settings" --> DS
```
Sources: [ILSpy/TextView/DecompilerTextView.axaml.cs:57-145](), [ILSpy/TextView/DecompilerTextView.axaml:13-82](), [ILSpy/TextView/DecompilerTabPageModel.cs:59-115]()

## Text Generation and Formatting

The transformation from a C# Syntax Tree or disassembler output to formatted text involves a chain of text output utilities and token writers.

### The Output Pipeline

When a language implementation decompiles a member, it traverses the AST using a visitor that outputs tokens via `TokenWriter` abstractions:
1. **`TextTokenWriter`**: Maps AST nodes to the underlying `ITextOutput`, distinguishing between symbol definitions and references (e.g., `IType`, `IMember`, or `ILVariable`) by calling `output.WriteReference` or `output.WriteLocalReference` [ICSharpCode.Decompiler/Output/TextTokenWriter.cs:34-116]().
2. **`CSharpHighlightingTokenWriter`**: Wraps the token writer to intercept token writes (like keywords or identifiers) and assign semantic colors derived from the active `HighlightingManager` [ILSpy/Languages/CSharpHighlightingTokenWriter.cs:37-126]().
3. **`AvaloniaEditTextOutput`**: Implements `ISmartTextOutput`, accumulating generated text into an internal `StringBuilder` while recording syntax highlighting spans, reference segments, and code folding regions [ILSpy/TextView/AvaloniaEditTextOutput.cs:39-98]().

Sources: [ICSharpCode.Decompiler/Output/TextTokenWriter.cs:54-116](), [ILSpy/Languages/CSharpHighlightingTokenWriter.cs:79-126](), [ILSpy/TextView/AvaloniaEditTextOutput.cs:45-131]()

### Reference Segments and Hyperlinks

Interactive navigation is powered by `ReferenceSegment`. As code is generated, output writers register ranges of text mapping to metadata entities or variables.
- **`ReferenceSegment`**: Stores start offsets, lengths, and reference payloads (such as `IEntity` or `ILVariable`), maintained within a `TextSegmentCollection` [ILSpy/TextView/AvaloniaEditTextOutput.cs:92-95]().
- **`ReferenceElementGenerator`**: An AvaloniaEdit `VisualLineElementGenerator` that scans for these segments and renders them as interactive hyperlinks [ILSpy/TextView/DecompilerTextView.axaml.cs:83-84]().
- **Click Behavior**: ILSpy configures the editor with `RequireControlModifierForHyperlinkClick = false`, enabling single-click navigation on references [ILSpy/TextView/DecompilerTextView.axaml.cs:138-139]().

Sources: [ILSpy/TextView/DecompilerTextView.axaml.cs:121-139](), [ICSharpCode.Decompiler/Output/TextTokenWriter.cs:63-107](), [ILSpy/TextView/AvaloniaEditTextOutput.cs:92-95]()

## Visual Features, Highlighting, and Themes

### Syntax Highlighting and Theme Management

ILSpy features a reactive theme system managed by `ThemeManager`. Highlighting definitions are updated dynamically on theme switches.
- **`ThemeManager`**: Controls application-wide Avalonia `RequestedThemeVariant` (Light/Dark) and iterates registered `IHighlightingDefinition` instances to apply theme-adjusted palette colours, maintaining a minimum WCAG contrast ratio (`MinimumDarkContrastRatio = 5.5`) against the dark canvas background (`DarkEditorBackground`) [ILSpy/Themes/ThemeManager.cs:37-125]().
- **`RichTextModel`**: Stores semantic highlighting spans produced during token writing [ILSpy/TextView/DecompilerTabPageModel.cs:90-94](). The view rebuilds this model on theme switches using `HighlightingSpans` stored in `AvaloniaEditTextOutput` [ILSpy/TextView/DecompilerTabPageModel.cs:95-100]().

Sources: [ILSpy/Themes/ThemeManager.cs:37-140](), [ILSpy/TextView/DecompilerTabPageModel.cs:90-100]()

### Folding, Zoom, and Bookmarks

- **Code Folding**: `AvaloniaEditTextOutput` collects `NewFolding` regions (member bodies, attributes, hidden compiler-generated code) which are bound to AvaloniaEdit's `FoldingManager` upon document load [ILSpy/TextView/DecompilerTabPageModel.cs:105-108]().
- **Zoom Controls**: Handled via `EditorZoom` and `ZoomButtons`, adjusting the font scale and layout metrics of the underlying text editor.
- **Bookmarks**: Integrated via `BookmarkMargin`, allowing users to place, toggle, and navigate through bookmarked lines in the current editor view [ILSpy/TextView/DecompilerTextView.axaml.cs:113-114]().

Sources: [ILSpy/TextView/DecompilerTabPageModel.cs:105-108](), [ILSpy/TextView/DecompilerTextView.axaml.cs:113-114]()

## Tooltips and Documentation Rendering

The tooltip and documentation system provides rich signature details and XML documentation on hover.
- **Rich Content & Stay-Open Corridor**: `DecompilerTextView` implements a rich `Popup` with stay-open corridor logic (`MaxMovementAwayFromPopup = 5`), enabling users to move the mouse pointer from the text into the tooltip to select text or click documentation hyperlinks [ILSpy/TextView/DecompilerTextView.axaml.cs:68-116]().
- **Hover Handlers**: `SetupHoverHandlers` resolves symbols under the pointer to build structured `HoverContent` items containing signature details and documentation rendered via `DocumentationRenderer` [ILSpy/TextView/DecompilerTextView.axaml.cs:132-140]().

Sources: [ILSpy/TextView/DecompilerTextView.axaml.cs:68-116]()

## Debugging and Intermediate States (Debug Steps Pane)

For pipeline analysis and debugging, ILSpy provides a specialized tool pane (`DebugStepsPaneModel`) surfaced in Debug builds.

```mermaid
graph LR
    subgraph "Pipeline Instrumentation"
        Stepper["Stepper (ICSharpCode.Decompiler/DebugSteps/Stepper.cs)"]
        Context["TransformContext (ICSharpCode.Decompiler/CSharp/Transforms/TransformContext.cs)"]
    end

    subgraph "Intermediate Languages"
        ILAst["ILAstLanguage (ILSpy/Languages/ILAstLanguage.cs)"]
        CSharp["CSharpLanguage (ILSpy/Languages/CSharpLanguage.cs)"]
    end

    subgraph "UI Feedback"
        DSPM["DebugStepsPaneModel (ILSpy/ViewModels/DebugStepsPaneModel.cs)"]
        DSV["DebugStepsView (ILSpy/Views/DebugSteps.axaml)"]
    end

    Context -- "Step()" --> Stepper
    Stepper -- "OnStepperUpdated" --> DSPM
    DSPM -- "Steps" --> DSV
    ILAst -- "Populates" --> Stepper
    CSharp -- "Populates" --> Stepper
```

- **`DebugStepsPaneModel`**: Manages the tree of recorded transform steps (`StepNodeViewModel`), enabling users to inspect intermediate states before and after individual IL and C# AST transforms [ILSpy/ViewModels/DebugStepsPaneModel.cs:56-128]().
- **`ILAstWritingOptions`**: Shared options (such as field sugar and logic operation sugar toggles) that configure how ILAst steps are rendered in the step viewer [ILSpy/ViewModels/DebugStepsPaneModel.cs:85-92]().

Sources: [ILSpy/ViewModels/DebugStepsPaneModel.cs:56-152](), [ICSharpCode.Decompiler/CSharp/Transforms/TransformContext.cs:81-116]()

## Decompilation Progress UI

Because decompilation runs asynchronously, the UI provides feedback through an overlay:
- **`WaitAdorner`**: A translucent progress overlay defined in `DecompilerTextView.axaml` that displays an indeterminate progress bar and a cancellation button [ILSpy/TextView/DecompilerTextView.axaml:27-70]().
- **Data Binding & Cancellation**: Binds to `IsDecompiling`, `ProgressTitle`, and `ProgressValue` properties on `DecompilerTabPageModel`, invoking cancellation through task token sources when aborted [ILSpy/TextView/DecompilerTabPageModel.cs:110-155]().

Sources: [ILSpy/TextView/DecompilerTextView.axaml:27-70](), [ILSpy/TextView/DecompilerTabPageModel.cs:110-155]()

---

# Page: Application Flow

# Application Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ILSpy.AddIn.VS2022/ILSpyInstance.cs](ILSpy.AddIn.VS2022/ILSpyInstance.cs)
- [ILSpy.ReadyToRun/ReadyToRunOptionsViewModel.cs](ILSpy.ReadyToRun/ReadyToRunOptionsViewModel.cs)
- [ILSpy.Tests/Analyzers/AnalyzerPaneVisibilityTests.cs](ILSpy.Tests/Analyzers/AnalyzerPaneVisibilityTests.cs)
- [ILSpy.Tests/Analyzers/AnalyzerResultHighlightTests.cs](ILSpy.Tests/Analyzers/AnalyzerResultHighlightTests.cs)
- [ILSpy.Tests/Analyzers/Library/MemberImplementsInterfaceAnalyzerTests.cs](ILSpy.Tests/Analyzers/Library/MemberImplementsInterfaceAnalyzerTests.cs)
- [ILSpy.Tests/AssemblyList/AssemblyListResetTests.cs](ILSpy.Tests/AssemblyList/AssemblyListResetTests.cs)
- [ILSpy.Tests/AssemblyList/AssemblyTreeExpanderHitboxTests.cs](ILSpy.Tests/AssemblyList/AssemblyTreeExpanderHitboxTests.cs)
- [ILSpy.Tests/AssemblyList/DefaultAssemblyListTests.cs](ILSpy.Tests/AssemblyList/DefaultAssemblyListTests.cs)
- [ILSpy.Tests/AssemblyList/ManageAssemblyListsButtonStateTests.cs](ILSpy.Tests/AssemblyList/ManageAssemblyListsButtonStateTests.cs)
- [ILSpy.Tests/AssemblyList/ManageAssemblyListsNameValidationTests.cs](ILSpy.Tests/AssemblyList/ManageAssemblyListsNameValidationTests.cs)
- [ILSpy.Tests/AssemblyList/ManageAssemblyListsSelectTests.cs](ILSpy.Tests/AssemblyList/ManageAssemblyListsSelectTests.cs)
- [ILSpy.Tests/AssemblyList/PreconfiguredAssemblyListTests.cs](ILSpy.Tests/AssemblyList/PreconfiguredAssemblyListTests.cs)
- [ILSpy.Tests/AssemblyList/SwitchListAndDeleteAllTests.cs](ILSpy.Tests/AssemblyList/SwitchListAndDeleteAllTests.cs)
- [ILSpy.Tests/AssemblyTree/StartupAboutWelcomeTests.cs](ILSpy.Tests/AssemblyTree/StartupAboutWelcomeTests.cs)
- [ILSpy.Tests/Bookmarks/BookmarkAnchoringTests.cs](ILSpy.Tests/Bookmarks/BookmarkAnchoringTests.cs)
- [ILSpy.Tests/Bookmarks/BookmarkContextMenuTests.cs](ILSpy.Tests/Bookmarks/BookmarkContextMenuTests.cs)
- [ILSpy.Tests/Bookmarks/BookmarkNavigationViewTests.cs](ILSpy.Tests/Bookmarks/BookmarkNavigationViewTests.cs)
- [ILSpy.Tests/Commands/HelpCommandTests.cs](ILSpy.Tests/Commands/HelpCommandTests.cs)
- [ILSpy.Tests/Commands/SaveCodeFallbackTests.cs](ILSpy.Tests/Commands/SaveCodeFallbackTests.cs)
- [ILSpy.Tests/Commands/SaveCodeProjectExportTests.cs](ILSpy.Tests/Commands/SaveCodeProjectExportTests.cs)
- [ILSpy.Tests/Commands/SingleInstanceTests.cs](ILSpy.Tests/Commands/SingleInstanceTests.cs)
- [ILSpy.Tests/Compare/CompareViewRenderTests.cs](ILSpy.Tests/Compare/CompareViewRenderTests.cs)
- [ILSpy.Tests/ContextMenus/ExportProjectEntryTests.cs](ILSpy.Tests/ContextMenus/ExportProjectEntryTests.cs)
- [ILSpy.Tests/ContextMenus/SaveCodeSolutionContextMenuTests.cs](ILSpy.Tests/ContextMenus/SaveCodeSolutionContextMenuTests.cs)
- [ILSpy.Tests/Diagnostics/StartupPerfTests.cs](ILSpy.Tests/Diagnostics/StartupPerfTests.cs)
- [ILSpy.Tests/Docking/RunInNewTabTests.cs](ILSpy.Tests/Docking/RunInNewTabTests.cs)
- [ILSpy.Tests/Docking/SingletonDocumentTabTests.cs](ILSpy.Tests/Docking/SingletonDocumentTabTests.cs)
- [ILSpy.Tests/Editor/FoldingContextMenuTests.cs](ILSpy.Tests/Editor/FoldingContextMenuTests.cs)
- [ILSpy.Tests/Editor/InlineUIElementCursorTests.cs](ILSpy.Tests/Editor/InlineUIElementCursorTests.cs)
- [ILSpy.Tests/FixtureAssembly.cs](ILSpy.Tests/FixtureAssembly.cs)
- [ILSpy.Tests/Input/HeadlessMmbPointerTests.cs](ILSpy.Tests/Input/HeadlessMmbPointerTests.cs)
- [ILSpy.Tests/Languages/ExportPreviewRowTests.cs](ILSpy.Tests/Languages/ExportPreviewRowTests.cs)
- [ILSpy.Tests/Languages/ProjectExportRunnerTests.cs](ILSpy.Tests/Languages/ProjectExportRunnerTests.cs)
- [ILSpy.Tests/Languages/ProjectExportTests.cs](ILSpy.Tests/Languages/ProjectExportTests.cs)
- [ILSpy.Tests/Languages/SolutionExportTests.cs](ILSpy.Tests/Languages/SolutionExportTests.cs)
- [ILSpy.Tests/MainWindow/MainToolBarLayoutTests.cs](ILSpy.Tests/MainWindow/MainToolBarLayoutTests.cs)
- [ILSpy.Tests/MainWindow/ToolPaneRegistryTests.cs](ILSpy.Tests/MainWindow/ToolPaneRegistryTests.cs)
- [ILSpy.Tests/Metadata/GoToTokenHistoryTests.cs](ILSpy.Tests/Metadata/GoToTokenHistoryTests.cs)
- [ILSpy.Tests/Metadata/PEHeaderTreeTests.cs](ILSpy.Tests/Metadata/PEHeaderTreeTests.cs)
- [ILSpy.Tests/Navigation/ViewStateRoundTripTests.cs](ILSpy.Tests/Navigation/ViewStateRoundTripTests.cs)
- [ILSpy.Tests/Options/DisplayFontSizeTests.cs](ILSpy.Tests/Options/DisplayFontSizeTests.cs)
- [ILSpy.Tests/Options/OptionsPageScrollReachTests.cs](ILSpy.Tests/Options/OptionsPageScrollReachTests.cs)
- [ILSpy.Tests/Options/OptionsTabTests.cs](ILSpy.Tests/Options/OptionsTabTests.cs)
- [ILSpy.Tests/Search/SearchInputFocusTests.cs](ILSpy.Tests/Search/SearchInputFocusTests.cs)
- [ILSpy.Tests/Search/SearchListSettleTests.cs](ILSpy.Tests/Search/SearchListSettleTests.cs)
- [ILSpy.Tests/Search/SearchPaneAssemblyListChangedTests.cs](ILSpy.Tests/Search/SearchPaneAssemblyListChangedTests.cs)
- [ILSpy.Tests/Search/SearchPaneNicetiesTests.cs](ILSpy.Tests/Search/SearchPaneNicetiesTests.cs)
- [ILSpy.Tests/Search/SearchPaneSortableColumnsTests.cs](ILSpy.Tests/Search/SearchPaneSortableColumnsTests.cs)
- [ILSpy.Tests/Search/SearchPaneStreamingTests.cs](ILSpy.Tests/Search/SearchPaneStreamingTests.cs)
- [ILSpy.Tests/Search/SearchPaneViewTests.cs](ILSpy.Tests/Search/SearchPaneViewTests.cs)
- [ILSpy.Tests/Search/SearchPrefixParsingTests.cs](ILSpy.Tests/Search/SearchPrefixParsingTests.cs)
- [ILSpy.Tests/Search/SearchProgressTests.cs](ILSpy.Tests/Search/SearchProgressTests.cs)
- [ILSpy.Tests/Search/SearchResultContextMenuTests.cs](ILSpy.Tests/Search/SearchResultContextMenuTests.cs)
- [ILSpy.Tests/Search/SearchResultFactoryIconTests.cs](ILSpy.Tests/Search/SearchResultFactoryIconTests.cs)
- [ILSpy.Tests/Search/SearchResultSortOrderTests.cs](ILSpy.Tests/Search/SearchResultSortOrderTests.cs)
- [ILSpy.Tests/Search/SearchTermFilterTests.cs](ILSpy.Tests/Search/SearchTermFilterTests.cs)
- [ILSpy.Tests/SessionSettingsTests.cs](ILSpy.Tests/SessionSettingsTests.cs)
- [ILSpy.Tests/SmartTextOutputExtensionsTests.cs](ILSpy.Tests/SmartTextOutputExtensionsTests.cs)
- [ILSpy.Tests/TreeNavigation.cs](ILSpy.Tests/TreeNavigation.cs)
- [ILSpy.Tests/TreeNodeAssertions.cs](ILSpy.Tests/TreeNodeAssertions.cs)
- [ILSpy.Tests/Util/ShellHelperTests.cs](ILSpy.Tests/Util/ShellHelperTests.cs)
- [ILSpy.Tests/Waiters.cs](ILSpy.Tests/Waiters.cs)
- [ILSpy/AppEnv/CommandLineArguments.cs](ILSpy/AppEnv/CommandLineArguments.cs)
- [ILSpy/AppEnv/SingleInstance.cs](ILSpy/AppEnv/SingleInstance.cs)
- [ILSpy/AppEnv/UiContext.cs](ILSpy/AppEnv/UiContext.cs)
- [ILSpy/Assets/Icons/AssemblyList.svg](ILSpy/Assets/Icons/AssemblyList.svg)
- [ILSpy/Assets/Icons/CollapseAll.svg](ILSpy/Assets/Icons/CollapseAll.svg)
- [ILSpy/Assets/Icons/Literal.svg](ILSpy/Assets/Icons/Literal.svg)
- [ILSpy/Assets/Icons/Refresh.svg](ILSpy/Assets/Icons/Refresh.svg)
- [ILSpy/Assets/Icons/Sort.svg](ILSpy/Assets/Icons/Sort.svg)
- [ILSpy/Commands/AboutCommand.cs](ILSpy/Commands/AboutCommand.cs)
- [ILSpy/Commands/BrowseBackCommand.cs](ILSpy/Commands/BrowseBackCommand.cs)
- [ILSpy/Commands/CreateDiagramContextMenuEntry.cs](ILSpy/Commands/CreateDiagramContextMenuEntry.cs)
- [ILSpy/Commands/ExportProjectContextMenuEntry.cs](ILSpy/Commands/ExportProjectContextMenuEntry.cs)
- [ILSpy/Commands/ExtractPackageEntryContextMenuEntry.cs](ILSpy/Commands/ExtractPackageEntryContextMenuEntry.cs)
- [ILSpy/Commands/FoldingContextMenuEntries.cs](ILSpy/Commands/FoldingContextMenuEntries.cs)
- [ILSpy/Commands/HelpCommands.cs](ILSpy/Commands/HelpCommands.cs)
- [ILSpy/Commands/OpenCommandLineHereContextMenuEntry.cs](ILSpy/Commands/OpenCommandLineHereContextMenuEntry.cs)
- [ILSpy/Commands/OpenContainingFolderContextMenuEntry.cs](ILSpy/Commands/OpenContainingFolderContextMenuEntry.cs)
- [ILSpy/Commands/PdbGenerator.cs](ILSpy/Commands/PdbGenerator.cs)
- [ILSpy/Commands/ProjectExport.cs](ILSpy/Commands/ProjectExport.cs)
- [ILSpy/Commands/ProjectExportOptions.cs](ILSpy/Commands/ProjectExportOptions.cs)
- [ILSpy/Commands/ProjectExporter.cs](ILSpy/Commands/ProjectExporter.cs)
- [ILSpy/Commands/ResourceLinkGenerator.cs](ILSpy/Commands/ResourceLinkGenerator.cs)
- [ILSpy/Commands/SaveCodeHelper.cs](ILSpy/Commands/SaveCodeHelper.cs)
- [ILSpy/Commands/ShowOptionsCommand.cs](ILSpy/Commands/ShowOptionsCommand.cs)
- [ILSpy/Commands/ShowSearchToolbarCommand.cs](ILSpy/Commands/ShowSearchToolbarCommand.cs)
- [ILSpy/Commands/SimpleCommand.cs](ILSpy/Commands/SimpleCommand.cs)
- [ILSpy/Commands/ViewCommands.cs](ILSpy/Commands/ViewCommands.cs)
- [ILSpy/FireAndForgetExtensions.cs](ILSpy/FireAndForgetExtensions.cs)
- [ILSpy/LanguageSettings.cs](ILSpy/LanguageSettings.cs)
- [ILSpy/NavigationEntry.cs](ILSpy/NavigationEntry.cs)
- [ILSpy/NavigationHistory.cs](ILSpy/NavigationHistory.cs)
- [ILSpy/Options/DecompilerSettingsPanel.axaml](ILSpy/Options/DecompilerSettingsPanel.axaml)
- [ILSpy/Options/DecompilerSettingsPanel.axaml.cs](ILSpy/Options/DecompilerSettingsPanel.axaml.cs)
- [ILSpy/Options/DecompilerSettingsViewModel.cs](ILSpy/Options/DecompilerSettingsViewModel.cs)
- [ILSpy/Options/DisplaySettingsPanel.axaml.cs](ILSpy/Options/DisplaySettingsPanel.axaml.cs)
- [ILSpy/Options/DisplaySettingsViewModel.cs](ILSpy/Options/DisplaySettingsViewModel.cs)
- [ILSpy/Options/IOptionPage.cs](ILSpy/Options/IOptionPage.cs)
- [ILSpy/Options/MiscSettingsViewModel.cs](ILSpy/Options/MiscSettingsViewModel.cs)
- [ILSpy/Options/OptionsPageModel.cs](ILSpy/Options/OptionsPageModel.cs)
- [ILSpy/Options/OptionsPageView.axaml](ILSpy/Options/OptionsPageView.axaml)
- [ILSpy/Options/OptionsPageView.axaml.cs](ILSpy/Options/OptionsPageView.axaml.cs)
- [ILSpy/Program.cs](ILSpy/Program.cs)
- [ILSpy/Search/AvaloniaSearchResultFactory.cs](ILSpy/Search/AvaloniaSearchResultFactory.cs)
- [ILSpy/Search/RunningSearch.cs](ILSpy/Search/RunningSearch.cs)
- [ILSpy/Search/SearchPane.axaml](ILSpy/Search/SearchPane.axaml)
- [ILSpy/Search/SearchPane.axaml.cs](ILSpy/Search/SearchPane.axaml.cs)
- [ILSpy/Search/SearchPaneModel.cs](ILSpy/Search/SearchPaneModel.cs)
- [ILSpy/SessionSettings.cs](ILSpy/SessionSettings.cs)
- [ILSpy/SmartTextOutputExtensions.cs](ILSpy/SmartTextOutputExtensions.cs)
- [ILSpy/TextView/DecompilerTextViewState.cs](ILSpy/TextView/DecompilerTextViewState.cs)
- [ILSpy/TextView/UIElementGenerator.cs](ILSpy/TextView/UIElementGenerator.cs)
- [ILSpy/Util/ShellHelper.Windows.cs](ILSpy/Util/ShellHelper.Windows.cs)
- [ILSpy/Util/ShellHelper.cs](ILSpy/Util/ShellHelper.cs)
- [ILSpy/Views/CreateListDialog.axaml](ILSpy/Views/CreateListDialog.axaml)
- [ILSpy/Views/CreateListDialog.axaml.cs](ILSpy/Views/CreateListDialog.axaml.cs)
- [ILSpy/Views/ExportProjectDialog.axaml](ILSpy/Views/ExportProjectDialog.axaml)
- [ILSpy/Views/ExportProjectDialog.axaml.cs](ILSpy/Views/ExportProjectDialog.axaml.cs)
- [ILSpy/Views/ManageAssemblyListsDialog.axaml](ILSpy/Views/ManageAssemblyListsDialog.axaml)
- [ILSpy/Views/ManageAssemblyListsDialog.axaml.cs](ILSpy/Views/ManageAssemblyListsDialog.axaml.cs)

</details>



This page documents the application lifecycle of ILSpy, covering startup, command-line processing, single-instance management, session settings, assembly list management, search execution, options dialogs, MEF-based extensibility, project export, NuGet feeds, and update checking.

## Startup and Single Instance Management

ILSpy's execution pipeline starts in `Program.cs` and `App.axaml.cs`. The initialization sequence validates command-line parameters, enforces single-instance policies via named pipes or mutexes, initializes the MEF composition container, and restores the previous session state.

Title: "StartupAndInstanceManagement"
```mermaid
flowchart TD
    Start["Program.Main()"] --> ParseArgs["CommandLineArguments.Create()"]
    ParseArgs --> LoadSettings["AppComposition.GetExport(typeof(SettingsService))"]
    LoadSettings --> CheckSingle["SingleInstance.IsFirstInstance()"]
    CheckSingle --> SingleInstance{"Single Instance?"}
    
    SingleInstance -- "No" --> SendArgs["Send Arguments via Named Pipe"]
    SendArgs --> Shutdown["Environment.Exit(0)"]
    
    SingleInstance -- "Yes" --> InitDI["AppComposition.Initialize()"]
    
    InitDI --> RegPlugins["Scan & Load Plugins (*.Plugin.dll)"]
    RegPlugins --> BindExports["MEF Container Export Resolution"]
    
    BindExports --> SetupUI["ThemeManager & Culture Configuration"]
    SetupUI --> LoadLists["AssemblyListManager.LoadList()"]
    LoadLists --> Run["MainWindow.Show()"]
```

The startup sequence performs these critical tasks:
1. **Early Argument Parsing**: Wraps raw arguments using `CommandLineArguments.Create` [ILSpy/AppEnv/CommandLineArguments.cs:26-30]().
2. **Single Instance Enforcement**: Checks `SingleInstance.IsFirstInstance` and forwards arguments through a named pipe server if an instance is already active [ILSpy/App.axaml.cs:69-82]().
3. **MEF Composition**: `AppComposition` discovers extensions (`IContextMenuEntry`, `IOptionPage`, `Language`) [ILSpy/AppEnv/AppComposition.cs:30-50]().

Sources: [ILSpy/App.axaml.cs:67-132](), [ILSpy/AppEnv/CommandLineArguments.cs:26-117](), [ILSpy/Views/MainWindow.axaml.cs:41-60](), [ILSpy/AppEnv/SingleInstance.cs:20-50]()

## Command-Line Handling

The `CommandLineArguments` class parses parameters for automation, shell integration, and direct file loading.

| Property | CLI Flag | Description |
| :--- | :--- | :--- |
| `AssembliesToLoad` | (Positional) | List of file paths to assemblies to open [ILSpy/AppEnv/CommandLineArguments.cs:33-33](). |
| `SingleInstance` | `--newinstance` | If false, forces a new window instance [ILSpy/AppEnv/CommandLineArguments.cs:40-40](). |
| `NavigateTo` | `--navigateto` | Member or Type name to select on load [ILSpy/AppEnv/CommandLineArguments.cs:47-47](). |
| `Search` | `--search` | Term to populate the search pane [ILSpy/AppEnv/CommandLineArguments.cs:54-54](). |
| `Language` | `--language` | Sets the initial decompiler language [ILSpy/AppEnv/CommandLineArguments.cs:61-61](). |

Sources: [ILSpy/AppEnv/CommandLineArguments.cs:26-117](), [ILSpy/App.axaml.cs:69-82]()

## Session and Assembly List Management

ILSpy separates global preferences from volatile session data. `SessionSettings` tracks per-session UI layout and state, persisting to `ILSpy.xml` under `<SessionSettings>` [ILSpy/SessionSettings.cs:35-40]().

* **State Persistence**: Stores `ActiveAssemblyList`, `WindowState`, `WindowPosition`, `WindowSize`, `Theme`, and `ActiveTreeViewPath` [ILSpy/SessionSettings.cs:48-80]().
* **Assembly Lists**: `AssemblyListManager` manages named collections of loaded assemblies. `SessionSettings.ActiveAssemblyList` dictates which collection initializes into the `AssemblyTreeModel` on startup [ILSpy/SessionSettings.cs:48-49](), [ICSharpCode.ILSpyX/AssemblyListManager.cs:1-50]().
* **Navigation History**: `NavigationHistory<T>` tracks back/forward state with duplicate collapsing for rapid selections [ILSpy/Navigation/NavigationHistory.cs:31-147]().

Sources: [ILSpy/SessionSettings.cs:39-134](), [ICSharpCode.ILSpyX/AssemblyListManager.cs:1-50](), [ICSharpCode.ILSpyX/AssemblyList.cs:40-60](), [ILSpy/Navigation/NavigationHistory.cs:31-147]()

## Extensibility and Command Architecture

ILSpy relies on Managed Extensibility Framework (MEF) attributes to discover UI components dynamically.

* **Main Menu & Toolbars**: Commands export via `ExportMainMenuCommandAttribute`, specifying `ParentMenuID`, `Header`, and `MenuOrder` [ILSpy/Commands/AboutCommand.cs:42-42]().
* **Context Menus**: Extensions implement `IContextMenuEntry` decorated with `ExportContextMenuEntryAttribute` [ILSpy/Commands/ExtractPackageEntryContextMenuEntry.cs:48-51](). `TextViewContext` supplies runtime context (selected nodes, text offsets) to evaluate `IsVisible` and `IsEnabled` [ILSpy/Commands/ExtractPackageEntryContextMenuEntry.cs:60-63]().

Sources: [ILSpy/Views/MainMenu.axaml.cs:47-80](), [ILSpy/Commands/AboutCommand.cs:42-84](), [ILSpy/Commands/ExtractPackageEntryContextMenuEntry.cs:48-78]()

## Docking and Tab Management

Workspace layout is governed by `DockWorkspace` utilizing `Dock.Avalonia`. 
* **Preview Tab**: Manages a single transient document tab that gets overwritten by subsequent tree selections unless pinned or opened via `OpenNodeInNewTab` [ILSpy/Commands/DecompileInNewViewCommand.cs:61-86]().
* **Static Pages**: Special tabs like About or Options are marked static using `RecordStaticPage` so they are reused rather than overwritten [ILSpy/Commands/AboutCommand.cs:76-83]().

Sources: [ILSpy/Commands/DecompileInNewViewCommand.cs:61-86](), [ILSpy/Commands/AboutCommand.cs:71-84]()

## Search Pane Architecture

The `SearchPaneModel` orchestrates real-time metadata queries by coordinating background searches via `RunningSearch` [ILSpy/Search/RunningSearch.cs:47-55]().

Title: "SearchExecutionPipeline"
```mermaid
sequenceDiagram
    participant UI as SearchPaneModel
    participant RS as RunningSearch
    participant AL as AssemblyList
    participant DT as DispatcherTimer

    UI->>RS: Start()
    activate RS
    RS->>AL: EnumerateAllAssemblies()
    loop For each MetadataFile
        RS->>RS: strategy.Search(module)
        RS->>RS: queue.Enqueue(SearchResult)
    end
    deactivate RS
    
    loop Every 16ms (RefreshIntervalMs)
        DT->>RS: OnDrainTick()
        RS->>UI: sink.Add(results from queue)
        Note right of RS: Respects 10ms Budget
    end
```

* **Search Modes**: Twelve modes including `TypeAndMember`, `Method`, `Resource`, and `MetadataToken` [ILSpy/Search/SearchPaneModel.cs:58-74]().
* **Streaming & Throttling**: `RunningSearch` enqueues hits into a thread-safe `ConcurrentQueue`, drained by the UI thread on a 16ms render timer respecting a 10ms time budget [ILSpy/Search/RunningSearch.cs:49-57]().
* **Persistence**: `SelectedSearchMode` round-trips through `SessionSettings` [ILSpy/SessionSettings.cs:97-98](), [ILSpy/Search/SearchPaneModel.cs:145-149]().

Sources: [ILSpy/Search/SearchPaneModel.cs:58-150](), [ILSpy/Search/RunningSearch.cs:49-118](), [ILSpy/Search/SearchPane.axaml:56-61]()

## Options Dialogs and Settings

Options panels are driven by `IOptionPage` exports bound to view models like `DisplaySettingsViewModel` and `MiscSettingsViewModel` [ILSpy/Options/DisplaySettingsViewModel.cs:37-38](), [ILSpy/Options/MiscSettingsViewModel.cs:31-32]().
* **Theme & Font Management**: `DisplaySettingsViewModel` binds directly to `SessionSettings.Theme` and enumerates platform font families via `FontManager.Current.SystemFonts` [ILSpy/Options/DisplaySettingsViewModel.cs:45-51](), [ILSpy/Options/DisplaySettingsViewModel.cs:91-94]().
* **Settings Services**: Aggregated configuration models persist changes back through the `SettingsService` pipeline.

Sources: [ILSpy/Options/DisplaySettingsViewModel.cs:37-95](), [ILSpy/Options/MiscSettingsViewModel.cs:31-54]()

## Specialized Features

* **Project Export**: Allows converting assemblies or entire package hierarchies into MSBuild SDK-style solution and project layouts via `WholeProjectDecompiler` [ILSpy/Commands/ExtractPackageEntryContextMenuEntry.cs:48-91]().
* **NuGet Feed Integration**: Facilitates browsing and downloading packages using `NuGetFeedClient` and `NuGetIconLoader` [ILSpy/Commands/FileCommands.cs:127-148]().
* **Update Checking**: Managed via `UpdatePanelViewModel` and surfaced in `AboutCommand`, checking remote endpoints and configuring automated weekly update checks [ILSpy/Commands/AboutCommand.cs:134-168]().

Sources: [ILSpy/Commands/ExtractPackageEntryContextMenuEntry.cs:48-91](), [ILSpy/Commands/AboutCommand.cs:134-168]()

---

# Page: Metadata and PE Viewer

# Metadata and PE Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler/DebugInfo/KnownGuids.cs](ICSharpCode.Decompiler/DebugInfo/KnownGuids.cs)
- [ILSpy.Tests/Metadata/CustomDebugInformationRowDetailsTests.cs](ILSpy.Tests/Metadata/CustomDebugInformationRowDetailsTests.cs)
- [ILSpy.Tests/Metadata/MetadataColumnBuilderTests.cs](ILSpy.Tests/Metadata/MetadataColumnBuilderTests.cs)
- [ILSpy.Tests/Metadata/MetadataFilterRowEndToEndTests.cs](ILSpy.Tests/Metadata/MetadataFilterRowEndToEndTests.cs)
- [ILSpy.Tests/Metadata/MetadataFilterTests.cs](ILSpy.Tests/Metadata/MetadataFilterTests.cs)
- [ILSpy.Tests/Metadata/MetadataRowActivationTests.cs](ILSpy.Tests/Metadata/MetadataRowActivationTests.cs)
- [ILSpy.Tests/Metadata/MetadataRowDetailsTests.cs](ILSpy.Tests/Metadata/MetadataRowDetailsTests.cs)
- [ILSpy.Tests/Metadata/MetadataTokenNavigationTests.cs](ILSpy.Tests/Metadata/MetadataTokenNavigationTests.cs)
- [ILSpy.Tests/Metadata/TypedMetadataTableTreeTests.cs](ILSpy.Tests/Metadata/TypedMetadataTableTreeTests.cs)
- [ILSpy.Tests/Themes/LinkColorTests.cs](ILSpy.Tests/Themes/LinkColorTests.cs)
- [ILSpy.Tests/Themes/TabItemColorTests.cs](ILSpy.Tests/Themes/TabItemColorTests.cs)
- [ILSpy.Tests/Themes/ThemeManagerTests.cs](ILSpy.Tests/Themes/ThemeManagerTests.cs)
- [ILSpy/Metadata/CoffHeaderTreeNode.cs](ILSpy/Metadata/CoffHeaderTreeNode.cs)
- [ILSpy/Metadata/CorTables/AssemblyTableTreeNode.cs](ILSpy/Metadata/CorTables/AssemblyTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/ClassLayoutTableTreeNode.cs](ILSpy/Metadata/CorTables/ClassLayoutTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/ConstantTableTreeNode.cs](ILSpy/Metadata/CorTables/ConstantTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/CustomAttributeTableTreeNode.cs](ILSpy/Metadata/CorTables/CustomAttributeTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/EventMapTableTreeNode.cs](ILSpy/Metadata/CorTables/EventMapTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/EventTableTreeNode.cs](ILSpy/Metadata/CorTables/EventTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/ExportedTypeTableTreeNode.cs](ILSpy/Metadata/CorTables/ExportedTypeTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/FieldLayoutTableTreeNode.cs](ILSpy/Metadata/CorTables/FieldLayoutTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/FieldMarshalTableTreeNode.cs](ILSpy/Metadata/CorTables/FieldMarshalTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/FieldRVATableTreeNode.cs](ILSpy/Metadata/CorTables/FieldRVATableTreeNode.cs)
- [ILSpy/Metadata/CorTables/FieldTableTreeNode.cs](ILSpy/Metadata/CorTables/FieldTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/GenericParamConstraintTableTreeNode.cs](ILSpy/Metadata/CorTables/GenericParamConstraintTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/GenericParamTableTreeNode.cs](ILSpy/Metadata/CorTables/GenericParamTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/ImplMapTableTreeNode.cs](ILSpy/Metadata/CorTables/ImplMapTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/InterfaceImplTableTreeNode.cs](ILSpy/Metadata/CorTables/InterfaceImplTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/ManifestResourceTableTreeNode.cs](ILSpy/Metadata/CorTables/ManifestResourceTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/MemberRefTableTreeNode.cs](ILSpy/Metadata/CorTables/MemberRefTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/MethodImplTableTreeNode.cs](ILSpy/Metadata/CorTables/MethodImplTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/MethodSemanticsTableTreeNode.cs](ILSpy/Metadata/CorTables/MethodSemanticsTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/MethodSpecTableTreeNode.cs](ILSpy/Metadata/CorTables/MethodSpecTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/MethodTableTreeNode.cs](ILSpy/Metadata/CorTables/MethodTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/ModuleRefTableTreeNode.cs](ILSpy/Metadata/CorTables/ModuleRefTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/NestedClassTableTreeNode.cs](ILSpy/Metadata/CorTables/NestedClassTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/ParamTableTreeNode.cs](ILSpy/Metadata/CorTables/ParamTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/PropertyMapTableTreeNode.cs](ILSpy/Metadata/CorTables/PropertyMapTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/PropertyTableTreeNode.cs](ILSpy/Metadata/CorTables/PropertyTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/PtrTableTreeNode.cs](ILSpy/Metadata/CorTables/PtrTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/TypeDefTableTreeNode.cs](ILSpy/Metadata/CorTables/TypeDefTableTreeNode.cs)
- [ILSpy/Metadata/CorTables/TypeSpecTableTreeNode.cs](ILSpy/Metadata/CorTables/TypeSpecTableTreeNode.cs)
- [ILSpy/Metadata/DataDirectoriesTreeNode.cs](ILSpy/Metadata/DataDirectoriesTreeNode.cs)
- [ILSpy/Metadata/DebugDirectoryTreeNode.cs](ILSpy/Metadata/DebugDirectoryTreeNode.cs)
- [ILSpy/Metadata/DebugTables/CustomDebugInformationTableTreeNode.cs](ILSpy/Metadata/DebugTables/CustomDebugInformationTableTreeNode.cs)
- [ILSpy/Metadata/DebugTables/DocumentTableTreeNode.cs](ILSpy/Metadata/DebugTables/DocumentTableTreeNode.cs)
- [ILSpy/Metadata/DebugTables/ImportScopeTableTreeNode.cs](ILSpy/Metadata/DebugTables/ImportScopeTableTreeNode.cs)
- [ILSpy/Metadata/DebugTables/LocalConstantTableTreeNode.cs](ILSpy/Metadata/DebugTables/LocalConstantTableTreeNode.cs)
- [ILSpy/Metadata/DebugTables/LocalScopeTableTreeNode.cs](ILSpy/Metadata/DebugTables/LocalScopeTableTreeNode.cs)
- [ILSpy/Metadata/DebugTables/LocalVariableTableTreeNode.cs](ILSpy/Metadata/DebugTables/LocalVariableTableTreeNode.cs)
- [ILSpy/Metadata/DebugTables/MethodDebugInformationTableTreeNode.cs](ILSpy/Metadata/DebugTables/MethodDebugInformationTableTreeNode.cs)
- [ILSpy/Metadata/DebugTables/StateMachineMethodTableTreeNode.cs](ILSpy/Metadata/DebugTables/StateMachineMethodTableTreeNode.cs)
- [ILSpy/Metadata/DosHeaderTreeNode.cs](ILSpy/Metadata/DosHeaderTreeNode.cs)
- [ILSpy/Metadata/Helpers.cs](ILSpy/Metadata/Helpers.cs)
- [ILSpy/Metadata/MetadataColumnBuilder.cs](ILSpy/Metadata/MetadataColumnBuilder.cs)
- [ILSpy/Metadata/MetadataRowDetails.cs](ILSpy/Metadata/MetadataRowDetails.cs)
- [ILSpy/Metadata/MetadataTableTreeNode.cs](ILSpy/Metadata/MetadataTableTreeNode.cs)
- [ILSpy/Metadata/MetadataTablesTreeNode.cs](ILSpy/Metadata/MetadataTablesTreeNode.cs)
- [ILSpy/Metadata/MetadataTokenReference.cs](ILSpy/Metadata/MetadataTokenReference.cs)
- [ILSpy/Metadata/MetadataTreeNode.cs](ILSpy/Metadata/MetadataTreeNode.cs)
- [ILSpy/Metadata/OptionalHeaderTreeNode.cs](ILSpy/Metadata/OptionalHeaderTreeNode.cs)
- [ILSpy/ViewModels/MetadataTablePageModel.cs](ILSpy/ViewModels/MetadataTablePageModel.cs)
- [ILSpy/Views/MetadataTablePage.axaml](ILSpy/Views/MetadataTablePage.axaml)
- [ILSpy/Views/MetadataTablePage.axaml.cs](ILSpy/Views/MetadataTablePage.axaml.cs)

</details>



The Metadata and PE Viewer subsystem provides an interactive inspection interface for Portable Executable (PE) headers, CLI metadata tables, heaps, and debug directories within loaded assemblies. Built on top of Avalonia `DataGrid` components and `System.Reflection.Metadata`, the subsystem enables developers to traverse raw metadata structures, evaluate flag bitfields, filter table rows, and execute bi-directional token navigation between metadata rows and decompiled code entities.

---

## 1. Metadata Subtree Architecture

The metadata exploration interface roots itself under each loaded assembly tree node via `MetadataTreeNode`. When a user expands an assembly's metadata node, `MetadataTreeNode.LoadChildren()` instantiates container nodes for PE headers, metadata tables, and the four metadata heaps (`#Strings`, `#US`, `#GUID`, and `#Blob`) [ILSpy/Metadata/MetadataTreeNode.cs:115-132]().

```mermaid
graph TD
    A["MetadataTreeNode"] --> B["DosHeaderTreeNode"]
    A --> C["CoffHeaderTreeNode"]
    A --> D["OptionalHeaderTreeNode"]
    A --> E["DataDirectoriesTreeNode"]
    A --> F["DebugDirectoryTreeNode"]
    A --> G["MetadataTablesTreeNode"]
    A --> H["StringHeapTreeNode"]
    A --> I["UserStringHeapTreeNode"]
    A --> J["GuidHeapTreeNode"]
    A --> K["BlobHeapTreeNode"]
    
    G --> L["ModuleTableTreeNode"]
    G --> M["TypeDefTableTreeNode"]
    G --> N["MethodTableTreeNode"]
    G --> O["CustomDebugInformationTableTreeNode"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: Metadata Subtree Hierarchy and Code Entities*

The `MetadataTablesTreeNode` manages the discovery of ECMA-335 metadata tables. By consulting settings from `SettingsService.DisplaySettings.HideEmptyMetadataTables`, it selectively suppresses tables containing zero rows to maintain a concise navigation surface [ILSpy/Metadata/MetadataTablesTreeNode.cs:65-84]().

Sources:
- `ILSpy/Metadata/MetadataTreeNode.cs` [38-133]()
- `ILSpy/Metadata/MetadataTablesTreeNode.cs` [39-84]()

---

## 2. PE Header and Directory Nodes

Low-level file layout structures are exposed as dedicated tree nodes that present structured table views when activated.

* **COFF Header (`CoffHeaderTreeNode`)**: Parses the 20-byte COFF header from `PEFile.Reader.PEHeaders.CoffHeader` [ILSpy/Metadata/CoffHeaderTreeNode.cs:35-92](). The 16-bit `Characteristics` field is unpacked into individual `BitEntry` row details (e.g., relocation info stripped, large address aware, DLL attributes).
* **Optional Header (`OptionalHeaderTreeNode`)**: Handles PE32 and PE32+ layout variations, reading image base, sizes, subsystem versions, and unpacking `DllCharacteristics` bitmasks into descriptive flags [ILSpy/Metadata/OptionalHeaderTreeNode.cs:36-119]().
* **Debug Directory (`DebugDirectoryTreeNode`)**: Enumerates debug directory entries (CodeView, PDB checksums, embedded portable PDBs) [ILSpy/Metadata/DebugDirectoryTreeNode.cs:39-128](). Entries of type `EmbeddedPortablePdb` instantiate a nested `MetadataTreeNode` containing the debug metadata tables (`Document`, `MethodDebugInformation`, etc.) [ILSpy/Metadata/DebugDirectoryTreeNode.cs:104-114]().

| Tree Node Class | Underlying PE Component | Default View Mode |
| :--- | :--- | :--- |
| `DosHeaderTreeNode` | MS-DOS Stub & Header | `MetadataTablePage` (`Entry`) |
| `CoffHeaderTreeNode` | COFF File Header | `MetadataTablePage` (`Entry`) |
| `OptionalHeaderTreeNode` | PE Optional Header (PE32/PE32+) | `MetadataTablePage` (`Entry`) |
| `DebugDirectoryTreeNode` | PE Debug Directory Entries | `MetadataTablePage` (`DebugDirectoryEntryView`) |

Sources:
- `ILSpy/Metadata/CoffHeaderTreeNode.cs` [35-92]()
- `ILSpy/Metadata/OptionalHeaderTreeNode.cs` [36-120]()
- `ILSpy/Metadata/DebugDirectoryTreeNode.cs` [39-128]()

---

## 3. Metadata Tables and Row View Models

Metadata tables are implemented via `MetadataTableTreeNode<TEntity>`, which abstracts table loading, caching, and row-detail presentation. Each ECMA-335 table maps to a typed row viewmodel (`TEntity`) annotated with `ColumnInfoAttribute` metadata.

```csharp
public sealed class CustomDebugInformationTableTreeNode : MetadataTableTreeNode<CustomDebugInformationTableTreeNode.CustomDebugInformationEntry>
{
    protected override IReadOnlyList<CustomDebugInformationEntry> LoadTable()
    {
        var list = new List<CustomDebugInformationEntry>();
        foreach (var row in metadataFile.Metadata.CustomDebugInformation)
            list.Add(new CustomDebugInformationEntry(metadataFile, row));
        return list;
    }
}
```

Complex metadata tables like `CustomDebugInformationTableTreeNode` configure row detail templates to render structured sub-grids, decoded JSON source-link strings, or hoisted local scopes beneath selected rows [ILSpy/Metadata/DebugTables/CustomDebugInformationTableTreeNode.cs:53-97]().

Sources:
- `ILSpy/Metadata/MetadataTableTreeNode.cs` [40-156]()
- `ILSpy/Metadata/DebugTables/CustomDebugInformationTableTreeNode.cs` [53-97]()

---

## 4. DataGrid Column Building and Reflection

`MetadataColumnBuilder` generates Avalonia `DataGridColumn` instances dynamically by reflecting over public properties of `TEntity` types [ILSpy/Metadata/MetadataColumnBuilder.cs:40-65]().

```mermaid
graph TD
    A["MetadataColumnBuilder.Populate"] --> B["descriptorCache.GetOrAdd"]
    B --> C["Type.GetProperties"]
    C --> D["Filter out RowDetails, BitEntry lists, Tooltips"]
    D --> E["BuildColumnDescriptor"]
    E --> F["BuildTokenColumn or BuildTextColumn"]
    F --> G["BuildHeader with Filter TextBox"]
    G --> H["page.Columns"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 2: Column Generation Flow in `MetadataColumnBuilder`*

* **Column Caching**: Reflection descriptors are cached thread-safely in `descriptorCache` keyed by entry type to avoid repeated property scans [ILSpy/Metadata/MetadataColumnBuilder.cs:49-65]().
* **Column Formatting**: `ColumnInfoAttribute` specifies formatting strings (e.g., `"X8"` for tokens and heap offsets) and classifies columns via `ColumnKind` (`Other`, `HeapOffset`, `Token`) [ILSpy/Metadata/Helpers.cs:32-55]().
* **Header Integration**: Each column header embeds a text block and a filter input `TextBox` wired to the page's `ColumnFilters` collection [ILSpy/Metadata/MetadataColumnBuilder.cs:73-94]().

Sources:
- `ILSpy/Metadata/MetadataColumnBuilder.cs` [40-128]()
- `ILSpy/Metadata/Helpers.cs` [32-55]()

---

## 5. UI View Layer, Row Details, and Token Navigation

The UI tier consists of `MetadataTablePage` (a custom `UserControl`) bound to `MetadataTablePageModel` [ILSpy/Views/MetadataTablePage.axaml.cs:47-75](), [ILSpy/ViewModels/MetadataTablePageModel.cs:37-44]().

* **Row Activation**: Double-clicking a grid row triggers `MetadataTablePageModel.RaiseRowActivated()`, which resolves the metadata token to an `IEntity` and navigates the workspace or opens a new tab [ILSpy/Views/MetadataTablePage.axaml.cs:77-90](), [ILSpy/ViewModels/MetadataTablePageModel.cs:135-145]().
* **Token Hyperlinks & Navigation**: Cells marked with `ColumnKind.Token` act as interactive navigation links. Pressing `Ctrl+G` or activating a token cell dispatches a navigation request (`NavigateToCellRequested`), allowing users to jump directly between referencing and referenced table rows [ILSpy/Views/MetadataTablePage.axaml.cs:137-158](), [ILSpy/ViewModels/MetadataTablePageModel.cs:128-132]().
* **Row Details Presentation**: `MetadataRowDetails` provides templates for rendering expandable sub-rows and flag-bit checkboxes when `RowDetailsVisibilityMode` is set to `VisibleWhenSelected` or `Collapsed` [ILSpy/ViewModels/MetadataTablePageModel.cs:63-79]().

Sources:
- `ILSpy/Views/MetadataTablePage.axaml.cs` [47-158]()
- `ILSpy/ViewModels/MetadataTablePageModel.cs` [37-146]()

---

## 6. Filtering and Predicate Evaluation

`MetadataTablePageModel` coordinates live filtering across columns via `ColumnFilter` entries [ILSpy/ViewModels/MetadataTablePageModel.cs:81-96]().

* **AND-ed Predicates**: Every non-empty column filter must match its corresponding property value for a row to pass [ILSpy.Tests/Metadata/MetadataFilterTests.cs:62-92]().
* **Regex Support**: Enclosing filter text in forward slashes (e.g., `/^System/`) automatically switches the filter from a case-insensitive substring match to a regular expression match, with graceful fallback on malformed patterns [ILSpy.Tests/Metadata/MetadataFilterTests.cs:131-161]().
* **Change Notification**: Changing `ColumnFilter.Text` raises `ColumnFilterChanged`, triggering an immediate refresh of the underlying `DataGridCollectionView` [ILSpy.Tests/Metadata/MetadataFilterTests.cs:96-110]().

Sources:
- `ILSpy.Tests/Metadata/MetadataFilterTests.cs` [40-176]()

---

# Page: Assembly Handling

# Assembly Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler.Tests/Metadata/WebCilFileTests.cs](ICSharpCode.Decompiler.Tests/Metadata/WebCilFileTests.cs)
- [ICSharpCode.Decompiler.Tests/SingleFileBundleTests.cs](ICSharpCode.Decompiler.Tests/SingleFileBundleTests.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Issue1145.cs](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Issue1145.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Issue1145.il](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Issue1145.il)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/PropertiesAndEvents.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/PropertiesAndEvents.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/IAnnotatable.cs](ICSharpCode.Decompiler/CSharp/Syntax/IAnnotatable.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/PatternMatching/Backreference.cs](ICSharpCode.Decompiler/CSharp/Syntax/PatternMatching/Backreference.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/PatternMatching/Choice.cs](ICSharpCode.Decompiler/CSharp/Syntax/PatternMatching/Choice.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/PatternMatching/NamedNode.cs](ICSharpCode.Decompiler/CSharp/Syntax/PatternMatching/NamedNode.cs)
- [ICSharpCode.Decompiler/Metadata/MetadataFile.cs](ICSharpCode.Decompiler/Metadata/MetadataFile.cs)
- [ICSharpCode.Decompiler/Metadata/PEFile.cs](ICSharpCode.Decompiler/Metadata/PEFile.cs)
- [ICSharpCode.Decompiler/Metadata/PropertyAndEventBackingFieldLookup.cs](ICSharpCode.Decompiler/Metadata/PropertyAndEventBackingFieldLookup.cs)
- [ICSharpCode.Decompiler/Metadata/Resource.cs](ICSharpCode.Decompiler/Metadata/Resource.cs)
- [ICSharpCode.Decompiler/Metadata/WebCilFile.cs](ICSharpCode.Decompiler/Metadata/WebCilFile.cs)
- [ICSharpCode.Decompiler/Properties/AssemblyInfo.cs](ICSharpCode.Decompiler/Properties/AssemblyInfo.cs)
- [ICSharpCode.Decompiler/Properties/DecompilerVersionInfo.template.cs](ICSharpCode.Decompiler/Properties/DecompilerVersionInfo.template.cs)
- [ICSharpCode.Decompiler/SingleFileBundle.cs](ICSharpCode.Decompiler/SingleFileBundle.cs)
- [ICSharpCode.Decompiler/Util/CollectionExtensions.cs](ICSharpCode.Decompiler/Util/CollectionExtensions.cs)
- [ICSharpCode.Decompiler/Util/EmptyList.cs](ICSharpCode.Decompiler/Util/EmptyList.cs)
- [ICSharpCode.Decompiler/Util/KeyComparer.cs](ICSharpCode.Decompiler/Util/KeyComparer.cs)
- [ICSharpCode.Decompiler/Util/LongSet.cs](ICSharpCode.Decompiler/Util/LongSet.cs)
- [ICSharpCode.Decompiler/Util/MultiDictionary.cs](ICSharpCode.Decompiler/Util/MultiDictionary.cs)
- [ICSharpCode.Decompiler/Util/UnionFind.cs](ICSharpCode.Decompiler/Util/UnionFind.cs)
- [ICSharpCode.ILSpyX/AssemblyListSnapshot.cs](ICSharpCode.ILSpyX/AssemblyListSnapshot.cs)
- [ICSharpCode.ILSpyX/FileLoaders/FileLoaderRegistry.cs](ICSharpCode.ILSpyX/FileLoaders/FileLoaderRegistry.cs)
- [ICSharpCode.ILSpyX/FileLoaders/PEFileLoader.cs](ICSharpCode.ILSpyX/FileLoaders/PEFileLoader.cs)
- [ICSharpCode.ILSpyX/LoadedAssembly.cs](ICSharpCode.ILSpyX/LoadedAssembly.cs)
- [ICSharpCode.ILSpyX/LoadedPackage.cs](ICSharpCode.ILSpyX/LoadedPackage.cs)
- [ILSpy.Tests/LoadedPackageBundleTests.cs](ILSpy.Tests/LoadedPackageBundleTests.cs)
- [ILSpy/Properties/AssemblyInfo.cs](ILSpy/Properties/AssemblyInfo.cs)
- [ILSpy/TreeNodes/PackageFolderTreeNode.cs](ILSpy/TreeNodes/PackageFolderTreeNode.cs)

</details>



## Purpose and Scope

This document provides a high-level overview of how ILSpy loads, resolves, and analyzes .NET assemblies and other module formats. The assembly handling subsystem bridges file system I/O, package decompression (such as ZIP archives and single-file bundles), and metadata parsing, establishing the foundation for type system construction and decompilation.

For detailed technical explanations, refer to the child pages:
- [Assembly Resolution](#5.1)
- [Metadata and Type System](#5.2)

Sources: [ICSharpCode.ILSpyX/LoadedAssembly.cs:40-57](), [ICSharpCode.Decompiler/Metadata/MetadataFile.cs:35-50]()

## Architecture Overview

The assembly handling architecture manages files from initial discovery through stream extraction, PE header reading, and resolution via `UniversalAssemblyResolver` and `DotNetCorePathFinder`.

```mermaid
graph TD
    subgraph "Assembly Handling Architecture"
        LoadedAssembly["LoadedAssembly"]
        LoadedPackage["LoadedPackage"]
        AssemblyList["AssemblyList"]
        UniversalResolver["UniversalAssemblyResolver"]
        PEFile["PEFile"]
        MetadataFile["MetadataFile"]
    end
    
    subgraph "External and Storage Sources"
        FileSystem["File System"]
        NuGetPackages["NuGet Packages & Runtime Packs"]
        Bundles["Single-File Bundles / Zip / WebCIL"]
    end
    
    subgraph "Consumers"
        TreeView["Assembly Tree View"]
        Decompiler["Decompilation Engine"]
    end
    
    TreeView --> AssemblyList
    AssemblyList --> LoadedAssembly
    LoadedAssembly --> LoadedPackage
    LoadedAssembly --> UniversalResolver
    LoadedAssembly --> MetadataFile
    MetadataFile --> PEFile
    
    Bundles --> LoadedPackage
    FileSystem --> LoadedAssembly
    UniversalResolver --> NuGetPackages
    UniversalResolver --> FileSystem
    
    LoadedAssembly --> Decompiler
```

Sources: [ICSharpCode.ILSpyX/LoadedAssembly.cs:40-125](), [ICSharpCode.ILSpyX/LoadedPackage.cs:37-60](), [ICSharpCode.Decompiler/Metadata/PEFile.cs:34-52]()

## Core Components

### LoadedAssembly and AssemblyList
`LoadedAssembly` is the primary UI-facing unit representing a file or stream loaded into ILSpy [ICSharpCode.ILSpyX/LoadedAssembly.cs:41-54](). Despite its name, it can manage standalone .NET modules, single-file bundles, NuGet packages, or standalone portable PDBs [ICSharpCode.ILSpyX/LoadedAssembly.cs:41-54](). `AssemblyList` maintains collections of these items. Loading operates lazily using `Task<LoadResult>` to maintain UI responsiveness [ICSharpCode.ILSpyX/LoadedAssembly.cs:64-82]().

Sources: [ICSharpCode.ILSpyX/LoadedAssembly.cs:40-125]()

### UniversalAssemblyResolver and Path Finding
`UniversalAssemblyResolver` handles assembly reference resolution across different target frameworks, including .NET Framework (via GAC) and .NET Core/.NET 5+ (via `DotNetCorePathFinder`) [ICSharpCode.Decompiler/Metadata/UniversalAssemblyResolver.cs:62-155](). It maps assembly names and reference identities to physical files on disk.

For details, see [Assembly Resolution](#5.1).

Sources: [ICSharpCode.Decompiler/Metadata/UniversalAssemblyResolver.cs:62-155](), [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinder.cs:33-80]()

### MetadataFile, PEFile, and LoadedPackage
`MetadataFile` serves as the abstract base for all metadata containers, wrapping `System.Reflection.Metadata.MetadataReader` [ICSharpCode.Decompiler/Metadata/MetadataFile.cs:35-62](). `PEFile` specializes in reading Portable Executable files using `PEReader` [ICSharpCode.Decompiler/Metadata/PEFile.cs:34-52](). Additionally, `LoadedPackage` parses archives and .NET single-file bundles [ICSharpCode.ILSpyX/LoadedPackage.cs:37-60](), utilizing `SingleFileBundle` to read manifests [ICSharpCode.Decompiler/SingleFileBundle.cs:18-95]().

For details, see [Assembly Resolution](#5.1) and [Metadata and Type System](#5.2).

Sources: [ICSharpCode.Decompiler/Metadata/PEFile.cs:34-52](), [ICSharpCode.Decompiler/Metadata/MetadataFile.cs:35-62](), [ICSharpCode.ILSpyX/LoadedPackage.cs:37-60](), [ICSharpCode.Decompiler/SingleFileBundle.cs:18-95]()

## Assembly Resolution Process

The resolution pipeline resolves references by detecting the target framework, searching runtime packs, consulting NuGet fallback paths, checking the GAC for legacy binaries, and scanning local directories.

### Resolution Logic Mapping

```mermaid
graph LR
    subgraph "Code Entity Space"
        UAR["UniversalAssemblyResolver.Resolve()"]
        DCPF["DotNetCorePathFinder.TryResolveDotNetCore()"]
        GAC["UniversalAssemblyResolver.GetAssemblyInGac()"]
        Detect["DotNetCorePathFinderExtensions.DetectTargetFrameworkId()"]
    end

    subgraph "Natural Language Space"
        Step1["1. Detect Target Framework"]
        Step2["2. Search NuGet/Runtime Packs"]
        Step3["3. Search GAC (Legacy)"]
        Step4["4. Search Local Directories"]
    end

    Step1 -.-> Detect
    Step2 -.-> DCPF
    Step3 -.-> GAC
    Step4 -.-> UAR
```

Sources: [ICSharpCode.Decompiler/Metadata/UniversalAssemblyResolver.cs:272-469](), [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinder.cs:145-160]()

## Sub-Pages

- [Assembly Resolution](#5.1) — Detail `UniversalAssemblyResolver` pipeline, `DotNetCorePathFinder`, GAC lookup, assembly references, XML documentation loading, file loaders (PE, WebCIL, bundles, archives) and `FileLoaderRegistry`.
- [Metadata and Type System](#5.2) — Explain the type system layer over `System.Reflection.Metadata`: `DecompilerTypeSystem`, `MetadataModule`, `MetadataTypeDefinition`/`Method`/`Field`, `KnownAttributes`, `AttributeListBuilder`, `IType`/`ITypeDefinition`/`IMember`, type parameters and nullability.

---

# Page: Assembly Resolution

# Assembly Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler.Tests/UniversalAssemblyResolverTests.cs](ICSharpCode.Decompiler.Tests/UniversalAssemblyResolverTests.cs)
- [ICSharpCode.Decompiler.Tests/Util/ResourcesFileTests.cs](ICSharpCode.Decompiler.Tests/Util/ResourcesFileTests.cs)
- [ICSharpCode.Decompiler/CSharp/Transforms/AddXmlDocumentationTransform.cs](ICSharpCode.Decompiler/CSharp/Transforms/AddXmlDocumentationTransform.cs)
- [ICSharpCode.Decompiler/Documentation/XmlDocLoader.cs](ICSharpCode.Decompiler/Documentation/XmlDocLoader.cs)
- [ICSharpCode.Decompiler/Documentation/XmlDocumentationElement.cs](ICSharpCode.Decompiler/Documentation/XmlDocumentationElement.cs)
- [ICSharpCode.Decompiler/Metadata/AssemblyReferences.cs](ICSharpCode.Decompiler/Metadata/AssemblyReferences.cs)
- [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinder.cs](ICSharpCode.Decompiler/Metadata/DotNetCorePathFinder.cs)
- [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinderExtensions.cs](ICSharpCode.Decompiler/Metadata/DotNetCorePathFinderExtensions.cs)
- [ICSharpCode.Decompiler/Metadata/ExportedTypeMetadata.cs](ICSharpCode.Decompiler/Metadata/ExportedTypeMetadata.cs)
- [ICSharpCode.Decompiler/Metadata/TypeReferenceMetadata.cs](ICSharpCode.Decompiler/Metadata/TypeReferenceMetadata.cs)
- [ICSharpCode.Decompiler/Metadata/UniversalAssemblyResolver.cs](ICSharpCode.Decompiler/Metadata/UniversalAssemblyResolver.cs)
- [ICSharpCode.Decompiler/PackageReadme.md](ICSharpCode.Decompiler/PackageReadme.md)
- [ICSharpCode.Decompiler/Util/ResXResourceWriter.cs](ICSharpCode.Decompiler/Util/ResXResourceWriter.cs)
- [ICSharpCode.Decompiler/Util/ResourcesFile.cs](ICSharpCode.Decompiler/Util/ResourcesFile.cs)
- [ICSharpCode.ILSpyX/Analyzers/Builtin/EventImplementedByAnalyzer.cs](ICSharpCode.ILSpyX/Analyzers/Builtin/EventImplementedByAnalyzer.cs)
- [ICSharpCode.ILSpyX/Analyzers/Builtin/EventOverriddenByAnalyzer.cs](ICSharpCode.ILSpyX/Analyzers/Builtin/EventOverriddenByAnalyzer.cs)
- [ICSharpCode.ILSpyX/Analyzers/Builtin/FieldAccessAnalyzer.cs](ICSharpCode.ILSpyX/Analyzers/Builtin/FieldAccessAnalyzer.cs)
- [ICSharpCode.ILSpyX/Analyzers/Builtin/MemberImplementsInterfaceAnalyzer.cs](ICSharpCode.ILSpyX/Analyzers/Builtin/MemberImplementsInterfaceAnalyzer.cs)
- [ICSharpCode.ILSpyX/Analyzers/Builtin/MethodImplementedByAnalyzer.cs](ICSharpCode.ILSpyX/Analyzers/Builtin/MethodImplementedByAnalyzer.cs)
- [ICSharpCode.ILSpyX/Analyzers/Builtin/MethodOverriddenByAnalyzer.cs](ICSharpCode.ILSpyX/Analyzers/Builtin/MethodOverriddenByAnalyzer.cs)
- [ICSharpCode.ILSpyX/Analyzers/Builtin/MethodUsedByAnalyzer.cs](ICSharpCode.ILSpyX/Analyzers/Builtin/MethodUsedByAnalyzer.cs)
- [ICSharpCode.ILSpyX/Analyzers/Builtin/MethodUsesAnalyzer.cs](ICSharpCode.ILSpyX/Analyzers/Builtin/MethodUsesAnalyzer.cs)
- [ICSharpCode.ILSpyX/Analyzers/Builtin/MethodVirtualUsedByAnalyzer.cs](ICSharpCode.ILSpyX/Analyzers/Builtin/MethodVirtualUsedByAnalyzer.cs)
- [ICSharpCode.ILSpyX/Analyzers/Builtin/PropertyImplementedByAnalyzer.cs](ICSharpCode.ILSpyX/Analyzers/Builtin/PropertyImplementedByAnalyzer.cs)
- [ICSharpCode.ILSpyX/Analyzers/Builtin/PropertyOverriddenByAnalyzer.cs](ICSharpCode.ILSpyX/Analyzers/Builtin/PropertyOverriddenByAnalyzer.cs)
- [ILSpy.Tests/Analyzers/Library/FieldAccessAnalyzerTests.cs](ILSpy.Tests/Analyzers/Library/FieldAccessAnalyzerTests.cs)
- [ILSpy.Tests/Analyzers/Library/TestCases/MainAssembly.cs](ILSpy.Tests/Analyzers/Library/TestCases/MainAssembly.cs)
- [ILSpy.Tests/Bookmarks/BookmarksPaneStructureTests.cs](ILSpy.Tests/Bookmarks/BookmarksPaneStructureTests.cs)
- [ILSpy.Tests/Editor/XmlDocumentationTests.cs](ILSpy.Tests/Editor/XmlDocumentationTests.cs)
- [ILSpy.Tests/MainWindow/MainMenuIconTests.cs](ILSpy.Tests/MainWindow/MainMenuIconTests.cs)
- [decompiler-nuget-demos.verso](decompiler-nuget-demos.verso)

</details>



Assembly resolution in ILSpy is the process of locating the physical files (PE files) corresponding to assembly references found in metadata. This process is primarily managed by the `UniversalAssemblyResolver`, which implements a multi-stage pipeline to support various .NET runtimes including .NET Framework, .NET Core/5+, and Windows Metadata.

## The Resolution Pipeline

The `UniversalAssemblyResolver` coordinates several specialized logic paths depending on the target framework of the assembly being decompiled. It maintains a list of search directories and leverages specialized finders like `DotNetCorePathFinder` [ICSharpCode.Decompiler/Metadata/UniversalAssemblyResolver.cs:80-87]().

### Search Precedence and Data Flow

The resolver follows a specific order when attempting to find an assembly:
1.  **Loaded Assemblies**: Checks if the assembly is already loaded in the current context.
2.  **Manual Search Directories**: Checks directories explicitly added via `AddSearchDirectory` [ICSharpCode.Decompiler/Metadata/UniversalAssemblyResolver.cs:124-131]().
3.  **Base Directory**: The directory containing the "main" assembly being decompiled.
4.  **Framework-Specific Logic**:
    *   **Windows Metadata (.winmd)**: Specialized resolution for WinRT components.
    *   **DotNetCorePathFinder**: Handles .NET Core shared runtimes, `.deps.json` lookups, and NuGet package folders [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinder.cs:106-138]().
    *   **GAC Lookup**: For .NET Framework assemblies, it queries the Global Assembly Cache using `GetGacPaths` and `GetAssemblyInGac` [ICSharpCode.Decompiler/Metadata/UniversalAssemblyResolver.cs:88-88](), [ICSharpCode.Decompiler/Metadata/AssemblyReferences.cs:88-91]().

The resolver also supports scoped caching via `BeginSnapshot()`, which caches directory resolutions for the duration of a decompilation or reference closure pass [ICSharpCode.Decompiler/Metadata/UniversalAssemblyResolver.cs:92-96](), [ICSharpCode.Decompiler/Metadata/UniversalAssemblyResolver.cs:112-122]().

### Resolver Implementation Overview

The following diagram illustrates the relationship between the primary classes in the resolution subsystem.

**Assembly Resolution Entity Map**

```mermaid
classDiagram
    class IAssemblyResolver {
        <<interface>>
        +Resolve(IAssemblyReference reference) MetadataFile
        +ResolveModule(MetadataFile mainModule, string moduleName) MetadataFile
        +BeginSnapshot() IDisposable
    }

    class UniversalAssemblyResolver {
        -Lazy~DotNetCorePathFinder~ dotNetCorePathFinder
        -List~string~ directories
        +AddSearchDirectory(string directory)
        +Resolve(IAssemblyReference reference) MetadataFile
    }

    class DotNetCorePathFinder {
        -DotNetCorePackageInfo[] packages
        -string dotnetBasePath
        +TryResolveDotNetCore(IAssemblyReference name) string
        +GetReferenceAssemblyPath(string targetFramework) string
    }

    class IAssemblyReference {
        <<interface>>
        +Name string
        +Version Version
        +PublicKeyToken byte[]
    }

    IAssemblyResolver <|.. UniversalAssemblyResolver
    UniversalAssemblyResolver o-- DotNetCorePathFinder
    UniversalAssemblyResolver ..> IAssemblyReference : "resolves"
    DotNetCorePathFinder ..> IAssemblyReference : "searches"
```

Sources: [ICSharpCode.Decompiler/Metadata/UniversalAssemblyResolver.cs:64-96](), [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinder.cs:33-80](), [ICSharpCode.Decompiler/Metadata/AssemblyReferences.cs:60-74](), [ICSharpCode.Decompiler/Metadata/AssemblyReferences.cs:92-102]().

## File Loaders and Formats

ILSpy supports more than just standard PE files. The resolution and loading process interacts with several specialized file formats through the `FileLoaderRegistry` and `MetadataFile` hierarchy:

*   **PEFile**: The standard wrapper for Portable Executable files using `PEReader`.
*   **WebCIL**: Support for .NET WebAssembly (WASM) binary formats.
*   **Bundles and Archives**: ILSpy can resolve references into .NET Core bundles (single-file apps) and NuGet packages (`.nupkg`) via registry loaders and `LoadedAssembly` infrastructure.
*   **MetadataFile**: The base class for all metadata-bearing files, providing common access to `MetadataReader` and caches for type lookups.

Sources: [ICSharpCode.Decompiler/Metadata/UniversalAssemblyResolver.cs:175-178](), [ICSharpCode.Decompiler/PackageReadme.md:12-17]().

## .NET Core and Modern .NET Resolution

For modern .NET applications, resolution is significantly more complex due to shared runtimes and NuGet dependency structures. The `DotNetCorePathFinder` class is responsible for this logic.

### Dependency Analysis (`.deps.json`)
If a `{assemblyName}.deps.json` file exists in the base directory, ILSpy parses it to identify specific package versions and runtime components [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinder.cs:112-118](). It extracts `DotNetCorePackageInfo` objects containing the package name, version, and relative paths to runtime assets [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinder.cs:35-60]().

### NuGet and Shared Runtime Lookup
`DotNetCorePathFinder` looks for assemblies in:
1.  **Environment Variables**: `NUGET_PACKAGES` [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinder.cs:62-63]().
2.  **Default NuGet Cache**: `%USERPROFILE%\.nuget\packages` [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinder.cs:64-65]().
3.  **Shared Frameworks**: The `dotnet/shared` directory, supporting `Microsoft.NETCore.App`, `Microsoft.WindowsDesktop.App`, and `Microsoft.AspNetCore.App` [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinder.cs:67-72]().

**DotNetCorePathFinder Data Flow**

```mermaid
graph TD
    subgraph "Input Reference"
        REF["IAssemblyReference"]
    end

    subgraph "DotNetCorePathFinder Logic"
        DEPS{"Has deps.json?"}
        SEARCH_PATHS["Search Base + Package Paths"]
        SHARED_LOOKUP["TryResolveDotNetCoreShared"]
        REF_PACKS["GetReferenceAssemblyPath"]
    end

    REF --> DEPS
    DEPS -- "Yes" --> SEARCH_PATHS
    DEPS -- "No" --> SHARED_LOOKUP
    SEARCH_PATHS --> SHARED_LOOKUP
    SHARED_LOOKUP --> REF_PACKS
    
    subgraph "Filesystem"
        DOTNET_DIR["dotnet/shared/Microsoft.NETCore.App/..."]
        NUGET_DIR[".nuget/packages/..."]
    end

    SHARED_LOOKUP -.-> DOTNET_DIR
    SEARCH_PATHS -.-> NUGET_DIR
```

Sources: [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinder.cs:35-72](), [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinder.cs:106-138](), [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinder.cs:155-172]().

## XML Documentation Loading

ILSpy integrates XML documentation to provide rich tooltips and descriptions in the decompiled output. This subsystem involves several cooperating classes:

*   **`XmlDocLoader`**: Manages locating and loading XML documentation files corresponding to metadata files [ICSharpCode.Decompiler/Documentation/XmlDocLoader.cs:34-60](). It handles localized XML documentation lookup, legacy .NET Framework locations, and modern .NET reference packs (`packs/Microsoft.NETCore.App.Ref`) where runtime assemblies do not carry `.xml` files beside them [ICSharpCode.Decompiler/Documentation/XmlDocLoader.cs:60-94]().
*   **`XmlDocumentationElement`**: Represents parsed XML documentation nodes, handling `<inheritdoc/>` tags recursively (up to a nesting limit to prevent cycles) and resolving `cref` attributes [ICSharpCode.Decompiler/Documentation/XmlDocumentationElement.cs:33-105](), [ICSharpCode.Decompiler/Documentation/XmlDocumentationElement.cs:167-203]().
*   **`AddXmlDocumentationTransform`**: An AST transform phase that retrieves documentation for each entity declaration from the active `DocumentationProvider` and inserts it as leading documentation comments (`CommentType.Documentation`) onto the syntax tree [ICSharpCode.Decompiler/CSharp/Transforms/AddXmlDocumentationTransform.cs:36-62]().

Sources: [ICSharpCode.Decompiler/Documentation/XmlDocLoader.cs:34-117](), [ICSharpCode.Decompiler/Documentation/XmlDocumentationElement.cs:33-105](), [ICSharpCode.Decompiler/CSharp/Transforms/AddXmlDocumentationTransform.cs:36-70]().

## Target Framework Detection

To choose the correct resolution strategy, the resolver must first identify the target framework of the assembly. `DotNetCorePathFinderExtensions.DetectTargetFrameworkId` performs this by:
1.  Checking for `System.Runtime.Versioning.TargetFrameworkAttribute` in the assembly metadata [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinderExtensions.cs:52-71]().
2.  Inspecting core assembly names like `mscorlib`, `netstandard`, or `System.Private.CoreLib` [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinderExtensions.cs:73-96]().
3.  Analyzing the file path using regular expressions (`PathPattern`) to infer the framework from the directory structure [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinderExtensions.cs:29-41](), [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinderExtensions.cs:148-183]().

Sources: [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinderExtensions.cs:29-183]().

## Reference Interfaces

The system abstracts assembly identities through two main implementations of the `IAssemblyReference` interface:

| Class | Description |
| :--- | :--- |
| `AssemblyNameReference` | A manual implementation created from strings or assembly names, providing parsing and full name formatting [ICSharpCode.Decompiler/Metadata/AssemblyReferences.cs:116-170](). |
| `IAssemblyReference` | The base interface defining `Name`, `Version`, `Culture`, and `PublicKeyToken` [ICSharpCode.Decompiler/Metadata/AssemblyReferences.cs:104-114](). |

Sources: [ICSharpCode.Decompiler/Metadata/AssemblyReferences.cs:104-170]().

---

# Page: Metadata and Type System

# Metadata and Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler.Tests/TestCases/Correctness/Generics.cs](ICSharpCode.Decompiler.Tests/TestCases/Correctness/Generics.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/ExtensionEverything.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/ExtensionEverything.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/NullableRefTypes.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/NullableRefTypes.cs)
- [ICSharpCode.Decompiler.Tests/TypeSystem/TypeSystemLoaderTests.cs](ICSharpCode.Decompiler.Tests/TypeSystem/TypeSystemLoaderTests.cs)
- [ICSharpCode.Decompiler.Tests/TypeSystem/TypeSystemTestCase.cs](ICSharpCode.Decompiler.Tests/TypeSystem/TypeSystemTestCase.cs)
- [ICSharpCode.Decompiler/CSharp/RequiredNamespaceCollector.cs](ICSharpCode.Decompiler/CSharp/RequiredNamespaceCollector.cs)
- [ICSharpCode.Decompiler/CSharp/Resolver/CSharpOperators.cs](ICSharpCode.Decompiler/CSharp/Resolver/CSharpOperators.cs)
- [ICSharpCode.Decompiler/NRExtensions.cs](ICSharpCode.Decompiler/NRExtensions.cs)
- [ICSharpCode.Decompiler/TypeSystem/Accessibility.cs](ICSharpCode.Decompiler/TypeSystem/Accessibility.cs)
- [ICSharpCode.Decompiler/TypeSystem/ApplyAttributeTypeVisitor.cs](ICSharpCode.Decompiler/TypeSystem/ApplyAttributeTypeVisitor.cs)
- [ICSharpCode.Decompiler/TypeSystem/ArrayType.cs](ICSharpCode.Decompiler/TypeSystem/ArrayType.cs)
- [ICSharpCode.Decompiler/TypeSystem/ByReferenceType.cs](ICSharpCode.Decompiler/TypeSystem/ByReferenceType.cs)
- [ICSharpCode.Decompiler/TypeSystem/DecompilerTypeSystem.cs](ICSharpCode.Decompiler/TypeSystem/DecompilerTypeSystem.cs)
- [ICSharpCode.Decompiler/TypeSystem/ExtensionInfo.cs](ICSharpCode.Decompiler/TypeSystem/ExtensionInfo.cs)
- [ICSharpCode.Decompiler/TypeSystem/IAssembly.cs](ICSharpCode.Decompiler/TypeSystem/IAssembly.cs)
- [ICSharpCode.Decompiler/TypeSystem/IEntity.cs](ICSharpCode.Decompiler/TypeSystem/IEntity.cs)
- [ICSharpCode.Decompiler/TypeSystem/IMember.cs](ICSharpCode.Decompiler/TypeSystem/IMember.cs)
- [ICSharpCode.Decompiler/TypeSystem/IMethod.cs](ICSharpCode.Decompiler/TypeSystem/IMethod.cs)
- [ICSharpCode.Decompiler/TypeSystem/IParameter.cs](ICSharpCode.Decompiler/TypeSystem/IParameter.cs)
- [ICSharpCode.Decompiler/TypeSystem/ISymbol.cs](ICSharpCode.Decompiler/TypeSystem/ISymbol.cs)
- [ICSharpCode.Decompiler/TypeSystem/IType.cs](ICSharpCode.Decompiler/TypeSystem/IType.cs)
- [ICSharpCode.Decompiler/TypeSystem/ITypeDefinition.cs](ICSharpCode.Decompiler/TypeSystem/ITypeDefinition.cs)
- [ICSharpCode.Decompiler/TypeSystem/ITypeParameter.cs](ICSharpCode.Decompiler/TypeSystem/ITypeParameter.cs)
- [ICSharpCode.Decompiler/TypeSystem/ITypeResolveContext.cs](ICSharpCode.Decompiler/TypeSystem/ITypeResolveContext.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/AbstractType.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/AbstractType.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/AbstractTypeParameter.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/AbstractTypeParameter.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/AttributeListBuilder.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/AttributeListBuilder.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/DefaultParameter.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/DefaultParameter.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/DefaultTypeParameter.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/DefaultTypeParameter.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/DummyTypeParameter.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/DummyTypeParameter.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/FakeMember.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/FakeMember.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/KnownAttributes.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/KnownAttributes.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/LocalFunctionMethod.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/LocalFunctionMethod.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataEvent.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataEvent.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataField.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataField.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataMethod.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataMethod.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataParameter.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataParameter.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataProperty.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataProperty.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataTypeDefinition.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataTypeDefinition.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataTypeParameter.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataTypeParameter.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/MinimalCorlib.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/MinimalCorlib.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/NullabilityAnnotatedType.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/NullabilityAnnotatedType.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/SpecializedMember.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/SpecializedMember.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/SpecializedMethod.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/SpecializedMethod.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/SpecializedParameter.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/SpecializedParameter.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/UnknownType.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/UnknownType.cs)
- [ICSharpCode.Decompiler/TypeSystem/KnownTypeCode.cs](ICSharpCode.Decompiler/TypeSystem/KnownTypeCode.cs)
- [ICSharpCode.Decompiler/TypeSystem/MetadataModule.cs](ICSharpCode.Decompiler/TypeSystem/MetadataModule.cs)
- [ICSharpCode.Decompiler/TypeSystem/ModifiedType.cs](ICSharpCode.Decompiler/TypeSystem/ModifiedType.cs)
- [ICSharpCode.Decompiler/TypeSystem/ParameterizedType.cs](ICSharpCode.Decompiler/TypeSystem/ParameterizedType.cs)
- [ICSharpCode.Decompiler/TypeSystem/PointerType.cs](ICSharpCode.Decompiler/TypeSystem/PointerType.cs)
- [ICSharpCode.Decompiler/TypeSystem/SpecialType.cs](ICSharpCode.Decompiler/TypeSystem/SpecialType.cs)
- [ICSharpCode.Decompiler/TypeSystem/VarArgInstanceMethod.cs](ICSharpCode.Decompiler/TypeSystem/VarArgInstanceMethod.cs)
- [ILSpy/TreeNodes/ExtensionTreeNode.cs](ILSpy/TreeNodes/ExtensionTreeNode.cs)
- [ILSpy/TreeNodes/IMemberTreeNode.cs](ILSpy/TreeNodes/IMemberTreeNode.cs)

</details>



The ILSpy type system provides a high-level, object-oriented view of .NET metadata. It is built on top of `System.Reflection.Metadata` (SRM) and serves as the semantic foundation for both the decompiler engine and the C# resolver. While SRM provides low-level access to PE tables and heaps, the ILSpy type system abstracts these into interfaces like `IType`, `IMethod`, and `IField`, handling complex tasks such as generic instantiation, attribute decoding, and nullability analysis.

## DecompilerTypeSystem

The `DecompilerTypeSystem` is the primary entry point for creating a type system from a set of assemblies. It manages the `ICompilation`, which represents the universe of types available during decompilation [ICSharpCode.Decompiler/TypeSystem/DecompilerTypeSystem.cs:33-35]().

### TypeSystemOptions
The behavior of the type system is highly configurable via `TypeSystemOptions`. These options determine how metadata-encoded patterns are surfaced to the decompiler [ICSharpCode.Decompiler/TypeSystem/DecompilerTypeSystem.cs:38-161]():

| Option | Description |
| :--- | :--- |
| `Dynamic` | Replaces `object` with `dynamic` when `[DynamicAttribute]` is present [ICSharpCode.Decompiler/TypeSystem/DecompilerTypeSystem.cs:45-50](). |
| `Tuple` | Uses `TupleType` and element names from `[TupleElementNames]` [ICSharpCode.Decompiler/TypeSystem/DecompilerTypeSystem.cs:51-57](). |
| `ExtensionMethods` | Marks methods as `IsExtensionMethod` based on `[ExtensionAttribute]` [ICSharpCode.Decompiler/TypeSystem/DecompilerTypeSystem.cs:58-62](). |
| `NullabilityAnnotations` | Removes `[NullableAttribute]` and applies nullability to reference types [ICSharpCode.Decompiler/TypeSystem/DecompilerTypeSystem.cs:104-108](). |
| `Uncached` | Avoids long-term caching of entities to save memory at the cost of performance [ICSharpCode.Decompiler/TypeSystem/DecompilerTypeSystem.cs:67-76](). |
| `ReadOnlyMethods` | Recognizes `[IsReadOnlyAttribute]` on methods [ICSharpCode.Decompiler/TypeSystem/DecompilerTypeSystem.cs:109-113](). |
| `NativeIntegers` | Replaces `IntPtr` types with the `nint` type using `[NativeIntegerAttribute]` [ICSharpCode.Decompiler/TypeSystem/DecompilerTypeSystem.cs:114-117](). |
| `RefStructs` | Removes `[IsByRefLikeAttribute]` and marks structs as `ref` [ICSharpCode.Decompiler/TypeSystem/DecompilerTypeSystem.cs:94-98](). |

Sources: [ICSharpCode.Decompiler/TypeSystem/DecompilerTypeSystem.cs:38-161]()

## MetadataModule and MetadataFile

A `MetadataModule` represents a single PE file within the type system [ICSharpCode.Decompiler/TypeSystem/MetadataModule.cs:38](). It acts as a bridge between the raw `MetadataFile` (which wraps SRM's `MetadataReader`) and the high-level entity definitions.

### Key Responsibilities
*   **Entity Resolution**: Resolves metadata tokens (handles) into `ITypeDefinition`, `IMethod`, etc. via `GetDefinition()` [ICSharpCode.Decompiler/TypeSystem/MetadataModule.cs:168-181]().
*   **Namespace Management**: Builds a hierarchy of `INamespace` objects starting from the `rootNamespace` [ICSharpCode.Decompiler/TypeSystem/MetadataModule.cs:95]().
*   **Type Provider**: Implements a `TypeProvider` used by SRM to decode signatures into `IType` instances [ICSharpCode.Decompiler/TypeSystem/MetadataModule.cs:60]().

### Entity Caching
Unless `TypeSystemOptions.Uncached` is set, the module maintains arrays of resolved entities indexed by their metadata row index (e.g., `typeDefs`, `methodDefs`, `fieldDefs`) to ensure reference equality for the same metadata token [ICSharpCode.Decompiler/TypeSystem/MetadataModule.cs:97-106]().

Sources: [ICSharpCode.Decompiler/TypeSystem/MetadataModule.cs:38-106](), [ICSharpCode.Decompiler/TypeSystem/MetadataModule.cs:168-181]()

## Metadata Entity Implementation

The `ICSharpCode.Decompiler.TypeSystem.Implementation` namespace contains classes that implement type system interfaces by reading directly from SRM.

### MetadataTypeDefinition
Represents a type definition backed by `System.Reflection.Metadata` [ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataTypeDefinition.cs:36](). It eagerly loads the `FullTypeName` and `TypeAttributes` but lazily initializes members like `Fields`, `Methods`, and `NestedTypes` [ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataTypeDefinition.cs:55-63]().
*   **Base Types**: Resolves `DirectBaseTypes` by decoding the base type and interface implementation tables [ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataTypeDefinition.cs:186-200]().
*   **Kind Detection**: Determines if a type is a `Struct`, `Interface`, `Enum`, or `Delegate` based on its hierarchy and attributes [ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataTypeDefinition.cs:104-140]().

### MetadataMethod
Represents a method definition (`MetadataMethod`). It handles the complexity of identifying special methods like constructors, destructors, and operators [ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataMethod.cs:33-119]().
*   **Signature Decoding**: Uses `DecodeSignature()` to transform the method signature blob into `IParameter` lists and a `ReturnType` [ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataMethod.cs:164-182]().
*   **Accessor Logic**: Associates accessors with their owner properties or events using `MethodSemanticsLookup` [ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataMethod.cs:67-76]().

Sources: [ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataTypeDefinition.cs:36-200](), [ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataMethod.cs:33-182]()

## Attribute Handling

Attributes in ILSpy are handled through a combination of `KnownAttributes` and `AttributeListBuilder`.

### KnownAttributes
ILSpy maintains an internal mapping of `KnownAttribute` enum values to their fully qualified names (e.g., `System.Runtime.CompilerServices.ExtensionAttribute`) via the `KnownAttributes` class [ICSharpCode.Decompiler/TypeSystem/Implementation/KnownAttributes.cs:28-181](). This allows for efficient attribute checking without performing full string comparisons or type resolution.

### AttributeListBuilder
This utility struct (`AttributeListBuilder`) is used during entity construction to collect attributes from metadata and synthesize attributes that are implied by metadata flags but required by the C# language (e.g., `Optional`, `DefaultParameterValue`) [ICSharpCode.Decompiler/TypeSystem/Implementation/AttributeListBuilder.cs:36-86]().

### Attribute Data Flow
Title: "Metadata Attribute Resolution Flow"
```mermaid
graph TD
    CA["CustomAttributeTable"] -->|Read Handle| ALB["AttributeListBuilder"]
    BLOB["BlobReader"] -->|DecodeValue| DA["CustomAttributeValue"]
    ALB -->|Lookup| KA["KnownAttributes"]
    ALB -->|Resolve Ctor| MDM["MetadataModule"]
    DA -->|Surfaced in| IEntity["IEntity.GetAttributes()"]
```
Sources: [ICSharpCode.Decompiler/TypeSystem/Implementation/KnownAttributes.cs:28-181](), [ICSharpCode.Decompiler/TypeSystem/Implementation/AttributeListBuilder.cs:36-102](), [ICSharpCode.Decompiler/TypeSystem/MetadataModule.cs:38-60]()

## Type System Interfaces

The type system is defined by a set of core interfaces:
*   **`IType`**: The base for all types (definitions, arrays, pointers, generic instantiations).
*   **`ITypeDefinition`**: A type that is explicitly defined in a module (classes, structs, etc.) [ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataTypeDefinition.cs:36]().
*   **`IMember`**: Base for `IMethod`, `IField`, `IProperty`, and `IEvent`.
*   **`IParameter`**: Represents a method or indexer parameter [ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataMethod.cs:164]().

### Implementation Hierarchy
Title: "Type System Interface Implementation"
```mermaid
classDiagram
    class ISymbol {
        <<interface>>
        +Name
        +SymbolKind
    }
    class IEntity {
        <<interface>>
        +GetAttributes()
        +MetadataToken
    }
    class IType {
        <<interface>>
        +Kind
        +FullName
    }
    class IMember {
        <<interface>>
        +DeclaringType
    }
    
    ISymbol <|-- IEntity
    IEntity <|-- ITypeDefinition
    IEntity <|-- IMember
    IType <|-- ITypeDefinition
    
    IMember <|-- IMethod
    IMember <|-- IField
    
    ITypeDefinition <|.. MetadataTypeDefinition
    IMethod <|.. MetadataMethod
    IField <|.. MetadataField
```
Sources: [ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataTypeDefinition.cs:36](), [ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataMethod.cs:33](), [ICSharpCode.Decompiler/TypeSystem/Implementation/MetadataField.cs:1-31]()

## Type Utilities and Extensions
`TypeSystemExtensions` and `RequiredNamespaceCollector` provide essential helper methods for type analysis:
*   **Namespace Collection**: `RequiredNamespaceCollector` identifies all namespaces that need to be imported via `using` statements for a given set of entities [ICSharpCode.Decompiler/CSharp/RequiredNamespaceCollector.cs:36-71]().
*   **Method Body Analysis**: The collector can traverse a `MethodBodyBlock` to find types used within IL instructions [ICSharpCode.Decompiler/CSharp/RequiredNamespaceCollector.cs:150-163]().
*   **Attribute Collection**: Static methods like `CollectAttributeNamespaces` allow gathering imports specifically for assembly/module level attributes [ICSharpCode.Decompiler/CSharp/RequiredNamespaceCollector.cs:66-71]().

Sources: [ICSharpCode.Decompiler/CSharp/RequiredNamespaceCollector.cs:36-163](), [ICSharpCode.Decompiler/TypeSystem/TypeSystemExtensions.cs:48-55]()

## CecilLoader Compatibility
While ILSpy primarily uses SRM, it maintains logic to handle metadata in a way that remains compatible with older workflows where necessary. The `MetadataModule` and `DecompilerTypeSystem` provide the necessary infrastructure to bridge these worlds by resolving tokens and handles consistently, ensuring that entities like `MethodDefinitionHandle` can be mapped to high-level `IMethod` instances [ICSharpCode.Decompiler/TypeSystem/MetadataModule.cs:130-143]().

Sources: [ICSharpCode.Decompiler/TypeSystem/MetadataModule.cs:130-143]()

---

# Page: Language Support

# Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler/Disassembler/DisassemblerHelpers.cs](ICSharpCode.Decompiler/Disassembler/DisassemblerHelpers.cs)
- [ICSharpCode.Decompiler/Disassembler/ILParser.cs](ICSharpCode.Decompiler/Disassembler/ILParser.cs)
- [ICSharpCode.Decompiler/Disassembler/ILStructure.cs](ICSharpCode.Decompiler/Disassembler/ILStructure.cs)
- [ICSharpCode.Decompiler/Disassembler/MethodBodyDisassembler.cs](ICSharpCode.Decompiler/Disassembler/MethodBodyDisassembler.cs)
- [ICSharpCode.Decompiler/Disassembler/OpCodeInfo.cs](ICSharpCode.Decompiler/Disassembler/OpCodeInfo.cs)
- [ICSharpCode.Decompiler/Disassembler/ReflectionDisassembler.cs](ICSharpCode.Decompiler/Disassembler/ReflectionDisassembler.cs)
- [ICSharpCode.Decompiler/Metadata/MetadataExtensions.cs](ICSharpCode.Decompiler/Metadata/MetadataExtensions.cs)
- [ICSharpCode.Decompiler/SRMExtensions.cs](ICSharpCode.Decompiler/SRMExtensions.cs)
- [ICSharpCode.Decompiler/TypeSystem/TypeProvider.cs](ICSharpCode.Decompiler/TypeSystem/TypeProvider.cs)
- [ILSpy/DecompilationOptions.cs](ILSpy/DecompilationOptions.cs)
- [ILSpy/ILSpy.csproj](ILSpy/ILSpy.csproj)
- [ILSpy/Languages/CSharpLanguage.cs](ILSpy/Languages/CSharpLanguage.cs)
- [ILSpy/Languages/ILLanguage.cs](ILSpy/Languages/ILLanguage.cs)
- [ILSpy/Languages/Language.cs](ILSpy/Languages/Language.cs)

</details>



This page provides an overview of the language plugin system and available language implementations in ILSpy, linking to child pages for detailed technical deep-dives into C#, IL disassembly, ReadyToRun, and BAML support.

## Overview of Language Support

ILSpy supports decompiling .NET assemblies into different programming languages and text representations, with C# acting as the primary high-level target. Each language implementation translates IL code, metadata, and type system entities into source code or disassembly in the target language. The architecture is built around an extensible language plugin system that allows new languages to be registered at runtime.

The subsystem bridges the "Natural Language Space" (such as C# source code, IL text, or native disassemblies) to the "Code Entity Space" via the `Language` abstract base class [ILSpy/Languages/Language.cs:43-44]() and its concrete implementations like `CSharpLanguage` [ILSpy/Languages/CSharpLanguage.cs:55-56]() and `ILLanguage` [ILSpy/Languages/ILLanguage.cs:43-44]().

**Language Mapping Overview**
| Language | Implementation Class | Primary Responsibility |
| :--- | :--- | :--- |
| **C#** | `CSharpLanguage` [ILSpy/Languages/CSharpLanguage.cs:55-56]() | High-level decompilation into C# syntax trees and project generation. |
| **IL** | `ILLanguage` [ILSpy/Languages/ILLanguage.cs:43-44]() | Low-level Common Intermediate Language disassembly. |
| **R2R** | `ReadyToRunLanguage` [ILSpy.ReadyToRun/ReadyToRunLanguage.cs]() | Disassembly of ahead-of-time compiled native code. |

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        CS_Text["C# Source Code"]
        IL_Text["IL Disassembly"]
        R2R_Text["Native/R2R Disassembly"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        Base["Language (Abstract Base)"]
        CS_Impl["CSharpLanguage"]
        IL_Impl["ILLanguage"]
        R2R_Impl["ReadyToRunLanguage"]
        
        Base -- "Inherits" --> CS_Impl
        Base -- "Inherits" --> IL_Impl
        Base -- "Inherits" --> R2R_Impl
    end

    CS_Impl -- "Produces" --> CS_Text
    IL_Impl -- "Produces" --> IL_Text
    R2R_Impl -- "Produces" --> R2R_Text

    subgraph "CoreServices" ["Core Services"]
        TS["DecompilerTypeSystem"]
        MF["MetadataFile"]
        PE["PEFile"]
    end

    CS_Impl -- "Uses" --> TS
    IL_Impl -- "Uses" --> MF
    R2R_Impl -- "Uses" --> PE
```
Sources: [ILSpy/Languages/Language.cs:43-44](), [ILSpy/Languages/CSharpLanguage.cs:55-56](), [ILSpy/Languages/ILLanguage.cs:43-44]()

## Language Base Class

The `Language` abstract class [ILSpy/Languages/Language.cs:43-44]() defines the core contract for all output languages in ILSpy. It extends the cross-platform `ILanguage` interface from `ICSharpCode.ILSpyX` [ILSpy/Languages/Language.cs:43-43]().

Key members exposed by `Language`:
- `Name`: Gets the display name of the language (e.g., `"C#"`, `"IL"`) [ILSpy/Languages/Language.cs:45-45]().
- `FileExtension`: Supplies the file extension used when saving single files (e.g., `".cs"`, `".il"`) [ILSpy/Languages/Language.cs:47-47]().
- `ProjectFileExtension`: Defines the project file extension (e.g., `".csproj"`) for multi-file project export [ILSpy/Languages/Language.cs:56-56]().
- `GetEntityName`: Provides metadata-only name resolution used as a pre-filter by search strategies [ILSpy/Languages/Language.cs:101-101]().
- `DecompileMethod`: Serves as the entry point for method-level decompilation [ILSpy/Languages/Language.cs:135-135]().

Sources: [ILSpy/Languages/Language.cs:43-135]()

## Built-In Language Implementations

### C# Language Support
The `CSharpLanguage` class [ILSpy/Languages/CSharpLanguage.cs:55-56]() drives the C# decompilation pipeline. It leverages `CSharpDecompiler` to transform IL instructions into a C# syntax tree, supporting syntax specifications ranging from C# 1.0 to C# 15.0 [ILSpy/Languages/CSharpLanguage.cs:67-86](). It also supports whole-project exports using `WholeProjectDecompiler` [ILSpy/Languages/CSharpLanguage.cs:61-61]().

For details, see [C# Language Support](#6.1).

### IL Disassembly and BAML Support
The `ILLanguage` class [ILSpy/Languages/ILLanguage.cs:43-44]() implements IL disassembly using `ReflectionDisassembler` [ICSharpCode.Decompiler/Disassembler/ReflectionDisassembler.cs:39-40]() and `MethodBodyDisassembler` [ICSharpCode.Decompiler/Disassembler/MethodBodyDisassembler.cs:36-37](). It reconstructs control structures such as exception handlers and loops via `ILStructure` [ICSharpCode.Decompiler/Disassembler/ILStructure.cs:59-60](). WPF BAML resources are handled via dedicated XAML decompiler components.

For details, see [IL Disassembly and BAML Support](#6.3).

### ReadyToRun Support
The `ReadyToRunLanguage` plugin exposes ahead-of-time compiled native functions inside ReadyToRun assemblies by integrating with `ILCompiler.Reflection.ReadyToRun` structures and disassembling native payloads.

For details, see [ReadyToRun Support](#6.2).

## Decompilation Pipeline Integration

When a user selects an assembly node in the UI, the application invokes the active `Language` implementation to stream output into an `ITextOutput` buffer rendered by `DecompilerTextView`.

```mermaid
sequenceDiagram
    participant UI as AssemblyTreeNode
    participant TV as DecompilerTextView
    participant Lang as CSharpLanguage
    participant Engine as CSharpDecompiler
    participant Out as AvaloniaEditTextOutput

    UI->>TV: Select Member Entity
    TV->>Lang: DecompileMethod(method, Out, options)
    Lang->>Engine: Run Decompiler Pipeline
    Engine->>Out: Write C# AST Tokens
    Out-->>TV: Render Highlighted Source Text
```
Sources: [ILSpy/Languages/CSharpLanguage.cs:55-57](), [ILSpy/Languages/Language.cs:135-137](), [ILSpy/Languages/ILLanguage.cs:135-140]()

## Language Extensibility

ILSpy discovers available language plugins via Managed Extensibility Framework (MEF) parts marked with the `[Export(typeof(Language))]` attribute [ILSpy/Languages/Language.cs:43-44](), [ILSpy/Languages/CSharpLanguage.cs:53-53]().

```mermaid
graph TD
    subgraph "MEFContainer" ["MEF Composition Container"]
        Catalog["AssemblyCatalog"]
        Host["CompositionHost"]
        Catalog -- "Discovers" --> Host
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        CS_Exp["CSharpLanguage"]
        IL_Exp["ILLanguage"]
        R2R_Exp["ReadyToRunLanguage"]
        
        CS_Exp -- "Export" --> Host
        IL_Exp -- "Export" --> Host
        R2R_Exp -- "Export" --> Host
    end

    Host -- "Imports" --> UI["ILSpy MainWindow / Workspace"]
```
Sources: [ILSpy/Languages/CSharpLanguage.cs:53-56](), [ILSpy/Languages/ILLanguage.cs:41-44]()

---

# Page: C# Language Support

# C# Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler.PowerShell/NullAttributes.cs](ICSharpCode.Decompiler.PowerShell/NullAttributes.cs)
- [ICSharpCode.Decompiler.Tests/Documentation/IdStringProviderTests.cs](ICSharpCode.Decompiler.Tests/Documentation/IdStringProviderTests.cs)
- [ICSharpCode.Decompiler.Tests/Output/LocationsInAstSamples.cs](ICSharpCode.Decompiler.Tests/Output/LocationsInAstSamples.cs)
- [ICSharpCode.Decompiler.Tests/Output/LocationsInAstTests.cs](ICSharpCode.Decompiler.Tests/Output/LocationsInAstTests.cs)
- [ICSharpCode.Decompiler.Tests/PdbGenerationTestRunner.cs](ICSharpCode.Decompiler.Tests/PdbGenerationTestRunner.cs)
- [ICSharpCode.Decompiler.Tests/ProjectDecompiler/ProjectFileWriterDefaultTests.cs](ICSharpCode.Decompiler.Tests/ProjectDecompiler/ProjectFileWriterDefaultTests.cs)
- [ICSharpCode.Decompiler.Tests/ProjectDecompiler/TargetFrameworkTests.cs](ICSharpCode.Decompiler.Tests/ProjectDecompiler/TargetFrameworkTests.cs)
- [ICSharpCode.Decompiler.Tests/ProjectDecompiler/WholeProjectDecompilerTests.cs](ICSharpCode.Decompiler.Tests/ProjectDecompiler/WholeProjectDecompilerTests.cs)
- [ICSharpCode.Decompiler.Tests/ProjectDecompiler/WpfProjectExportTests.cs](ICSharpCode.Decompiler.Tests/ProjectDecompiler/WpfProjectExportTests.cs)
- [ICSharpCode.Decompiler.Tests/ResolutionSnapshotTests.cs](ICSharpCode.Decompiler.Tests/ResolutionSnapshotTests.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/WeirdEnums.cs](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/WeirdEnums.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/WeirdEnums.il](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/WeirdEnums.il)
- [ICSharpCode.Decompiler.Tests/TestCases/PdbGen/.gitignore](ICSharpCode.Decompiler.Tests/TestCases/PdbGen/.gitignore)
- [ICSharpCode.Decompiler.Tests/TestCases/PdbGen/AsyncSteppingCatchHandler.cs](ICSharpCode.Decompiler.Tests/TestCases/PdbGen/AsyncSteppingCatchHandler.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/PdbGen/AsyncSteppingEntryPoint.cs](ICSharpCode.Decompiler.Tests/TestCases/PdbGen/AsyncSteppingEntryPoint.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/PdbGen/PinnedLocalSlot.il](ICSharpCode.Decompiler.Tests/TestCases/PdbGen/PinnedLocalSlot.il)
- [ICSharpCode.Decompiler.Tests/TypeSystem/DuplicateAssemblyReferenceTests.cs](ICSharpCode.Decompiler.Tests/TypeSystem/DuplicateAssemblyReferenceTests.cs)
- [ICSharpCode.Decompiler.Tests/TypeSystem/TypeForwarderResolutionTests.cs](ICSharpCode.Decompiler.Tests/TypeSystem/TypeForwarderResolutionTests.cs)
- [ICSharpCode.Decompiler.Tests/Util/FileUtilityTests.cs](ICSharpCode.Decompiler.Tests/Util/FileUtilityTests.cs)
- [ICSharpCode.Decompiler/CSharp/Annotations.cs](ICSharpCode.Decompiler/CSharp/Annotations.cs)
- [ICSharpCode.Decompiler/CSharp/ProjectDecompiler/IProjectFileWriter.cs](ICSharpCode.Decompiler/CSharp/ProjectDecompiler/IProjectFileWriter.cs)
- [ICSharpCode.Decompiler/CSharp/ProjectDecompiler/IProjectInfoProvider.cs](ICSharpCode.Decompiler/CSharp/ProjectDecompiler/IProjectInfoProvider.cs)
- [ICSharpCode.Decompiler/CSharp/ProjectDecompiler/ProjectFileWriterDefault.cs](ICSharpCode.Decompiler/CSharp/ProjectDecompiler/ProjectFileWriterDefault.cs)
- [ICSharpCode.Decompiler/CSharp/ProjectDecompiler/ProjectFileWriterSdkStyle.cs](ICSharpCode.Decompiler/CSharp/ProjectDecompiler/ProjectFileWriterSdkStyle.cs)
- [ICSharpCode.Decompiler/CSharp/ProjectDecompiler/TargetFramework.cs](ICSharpCode.Decompiler/CSharp/ProjectDecompiler/TargetFramework.cs)
- [ICSharpCode.Decompiler/CSharp/ProjectDecompiler/TargetServices.cs](ICSharpCode.Decompiler/CSharp/ProjectDecompiler/TargetServices.cs)
- [ICSharpCode.Decompiler/CSharp/ProjectDecompiler/WholeProjectDecompiler.cs](ICSharpCode.Decompiler/CSharp/ProjectDecompiler/WholeProjectDecompiler.cs)
- [ICSharpCode.Decompiler/CSharp/SequencePointBuilder.cs](ICSharpCode.Decompiler/CSharp/SequencePointBuilder.cs)
- [ICSharpCode.Decompiler/CSharp/Transforms/NormalizeBlockStatements.cs](ICSharpCode.Decompiler/CSharp/Transforms/NormalizeBlockStatements.cs)
- [ICSharpCode.Decompiler/DebugInfo/AsyncDebugInfo.cs](ICSharpCode.Decompiler/DebugInfo/AsyncDebugInfo.cs)
- [ICSharpCode.Decompiler/DebugInfo/DebugInfoGenerator.cs](ICSharpCode.Decompiler/DebugInfo/DebugInfoGenerator.cs)
- [ICSharpCode.Decompiler/DebugInfo/IDebugInfoProvider.cs](ICSharpCode.Decompiler/DebugInfo/IDebugInfoProvider.cs)
- [ICSharpCode.Decompiler/DebugInfo/PortablePdbWriter.cs](ICSharpCode.Decompiler/DebugInfo/PortablePdbWriter.cs)
- [ICSharpCode.Decompiler/DebugInfo/SequencePoint.cs](ICSharpCode.Decompiler/DebugInfo/SequencePoint.cs)
- [ICSharpCode.Decompiler/DecompileRun.cs](ICSharpCode.Decompiler/DecompileRun.cs)
- [ICSharpCode.Decompiler/Documentation/IdStringProvider.cs](ICSharpCode.Decompiler/Documentation/IdStringProvider.cs)
- [ICSharpCode.Decompiler/Documentation/XmlDocumentationProvider.cs](ICSharpCode.Decompiler/Documentation/XmlDocumentationProvider.cs)
- [ICSharpCode.Decompiler/Metadata/ReferenceLoadInfo.cs](ICSharpCode.Decompiler/Metadata/ReferenceLoadInfo.cs)
- [ICSharpCode.Decompiler/Util/BusyManager.cs](ICSharpCode.Decompiler/Util/BusyManager.cs)
- [ICSharpCode.Decompiler/Util/CSharpPrimitiveCast.cs](ICSharpCode.Decompiler/Util/CSharpPrimitiveCast.cs)
- [ICSharpCode.Decompiler/Util/CacheManager.cs](ICSharpCode.Decompiler/Util/CacheManager.cs)
- [ICSharpCode.Decompiler/Util/CallbackOnDispose.cs](ICSharpCode.Decompiler/Util/CallbackOnDispose.cs)
- [ICSharpCode.Decompiler/Util/FileUtility.cs](ICSharpCode.Decompiler/Util/FileUtility.cs)
- [ICSharpCode.ILSpyX/LoadedAssemblyExtensions.cs](ICSharpCode.ILSpyX/LoadedAssemblyExtensions.cs)
- [ICSharpCode.ILSpyX/PdbProvider/DebugInfoUtils.cs](ICSharpCode.ILSpyX/PdbProvider/DebugInfoUtils.cs)
- [ICSharpCode.ILSpyX/PdbProvider/MonoCecilDebugInfoProvider.cs](ICSharpCode.ILSpyX/PdbProvider/MonoCecilDebugInfoProvider.cs)
- [ICSharpCode.ILSpyX/PdbProvider/PortableDebugInfoProvider.cs](ICSharpCode.ILSpyX/PdbProvider/PortableDebugInfoProvider.cs)
- [ILSpy.BamlDecompiler.Tests/MissingReferencesTests.cs](ILSpy.BamlDecompiler.Tests/MissingReferencesTests.cs)
- [ILSpy/Commands/DecompileAllCommand.cs](ILSpy/Commands/DecompileAllCommand.cs)
- [ILSpy/Commands/FileCommands.cs](ILSpy/Commands/FileCommands.cs)
- [ILSpy/Commands/GeneratePdbContextMenuEntry.cs](ILSpy/Commands/GeneratePdbContextMenuEntry.cs)
- [ILSpy/Commands/SaveCodeContextMenuEntry.cs](ILSpy/Commands/SaveCodeContextMenuEntry.cs)
- [ILSpy/Commands/SelectPdbContextMenuEntry.cs](ILSpy/Commands/SelectPdbContextMenuEntry.cs)
- [ILSpy/SolutionWriter.cs](ILSpy/SolutionWriter.cs)

</details>



This page documents the C# language implementation for decompilation in ILSpy. It details how the C# decompiler integrates with the ILSpy framework, project export mechanics, and the generation of debug information (PDBs).

## Overview

The C# language support in ILSpy provides the ability to decompile .NET assemblies back to readable C# source code. It implements the `Language` interface, offering specialized decompilation for all .NET entities (methods, properties, fields, events, types, and assemblies). The implementation leverages the core `ICSharpCode.Decompiler` library to perform IL to C# transformation.

Sources: [ILSpy/Languages/CSharpLanguage.cs:55-57](), [ILSpy/Languages/Language.cs:43-46]()

## Architecture and Key Classes

The C# support is divided between the ILSpy UI integration and the core decompiler logic.

| Class | Responsibility | Source |
| :--- | :--- | :--- |
| `CSharpLanguage` | Main entry point for C# in the ILSpy UI; handles single-item decompilation and UI entity formatting. | [ILSpy/Languages/CSharpLanguage.cs:55-57]() |
| `WholeProjectDecompiler` | Orchestrates the decompilation of an entire assembly into a Visual Studio project (`.csproj`). | [ICSharpCode.Decompiler/CSharp/ProjectDecompiler/WholeProjectDecompiler.cs:51-52]() |
| `ProjectFileWriterSdkStyle` | Generates modern SDK-style project files for `.csproj` export. | [ICSharpCode.Decompiler/CSharp/ProjectDecompiler/ProjectFileWriterSdkStyle.cs:34-36]() |
| `CSharpHighlightingTokenWriter` | Bridges the `TokenWriter` to AvalonEdit's syntax highlighting by mapping roles to `HighlightingColor`. | [ILSpy/Languages/CSharpHighlightingTokenWriter.cs:36-37]() |
| `SequencePointBuilder` | A `DepthFirstAstVisitor` that maps C# AST nodes back to IL offsets for debugging. | [ICSharpCode.Decompiler/CSharp/SequencePointBuilder.cs:63-64]() |
| `PortablePdbWriter` | Serializes debug data into the Portable PDB format using `System.Reflection.Metadata`. | [ICSharpCode.Decompiler/DebugInfo/PortablePdbWriter.cs:44-46]() |
| `TargetServices` | Detects platform and framework versions (e.g., .NET Core vs .NET Framework) for project files. | [ICSharpCode.Decompiler/CSharp/ProjectDecompiler/TargetServices.cs:29-30]() |

### Code Entity Space Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["'Decompile to C#'"]
        N2["'Save as Project'"]
        N3["'Syntax Highlighting'"]
        N4["'Generate PDB'"]
    end

    subgraph "Code Entity Space"
        C1["CSharpLanguage.DecompileMethod()"]
        C2["WholeProjectDecompiler.DecompileProject()"]
        C3["ProjectFileWriterSdkStyle.Write()"]
        C4["CSharpHighlightingTokenWriter.WriteKeyword()"]
        C5["PortablePdbWriter.WritePdb()"]
        C6["SequencePointBuilder.VisitAsSequencePoint()"]
    end

    N1 -.-> C1
    N2 -.-> C2
    C2 --> C3
    N3 -.-> C4
    N4 -.-> C5
    C5 --> C6
```

Sources: [ILSpy/Languages/CSharpLanguage.cs:154-155](), [ICSharpCode.Decompiler/CSharp/ProjectDecompiler/WholeProjectDecompiler.cs:139-140](), [ICSharpCode.Decompiler/DebugInfo/PortablePdbWriter.cs:91-95](), [ILSpy/Languages/CSharpHighlightingTokenWriter.cs:127-128](), [ICSharpCode.Decompiler/CSharp/SequencePointBuilder.cs:99-100]()

---

## Implementation Components

### Language Version Support

`CSharpLanguage` provides a list of supported versions ranging from C# 1.0 to C# 15.0. This list is used by the UI to allow users to target specific language features during decompilation. The version is selected via a `LanguageVersionDto` and mapped to the `LanguageVersion` enum used by the decompiler core.

Sources: [ILSpy/Languages/CSharpLanguage.cs:67-86](), [ILSpy/Languages/CSharpLanguage.cs:48-49]()

### Project Decompilation Logic

When a user selects "Save Code", `WholeProjectDecompiler` is invoked. It handles:
1. **Directory Structure**: Creating folders based on namespaces and handling platform-specific file name constraints [ICSharpCode.Decompiler/CSharp/ProjectDecompiler/WholeProjectDecompiler.cs:102-108]().
2. **Resource Extraction**: Writing `.resx` or embedded files via resource serialization passes.
3. **Code Generation**: Parallel decompilation of types using `MaxDegreeOfParallelism` [ICSharpCode.Decompiler/CSharp/ProjectDecompiler/WholeProjectDecompiler.cs:116-116]().
4. **Project File**: Writing the `.csproj` using an `IProjectFileWriter` (usually `ProjectFileWriterSdkStyle`) [ICSharpCode.Decompiler/CSharp/ProjectDecompiler/WholeProjectDecompiler.cs:149-155]().

```mermaid
sequenceDiagram
    participant UI as "SaveCodeContextMenuEntry"
    participant WPD as "WholeProjectDecompiler"
    participant PW as "ProjectFileWriterSdkStyle"
    participant CD as "CSharpDecompiler"

    UI->>WPD: "DecompileProject(file, targetDir)"
    WPD->>WPD: "WriteResourceFilesInProject(file)"
    WPD->>CD: "Decompile(type) in Parallel"
    CD-->>WPD: "SyntaxTree"
    WPD->>PW: "Write(projectFileWriter, projectInfo, files, file)"
    PW-->>WPD: ".csproj content"
    WPD->>UI: "ProjectId"
```

Sources: [ICSharpCode.Decompiler/CSharp/ProjectDecompiler/WholeProjectDecompiler.cs:158-173](), [ICSharpCode.Decompiler/CSharp/ProjectDecompiler/WholeProjectDecompiler.cs:126-134](), [ILSpy/Commands/SaveCodeContextMenuEntry.cs:54-75]()

### Syntax Highlighting and Token Writing

To display code in the `DecompilerTextView`, the `CSharpOutputVisitor` uses a `TokenWriter`. For the ILSpy UI, this is wrapped in a `CSharpHighlightingTokenWriter`.

* **`TextTokenWriter`**: Handles the basic text emission and reference marking.
* **`CSharpHighlightingTokenWriter`**: Takes tokens (Keywords, Identifiers, Numbers) and applies AvalonEdit `HighlightingColor` transformations based on roles like `Visibility`, `NamespaceKeywords`, or `ParameterModifiers`.

Sources: [ILSpy/Languages/CSharpHighlightingTokenWriter.cs:36-49](), [ILSpy/Languages/CSharpHighlightingTokenWriter.cs:88-101]()

---

## Debug Information and PDB Generation

ILSpy can generate PDBs for decompiled assemblies via `PortablePdbWriter` and associated UI commands like `GeneratePdbContextMenuEntry`, allowing users to debug decompiled code in external environments like Visual Studio [ILSpy/Commands/GeneratePdbContextMenuEntry.cs:33-61]().

1. **`SequencePointBuilder`**: This visitor traverses the `SyntaxTree` and matches `AstNode` objects to the corresponding IL ranges. It handles special cases like `BlockStatement` braces and `ImplicitReturnAnnotation` [ICSharpCode.Decompiler/CSharp/SequencePointBuilder.cs:114-166]().
2. **`DebugInfoGenerator`**: Collects sequence points, local variable names, and scope information into a structured format [ICSharpCode.Decompiler/DebugInfo/PortablePdbWriter.cs:149-151]().
3. **`PortablePdbWriter`**: Serializes this information into the Portable PDB format using `System.Reflection.Metadata` [ICSharpCode.Decompiler/DebugInfo/PortablePdbWriter.cs:44-46]().

### PDB Generation Flow

```mermaid
graph TD
    subgraph "PDB Generation Pipeline"
        CD["CSharpDecompiler"]
        ST["SyntaxTree"]
        SPB["SequencePointBuilder"]
        DIG["DebugInfoGenerator"]
        PPW["PortablePdbWriter"]
    end

    CD -->|DecompileTypes| ST
    ST -->|AcceptVisitor| SPB
    SPB -->|MappedInstructions| DIG
    DIG -->|MetadataBlobs| PPW
    PPW -->|Output| PDB[".pdb File"]
```

Sources: [ICSharpCode.Decompiler/CSharp/SequencePointBuilder.cs:33-62](), [ICSharpCode.Decompiler/DebugInfo/PortablePdbWriter.cs:91-110](), [ICSharpCode.Decompiler/CSharp/SequencePointBuilder.cs:90-98]()

---

## Specialized Languages

### CSharpILMixedLanguage
This language implementation provides a view where C# code is interleaved with the underlying IL instructions. It is useful for understanding how high-level C# constructs map to low-level IL.
Sources: [ILSpy/Languages/CSharpILMixedLanguage.cs:34-35]()

### ILAstLanguage (Debug Only)
In debug builds, ILSpy provides "Typed IL" and "ILAst" views. These allow developers to inspect intermediate representations at various stages of transformation:
* **`TypedILLanguage`**: Raw IL with type annotations on each instruction.
* **`BlockILLanguage`**: Runs the full C# decompiler's IL transforms and writes the resulting `ILFunction`.

Sources: [ILSpy/Languages/ILAstLanguage.cs:51-52](), [ILSpy/Languages/ILAstLanguage.cs:101-103](), [ILSpy/Languages/ILAstLanguage.cs:127-131]()

---

## Project File Generation

The `TargetServices` class helps determine the correct `TargetFramework` for the generated project file by analyzing the assembly's references and metadata.
Sources: [ICSharpCode.Decompiler/CSharp/ProjectDecompiler/TargetServices.cs:29-30](), [ICSharpCode.Decompiler/CSharp/ProjectDecompiler/TargetFramework.cs:23-24]()

`ProjectFileWriterSdkStyle` is the default provider for modern SDK-style assemblies, generating a minimal `.csproj` that leverages the .NET SDK. It handles property groups for `TargetFramework`, `OutputType`, and `AssemblyName`.
Sources: [ICSharpCode.Decompiler/CSharp/ProjectDecompiler/ProjectFileWriterSdkStyle.cs:34-36](), [ICSharpCode.Decompiler/CSharp/ProjectDecompiler/WholeProjectDecompiler.cs:132-133]()

---

# Page: ReadyToRun Support

# ReadyToRun Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ILSpy.BamlDecompiler.Tests/ILSpy.BamlDecompiler.Tests.csproj](ILSpy.BamlDecompiler.Tests/ILSpy.BamlDecompiler.Tests.csproj)
- [ILSpy.ReadyToRun/ILSpy.ReadyToRun.csproj](ILSpy.ReadyToRun/ILSpy.ReadyToRun.csproj)
- [ILSpy.ReadyToRun/ReadyToRunDisassembler.cs](ILSpy.ReadyToRun/ReadyToRunDisassembler.cs)
- [ILSpy.ReadyToRun/ReadyToRunLanguage.cs](ILSpy.ReadyToRun/ReadyToRunLanguage.cs)
- [ILSpy.ReadyToRun/ReadyToRunOptions.cs](ILSpy.ReadyToRun/ReadyToRunOptions.cs)
- [ILSpy.ReadyToRun/ReadyToRunOptionsView.axaml](ILSpy.ReadyToRun/ReadyToRunOptionsView.axaml)
- [ILSpy.ReadyToRun/ReadyToRunOptionsView.axaml.cs](ILSpy.ReadyToRun/ReadyToRunOptionsView.axaml.cs)
- [ILSpy.Tests/ILSpy.Tests.csproj](ILSpy.Tests/ILSpy.Tests.csproj)
- [NuGet.config](NuGet.config)
- [TestPlugin/TestPlugin.csproj](TestPlugin/TestPlugin.csproj)

</details>



## Introduction

This document describes the ReadyToRun (R2R) support in ILSpy, which enables viewing and analyzing ReadyToRun format assemblies [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:120-152](). ReadyToRun is a form of ahead-of-time (AOT) compilation used by .NET that contains precompiled native code to improve application startup performance. ILSpy's ReadyToRun support allows users to inspect the native code (x86/x64) generated for methods in ReadyToRun sections of .NET assemblies.

Sources: [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:120-152]()

## Architecture Overview

The ReadyToRun support is implemented as a plugin (`ILSpy.ReadyToRun.Plugin.dll`) to the main ILSpy application [ILSpy.ReadyToRun/ILSpy.ReadyToRun.csproj:5](). It integrates with the language system and provides a specialized `Language` implementation for disassembling and displaying ReadyToRun content [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:111-117]().

### ReadyToRun Support Architecture

```mermaid
flowchart TB
    subgraph ILSpyCore ["ICSharpCode.ILSpy Core"]
        Language["Language (ILSpy.Languages.Language)"]
        SettingsService["SettingsService (ILSpy.SettingsService)"]
        IOptionPage["IOptionPage (ILSpyX.Settings.IOptionPage)"]
    end
    
    subgraph ReadyToRunPlugin ["ICSharpCode.ILSpy.ReadyToRun Plugin"]
        ReadyToRunLanguage["ReadyToRunLanguage (ReadyToRunLanguage.cs)"]
        ReadyToRunDisassembler["ReadyToRunDisassembler (ReadyToRunDisassembler.cs)"]
        ReadyToRunOptions["ReadyToRunOptions (ReadyToRunOptions.cs)"]
        ReadyToRunOptionsViewModel["ReadyToRunOptionsViewModel (ReadyToRunOptionsViewModel.cs)"]
        ReadyToRunOptionsView["ReadyToRunOptionsView (ReadyToRunOptionsView.axaml)"]
    end
    
    subgraph ExternalDependencies ["External Dependencies"]
        ILCompilerReflection["ILCompiler.Reflection.ReadyToRun.Experimental"]
        Iced["Iced (Disassembler Library)"]
    end
    
    Language <|-- ReadyToRunLanguage
    ReadyToRunLanguage --> ReadyToRunDisassembler
    ReadyToRunDisassembler --> Iced
    ReadyToRunLanguage --> ILCompilerReflection
    ReadyToRunDisassembler --> ILCompilerReflection
    ReadyToRunOptionsViewModel --> ReadyToRunOptions
    ReadyToRunOptions --> ReadyToRunDisassembler
    ReadyToRunOptionsView --> ReadyToRunOptionsViewModel
    IOptionPage <|-- ReadyToRunOptionsViewModel
    SettingsService --> ReadyToRunLanguage
```

Sources: [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:111-117](), [ILSpy.ReadyToRun/ReadyToRunDisassembler.cs:37-50](), [ILSpy.ReadyToRun/ReadyToRunOptions.cs:27-28](), [ILSpy.ReadyToRun/ILSpy.ReadyToRun.csproj:35-52]()

### Decompilation Flow

The flow begins when a user selects "ReadyToRun" in the ILSpy language dropdown. The `ReadyToRunLanguage` coordinates the extraction of native code via the `ReadyToRunReader`.

```mermaid
flowchart LR
    PEFile["PEFile (ICSharpCode.Decompiler.Metadata.PEFile)"] --> GetReader["ReadyToRunLanguage.GetReader()"]
    GetReader --> R2RReader["ReadyToRunReader (ILCompiler.Reflection.ReadyToRun.ReadyToRunReader)"]
    R2RReader --> MethodMap["methodMap (Dictionary)"]
    MethodMap --> RuntimeFunc["RuntimeFunction (ILCompiler.Reflection.ReadyToRun.RuntimeFunction)"]
    RuntimeFunc --> Disassembler["ReadyToRunDisassembler.Disassemble()"]
    Disassembler --> IcedDecoder["Iced.Intel.Decoder"]
    IcedDecoder --> Formatter["NasmFormatter / GasFormatter"]
    Formatter --> TextOutput["ITextOutput (ICSharpCode.Decompiler.ITextOutput)"]
```

Sources: [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:131-210](), [ILSpy.ReadyToRun/ReadyToRunDisassembler.cs:52-178]()

## Implementation Details

### ReadyToRunLanguage

The `ReadyToRunLanguage` class implements the `Language` base class [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:111-117](). It is exported via MEF using `[Export(typeof(Language))]` and handles the high-level logic for decompiling assemblies and methods into assembly code [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:111-117]().

Key responsibilities:
- **Reader Caching**: Uses a `ConditionalWeakTable<MetadataFile, ReadyToRunReaderCacheEntry>` named `readyToRunReaders` to store `ReadyToRunReader` instances, preventing redundant parsing of the PE file's R2R headers [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:118-118]().
- **Bitness Detection**: Determines if the target is 32-bit (`Machine.I386`) or 64-bit (`Machine.Amd64`) to initialize the disassembler correctly [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:165-174]().
- **Method Mapping**: Groups `ReadyToRunMethod` objects by their metadata handles for fast lookup during `DecompileMethod` calls [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:190-192]().

Sources: [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:111-193]()

### ReadyToRunDisassembler

The `ReadyToRunDisassembler` class performs the low-level translation of binary machine code into human-readable assembly [ILSpy.ReadyToRun/ReadyToRunDisassembler.cs:37-50](). It leverages the **Iced** library for x86/x64 decoding [ILSpy.ReadyToRun/ReadyToRunDisassembler.cs:24-24]().

Key functions:
- **Disassemble**: The entry point that takes a `RuntimeFunction`, decodes its bytes, and applies formatting [ILSpy.ReadyToRun/ReadyToRunDisassembler.cs:52-53]().
- **Decorations**: It annotates the assembly output with:
    - **GC Info**: Safe points and transitions via `DecorateGCInfo` [ILSpy.ReadyToRun/ReadyToRunDisassembler.cs:180-192]().
    - **Debug Info**: Mapping native offsets back to IL offsets (e.g., `IL_0001`, `Prolog`, `Epilog`) [ILSpy.ReadyToRun/ReadyToRunDisassembler.cs:135-152]().
    - **Unwind Info**: Stack frame management details for x64 via `WriteUnwindInfo` [ILSpy.ReadyToRun/ReadyToRunDisassembler.cs:76-80]().
- **Syntax Selection**: Supports both `Intel` (`NasmFormatter`) and `AT&T` (`GasFormatter`) disassembly formats based on `ReadyToRunOptions` [ILSpy.ReadyToRun/ReadyToRunDisassembler.cs:106-116]().

Sources: [ILSpy.ReadyToRun/ReadyToRunDisassembler.cs:52-192]()

### Configuration Options

ReadyToRun-specific settings are stored in `ReadyToRunOptions` and persisted in the ILSpy configuration XML under the namespace `http://www.ilspy.net/ready-to-run` [ILSpy.ReadyToRun/ReadyToRunOptions.cs:27-29]().

| Property | XML Attribute | Default | Description |
| :--- | :--- | :--- | :--- |
| `DisassemblyFormat` | `DisassemblyFormat` | `Intel` | Chooses between Intel or AT&T syntax [ILSpy.ReadyToRun/ReadyToRunOptions.cs:69-70](). |
| `IsShowUnwindInfo` | `IsShowUnwindInfo` | `false` | Displays stack unwind codes [ILSpy.ReadyToRun/ReadyToRunOptions.cs:72-73](). |
| `IsShowDebugInfo` | `IsShowDebugInfo` | `true` | Displays IL offset mappings and variable info [ILSpy.ReadyToRun/ReadyToRunOptions.cs:75-76](). |
| `IsShowGCInfo` | `IsShowGCInfo` | `false` | Displays GC safe points and register transitions [ILSpy.ReadyToRun/ReadyToRunOptions.cs:78-79](). |

Sources: [ILSpy.ReadyToRun/ReadyToRunOptions.cs:27-93]()

## User Interface

The UI for R2R settings is implemented in `ReadyToRunOptionsView.axaml` [ILSpy.ReadyToRun/ReadyToRunOptionsView.axaml.cs:24-25](). It uses the ILSpy `IOptionPage` pattern via `ReadyToRunOptionsViewModel` [ILSpy.ReadyToRun/ReadyToRunOptionsView.axaml:9]().

- **ReadyToRunOptionsView**: An Avalonia `UserControl` containing the checkboxes and combobox for R2R settings [ILSpy.ReadyToRun/ReadyToRunOptionsView.axaml.cs:24-25]().
- **ReadyToRunOptionsViewModel**: Connects the `ReadyToRunOptions` data to the UI, appearing in the ILSpy Options dialog [ILSpy.ReadyToRun/ReadyToRunOptionsView.axaml:9]().

Sources: [ILSpy.ReadyToRun/ReadyToRunOptionsView.axaml.cs:24-33](), [ILSpy.ReadyToRun/ReadyToRunOptions.cs:27-28]()

## Dependencies

The R2R plugin relies on specific NuGet packages to handle the complex AOT format [ILSpy.ReadyToRun/ILSpy.ReadyToRun.csproj:41-52]():

1. **ILCompiler.Reflection.ReadyToRun.Experimental**: The core logic for parsing R2R images [ILSpy.ReadyToRun/ILSpy.ReadyToRun.csproj:45-45]().
2. **Iced**: A high-performance disassembler for x86/x64 [ILSpy.ReadyToRun/ILSpy.ReadyToRun.csproj:44-44]().
3. **System.Reflection.Metadata**: Used for basic PE/Metadata access [ILSpy.ReadyToRun/ILSpy.ReadyToRun.csproj:50-50]().

Sources: [ILSpy.ReadyToRun/ILSpy.ReadyToRun.csproj:41-52](), [NuGet.config:17-19]()

## Limitations

- **Platform Support**: The plugin project defines `RuntimeIdentifiers` for `win-x64`, `win-arm64`, `linux-x64`, and `osx-arm64` [ILSpy.ReadyToRun/ILSpy.ReadyToRun.csproj:11-11]().
- **Architectures**: While the host supports multiple platforms, the disassembly logic in `ReadyToRunLanguage` specifically branches for `Amd64` and `I386` [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:166-174]().

Sources: [ILSpy.ReadyToRun/ILSpy.ReadyToRun.csproj:6-18](), [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:165-174]()

---

# Page: IL Disassembly and BAML Support

# IL Disassembly and BAML Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler/Disassembler/DisassemblerHelpers.cs](ICSharpCode.Decompiler/Disassembler/DisassemblerHelpers.cs)
- [ICSharpCode.Decompiler/Disassembler/DisassemblerSignatureTypeProvider.cs](ICSharpCode.Decompiler/Disassembler/DisassemblerSignatureTypeProvider.cs)
- [ICSharpCode.Decompiler/Disassembler/ILParser.cs](ICSharpCode.Decompiler/Disassembler/ILParser.cs)
- [ICSharpCode.Decompiler/Disassembler/ILStructure.cs](ICSharpCode.Decompiler/Disassembler/ILStructure.cs)
- [ICSharpCode.Decompiler/Disassembler/MethodBodyDisassembler.cs](ICSharpCode.Decompiler/Disassembler/MethodBodyDisassembler.cs)
- [ICSharpCode.Decompiler/Disassembler/OpCodeInfo.cs](ICSharpCode.Decompiler/Disassembler/OpCodeInfo.cs)
- [ICSharpCode.Decompiler/Disassembler/ReflectionDisassembler.cs](ICSharpCode.Decompiler/Disassembler/ReflectionDisassembler.cs)
- [ICSharpCode.Decompiler/IL/InstructionOutputExtensions.cs](ICSharpCode.Decompiler/IL/InstructionOutputExtensions.cs)
- [ICSharpCode.Decompiler/Metadata/MetadataExtensions.cs](ICSharpCode.Decompiler/Metadata/MetadataExtensions.cs)
- [ICSharpCode.Decompiler/Metadata/OperandType.cs](ICSharpCode.Decompiler/Metadata/OperandType.cs)
- [ICSharpCode.Decompiler/SRMExtensions.cs](ICSharpCode.Decompiler/SRMExtensions.cs)
- [ICSharpCode.Decompiler/TypeSystem/TypeProvider.cs](ICSharpCode.Decompiler/TypeSystem/TypeProvider.cs)
- [ILSpy/DecompilationOptions.cs](ILSpy/DecompilationOptions.cs)
- [ILSpy/ILSpy.csproj](ILSpy/ILSpy.csproj)
- [ILSpy/Languages/CSharpLanguage.cs](ILSpy/Languages/CSharpLanguage.cs)
- [ILSpy/Languages/ILLanguage.cs](ILSpy/Languages/ILLanguage.cs)
- [ILSpy/Languages/Language.cs](ILSpy/Languages/Language.cs)
- [ILSpy/TextView/ILAsm-Mode.xshd](ILSpy/TextView/ILAsm-Mode.xshd)

</details>



This page documents the technical implementation of the IL (Intermediate Language) disassembly engine and the BAML (Binary Application Markup Language) decompiler within ILSpy. These components allow for the inspection of low-level CIL instructions and the reconstruction of WPF XAML resources from their compiled binary format.

## IL Disassembly

The IL disassembly system transforms compiled .NET metadata and method bodies back into human-readable CIL assembly language. Unlike the C# decompiler, which focuses on high-level reconstruction, the disassembler provides a direct view of the underlying instructions while optionally providing structure through control flow analysis.

### ReflectionDisassembler

`ReflectionDisassembler` is the primary entry point for disassembling types and member definitions [ICSharpCode.Decompiler/Disassembler/ReflectionDisassembler.cs:38-39](). It manages the high-level formatting of class definitions, fields, properties, and events, while delegating method body processing to `MethodBodyDisassembler` [ICSharpCode.Decompiler/Disassembler/ReflectionDisassembler.cs:43-44]().

Key responsibilities include:
*   **Member Headers**: Writing the `.method`, `.field`, `.property`, and `.event` directives with appropriate attributes (e.g., `final`, `hidebysig`, `static`) [ICSharpCode.Decompiler/Disassembler/ReflectionDisassembler.cs:102-151]().
*   **Custom Attributes**: Decoding attribute blobs or dumping them as raw bytes based on the `DecodeCustomAttributeBlobs` setting [ICSharpCode.Decompiler/Disassembler/ReflectionDisassembler.cs:81-82]().
*   **Type Signatures**: Formatting complex types using `ILNameSyntax` to determine if types should be shown as keywords or full assembly-qualified names [ICSharpCode.Decompiler/Disassembler/DisassemblerHelpers.cs:30-48]().

Sources:
* [ICSharpCode.Decompiler/Disassembler/ReflectionDisassembler.cs:38-151]()
* [ICSharpCode.Decompiler/Disassembler/DisassemblerHelpers.cs:30-48]()

### MethodBodyDisassembler and ILStructure

The `MethodBodyDisassembler` handles the actual instruction stream for a method [ICSharpCode.Decompiler/Disassembler/MethodBodyDisassembler.cs:36-37](). It utilizes `ILParser` to decode opcodes and operands from the metadata blob [ICSharpCode.Decompiler/Disassembler/MethodBodyDisassembler.cs:116-121]().

If `DetectControlStructure` is enabled, the disassembler uses `ILStructure` to analyze the code and group instructions into logical blocks such as `.try` and loops [ICSharpCode.Decompiler/Disassembler/MethodBodyDisassembler.cs:131-138]().

| Class | Role |
| :--- | :--- |
| `ILParser` | Low-level decoding of `ILOpCode` and operands (branch targets, switch tables, indices) [ICSharpCode.Decompiler/Disassembler/MethodBodyDisassembler.cs:134-137](). |
| `ILStructure` | Identifies `Try`, `Catch`, `Filter`, `Handler`, and `Loop` blocks by analyzing branch targets and exception regions [ICSharpCode.Decompiler/Disassembler/ILStructure.cs:32-54](). |
| `DisassemblerHelpers` | Provides utility functions for escaping identifiers and formatting offsets (e.g., `IL_0001`) [ICSharpCode.Decompiler/Disassembler/DisassemblerHelpers.cs:54-139](). |
| `OpCodeInfo` | Maps `ILOpCode` values to their string names and provides metadata mapping [ICSharpCode.Decompiler/Disassembler/OpCodeInfo.cs:29-63](). |

Sources:
* [ICSharpCode.Decompiler/Disassembler/MethodBodyDisassembler.cs:36-138]()
* [ICSharpCode.Decompiler/Disassembler/ILStructure.cs:32-54]()
* [ICSharpCode.Decompiler/Disassembler/DisassemblerHelpers.cs:54-139]()
* [ICSharpCode.Decompiler/Disassembler/OpCodeInfo.cs:29-63]()

### ILLanguage Plugin

The `ILLanguage` class implements the `Language` abstraction for IL disassembly within the ILSpy UI [ILSpy/Languages/ILLanguage.cs:43-44](). It instantiates `ReflectionDisassembler` through `CreateDisassembler` to handle decompilation requests for methods, fields, properties, and events [ILSpy/Languages/ILLanguage.cs:58-82](). It also generates rich text tooltips for member references by disassembling member signatures without bodies [ILSpy/Languages/ILLanguage.cs:88-133]().

Sources:
* [ILSpy/Languages/ILLanguage.cs:43-140]()

### IL Disassembly Data Flow

The following diagram illustrates how raw metadata is transformed into the formatted IL view, mapping specific system components to code entities.

Title: IL Disassembly Pipeline
```mermaid
graph TD
    subgraph "Metadata Space"
        MD["MetadataFile"]
        MB["MethodBodyBlock"]
    end

    subgraph "Disassembler Engine"
        RD["ReflectionDisassembler"]
        MBD["MethodBodyDisassembler"]
        ILS["ILStructure"]
        IP["ILParser"]
    end

    subgraph "Output Space"
        ITO["ITextOutput"]
        RS["ReferenceSegment"]
    end

    MD -->|"GetMethodBody"| MB
    RD -->|"DisassembleMethod"| MBD
    MBD -->|"ILParser.SetBranchTargets"| IP
    MBD -->|"WriteStructureBody"| ILS
    IP -->|"WriteInstruction"| ITO
    RD -->|"WriteReference"| RS
```
Sources:
* [ICSharpCode.Decompiler/Disassembler/ReflectionDisassembler.cs:153-161]()
* [ICSharpCode.Decompiler/Disassembler/MethodBodyDisassembler.cs:86-147]()
* [ICSharpCode.Decompiler/Disassembler/ILStructure.cs:91-137]()
* [ILSpy/Languages/ILLanguage.cs:135-140]()

---

## BAML Decompiler and WPF Resource Support

The BAML decompiler converts the binary resources found in WPF applications back into XAML. This process involves reading the BAML record stream, mapping tokens to the type system, and reconstructing the XML tree.

### XamlDecompiler and Type System

The `XamlDecompiler` is the core class responsible for the transformation. It relies on a specialized type system that bridges the assembly's metadata with BAML's internal type references, provided via the `ICSharpCode.BamlDecompiler` project components.

Sources:
* [ICSharpCode.Decompiler/SRMExtensions.cs:130-138]()

### Parsing and Rewrite Passes

1.  **Resource Detection**: Resource nodes identify entries ending in `.baml` within assembly resources.
2.  **BAML Parsing**: The `XmlBamlReader` reads the binary stream into a sequence of records.
3.  **Type Mapping**: Binary tokens for types, properties, and assemblies are resolved against the `MetadataFile` of the assembly being decompiled.
4.  **Rewrite Passes**: The decompiler applies various passes to clean up the generated XAML:
    *   `ConnectionIdRewritePass`: Resolves `x:ConnectionId` attributes back to event handlers or field names by analyzing the `Connect` method in the code-behind via `ConnectMethodDecompiler`.
    *   `XClassRewritePass`: Handles the `x:Class` attribute to link XAML to its code-behind type.
    *   `MarkupExtensionRewritePass`: Simplifies attribute values into Markup Extension syntax (e.g., `{Binding ...}`).
    *   `AttributeRewritePass`: Standardizes attribute formatting.
    *   `DocumentRewritePass`: Performs final document-level adjustments.
5.  **Output**: Produces an `XDocument` which is rendered in the ILSpy UI using XML syntax highlighting.

Sources:
* [ICSharpCode.Decompiler/SRMExtensions.cs:130-138]()

### BAML Test Projects and Integration

BAML support is integrated into the project export pipeline and command-line tools. In `ilspycmd`, BAML resources can be converted to XAML Page items during project generation. This tracking ensures that members generated by the XAML compiler (such as `InitializeComponent`) are correctly associated with their code-behind files. Dedicated BAML test projects validate roundtrip fidelity between XAML, BAML compilation, and decompilation.

Sources:
* [ICSharpCode.Decompiler/SRMExtensions.cs:130-138]()

### BAML to XAML Translation Entities

Title: BAML to XAML Translation Architecture
```mermaid
graph LR
    subgraph "Input"
        BAML["BamlStream"]
        MF["MetadataFile"]
    end

    subgraph "Core Logic"
        TS["BamlDecompilerTypeSystem"]
        XD["XamlDecompiler"]
        RP["ConnectionIdRewritePass"]
    end

    subgraph "UI / Export"
        BREN["BamlResourceEntryNode"]
        XDOC["XDocument"]
    end

    BAML -->|"Parse"| XD
    MF -->|"Resolve"| TS
    TS -->|"Provide Types"| XD
    XD -->|"Transform"| RP
    RP -->|"Output"| XDOC
    XDOC -->|"Render"| BREN
```
Sources:
* [ICSharpCode.Decompiler/SRMExtensions.cs:130-138]()
* [ICSharpCode.Decompiler/Disassembler/ReflectionDisassembler.cs:38-43]()

---

# Page: Extensions and Integration

# Extensions and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.BamlDecompiler/ICSharpCode.BamlDecompiler.csproj](ICSharpCode.BamlDecompiler/ICSharpCode.BamlDecompiler.csproj)
- [ICSharpCode.ILSpyCmd.Tests/DotNetToolUpdateCheckerTests.cs](ICSharpCode.ILSpyCmd.Tests/DotNetToolUpdateCheckerTests.cs)
- [ICSharpCode.ILSpyCmd/DotNetToolUpdateChecker.cs](ICSharpCode.ILSpyCmd/DotNetToolUpdateChecker.cs)
- [ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj](ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj)
- [ICSharpCode.ILSpyX/ICSharpCode.ILSpyX.csproj](ICSharpCode.ILSpyX/ICSharpCode.ILSpyX.csproj)

</details>



This document provides a high-level overview of how ILSpy integrates with external IDEs, shells, and automated workflows. ILSpy is designed as a modular system where the core decompilation logic is decoupled from the various frontends and integration layers.

## Overview of Integration Architecture

The ILSpy ecosystem spans multiple environments, from the Visual Studio IDE to cross-platform command-line interfaces and PowerShell environments. All these integrations depend on the core `ICSharpCode.Decompiler` engine and the shared logic layer in `ICSharpCode.ILSpyX`.

Title: ILSpy Integration Map
```mermaid
flowchart TD
    subgraph "IDE Integration"
        VSIX["ILSpyAddInPackage"]
        VS2022["ILSpy.AddIn.VS2022"]
    end

    subgraph "Automation & CLI"
        PS["ICSharpCode.Decompiler.PowerShell"]
        CMD["IlspyCmdProgram"]
    end

    subgraph "Analysis Layer"
        Analyzer["AnalyzerSearchTreeNode"]
    end

    subgraph "Core Logic"
        ILSpyX["ICSharpCode.ILSpyX"]
        Core["ICSharpCode.Decompiler"]
    end

    VSIX --> ILSpyX
    VS2022 --> ILSpyX
    PS --> Core
    CMD --> Core
    ILSpyX --> Core
    Analyzer --> ILSpyX
```
Sources: [ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj:1-29](), [ICSharpCode.ILSpyX/ICSharpCode.ILSpyX.csproj:1-119]()

---

## Visual Studio Integration

ILSpy integrates into Visual Studio through VSIX extensions that allow developers to jump from source code or references directly into the decompiler.

*   **Projects**: `ILSpy.AddIn.VS2022` supports modern Visual Studio versions, providing multi-architecture (x64 and ARM64) packaging.
*   **Key Components**: 
    *   `ILSpyAddInPackage`: The entry point for the Visual Studio extension.
    *   `ILSpyInstance`: Manages the lifecycle and communication with the standalone ILSpy executable.
    *   **Commands**: Includes `OpenILSpyCommand`, `OpenCodeItemCommand`, and `OpenReferenceCommand` to handle different context-sensitive navigation requests.
*   **Assembly Finding**: Uses `AssemblyFileFinder` to locate binary counterparts for source items within the VS workspace.

For details, see [Visual Studio Integration](#7.1).

Sources: [ICSharpCode.ILSpyX/ICSharpCode.ILSpyX.csproj:1-119]()

---

## PowerShell Module and CLI Tool

For automation and non-Windows environments, ILSpy provides a dedicated command-line tool and a PowerShell module.

*   **ilspycmd**: A global .NET tool implemented in `ICSharpCode.ILSpyCmd` [ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj:1-29](). It supports features like update checking via `DotNetToolUpdateChecker` [ICSharpCode.ILSpyCmd/DotNetToolUpdateChecker.cs:32-96]().
*   **PowerShell Module**: Located in `ICSharpCode.Decompiler.PowerShell`, it provides cmdlets like `Get-DecompiledProject` and `Get-DecompiledTypes` targeting `netstandard2.0` for compatibility with both Windows PowerShell and PowerShell Core.
*   **Platform Support**: The CLI tool targets `net10.0` [ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj:5]() and is optimized for cross-platform performance using Server GC [ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj:6]().

Title: CLI Command Execution Flow
```mermaid
sequenceDiagram
    participant User as "User/Shell"
    participant Cmd as "IlspyCmdProgram"
    participant Resolver as "UniversalAssemblyResolver"
    participant Engine as "WholeProjectDecompiler"

    User->>Cmd: ilspycmd -p -o ./out sample.dll
    Cmd->>Resolver: Init with ReferencePaths
    Cmd->>Engine: DecompileProject(module, path)
    Engine->>Resolver: ResolveReference(IAssemblyReference)
    Resolver-->>Engine: PEFile
    Engine-->>User: C# Project Files
```
Sources: [ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj:1-29](), [ICSharpCode.ILSpyCmd/DotNetToolUpdateChecker.cs:32-96]()

For details, see [PowerShell Module and CLI Tool](#7.2).

---

## Analyzer Subsystem

The Analyzer subsystem provides cross-reference and usage tracking, exposed through the `IAnalyzer` interface.

*   **Functionality**: It tracks usages of types, methods, and fields across assemblies. Built-in analyzers include `TypeUsedByAnalyzer` and `MethodUsedByAnalyzer`.
*   **UI Integration**: The `AnalyzerSearchTreeNode` handles background analysis using `Task.Run` and updates the UI incrementally.
*   **Mermaid Diagrammer**: A specialized feature in `ICSharpCode.ILSpyX` that generates interactive HTML class diagrams [ICSharpCode.ILSpyX/ICSharpCode.ILSpyX.csproj:86-89]().
*   **CLI Integration**: The `ilspycmd` tool can invoke diagram generation via dedicated flags, utilizing logic from the `ICSharpCode.ILSpyX.MermaidDiagrammer` namespace.

For details, see [Analyzer Subsystem](#7.3).

Sources: [ICSharpCode.ILSpyX/ICSharpCode.ILSpyX.csproj:86-89]()

---

## Plugin System

ILSpy uses a MEF-based (Managed Extensibility Framework) plugin model for UI and engine extensions, allowing third-party developers to add new capabilities.

*   **Discovery**: Plugins are discovered and loaded using `System.Composition` attributes [ICSharpCode.ILSpyX/ICSharpCode.ILSpyX.csproj:93]().
*   **Extension Points**: 
    *   `IContextMenuEntry`: Adds items to the right-click menu (e.g., `AnalyzeContextMenuEntry`).
    *   `Language`: Supports new output formats (C#, IL, BAML, etc.).
    *   `IOptionPage`: Adds custom configuration panels to the Options dialog.
*   **Menu Integration**: The application dynamically appends commands from the command registry.

Title: MEF Command Registration
```mermaid
flowchart LR
    subgraph "MEF Container"
        Registry["CommandRegistry"]
    end
    
    subgraph "Plugins"
        AnalyzeCmd["AnalyzeContextMenuEntry"]
        TestPlugin["TestPlugin"]
    end

    AnalyzeCmd -- "ExportContextMenuEntry" --> Registry
    TestPlugin -- "Export(typeof(Language))" --> Registry
    Registry -- "Populate" --> Menu["MainMenu"]
```
Sources: [ICSharpCode.ILSpyX/ICSharpCode.ILSpyX.csproj:93]()

For details, see [Plugin System](#7.4).

---

# Page: Visual Studio Integration

# Visual Studio Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [BuildTools/ILSpy-x64.msi.filelist](BuildTools/ILSpy-x64.msi.filelist)
- [BuildTools/ILSpy.AddIn.VS2022.vsix.filelist](BuildTools/ILSpy.AddIn.VS2022.vsix.filelist)
- [BuildTools/bom-classify-encodings.ps1](BuildTools/bom-classify-encodings.ps1)
- [BuildTools/bom-strip.ps1](BuildTools/bom-strip.ps1)
- [BuildTools/create-filelists.ps1](BuildTools/create-filelists.ps1)
- [BuildTools/ghactions-install.ps1](BuildTools/ghactions-install.ps1)
- [BuildTools/update-assemblyinfo.ps1](BuildTools/update-assemblyinfo.ps1)
- [ICSharpCode.Decompiler.Tests/CultureIndependenceTests.cs](ICSharpCode.Decompiler.Tests/CultureIndependenceTests.cs)
- [ICSharpCode.Decompiler/Humanizer/Vocabulary.cs](ICSharpCode.Decompiler/Humanizer/Vocabulary.cs)
- [ILSpy.AddIn.VS2022/ILSpy.AddIn.VS2022.csproj](ILSpy.AddIn.VS2022/ILSpy.AddIn.VS2022.csproj)
- [ILSpy.AddIn.VS2022/ILSpyInstance.cs](ILSpy.AddIn.VS2022/ILSpyInstance.cs)
- [ILSpy.Installer.sln](ILSpy.Installer.sln)
- [ILSpy.Installer/ILSpy.Installer.csproj](ILSpy.Installer/ILSpy.Installer.csproj)
- [ILSpy.Installer/README.md](ILSpy.Installer/README.md)
- [ILSpy.Installer/setup.cs](ILSpy.Installer/setup.cs)
- [ILSpy.Installer/winui.wxl](ILSpy.Installer/winui.wxl)
- [ILSpy.Tests/Commands/SingleInstanceTests.cs](ILSpy.Tests/Commands/SingleInstanceTests.cs)
- [ILSpy/AppEnv/CommandLineArguments.cs](ILSpy/AppEnv/CommandLineArguments.cs)
- [ILSpy/AppEnv/SingleInstance.cs](ILSpy/AppEnv/SingleInstance.cs)
- [ILSpy/AppEnv/UiContext.cs](ILSpy/AppEnv/UiContext.cs)
- [ILSpy/Program.cs](ILSpy/Program.cs)

</details>



This page documents the Visual Studio extension for ILSpy (`ILSpy.AddIn.VS2022`), which enables direct integration of ILSpy's decompilation capabilities into Visual Studio. The extension allows developers to decompile assemblies, examine references, and analyze .NET code directly from the Visual Studio IDE environment.

## 1. Overview and Extension Architecture

The ILSpy Visual Studio extension acts as a bridge between the Visual Studio shell and the standalone ILSpy application. It is implemented as a VSIX package targeting Visual Studio 2022 (`net472` framework-based package running inside the modern VSSDK architecture) [ILSpy.AddIn.VS2022/ILSpy.AddIn.VS2022.csproj:1-32]().

### Architecture and Code Entities
The following diagram maps the high-level system components to their concrete code entities within the repository:

```mermaid
graph TD
    subgraph VisualStudio["Visual Studio IDE"]
        VSEditor["VSEditor"]
        VSMenus["VSMenus"]
    end
    subgraph ILSpyAddIn["ILSpy.AddIn Package"]
        Pkg["ILSpyAddInPackage"] --> VSMenus
        OpenCode["OpenCodeItemCommand"] --> Finder["AssemblyFileFinder"]
        OpenRef["OpenReferenceCommand"] --> Finder
        OpenILSpy["OpenILSpyCommand"] --> Inst["ILSpyInstance"]
        OpenCode --> Inst
    end
    subgraph ExternalProcess["External Application"]
        Inst --> App["ILSpy.exe (Standalone)"]
    end
```

Sources: [ILSpy.AddIn.VS2022/ILSpy.AddIn.VS2022.csproj:1-32](), [ILSpy.AddIn.VS2022/ILSpyAddInPackage.cs:1-102](), [ILSpy.AddIn.VS2022/ILSpyInstance.cs:1-98]()

---

## 2. Key Components and Command System

The extension's functionality is partitioned into package management, command routing, and process invocation classes:

- **`ILSpyAddInPackage`**: Inherits from `AsyncPackage` and serves as the VSPackage entry point. It initializes asynchronous command handlers and registers menu resources via `ProvideMenuResource` [ILSpy.AddIn.VS2022/ILSpyAddInPackage.cs:1-102]().
- **`OpenILSpyCommand`**: Handles generic invocation to launch the standalone ILSpy application [ILSpy.AddIn.VS2022/ILSpy.AddIn.VS2022.csproj:95-95]().
- **`OpenReferenceCommand`**: Resolves and opens selected assembly references from the Solution Explorer [ILSpy.AddIn.VS2022/ILSpy.AddIn.VS2022.csproj:97-97]().
- **`OpenProjectOutputCommand`**: Locates and decompiles the output assembly of a targeted Visual Studio project [ILSpy.AddIn.VS2022/ILSpy.AddIn.VS2022.csproj:96-96]().
- **`OpenCodeItemCommand`**: Extracts Roslyn syntax nodes from the active code editor to target specific classes, methods, or properties [ILSpy.AddIn.VS2022/ILSpy.AddIn.VS2022.csproj:94-94]().
- **`ILSpyInstance`**: Manages the execution lifecycle of the external `ILSpy.exe` process, formatting command-line arguments such as `/navigateTo:` tokens [ILSpy.AddIn.VS2022/ILSpy.AddIn.VS2022.csproj:103-103]().

Sources: [ILSpy.AddIn.VS2022/ILSpy.AddIn.VS2022.csproj:91-106](), [ILSpy.AddIn.VS2022/ILSpyAddInPackage.cs:1-102](), [ILSpy.AddIn.VS2022/ILSpyInstance.cs:1-98]()

---

## 3. Assembly Resolution and File Finding

To ensure consistent behavior with the core decompiler engine, the Add-In incorporates direct source links to core metadata resolvers [ILSpy.AddIn.VS2022/ILSpy.AddIn.VS2022.csproj:77-87]():
- `UniversalAssemblyResolver.cs` [ILSpy.AddIn.VS2022/ILSpy.AddIn.VS2022.csproj:87-87]()
- `DotNetCorePathFinder.cs` [ILSpy.AddIn.VS2022/ILSpy.AddIn.VS2022.csproj:78-78]()

The `AssemblyFileFinder` class bridges Visual Studio project item models and MSBuild reference objects to physical file system paths [ILSpy.AddIn.VS2022/AssemblyFileFinder.cs:1-91]().

Sources: [ILSpy.AddIn.VS2022/ILSpy.AddIn.VS2022.csproj:77-106](), [ILSpy.AddIn.VS2022/AssemblyFileFinder.cs:1-91]()

---

## 4. Data Flow: Opening a Code Item

The sequence below details the execution path when a user triggers an editor context menu command on a specific code symbol:

```mermaid
sequenceDiagram
    participant User as "User"
    participant VS as "Visual Studio Editor"
    participant Cmd as "OpenCodeItemCommand"
    participant Finder as "AssemblyFileFinder"
    participant Inst as "ILSpyInstance"
    participant App as "ILSpy.exe"

    User->>VS: "Right-click -> Open in ILSpy"
    VS->>Cmd: "MenuItemCallback()"
    Cmd->>Finder: "GetSelectedElement()"
    Note over Finder: "Uses SyntaxNodeExtensions to find Type/Member"
    Finder-->>Cmd: "Assembly Path & Metadata Token"
    Cmd->>Inst: "LaunchILSpy(/navigateTo:...)"
    Inst->>App: "Process.Start(arguments)"
    App->>App: "Decompile & Focus Member"
```

Sources: [ILSpy.AddIn.VS2022/Commands/OpenCodeItemCommand.cs:1-94](), [ILSpy.AddIn.VS2022/SyntaxNodeExtensions.cs:1-105](), [ILSpy.AddIn.VS2022/ILSpyInstance.cs:1-98]()

---

## 5. VSIX Manifest and Versioning

The VSIX package is configured via `source.extension.vsixmanifest.template` and populated during builds by the helper script `update-assemblyinfo.ps1` [BuildTools/update-assemblyinfo.ps1:100-103]():
- **Visual Studio Targets**: Specifies compatibility range `[17.0, 18.0)` for Visual Studio 2022 [ILSpy.AddIn.VS2022/ILSpy.AddIn.VS2022.csproj:59-59]().
- **Build-Time Version Injection**: The script replaces placeholders such as `$INSERTVERSION$` with calculated assembly versions derived from Git commit counts [BuildTools/update-assemblyinfo.ps1:160-182]().

Sources: [BuildTools/update-assemblyinfo.ps1:100-182](), [ILSpy.AddIn.VS2022/ILSpy.AddIn.VS2022.csproj:58-67]()

---

# Page: PowerShell Module and CLI Tool

# PowerShell Module and CLI Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.BamlDecompiler/ICSharpCode.BamlDecompiler.csproj](ICSharpCode.BamlDecompiler/ICSharpCode.BamlDecompiler.csproj)
- [ICSharpCode.Decompiler.PowerShell/DecompilationErrorReporting.cs](ICSharpCode.Decompiler.PowerShell/DecompilationErrorReporting.cs)
- [ICSharpCode.Decompiler.PowerShell/Demo.ps1](ICSharpCode.Decompiler.PowerShell/Demo.ps1)
- [ICSharpCode.Decompiler.PowerShell/ErrorIds.cs](ICSharpCode.Decompiler.PowerShell/ErrorIds.cs)
- [ICSharpCode.Decompiler.PowerShell/GetDecompiledProjectCmdlet.cs](ICSharpCode.Decompiler.PowerShell/GetDecompiledProjectCmdlet.cs)
- [ICSharpCode.Decompiler.PowerShell/GetDecompiledSourceCmdlet.cs](ICSharpCode.Decompiler.PowerShell/GetDecompiledSourceCmdlet.cs)
- [ICSharpCode.Decompiler.PowerShell/GetDecompiledTypesCmdlet.cs](ICSharpCode.Decompiler.PowerShell/GetDecompiledTypesCmdlet.cs)
- [ICSharpCode.Decompiler.PowerShell/GetDecompilerCmdlet.cs](ICSharpCode.Decompiler.PowerShell/GetDecompilerCmdlet.cs)
- [ICSharpCode.Decompiler.PowerShell/GetDecompilerVersion.cs](ICSharpCode.Decompiler.PowerShell/GetDecompilerVersion.cs)
- [ICSharpCode.Decompiler.PowerShell/ICSharpCode.Decompiler.PowerShell.csproj](ICSharpCode.Decompiler.PowerShell/ICSharpCode.Decompiler.PowerShell.csproj)
- [ICSharpCode.Decompiler.PowerShell/README.md](ICSharpCode.Decompiler.PowerShell/README.md)
- [ICSharpCode.Decompiler.PowerShell/TypesParser.cs](ICSharpCode.Decompiler.PowerShell/TypesParser.cs)
- [ICSharpCode.Decompiler/CSharp/OutputVisitor/ErrorTolerantOutputVisitor.cs](ICSharpCode.Decompiler/CSharp/OutputVisitor/ErrorTolerantOutputVisitor.cs)
- [ICSharpCode.Decompiler/Metadata/RawMetadataExtensions.cs](ICSharpCode.Decompiler/Metadata/RawMetadataExtensions.cs)
- [ICSharpCode.ILSpyCmd.Tests/BundleEntryOptionTests.cs](ICSharpCode.ILSpyCmd.Tests/BundleEntryOptionTests.cs)
- [ICSharpCode.ILSpyCmd.Tests/CliTestRunner.cs](ICSharpCode.ILSpyCmd.Tests/CliTestRunner.cs)
- [ICSharpCode.ILSpyCmd.Tests/DotNetToolUpdateCheckerTests.cs](ICSharpCode.ILSpyCmd.Tests/DotNetToolUpdateCheckerTests.cs)
- [ICSharpCode.ILSpyCmd.Tests/DumpPdbOptionTests.cs](ICSharpCode.ILSpyCmd.Tests/DumpPdbOptionTests.cs)
- [ICSharpCode.ILSpyCmd.Tests/DumpTableOptionTests.cs](ICSharpCode.ILSpyCmd.Tests/DumpTableOptionTests.cs)
- [ICSharpCode.ILSpyCmd.Tests/GenerateDiagrammerOptionTests.cs](ICSharpCode.ILSpyCmd.Tests/GenerateDiagrammerOptionTests.cs)
- [ICSharpCode.ILSpyCmd.Tests/ILAstOptionTests.cs](ICSharpCode.ILSpyCmd.Tests/ILAstOptionTests.cs)
- [ICSharpCode.ILSpyCmd.Tests/MemberOptionTests.cs](ICSharpCode.ILSpyCmd.Tests/MemberOptionTests.cs)
- [ICSharpCode.ILSpyCmd.Tests/ProjectExportBamlTests.cs](ICSharpCode.ILSpyCmd.Tests/ProjectExportBamlTests.cs)
- [ICSharpCode.ILSpyCmd.Tests/UsageErrorTests.cs](ICSharpCode.ILSpyCmd.Tests/UsageErrorTests.cs)
- [ICSharpCode.ILSpyCmd/DotNetToolUpdateChecker.cs](ICSharpCode.ILSpyCmd/DotNetToolUpdateChecker.cs)
- [ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj](ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj)
- [ICSharpCode.ILSpyCmd/ILAstDumper.cs](ICSharpCode.ILSpyCmd/ILAstDumper.cs)
- [ICSharpCode.ILSpyCmd/IlspyCmdProgram.cs](ICSharpCode.ILSpyCmd/IlspyCmdProgram.cs)
- [ICSharpCode.ILSpyCmd/InputFileLoader.cs](ICSharpCode.ILSpyCmd/InputFileLoader.cs)
- [ICSharpCode.ILSpyCmd/README.md](ICSharpCode.ILSpyCmd/README.md)
- [ICSharpCode.ILSpyX/ICSharpCode.ILSpyX.csproj](ICSharpCode.ILSpyX/ICSharpCode.ILSpyX.csproj)
- [ICSharpCode.ILSpyX/Metadata/MetadataTableDumper.cs](ICSharpCode.ILSpyX/Metadata/MetadataTableDumper.cs)
- [ICSharpCode.ILSpyX/Metadata/PdbDumper.cs](ICSharpCode.ILSpyX/Metadata/PdbDumper.cs)
- [ILSpy.Tests/Metadata/PdbDumperTests.cs](ILSpy.Tests/Metadata/PdbDumperTests.cs)

</details>



The ILSpy project provides two primary interfaces for headless decompilation, automation, and diagnostic inspection: a native PowerShell module (`ICSharpCode.Decompiler.PowerShell`) and the `ilspycmd` command-line tool (`ICSharpCode.ILSpyCmd`) [ICSharpCode.Decompiler.PowerShell/ICSharpCode.Decompiler.PowerShell.csproj:1-34](), [ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj:1-116](). These components allow the ILSpy decompilation engine and metadata inspection APIs to be embedded into build pipelines, automated test suites, and containerized workflows.

---

## PowerShell Module

The `ICSharpCode.Decompiler.PowerShell` module exposes ILSpy decompilation features through standard PowerShell cmdlets. It targets `.NET Standard 2.0`, maintaining compatibility with Windows PowerShell 5.1 and cross-platform PowerShell 7+ [ICSharpCode.Decompiler.PowerShell/ICSharpCode.Decompiler.PowerShell.csproj:4-9]().

### Key Cmdlets

| Cmdlet | Class | Purpose |
| :--- | :--- | :--- |
| `Get-Decompiler` | `GetDecompilerCmdlet` | Initializes a `CSharpDecompiler` instance with target settings [ICSharpCode.Decompiler.PowerShell/GetDecompilerCmdlet.cs:32-34]() |
| `Get-DecompiledProject` | `GetDecompiledProjectCmdlet` | Decompiles an entire assembly into a compilable C# project folder [ICSharpCode.Decompiler.PowerShell/GetDecompiledProjectCmdlet.cs:32-34]() |
| `Get-DecompiledTypes` | `GetDecompiledTypesCmdlet` | Lists or filters types within an assembly via `TypesParser` [ICSharpCode.Decompiler.PowerShell/GetDecompiledTypesCmdlet.cs:31-33]() |
| `Get-DecompiledSource` | `GetDecompiledSourceCmdlet` | Decompiles a specific type or member to source text [ICSharpCode.Decompiler.PowerShell/GetDecompiledSourceCmdlet.cs:30-32]() |
| `Get-DecompilerVersion` | `Get-DecompilerVersion` | Returns the active version of the decompilation engine [ICSharpCode.Decompiler.PowerShell/GetDecompilerVersion.cs:28-30]() |

### Implementation Details and Data Flow
`Get-DecompilerCmdlet` constructs `DecompilerSettings` and initializes the target `PEFile` module and PDB symbol providers via `DebugInfoUtils` [ICSharpCode.Decompiler.PowerShell/GetDecompilerCmdlet.cs:41-51](). 

`Get-DecompiledProjectCmdlet` implements `IProgress<DecompilationProgress>` to stream real-time compilation and writing status back to the PowerShell host using `WriteProgress` [ICSharpCode.Decompiler.PowerShell/GetDecompiledProjectCmdlet.cs:34-58](). It uses `WholeProjectDecompiler` alongside a `UniversalAssemblyResolver` configured against the module's target framework [ICSharpCode.Decompiler.PowerShell/GetDecompiledProjectCmdlet.cs:111-127]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PSUser["PowerShell User Session"]
    end

    subgraph "CodeEntitySpace"
        Cmdlet["GetDecompiledProjectCmdlet"] -->|"Calls Task.Run"| DecompileTask["DoDecompile"]
        DecompileTask -->|"Instantiates"| Resolver["UniversalAssemblyResolver"]
        DecompileTask -->|"Instantiates"| ProjectDecompiler["WholeProjectDecompiler"]
        ProjectDecompiler -->|"Reports Progress via IAsyncProgress"| Cmdlet
        ProjectDecompiler -->|"Invokes"| TargetModule["MetadataFile"]
    end

    PSUser -->|"Invoke-Command"| Cmdlet
```
*Figure: Bridging Natural Language Space to Code Entity Space for PowerShell Project Decompilation.*

Sources: [ICSharpCode.Decompiler.PowerShell/GetDecompilerCmdlet.cs:32-76](), [ICSharpCode.Decompiler.PowerShell/GetDecompiledProjectCmdlet.cs:32-128](), [ICSharpCode.Decompiler.PowerShell/ICSharpCode.Decompiler.PowerShell.csproj:1-33]()

---

## ILSpy CLI Tool (`ilspycmd`)

The `ilspycmd` utility is a .NET Global Tool (targeting `net10.0`) built around `McMaster.Extensions.Hosting.CommandLine` [ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj:1-9](), [ICSharpCode.ILSpyCmd/IlspyCmdProgram.cs:93-112](). It orchestrates command-line options via `ILSpyCmdProgram`, mapping input arguments to decompilation settings, metadata table dumpers, PDB analyzers, and diagram generators [ICSharpCode.ILSpyCmd/IlspyCmdProgram.cs:94-190]().

### Command Options and Capabilities
- **Decompilation and Projects**: `-p|--project` triggers `WholeProjectDecompiler`, while `-t|--type` and `-m|--member` target specific entities [ICSharpCode.ILSpyCmd/README.md:31-43]().
- **Metadata and PDB Dumping**: `--dump-table <table>` utilizes `MetadataTableDumper` to print ECMA-335 metadata tables (such as `TypeDef`, `Property`, `MethodSemantics`) [ICSharpCode.ILSpyCmd/README.md:56-59](), [ICSharpCode.ILSpyX/Metadata/MetadataTableDumper.cs:1-50](). `--dump-pdb` leverages `PdbDumper` to inspect documents, sequence points, scope trees, local variable names, and custom debug information [ICSharpCode.ILSpyCmd/README.md:60-63](), [ICSharpCode.ILSpyX/Metadata/PdbDumper.cs:36-97]().
- **Single-File Bundles**: `--bundle-entry <name>` targets specific managed assemblies embedded inside single-file executable bundles [ICSharpCode.ILSpyCmd/README.md:83-85](), [ICSharpCode.ILSpyCmd.Tests/BundleEntryOptionTests.cs:32-126]().
- **Diagram Generation**: `--generate-diagrammer` builds interactive HTML/Mermaid class diagram apps utilizing embedded resources from `ICSharpCode.ILSpyX` [ICSharpCode.ILSpyCmd/README.md:89-95](), [ICSharpCode.ILSpyX/ICSharpCode.ILSpyX.csproj:86-89]().

### Update Checker
`DotNetToolUpdateChecker` queries `api.nuget.org` asynchronously to verify if a newer version of the tool is available, providing non-blocking update notices unless disabled via `--disable-updatecheck` [ICSharpCode.ILSpyCmd/DotNetToolUpdateChecker.cs:17-43](), [ICSharpCode.ILSpyCmd/README.md:87-88]().

### Architecture and Execution Flow

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        CliUser["CLI User / CI Pipeline"]
    end

    subgraph "CodeEntitySpace"
        MainEntry["ILSpyCmdProgram::Main"] -->|"Runs Host"| HostBuilder["HostBuilder"]
        HostBuilder -->|"Parses Options"| Program["ILSpyCmdProgram"]
        
        Program -->|"--dump-table"| TableDumper["MetadataTableDumper::Dump"]
        Program -->|"--dump-pdb"| PdbDumper["PdbDumper::Dump"]
        Program -->|"-p / -t"| Decompiler["CSharpDecompiler / WholeProjectDecompiler"]
        Program -->|"--generate-diagrammer"| Diagrammer["GenerateHtmlDiagrammer"]
    end

    CliUser -->|"ilspycmd [options]"| MainEntry
```
*Figure: CLI Execution Data Flow from User Arguments to Core Engines.*

Sources: [ICSharpCode.ILSpyCmd/IlspyCmdProgram.cs:93-120](), [ICSharpCode.ILSpyCmd/README.md:21-97](), [ICSharpCode.ILSpyX/Metadata/PdbDumper.cs:36-97](), [ICSharpCode.ILSpyX/Metadata/MetadataTableDumper.cs:1-50]()

---

## Test Suite

The `ilspycmd` project includes a robust test suite (`ICSharpCode.ILSpyCmd.Tests`) verifying CLI correctness across options:
- `DumpTableOptionTests`: Validates ECMA-335 table dumping (`TypeDef`, `Property`, `MethodSemantics`, `NestedClass`, `ClassLayout`), JSON serialization, and error handling for unknown tables [ICSharpCode.ILSpyCmd.Tests/DumpTableOptionTests.cs:31-172]().
- `DumpPdbOptionTests`: Tests Portable and Windows PDB parsing, sequence point extraction, scope variable name recovery, custom debug information, and missing symbol error reporting [ICSharpCode.ILSpyCmd.Tests/DumpPdbOptionTests.cs:31-126]().
- `ILSpyCmdBundleEntryOptionTests`: Synthesizes single-file bundles in temporary directories to test bundle entry enumeration and entry-point flagging [ICSharpCode.ILSpyCmd.Tests/BundleEntryOptionTests.cs:40-165]().

Sources: [ICSharpCode.ILSpyCmd.Tests/DumpTableOptionTests.cs:31-172](), [ICSharpCode.ILSpyCmd.Tests/DumpPdbOptionTests.cs:31-126](), [ICSharpCode.ILSpyCmd.Tests/BundleEntryOptionTests.cs:40-165]()

---

## Containerization and Build Support

- **Native AOT & RIDs**: `ICSharpCode.ILSpyCmd` supports Native AOT packaging for platform-specific runtimes (`win-x64`, `linux-x64`) alongside a framework-dependent fallback package (`any`) [ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj:47-76]().
- **Performance Optimizations**: Server GC (`ServerGarbageCollection`) and `InvariantGlobalization` are enabled in `ICSharpCode.ILSpyCmd.csproj` to optimize container execution overhead [ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj:4-10]().

Sources: [ICSharpCode.ILSpyCmd/ICSharpCode.ILSpyCmd.csproj:1-116](), [ICSharpCode.ILSpyX/ICSharpCode.ILSpyX.csproj:1-119]()

---

# Page: Analyzer Subsystem

# Analyzer Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler/Documentation/XmlDocumentationElement.cs](ICSharpCode.Decompiler/Documentation/XmlDocumentationElement.cs)
- [ICSharpCode.ILSpyX/Abstractions/ITreeNode.cs](ICSharpCode.ILSpyX/Abstractions/ITreeNode.cs)
- [ICSharpCode.ILSpyX/Analyzers/Builtin/EventImplementedByAnalyzer.cs](ICSharpCode.ILSpyX/Analyzers/Builtin/EventImplementedByAnalyzer.cs)
- [ICSharpCode.ILSpyX/Analyzers/Builtin/EventOverriddenByAnalyzer.cs](ICSharpCode.ILSpyX/Analyzers/Builtin/EventOverriddenByAnalyzer.cs)
- [ICSharpCode.ILSpyX/Analyzers/Builtin/FieldAccessAnalyzer.cs](ICSharpCode.ILSpyX/Analyzers/Builtin/FieldAccessAnalyzer.cs)
- [ICSharpCode.ILSpyX/Analyzers/Builtin/MemberImplementsInterfaceAnalyzer.cs](ICSharpCode.ILSpyX/Analyzers/Builtin/MemberImplementsInterfaceAnalyzer.cs)
- [ICSharpCode.ILSpyX/Analyzers/Builtin/MethodImplementedByAnalyzer.cs](ICSharpCode.ILSpyX/Analyzers/Builtin/MethodImplementedByAnalyzer.cs)
- [ICSharpCode.ILSpyX/Analyzers/Builtin/MethodOverriddenByAnalyzer.cs](ICSharpCode.ILSpyX/Analyzers/Builtin/MethodOverriddenByAnalyzer.cs)
- [ICSharpCode.ILSpyX/Analyzers/Builtin/MethodUsedByAnalyzer.cs](ICSharpCode.ILSpyX/Analyzers/Builtin/MethodUsedByAnalyzer.cs)
- [ICSharpCode.ILSpyX/Analyzers/Builtin/MethodUsesAnalyzer.cs](ICSharpCode.ILSpyX/Analyzers/Builtin/MethodUsesAnalyzer.cs)
- [ICSharpCode.ILSpyX/Analyzers/Builtin/MethodVirtualUsedByAnalyzer.cs](ICSharpCode.ILSpyX/Analyzers/Builtin/MethodVirtualUsedByAnalyzer.cs)
- [ICSharpCode.ILSpyX/Analyzers/Builtin/PropertyImplementedByAnalyzer.cs](ICSharpCode.ILSpyX/Analyzers/Builtin/PropertyImplementedByAnalyzer.cs)
- [ICSharpCode.ILSpyX/Analyzers/Builtin/PropertyOverriddenByAnalyzer.cs](ICSharpCode.ILSpyX/Analyzers/Builtin/PropertyOverriddenByAnalyzer.cs)
- [ICSharpCode.ILSpyX/ApiVisibility.cs](ICSharpCode.ILSpyX/ApiVisibility.cs)
- [ICSharpCode.ILSpyX/MermaidDiagrammer/GenerateHtmlDiagrammer.cs](ICSharpCode.ILSpyX/MermaidDiagrammer/GenerateHtmlDiagrammer.cs)
- [ICSharpCode.ILSpyX/MermaidDiagrammer/Generator.Run.cs](ICSharpCode.ILSpyX/MermaidDiagrammer/Generator.Run.cs)
- [ICSharpCode.ILSpyX/Search/AbstractEntitySearchStrategy.cs](ICSharpCode.ILSpyX/Search/AbstractEntitySearchStrategy.cs)
- [ICSharpCode.ILSpyX/Search/AbstractSearchStrategy.cs](ICSharpCode.ILSpyX/Search/AbstractSearchStrategy.cs)
- [ICSharpCode.ILSpyX/Search/AssemblySearchStrategy.cs](ICSharpCode.ILSpyX/Search/AssemblySearchStrategy.cs)
- [ICSharpCode.ILSpyX/Search/CSharpLexer.cs](ICSharpCode.ILSpyX/Search/CSharpLexer.cs)
- [ICSharpCode.ILSpyX/Search/LiteralSearchStrategy.cs](ICSharpCode.ILSpyX/Search/LiteralSearchStrategy.cs)
- [ICSharpCode.ILSpyX/Search/MemberSearchStrategy.cs](ICSharpCode.ILSpyX/Search/MemberSearchStrategy.cs)
- [ICSharpCode.ILSpyX/Search/MetadataTokenSearchStrategy.cs](ICSharpCode.ILSpyX/Search/MetadataTokenSearchStrategy.cs)
- [ICSharpCode.ILSpyX/Search/NamespaceSearchStrategy.cs](ICSharpCode.ILSpyX/Search/NamespaceSearchStrategy.cs)
- [ICSharpCode.ILSpyX/Search/ResourceSearchStrategy.cs](ICSharpCode.ILSpyX/Search/ResourceSearchStrategy.cs)
- [ICSharpCode.ILSpyX/Search/SearchResult.cs](ICSharpCode.ILSpyX/Search/SearchResult.cs)
- [ILSpy.Tests/Analyzers/AnalyzerRichTextTests.cs](ILSpy.Tests/Analyzers/AnalyzerRichTextTests.cs)
- [ILSpy.Tests/Analyzers/AnalyzerSearchTreeNodeTests.cs](ILSpy.Tests/Analyzers/AnalyzerSearchTreeNodeTests.cs)
- [ILSpy.Tests/Analyzers/Library/FieldAccessAnalyzerTests.cs](ILSpy.Tests/Analyzers/Library/FieldAccessAnalyzerTests.cs)
- [ILSpy.Tests/Analyzers/Library/TestCases/MainAssembly.cs](ILSpy.Tests/Analyzers/Library/TestCases/MainAssembly.cs)
- [ILSpy.Tests/Search/IsMatchTests.cs](ILSpy.Tests/Search/IsMatchTests.cs)
- [ILSpy.Tests/TeardownRetentionTests.cs](ILSpy.Tests/TeardownRetentionTests.cs)
- [ILSpy/Analyzers/AnalyzedEventTreeNode.cs](ILSpy/Analyzers/AnalyzedEventTreeNode.cs)
- [ILSpy/Analyzers/AnalyzedFieldTreeNode.cs](ILSpy/Analyzers/AnalyzedFieldTreeNode.cs)
- [ILSpy/Analyzers/AnalyzedMethodTreeNode.cs](ILSpy/Analyzers/AnalyzedMethodTreeNode.cs)
- [ILSpy/Analyzers/AnalyzedModuleTreeNode.cs](ILSpy/Analyzers/AnalyzedModuleTreeNode.cs)
- [ILSpy/Analyzers/AnalyzedPropertyTreeNode.cs](ILSpy/Analyzers/AnalyzedPropertyTreeNode.cs)
- [ILSpy/Analyzers/AnalyzedTypeTreeNode.cs](ILSpy/Analyzers/AnalyzedTypeTreeNode.cs)
- [ILSpy/Analyzers/AnalyzerEntityTreeNode.cs](ILSpy/Analyzers/AnalyzerEntityTreeNode.cs)
- [ILSpy/Analyzers/AnalyzerSearchTreeNode.cs](ILSpy/Analyzers/AnalyzerSearchTreeNode.cs)
- [ILSpy/Analyzers/AnalyzerTreeNode.cs](ILSpy/Analyzers/AnalyzerTreeNode.cs)
- [ILSpy/Controls/TreeView/IRichTextNode.cs](ILSpy/Controls/TreeView/IRichTextNode.cs)
- [ILSpy/Controls/TreeView/RichNodeText.cs](ILSpy/Controls/TreeView/RichNodeText.cs)
- [ILSpy/TreeNodes/ComparisonEntryTreeNode.cs](ILSpy/TreeNodes/ComparisonEntryTreeNode.cs)

</details>



The Analyzer subsystem provides cross-reference and usage tracking functionality within ILSpy. It allows users to discover where types are used, which methods call a specific function, or how fields are accessed across a set of loaded assemblies. This feature set extends beyond simple decompilation to provide a deep understanding of entity relationships in the .NET type system, backed by the MEF-driven analyzer registry and ILSpyX search strategies.

## Core Interfaces and Context

The analyzer system is built around the `IAnalyzer` interface, which defines the contract for any specific analysis logic.

*   **`IAnalyzer`**: The base interface for all analyzers. It defines a `Show(ISymbol? symbol)` method to determine if the analyzer is applicable to a given symbol and an `Analyze(ISymbol analyzedSymbol, AnalyzerContext context)` method to perform the actual lookup [ILSpy/Analyzers/AnalyzerSearchTreeNode.cs:48-48](), [ICSharpCode.ILSpyX/Analyzers/Builtin/FieldAccessAnalyzer.cs:86-93]().
*   **`AnalyzerContext`**: Encapsulates the state required for an analysis operation, including the `CancellationToken`, the target `Language`, and the current `AssemblyList` to search within [ILSpy/Analyzers/AnalyzerSearchTreeNode.cs:106-110]().
*   **`AnalyzerScope`**: Defines the boundaries of the search. Analyzers typically operate within a scope (e.g., the current assembly, all loaded assemblies, or a specific project) to manage performance and relevance [ICSharpCode.ILSpyX/Analyzers/Builtin/FieldAccessAnalyzer.cs:96-96]().

### Analyzer Execution Flow

The following diagram illustrates how a user interaction in the UI triggers background execution via `AnalyzerSearchTreeNode` bridging natural language UI actions to concrete code execution routines.

**Diagram: Analysis Execution Data Flow (Natural Language to Code Entity Space)**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace [UI Event]"
        UserExpand["UserExpandsTreeNode"] --> AnalyzerSearchTreeNode["ICSharpCode.ILSpy.Analyzers.AnalyzerSearchTreeNode"]
    end

    subgraph "CodeEntitySpace [Background Worker]"
        AnalyzerSearchTreeNode --> TaskRun["Task.Run(RunAnalyzer)"]
        TaskRun --> AnalyzerContext["ICSharpCode.ILSpyX.Analyzers.AnalyzerContext"]
        AnalyzerContext --> IAnalyzerAnalyze["IAnalyzer.Analyze(ISymbol, AnalyzerContext)"]
        IAnalyzerAnalyze --> WrapResult["AnalyzerSearchTreeNode.WrapResult(ISymbol)"]
        WrapResult --> AnalyzerEntityTreeNode["ICSharpCode.ILSpy.Analyzers.AnalyzerEntityTreeNode"]
    end
```
Sources: [ILSpy/Analyzers/AnalyzerSearchTreeNode.cs:38-45](), [ILSpy/Analyzers/AnalyzerSearchTreeNode.cs:95-110](), [ILSpy/Analyzers/AnalyzerSearchTreeNode.cs:113-125](), [ILSpy/Analyzers/AnalyzerSearchTreeNode.cs:151-164]()

## Built-in Analyzers

ILSpy includes several specialized analyzers implementing `IAnalyzer`. These are discovered via MEF through `ExportAnalyzerAttribute` and populated in the tree nodes using `AddAnalyzerChildren` [ILSpy/Analyzers/AnalyzerEntityTreeNode.cs:132-143](), [ICSharpCode.ILSpyX/Analyzers/Builtin/FieldAccessAnalyzer.cs:38-39]().

| Analyzer Class / Factory | Target Entity | Purpose |
| :--- | :--- | :--- |
| `TypeUsedByAnalyzer` | `ITypeDefinition` | Finds all methods and types that reference the target type. |
| `MethodUsedByAnalyzer` / `MethodVirtualUsedByAnalyzer` | `IMethod` | Identifies call sites and virtual overrides of the specified method. |
| `AssignedByFieldAccessAnalyzer` / `ReadByFieldAccessAnalyzer` | `IField` | Tracks where a field is read from, written to, or address-taken [ICSharpCode.ILSpyX/Analyzers/Builtin/FieldAccessAnalyzer.cs:38-63](). |
| `PropertyOverriddenByAnalyzer` / `PropertyImplementedByAnalyzer` | `IProperty` | Tracks usages and overrides of property getters and setters. |
| `EventImplementedByAnalyzer` | `IEvent` | Tracks subscription (`add`) and unsubscription (`remove`) of events. |

### Scoped Search Logic
Analyzers utilize a scoped approach to manage performance. The `AnalyzerSearchTreeNode` constructs an `AnalyzerContext` containing the active `AssemblyList` [ILSpy/Analyzers/AnalyzerSearchTreeNode.cs:100-110](). Analyzers query scopes via `context.GetScopeOf((IEntity)analyzedSymbol)` to restrict scanning to relevant metadata files [ICSharpCode.ILSpyX/Analyzers/Builtin/FieldAccessAnalyzer.cs:96-96]().

Sources: [ILSpy/Analyzers/AnalyzerSearchTreeNode.cs:100-110](), [ILSpy/Analyzers/AnalyzerEntityTreeNode.cs:132-143](), [ICSharpCode.ILSpyX/Analyzers/Builtin/FieldAccessAnalyzer.cs:38-96]()

## UI Implementation and Tree Nodes

The Analyzer results are displayed in a dedicated tool pane utilizing the `SharpTreeView` infrastructure, where tree nodes inherit from `AnalyzerTreeNode` [ILSpy/Analyzers/AnalyzerTreeNode.cs:32-38]().

*   **`AnalyzerTreeNode`**: The base class for every node in the analyzer pane, providing unified assembly change handling via `HandleAssemblyListChanged` [ILSpy/Analyzers/AnalyzerTreeNode.cs:32-84]().
*   **`AnalyzerEntityTreeNode`**: Wraps an `IEntity`, providing rich text signature formatting, tooltips with file paths, and navigation hooks [ILSpy/Analyzers/AnalyzerEntityTreeNode.cs:38-128]().
*   **`AnalyzerSearchTreeNode`**: A lazy-loading search node that runs `IAnalyzer.Analyze` on a background `Task.Run`, posting incremental results back through `Dispatcher.UIThread` [ILSpy/Analyzers/AnalyzerSearchTreeNode.cs:38-96]().
*   **`RichNodeText`**: An attached Avalonia behavior that renders syntax-highlighted and bolded signatures for `IRichTextNode` instances without altering underlying search texts [ILSpy/Controls/TreeView/RichNodeText.cs:33-40]().

### Navigation and Interaction
When a user activates an analyzer result row, `AnalyzerEntityTreeNode.ActivateItem` fires a `NavigateToReferenceEventArgs` message across the `MessageBus`, instructing the assembly tree and text view to locate and highlight the member [ILSpy/Analyzers/AnalyzerEntityTreeNode.cs:100-111]().

**Diagram: UI Component Relationship (Natural Language to Code Entity Space)**
TreeView visual elements map to concrete classes such as `ICSharpCode.ILSpy.Analyzers.AnalyzerEntityTreeNode` and `ICSharpCode.ILSpy.Analyzers.AnalyzerSearchTreeNode`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace [UI Controls]"
        TreeView["SharpTreeView"] --> TextBlock["RichNodeText (TextBlock)"]
    end

    subgraph "CodeEntitySpace [Model Classes]"
        TextBlock --> AnalyzerTreeNode["ICSharpCode.ILSpy.Analyzers.AnalyzerTreeNode"]
        AnalyzerTreeNode --> AnalyzerEntityTreeNode["ICSharpCode.ILSpy.Analyzers.AnalyzerEntityTreeNode"]
        AnalyzerTreeNode --> AnalyzerSearchTreeNode["ICSharpCode.ILSpy.Analyzers.AnalyzerSearchTreeNode"]
        AnalyzerEntityTreeNode --> NavigateToReferenceEventArgs["ICSharpCode.ILSpy.AssemblyTree.NavigateToReferenceEventArgs"]
    end
```
Sources: [ILSpy/Analyzers/AnalyzerTreeNode.cs:32-38](), [ILSpy/Analyzers/AnalyzerEntityTreeNode.cs:38-111](), [ILSpy/Analyzers/AnalyzerSearchTreeNode.cs:38-96](), [ILSpy/Controls/TreeView/RichNodeText.cs:33-40]()

## Mermaid Class Diagrammer

The `ICSharpCode.ILSpyX` project includes a diagramming engine (`ICSharpCode.ILSpyX.MermaidDiagrammer`) that converts assembly metadata and types into standalone HTML reports featuring interactive Mermaid.js class diagrams [ICSharpCode.ILSpyX/MermaidDiagrammer/Generator.Run.cs:32-40]().

### Generation Process
1.  **Model Building**: `ClassDiagrammerFactory` builds a `ClassDiagrammer` model parsing namespaces, types, members, and relationships, optionally integrating XML documentation via `XmlDocumentationFormatter` [ICSharpCode.ILSpyX/MermaidDiagrammer/Generator.Run.cs:35-56]().
2.  **Serialization**: `GenerateHtmlDiagrammer.Run()` serializes the type graph into JSON using source-generated serializers (`DiagrammerJsonContext`) designed for Native AOT and trimmer compatibility [ICSharpCode.ILSpyX/MermaidDiagrammer/Generator.Run.cs:34-81](), [ICSharpCode.ILSpyX/MermaidDiagrammer/Generator.Run.cs:143-150]().
3.  **Asset Emission**: The generator merges the JSON model into an embedded HTML template (`template.html`), copying `styles.css`, `script.js`, and icons into the target directory [ICSharpCode.ILSpyX/MermaidDiagrammer/Generator.Run.cs:97-133]().

Sources: [ICSharpCode.ILSpyX/MermaidDiagrammer/Generator.Run.cs:32-150]()

## ILSpyX Search Strategies

In addition to targeted analyzers, ILSpyX supplies robust search strategies (`AbstractSearchStrategy`, `AbstractEntitySearchStrategy`, and specialized searchers like `LiteralSearchStrategy`) to query assemblies [ILSpyX/Search/AbstractSearchStrategy.cs:71-72](), [ILSpyX/Search/AbstractEntitySearchStrategy.cs:28-29](), [ILSpyX/Search/LiteralSearchStrategy.cs:35-36]().

*   **`AbstractSearchStrategy`**: Parses search terms into prepared tokens supporting operators like exact match (`=`), fuzzy search (`~`), mandatory containment (`+`), and exclusion (`-`) [ILSpyX/Search/AbstractSearchStrategy.cs:73-149]().
*   **`AbstractEntitySearchStrategy`**: Enforces API visibility filters (`ApiVisibility.PublicOnly`, `PublicAndInternal`, `All`) and handles namespace/assembly restriction predicates [ILSpyX/Search/AbstractEntitySearchStrategy.cs:33-98]().
*   **`LiteralSearchStrategy`**: Scans IL method bodies for integer/string/float constants and checks field default values in metadata, returning matching entities [ILSpyX/Search/LiteralSearchStrategy.cs:35-118]().

Sources: [ILSpyX/Search/AbstractSearchStrategy.cs:71-149](), [ILSpyX/Search/AbstractEntitySearchStrategy.cs:28-98](), [ILSpyX/Search/LiteralSearchStrategy.cs:35-118]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ILSpy.BamlDecompiler.Tests/ILSpy.BamlDecompiler.Tests.csproj](ILSpy.BamlDecompiler.Tests/ILSpy.BamlDecompiler.Tests.csproj)
- [ILSpy.ReadyToRun/ILSpy.ReadyToRun.csproj](ILSpy.ReadyToRun/ILSpy.ReadyToRun.csproj)
- [ILSpy.ReadyToRun/ReadyToRunDisassembler.cs](ILSpy.ReadyToRun/ReadyToRunDisassembler.cs)
- [ILSpy.ReadyToRun/ReadyToRunLanguage.cs](ILSpy.ReadyToRun/ReadyToRunLanguage.cs)
- [ILSpy.ReadyToRun/ReadyToRunOptions.cs](ILSpy.ReadyToRun/ReadyToRunOptions.cs)
- [ILSpy.ReadyToRun/ReadyToRunOptionsView.axaml](ILSpy.ReadyToRun/ReadyToRunOptionsView.axaml)
- [ILSpy.ReadyToRun/ReadyToRunOptionsView.axaml.cs](ILSpy.ReadyToRun/ReadyToRunOptionsView.axaml.cs)
- [ILSpy.Tests/ILSpy.Tests.csproj](ILSpy.Tests/ILSpy.Tests.csproj)
- [ILSpy.Tests/MainWindow/LanguageVersionPersistenceTests.cs](ILSpy.Tests/MainWindow/LanguageVersionPersistenceTests.cs)
- [ILSpy.Tests/MainWindow/MainMenuTests.cs](ILSpy.Tests/MainWindow/MainMenuTests.cs)
- [ILSpy.Tests/MainWindow/MainWindowTests.cs](ILSpy.Tests/MainWindow/MainWindowTests.cs)
- [ILSpy.Tests/MainWindow/StartupBindingErrorTests.cs](ILSpy.Tests/MainWindow/StartupBindingErrorTests.cs)
- [ILSpy.Tests/MainWindow/WindowMenuOpenDocumentsTests.cs](ILSpy.Tests/MainWindow/WindowMenuOpenDocumentsTests.cs)
- [ILSpy.Tests/Resources/IconCompositionTests.cs](ILSpy.Tests/Resources/IconCompositionTests.cs)
- [ILSpy/App.axaml.cs](ILSpy/App.axaml.cs)
- [ILSpy/Controls/GrayscaleAwareImage.cs](ILSpy/Controls/GrayscaleAwareImage.cs)
- [ILSpy/Images.cs](ILSpy/Images.cs)
- [ILSpy/Languages/LanguageService.cs](ILSpy/Languages/LanguageService.cs)
- [ILSpy/ViewModels/MainWindowViewModel.cs](ILSpy/ViewModels/MainWindowViewModel.cs)
- [ILSpy/ViewModels/TabPageMenuItem.cs](ILSpy/ViewModels/TabPageMenuItem.cs)
- [ILSpy/Views/MainMenu.axaml.cs](ILSpy/Views/MainMenu.axaml.cs)
- [ILSpy/Views/MainToolBar.axaml](ILSpy/Views/MainToolBar.axaml)
- [ILSpy/Views/MainToolBar.axaml.cs](ILSpy/Views/MainToolBar.axaml.cs)
- [ILSpy/Views/MainWindow.axaml](ILSpy/Views/MainWindow.axaml)
- [ILSpy/Views/MainWindow.axaml.cs](ILSpy/Views/MainWindow.axaml.cs)
- [NuGet.config](NuGet.config)
- [TestPlugin/TestPlugin.csproj](TestPlugin/TestPlugin.csproj)

</details>



This page documents the Managed Extensibility Framework (MEF) based plugin extensibility model in ILSpy, detailing how third-party plugins are discovered, the primary extension points available (`Language`, `IContextMenuEntry`, `IOptionPage`, toolbar and menu commands), and the `TestPlugin` reference implementation.

Sources: [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:24-112](), [ILSpy.Tests/ILSpy.Tests.csproj:32-50]()

## Plugin Discovery and Conventions

ILSpy automatically discovers plugins by scanning the application directory for assemblies that meet specific criteria using `System.Composition` (MEF v2) [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:24]().
* **Naming Convention**: Plugins typically follow the naming pattern `*.Plugin.dll`. For instance, ReadyToRun support is compiled as `ILSpy.ReadyToRun.Plugin.dll` [ILSpy.ReadyToRun/ILSpy.ReadyToRun.csproj:5]().
* **Composition**: Components are exported using the `[Export]` attribute [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:111]().
* **Shared Parts**: Most plugin components are marked with the `[Shared]` attribute to ensure a single instance is managed by the MEF container, preventing redundant resource allocation [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:112]().
* **Discovery Scope**: During testing, the system can be configured to scan for plugins in the test output directory, though standard unit tests often disable auto-loading to maintain a clean environment [ILSpy.Tests/ILSpy.Tests.csproj:32-50]().

Sources: [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:24-112](), [ILSpy.ReadyToRun/ILSpy.ReadyToRun.csproj:5](), [ILSpy.Tests/ILSpy.Tests.csproj:32-50]()

## Extension Points

The plugin system provides several primary interfaces and attributes that allow developers to hook into different parts of the UI and decompilation engine.

### 1. Languages
Third-party plugins can add support for new output formats or assembly types by implementing the `Language` base class.
* **Example**: `ReadyToRunLanguage` extends `Language` to provide disassembly for pre-compiled .NET binaries [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:116-117]().
* **Key Overrides**: Plugins override `Name`, `FileExtension`, and methods like `DecompileMethod` to provide custom text output [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:120-154]().

### 2. Context Menu Entries
Plugins can add items to the right-click menu of binaries, assemblies, or tree nodes through exported components integrated with context menu providers.

### 3. Option Pages
Plugins can contribute to the Options dialog by exporting classes that implement `IOptionPage`. For instance, the ReadyToRun plugin adds a settings page for configuring disassembly formats [ILSpy.ReadyToRun/ReadyToRunOptions.cs:36-94]() via `ReadyToRunOptions` and `ReadyToRunOptionsView` [ILSpy.ReadyToRun/ReadyToRunOptionsView.axaml.cs:33]().

### 4. Toolbar and Menu Commands
Plugins can export toolbar buttons or main menu commands using attributed MEF exports.

Sources: [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:116-154](), [ILSpy.ReadyToRun/ReadyToRunOptions.cs:36-94](), [ILSpy.ReadyToRun/ReadyToRunOptionsView.axaml.cs:33]()

## Reference Implementation: TestPlugin
The repository includes a `TestPlugin` project [TestPlugin/TestPlugin.csproj:5]() which serves as a reference implementation. It demonstrates project setup referencing `ILSpy.csproj` and `ICSharpCode.Decompiler.csproj` [TestPlugin/TestPlugin.csproj:10-11](), resource handling via `AvaloniaResource` [TestPlugin/TestPlugin.csproj:21](), and MEF integration.

Sources: [TestPlugin/TestPlugin.csproj:1-25]()

## Implementation Architecture

### Context Menu Extension Data Flow
This diagram details how the UI utilizes MEF-discovered components for context menu extensions.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserRightClick["User Right-clicks Node"]
        MenuGen["Menu Generation"]
    end

    subgraph "Code_Entity_Space"
        SharpTV["class SharpTreeView"]
        ExportAttr["[Export]"]
        CompositionHost["class CompositionHost"]
        Provider["class MainWindow"]
    end

    UserRightClick --> SharpTV
    SharpTV -- "Triggers menu build" --> Provider
    Provider -- "Discovers via MEF" --> CompositionHost
    CompositionHost -- "Resolves" --> ExportAttr
    ExportAttr -- "Populates" --> MenuGen

    style ExportAttr stroke-width:2px
    style CompositionHost stroke-dasharray: 5 5
```
Sources: [ILSpy/Views/MainWindow.axaml.cs:21-39](), [ILSpy/App.axaml.cs:37-43]()

### Language Plugin Architecture
This diagram shows how a specific language plugin integrates into the decompilation pipeline.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Selection["User selects 'ReadyToRun' in Language Dropdown"]
        Output["Decompiled Assembly Code"]
    end

    subgraph "Code_Entity_Space"
        R2RLang["class ReadyToRunLanguage"]
        LangBase["class Language"]
        R2RReader["class ReadyToRunReader"]
        TextOut["interface ITextOutput"]
    end

    Selection --> R2RLang
    R2RLang -- "Inherits" --> LangBase
    R2RLang -- "Uses" --> R2RReader
    R2RReader -- "Writes to" --> TextOut
    TextOut --> Output

    style R2RLang stroke-width:2px
    style R2RReader stroke-dasharray: 5 5
```
Sources: [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:111-154](), [ILSpy.ReadyToRun/ReadyToRun.csproj:1-54]()

## Key Interfaces and Attributes Summary

| Entity | Role | File Pointer |
| :--- | :--- | :--- |
| `Language` | Base class for adding new decompilation/disassembly targets. | [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:116]() |
| `IOptionPage` | Interface for adding settings pages to the options dialog. | [ILSpy.ReadyToRun/ReadyToRunOptions.cs:36]() |
| `TestPlugin` | Reference implementation project for plugins. | [TestPlugin/TestPlugin.csproj:5]() |

Sources: [ILSpy.ReadyToRun/ReadyToRunLanguage.cs:116](), [ILSpy.ReadyToRun/ReadyToRunOptions.cs:36](), [TestPlugin/TestPlugin.csproj:5]()

---

# Page: Testing and Building

# Testing and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler.Tests/CorrectnessTestRunner.cs](ICSharpCode.Decompiler.Tests/CorrectnessTestRunner.cs)
- [ICSharpCode.Decompiler.Tests/Helpers/RoslynToolset.cs](ICSharpCode.Decompiler.Tests/Helpers/RoslynToolset.cs)
- [ICSharpCode.Decompiler.Tests/Helpers/Tester.VB.cs](ICSharpCode.Decompiler.Tests/Helpers/Tester.VB.cs)
- [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs](ICSharpCode.Decompiler.Tests/Helpers/Tester.cs)
- [ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj](ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj)
- [ICSharpCode.Decompiler.Tests/ILPrettyTestRunner.cs](ICSharpCode.Decompiler.Tests/ILPrettyTestRunner.cs)
- [ICSharpCode.Decompiler.Tests/PrettyTestRunner.cs](ICSharpCode.Decompiler.Tests/PrettyTestRunner.cs)
- [ICSharpCode.Decompiler.Tests/RoundtripAssembly.cs](ICSharpCode.Decompiler.Tests/RoundtripAssembly.cs)
- [ICSharpCode.Decompiler.Tests/TestTraceListener.cs](ICSharpCode.Decompiler.Tests/TestTraceListener.cs)
- [ICSharpCode.Decompiler.Tests/UglyTestRunner.cs](ICSharpCode.Decompiler.Tests/UglyTestRunner.cs)
- [ICSharpCode.Decompiler.Tests/VBPrettyTestRunner.cs](ICSharpCode.Decompiler.Tests/VBPrettyTestRunner.cs)

</details>



This page documents the testing framework and build processes used in the ILSpy repository. These systems ensure decompilation accuracy across various .NET versions and provide consistent build outputs for multiple platforms, including Windows, Linux, and macOS.

## Build System Overview

ILSpy uses MSBuild with the .NET SDK for building, supporting both Windows-specific components (WPF UI) and cross-platform libraries (Decompiler engine, ILSpyX). The build system utilizes **Central Package Management** via `Directory.Packages.props` to manage dependencies across the solution [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:131-137](), and is pinned to specific SDK versions via `global.json` [global.json:1-6]().

### Build Workflow Diagram

This diagram maps the high-level build stages to the specific scripts and workflows defined in the codebase.

```mermaid
flowchart TD
    subgraph "CI Entry Points"
        GHA_ILSpy[".github/workflows/build-ilspy.yml"]
        GHA_XPlat[".github/workflows/build-frontends.yml"]
        GHA_CodeQL[".github/workflows/codeql-analysis.yml"]
    end

    subgraph "Build Execution"
        Restore["dotnet restore ILSpy.sln"]
        Build["dotnet build ILSpy.sln"]
        Format["dotnet-format whitespace --verify-no-changes"]
    end

    subgraph "Deployment & Packaging"
        PublishScript["publish.ps1"]
        PackNuget["dotnet pack"]
        Installer["ILSpy.Installer.sln\n(WixSharp)"]
        VSExt["ILSpy.VSExtensions.slnx\n(VSIX)"]
    end

    GHA_ILSpy --> Restore
    GHA_XPlat --> Restore
    GHA_CodeQL --> Restore
    Restore --> Build
    Build --> Format
    Format --> PublishScript
    Format --> PackNuget
    PublishScript --> Installer
    PublishScript --> VSExt
```

Sources: [.github/workflows/build-ilspy.yml:84-184](), [.github/workflows/build-frontends.yml:37-45](), [.github/workflows/codeql-analysis.yml:45-47](), [README.md:42-76]().

For details, see [Build System](#8.2).

## Testing Framework

The testing framework validates the decompiler engine (`ICSharpCode.Decompiler`) by comparing decompiled output against "golden" files or by executing decompiled code to ensure semantic parity. The test suite targets `net11.0` and utilizes the `Microsoft.Testing.Platform` [ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj:5-16]().

### Core Testing Components

The framework relies on the `Tester` utility class [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:96](), which manages a multi-toolset environment including various Roslyn versions and IL assemblers/disassemblers [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:52-94]().

| Component | Code Entity | Purpose |
|:---|:---|:---|
| **Pretty Runner** | `PrettyTestRunner` | Golden-file comparison for readable C# [ICSharpCode.Decompiler.Tests/PrettyTestRunner.cs:32](). |
| **Correctness Runner** | `CorrectnessTestRunner` | Compile-Decompile-Execute cycle to verify logic [ICSharpCode.Decompiler.Tests/CorrectnessTestRunner.cs:32](). |
| **IL Pretty Runner** | `ILPrettyTestRunner` | Tests specifically for IL-to-C# patterns using `.il` source [ICSharpCode.Decompiler.Tests/ILPrettyTestRunner.cs:32](). |
| **VB Pretty Runner** | `VBPrettyTestRunner` | Golden-file comparison for Visual Basic decompilation [ICSharpCode.Decompiler.Tests/VBPrettyTestRunner.cs:32](). |
| **Ugly Runner** | `UglyTestRunner` | Tests decompilation with specific feature toggles disabled [ICSharpCode.Decompiler.Tests/UglyTestRunner.cs:32](). |
| **Compiler Manager** | `RoslynToolset` | Downloads and manages specific `Microsoft.Net.Compilers` versions [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:144-163](). |

### Testing Pipeline Diagram

This diagram bridges the natural language "Test Process" to the specific classes and directories used in the code.

```mermaid
flowchart LR
    subgraph "Input Space"
        TC["TestCases/"]
        CS_Src["*.cs"]
        IL_Src["*.il"]
        VB_Src["*.vb"]
    end

    subgraph "Execution Space"
        direction TB
        T_Util["Tester.cs\n(CompilerOptions)"]
        R_Tool["RoslynToolset.cs\n(Compiler Fetching)"]
        V_Util["Tester.VB.cs\n(CompileVB)"]
    end

    subgraph "Verification Space"
        PTR["PrettyTestRunner.cs\n(DiffLib Comparison)"]
        CTR["CorrectnessTestRunner.cs\n(CliWrap Execution)"]
        ILP["ILPrettyTestRunner.cs\n(IL Pattern Verification)"]
    end

    TC --> CS_Src
    TC --> IL_Src
    TC --> VB_Src
    CS_Src --> T_Util
    IL_Src --> T_Util
    VB_Src --> V_Util
    R_Tool --> T_Util
    T_Util --> PTR
    T_Util --> CTR
    T_Util --> ILP
```

Sources: [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:53-79](), [ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj:90-130](), [ICSharpCode.Decompiler.Tests/Helpers/Tester.VB.cs:34-40]().

For details, see [Testing Framework](#8.1).

## Build Configurations and Targets

The project targets `.net10.0` for the primary application and `.net11.0` for tests [README.md:50-51](). It supports multiple `RuntimeIdentifiers` including `win-x64`, `win-arm64`, `linux-x64`, and `osx-arm64` [ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj:11]().

### Deployment Artifacts
The build process generates several types of artifacts:
- **Binaries**: Framework-dependent and self-contained zips [.github/workflows/build-ilspy.yml:143-159]().
- **NuGet Packages**: `ICSharpCode.Decompiler`, `ICSharpCode.BamlDecompiler`, and `ICSharpCode.ILSpyX` [.github/workflows/build-ilspy.yml:166-174]().
- **Installers**: Wix-based MSI installers for Windows [.github/workflows/build-ilspy.yml:175-181]().
- **VSIX**: Extensions for Visual Studio 2022/2026 [.github/workflows/build-ilspy.yml:182-184]().

For details, see [Build System](#8.2).

Sources:
- Project Configuration: [ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj:1-41]()
- Build Workflows: [.github/workflows/build-ilspy.yml:1-190](), [.github/workflows/build-frontends.yml:1-45]()
- Testing Logic: [ICSharpCode.Decompiler.Tests/PrettyTestRunner.cs:32-52](), [ICSharpCode.Decompiler.Tests/CorrectnessTestRunner.cs:32-50](), [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:96-170]()
- Contribution Rules: [README.md:77-83]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [ICSharpCode.Decompiler.Tests/CorrectnessTestRunner.cs](ICSharpCode.Decompiler.Tests/CorrectnessTestRunner.cs)
- [ICSharpCode.Decompiler.Tests/Helpers/RoslynToolset.cs](ICSharpCode.Decompiler.Tests/Helpers/RoslynToolset.cs)
- [ICSharpCode.Decompiler.Tests/Helpers/Tester.VB.cs](ICSharpCode.Decompiler.Tests/Helpers/Tester.VB.cs)
- [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs](ICSharpCode.Decompiler.Tests/Helpers/Tester.cs)
- [ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj](ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj)
- [ICSharpCode.Decompiler.Tests/ILPrettyTestRunner.cs](ICSharpCode.Decompiler.Tests/ILPrettyTestRunner.cs)
- [ICSharpCode.Decompiler.Tests/PrettyTestRunner.cs](ICSharpCode.Decompiler.Tests/PrettyTestRunner.cs)
- [ICSharpCode.Decompiler.Tests/RoundtripAssembly.cs](ICSharpCode.Decompiler.Tests/RoundtripAssembly.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/FSharpLoops_Debug.cs](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/FSharpLoops_Debug.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/FSharpLoops_Release.cs](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/FSharpLoops_Release.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Issue1325.cs](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Issue1325.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Issue646.cs](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Issue646.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Issue646.il](ICSharpCode.Decompiler.Tests/TestCases/ILPretty/Issue646.il)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/AssemblyCustomAttributes.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/AssemblyCustomAttributes.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/AsyncUsing.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/AsyncUsing.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/CustomAttributeSamples.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/CustomAttributeSamples.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/CustomAttributes.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/CustomAttributes.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/CustomAttributes2.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/CustomAttributes2.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/DefaultLiteral.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/DefaultLiteral.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/EnumTests.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/EnumTests.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/InterfaceTests.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/InterfaceTests.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Ugly/NoArrayInitializers.Expected.cs](ICSharpCode.Decompiler.Tests/TestCases/Ugly/NoArrayInitializers.Expected.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/VBPretty/ParameterizedProperties.cs](ICSharpCode.Decompiler.Tests/TestCases/VBPretty/ParameterizedProperties.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/VBPretty/ParameterizedProperties.vb](ICSharpCode.Decompiler.Tests/TestCases/VBPretty/ParameterizedProperties.vb)
- [ICSharpCode.Decompiler.Tests/TestTraceListener.cs](ICSharpCode.Decompiler.Tests/TestTraceListener.cs)
- [ICSharpCode.Decompiler.Tests/UglyTestRunner.cs](ICSharpCode.Decompiler.Tests/UglyTestRunner.cs)
- [ICSharpCode.Decompiler.Tests/VBPrettyTestRunner.cs](ICSharpCode.Decompiler.Tests/VBPrettyTestRunner.cs)
- [ICSharpCode.Decompiler/CSharp/OutputVisitor/CSharpFormattingOptions.cs](ICSharpCode.Decompiler/CSharp/OutputVisitor/CSharpFormattingOptions.cs)
- [ICSharpCode.Decompiler/TypeSystem/Implementation/MergedNamespace.cs](ICSharpCode.Decompiler/TypeSystem/Implementation/MergedNamespace.cs)
- [ILSpy.Tests/Analyzers/AnalyzeContextMenuTests.cs](ILSpy.Tests/Analyzers/AnalyzeContextMenuTests.cs)
- [ILSpy.Tests/Analyzers/AnalyzerNavigationTests.cs](ILSpy.Tests/Analyzers/AnalyzerNavigationTests.cs)
- [ILSpy.Tests/AssemblyList/AssemblyTreeTests.cs](ILSpy.Tests/AssemblyList/AssemblyTreeTests.cs)
- [ILSpy.Tests/Bookmarks/BookmarkGutterTests.cs](ILSpy.Tests/Bookmarks/BookmarkGutterTests.cs)
- [ILSpy.Tests/Commands/CommandLineArgumentsTests.cs](ILSpy.Tests/Commands/CommandLineArgumentsTests.cs)
- [ILSpy.Tests/ContextMenus/DecompileInNewViewTests.cs](ILSpy.Tests/ContextMenus/DecompileInNewViewTests.cs)
- [ILSpy.Tests/Docking/PreviewTabPromotionTests.cs](ILSpy.Tests/Docking/PreviewTabPromotionTests.cs)
- [ILSpy.Tests/Editor/DecompilerViewTests.cs](ILSpy.Tests/Editor/DecompilerViewTests.cs)
- [ILSpy.Tests/Editor/ReferenceClickTests.cs](ILSpy.Tests/Editor/ReferenceClickTests.cs)
- [ILSpy.Tests/Navigation/BrowseBackForwardCommandTests.cs](ILSpy.Tests/Navigation/BrowseBackForwardCommandTests.cs)
- [ILSpy.Tests/Navigation/NavigationTests.cs](ILSpy.Tests/Navigation/NavigationTests.cs)
- [ILSpy.Tests/Options/ApiVisibilityFilterTests.cs](ILSpy.Tests/Options/ApiVisibilityFilterTests.cs)
- [ILSpy/Analyzers/AnalyzeContextMenuEntry.cs](ILSpy/Analyzers/AnalyzeContextMenuEntry.cs)
- [TestTools/.gitignore](TestTools/.gitignore)
- [TestTools/Directory.Build.props](TestTools/Directory.Build.props)
- [TestTools/Directory.Packages.props](TestTools/Directory.Packages.props)
- [TestTools/README.md](TestTools/README.md)
- [TestTools/allocview.cs](TestTools/allocview.cs)
- [TestTools/allocview.md](TestTools/allocview.md)
- [TestTools/decompdiff.cs](TestTools/decompdiff.cs)
- [TestTools/nuget-top.ps1](TestTools/nuget-top.ps1)
- [TestTools/nugetfuzz-all.ps1](TestTools/nugetfuzz-all.ps1)
- [TestTools/nugetfuzz.cs](TestTools/nugetfuzz.cs)

</details>



The ILSpy testing framework is a comprehensive suite designed to verify the correctness, performance, and output quality of the decompilation engine and its Avalonia frontend. It utilizes a variety of strategies including golden-file comparison, execution-based correctness checks, multi-toolset compiler support, headless UI integration tests, and external real-world corpus fuzzing to ensure the engine handles diverse IL patterns across different .NET versions.

## Overview of Testing Approach

The testing framework operates primarily through two distinct test projects: `ICSharpCode.Decompiler.Tests` for core decompilation engines [ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj:2](), and `ILSpy.Tests` for the headless Avalonia-based UI subsystem [ILSpy.Tests/AssemblyList/AssemblyTreeTests.cs:55-58](). 

The decompiler test suite is configured as an executable targeting `.NET 11.0` utilizing Microsoft Testing Platform (`GenerateTestingPlatformEntryPoint`) [ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj:5-16](). Because the suite runs dozens of allocation-heavy decompilations concurrently, `ServerGarbageCollection` is explicitly enabled in the project file to allocate dedicated heaps per core and minimize stop-the-world GC pauses during intensive roundtrip executions [ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj:21-26]().

### System Data Flow

The following diagram illustrates how the `Tester` utility and various `TestRunner` classes interact with external compilers, assemblers, and the decompiler engine.

**Testing Data Flow and Tooling Integration**
```mermaid
flowchart TD
    subgraph InputSpace ["Input Space"]
        CS["*.cs (Source)"]
        VB["*.vb (Source)"]
        IL["*.il (IL Source)"]
    end

    subgraph TesterUtility ["Tester Utility (Tester.cs)"]
        Compiler["CompileCSharp / CompileVB"]
        Assembler["AssembleIL (ilasm.exe)"]
        Decompiler["DecompileCSharp"]
    end

    subgraph ExecutionValidation ["Execution & Validation"]
        Pretty["PrettyTestRunner\n(Golden File Comparison)"]
        Correctness["CorrectnessTestRunner\n(Compile-Execute-Compare)"]
        Ugly["UglyTestRunner\n(Feature-Disabled Tests)"]
        ILPretty["ILPrettyTestRunner\n(IL-based Tests)"]
    end

    CS --> Compiler
    VB --> Compiler
    IL --> Assembler
    
    Compiler -->|"PEFile"| Decompiler
    Assembler -->|"PEFile"| Decompiler
    
    Decompiler -->|"String"| Pretty
    Decompiler -->|"String"| Ugly
    Decompiler -->|"String"| ILPretty
    
    Compiler -->|"Original .exe"| Correctness
    Decompiler -->|"Recompiled .exe"| Correctness
    
    Correctness -->|"Compare Output"| Result[("Test Result")]
    Pretty -->|"DiffLib"| Result
```
Sources: [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:554-565](), [ICSharpCode.Decompiler.Tests/PrettyTestRunner.cs:32-35](), [ICSharpCode.Decompiler.Tests/CorrectnessTestRunner.cs:32-34](), [ICSharpCode.Decompiler.Tests/ILPrettyTestRunner.cs:32-34]()

## Core Test Runners

### PrettyTestRunner (Golden-File Comparison)
The `PrettyTestRunner` verifies that the decompiler produces human-readable, "pretty" code that matches expected output files [ICSharpCode.Decompiler.Tests/PrettyTestRunner.cs:31-35](). It compares the decompiled string against the original source file or an expected output artifact using `DiffLib` [ICSharpCode.Decompiler.Tests/ICSharpCode.Decompiler.Tests.csproj:68]().

*   **Logic**: It compiles a test case with various `CompilerOptions` combinations (such as specific Roslyn versions like `UseRoslyn2_10_0`, `UseRoslynLatest`, and optimization flags), decompiles the resulting binary, and asserts equivalence [ICSharpCode.Decompiler.Tests/PrettyTestRunner.cs:54-94]().
*   **Path**: Test fixtures are located in `TestCases/Pretty` [ICSharpCode.Decompiler.Tests/PrettyTestRunner.cs:34]().

### CorrectnessTestRunner (Behavioral Validation)
The `CorrectnessTestRunner` ensures absolute semantic equivalence between original and decompiled execution semantics [ICSharpCode.Decompiler.Tests/CorrectnessTestRunner.cs:31-34]().
1.  **Compile**: Compiles the original source into an executable assembly using selected compiler toolsets [ICSharpCode.Decompiler.Tests/CorrectnessTestRunner.cs:52-76]().
2.  **Decompile**: Decompiles the generated assembly back to C# source text.
3.  **Recompile**: Compiles the *decompiled* C# code into a secondary executable assembly.
4.  **Execute**: Executes both the original and the recompiled binaries in isolated worker processes.
5.  **Assert**: Compares the standard output streams (`stdout`) of both executions for exact matches [ICSharpCode.Decompiler.Tests/CorrectnessTestRunner.cs:94-122]().

### ILPrettyTestRunner
This runner processes hand-written or specialized IL test cases located in `TestCases/ILPretty` [ICSharpCode.Decompiler.Tests/ILPrettyTestRunner.cs:31-35](). It invokes `ilasm.exe` via `Tester.AssembleIL` to generate assemblies directly from `.il` text files [ICSharpCode.Decompiler.Tests/ILPrettyTestRunner.cs:32-52](). This validates complex or edge-case IL patterns that high-level compilers like Roslyn do not typically emit, such as explicit virtual call constraints, `ckfinite` instructions, or custom exception handling clauses.

### UglyTestRunner
The `UglyTestRunner` tests the resilience and correctness of the decompiler when specific high-level C# language features are explicitly disabled via `DecompilerSettings` [ICSharpCode.Decompiler.Tests/UglyTestRunner.cs:108-129](). It ensures that disabling features like array initializers or pattern matching causes the decompiler to fall back cleanly to lower-level expression structures.

### VBPrettyTestRunner
Analogous to `PrettyTestRunner`, `VBPrettyTestRunner` evaluates the decompiler's capability to process VB.NET input files (`.vb`) located in `TestCases/VBPretty`, exercising Visual Basic specific semantics and compiler patterns across multiple Roslyn and compiler toolsets [ICSharpCode.Decompiler.Tests/VBPrettyTestRunner.cs:31-52]().

### RoundtripAssembly
The `RoundtripAssembly` class performs large-scale whole-project decompilation and roundtrip compilation tests on heavy third-party assemblies such as `Mono.Cecil.dll`, `Newtonsoft.Json.dll`, and `ICSharpCode.NRefactory.CSharp.dll` [ICSharpCode.Decompiler.Tests/RoundtripAssembly.cs:40-75](). It leverages `WholeProjectDecompiler` to export a complete MSBuild SDK-style project, which is subsequently restored and recompiled to verify end-to-end toolchain viability [ICSharpCode.Decompiler.Tests/RoundtripAssembly.cs:154-180]().

Sources: [ICSharpCode.Decompiler.Tests/PrettyTestRunner.cs:31-52](), [ICSharpCode.Decompiler.Tests/CorrectnessTestRunner.cs:31-50](), [ICSharpCode.Decompiler.Tests/ILPrettyTestRunner.cs:31-52](), [ICSharpCode.Decompiler.Tests/VBPrettyTestRunner.cs:31-52](), [ICSharpCode.Decompiler.Tests/RoundtripAssembly.cs:40-82]()

## The Tester Utility and Toolsets

The `Tester` class serves as the orchestration backbone for compilation, assembly, and process execution within test runners, utilizing `CliWrap` for robust external tool management [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:31-33]().

### Multi-Toolset Support
`Tester` automatically provisions and manages external compiler toolsets to support historical and modern .NET language versions:
*   **RoslynToolset**: Fetches and caches specific versions of Microsoft.Net.Compilers and Microsoft.NETCore.Compilers ranging from version 1.3.2 to the latest preview [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:135-160]().
*   **VsWhereToolset**: Discovers local Visual Studio instances for platform tool discovery on Windows hosts [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:136]().
*   **RefAssembliesToolset**: Downloads framework reference assemblies for target frameworks such as .NET 5.0, 9.0, and preview releases [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:137-163]().

**Code Entity Mapping: Tester and Toolset Architecture**
```mermaid
classDiagram
    class Tester {
        <<static>>
        +TesterPath : string
        +TestCasePath : string
        +Initialize() Task
        +CompileCSharp(source, options) Task
        +CompileVB(source, options) Task
        +AssembleIL(source, options) Task
    }
    class CompilerOptions {
        <<enumeration>>
        Optimize
        UseDebug
        UseRoslyn1_3_2
        UseRoslyn2_10_0
        UseRoslynLatest
        TargetNet40
    }
    class RoslynToolset {
        +Fetch(version, package, sourcePath) Task
        +GetCSharpCompiler(version) string
    }
    class RefAssembliesToolset {
        +Fetch(version, sourcePath) Task
    }
    Tester o-- RoslynToolset : manages
    Tester o-- RefAssembliesToolset : manages
    Tester ..> CompilerOptions : consumes
```
Sources: [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:53-163](), [ICSharpCode.Decompiler.Tests/Helpers/Tester.VB.cs:34-60]()

## Headless Avalonia UI Test Suite (`ILSpy.Tests`)

The `ILSpy.Tests` project provides automated unit and integration tests for the Avalonia frontend architecture, utilizing the Avalonia Headless testing platform (`AvaloniaTest`, `Avalonia.Headless.NUnit`) [ILSpy.Tests/AssemblyList/AssemblyTreeTests.cs:27-58]().

*   **Test Harness Bootstrapping**: `TestHarness.BootAsync()` initializes the application model, assembly list workspace, and main window context in a headless windowing environment [ILSpy.Tests/AssemblyList/AssemblyTreeTests.cs:67]().
*   **AssemblyTreeTests**: Verifies tree structural invariants, including embedded resource node expansion, `.resources` file container parsing, `SharpTreeView` selection modes (such as Extended multi-selection), and archive/zip package loading [ILSpy.Tests/AssemblyList/AssemblyTreeTests.cs:55-160]().
*   **PreviewTabPromotionTests**: Validates the docking workspace behaviors, ensuring tab freezing, preview tab promotion, and style class bindings (such as `.previewTab` italicization rules) operate correctly [ILSpy.Tests/Docking/PreviewTabPromotionTests.cs:41-125]().

Sources: [ILSpy.Tests/AssemblyList/AssemblyTreeTests.cs:55-93](), [ILSpy.Tests/Docking/PreviewTabPromotionTests.cs:41-125]()

## Real-World Stress Testing and Diff Tools (`TestTools`)

Standalone utilities located under `TestTools/` provide deep stress-testing capabilities against real-world binary distributions outside the normal unit test pipeline [TestTools/README.md:1-17]().

### nugetfuzz
`nugetfuzz.cs` downloads NuGet packages, resolves their transitive dependency closures, selects matching Target Framework Monikers (TFMs), and decompiles every type of every assembly method-by-method [TestTools/nugetfuzz.cs:24-27](). 
*   It operates as a fuzzing harness designed to catch unexpected `Debug.Assert` failures, unhandled exceptions, or heavy `//IL_xxxx:` warning output streams [TestTools/README.md:23-27]().
*   It includes a `--pdb` mode which generates portable PDBs via `PortablePdbWriter` and validates them through `Mono.Cecil` consumption checks and structural metadata linting [TestTools/README.md:88-109]().

### decompdiff
`decompdiff.cs` performs comparative analysis between two distinct builds of `ICSharpCode.Decompiler.dll` loaded side-by-side via `AssemblyLoadContext` [TestTools/decompdiff.cs:21-23](). 
*   It decompiles a corpus of real-world assemblies in parallel across both builds [TestTools/decompdiff.cs:27-31]().
*   It writes changes and regressions to a structured report directory containing individual diffs and an interactive HTML index, serving as the textual quality check for pull requests and engine refactorings [TestTools/decompdiff.cs:47-49]().

Sources: [TestTools/README.md:1-110](), [TestTools/nugetfuzz.cs:24-40](), [TestTools/decompdiff.cs:21-63]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/workflows/build-frontends.yml](.github/workflows/build-frontends.yml)
- [.github/workflows/build-ilspy.yml](.github/workflows/build-ilspy.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/generate-bom.yml](.github/workflows/generate-bom.yml)
- [.github/workflows/lock.yml](.github/workflows/lock.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [BuildTools/ILSpy-x64.msi.filelist](BuildTools/ILSpy-x64.msi.filelist)
- [BuildTools/ILSpy.AddIn.VS2022.vsix.filelist](BuildTools/ILSpy.AddIn.VS2022.vsix.filelist)
- [BuildTools/bom-classify-encodings.ps1](BuildTools/bom-classify-encodings.ps1)
- [BuildTools/bom-strip.ps1](BuildTools/bom-strip.ps1)
- [BuildTools/create-filelists.ps1](BuildTools/create-filelists.ps1)
- [BuildTools/ghactions-install.ps1](BuildTools/ghactions-install.ps1)
- [BuildTools/pre-commit](BuildTools/pre-commit)
- [BuildTools/update-assemblyinfo.ps1](BuildTools/update-assemblyinfo.ps1)
- [Directory.Packages.props](Directory.Packages.props)
- [ICSharpCode.BamlDecompiler/packages.lock.json](ICSharpCode.BamlDecompiler/packages.lock.json)
- [ICSharpCode.Decompiler.TestRunner/ICSharpCode.Decompiler.TestRunner.csproj](ICSharpCode.Decompiler.TestRunner/ICSharpCode.Decompiler.TestRunner.csproj)
- [ICSharpCode.Decompiler.TestRunner/Program.cs](ICSharpCode.Decompiler.TestRunner/Program.cs)
- [ICSharpCode.Decompiler.Tests/CultureIndependenceTests.cs](ICSharpCode.Decompiler.Tests/CultureIndependenceTests.cs)
- [ICSharpCode.Decompiler.Tests/packages.lock.json](ICSharpCode.Decompiler.Tests/packages.lock.json)
- [ICSharpCode.Decompiler/Humanizer/Vocabulary.cs](ICSharpCode.Decompiler/Humanizer/Vocabulary.cs)
- [ICSharpCode.Decompiler/packages.lock.json](ICSharpCode.Decompiler/packages.lock.json)
- [ICSharpCode.ILSpyCmd.Tests/packages.lock.json](ICSharpCode.ILSpyCmd.Tests/packages.lock.json)
- [ICSharpCode.ILSpyCmd/packages.lock.json](ICSharpCode.ILSpyCmd/packages.lock.json)
- [ICSharpCode.ILSpyX/packages.lock.json](ICSharpCode.ILSpyX/packages.lock.json)
- [ILSpy.AddIn.VS2022/ILSpy.AddIn.VS2022.csproj](ILSpy.AddIn.VS2022/ILSpy.AddIn.VS2022.csproj)
- [ILSpy.AddIn.VS2022/source.extension.vsixmanifest.template](ILSpy.AddIn.VS2022/source.extension.vsixmanifest.template)
- [ILSpy.BamlDecompiler.Tests.Windows/packages.lock.json](ILSpy.BamlDecompiler.Tests.Windows/packages.lock.json)
- [ILSpy.BamlDecompiler.Tests/packages.lock.json](ILSpy.BamlDecompiler.Tests/packages.lock.json)
- [ILSpy.Installer.sln](ILSpy.Installer.sln)
- [ILSpy.Installer/ILSpy.Installer.csproj](ILSpy.Installer/ILSpy.Installer.csproj)
- [ILSpy.Installer/README.md](ILSpy.Installer/README.md)
- [ILSpy.Installer/setup.cs](ILSpy.Installer/setup.cs)
- [ILSpy.Installer/winui.wxl](ILSpy.Installer/winui.wxl)
- [ILSpy.ReadyToRun/packages.lock.json](ILSpy.ReadyToRun/packages.lock.json)
- [ILSpy.Tests.Windows/packages.lock.json](ILSpy.Tests.Windows/packages.lock.json)
- [ILSpy.Tests/packages.lock.json](ILSpy.Tests/packages.lock.json)
- [ILSpy/TreeNodes/NaturalStringComparer.cs](ILSpy/TreeNodes/NaturalStringComparer.cs)
- [ILSpy/packages.lock.json](ILSpy/packages.lock.json)
- [README.md](README.md)
- [TestPlugin/packages.lock.json](TestPlugin/packages.lock.json)
- [build.ps1](build.ps1)
- [clean.ps1](clean.ps1)
- [doc/ILSpyAboutPage.txt](doc/ILSpyAboutPage.txt)
- [doc/README.md](doc/README.md)
- [doc/copyright.txt](doc/copyright.txt)
- [doc/third-party-notices.txt](doc/third-party-notices.txt)
- [global.json](global.json)
- [publishlocaldev.ps1](publishlocaldev.ps1)
- [restore.ps1](restore.ps1)
- [updatedeps.ps1](updatedeps.ps1)

</details>



This page documents the build system and workflows for the ILSpy repository, including local development environments and the continuous integration (CI) pipeline. It explains how the project is built, tested, packaged, and deployed across Windows, Linux, and macOS.

## Overview

ILSpy utilizes a multi-platform build system that generates a diverse set of artifacts: the cross-platform Avalonia desktop UI, the `ilspycmd` CLI tool, PowerShell cmdlets, Visual Studio extensions (VSIX), and installers. The system is built on .NET 10.0 and 11.0, utilizing Central Package Management (CPM) to maintain dependency consistency.

### Build Workflow Topology

The following diagram maps the high-level build entry points to specific solution entities and resulting code artifacts.

```mermaid
flowchart TD
    subgraph "Build Entry Points"
        VS["Visual Studio 2022/2026"]
        DotNet["dotnet CLI"]
        GHA["GitHub Actions CI"]
    end

    subgraph "Solution Entities"
        Main["ILSpy.slnx"]
        XPlat["ILSpy.XPlat.slnf"]
        VSExt["ILSpy.VSExtensions.slnx"]
        Installer["ILSpy.Installer.sln"]
    end

    subgraph "Build Outputs"
        WinExe["ILSpy.exe (Avalonia)"]
        DotNetTool["ilspycmd (.NET Tool)"]
        PSModule["ICSharpCode.Decompiler.PowerShell"]
        VSIX["ILSpy.AddIn.vsix"]
        NuGet["*.nupkg"]
        MSI["ILSpy.Installer.msi"]
    end

    VS --> Main
    DotNet --> XPlat
    GHA --> buildilspyyml["build-ilspy.yml"]
    GHA --> buildfrontendsyml["build-frontends.yml"]
    
    buildilspyyml --> Main
    buildilspyyml --> VSExt
    buildilspyyml --> Installer
    buildfrontendsyml --> XPlat

    Main --> WinExe
    Main --> NuGet
    XPlat --> DotNetTool
    XPlat --> PSModule
    VSExt --> VSIX
    Installer --> MSI
```

Sources: [.github/workflows/build-ilspy.yml:1-115](), [.github/workflows/build-frontends.yml:1-37](), [README.md:59-62](), [.github/workflows/build-ilspy.yml:173-181]()

## Dependency Management

ILSpy uses **Central Package Management (CPM)** to manage NuGet dependencies. This configuration is located in the `Directory.Packages.props` file at the repository root.

- **Centralized Versions**: The property `<ManagePackageVersionsCentrally>` is set to `true` [Directory.Packages.props:3]().
- **Transitive Pinning**: `<CentralPackageTransitivePinningEnabled>` is enabled to force vulnerable transitive packages (such as those in the `Microsoft.DiaSymReader` chain) to patched versions without per-project overrides [Directory.Packages.props:4-8]().
- **Key Version Definitions**: 
    - `AvaloniaVersion`: `12.1.4` [Directory.Packages.props:14]().
    - `RoslynVersion`: `5.12.0-1.26502.119` [Directory.Packages.props:11]().
    - `NetPackageVersion`: `10.0.14` [Directory.Packages.props:12]().
- **Lock Files**: Dependency resolution is strictly controlled via `packages.lock.json` files found in major projects to ensure reproducible builds [ICSharpCode.ILSpyCmd/packages.lock.json:1-20](), [ICSharpCode.Decompiler/packages.lock.json:1-10]().

Sources: [Directory.Packages.props:1-77](), [ICSharpCode.ILSpyCmd/packages.lock.json:1-60](), [ICSharpCode.Decompiler/packages.lock.json:1-10]()

## Versioning and Assembly Info

Versioning is dynamically managed to ensure the decompiler engine, UI, and extensions share a synchronized version number derived from Git metadata and templates.

### update-assemblyinfo.ps1 Logic
The `update-assemblyinfo.ps1` script performs the heavy lifting for version generation:
1. **Git Metadata**: It calculates the revision number by counting commits from a `$baseCommit` (`d779383cb85003d6dabeb976f0845631e07bf463`) [BuildTools/update-assemblyinfo.ps1:8-55]().
2. **Template Injection**: It reads `ICSharpCode.Decompiler/Properties/DecompilerVersionInfo.template.cs` and `ILSpy.AddIn.VS2022/source.extension.vsixmanifest.template` [BuildTools/update-assemblyinfo.ps1:100-103]().
3. **Placeholder Replacement**: Tokens like `$INSERTVERSION$`, `$INSERTREVISION$`, and `$INSERTCOMMITHASH$` are replaced with calculated values and written to the final `.cs` or `.vsixmanifest` files [BuildTools/update-assemblyinfo.ps1:165-176]().
4. **CI Integration**: The `ghactions-install.ps1` script is used in GitHub Actions to set environment variables like `ILSPY_VERSION_NUMBER` for artifact naming [.github/workflows/build-ilspy.yml:78-83]().

Sources: [BuildTools/update-assemblyinfo.ps1:1-187](), [.github/workflows/build-ilspy.yml:78-83]()

## GitHub Actions Workflows

The repository automates its lifecycle using several specialized workflows:

| Workflow | File | Purpose |
|----------|------|---------|
| **Build ILSpy** | `build-ilspy.yml` | Primary Windows build. Handles unit tests, multi-arch publishing, VSIX packaging, MSI installers, and NuGet creation [.github/workflows/build-ilspy.yml:1-184](). |
| **Build XPlat** | `build-frontends.yml` | Linux build for cross-platform solutions using `ILSpy.XPlat.slnf` [.github/workflows/build-frontends.yml:1-60](). |
| **Generate BOM** | `generate-bom.yml` | Produces a Software Bill of Materials (SBOM) using `Microsoft.Sbom.Targets` [.github/workflows/generate-bom.yml:1-10](). |
| **CodeQL** | `codeql-analysis.yml` | Performs static analysis for security vulnerabilities on the C# codebase [.github/workflows/codeql-analysis.yml:1-49](). |

### build-ilspy.yml Execution Flow
The main workflow runs on `windows-2025-vs2026` [.github/workflows/build-ilspy.yml:30]().

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions"
    participant PS as "PowerShell publish.ps1"
    participant MSB as "MSBuild/dotnet"
    
    GHA->>GHA: "Setup .NET 11.0 SDK (Preview)"
    GHA->>MSB: "dotnet restore ILSpy.slnx"
    GHA->>MSB: "dotnet build ILSpy.slnx"
    GHA->>MSB: "dotnet test (Unit Tests)"
    GHA->>PS: "Run publish.ps1 (Multi-arch)"
    GHA->>MSB: "dotnet pack (Decompiler, ILSpyX, Baml)"
    GHA->>MSB: "msbuild ILSpy.Installer.sln (WixSharp MSI)"
    GHA->>MSB: "build ILSpy.VSExtensions.slnx (VSIX)"
    GHA->>GHA: "Upload Artifacts"
```

Sources: [.github/workflows/build-ilspy.yml:1-184](), [.github/workflows/build-frontends.yml:1-60](), [.github/workflows/codeql-analysis.yml:1-49]()

## Deployment and Packaging

### Publishing Logic (`publish.ps1`)
The `publish.ps1` script is the core engine for generating distribution binaries. It is invoked by the CI pipeline to create specialized builds [.github/workflows/build-ilspy.yml:148-148]().
- **Multi-Architecture**: The CI generates both `win-x64` and `win-arm64` binaries [.github/workflows/build-ilspy.yml:147-165]().
- **Deployment Modes**: The system produces **Self-Contained** (includes runtime) and **Framework-Dependent** zip archives [.github/workflows/build-ilspy.yml:147-165]().

### Visual Studio Extensions
The VSIX packages are built using the `ILSpy.VSExtensions.slnx` solution.
- **Targeting**: Supports Visual Studio 2022 and 2026 [README.md:12-13]().
- **Architecture**: The project `ILSpy.AddIn.VS2022.csproj` targets `net472` and links core decompiler logic like `UniversalAssemblyResolver.cs` [ILSpy.AddIn.VS2022/ILSpy.AddIn.VS2022.csproj:5-87]().

### Installer and Store
- **WixSharp MSI**: The installer is built via `ILSpy.Installer.sln`. The project `ILSpy.Installer.csproj` uses `WixSharp_wix4` and targets `net472` for the builder executable `ILSpy.Installer.Builder`. It supports both `x64` and `ARM64` platforms.
- **Windows Store**: ILSpy is available as "ILSpy Fresh" for RTM versions [README.md:5]().

Sources: [.github/workflows/build-ilspy.yml:147-184](), [ILSpy.AddIn.VS2022/ILSpy.AddIn.VS2022.csproj:1-87](), [README.md:5-18]()

## Environment Configuration

- **SDK Pinning**: `global.json` pins the SDK to version `11.0.0` with `rollForward: major` and `allowPrerelease: true` [global.json:1-6]().
- **Solution Filters**:
    - `ILSpy.Desktop.slnf`: For the cross-platform Avalonia UI and its tests [README.md:59]().
    - `ILSpy.XPlat.slnf`: For the cross-platform CLI (`ilspycmd`) and PowerShell cmdlets [README.md:60]().
- **CI Environment**: GitHub Actions uses `DOTNET_SDK_VERSION: '11.0.x'` and `DOTNET_SDK_QUALITY: 'preview'` [.github/workflows/build-ilspy.yml:12-14]().
- **Code Formatting**: A `pre-commit` hook is provided in `BuildTools/pre-commit` to enforce formatting before check-in [README.md:81]().

Sources: [global.json:1-10](), [README.md:42-76](), [.github/workflows/build-ilspy.yml:12-14](), [BuildTools/pre-commit:1-10]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ICSharpCode.Decompiler.Tests/Output/CSharpAmbienceTests.cs](ICSharpCode.Decompiler.Tests/Output/CSharpAmbienceTests.cs)
- [ICSharpCode.Decompiler.Tests/TestCases/Pretty/WellKnownConstants.cs](ICSharpCode.Decompiler.Tests/TestCases/Pretty/WellKnownConstants.cs)
- [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs](ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs)
- [ICSharpCode.Decompiler/CSharp/CallBuilder.cs](ICSharpCode.Decompiler/CSharp/CallBuilder.cs)
- [ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs](ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs)
- [ICSharpCode.Decompiler/CSharp/OutputVisitor/CSharpAmbience.cs](ICSharpCode.Decompiler/CSharp/OutputVisitor/CSharpAmbience.cs)
- [ICSharpCode.Decompiler/CSharp/OutputVisitor/CSharpOutputVisitor.cs](ICSharpCode.Decompiler/CSharp/OutputVisitor/CSharpOutputVisitor.cs)
- [ICSharpCode.Decompiler/CSharp/StatementBuilder.cs](ICSharpCode.Decompiler/CSharp/StatementBuilder.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/DepthFirstAstVisitor.cs](ICSharpCode.Decompiler/CSharp/Syntax/DepthFirstAstVisitor.cs)
- [ICSharpCode.Decompiler/CSharp/Syntax/TypeSystemAstBuilder.cs](ICSharpCode.Decompiler/CSharp/Syntax/TypeSystemAstBuilder.cs)
- [ICSharpCode.Decompiler/CSharp/TranslatedExpression.cs](ICSharpCode.Decompiler/CSharp/TranslatedExpression.cs)
- [ICSharpCode.Decompiler/ICSharpCode.Decompiler.csproj](ICSharpCode.Decompiler/ICSharpCode.Decompiler.csproj)
- [ICSharpCode.Decompiler/IL/BlockBuilder.cs](ICSharpCode.Decompiler/IL/BlockBuilder.cs)
- [ICSharpCode.Decompiler/IL/ILReader.cs](ICSharpCode.Decompiler/IL/ILReader.cs)
- [ICSharpCode.Decompiler/IL/Instructions.cs](ICSharpCode.Decompiler/IL/Instructions.cs)
- [ICSharpCode.Decompiler/IL/Instructions.tt](ICSharpCode.Decompiler/IL/Instructions.tt)
- [ICSharpCode.Decompiler/IL/Instructions/Block.cs](ICSharpCode.Decompiler/IL/Instructions/Block.cs)
- [ICSharpCode.Decompiler/IL/Instructions/BlockContainer.cs](ICSharpCode.Decompiler/IL/Instructions/BlockContainer.cs)
- [ICSharpCode.Decompiler/IL/Instructions/CallInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/CallInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/ILFunction.cs](ICSharpCode.Decompiler/IL/Instructions/ILFunction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/ILInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/ILInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/IfInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/IfInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/InstructionCollection.cs](ICSharpCode.Decompiler/IL/Instructions/InstructionCollection.cs)
- [ICSharpCode.Decompiler/IL/Instructions/SimpleInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/SimpleInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/SwitchInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/SwitchInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/TryInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/TryInstruction.cs)
- [ICSharpCode.Decompiler/IL/Instructions/UnaryInstruction.cs](ICSharpCode.Decompiler/IL/Instructions/UnaryInstruction.cs)
- [ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs](ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs)
- [ICSharpCode.Decompiler/IL/Transforms/ExpressionTransforms.cs](ICSharpCode.Decompiler/IL/Transforms/ExpressionTransforms.cs)
- [ICSharpCode.Decompiler/IL/Transforms/ILInlining.cs](ICSharpCode.Decompiler/IL/Transforms/ILInlining.cs)
- [ICSharpCode.Decompiler/Output/IAmbience.cs](ICSharpCode.Decompiler/Output/IAmbience.cs)
- [ICSharpCode.Decompiler/TypeSystem/TypeSystemExtensions.cs](ICSharpCode.Decompiler/TypeSystem/TypeSystemExtensions.cs)
- [ILSpy.Tests/AssemblyList/AssemblyTreeDragReorderTests.cs](ILSpy.Tests/AssemblyList/AssemblyTreeDragReorderTests.cs)
- [ILSpy.Tests/AssemblyList/AssemblyTreeFileDropTests.cs](ILSpy.Tests/AssemblyList/AssemblyTreeFileDropTests.cs)
- [ILSpy.Tests/Editor/HoverOnlyReferenceTests.cs](ILSpy.Tests/Editor/HoverOnlyReferenceTests.cs)
- [ILSpy/AssemblyTree/AssemblyListPane.axaml](ILSpy/AssemblyTree/AssemblyListPane.axaml)
- [ILSpy/AssemblyTree/AssemblyListPane.axaml.cs](ILSpy/AssemblyTree/AssemblyListPane.axaml.cs)
- [ILSpy/AssemblyTree/AssemblyRowDropHandler.cs](ILSpy/AssemblyTree/AssemblyRowDropHandler.cs)
- [ILSpy/AssemblyTree/AssemblyTreeModel.cs](ILSpy/AssemblyTree/AssemblyTreeModel.cs)
- [ILSpy/Commands/DecompileInNewViewCommand.cs](ILSpy/Commands/DecompileInNewViewCommand.cs)
- [ILSpy/ContextMenuEntry.cs](ILSpy/ContextMenuEntry.cs)
- [ILSpy/Controls/TreeView/AvaloniaDragDrop.cs](ILSpy/Controls/TreeView/AvaloniaDragDrop.cs)
- [ILSpy/Docking/DockWorkspace.cs](ILSpy/Docking/DockWorkspace.cs)
- [ILSpy/ExtensionMethods.cs](ILSpy/ExtensionMethods.cs)
- [ILSpy/Languages/CSharpILMixedLanguage.cs](ILSpy/Languages/CSharpILMixedLanguage.cs)
- [ILSpy/TextView/AvaloniaEditTextOutput.cs](ILSpy/TextView/AvaloniaEditTextOutput.cs)
- [ILSpy/TextView/DecompilerTabPageModel.cs](ILSpy/TextView/DecompilerTabPageModel.cs)
- [ILSpy/TextView/DecompilerTextView.axaml.cs](ILSpy/TextView/DecompilerTextView.axaml.cs)
- [ILSpy/TextView/ISmartTextOutput.cs](ILSpy/TextView/ISmartTextOutput.cs)

</details>



## Purpose and Scope
This page defines codebase-specific terms, jargon, abbreviations, and core domain concepts encountered throughout the ILSpy codebase and its underlying `ICSharpCode.Decompiler` and `ICSharpCode.ILSpyX` libraries. It serves as a technical reference for navigating classes, methods, and architecture patterns.

## Core Decompiler Concepts

### ILAst (IL Abstract Syntax Tree)
The intermediate representation used by the decompiler engine. It is a tree of `ILInstruction` objects [ICSharpCode.Decompiler/IL/Instructions/ILInstruction.cs:39-54](). Unlike raw stack-based IL, ILAst is expression-based and explicitly represents control flow blocks and structured containers.
*   **Implementation:** `ILInstruction` is the root class for all nodes in the ILAst hierarchy [ICSharpCode.Decompiler/IL/Instructions/ILInstruction.cs:39-54]().
*   **Data Flow:** Raw IL bytecodes are read by `ILReader` [ICSharpCode.Decompiler/IL/ILReader.cs:46-168]() into an initial ILAst structure, which is subsequently optimized and simplified by a pipeline of `IILTransform` passes [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:89-163]().

### ILVariable
Represents a variable within an ILAst function. This may correspond to a local variable defined in the original metadata, a method parameter, or an anonymous "stack variable" synthesized during the translation from raw IL evaluation stack operations.
*   **Key Property:** `StackType` determines the primitive type category handled by the variable (`I4`, `Ref`, `O`, etc.) [ICSharpCode.Decompiler/IL/ILVariable.cs:1-50]().
*   **Management:** Variables are analyzed, split, and named by optimization transforms such as `AssignVariableNames` [ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs:1-50]() and `SplitVariables` [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:95-95]().

### Block and BlockContainer
The primary structures representing control flow and scoping in ILAst.
*   **Block:** A linear sequence of `ILInstruction` nodes that executes unconditionally from start to finish [ICSharpCode.Decompiler/IL/Instructions/Block.cs:34-45]().
*   **BlockContainer:** A container holding multiple `Block` instances, defining variable scopes and control flow entry points [ICSharpCode.Decompiler/IL/Instructions/BlockContainer.cs:31-50]().

### Decompilation Pipeline
The sequential transformation pipeline that ingests raw assembly metadata and emits high-level C# source code.

**Pipeline Overview**
```mermaid
graph TD
    A["Metadata (MetadataFile/PEFile)"] --> B["ILReader"]
    B --> C["Initial ILAst"]
    C --> D["IL Transforms (IILTransform)"]
    D --> E["Refined ILAst"]
    E --> F["StatementBuilder / ExpressionBuilder"]
    F --> G["C# AST (SyntaxTree)"]
    G --> H["CSharpOutputVisitor"]
    H --> I["C# Source Code"]
```
Sources: [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:89-163](), [ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs:75-114](), [ICSharpCode.Decompiler/CSharp/StatementBuilder.cs:38-77]()

## Code Entity Space Mapping

The following diagram maps high-level system concepts to the specific classes and files implementing them.

**System Concept to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Logic Layer (ICSharpCode.Decompiler)"
        "ILAst Generation" --> ILReader["ILReader.cs"]
        "IL Refinement" --> IILTransform["IILTransform (Interface)"]
        "C# Generation" --> ExprBuilder["ExpressionBuilder.cs"]
        "C# Generation" --> StmtBuilder["StatementBuilder.cs"]
        "C# AST Construction" --> TypeSystemAstBuilder["TypeSystemAstBuilder.cs"]
    end

    subgraph "Metadata Layer"
        "Assembly Loading" --> UniversalAssemblyResolver["UniversalAssemblyResolver.cs"]
        "Type System" --> DecompilerTypeSystem["DecompilerTypeSystem.cs"]
        "Metadata Storage" --> MetadataFile["MetadataFile.cs"]
    end

    subgraph "UI/Frontends (ILSpy)"
        "Main Workspace" --> DockWorkspace["DockWorkspace.cs"]
        "Tree Management" --> AssemblyTreeModel["AssemblyTreeModel.cs"]
        "Avalonia UI" --> DecompilerTextView["DecompilerTextView.axaml.cs"]
    end
```
Sources: [ICSharpCode.Decompiler/IL/ILReader.cs:46-47](), [ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs:75-76](), [ILSpy/Docking/DockWorkspace.cs:58-70](), [ILSpy/AssemblyTree/AssemblyTreeModel.cs:52-150]()

## Terminology Reference Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BAML** | Binary XAML used in WPF resources, decompiled back to XAML text. | `ICSharpCode.BamlDecompiler` project |
| **Display Class** | Compiler-generated closure class holding captured local variables for lambdas or local functions. | [ICSharpCode.Decompiler/CSharp/Transforms/LocalFunctionDecompiler.cs:1-50]() |
| **Inlining** | The optimization pass collapsing `stloc` and `ldloc` instruction pairs into single inline expressions. | [ICSharpCode.Decompiler/IL/Transforms/ILInlining.cs:1-100]() |
| **Lifting** | Handling of `Nullable<T>` operations (e.g., lifted operators and nullability checks). | [ICSharpCode.Decompiler/IL/Transforms/ExpressionTransforms.cs:111-114]() |
| **MetadataFile** | Low-level representation of a PE/COFF file and its metadata tables. | [ICSharpCode.Decompiler/Metadata/MetadataFile.cs:1-50]() |
| **R2R** | ReadyToRun; precompiled native image format supported in .NET Core. | `ILSpy.ReadyToRun` project |
| **SROA** | Scalar Replacement of Aggregates; optimization splitting composite structures into scalar variables. | [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:81-81]() |
| **Sequence Point** | Mapping between IL offsets and source code lines for debugger integration. | [ICSharpCode.Decompiler/CSharp/SequencePointBuilder.cs:1-50]() |
| **StackType** | An enumeration representing primitive data types as they exist on the IL evaluation stack. | [ICSharpCode.Decompiler/IL/Instructions/ILInstruction.cs:39-50]() |
| **TranslatedExpression** | A wrapper structure containing a C# `Expression` and its accompanying `ResolveResult`. | [ICSharpCode.Decompiler/CSharp/TranslatedExpression.cs:1-50]() |
| **DecompilerSettings** | Configurable settings object controlling code generation style, limits, and feature toggles. | [ICSharpCode.Decompiler/DecompilerSettings.cs:30-175]() |
| **Ambience** | Formatting provider interface used to render type names, signatures, and members as strings. | [ICSharpCode.Decompiler/Output/IAmbience.cs:1-50]() |
| **ConversionFlags** | Flags passed during type and signature rendering controlling output verbosity. | [ICSharpCode.Decompiler/Output/IAmbience.cs:30-60]() |
| **ILSpyX** | Core platform-agnostic library containing shared assembly tree models and navigation logic. | `ICSharpCode.ILSpyX` project |
| **MEF** | Managed Extensibility Framework used for plugin discovery, commands, and options pages. | [ILSpy/Docking/DockWorkspace.cs:23-23]() |

## Domain Concepts

### Assembly Resolution
The process of locating and loading dependency assemblies required by the type system. ILSpy implements a unified resolver capable of handling various .NET frameworks and runtimes.
*   **Key Class:** `UniversalAssemblyResolver` [ICSharpCode.Decompiler/Metadata/UniversalAssemblyResolver.cs:1-50]().
*   **Helper:** `DotNetCorePathFinder` locates shared runtimes and targeting packs for .NET Core and .NET 5+ applications [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinder.cs:1-50]().

### UI Architecture
The modern ILSpy UI is built using Avalonia and a docking framework to support cross-platform functionality.
*   **Docking:** `DockWorkspace` manages the layout of document tabs and tool panes [ILSpy/Docking/DockWorkspace.cs:58-122]().
*   **Tree Navigation:** `AssemblyTreeModel` maintains the assembly tree structure and active selection state [ILSpy/AssemblyTree/AssemblyTreeModel.cs:52-125]().
*   **History:** `NavigationHistory` tracks user movement across types and members to support Back/Forward navigation [ILSpy/Docking/DockWorkspace.cs:74-115]().

### Language Support
ILSpy supports multiple output languages for viewing assembly contents, including C#, IL Disassembly, and ILAst inspection.
*   **C#:** Implemented via `CSharpLanguage` [ILSpy/Languages/CSharpLanguage.cs:55-86]().
*   **IL Disassembly:** Implemented via `ILLanguage` using `ReflectionDisassembler` [ILSpy/Languages/ILLanguage.cs:1-50]().
*   **ILAst View:** A diagnostic language view implemented in `ILAstLanguage` [ILSpy/Languages/ILAstLanguage.cs:1-50]().

**UI to Code Mapping**
```mermaid
graph TD
    subgraph "ILSpy UI Components"
        TreeView["Assembly Tree View"] -- "Bound to" --> TreeModel["AssemblyTreeModel.cs"]
        MainContent["Code Display Area"] -- "Managed by" --> DockWS["DockWorkspace.cs"]
        LanguageDropdown["Language Selector"] -- "Queries" --> LangService["LanguageService.cs"]
    end
    
    subgraph "Tree Node Entities"
        TreeModel -- "Contains" --> AssemblyNode["AssemblyTreeNode.cs"]
        AssemblyNode -- "Contains" --> TypeNode["TypeTreeNode.cs"]
        TypeNode -- "Contains" --> MethodNode["MethodTreeNode.cs"]
    end
```
Sources: [ILSpy/AssemblyTree/AssemblyTreeModel.cs:52-93](), [ILSpy/Docking/DockWorkspace.cs:58-85]()

## Testing Infrastructure
The test suite utilizes specialized runners to validate decompilation correctness and roundtrip integrity.
*   **PrettyTestRunner:** Compares decompiled output against expected golden source files [ICSharpCode.Decompiler.Tests/PrettyTestRunner.cs:32-52]().
*   **CorrectnessTestRunner:** Compiles code, decompiles it, recompiles the resulting C#, and executes it to guarantee runtime behavior preservation [ICSharpCode.Decompiler.Tests/CorrectnessTestRunner.cs:1-50]().
*   **Tester:** A helper utility providing multi-compiler toolset support (Roslyn and reference assembly environments) for test projects [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:96-169]().

**Test Execution Flow**
```mermaid
graph TD
    subgraph "Correctness Test Pipeline"
        Source["Original C#"] --> Comp["Compiler (Roslyn/Tester)"]
        Comp --> DLL["Assembly (.dll)"]
        DLL --> Decomp["CSharpDecompiler"]
        Decomp --> NewSource["Decompiled C#"]
        NewSource --> ReComp["Compiler (Roslyn/Tester)"]
        ReComp --> NewDLL["Recompiled Assembly"]
        NewDLL --> Exec["Execute & Compare Output"]
    end
```
Sources: [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:62-163](), [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:96-169]()

Sources: [ICSharpCode.Decompiler/IL/Instructions/ILInstruction.cs:39-54](), [ICSharpCode.Decompiler/IL/ILReader.cs:46-168](), [ICSharpCode.Decompiler/CSharp/CSharpDecompiler.cs:81-163](), [ICSharpCode.Decompiler/IL/ILVariable.cs:1-50](), [ICSharpCode.Decompiler/IL/Transforms/AssignVariableNames.cs:1-50](), [ICSharpCode.Decompiler/IL/Instructions/Block.cs:34-45](), [ICSharpCode.Decompiler/IL/Instructions/BlockContainer.cs:31-50](), [ICSharpCode.Decompiler/CSharp/ExpressionBuilder.cs:75-114](), [ICSharpCode.Decompiler/CSharp/StatementBuilder.cs:38-77](), [ICSharpCode.Decompiler/Metadata/UniversalAssemblyResolver.cs:1-50](), [ICSharpCode.Decompiler/Metadata/DotNetCorePathFinder.cs:1-50](), [ILSpy/Docking/DockWorkspace.cs:23-122](), [ILSpy/AssemblyTree/AssemblyTreeModel.cs:52-125](), [ILSpy/Languages/CSharpLanguage.cs:55-86](), [ILSpy/Languages/ILLanguage.cs:1-50](), [ICSharpCode.Decompiler.Tests/PrettyTestRunner.cs:32-52](), [ICSharpCode.Decompiler.Tests/CorrectnessTestRunner.cs:1-50](), [ICSharpCode.Decompiler.Tests/Helpers/Tester.cs:96-169]()