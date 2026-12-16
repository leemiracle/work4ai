<!-- source: DeepWiki mcp.deepwiki.com · repo icsharpcode/ILSpy · page 7 Extensions and Integration · fetched 2026-11-16 -->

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

