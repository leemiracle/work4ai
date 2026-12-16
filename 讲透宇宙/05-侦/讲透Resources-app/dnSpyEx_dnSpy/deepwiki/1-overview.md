<!-- source: DeepWiki mcp.deepwiki.com · repo dnSpyEx/dnSpy · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [Extensions/dnSpy.Analyzer/Properties/dnSpy.Analyzer.Resources.de.resx](Extensions/dnSpy.Analyzer/Properties/dnSpy.Analyzer.Resources.de.resx)
- [Extensions/dnSpy.Analyzer/Properties/dnSpy.Analyzer.Resources.pt-PT.resx](Extensions/dnSpy.Analyzer/Properties/dnSpy.Analyzer.Resources.pt-PT.resx)
- [Extensions/dnSpy.Analyzer/Properties/dnSpy.Analyzer.Resources.ru.resx](Extensions/dnSpy.Analyzer/Properties/dnSpy.Analyzer.Resources.ru.resx)
- [Extensions/dnSpy.AsmEditor/Hex/Nodes/MetadataTableRecordNode.cs](Extensions/dnSpy.AsmEditor/Hex/Nodes/MetadataTableRecordNode.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/DebugProgram/StartDebuggingOptionsPageProviderImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/DebugProgram/StartDebuggingOptionsPageProviderImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/DebuggingUnityGamesHelper.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/DebuggingUnityGamesHelper.cs)
- [Extensions/dnSpy.Scripting.Roslyn/Common/HelpCommand.cs](Extensions/dnSpy.Scripting.Roslyn/Common/HelpCommand.cs)
- [README.md](README.md)
- [dnSpy.sln](dnSpy.sln)
- [dnSpy/dnSpy.Contracts.DnSpy/App/AppDirectories.cs](dnSpy/dnSpy.Contracts.DnSpy/App/AppDirectories.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/App/IAppCommandLineArgs.cs](dnSpy/dnSpy.Contracts.DnSpy/App/IAppCommandLineArgs.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/App/IAppInfoBar.cs](dnSpy/dnSpy.Contracts.DnSpy/App/IAppInfoBar.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/App/IAppWindow.cs](dnSpy/dnSpy.Contracts.DnSpy/App/IAppWindow.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/App/IInfoBarElement.cs](dnSpy/dnSpy.Contracts.DnSpy/App/IInfoBarElement.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/App/IInfoBarInteractionContext.cs](dnSpy/dnSpy.Contracts.DnSpy/App/IInfoBarInteractionContext.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/App/InfoBarIcon.cs](dnSpy/dnSpy.Contracts.DnSpy/App/InfoBarIcon.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/App/InfoBarInteraction.cs](dnSpy/dnSpy.Contracts.DnSpy/App/InfoBarInteraction.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Controls/FontUtilities.cs](dnSpy/dnSpy.Contracts.DnSpy/Controls/FontUtilities.cs)
- [dnSpy/dnSpy/Documents/Tabs/RedecompileTabs.cs](dnSpy/dnSpy/Documents/Tabs/RedecompileTabs.cs)
- [dnSpy/dnSpy/LicenseInfo/CREDITS.txt](dnSpy/dnSpy/LicenseInfo/CREDITS.txt)
- [dnSpy/dnSpy/MainApp/AboutCommands.cs](dnSpy/dnSpy/MainApp/AboutCommands.cs)
- [dnSpy/dnSpy/MainApp/App.xaml.cs](dnSpy/dnSpy/MainApp/App.xaml.cs)
- [dnSpy/dnSpy/MainApp/AppCommandLineArgs.cs](dnSpy/dnSpy/MainApp/AppCommandLineArgs.cs)
- [dnSpy/dnSpy/MainApp/AppInfoBar.cs](dnSpy/dnSpy/MainApp/AppInfoBar.cs)
- [dnSpy/dnSpy/MainApp/AppWindow.cs](dnSpy/dnSpy/MainApp/AppWindow.cs)
- [dnSpy/dnSpy/MainApp/Constants.cs](dnSpy/dnSpy/MainApp/Constants.cs)
- [dnSpy/dnSpy/MainApp/DevBuildWarning.cs](dnSpy/dnSpy/MainApp/DevBuildWarning.cs)
- [dnSpy/dnSpy/MainApp/InfoBar.xaml](dnSpy/dnSpy/MainApp/InfoBar.xaml)
- [dnSpy/dnSpy/MainApp/InfoBar.xaml.cs](dnSpy/dnSpy/MainApp/InfoBar.xaml.cs)
- [dnSpy/dnSpy/MainApp/RestartAsAdministratorCommand.cs](dnSpy/dnSpy/MainApp/RestartAsAdministratorCommand.cs)
- [dnSpy/dnSpy/MainApp/Settings/WindowsExplorerIntegration.cs](dnSpy/dnSpy/MainApp/Settings/WindowsExplorerIntegration.cs)
- [dnSpy/dnSpy/MainApp/WineFixes.cs](dnSpy/dnSpy/MainApp/WineFixes.cs)
- [dnSpy/dnSpy/Settings/XmlSettingsWriter.cs](dnSpy/dnSpy/Settings/XmlSettingsWriter.cs)

