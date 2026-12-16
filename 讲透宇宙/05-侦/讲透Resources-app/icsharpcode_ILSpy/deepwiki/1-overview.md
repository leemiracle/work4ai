<!-- source: DeepWiki mcp.deepwiki.com · repo icsharpcode/ILSpy · page 1 Overview · fetched 2026-11-16 -->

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