</details>



dnSpy is a sophisticated .NET assembly editor, decompiler, and debugger that allows users to analyze and modify .NET assemblies even without access to the original source code. This document provides a high-level overview of the dnSpy project, its capabilities, architecture, and extensibility model. For detailed technical information about specific components, please refer to the dedicated sections in this wiki.

---

## Purpose and Key Features

dnSpy serves as a comprehensive tool for .NET developers, reverse engineers, and security researchers. It combines multiple capabilities into a single integrated environment:

- **Assembly Decompilation**: Transforms compiled .NET assemblies back into readable source code in C#, VB.NET, or IL.
- **Assembly Editing**: Allows modification of assemblies, including adding or editing methods, classes, and resources.
- **Debugging**: Provides robust debugging for .NET Framework, .NET Core/.NET 8, and Mono/Unity applications without requiring source code.
- **Hex Editing**: Enables low-level binary editing with awareness of .NET metadata and PE structures.
- **Theming and Internationalization**: Supports multiple visual themes and localization to various languages.
- **Extensibility via MEF**: Employs the Managed Extensibility Framework (MEF) for modularity and third-party extensions.

These features enable deep inspection and alteration of .NET assemblies, providing integrated workflows for debugging, decompilation, and editing.

Sources: [README.md:3-15]()

---

## High-Level Architecture

dnSpy is architected as a modular system integrating multiple subsystems, each responsible for core functionality. These subsystems communicate and extend the core application via MEF-based composition, enabling customization and easy integration of new components.

The main subsystems include:

- **Core Application**: Orchestrates UI, document tabs, and coordinates subsystems.
- **Decompiler System**: Provides source code reconstruction engines.
- **Debugger System**: Enables debugging across multiple .NET runtimes.
- **Assembly Editor**: Supports editing and patching assemblies.
- **Hex Editor**: Offers a raw binary and metadata-aware editor.
- **Theming System**: Manages UI appearance through theme files.
- **Internationalization**: Loads language resources and locales.
- **Extension API**: Exposes MEF contracts for extensibility.

The diagram below connects natural language components with key code projects and entities to reveal how dnSpy's architecture maps to the codebase.

```mermaid
graph TD
    CoreApp["Core Application<br/>(dnSpy.csproj)"]
    Decompiler["Decompiler System<br/>(Extensions/ILSpy.Decompiler)"]
    Debugger["Debugger System<br/>(dnSpy.Debugger)"]
    AsmEditor["Assembly Editor<br/>(dnSpy.AsmEditor)"]
    HexEditor["Hex Editor<br/>(HexEditorFactoryServiceImpl)"]
    Theming["Theming System<br/>(*.dntheme files, Themes folder)"]
    I18N["Internationalization<br/>(.resx Resource Files)"]
    ExtensionAPI["Extension API (MEF)<br/>(Contracts and Exports)"]

    CoreApp --> Decompiler
    CoreApp --> Debugger
    CoreApp --> AsmEditor
    CoreApp --> HexEditor
    CoreApp --> Theming
    CoreApp --> I18N
    CoreApp --> ExtensionAPI
```

Sources: [dnSpy/dnSpy/dnSpy.csproj:1-114](), [dnSpy/dnSpy/Hex/Editor/HexEditorFactoryServiceImpl.cs:18-174]()

---

## Subsystems and Major Components

### Core Application

The core application project (`dnSpy.csproj`) is the central orchestrator and UI host. It handles:

- Application lifecycle and settings (loading via `ISettingsService`)
- Main window initialization and command routing (`AppWindow` class)
- Document tab management (`IDocumentTabService`)
- Integration of extensions via MEF (`ExportProvider` initialization in `App.xaml.cs`)

The core hosts services used by all subsystems, including resource management, image resources, and scripting environments.

Sources: [dnSpy/dnSpy/MainApp/App.xaml.cs:56-197](), [dnSpy/dnSpy/MainApp/AppWindow.cs:37-180](), [dnSpy/dnSpy/dnSpy.csproj:5-26]()

---

### Decompiler System

Based on the ILSpy decompiler engine, this system converts compiled IL into human-readable source code. Key aspects:

- **Interface**: `IDecompiler` defines the contract for all decompilers.
- **Language Implementations**: Separate classes for C#, VB.NET, IL, and ILAst.
- **Output Pipeline**: The decompilation output is formatted into syntax-highlighted code and presented in document tabs.

The decompiler integrates Roslyn for language services in code editing. It supports exporting decompiled assemblies back into MSBuild projects.

```mermaid
graph TD
    IDecompiler["IDecompiler (Interface)"]
    CSharpDec["CSharpDecompiler"]
    VBDec["VBDecompiler"]
    ILDec["ILDecompiler"]
    ILAstDec["ILAstDecompiler"]
    ILSpyCore["ICSharpCode.Decompiler (ILSpy)"]

    IDecompiler --> CSharpDec
    IDecompiler --> VBDec
    IDecompiler --> ILDec
    IDecompiler --> ILAstDec
    CSharpDec --> ILSpyCore
    VBDec --> ILSpyCore
```

Sources: [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/dnSpy.Decompiler.ILSpy.csproj:1-14](), [dnSpy/dnSpy.Decompiler/dnSpy.Decompiler.csproj:1-37]()

---

### Debugger System

The debugger system manages debugging sessions for various runtimes:

- **DbgManager**: Central orchestrator of debugging state and commands.
- **DbgProcess**, **DbgRuntime**, **DbgThread**: Represent the debugged process, its runtimes, and threads.
- **DbgEngine**: Abstract engine implemented for different runtimes.
  - **CorDebug Engine**: Debug .NET Framework/Core using COM interfaces.
  - **Mono Debug Engine**: Debug Mono and Unity using the Mono Soft Debugger protocol.
- **Expression Evaluation**: Supports IL interpreter and Roslyn-based expression compilation for variables evaluation.

```mermaid
graph TD
    DbgMgr["DbgManager"]
    DbgProc["DbgProcess"]
    DbgRT["DbgRuntime"]
    DbgThread["DbgThread"]
    DbgEngine["DbgEngine (Abstract)"]
    CorDbg["CorDebug Engine"]
    MonoDbg["Mono Debug Engine"]
    EvalSys["Evaluation System"]

    DbgMgr --> DbgProc --> DbgRT --> DbgThread
    DbgMgr --> DbgEngine --> CorDbg
    DbgMgr --> DbgEngine --> MonoDbg
    DbgEngine --> EvalSys
```

Sources: [dnSpy/dnSpy.Contracts.Debugger/dnSpy.Contracts.Debugger.csproj](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Interpreter/InterpreterMessageException.cs:1-4]()

---

### Assembly Editor

The Assembly Editor subsystem allows editing of .NET assemblies, including metadata and code:

- **Edit Commands**: Commands such as Add Class, Edit Method integrate in the UI.
- **EditCodeVM**: View model providing code editing features with Roslyn integration.
- **EditCodeDlg**: Dialog hosting the source code editor UI.
- **Compiler Integration**: Uses Roslyn compilers for C# and VB.NET to compile edited code.
- **Module Importer**: Imports compiled assemblies back into dnlib modules.
- **Saving System**: Manages module saving with patching and options.

```mermaid
graph TD
    EditCommands["Edit Commands (AddClass, EditMethod)"]
    EditCodeVM["EditCodeVM (View Model)"]
    EditCodeDlg["EditCodeDlg (UI Dialog)"]
    RoslynComp["Roslyn Compiler"]
    ModuleImporter["ModuleImporter"]
    SaveVM["SaveModuleOptionsVM"]
    ModuleSaver["ModuleSaver"]

    EditCommands --> EditCodeVM --> EditCodeDlg
    EditCodeVM --> RoslynComp --> ModuleImporter --> SaveVM --> ModuleSaver
```

Sources: [dnSpy/Extensions/dnSpy.AsmEditor/Commands/EditCodeVM*](), [dnSpy/Extensions/dnSpy.AsmEditor/ModuleImporter/*]()

---

### Hex Editor

This subsystem offers a binary view and editor with awareness of PE and .NET metadata structures:

- **HexBuffer**: Abstraction over file or memory content.
- **WpfHexView**: WPF control displaying hex content with caret and selection.
- **PE/Metadata Overlays**: Display .NET headers and metadata structures.
- **Command Routing**: Keyboard and mouse commands for efficient editing.
- **Metadata Field Formatting**: Tooltips and highlights for .NET metadata tokens.

Sources: [dnSpy/dnSpy/Hex/Editor/HexEditorFactoryServiceImpl.cs:18-174](), [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/PredefinedHexViewRoles.cs:1-49]()

---

## Extension Model - MEF Composition

dnSpy extensively uses the Managed Extensibility Framework (MEF) for modular composition. This enables:

- Discovering and loading extensions from multiple assemblies.
- Importing/exporting services and contracts such as UI components, commands, decompilers, and debug engines.
- Decoupling components for easy maintenance and extensibility.

The main application initializes MEF asynchronously on startup (`App.xaml.cs`):

- Scans assemblies for MEF exports.
- Creates an `ExportProvider` to resolve imports.
- Injects services and registers commands and UI elements.

```mermaid
graph LR
    Assemblies["Assembly Scan<br/>(MEF Exports)"]
    ExportProvider["ExportProvider<br/>(Service Locator)"]
    CoreApp["Core Application<br/>(MEF Imports)"]
    Extensions["Extensions<br/>(MEF Exports)"]

    Assemblies --> ExportProvider
    ExportProvider --> CoreApp
    ExportProvider --> Extensions
```

This model ties all subsystems and features together, allowing them to communicate via contracts without tight coupling.

Sources: [dnSpy/dnSpy/MainApp/App.xaml.cs:125-195](), [dnSpy/dnSpy/MainApp/App.xaml.cs:56-143]()

---

## Project Layout

The dnSpy source is organized as follows:

| Folder / Project                        | Description                                       |
|---------------------------------------|-------------------------------------------------|
| `dnSpy/`                              | Core application components                       |
| `Extensions/`                         | Extension modules (Debugger, AsmEditor, Analyzer)|
| `Libraries/`                          | Third-party libraries (ICSharpCode.TreeView, etc)|
| `dnSpy.Console`                       | Command-line interface for batch operations      |
| `dnSpy.x86`                          | x86-specific build configurations                 |
| `Extensions/ILSpy.Decompiler`         | Decompiler system based on ILSpy                  |
| `Extensions/dnSpy.Debugger`           | Debugger implementations and runtimes             |
| `Extensions/dnSpy.AsmEditor`           | Assembly editor extension                          |
| `Extensions/dnSpy.Analyzer`            | Analyzer extension                                |
| `Extensions/dnSpy.Scripting.Roslyn`    | Roslyn scripting REPL                             |

The solution `dnSpy.sln` configures multiple projects and dependencies accordingly.

Sources: [dnSpy/dnSpy.sln:1-82](), [dnSpy/dnSpy/dnSpy.csproj:1-114]()

---

## Summary

dnSpy is a powerful and extensible .NET reverse engineering tool integrating:

- Multi-language decompilation based on ILSpy
- Multi-runtime debugging (including .NET Framework, .NET Core, Mono/Unity)
- Rich assembly editing powered by Roslyn and dnlib metadata manipulation
- A metadata-aware hex editor
- Customizable theming and internationalization
- A well-structured MEF-based extension model enabling modular components and third-party plugins

This overview bridges the conceptual understanding of dnSpy with concrete code entities and project structures to facilitate onboarding and deeper technical exploration.

For detailed technical descriptions about subsystems and architecture, see individual wiki pages on:

- [Core Architecture](#2)
- [Decompilation System](#3)
- [Debugger System](#4)
- [Assembly Editor](#5)
- [Hex Editor](#2.2)
- [Extension API and Scripting](#10)

---

### References Summary

| Aspect                    | Example Code Entity or File                                                |
|---------------------------|---------------------------------------------------------------------------|
| Core Application          | `dnSpy.csproj`, `App.xaml.cs`, `AppWindow.cs`                             |
| Decompiler System         | `IDecompiler`, `CSharpDecompiler`, `dnSpy.Decompiler.ILSpy.csproj`        |
| Debugger System           | `DbgManager`, `DbgEngine`, `DbgProcess`, `dnSpy.Debugger` projects         |
| Assembly Editor           | `EditCodeVM`, `ModuleImporter`, `dnSpy.AsmEditor`                         |
| Hex Editor                | `HexEditorFactoryServiceImpl.cs`, `PredefinedHexViewRoles.cs`             |
| MEF Composition           | `App.xaml.cs:InitializeMEF()`, MEF Export/Import attributes                |
| Project Layout            | `dnSpy.sln`, project folders `dnSpy/`, `Extensions/`                      |

Sources: [README.md](), [dnSpy/dnSpy/MainApp/App.xaml.cs](), [dnSpy/dnSpy/MainApp/AppWindow.cs](), [dnSpy/dnSpy.sln]()

---

