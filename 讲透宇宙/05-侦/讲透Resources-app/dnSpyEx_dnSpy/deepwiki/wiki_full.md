# Page: Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extensions/Examples/Example2.Extension/AssemblyChildNodeTabContent.cs](Extensions/Examples/Example2.Extension/AssemblyChildNodeTabContent.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/dnSpy.Decompiler.ILSpy.csproj](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/dnSpy.Decompiler.ILSpy.csproj)
- [Extensions/dnSpy.Analyzer/dnSpy.Analyzer.csproj](Extensions/dnSpy.Analyzer/dnSpy.Analyzer.csproj)
- [Extensions/dnSpy.AsmEditor/Hex/Nodes/HexDocumentTabContent.cs](Extensions/dnSpy.AsmEditor/Hex/Nodes/HexDocumentTabContent.cs)
- [Extensions/dnSpy.AsmEditor/Hex/Nodes/TokenReferenceDocumentTabContentProvider.cs](Extensions/dnSpy.AsmEditor/Hex/Nodes/TokenReferenceDocumentTabContentProvider.cs)
- [Extensions/dnSpy.BamlDecompiler/dnSpy.BamlDecompiler.csproj](Extensions/dnSpy.BamlDecompiler/dnSpy.BamlDecompiler.csproj)
- [Extensions/dnSpy.Scripting.Roslyn/dnSpy.Scripting.Roslyn.csproj](Extensions/dnSpy.Scripting.Roslyn/dnSpy.Scripting.Roslyn.csproj)
- [dnSpy/dnSpy-x86/Program.cs](dnSpy/dnSpy-x86/Program.cs)
- [dnSpy/dnSpy-x86/dnSpy-x86.csproj](dnSpy/dnSpy-x86/dnSpy-x86.csproj)
- [dnSpy/dnSpy.Console/dnSpy.Console.csproj](dnSpy/dnSpy.Console/dnSpy.Console.csproj)
- [dnSpy/dnSpy.Contracts.DnSpy/Command/HexEditorIds.cs](dnSpy/dnSpy.Contracts.DnSpy/Command/HexEditorIds.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/DocumentConstants.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/DocumentConstants.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/DsDocument.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/DsDocument.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/DsDocumentInfo.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/DsDocumentInfo.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/IDsDocument.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/IDsDocument.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/IDsDocumentService.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/IDsDocumentService.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/TList.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/TList.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/AsyncDocumentTabContent.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/AsyncDocumentTabContent.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocViewer/IDocumentViewer.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocViewer/IDocumentViewer.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocViewer/MoveCaretOptions.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocViewer/MoveCaretOptions.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocumentTabContent.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocumentTabContent.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocumentTabReferenceResult.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocumentTabReferenceResult.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/IAsyncShowContext.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/IAsyncShowContext.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/IAsyncShowResult.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/IAsyncShowResult.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/IDocumentTab.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/IDocumentTab.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/IShowContext.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/IShowContext.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Operations/HexEditorOperations.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Operations/HexEditorOperations.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Menus/MenuConstants.cs](dnSpy/dnSpy.Contracts.DnSpy/Menus/MenuConstants.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Metadata/IRuntimeAssemblyResolver.cs](dnSpy/dnSpy.Contracts.DnSpy/Metadata/IRuntimeAssemblyResolver.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/dnSpy.Contracts.DnSpy.csproj](dnSpy/dnSpy.Contracts.DnSpy/dnSpy.Contracts.DnSpy.csproj)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/SimpleXmlParser.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/SimpleXmlParser.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/XmlDoc/XmlDocLoader.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/XmlDoc/XmlDocLoader.cs)
- [dnSpy/dnSpy.Contracts.Logic/Utilities/DotNetPathProvider.cs](dnSpy/dnSpy.Contracts.Logic/Utilities/DotNetPathProvider.cs)
- [dnSpy/dnSpy.Contracts.Logic/Utilities/FrameworkPath.cs](dnSpy/dnSpy.Contracts.Logic/Utilities/FrameworkPath.cs)
- [dnSpy/dnSpy.Contracts.Logic/dnSpy.Contracts.Logic.csproj](dnSpy/dnSpy.Contracts.Logic/dnSpy.Contracts.Logic.csproj)
- [dnSpy/dnSpy.Decompiler/MSBuild/SatelliteAssemblyFinder.cs](dnSpy/dnSpy.Decompiler/MSBuild/SatelliteAssemblyFinder.cs)
- [dnSpy/dnSpy.Decompiler/dnSpy.Decompiler.csproj](dnSpy/dnSpy.Decompiler/dnSpy.Decompiler.csproj)
- [dnSpy/dnSpy/Documents/AssemblyResolver.cs](dnSpy/dnSpy/Documents/AssemblyResolver.cs)
- [dnSpy/dnSpy/Documents/DefaultDsDocumentProvider.cs](dnSpy/dnSpy/Documents/DefaultDsDocumentProvider.cs)
- [dnSpy/dnSpy/Documents/DsDocumentService.cs](dnSpy/dnSpy/Documents/DsDocumentService.cs)
- [dnSpy/dnSpy/Documents/DsDocumentServiceProvider.cs](dnSpy/dnSpy/Documents/DsDocumentServiceProvider.cs)
- [dnSpy/dnSpy/Documents/RuntimeConfigFile.cs](dnSpy/dnSpy/Documents/RuntimeConfigFile.cs)
- [dnSpy/dnSpy/Documents/Tabs/DefaultDocumentList.cs](dnSpy/dnSpy/Documents/Tabs/DefaultDocumentList.cs)
- [dnSpy/dnSpy/Documents/Tabs/DocViewer/DecompileDocumentTabContent.cs](dnSpy/dnSpy/Documents/Tabs/DocViewer/DecompileDocumentTabContent.cs)
- [dnSpy/dnSpy/Documents/Tabs/DocViewer/DocumentViewer.cs](dnSpy/dnSpy/Documents/Tabs/DocViewer/DocumentViewer.cs)
- [dnSpy/dnSpy/Documents/Tabs/NullObjects.cs](dnSpy/dnSpy/Documents/Tabs/NullObjects.cs)
- [dnSpy/dnSpy/Documents/Tabs/TabCommands.cs](dnSpy/dnSpy/Documents/Tabs/TabCommands.cs)
- [dnSpy/dnSpy/Documents/Tabs/TabContentImpl.cs](dnSpy/dnSpy/Documents/Tabs/TabContentImpl.cs)
- [dnSpy/dnSpy/Documents/Tabs/TabHistory.cs](dnSpy/dnSpy/Documents/Tabs/TabHistory.cs)
- [dnSpy/dnSpy/Documents/Tabs/TreeNodeReferenceDocumentTabContentProvider.cs](dnSpy/dnSpy/Documents/Tabs/TreeNodeReferenceDocumentTabContentProvider.cs)
- [dnSpy/dnSpy/Hex/ContextMenuCommands/Commands.cs](dnSpy/dnSpy/Hex/ContextMenuCommands/Commands.cs)
- [dnSpy/dnSpy/Hex/Editor/DefaultHexEditorCommandInfoProvider.cs](dnSpy/dnSpy/Hex/Editor/DefaultHexEditorCommandInfoProvider.cs)
- [dnSpy/dnSpy/Hex/Editor/DefaultHexViewCommandTarget.cs](dnSpy/dnSpy/Hex/Editor/DefaultHexViewCommandTarget.cs)
- [dnSpy/dnSpy/Hex/Operations/HexEditorOperationsFactoryServiceImpl.cs](dnSpy/dnSpy/Hex/Operations/HexEditorOperationsFactoryServiceImpl.cs)
- [dnSpy/dnSpy/Hex/Operations/HexEditorOperationsImpl.cs](dnSpy/dnSpy/Hex/Operations/HexEditorOperationsImpl.cs)
- [dnSpy/dnSpy/MainApp/AboutScreen.cs](dnSpy/dnSpy/MainApp/AboutScreen.cs)
- [dnSpy/dnSpy/Properties/dnSpy.Resources.Designer.cs](dnSpy/dnSpy/Properties/dnSpy.Resources.Designer.cs)
- [dnSpy/dnSpy/Properties/dnSpy.Resources.resx](dnSpy/dnSpy/Properties/dnSpy.Resources.resx)
- [dnSpy/dnSpy/Text/Operations/TextUndoTransaction.cs](dnSpy/dnSpy/Text/Operations/TextUndoTransaction.cs)
- [dnSpy/dnSpy/Themes/wpf.styles.templates.xaml](dnSpy/dnSpy/Themes/wpf.styles.templates.xaml)
- [dnSpy/dnSpy/dnSpy.csproj](dnSpy/dnSpy/dnSpy.csproj)

</details>



The Core Architecture of dnSpy provides the foundation upon which all other functionality is built. This page describes the fundamental components, project structure, composition model, and services that form the backbone of the dnSpy .NET assembly editor, decompiler, and debugger.

## Solution Organization

The dnSpy solution is organized into several logical groups of projects that work together to provide the full functionality of the application. The main application is a WPF-based executable that coordinates various subsystems through shared contracts.

```mermaid
graph TD
    subgraph "Main Entry Points"
        dnSpy["dnSpy.csproj<br>(Main Application)"]
        dnSpyX86["dnSpy-x86.csproj<br>(x86 Entry Point)"]
        dnSpyConsole["dnSpy.Console.csproj<br>(Console Interface)"]
    end

    subgraph "Core Contracts"
        ContractsDnSpy["dnSpy.Contracts.DnSpy.csproj<br>(UI/App Contracts)"]
        ContractsLogic["dnSpy.Contracts.Logic.csproj<br>(Core Logic Contracts)"]
        ContractsDebugger["dnSpy.Contracts.Debugger.csproj<br>(Debugger Contracts)"]
    end

    subgraph "Core Subsystems"
        dnSpyDecompiler["dnSpy.Decompiler.csproj<br>(Core Decompilation)"]
        dnSpyImages["dnSpy.Images.csproj<br>(Image Resources)"]
    end

    subgraph "Extensions (MEF Plugins)"
        Analyzer["dnSpy.Analyzer.csproj"]
        AsmEditor["dnSpy.AsmEditor.csproj"]
        BamlDecompiler["dnSpy.BamlDecompiler.csproj"]
    end

    dnSpy --> ContractsDnSpy
    dnSpy --> ContractsLogic
    dnSpy --> dnSpyDecompiler
    dnSpy --> dnSpyImages
    dnSpyX86 --> dnSpy
    dnSpyConsole --> ContractsLogic
    dnSpyConsole --> dnSpyDecompiler

    ContractsDnSpy --> ContractsLogic
    
    Analyzer --> ContractsDnSpy
    AsmEditor --> ContractsDnSpy
    BamlDecompiler --> dnSpyDecompiler
```

Sources: [dnSpy/dnSpy/dnSpy.csproj:57-68](), [dnSpy/dnSpy-x86/dnSpy-x86.csproj:48-49](), [dnSpy/dnSpy.Console/dnSpy.Console.csproj:59-61](), [dnSpy/dnSpy.Contracts.DnSpy/dnSpy.Contracts.DnSpy.csproj:20-21]()

## Framework and Platform Support

dnSpy targets modern .NET versions and the legacy .NET Framework. The build system uses `DnSpyCommon.props` to centralize configuration across all projects [dnSpy/dnSpy/dnSpy.csproj:3-3]().

| Target Framework | Description |
|-----------------|-------------|
| .NET Framework 4.8 | Legacy support and GAC integration [dnSpy/dnSpy/dnSpy.csproj:98-102]() |
| .NET 8.0-windows | Modern runtime performance and features |

The application provides specialized entry points for different architectures to ensure the debugger can attach to any process. `dnSpy-x86.exe` is specifically configured for 32-bit operations [dnSpy/dnSpy-x86/dnSpy-x86.csproj:17-24]().

Sources: [dnSpy/dnSpy/dnSpy.csproj:1-26](), [dnSpy/dnSpy-x86/dnSpy-x86.csproj:1-27](), [dnSpy/dnSpy.Console/dnSpy.Console.csproj:11-28]()

## Composition Model (MEF)

dnSpy uses the Managed Extensibility Framework (MEF) for component discovery and dependency injection. This allows the core to remain lean while features like the debugger or hex editor are loaded as extensions. The system utilizes `Microsoft.VisualStudio.Composition` for high-performance composition [dnSpy/dnSpy/dnSpy.csproj:106-106]().

Key components like `DsDocumentService` are exported via MEF to be consumed by other subsystems [dnSpy/dnSpy/Documents/DsDocumentService.cs:33-34]().

```mermaid
graph TD
    subgraph "MEF Container"
        DsDocService["DsDocumentService<br>[Export(IDsDocumentService)]"]
        DocProviders["IDsDocumentProvider[]<br>[ImportMany]"]
        RuntimeResolvers["IRuntimeAssemblyResolver[]<br>[ImportMany]"]
    end

    DsDocService -- "Imports" --> DocProviders
    DsDocService -- "Imports" --> RuntimeResolvers
    
    OtherServices["Other Extensions"] -- "Import" --> DsDocService
```

Sources: [dnSpy/dnSpy/Documents/DsDocumentService.cs:33-117](), [dnSpy/dnSpy.Contracts.DnSpy/dnSpy.Contracts.DnSpy.csproj:40-42]()

## Document and Metadata Management

The core of dnSpy's data model revolves around assemblies and modules. The `IDsDocumentService` manages the collection of loaded files [dnSpy/dnSpy/Documents/DsDocumentService.cs:34-34]().

- **Assembly Resolution**: The `AssemblyResolver` handles locating referenced assemblies, supporting .NET Framework, .NET Core, and Unity [dnSpy/dnSpy/Documents/AssemblyResolver.cs:33-58]().
- **Document Management**: `DsDocumentService` maintains a list of `IDsDocument` objects and provides methods to add, remove, or find documents by their metadata [dnSpy/dnSpy/Documents/DsDocumentService.cs:110-189]().

Sources: [dnSpy/dnSpy/Documents/DsDocumentService.cs:33-195](), [dnSpy/dnSpy/Documents/AssemblyResolver.cs:33-120]()

## UI and Tab System

The user interface is built on WPF and features a flexible document/tab system.
- **Tab Content**: Different types of content (Decompiled code, Hex views) are represented by `DocumentTabContent` [dnSpy/dnSpy/Documents/Tabs/DocViewer/DecompileDocumentTabContent.cs:25-25]().
- **Document Viewer**: The `DocumentViewer` component hosts the actual editor (Text or Hex) and manages the lifecycle of the displayed content [dnSpy/dnSpy/Documents/Tabs/DocViewer/DocumentViewer.cs:25-25]().

For details on the UI structure and components, see [UI and Components](#2.1).

Sources: [dnSpy/dnSpy/Themes/wpf.styles.templates.xaml:1-125](), [dnSpy/dnSpy.Contracts.DnSpy/Menus/MenuConstants.cs:109-125]()

## Hex and Text Editors

dnSpy integrates a powerful hexadecimal editor and a Roslyn-powered text editor.
- **Hex Editor**: Provides low-level binary editing with PE/Metadata structure awareness. It uses `HexBuffer` as its underlying data source [dnSpy/dnSpy/Hex/Operations/HexEditorOperationsImpl.cs:40-78]().
- **Text Editor**: Uses the WPF text editor infrastructure for decompiled code display, supporting syntax highlighting and IntelliSense.

For details on binary editing, see [Hex Editor](#2.2).

Sources: [dnSpy/dnSpy/Hex/Operations/HexEditorOperationsImpl.cs:40-158](), [dnSpy/dnSpy.Contracts.DnSpy/Command/HexEditorIds.cs:32-35]()

## Settings Infrastructure

Settings are managed through specialized service interfaces defined in the contracts assemblies. Components can import their specific settings (e.g., `IDsDocumentServiceSettings`) to react to user configuration changes [dnSpy/dnSpy/Documents/DsDocumentService.cs:106-117]().

Sources: [dnSpy/dnSpy/Documents/DsDocumentService.cs:106-117](), [dnSpy/dnSpy/Themes/wpf.styles.templates.xaml:7-25]()

---

# Page: UI and Components

# UI and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extensions/dnSpy.Analyzer/AnalyzerSettings.cs](Extensions/dnSpy.Analyzer/AnalyzerSettings.cs)
- [Extensions/dnSpy.Analyzer/AnalyzerTreeNodeDataContext.cs](Extensions/dnSpy.Analyzer/AnalyzerTreeNodeDataContext.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/AnalyzerTreeNodeData.cs](Extensions/dnSpy.Analyzer/TreeNodes/AnalyzerTreeNodeData.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/AsyncFetchChildrenHelper.cs](Extensions/dnSpy.Analyzer/TreeNodes/AsyncFetchChildrenHelper.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/IAnalyzerTreeNodeDataContext.cs](Extensions/dnSpy.Analyzer/TreeNodes/IAnalyzerTreeNodeDataContext.cs)
- [Extensions/dnSpy.AsmEditor/Resources/ResourceCommands.cs](Extensions/dnSpy.AsmEditor/Resources/ResourceCommands.cs)
- [Extensions/dnSpy.AsmEditor/Resources/ResourceElementVM.cs](Extensions/dnSpy.AsmEditor/Resources/ResourceElementVM.cs)
- [Extensions/dnSpy.AsmEditor/Resources/UserTypeVM.cs](Extensions/dnSpy.AsmEditor/Resources/UserTypeVM.cs)
- [Extensions/dnSpy.BamlDecompiler/BamlSettings.cs](Extensions/dnSpy.BamlDecompiler/BamlSettings.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/TextEditor/BreakpointMarker.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/TextEditor/BreakpointMarker.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/TextEditor/TextViewBreakpointService.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/TextEditor/TextViewBreakpointService.cs)
- [Extensions/dnSpy.Scripting.Roslyn/Common/ScriptControlVM.cs](Extensions/dnSpy.Scripting.Roslyn/Common/ScriptControlVM.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Intellisense/QuickInfo/InformationQuickInfoContentVM.cs](dnSpy/Roslyn/dnSpy.Roslyn/Intellisense/QuickInfo/InformationQuickInfoContentVM.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Intellisense/QuickInfo/QuickInfoContentCreator.cs](dnSpy/Roslyn/dnSpy.Roslyn/Intellisense/QuickInfo/QuickInfoContentCreator.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Text/Classification/ITaggedTextElementProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn/Text/Classification/ITaggedTextElementProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Text/Classification/TaggedTextElementProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn/Text/Classification/TaggedTextElementProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Text/Classification/TaggedTextElementProviderService.cs](dnSpy/Roslyn/dnSpy.Roslyn/Text/Classification/TaggedTextElementProviderService.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Command/TextEditorIds.cs](dnSpy/dnSpy.Contracts.DnSpy/Command/TextEditorIds.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Command/TextReferenceIds.cs](dnSpy/dnSpy.Contracts.DnSpy/Command/TextReferenceIds.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Controls/FastTextBlock.cs](dnSpy/dnSpy.Contracts.DnSpy/Controls/FastTextBlock.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Controls/IZoomable.cs](dnSpy/dnSpy.Contracts.DnSpy/Controls/IZoomable.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Controls/MetroWindow.cs](dnSpy/dnSpy.Contracts.DnSpy/Controls/MetroWindow.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocViewer/DocumentViewerContentDataIds.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocViewer/DocumentViewerContentDataIds.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocViewer/DocumentViewerListenerConstants.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocViewer/DocumentViewerListenerConstants.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/TreeView/DocumentFilterType.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/TreeView/DocumentFilterType.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/TreeView/DocumentTreeNodeData.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/TreeView/DocumentTreeNodeData.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/TreeView/IDocumentTreeNodeDataContext.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/TreeView/IDocumentTreeNodeDataContext.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/TreeView/IDocumentTreeViewSettings.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/TreeView/IDocumentTreeViewSettings.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/TreeView/Resources/SerializationUtilities.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/TreeView/Resources/SerializationUtilities.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/TreeView/Resources/SerializedImageListStreamerUtilities.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/TreeView/Resources/SerializedImageListStreamerUtilities.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/TreeView/Resources/SerializedImageUtilities.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/TreeView/Resources/SerializedImageUtilities.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/TreeView/Resources/SerializedResourceElementNode.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/TreeView/Resources/SerializedResourceElementNode.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/HexIntraTextAdornmentTag.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/HexIntraTextAdornmentTag.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/WpfHexView.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/WpfHexView.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Language/Intellisense/Classification/CompletionClassifierContext.cs](dnSpy/dnSpy.Contracts.DnSpy/Language/Intellisense/Classification/CompletionClassifierContext.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Language/Intellisense/Classification/CompletionDisplayTextClassifierContext.cs](dnSpy/dnSpy.Contracts.DnSpy/Language/Intellisense/Classification/CompletionDisplayTextClassifierContext.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Language/Intellisense/DsCompletion.cs](dnSpy/dnSpy.Contracts.DnSpy/Language/Intellisense/DsCompletion.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Language/Intellisense/DsCompletionIcon.cs](dnSpy/dnSpy.Contracts.DnSpy/Language/Intellisense/DsCompletionIcon.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Language/Intellisense/DsCompletionSet.cs](dnSpy/dnSpy.Contracts.DnSpy/Language/Intellisense/DsCompletionSet.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Language/Intellisense/DsIntellisenseFilter.cs](dnSpy/dnSpy.Contracts.DnSpy/Language/Intellisense/DsIntellisenseFilter.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/MVVM/PickFilename.cs](dnSpy/dnSpy.Contracts.DnSpy/MVVM/PickFilename.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/MVVM/PickSaveFilename.cs](dnSpy/dnSpy.Contracts.DnSpy/MVVM/PickSaveFilename.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Search/BodyResult.cs](dnSpy/dnSpy.Contracts.DnSpy/Search/BodyResult.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Search/IDocumentSearcher.cs](dnSpy/dnSpy.Contracts.DnSpy/Search/IDocumentSearcher.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Search/IDocumentSearcherProvider.cs](dnSpy/dnSpy.Contracts.DnSpy/Search/IDocumentSearcherProvider.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Search/ISearchComparer.cs](dnSpy/dnSpy.Contracts.DnSpy/Search/ISearchComparer.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Search/ISearchResult.cs](dnSpy/dnSpy.Contracts.DnSpy/Search/ISearchResult.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Search/NamespaceRef.cs](dnSpy/dnSpy.Contracts.DnSpy/Search/NamespaceRef.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Search/NamespaceSearchResult.cs](dnSpy/dnSpy.Contracts.DnSpy/Search/NamespaceSearchResult.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Search/SearchComparers.cs](dnSpy/dnSpy.Contracts.DnSpy/Search/SearchComparers.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Search/SearchResultEventArgs.cs](dnSpy/dnSpy.Contracts.DnSpy/Search/SearchResultEventArgs.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Search/SearchTypeInfo.cs](dnSpy/dnSpy.Contracts.DnSpy/Search/SearchTypeInfo.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Settings/Dialog/AppSettingsConstants.cs](dnSpy/dnSpy.Contracts.DnSpy/Settings/Dialog/AppSettingsConstants.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Settings/Dialog/AppSettingsPage.cs](dnSpy/dnSpy.Contracts.DnSpy/Settings/Dialog/AppSettingsPage.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Classification/ITextElementProvider.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Classification/ITextElementProvider.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Classification/TextBlockFactory.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Classification/TextBlockFactory.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Classification/TextElementFlags.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Classification/TextElementFlags.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/ColorAndText.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/ColorAndText.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/BlockStructureData.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/BlockStructureData.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/IBlockStructureService.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/IBlockStructureService.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/IBlockStructureServiceDataProvider.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/IBlockStructureServiceDataProvider.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/IBlockStructureServiceProvider.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/IBlockStructureServiceProvider.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/IDsWpfTextView.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/IDsWpfTextView.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/IGlyphTextMarkerHandler.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/IGlyphTextMarkerHandler.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/IGlyphTextMarkerMouseProcessor.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/IGlyphTextMarkerMouseProcessor.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/IGlyphTextMarkerService.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/IGlyphTextMarkerService.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/IMarginContextMenuHandler.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/IMarginContextMenuHandler.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/IMarginContextMenuHandlerProviderService.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/IMarginContextMenuHandlerProviderService.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/IReplCommandInput.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/IReplCommandInput.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/MarginNameAttribute.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/MarginNameAttribute.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/PredefinedDsAdornmentLayers.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/PredefinedDsAdornmentLayers.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/ReplEditorOptions.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/ReplEditorOptions.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/SpanDataCollection.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/SpanDataCollection.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/StringBuilderTextColorOutput.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/StringBuilderTextColorOutput.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/TreeView/Text/TreeViewNodeClassifierContext.cs](dnSpy/dnSpy.Contracts.DnSpy/TreeView/Text/TreeViewNodeClassifierContext.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/IDecompilerOutput.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/IDecompilerOutput.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/PredefinedCustomDataIds.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/PredefinedCustomDataIds.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/StringBuilderDecompilerOutput.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/StringBuilderDecompilerOutput.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/TextColorWriterToDecompilerOutput.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/TextColorWriterToDecompilerOutput.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/TextWriterDecompilerOutput.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/TextWriterDecompilerOutput.cs)
- [dnSpy/dnSpy.Contracts.Logic/Text/Indenter.cs](dnSpy/dnSpy.Contracts.Logic/Text/Indenter.cs)
- [dnSpy/dnSpy/BackgroundImage/Dialog/AppSettingsPageImpl.cs](dnSpy/dnSpy/BackgroundImage/Dialog/AppSettingsPageImpl.cs)
- [dnSpy/dnSpy/Commands/RegisteredCommandElement.cs](dnSpy/dnSpy/Commands/RegisteredCommandElement.cs)
- [dnSpy/dnSpy/Controls/TextElementFactory.cs](dnSpy/dnSpy/Controls/TextElementFactory.cs)
- [dnSpy/dnSpy/Documents/DsDocumentLoader.cs](dnSpy/dnSpy/Documents/DsDocumentLoader.cs)
- [dnSpy/dnSpy/Documents/Tabs/Commands.cs](dnSpy/dnSpy/Documents/Tabs/Commands.cs)
- [dnSpy/dnSpy/Documents/Tabs/Dialogs/OpenDocumentsHelper.cs](dnSpy/dnSpy/Documents/Tabs/Dialogs/OpenDocumentsHelper.cs)
- [dnSpy/dnSpy/Documents/Tabs/Dialogs/OpenFromGAC.cs](dnSpy/dnSpy/Documents/Tabs/Dialogs/OpenFromGAC.cs)
- [dnSpy/dnSpy/Documents/Tabs/DocViewer/DocumentViewerOutput.cs](dnSpy/dnSpy/Documents/Tabs/DocViewer/DocumentViewerOutput.cs)
- [dnSpy/dnSpy/Documents/Tabs/DocViewer/DocumentViewerUIElementService.cs](dnSpy/dnSpy/Documents/Tabs/DocViewer/DocumentViewerUIElementService.cs)
- [dnSpy/dnSpy/Documents/Tabs/DocViewer/ToolTips/CodeToolTipProvider.cs](dnSpy/dnSpy/Documents/Tabs/DocViewer/ToolTips/CodeToolTipProvider.cs)
- [dnSpy/dnSpy/Documents/Tabs/DocViewer/ToolTips/CodeToolTipWriter.cs](dnSpy/dnSpy/Documents/Tabs/DocViewer/ToolTips/CodeToolTipWriter.cs)
- [dnSpy/dnSpy/Documents/Tabs/DocViewer/ToolTips/DocumentViewerToolTipService.cs](dnSpy/dnSpy/Documents/Tabs/DocViewer/ToolTips/DocumentViewerToolTipService.cs)
- [dnSpy/dnSpy/Documents/Tabs/DocViewer/ToolTips/ToolTipProviderContext.cs](dnSpy/dnSpy/Documents/Tabs/DocViewer/ToolTips/ToolTipProviderContext.cs)
- [dnSpy/dnSpy/Documents/Tabs/DocViewer/XmlDocumentWriter.cs](dnSpy/dnSpy/Documents/Tabs/DocViewer/XmlDocumentWriter.cs)
- [dnSpy/dnSpy/Documents/Tabs/DocViewer/XmlParser.DocumentViewerToolTipProvider.cs](dnSpy/dnSpy/Documents/Tabs/DocViewer/XmlParser.DocumentViewerToolTipProvider.cs)
- [dnSpy/dnSpy/Documents/Tabs/DocViewer/XmlParser.cs](dnSpy/dnSpy/Documents/Tabs/DocViewer/XmlParser.cs)
- [dnSpy/dnSpy/Documents/Tabs/SaveCommands.cs](dnSpy/dnSpy/Documents/Tabs/SaveCommands.cs)
- [dnSpy/dnSpy/Documents/Tabs/Settings/AssemblyExplorerAppSettingsPage.cs](dnSpy/dnSpy/Documents/Tabs/Settings/AssemblyExplorerAppSettingsPage.cs)
- [dnSpy/dnSpy/Documents/TreeView/AssemblyExplorerMostRecentlyUsedList.cs](dnSpy/dnSpy/Documents/TreeView/AssemblyExplorerMostRecentlyUsedList.cs)
- [dnSpy/dnSpy/Documents/TreeView/DocumentTreeNodeDataContext.cs](dnSpy/dnSpy/Documents/TreeView/DocumentTreeNodeDataContext.cs)
- [dnSpy/dnSpy/Documents/TreeView/DocumentTreeView.cs](dnSpy/dnSpy/Documents/TreeView/DocumentTreeView.cs)
- [dnSpy/dnSpy/Documents/TreeView/DocumentTreeViewProvider.cs](dnSpy/dnSpy/Documents/TreeView/DocumentTreeViewProvider.cs)
- [dnSpy/dnSpy/Documents/TreeView/DocumentTreeViewSettings.cs](dnSpy/dnSpy/Documents/TreeView/DocumentTreeViewSettings.cs)
- [dnSpy/dnSpy/Documents/TreeView/Resources/SerializedImageResourceElementNode.cs](dnSpy/dnSpy/Documents/TreeView/Resources/SerializedImageResourceElementNode.cs)
- [dnSpy/dnSpy/Hex/Editor/HexIntraTextAdornmentService.cs](dnSpy/dnSpy/Hex/Editor/HexIntraTextAdornmentService.cs)
- [dnSpy/dnSpy/Hex/Editor/Search/HexViewSearchService.cs](dnSpy/dnSpy/Hex/Editor/Search/HexViewSearchService.cs)
- [dnSpy/dnSpy/Hex/Editor/Search/SearchControl.xaml](dnSpy/dnSpy/Hex/Editor/Search/SearchControl.xaml)
- [dnSpy/dnSpy/Hex/Editor/WpfHexViewImpl.MouseScrollHelper.cs](dnSpy/dnSpy/Hex/Editor/WpfHexViewImpl.MouseScrollHelper.cs)
- [dnSpy/dnSpy/Language/Intellisense/CompletionPresenter.cs](dnSpy/dnSpy/Language/Intellisense/CompletionPresenter.cs)
- [dnSpy/dnSpy/Language/Intellisense/CompletionPresenterControl.xaml](dnSpy/dnSpy/Language/Intellisense/CompletionPresenterControl.xaml)
- [dnSpy/dnSpy/Language/Intellisense/CompletionSession.cs](dnSpy/dnSpy/Language/Intellisense/CompletionSession.cs)
- [dnSpy/dnSpy/Language/Intellisense/CompletionSessionCommandTargetFilter.cs](dnSpy/dnSpy/Language/Intellisense/CompletionSessionCommandTargetFilter.cs)
- [dnSpy/dnSpy/Language/Intellisense/CompletionTextElementProvider.cs](dnSpy/dnSpy/Language/Intellisense/CompletionTextElementProvider.cs)
- [dnSpy/dnSpy/Language/Intellisense/CompletionTextElementProviderService.cs](dnSpy/dnSpy/Language/Intellisense/CompletionTextElementProviderService.cs)
- [dnSpy/dnSpy/Language/Intellisense/FilterToolTipConverter.cs](dnSpy/dnSpy/Language/Intellisense/FilterToolTipConverter.cs)
- [dnSpy/dnSpy/Language/Intellisense/FilterVM.cs](dnSpy/dnSpy/Language/Intellisense/FilterVM.cs)
- [dnSpy/dnSpy/Language/Intellisense/IntellisenseSessionStack.CommandTargetFilter.cs](dnSpy/dnSpy/Language/Intellisense/IntellisenseSessionStack.CommandTargetFilter.cs)
- [dnSpy/dnSpy/Language/Intellisense/PresenterMouseProcessor.cs](dnSpy/dnSpy/Language/Intellisense/PresenterMouseProcessor.cs)
- [dnSpy/dnSpy/Language/Intellisense/SignatureHelpPresenter.cs](dnSpy/dnSpy/Language/Intellisense/SignatureHelpPresenter.cs)
- [dnSpy/dnSpy/Language/Intellisense/SignatureHelpPresenterProvider.cs](dnSpy/dnSpy/Language/Intellisense/SignatureHelpPresenterProvider.cs)
- [dnSpy/dnSpy/Language/Intellisense/WpfUtils.cs](dnSpy/dnSpy/Language/Intellisense/WpfUtils.cs)
- [dnSpy/dnSpy/MainApp/MainWindow.xaml.cs](dnSpy/dnSpy/MainApp/MainWindow.xaml.cs)
- [dnSpy/dnSpy/MainApp/SavedWindowState.cs](dnSpy/dnSpy/MainApp/SavedWindowState.cs)
- [dnSpy/dnSpy/MainApp/Settings/GeneralAppSettingsPage.cs](dnSpy/dnSpy/MainApp/Settings/GeneralAppSettingsPage.cs)
- [dnSpy/dnSpy/Search/FilterSearcher.cs](dnSpy/dnSpy/Search/FilterSearcher.cs)
- [dnSpy/dnSpy/Search/SearchResult.cs](dnSpy/dnSpy/Search/SearchResult.cs)
- [dnSpy/dnSpy/Settings/Dialog/AppSettingsDlg.xaml](dnSpy/dnSpy/Settings/Dialog/AppSettingsDlg.xaml)
- [dnSpy/dnSpy/Settings/Dialog/AppSettingsPageVM.cs](dnSpy/dnSpy/Settings/Dialog/AppSettingsPageVM.cs)
- [dnSpy/dnSpy/Settings/Dialog/AppSettingsService.cs](dnSpy/dnSpy/Settings/Dialog/AppSettingsService.cs)
- [dnSpy/dnSpy/Settings/Dialog/ContentConverterPresenter.cs](dnSpy/dnSpy/Settings/Dialog/ContentConverterPresenter.cs)
- [dnSpy/dnSpy/Settings/Dialog/IContentConverter.cs](dnSpy/dnSpy/Settings/Dialog/IContentConverter.cs)
- [dnSpy/dnSpy/Settings/Dialog/PageContext.cs](dnSpy/dnSpy/Settings/Dialog/PageContext.cs)
- [dnSpy/dnSpy/Settings/Dialog/SearchMatcher.cs](dnSpy/dnSpy/Settings/Dialog/SearchMatcher.cs)
- [dnSpy/dnSpy/Settings/Dialog/ShowAppSettingsDialog.cs](dnSpy/dnSpy/Settings/Dialog/ShowAppSettingsDialog.cs)
- [dnSpy/dnSpy/Text/CachedColorsListTagger.cs](dnSpy/dnSpy/Text/CachedColorsListTagger.cs)
- [dnSpy/dnSpy/Text/Classification/TextElementProvider.cs](dnSpy/dnSpy/Text/Classification/TextElementProvider.cs)
- [dnSpy/dnSpy/Text/Editor/BottomRightCornerMargin.cs](dnSpy/dnSpy/Text/Editor/BottomRightCornerMargin.cs)
- [dnSpy/dnSpy/Text/Editor/CodeEditor.cs](dnSpy/dnSpy/Text/Editor/CodeEditor.cs)
- [dnSpy/dnSpy/Text/Editor/CurrentLineHighlighter.cs](dnSpy/dnSpy/Text/Editor/CurrentLineHighlighter.cs)
- [dnSpy/dnSpy/Text/Editor/DefaultTextEditorCommandInfoProvider.cs](dnSpy/dnSpy/Text/Editor/DefaultTextEditorCommandInfoProvider.cs)
- [dnSpy/dnSpy/Text/Editor/DefaultTextViewCommandTarget.cs](dnSpy/dnSpy/Text/Editor/DefaultTextViewCommandTarget.cs)
- [dnSpy/dnSpy/Text/Editor/DefaultTextViewEditorOptionDefinitions.cs](dnSpy/dnSpy/Text/Editor/DefaultTextViewEditorOptionDefinitions.cs)
- [dnSpy/dnSpy/Text/Editor/DefaultTextViewMouseProcessor.cs](dnSpy/dnSpy/Text/Editor/DefaultTextViewMouseProcessor.cs)
- [dnSpy/dnSpy/Text/Editor/GlyphMargin.cs](dnSpy/dnSpy/Text/Editor/GlyphMargin.cs)
- [dnSpy/dnSpy/Text/Editor/GlyphTextMarkerService.cs](dnSpy/dnSpy/Text/Editor/GlyphTextMarkerService.cs)
- [dnSpy/dnSpy/Text/Editor/GlyphTextMarkerServiceMouseProcessor.cs](dnSpy/dnSpy/Text/Editor/GlyphTextMarkerServiceMouseProcessor.cs)
- [dnSpy/dnSpy/Text/Editor/GlyphTextViewMarkerService.cs](dnSpy/dnSpy/Text/Editor/GlyphTextViewMarkerService.cs)
- [dnSpy/dnSpy/Text/Editor/GoToCommand.cs](dnSpy/dnSpy/Text/Editor/GoToCommand.cs)
- [dnSpy/dnSpy/Text/Editor/HorizontalScrollBarContainerMargin.cs](dnSpy/dnSpy/Text/Editor/HorizontalScrollBarContainerMargin.cs)
- [dnSpy/dnSpy/Text/Editor/HorizontalScrollBarMargin.cs](dnSpy/dnSpy/Text/Editor/HorizontalScrollBarMargin.cs)
- [dnSpy/dnSpy/Text/Editor/IGlyphTextMarkerServiceImpl.cs](dnSpy/dnSpy/Text/Editor/IGlyphTextMarkerServiceImpl.cs)
- [dnSpy/dnSpy/Text/Editor/IntraTextAdornmentService.cs](dnSpy/dnSpy/Text/Editor/IntraTextAdornmentService.cs)
- [dnSpy/dnSpy/Text/Editor/LineNumberMargin.cs](dnSpy/dnSpy/Text/Editor/LineNumberMargin.cs)
- [dnSpy/dnSpy/Text/Editor/LineSeparatorService.cs](dnSpy/dnSpy/Text/Editor/LineSeparatorService.cs)
- [dnSpy/dnSpy/Text/Editor/LogEditor.cs](dnSpy/dnSpy/Text/Editor/LogEditor.cs)
- [dnSpy/dnSpy/Text/Editor/MarginContextMenuService.cs](dnSpy/dnSpy/Text/Editor/MarginContextMenuService.cs)
- [dnSpy/dnSpy/Text/Editor/MarkerHelper.cs](dnSpy/dnSpy/Text/Editor/MarkerHelper.cs)
- [dnSpy/dnSpy/Text/Editor/ReplCommandTargetFilter.cs](dnSpy/dnSpy/Text/Editor/ReplCommandTargetFilter.cs)
- [dnSpy/dnSpy/Text/Editor/ReplEditor.cs](dnSpy/dnSpy/Text/Editor/ReplEditor.cs)
- [dnSpy/dnSpy/Text/Editor/ScrollMap.cs](dnSpy/dnSpy/Text/Editor/ScrollMap.cs)
- [dnSpy/dnSpy/Text/Editor/ScrollMapFactoryService.cs](dnSpy/dnSpy/Text/Editor/ScrollMapFactoryService.cs)
- [dnSpy/dnSpy/Text/Editor/Search/CommandTargetFilterProvider.cs](dnSpy/dnSpy/Text/Editor/Search/CommandTargetFilterProvider.cs)
- [dnSpy/dnSpy/Text/Editor/Search/SearchControl.xaml](dnSpy/dnSpy/Text/Editor/Search/SearchControl.xaml)
- [dnSpy/dnSpy/Text/Editor/Search/SearchService.cs](dnSpy/dnSpy/Text/Editor/Search/SearchService.cs)
- [dnSpy/dnSpy/Text/Editor/Search/SearchServiceProvider.cs](dnSpy/dnSpy/Text/Editor/Search/SearchServiceProvider.cs)
- [dnSpy/dnSpy/Text/Editor/Search/SearchSettings.cs](dnSpy/dnSpy/Text/Editor/Search/SearchSettings.cs)
- [dnSpy/dnSpy/Text/Editor/SpacerMargin.cs](dnSpy/dnSpy/Text/Editor/SpacerMargin.cs)
- [dnSpy/dnSpy/Text/Editor/SystemTextCaret.cs](dnSpy/dnSpy/Text/Editor/SystemTextCaret.cs)
- [dnSpy/dnSpy/Text/Editor/TextCaret.cs](dnSpy/dnSpy/Text/Editor/TextCaret.cs)
- [dnSpy/dnSpy/Text/Editor/TextCaretLayer.cs](dnSpy/dnSpy/Text/Editor/TextCaretLayer.cs)
- [dnSpy/dnSpy/Text/Editor/TextEditorFactoryService.cs](dnSpy/dnSpy/Text/Editor/TextEditorFactoryService.cs)
- [dnSpy/dnSpy/Text/Editor/TextMarkerService.cs](dnSpy/dnSpy/Text/Editor/TextMarkerService.cs)
- [dnSpy/dnSpy/Text/Editor/TextReferenceCommandInfoProvider.cs](dnSpy/dnSpy/Text/Editor/TextReferenceCommandInfoProvider.cs)
- [dnSpy/dnSpy/Text/Editor/TextSelection.cs](dnSpy/dnSpy/Text/Editor/TextSelection.cs)
- [dnSpy/dnSpy/Text/Editor/TextSelectionLayer.cs](dnSpy/dnSpy/Text/Editor/TextSelectionLayer.cs)
- [dnSpy/dnSpy/Text/Editor/VerticalScrollBarMargin.cs](dnSpy/dnSpy/Text/Editor/VerticalScrollBarMargin.cs)
- [dnSpy/dnSpy/Text/Editor/ViewScroller.cs](dnSpy/dnSpy/Text/Editor/ViewScroller.cs)
- [dnSpy/dnSpy/Text/Editor/WpfTextView.LayoutHelper.cs](dnSpy/dnSpy/Text/Editor/WpfTextView.LayoutHelper.cs)
- [dnSpy/dnSpy/Text/Editor/WpfTextView.MouseScrollHelper.cs](dnSpy/dnSpy/Text/Editor/WpfTextView.MouseScrollHelper.cs)
- [dnSpy/dnSpy/Text/Editor/WpfTextView.cs](dnSpy/dnSpy/Text/Editor/WpfTextView.cs)
- [dnSpy/dnSpy/Text/Editor/WpfTextViewConstants.cs](dnSpy/dnSpy/Text/Editor/WpfTextViewConstants.cs)
- [dnSpy/dnSpy/Text/Editor/WpfTextViewHost.cs](dnSpy/dnSpy/Text/Editor/WpfTextViewHost.cs)
- [dnSpy/dnSpy/Text/Editor/WpfTextViewLineCollection.cs](dnSpy/dnSpy/Text/Editor/WpfTextViewLineCollection.cs)
- [dnSpy/dnSpy/Text/Editor/ZoomControlMargin.cs](dnSpy/dnSpy/Text/Editor/ZoomControlMargin.cs)
- [dnSpy/dnSpy/Text/Formatting/PhysicalLine.cs](dnSpy/dnSpy/Text/Formatting/PhysicalLine.cs)
- [dnSpy/dnSpy/Text/Formatting/WpfTextViewLine.cs](dnSpy/dnSpy/Text/Formatting/WpfTextViewLine.cs)
- [dnSpy/dnSpy/Text/Tagging/Xml/TaggerClassificationTypes.cs](dnSpy/dnSpy/Text/Tagging/Xml/TaggerClassificationTypes.cs)
- [dnSpy/dnSpy/Text/Tagging/Xml/XamlAttributeValueClassifier.cs](dnSpy/dnSpy/Text/Tagging/Xml/XamlAttributeValueClassifier.cs)
- [dnSpy/dnSpy/Text/Tagging/Xml/XamlTagger.cs](dnSpy/dnSpy/Text/Tagging/Xml/XamlTagger.cs)
- [dnSpy/dnSpy/Text/Tagging/Xml/XamlTaggerClassificationTypes.cs](dnSpy/dnSpy/Text/Tagging/Xml/XamlTaggerClassificationTypes.cs)
- [dnSpy/dnSpy/Text/Tagging/Xml/XmlClassifier.cs](dnSpy/dnSpy/Text/Tagging/Xml/XmlClassifier.cs)
- [dnSpy/dnSpy/Text/Tagging/Xml/XmlTaggerBase.cs](dnSpy/dnSpy/Text/Tagging/Xml/XmlTaggerBase.cs)
- [dnSpy/dnSpy/Text/Tagging/Xml/XmlTaggerClassificationTypes.cs](dnSpy/dnSpy/Text/Tagging/Xml/XmlTaggerClassificationTypes.cs)
- [dnSpy/dnSpy/TreeView/Text/TreeViewNodeTextElementProvider.cs](dnSpy/dnSpy/TreeView/Text/TreeViewNodeTextElementProvider.cs)

</details>



This page describes the user interface architecture and main UI components of dnSpy. It covers the structure of the application's UI framework, including the main window, Assembly Explorer tree view, document tabs, search, settings dialog, theming, and the WPF-based text editor infrastructure.

These components form the core of dnSpy's front-end, providing a flexible, extensible, and themeable environment for browsing, editing, and debugging .NET assemblies.

For information about the Hex Editor specifically, see [Hex Editor](#2.2).

---

## 1. Main Application UI Structure

dnSpy's UI is implemented using Windows Presentation Foundation (WPF) and is designed around modular and extensible components. The main window includes a menu bar, toolbar, a tabbed document area, dockable tool windows, and a status bar.

### MainWindow Overview

The main window hosts:

- **Main Menu & Toolbar**: Provide access to commands.
- **Document Area**: Hosts document tabs showing opened assembly files, code editors, hex views, or resource viewers.
- **Tool Windows**: Dockable panels such as Assembly Explorer, Search results, Output window, and Bookmarks.
- **Status Bar**: Displays general status information.

```mermaid
graph TD
    subgraph "dnSpy Main Window"
        MainMenu["Main Menu"]
        ToolBar["Toolbar"]
        TabGroups["Document Tab Groups"]
        DocumentTabs["Document Tabs"]
        DocumentContent["Document Content (e.g. Code, Hex)"]

        subgraph ToolWindows
            AssemblyExplorer["Assembly Explorer"]
            SearchResults["Search Results"]
            OutputPane["Output Window"]
            BookmarkPane["Bookmark Window"]
        end

        StatusBar["Status Bar"]
    end

    MainMenu --> ToolBar
    ToolBar --> TabGroups
    TabGroups --> DocumentTabs
    DocumentTabs --> DocumentContent

    ToolWindows --> AssemblyExplorer
    ToolWindows --> SearchResults
    ToolWindows --> OutputPane
    ToolWindows --> BookmarkPane
```

**Data Flow:** User commands via menu/toolbar interact with services managing documents, treeviews, and editors. Document tabs display the selected document content backed by editor components.

Sources:  
- [dnSpy/dnSpy.Contracts.DnSpy/Menus/MenuConstants.cs:37-186]()  
- [dnSpy/dnSpy/Documents/Tabs/DocViewer/XmlParser.cs:29-517]()  
- [dnSpy/dnSpy/Documents/TreeView/DocumentTreeView.cs:44-176]()  


---

## 2. Assembly Explorer Tree View

The Assembly Explorer provides a hierarchical tree view of loaded assemblies, namespaces, and members. It is implemented using WPF's `TreeView` control wrapped in the `DocumentTreeView` class.

### Key Classes and Components

- **DocumentTreeView**  
  Implements `IDocumentTreeView`, managing a tree of `DsDocumentNode`s which represent assembly elements. It uses services like `ITreeViewService` and the MEF-imported node providers which generate and populate tree nodes dynamically.

- **DsDocumentNode**  
  Represents a node in the assembly tree: assemblies, modules, types, methods, fields, etc.

- **TreeView Options**  
  Virtualization and drag-drop support improve performance and usability.

### Behavior

- The tree supports lazy loading of children nodes for performance.
- Context menus are integrated with menu service using node GUIDs for command routing.
- Selection events trigger document activation in the main window.

```mermaid
graph TD
    DocumentTreeView["DocumentTreeView (IDocumentTreeView)"]
        --> TreeViewService["ITreeViewService"]
        --> DocumentService["IDsDocumentService"]
        --> DecompilerService["IDecompilerService"]
        --> NodeProviders["IDsDocumentNodeProviders (MEF imports)"]
    DocumentTreeView --> TreeView["TreeView Control"]

    TreeView --> DsDocumentNode["Document Nodes (DsDocumentNode)"]
    DsDocumentNode --> AssemblyNode["Assembly"]
    DsDocumentNode --> ModuleNode["Module"]
    DsDocumentNode --> TypeNode["Type"]
    DsDocumentNode --> MemberNode["Method, Field, Property, Event"]

    DocumentTreeView -.-> MenuService["IMenuService (Context menus)"]
    DocumentTreeView --> EventSelectionChanged["SelectionChanged Event"]
```

Sources:  
- [dnSpy/dnSpy/Documents/TreeView/DocumentTreeView.cs:44-311]()  
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/TreeView/DocumentTreeNodeData.cs]() (referenced)  

---

## 3. Document Tabs and Editors

Documents represent opened buffers in tabs. dnSpy supports multiple document types such as decompiled code, resources, XML, hex, and logs.

### Tab System

- Tabs are grouped in tab groups to support docking and split views.
- Each document is represented by a tab with a unique content type.

### Text Editors

At the core of editors is the WPF-based text editing infrastructure, which is highly extensible and supports syntax highlighting and code classification.

### WPF Text Editor Infrastructure

- **`WpfTextView`**  
  Implements the visual display and interaction model for textual content including rendering lines, handling caret, selection, mouse and keyboard input.

- **`TextCaret`**  
  Manages caret position, visibility, and text editing mode (insert/overwrite).

- **`TextEditorFactoryService`**  
  The service responsible for creating text buffers and WPF text views. Provides roles defining text view capabilities like zooming, editing, and more.

- **`ReplEditor` and `LogEditor`**  
  Specialized editor implementations for REPL and output windows respectively, implemented on top of the WPF text editor system.

```mermaid
graph TD
    TextEditorFactoryService["TextEditorFactoryService"]
        --> CreateTextView["Create IWpfTextView"]
    WpfTextView["WpfTextView"]
        --> TextCaret["TextCaret"]
        --> TextSelection["Selection"]
        --> TextBuffer["ITextBuffer"]
        --> InputHandlers["Mouse/Keyboard Handlers"]
    IWpfTextViewHost["IWpfTextViewHost"]
        --> HostsWpfTextView["Hosts WpfTextView"]

    DocumentTab["Document Tab"]
        --> IWpfTextViewHost
```

Data Flow: User types or scrolls in the WPF text view, caret and selection update accordingly. The text buffer contains snapshots used for rendering and undo/redo.

Sources:  
- [dnSpy/dnSpy/Text/Editor/WpfTextView.cs:20-400]()  
- [dnSpy/dnSpy/Text/Editor/TextCaret.cs:35-200]()  
- [dnSpy/dnSpy/Text/Editor/TextEditorFactoryService.cs:39-110]()  
- [dnSpy/dnSpy/Text/Editor/ReplEditor.cs:49-415]()  
- [dnSpy/dnSpy/Text/Editor/LogEditor.cs:36-180]()  

---

## 4. Search Service

dnSpy provides in-document search features including find, replace, and incremental search implemented by the `SearchService` class.

### Features:

- Supports search options such as match case, whole words, and regular expressions.
- Integrates with the WPF text editor to highlight search matches.
- Supports replace operations with interactive UI.

### Architecture and Implementation

- Uses adornment layers to display search highlights.
- Manages search UI controls for Find/Replace dialogs.
- Raises events to listeners about search marker updates.

```mermaid
graph TD
    SearchService["SearchService"]
        --> IWpfTextView["IWpfTextView"]
        --> ITextSearchService2["Text Search Service"]
        --> ISearchSettings["Search Settings"]
        --> IMessageBoxService["MessageBox Service"]
        --> Listeners["ITextMarkerListeners"]

    SearchService --> SearchControl["Search UI Control"]
    SearchControl --> UserInput["User Interaction"]
    SearchService --> AdornmentLayer["Text Markers on TextEditor"]
```

Sources:  
- [dnSpy/dnSpy/Text/Editor/Search/SearchService.cs:44-273]()  

---

## 5. Settings Dialog and Theming

### Settings UI

The application provides a settings dialog to configure general application options, editor preferences, and appearance options.

- The dialog uses MVVM and allows dynamic switching of categories.
- Settings are loaded and saved via dnSpy's setting infrastructure.

### Theming System

dnSpy supports a full theming system for UI appearance:

- Themes are defined in `.dntheme` XML files.
- Apply to editors, tree views, dialogs, menus, and other UI elements.
- The theming engine maps colors and classifications to actual UI brushes.
- There are 4 built-in themes: Dark, Blue, Light, and High Contrast.

```mermaid
graph TD
    SettingsDialog["Settings Dialog"]
        --> ViewModel["SettingsPage ViewModel"]
        --> SettingsStore["Settings Storage"]

    ThemingSystem["Theming System"]
        --> ThemeFiles[".dntheme Files"]
        --> ColorTypeEnum["ColorType Enum"]
        --> ClassificationTypes["WPF Classification Types"]
        --> UIElements["Text Editor, TreeViews, Dialogs, Menus"]

    SettingsDialog --> ThemingSystem
```

Sources:  
- [dnSpy/dnSpy/Settings/Dialog/ShowAppSettingsDialog.cs]() (not provided in extract but generally relevant)  
- [dnSpy/dnSpy/Themes/ColorInfos.cs:25-213]()  
- [dnSpy/dnSpy.Contracts.DnSpy/Themes/ColorType.cs:24-272]()  

---

## 6. WPF Text Editor Infrastructure Details

dnSpy builds on a robust WPF text editing framework designed for high performance and functionality.

### Key Classes

- **`WpfTextView`**  
  The main control rendering the text editor view, handling layout, line formatting, caret, selection, and input. It maintains collections of adornments, layers, and formatting.

- **`TextCaret`**  
  Manages the caret's logical and physical position within the text, virtual space (e.g., beyond end of line), and IME support.

- **`TextEditorFactoryService`**  
  Factory service creating text buffers and views, injecting MEF listeners for text view creation, options, and commands.

- **Adornment Layers and Classifiers**  
  Visual adornment layers are used to display highlighting, caret, selection, and other decorators like breakpoints.

### Data Flow Highlights

- `WpfTextView` handles layout changes and updates line formatting accordingly.
- It dispatches input events, moves caret and selection, and raises events for focus and layout changes.
- Formatting draws text using classification format map providing syntax coloring.
- Adornment layers are ordered representations drawn on top or below the text layer.

```mermaid
flowchart TD
    IWpfTextView["WpfTextView: IWpfTextView"]
        --> TextBuffer["ITextBuffer"]
        --> Caret["TextCaret"]
        --> Selection["TextSelection"]
        --> AdornmentLayers["AdornmentLayerCollection"]
        --> CommandTarget["CommandTargetCollection"]
        --> IEditorOptions["Editor Options"]
        --> Formatting["FormattedLineSource & Classifier"]

    TextCaret --> IMEHandler["IME Support"]
    IWpfTextView --> Events["LayoutChanged, GotAggregateFocus, LostAggregateFocus"]
```

Sources:  
- [dnSpy/dnSpy/Text/Editor/WpfTextView.cs:47-600]()  
- [dnSpy/dnSpy/Text/Editor/TextCaret.cs:35-200]()  
- [dnSpy/dnSpy/Text/Editor/TextEditorFactoryService.cs:39-110]()  

---

## Summary Diagrams Associating UI Components to Code Entities

### UI Components to Code Classes

```mermaid
graph TD
    MainWindow["Main Application Window"]
    AssemblyExplorer["Assembly Explorer Tree View"]
    DocumentTabSystem["Document Tab System"]
    SearchUI["Search Service and UI"]
    SettingsDialog["Settings Dialog"]
    ThemeSystem["Theme and Color System"]
    TextEditorUI["WPF Text Editor UI"]

    MainWindow --> AssemblyExplorer
    MainWindow --> DocumentTabSystem
    MainWindow --> SearchUI
    MainWindow --> SettingsDialog
    MainWindow --> ThemeSystem
    DocumentTabSystem --> TextEditorUI

    AssemblyExplorer -- implemented by --> DocumentTreeView["DocumentTreeView.cs"]
    DocumentTabSystem -- uses --> DocViewer, ReplEditor, LogEditor["Document Tabs & Editors"]
    TextEditorUI -- core classes --> WpfTextView["WpfTextView.cs"], TextCaret["TextCaret.cs"], TextEditorFactoryService["TextEditorFactoryService.cs"]
    SearchUI -- implemented by --> SearchService["SearchService.cs"]
    SettingsDialog -- ViewModels and Dialogs in Settings namespace (not shown here)
    ThemeSystem -- color definitions --> ColorTypeEnum["ColorType.cs"], ClassificationDefinitions["ThemeClassificationFormatDefinitions.cs"]
```

### Natural Language to Code Implementation Mapping

```mermaid
graph TD
    "Assembly Explorer" -->|Tree structure| DocumentTreeView["DocumentTreeView.cs"]
    "Open Document Tab" -->|Tabbed UI| DocumentTabs["DocumentTabs.cs (part of DocViewer)"]
    "Code/Text Editor" -->|Text View| WpfTextView["WpfTextView.cs"]
    "Caret & Selection" --> TextCaret["TextCaret.cs"]
    "Search System" --> SearchService["SearchService.cs"]
    "Settings UI" --> AppSettingsDialog["Settings/Dialog/ShowAppSettingsDialog.cs (not shown)"]
    "Theme & Colors" --> ColorType["ColorType.cs"]
    "Syntax Highlighting" --> ThemeClassificationFormatDefinitions["ThemeClassificationFormatDefinitions.cs"]

    "User Command" --> MenuConstants["Menus/MenuConstants.cs"]
```

---

# References

| Component                  | Key Files / Classes                                       |
|----------------------------|------------------------------------------------------------|
| Main Window and Menu       | - dnSpy.Contracts.DnSpy/Menus/MenuConstants.cs             |
| Assembly Explorer TreeView | - dnSpy/Documents/TreeView/DocumentTreeView.cs             |
| Document Tabs and Editors  | - dnSpy/Documents/Tabs/DocViewer/XmlParser.cs (doc viewer)  |
|                            | - dnSpy/Text/Editor/WpfTextView.cs                         |
|                            | - dnSpy/Text/Editor/TextCaret.cs                           |
|                            | - dnSpy/Text/Editor/TextEditorFactoryService.cs            |
|                            | - dnSpy/Text/Editor/ReplEditor.cs                          |
|                            | - dnSpy/Text/Editor/LogEditor.cs                           |
| Search                    | - dnSpy/Text/Editor/Search/SearchService.cs                 |
| Theming and Colors        | - dnSpy/Themes/ColorInfos.cs                                |
|                            | - dnSpy.Contracts.DnSpy/Themes/ColorType.cs                |
|                            | - dnSpy/Text/Classification/ThemeClassificationFormatDefinitions.cs |
| Settings Dialog           | - (Settings dialog implementation not shown)                |

---

This page helps technical contributors understand how dnSpy's UI components map to the codebase and how the main UI parts are structured and implemented, aiding exploration and extension of the UI framework.

---

# Page: Hex Editor

# Hex Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extensions/dnSpy.AsmEditor/Hex/HexAddressReferenceFileTabContentProvider.cs](Extensions/dnSpy.AsmEditor/Hex/HexAddressReferenceFileTabContentProvider.cs)
- [Extensions/dnSpy.AsmEditor/Hex/MDTableContextMenuCommands.cs](Extensions/dnSpy.AsmEditor/Hex/MDTableContextMenuCommands.cs)
- [dnSpy/dnSpy-x86/Program.cs](dnSpy/dnSpy-x86/Program.cs)
- [dnSpy/dnSpy-x86/dnSpy-x86.csproj](dnSpy/dnSpy-x86/dnSpy-x86.csproj)
- [dnSpy/dnSpy.Console/dnSpy.Console.csproj](dnSpy/dnSpy.Console/dnSpy.Console.csproj)
- [dnSpy/dnSpy.Contracts.DnSpy/Command/HexEditorIds.cs](dnSpy/dnSpy.Contracts.DnSpy/Command/HexEditorIds.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/DefaultHexViewEditorOptionDefinitions.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/DefaultHexViewEditorOptionDefinitions.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/DefaultHexViewOptions.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/DefaultHexViewOptions.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/HexEditorFactoryServiceListener.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/HexEditorFactoryServiceListener.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/HexSelection.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/HexSelection.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/HexView.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/HexView.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/OptionsExtensionMethods/DefaultHexViewOptionsExtensions.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/OptionsExtensionMethods/DefaultHexViewOptionsExtensions.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/PredefinedHexAdornmentLayers.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/PredefinedHexAdornmentLayers.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/PredefinedHexViewRoles.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/PredefinedHexViewRoles.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/WpfHexViewCreationListener.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/WpfHexViewCreationListener.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/BasicData.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/BasicData.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/BufferData.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/BufferData.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/BufferField.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/BufferField.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/DotNet/Bit7EncodedInt32Data.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/DotNet/Bit7EncodedInt32Data.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/DotNet/BlobEncodedUInt32Data.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/DotNet/BlobEncodedUInt32Data.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/DotNet/DotNetHeap.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/DotNet/DotNetHeap.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/DotNet/DotNetMetadataHeaders.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/DotNet/DotNetMetadataHeaders.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/DotNet/HeapData.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/DotNet/HeapData.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/DotNet/PdbStreamHeaderData.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/DotNet/PdbStreamHeaderData.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/DotNet/SimpleData.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/DotNet/SimpleData.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/DotNet/StructureData.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/DotNet/StructureData.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/DotNet/Utils.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/DotNet/Utils.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/HexFieldFormatter.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/HexFieldFormatter.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/HexFieldFormatterFactory.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/HexFieldFormatterFactory.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/HexFieldFormatterOptions.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/HexFieldFormatterOptions.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/HexNumberOptions.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Files/HexNumberOptions.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBuffer.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBuffer.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBufferFactoryService.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBufferFactoryService.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBufferLine.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBufferLine.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBufferStream.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBufferStream.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBufferStreamFactoryService.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBufferStreamFactoryService.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBytes.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBytes.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexCachedBufferStream.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/HexCachedBufferStream.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexCell.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/HexCell.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexCellCollection.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/HexCellCollection.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexSimpleBufferStream.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/HexSimpleBufferStream.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexSpanInfo.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/HexSpanInfo.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexTags.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/HexTags.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Operations/HexEditorOperations.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Operations/HexEditorOperations.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/PredefinedHexBufferTags.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/PredefinedHexBufferTags.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Tagging/HexTagTypeAttribute.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Tagging/HexTagTypeAttribute.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Text/HexClassifiedText.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Text/HexClassifiedText.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Text/HexClassifiedTextCollection.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Text/HexClassifiedTextCollection.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Text/HexTextWriter.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Text/HexTextWriter.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Text/PredefinedClassifiedTextTags.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Text/PredefinedClassifiedTextTags.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Menus/MenuConstants.cs](dnSpy/dnSpy.Contracts.DnSpy/Menus/MenuConstants.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Settings/HexEditor/DefaultHexEditorOptions.cs](dnSpy/dnSpy.Contracts.DnSpy/Settings/HexEditor/DefaultHexEditorOptions.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Settings/HexEditor/HexEditorOptionsDefinition.cs](dnSpy/dnSpy.Contracts.DnSpy/Settings/HexEditor/HexEditorOptionsDefinition.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/dnSpy.Contracts.DnSpy.csproj](dnSpy/dnSpy.Contracts.DnSpy/dnSpy.Contracts.DnSpy.csproj)
- [dnSpy/dnSpy/Hex/ByteArrayHexBufferStream.cs](dnSpy/dnSpy/Hex/ByteArrayHexBufferStream.cs)
- [dnSpy/dnSpy/Hex/Commands/CommandInfoProvider.cs](dnSpy/dnSpy/Hex/Commands/CommandInfoProvider.cs)
- [dnSpy/dnSpy/Hex/Commands/CommandTargetFilter.cs](dnSpy/dnSpy/Hex/Commands/CommandTargetFilter.cs)
- [dnSpy/dnSpy/Hex/Commands/GoToPositionDlg.xaml](dnSpy/dnSpy/Hex/Commands/GoToPositionDlg.xaml)
- [dnSpy/dnSpy/Hex/Commands/GoToPositionDlg.xaml.cs](dnSpy/dnSpy/Hex/Commands/GoToPositionDlg.xaml.cs)
- [dnSpy/dnSpy/Hex/Commands/GoToPositionVM.cs](dnSpy/dnSpy/Hex/Commands/GoToPositionVM.cs)
- [dnSpy/dnSpy/Hex/Commands/HexCommandIds.cs](dnSpy/dnSpy/Hex/Commands/HexCommandIds.cs)
- [dnSpy/dnSpy/Hex/Commands/HexCommandOperations.cs](dnSpy/dnSpy/Hex/Commands/HexCommandOperations.cs)
- [dnSpy/dnSpy/Hex/Commands/HexCommandOperationsFactoryService.cs](dnSpy/dnSpy/Hex/Commands/HexCommandOperationsFactoryService.cs)
- [dnSpy/dnSpy/Hex/Commands/SelectDlg.xaml](dnSpy/dnSpy/Hex/Commands/SelectDlg.xaml)
- [dnSpy/dnSpy/Hex/Commands/SelectDlg.xaml.cs](dnSpy/dnSpy/Hex/Commands/SelectDlg.xaml.cs)
- [dnSpy/dnSpy/Hex/Commands/SelectVM.cs](dnSpy/dnSpy/Hex/Commands/SelectVM.cs)
- [dnSpy/dnSpy/Hex/ContextMenuCommands/Commands.cs](dnSpy/dnSpy/Hex/ContextMenuCommands/Commands.cs)
- [dnSpy/dnSpy/Hex/Editor/CurrentValueHighlighter.cs](dnSpy/dnSpy/Hex/Editor/CurrentValueHighlighter.cs)
- [dnSpy/dnSpy/Hex/Editor/DefaultHexEditorCommandInfoProvider.cs](dnSpy/dnSpy/Hex/Editor/DefaultHexEditorCommandInfoProvider.cs)
- [dnSpy/dnSpy/Hex/Editor/DefaultHexViewCommandTarget.cs](dnSpy/dnSpy/Hex/Editor/DefaultHexViewCommandTarget.cs)
- [dnSpy/dnSpy/Hex/Editor/DefaultHexViewMouseProcessor.cs](dnSpy/dnSpy/Hex/Editor/DefaultHexViewMouseProcessor.cs)
- [dnSpy/dnSpy/Hex/Editor/HexCaretImpl.cs](dnSpy/dnSpy/Hex/Editor/HexCaretImpl.cs)
- [dnSpy/dnSpy/Hex/Editor/HexCaretLayer.cs](dnSpy/dnSpy/Hex/Editor/HexCaretLayer.cs)
- [dnSpy/dnSpy/Hex/Editor/HexEditorFactoryServiceImpl.cs](dnSpy/dnSpy/Hex/Editor/HexEditorFactoryServiceImpl.cs)
- [dnSpy/dnSpy/Hex/Editor/HexSelectionImpl.cs](dnSpy/dnSpy/Hex/Editor/HexSelectionImpl.cs)
- [dnSpy/dnSpy/Hex/Editor/HexViewExtensions.cs](dnSpy/dnSpy/Hex/Editor/HexViewExtensions.cs)
- [dnSpy/dnSpy/Hex/Editor/HexViewMouseProcessorCollection.cs](dnSpy/dnSpy/Hex/Editor/HexViewMouseProcessorCollection.cs)
- [dnSpy/dnSpy/Hex/Editor/LeftSelectionMargin.cs](dnSpy/dnSpy/Hex/Editor/LeftSelectionMargin.cs)
- [dnSpy/dnSpy/Hex/Editor/MouseWpfHexViewCreationListener.cs](dnSpy/dnSpy/Hex/Editor/MouseWpfHexViewCreationListener.cs)
- [dnSpy/dnSpy/Hex/Editor/WpfHexViewHostImpl.cs](dnSpy/dnSpy/Hex/Editor/WpfHexViewHostImpl.cs)
- [dnSpy/dnSpy/Hex/Editor/WpfHexViewImpl.cs](dnSpy/dnSpy/Hex/Editor/WpfHexViewImpl.cs)
- [dnSpy/dnSpy/Hex/Editor/ZoomControlMargin.cs](dnSpy/dnSpy/Hex/Editor/ZoomControlMargin.cs)
- [dnSpy/dnSpy/Hex/Files/DnSpy/DotNetHexFileImageReferenceProvider.cs](dnSpy/dnSpy/Hex/Files/DnSpy/DotNetHexFileImageReferenceProvider.cs)
- [dnSpy/dnSpy/Hex/Files/DnSpy/DotNetHexFileStructureInfoProvider.cs](dnSpy/dnSpy/Hex/Files/DnSpy/DotNetHexFileStructureInfoProvider.cs)
- [dnSpy/dnSpy/Hex/Files/DnSpy/ImageReferenceUtils.cs](dnSpy/dnSpy/Hex/Files/DnSpy/ImageReferenceUtils.cs)
- [dnSpy/dnSpy/Hex/Files/DnSpy/ToolTipObjectFactoryImpl.cs](dnSpy/dnSpy/Hex/Files/DnSpy/ToolTipObjectFactoryImpl.cs)
- [dnSpy/dnSpy/Hex/Files/DotNet/BlobHeapImpl.cs](dnSpy/dnSpy/Hex/Files/DotNet/BlobHeapImpl.cs)
- [dnSpy/dnSpy/Hex/Files/DotNet/DotNetHeapsReader.cs](dnSpy/dnSpy/Hex/Files/DotNet/DotNetHeapsReader.cs)
- [dnSpy/dnSpy/Hex/Files/DotNet/DotNetHexFileStructureInfoProvider.cs](dnSpy/dnSpy/Hex/Files/DotNet/DotNetHexFileStructureInfoProvider.cs)
- [dnSpy/dnSpy/Hex/Files/DotNet/DotNetMetadataHeaderDataImpl.cs](dnSpy/dnSpy/Hex/Files/DotNet/DotNetMetadataHeaderDataImpl.cs)
- [dnSpy/dnSpy/Hex/Files/DotNet/DotNetMetadataHeadersImpl.cs](dnSpy/dnSpy/Hex/Files/DotNet/DotNetMetadataHeadersImpl.cs)
- [dnSpy/dnSpy/Hex/Files/DotNet/DotNetMultiFileResourceHeaderDataImpl.cs](dnSpy/dnSpy/Hex/Files/DotNet/DotNetMultiFileResourceHeaderDataImpl.cs)
- [dnSpy/dnSpy/Hex/Files/DotNet/DotNetTableSizes.cs](dnSpy/dnSpy/Hex/Files/DotNet/DotNetTableSizes.cs)
- [dnSpy/dnSpy/Hex/Files/DotNet/GUIDHeapImpl.cs](dnSpy/dnSpy/Hex/Files/DotNet/GUIDHeapImpl.cs)
- [dnSpy/dnSpy/Hex/Files/DotNet/HotHeapImpl.cs](dnSpy/dnSpy/Hex/Files/DotNet/HotHeapImpl.cs)
- [dnSpy/dnSpy/Hex/Files/DotNet/PdbHeapImpl.cs](dnSpy/dnSpy/Hex/Files/DotNet/PdbHeapImpl.cs)
- [dnSpy/dnSpy/Hex/Files/DotNet/PdbStreamHeaderDataImpl.cs](dnSpy/dnSpy/Hex/Files/DotNet/PdbStreamHeaderDataImpl.cs)
- [dnSpy/dnSpy/Hex/Files/DotNet/TablesHeaderDataImpl.cs](dnSpy/dnSpy/Hex/Files/DotNet/TablesHeaderDataImpl.cs)
- [dnSpy/dnSpy/Hex/Files/DotNet/TablesHeapImpl.cs](dnSpy/dnSpy/Hex/Files/DotNet/TablesHeapImpl.cs)
- [dnSpy/dnSpy/Hex/Files/DotNet/USHeapImpl.cs](dnSpy/dnSpy/Hex/Files/DotNet/USHeapImpl.cs)
- [dnSpy/dnSpy/Hex/Files/HexFieldFormatterImpl.cs](dnSpy/dnSpy/Hex/Files/HexFieldFormatterImpl.cs)
- [dnSpy/dnSpy/Hex/Files/HexFileStructureInfoServiceImpl.cs](dnSpy/dnSpy/Hex/Files/HexFileStructureInfoServiceImpl.cs)
- [dnSpy/dnSpy/Hex/Files/NumberFormatter.cs](dnSpy/dnSpy/Hex/Files/NumberFormatter.cs)
- [dnSpy/dnSpy/Hex/Files/PE/PeOptionalHeader32DataImpl.cs](dnSpy/dnSpy/Hex/Files/PE/PeOptionalHeader32DataImpl.cs)
- [dnSpy/dnSpy/Hex/HexBufferFactoryServiceImpl.cs](dnSpy/dnSpy/Hex/HexBufferFactoryServiceImpl.cs)
- [dnSpy/dnSpy/Hex/HexBufferImpl.cs](dnSpy/dnSpy/Hex/HexBufferImpl.cs)
- [dnSpy/dnSpy/Hex/HexBufferLineImpl.cs](dnSpy/dnSpy/Hex/HexBufferLineImpl.cs)
- [dnSpy/dnSpy/Hex/HexBufferStreamFactoryServiceImpl.cs](dnSpy/dnSpy/Hex/HexBufferStreamFactoryServiceImpl.cs)
- [dnSpy/dnSpy/Hex/HexCachedBufferStreamImpl.cs](dnSpy/dnSpy/Hex/HexCachedBufferStreamImpl.cs)
- [dnSpy/dnSpy/Hex/HexEditor/TagOptionDefinitionProviderImpl.cs](dnSpy/dnSpy/Hex/HexEditor/TagOptionDefinitionProviderImpl.cs)
- [dnSpy/dnSpy/Hex/HexProcessSimpleBufferStream.cs](dnSpy/dnSpy/Hex/HexProcessSimpleBufferStream.cs)
- [dnSpy/dnSpy/Hex/HexValueFormatter.cs](dnSpy/dnSpy/Hex/HexValueFormatter.cs)
- [dnSpy/dnSpy/Hex/Operations/HexEditorOperationsFactoryServiceImpl.cs](dnSpy/dnSpy/Hex/Operations/HexEditorOperationsFactoryServiceImpl.cs)
- [dnSpy/dnSpy/Hex/Operations/HexEditorOperationsImpl.cs](dnSpy/dnSpy/Hex/Operations/HexEditorOperationsImpl.cs)
- [dnSpy/dnSpy/Hex/Settings/CommonEditorOptions.cs](dnSpy/dnSpy/Hex/Settings/CommonEditorOptions.cs)
- [dnSpy/dnSpy/Hex/Settings/GeneralAppSettingsPageBase.cs](dnSpy/dnSpy/Hex/Settings/GeneralAppSettingsPageBase.cs)
- [dnSpy/dnSpy/Hex/Tagging/DefaultTagger.cs](dnSpy/dnSpy/Hex/Tagging/DefaultTagger.cs)
- [dnSpy/dnSpy/Properties/dnSpy.Resources.Designer.cs](dnSpy/dnSpy/Properties/dnSpy.Resources.Designer.cs)
- [dnSpy/dnSpy/Properties/dnSpy.Resources.resx](dnSpy/dnSpy/Properties/dnSpy.Resources.resx)
- [dnSpy/dnSpy/Themes/wpf.styles.templates.xaml](dnSpy/dnSpy/Themes/wpf.styles.templates.xaml)
- [dnSpy/dnSpy/dnSpy.csproj](dnSpy/dnSpy/dnSpy.csproj)

</details>



The Hex Editor in dnSpy provides functionality for viewing and editing binary data in hexadecimal format. It offers a feature-rich interface for inspecting and modifying raw binary content of assemblies, memory, and other binary data sources.

## Overview

The Hex Editor is implemented as a set of components that integrate with dnSpy's UI and extension system. It provides capabilities for displaying and editing binary data with features such as:

- Hexadecimal and ASCII representation
- Configurable view options
- Integration with dnSpy's theming system
- Context menus for common operations
- Extensibility through MEF (Managed Extensibility Framework)

```mermaid
graph TD
    subgraph "Hex Editor Core"
        HexFactory["HexEditorFactoryServiceImpl"]
        HexView["WpfHexView"]
        HexHost["WpfHexViewHost"]
        HexBuffer["HexBuffer"]
    end
    
    subgraph "Integration Points"
        MenuSystem["Menu System"]
        Themes["Theming System"]
        Commands["Command System"]
    end
    
    subgraph "Extension Points"
        Listeners["View Creation Listeners"]
        Margins["View Margin Providers"]
        Operations["Editor Operations"]
    end
    
    HexFactory --> HexView
    HexFactory --> HexHost
    HexView --> HexBuffer
    HexHost --> HexView
    
    MenuSystem --> HexView
    Themes --> HexView
    Commands --> HexView
    
    HexFactory --> Listeners
    HexHost --> Margins
    HexView --> Operations
```

Sources: [dnSpy/dnSpy/Hex/Editor/HexEditorFactoryServiceImpl.cs:39-173]()

## Architecture

The Hex Editor is built upon a factory service that creates and configures hex views and their hosts. The main implementation is provided by `HexEditorFactoryServiceImpl`, which manages the creation of hex views with specific roles and options.

### Core Components

```mermaid
classDiagram
    class HexEditorFactoryService {
        +Create(HexBuffer buffer, HexViewCreatorOptions options)
        +Create(HexBuffer buffer, ITextViewRoleSet roles, HexViewCreatorOptions options)
        +CreateHost(WpfHexView wpfHexView, bool setFocus)
    }
    
    class HexEditorFactoryServiceImpl {
        -hexEditorOptionsFactoryService
        -commandService
        -wpfHexViewCreationListeners[]
        -hexViewCreationListeners[]
        -formattedHexSourceFactoryService
        -hexViewClassifierAggregatorService
        -menuService
        +Create() WpfHexView
        +CreateHost() WpfHexViewHost
    }
    
    class WpfHexView {
        +HexBuffer Buffer
        +Caret HexCaret
        +Selection HexSelection
        +VisualElement UIElement
    }
    
    class WpfHexViewHost {
        +WpfHexView HexView
        +IWpfHexViewMargin[] AllMargins
        +HostControl HostControl
    }
    
    HexEditorFactoryService <|-- HexEditorFactoryServiceImpl
    HexEditorFactoryServiceImpl --> WpfHexView : creates
    HexEditorFactoryServiceImpl --> WpfHexViewHost : creates
    WpfHexViewHost o-- WpfHexView
```

Sources: [dnSpy/dnSpy/Hex/Editor/HexEditorFactoryServiceImpl.cs:39-173](), [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/PredefinedHexViewRoles.cs:20-49]()

### Key Services and Dependencies

The Hex Editor relies on several services to provide its functionality:

- **HexEditorOptionsFactoryService**: Provides configuration options for hex views
- **HexViewClassifierAggregatorService**: Handles text classification for syntax highlighting
- **HexAndAdornmentSequencerFactoryService**: Manages text adornments in the hex view
- **FormattedHexSourceFactoryService**: Creates sources for formatted hex content
- **WpfHexViewMarginProviderCollectionProvider**: Manages margin providers for hex views
- **HexEditorOperationsFactoryService**: Creates operation handlers for hex editing commands

These services are injected into the `HexEditorFactoryServiceImpl` through constructor dependency injection using MEF (Managed Extensibility Framework).

Sources: [dnSpy/dnSpy/Hex/Editor/HexEditorFactoryServiceImpl.cs:113-134]()

## View Creation and Configuration

### Creating Hex Views

The Hex Editor factory service provides several methods for creating hex views with different configurations:

```csharp
// Create with default roles
WpfHexView hexView = hexEditorFactoryService.Create(buffer, options);

// Create with custom roles
WpfHexView hexView = hexEditorFactoryService.Create(buffer, roles, options);

// Create with custom roles and parent options
WpfHexView hexView = hexEditorFactoryService.Create(buffer, roles, parentOptions, options);
```

The created `WpfHexView` can then be hosted in a `WpfHexViewHost`:

```csharp
WpfHexViewHost host = hexEditorFactoryService.CreateHost(hexView, setFocus);
```

Sources: [dnSpy/dnSpy/Hex/Editor/HexEditorFactoryServiceImpl.cs:137-172]()

### View Roles

Hex views can have different roles that determine their behavior and capabilities. The `PredefinedHexViewRoles` class defines the standard roles:

| Role | Description |
|------|-------------|
| Analyzable | View can be analyzed |
| Debuggable | View can be used for debugging |
| Document | View represents a document |
| Editable | View supports editing |
| Interactive | View responds to user interaction |
| Structured | View has structured data |
| Zoomable | View supports zooming |
| CanHaveBackgroundImage | View can have a background image |
| CanHaveCurrentLineHighlighter | View can highlight the current line |
| CanHaveColumnLineSeparator | View can show column line separators |
| CanHighlightActiveColumn | View can highlight the active column |

The default roles include `Analyzable`, `Document`, `Editable`, `Interactive`, `Structured`, and `Zoomable`.

Sources: [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/PredefinedHexViewRoles.cs:20-49]()

## Event Notification System

The Hex Editor provides two types of listeners for hex view creation events:

1. **WpfHexViewCreationListener**: Notified when a hex view with specific roles is created
2. **HexEditorFactoryServiceListener**: Notified when any hex view is created

```mermaid
sequenceDiagram
    participant Client
    participant Factory as HexEditorFactoryServiceImpl
    participant View as WpfHexView
    participant RoleListeners as WpfHexViewCreationListeners
    participant ServiceListeners as HexEditorFactoryServiceListeners
    
    Client->>Factory: Create(buffer, roles, options)
    Factory->>View: new WpfHexViewImpl(...)
    
    alt Has MenuGuid
        Factory->>View: menuService.InitializeContextMenu(...)
    end
    
    Factory->>Factory: HexViewCreated event
    
    loop For each service listener
        Factory->>ServiceListeners: HexViewCreated(wpfHexView)
    end
    
    Note over View,RoleListeners: Role-specific listeners are notified<br>by the view itself
```

Sources: [dnSpy/dnSpy/Hex/Editor/HexEditorFactoryServiceImpl.cs:158-160](), [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/WpfHexViewCreationListener.cs:20-36](), [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/HexEditorFactoryServiceListener.cs:20-36]()

## User Interface Integration

### Menu Integration

The Hex Editor integrates with dnSpy's menu system through several predefined menu GUIDs and groups:

- Application menu groups under Edit: `GROUP_APP_MENU_EDIT_HEX`, `GROUP_APP_MENU_EDIT_HEX_MD`, `GROUP_APP_MENU_EDIT_HEX_GOTO_MD`, `GROUP_APP_MENU_EDIT_HEX_COPY`
- Context menu groups for document viewers: `GROUP_CTX_DOCVIEWER_HEX`, `GROUP_CTX_DOCVIEWER_HEX_MD`, `GROUP_CTX_DOCVIEWER_HEX_COPY`
- Dedicated hex view context menu groups: `GROUP_CTX_HEXVIEW_SHOW`, `GROUP_CTX_HEXVIEW_EDIT`, `GROUP_CTX_HEXVIEW_MISC`, `GROUP_CTX_HEXVIEW_COPY`, `GROUP_CTX_HEXVIEW_OPTS`, `GROUP_CTX_HEXVIEW_FIND`

When a hex view is created with a menu GUID, the factory service initializes its context menu using a `HexContextMenuInitializer`.

Sources: [dnSpy/dnSpy.Contracts.DnSpy/Menus/MenuConstants.cs:222-234](), [dnSpy/dnSpy.Contracts.DnSpy/Menus/MenuConstants.cs:346-377](), [dnSpy/dnSpy/Hex/Editor/HexEditorFactoryServiceImpl.cs:153-156]()

### Visual Elements and Theming

The Hex Editor supports dnSpy's theming system, allowing it to integrate visually with the rest of the application. It includes support for:

- Background images
- Current line highlighting
- Column line separators
- Active column highlighting

```mermaid
graph TD
    subgraph "Hex Editor UI Components"
        HexHost["WpfHexViewHost"]
        HexView["WpfHexView"]
        Margins["View Margins"]
        AdornmentLayers["Adornment Layers"]
    end
    
    subgraph "Visual Customization"
        ThemeService["ThemeService"]
        BackgroundImage["Background Image Provider"]
        LineHighlighter["Line Highlighter"]
        ColumnSeparator["Column Separator"]
    end
    
    HexHost --> HexView
    HexHost --> Margins
    HexView --> AdornmentLayers
    
    ThemeService --> HexHost
    BackgroundImage --> AdornmentLayers
    LineHighlighter --> AdornmentLayers
    ColumnSeparator --> AdornmentLayers
```

The Hex Editor's visual elements are arranged in adornment layers, defined in `PredefinedHexAdornmentLayers`:

| Layer | Description |
|-------|-------------|
| BottomLayer | Base layer for all content |
| TopLayer | Topmost layer for overlays |
| Caret | Layer for the text cursor |
| Selection | Layer for selected text |
| Text | Layer for the main text content |
| BackgroundImage | Layer for background images |
| Search | Layer for search highlights |
| CurrentLineHighlighter | Layer for highlighting the current line |
| ColumnLineSeparator | Layer for column line separators |
| ActiveColumnHighlighter | Layer for highlighting the active column |

Sources: [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/PredefinedHexAdornmentLayers.cs:20-44](), [dnSpy/dnSpy/Themes/wpf.styles.templates.xaml:355-361]()

## Extensibility

The Hex Editor is designed to be extensible through MEF. Extension points include:

1.  **View Creation Listeners**: Implement `WpfHexViewCreationListener` or `HexEditorFactoryServiceListener` to be notified when hex views are created.
2.  **Margin Providers**: Provide custom margins for hex views.
3.  **Operation Handlers**: Implement custom operations for hex editing.
4.  **Adornment Providers**: Add visual elements to hex views.

To extend the Hex Editor, export the appropriate interface or base class with MEF:

```csharp
[Export(typeof(WpfHexViewCreationListener))]
[HexViewRole(PredefinedHexViewRoles.Document)]
public class MyHexViewListener : WpfHexViewCreationListener {
    public override void HexViewCreated(WpfHexView hexView) {
        // Custom initialization code
    }
}
```

Sources: [dnSpy/dnSpy/Hex/Editor/HexEditorFactoryServiceImpl.cs:114-118](), [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/WpfHexViewCreationListener.cs:20-36](), [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/HexEditorFactoryServiceListener.cs:20-36]()

## HexBuffer Abstraction

The `HexBuffer` class [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBuffer.cs:29-36]() is an abstract base class that represents the underlying binary data being displayed and edited by the Hex Editor. It provides a unified interface for accessing and manipulating binary data, regardless of its source (e.g., file, memory, stream).

Key properties and methods of `HexBuffer` include:

-   `Properties`: A `PropertyCollection` [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBuffer.cs:41]() for storing arbitrary properties associated with the buffer.
-   `Tags`: `HexTags` [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBuffer.cs:46]() that describe the characteristics of the buffer, such as `PredefinedHexBufferTags.Memory` [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBuffer.cs:51]() if it's backed by process memory.
-   `IsVolatile`: Indicates if the content can change at any time [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBuffer.cs:56]().
-   `IsReadOnly`: Indicates if the buffer is read-only [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBuffer.cs:61]().
-   `Span`: The total `HexSpan` [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBuffer.cs:66]() of the buffer.
-   `Name`: A descriptive name for the buffer, often a filename [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBuffer.cs:71]().
-   `BufferSpanInvalidated` event: Raised when a span of data in the buffer is modified by other code [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBuffer.cs:76]().
-   `Refresh()`: Clears any read caches and raises `BufferSpanInvalidated` [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBuffer.cs:81]().
-   `Version`: The current version of the buffer [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBuffer.cs:86]().
-   `EditInProgress`: Indicates if an edit operation is currently in progress [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBuffer.cs:91]().
-   `CheckEditAccess()`: Checks if the current thread is allowed to modify the buffer [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBuffer.cs:96]().
-   `TakeThreadOwnership()`: Claims ownership of the buffer for the current thread [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBuffer.cs:101]().
-   `GetSpanInfo(HexPosition position)`: Retrieves information about a specific position in the buffer [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBuffer.cs:109]().
-   `GetNextValidSpan()` and `GetPreviousValidSpan()`: Methods to navigate through valid data spans within the buffer [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBuffer.cs:122-185]().

Implementations of `HexBuffer` include `HexBufferImpl` [dnSpy/dnSpy/Hex/HexBufferImpl.cs:29-36]() for general-purpose byte array buffers and `HexProcessSimpleBufferStream` [dnSpy/dnSpy/Hex/HexProcessSimpleBufferStream.cs:29-36]() for process memory.

Sources: [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBuffer.cs:29-36](), [dnSpy/dnSpy/Hex/HexBufferImpl.cs:29-36](), [dnSpy/dnSpy/Hex/HexProcessSimpleBufferStream.cs:29-36]()

## WpfHexView

The `WpfHexView` class [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/WpfHexView.cs:29-36]() is the core WPF control responsible for rendering and interacting with the hexadecimal data. The concrete implementation is `WpfHexViewImpl` [dnSpy/dnSpy/Hex/Editor/WpfHexViewImpl.cs:48-48]().

Key aspects of `WpfHexViewImpl` include:

-   **Visual Element**: The `VisualElement` property [dnSpy/dnSpy/Hex/Editor/WpfHexViewImpl.cs:66]() returns a `Canvas` [dnSpy/dnSpy/Hex/Editor/WpfHexViewImpl.cs:50-64]() that serves as the rendering surface.
-   **Roles and Options**: It holds `ITextViewRoleSet` [dnSpy/dnSpy/Hex/Editor/WpfHexViewImpl.cs:67]() and `IEditorOptions` [dnSpy/dnSpy/Hex/Editor/WpfHexViewImpl.cs:68]() to define its behavior and configuration.
-   **Command Target**: Implements `ICommandTargetCollection` [dnSpy/dnSpy/Hex/Editor/WpfHexViewImpl.cs:69]() for command routing.
-   **Caret and Selection**: Manages the `HexCaret` [dnSpy/dnSpy/Hex/Editor/WpfHexViewImpl.cs:71]() and `HexSelection` [dnSpy/dnSpy/Hex/Editor/WpfHexViewImpl.cs:73]() objects.
-   **Scrolling**: Uses `HexViewScroller` [dnSpy/dnSpy/Hex/Editor/WpfHexViewImpl.cs:75]() for managing the scrollable area.
-   **Buffer**: References the `HexBuffer` [dnSpy/dnSpy/Hex/Editor/WpfHexViewImpl.cs:78]() it displays.
-   **Layout and Rendering**: Handles layout changes via `OnRenderSizeChanged` [dnSpy/dnSpy/Hex/Editor/WpfHexViewImpl.cs:60-62]() and manages visible lines through `PhysicalLineCache` [dnSpy/dnSpy/Hex/Editor/WpfHexViewImpl.cs:123]() and `TextLayer` [dnSpy/dnSpy/Hex/Editor/WpfHexViewImpl.cs:125]().
-   **Adornment Layers**: Supports various adornment layers for displaying elements like caret, selection, and text [dnSpy/dnSpy/Hex/Editor/WpfHexViewImpl.cs:116-121]().

Sources: [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/WpfHexView.cs:29-36](), [dnSpy/dnSpy/Hex/Editor/WpfHexViewImpl.cs:48-48]()

## Caret and Selection

The Hex Editor provides detailed control over the caret and selection within the hex view.

### HexCaret

The `HexCaret` class [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/HexCaret.cs:29-36]() represents the insertion point in the hex view. Its implementation, `HexCaretImpl` [dnSpy/dnSpy/Hex/Editor/HexCaretImpl.cs:30-30](), manages the caret's position and visual representation.

-   `Position`: A `HexCaretPosition` [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/HexCaret.cs:38]() object that stores the caret's buffer position, column type (values or ASCII), and character index within the column.
-   `MoveTo()`: Methods to move the caret to a specific `HexBufferPoint` [dnSpy/dnSpy/Hex/Operations/HexEditorOperationsImpl.cs:133-136]() or `HexCaretPosition` [dnSpy/dnSpy/Hex/Editor/HexCaretImpl.cs:100-100]().
-   `IsVisible`: Indicates if the caret is currently visible [dnSpy/dnSpy/Hex/Editor/HexCaretImpl.cs:40]().
-   `CaretPositionChanged` event: Fired when the caret's position changes [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/HexCaret.cs:40]().

The caret is rendered on a dedicated `HexCaretLayer` [dnSpy/dnSpy/Hex/Editor/HexCaretLayer.cs:30-30]().

### HexSelection

The `HexSelection` class [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/HexSelection.cs:29-36]() manages the selected range of bytes in the hex view. Its implementation, `HexSelectionImpl` [dnSpy/dnSpy/Hex/Editor/HexSelectionImpl.cs:30-30](), handles selection logic.

-   `IsEmpty`: True if no bytes are selected [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/HexSelection.cs:38]().
-   `Start`, `End`, `Length`: Properties describing the selected `HexBufferSpan` [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/HexSelection.cs:40-42]().
-   `AnchorPoint`, `ActivePoint`: The start and end points of the selection, which can be reversed [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/HexSelection.cs:44-45]().
-   `Select()`: Methods to set the selection range [dnSpy/dnSpy/Hex/Editor/HexSelectionImpl.cs:100-100]().
-   `Clear()`: Clears the current selection [dnSpy/dnSpy/Hex/Editor/HexSelectionImpl.cs:110-110]().
-   `SelectionChanged` event: Fired when the selection changes [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/HexSelection.cs:47]().

The `HexEditorOperationsImpl` [dnSpy/dnSpy/Hex/Operations/HexEditorOperationsImpl.cs:40-40]() class provides methods like `SelectAndMoveCaret` [dnSpy/dnSpy/Hex/Operations/HexEditorOperationsImpl.cs:139-157]() to programmatically control both caret and selection.

Sources: [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/HexCaret.cs:29-36](), [dnSpy/dnSpy/Hex/Editor/HexCaretImpl.cs:30-30](), [dnSpy/dnSpy.Contracts.DnSpy/Hex/Editor/HexSelection.cs:29-36](), [dnSpy/dnSpy/Hex/Editor/HexSelectionImpl.cs:30-30](), [dnSpy/dnSpy/Hex/Operations/HexEditorOperationsImpl.cs:40-40]()

## Command Routing

The Hex Editor integrates with dnSpy's command system to enable user interaction through menus, keyboard shortcuts, and other UI elements. Commands are routed through the `ICommandTarget` interface.

-   `WpfHexViewImpl` exposes an `ICommandTargetCollection` [dnSpy/dnSpy/Hex/Editor/WpfHexViewImpl.cs:69]() property, which is typically handled by a `DefaultHexViewCommandTarget` [dnSpy/dnSpy/Hex/Editor/DefaultHexViewCommandTarget.cs:30-30]().
-   `HexEditorOperationsImpl` [dnSpy/dnSpy/Hex/Operations/HexEditorOperationsImpl.cs:40-40]() implements `HexEditorOperations` [dnSpy/dnSpy.Contracts.DnSpy/Hex/Operations/HexEditorOperations.cs:29-36]() which defines various editing operations.
-   `HexCommandOperations` [dnSpy/dnSpy/Hex/Commands/HexCommandOperations.cs:30-30]() provides implementations for common hex editor commands like `GoToPositionAbsolute`, `GoToMetadataTable`, `SaveSelection`, `Delete`, and `FillSelection`.
-   Context menu entries, such as `GoToPositionContextMenuEntry` [dnSpy/dnSpy/Hex/ContextMenuCommands/Commands.cs:78-82]() and `DeleteContextMenuEntry` [dnSpy/dnSpy/Hex/ContextMenuCommands/Commands.cs:130-137](), are exported using `ExportMenuItem` and derive from `HexViewCommandTargetMenuItemBase` [dnSpy/dnSpy/Hex/ContextMenuCommands/Commands.cs:38-67](), which finds the active `HexView` and routes the command to its `CommandTarget`.

```mermaid
graph TD
    User["User Interaction (Menu, Shortcut)"] --> Command["Command (e.g., HexCommandIds.GoToPositionAbsolute)"]
    Command --> MenuItem["Exported MenuItem (e.g., GoToPositionContextMenuEntry)"]
    MenuItem --> HexViewCommandTargetMenuItemBase["HexViewCommandTargetMenuItemBase"]
    HexViewCommandTargetMenuItemBase --> HexViewContext["HexViewContext"]
    HexViewContext --> WpfHexView["WpfHexView"]
    WpfHexView --> ICommandTargetCollection["ICommandTargetCollection"]
    ICommandTargetCollection --> DefaultHexViewCommandTarget["DefaultHexViewCommandTarget"]
    DefaultHexViewCommandTarget --> HexEditorOperationsImpl["HexEditorOperationsImpl"]
    HexEditorOperationsImpl --> HexCommandOperations["HexCommandOperations"]
    HexCommandOperations --> HexBuffer["HexBuffer"]
```

Sources: [dnSpy/dnSpy/Hex/Editor/WpfHexViewImpl.cs:69](), [dnSpy/dnSpy/Hex/Editor/DefaultHexViewCommandTarget.cs:30-30](), [dnSpy/dnSpy/Hex/Operations/HexEditorOperationsImpl.cs:40-40](), [dnSpy/dnSpy.Contracts.DnSpy/Hex/Operations/HexEditorOperations.cs:29-36](), [dnSpy/dnSpy/Hex/Commands/HexCommandOperations.cs:30-30](), [dnSpy/dnSpy/Hex/ContextMenuCommands/Commands.cs:78-82](), [dnSpy/dnSpy/Hex/ContextMenuCommands/Commands.cs:130-137](), [dnSpy/dnSpy/Hex/ContextMenuCommands/Commands.cs:38-67]()

## PE/Metadata Structure Overlays

The Hex Editor can overlay structural information from PE files and .NET metadata onto the raw binary data. This is achieved through `HexStructureInfoAggregator` and `HexFileStructureInfoService`.

-   `HexStructureInfoAggregator` [dnSpy/dnSpy/Hex/Operations/HexEditorOperationsImpl.cs:59]() aggregates structural information from various providers.
-   `HexFileStructureInfoService` [dnSpy/dnSpy/Hex/Operations/HexEditorOperationsImpl.cs:62]() provides services related to file structures.
-   `DotNetHexFileStructureInfoProvider` [dnSpy/dnSpy/Hex/Files/DnSpy/DotNetHexFileStructureInfoProvider.cs:30-30]() is a key component that provides structural information for .NET assemblies, including:
    -   PE headers
    -   CLI headers
    -   Metadata streams (e.g., `#~`, `#Strings`, `#US`, `#GUID`, `#Blob`)
    -   Metadata tables (e.g., `Module`, `TypeRef`, `TypeDef`, `MethodDef`)
    -   Heap data (e.g., `BlobHeapImpl` [dnSpy/dnSpy/Hex/Files/DotNet/BlobHeapImpl.cs:30-30](), `TablesHeapImpl` [dnSpy/dnSpy/Hex/Files/DotNet/TablesHeapImpl.cs:30-30]())

This structural information is used to:
-   Highlight different sections of the file.
-   Provide context-sensitive navigation (e.g., "Go to Metadata Table" [dnSpy/dnSpy/Hex/ContextMenuCommands/Commands.cs:85-89]()).
-   Display formatted field values.

Sources: [dnSpy/dnSpy/Hex/Operations/HexEditorOperationsImpl.cs:59](), [dnSpy/dnSpy/Hex/Operations/HexEditorOperationsImpl.cs:62](), [dnSpy/dnSpy/Hex/Files/DnSpy/DotNetHexFileStructureInfoProvider.cs:30-30](), [dnSpy/dnSpy/Hex/Files/DotNet/BlobHeapImpl.cs:30-30](), [dnSpy/dnSpy/Hex/Files/DotNet/TablesHeapImpl.cs:30-30](), [dnSpy/dnSpy/Hex/ContextMenuCommands/Commands.cs:85-89]()

## Hex File Field Formatting

The Hex Editor can interpret and display binary data as structured fields, such as integers, floats, or strings, based on the file's structure. This is handled by `HexFieldFormatterImpl` [dnSpy/dnSpy/Hex/Files/HexFieldFormatterImpl.cs:30-30]().

-   `HexFieldFormatterImpl` provides methods to format byte sequences into various data types.
-   It uses `HexBufferLine` [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBufferLine.cs:29-36]() to represent a line of data in the hex view, which can then be formatted.
-   The `CurrentValueHighlighter` [dnSpy/dnSpy/Hex/Editor/CurrentValueHighlighter.cs:30-30]() component can highlight the currently selected bytes and display their interpreted value in different formats (e.g., signed/unsigned integer, float, double, string).

This functionality is crucial for understanding the meaning of specific byte sequences within a binary file, especially when dealing with structured formats like PE files or .NET metadata.

Sources: [dnSpy/dnSpy/Hex/Files/HexFieldFormatterImpl.cs:30-30](), [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexBufferLine.cs:29-36](), [dnSpy/dnSpy/Hex/Editor/CurrentValueHighlighter.cs:30-30]()

## Usage in dnSpy

The Hex Editor is used in multiple contexts within dnSpy:

1.  **Assembly Editing**: Viewing and editing the raw bytes of assemblies
2.  **Debugger Memory Viewing**: Inspecting memory during debugging sessions
3.  **Resource Viewing**: Examining binary resources in assemblies

Each usage may have specific configurations and extensions to tailor the hex editor to that particular purpose.

To access the Hex Editor functionality programmatically:

```csharp
// Get the factory service
var hexEditorFactoryService = GetService<HexEditorFactoryService>();

// Create a hex editor for a buffer
var hexBuffer = GetService<HexBufferFactoryService>().Create(stream);
var hexView = hexEditorFactoryService.Create(hexBuffer, options);

// Host the hex view in the UI
var hexHost = hexEditorFactoryService.CreateHost(hexView, true);
parentElement.Children.Add(hexHost.HostControl);
```

Sources: [dnSpy/dnSpy/Hex/Editor/HexEditorFactoryServiceImpl.cs:137-169]()

---

# Page: Decompilation System

# Decompilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/VisualBasic/VBTextOutputFormatter.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/VisualBasic/VBTextOutputFormatter.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/Commands.cs](Extensions/dnSpy.AsmEditor/Compiler/Commands.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditClassCommands.cs](Extensions/dnSpy.AsmEditor/Compiler/EditClassCommands.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/MetadataReferenceFinder.cs](Extensions/dnSpy.AsmEditor/Compiler/MetadataReferenceFinder.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.MemberLookup.cs](Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.MemberLookup.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/PlatformHelper.cs](Extensions/dnSpy.AsmEditor/Compiler/PlatformHelper.cs)
- [Extensions/dnSpy.AsmEditor/MethodBody/BodyCommandUtils.cs](Extensions/dnSpy.AsmEditor/MethodBody/BodyCommandUtils.cs)
- [Extensions/dnSpy.AsmEditor/MethodBody/MethodBodyCommands.cs](Extensions/dnSpy.AsmEditor/MethodBody/MethodBodyCommands.cs)
- [Extensions/dnSpy.AsmEditor/ViewHelpers/ISelectItems.cs](Extensions/dnSpy.AsmEditor/ViewHelpers/ISelectItems.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/CorDebugTypeCreator.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/CorDebugTypeCreator.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/TypeCache.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/TypeCache.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Code/TextEditor/DbgTextViewCodeLocationProviderImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Code/TextEditor/DbgTextViewCodeLocationProviderImpl.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/Extensions.cs](dnSpy/Roslyn/dnSpy.Roslyn/Compiler/Extensions.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/CSharp/CSharpFormatter.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/CSharp/CSharpFormatter.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/CSharp/CSharpTypeFormatter.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/CSharp/CSharpTypeFormatter.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/LanguageFormatter.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/LanguageFormatter.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/VisualBasic/VisualBasicFormatter.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/VisualBasic/VisualBasicFormatter.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/VisualBasic/VisualBasicTypeFormatter.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/VisualBasic/VisualBasicTypeFormatter.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/DbgDotNetValueNodeImpl.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/DbgDotNetValueNodeImpl.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/LanguageValueNodeFactory.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/LanguageValueNodeFactory.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/ReturnValueColumnFormatter.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/ReturnValueColumnFormatter.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/AsmEditor/Compiler/TargetPlatform.cs](dnSpy/dnSpy.Contracts.DnSpy/AsmEditor/Compiler/TargetPlatform.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Decompiler/IMethodDebugService.cs](dnSpy/dnSpy.Contracts.DnSpy/Decompiler/IMethodDebugService.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocViewer/DocumentViewerContent.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocViewer/DocumentViewerContent.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/CachedTextColorsCollection.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/CachedTextColorsCollection.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/FormatterOptions.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/FormatterOptions.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/IDecompiler.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/IDecompiler.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/ISourceVariable.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/ISourceVariable.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/MetadataTextColorProvider.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/MetadataTextColorProvider.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/MethodDebugScope.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/MethodDebugScope.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/MethodDebugScopeBuilder.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/MethodDebugScopeBuilder.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/SourceLocal.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/SourceLocal.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/SourceParameter.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/SourceParameter.cs)
- [dnSpy/dnSpy.Contracts.Logic/Utilities/NuGetPackageLocator.cs](dnSpy/dnSpy.Contracts.Logic/Utilities/NuGetPackageLocator.cs)
- [dnSpy/dnSpy.Decompiler/CSharp/CSharpFormatter.cs](dnSpy/dnSpy.Decompiler/CSharp/CSharpFormatter.cs)
- [dnSpy/dnSpy.Decompiler/DecompilerBase.cs](dnSpy/dnSpy.Decompiler/DecompilerBase.cs)
- [dnSpy/dnSpy.Decompiler/FormatterMethodInfo.cs](dnSpy/dnSpy.Decompiler/FormatterMethodInfo.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/DefaultProjectWriter.cs](dnSpy/dnSpy.Decompiler/MSBuild/DefaultProjectWriter.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/IMSBuildProgressListener.cs](dnSpy/dnSpy.Decompiler/MSBuild/IMSBuildProgressListener.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/IMSBuildProjectWriterLogger.cs](dnSpy/dnSpy.Decompiler/MSBuild/IMSBuildProjectWriterLogger.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/MSBuildProjectCreator.cs](dnSpy/dnSpy.Decompiler/MSBuild/MSBuildProjectCreator.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/Project.cs](dnSpy/dnSpy.Decompiler/MSBuild/Project.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/ProjectCreatorOptions.cs](dnSpy/dnSpy.Decompiler/MSBuild/ProjectCreatorOptions.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/ProjectModuleOptions.cs](dnSpy/dnSpy.Decompiler/MSBuild/ProjectModuleOptions.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/ProjectVersion.cs](dnSpy/dnSpy.Decompiler/MSBuild/ProjectVersion.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/ProjectWriterBase.cs](dnSpy/dnSpy.Decompiler/MSBuild/ProjectWriterBase.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/ResXProjectFile.cs](dnSpy/dnSpy.Decompiler/MSBuild/ResXProjectFile.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/ResXResourceFileWriter.cs](dnSpy/dnSpy.Decompiler/MSBuild/ResXResourceFileWriter.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/SdkProjectWriter.cs](dnSpy/dnSpy.Decompiler/MSBuild/SdkProjectWriter.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/SolutionWriter.cs](dnSpy/dnSpy.Decompiler/MSBuild/SolutionWriter.cs)
- [dnSpy/dnSpy.Decompiler/Properties/AssemblyInfo.cs](dnSpy/dnSpy.Decompiler/Properties/AssemblyInfo.cs)
- [dnSpy/dnSpy.Decompiler/Properties/dnSpy.Decompiler.Resources.Designer.cs](dnSpy/dnSpy.Decompiler/Properties/dnSpy.Decompiler.Resources.Designer.cs)
- [dnSpy/dnSpy.Decompiler/Properties/dnSpy.Decompiler.Resources.resx](dnSpy/dnSpy.Decompiler/Properties/dnSpy.Decompiler.Resources.resx)
- [dnSpy/dnSpy.Decompiler/TargetFrameworkInfo.cs](dnSpy/dnSpy.Decompiler/TargetFrameworkInfo.cs)
- [dnSpy/dnSpy.Decompiler/TargetFrameworkUtils.cs](dnSpy/dnSpy.Decompiler/TargetFrameworkUtils.cs)
- [dnSpy/dnSpy.Decompiler/TypeFormatterUtils.cs](dnSpy/dnSpy.Decompiler/TypeFormatterUtils.cs)
- [dnSpy/dnSpy.Decompiler/Utils/StateMachineHelpers.cs](dnSpy/dnSpy.Decompiler/Utils/StateMachineHelpers.cs)
- [dnSpy/dnSpy.Decompiler/VisualBasic/VisualBasicFormatter.cs](dnSpy/dnSpy.Decompiler/VisualBasic/VisualBasicFormatter.cs)
- [dnSpy/dnSpy/Decompiler/MethodDebugService.cs](dnSpy/dnSpy/Decompiler/MethodDebugService.cs)
- [dnSpy/dnSpy/Documents/Tabs/Dialogs/ExportToProjectDlg.xaml](dnSpy/dnSpy/Documents/Tabs/Dialogs/ExportToProjectDlg.xaml)
- [dnSpy/dnSpy/Documents/Tabs/Dialogs/ExportToProjectVM.cs](dnSpy/dnSpy/Documents/Tabs/Dialogs/ExportToProjectVM.cs)
- [dnSpy/dnSpy/Documents/Tabs/DocViewer/ToolTips/DnlibReferenceDocumentViewerToolTipProvider.cs](dnSpy/dnSpy/Documents/Tabs/DocViewer/ToolTips/DnlibReferenceDocumentViewerToolTipProvider.cs)
- [dnSpy/dnSpy/Hex/Commands/LocalSettingsDlg.xaml](dnSpy/dnSpy/Hex/Commands/LocalSettingsDlg.xaml)
- [dnSpy/dnSpy/Images/DotNetImageService.cs](dnSpy/dnSpy/Images/DotNetImageService.cs)
- [dnSpy/dnSpy/Text/CachedColorsList.cs](dnSpy/dnSpy/Text/CachedColorsList.cs)
- [dnSpy/dnSpy/Text/OffsetAndCachedColors.cs](dnSpy/dnSpy/Text/OffsetAndCachedColors.cs)

</details>



The Decompilation System is the core component of dnSpy that translates compiled .NET assemblies back into human-readable source code. It supports multiple output languages and provides highly configurable decompilation options to produce clean, readable code that closely resembles the original source.

For information about the Assembly Editor which allows modifying decompiled code, see [Assembly Editor](#5).

## Overview

The decompilation system processes .NET assemblies, modules, types, methods, and other members to generate source code in languages including C#, Visual Basic, and IL (Intermediate Language). It employs sophisticated algorithms to transform low-level IL instructions into high-level language constructs like loops, switch statements, exception handling, and C#/VB language features like lambdas, async/await, and LINQ queries.

```mermaid
graph TD
    subgraph "Decompilation System"
        IDecompiler["IDecompiler<br>(IDecompiler.cs)"]
        DecompilerBase["DecompilerBase<br>(DecompilerBase.cs)"]
        Settings["DecompilerSettingsBase<br>(DecompilerSettingsBase.cs)"]
        
        IDecompiler --> DecompilerBase
        DecompilerBase --> CSharp["CSharpDecompiler"]
        DecompilerBase --> VB["VBDecompiler"]
        DecompilerBase --> IL["ILDecompiler"]
        DecompilerBase --> ILAst["ILAstDecompiler"]
        
        Settings --> CSharpVBSettings["CSharpVBDecompilerSettings"]
        Settings --> ILSettings["ILDecompilerSettings"]
        
        CSharpVBSettings --> CSharp
        CSharpVBSettings --> VB
        ILSettings --> IL
    end
    
    Input["dnlib.DotNet entities<br>(ModuleDef, TypeDef, etc)"] --> DecompilerBase
    DecompilerBase --> Output["IDecompilerOutput"]
```

Sources: [dnSpy/dnSpy.Decompiler/DecompilerBase.cs:36-43](), [dnSpy/dnSpy.Contracts.Logic/Decompiler/IDecompiler.cs:34-45](), [dnSpy/dnSpy.Contracts.Logic/Decompiler/DecompilerSettingsBase.cs:32-35]()

## Decompiler Architecture

Each language decompiler follows a common pattern but has language-specific optimizations. The core decompilers are built on the ILSpy decompilation engine, which is integrated into dnSpy.

```mermaid
graph TD
    subgraph "Decompilation Process [DecompilerBase.cs]"
        Input["Input (ModuleDef/TypeDef)"] --> Context["DecompilationContext"]
        Context --> Transform["Language Transforms"]
        Transform --> Formatter["Language Formatter<br>(CSharpFormatter / VisualBasicFormatter)"]
        Formatter --> Output["ITextColorWriter / IDecompilerOutput"]
    end
    
    subgraph "Code Entity Space"
        TypeDef["dnlib.DotNet.TypeDef"]
        MethodDef["dnlib.DotNet.MethodDef"]
    end

    Context -.-> TypeDef
    Context -.-> MethodDef
```

Sources: [dnSpy/dnSpy.Decompiler/DecompilerBase.cs:54-63](), [dnSpy/dnSpy.Decompiler/CSharp/CSharpFormatter.cs:32-149](), [dnSpy/dnSpy.Decompiler/VisualBasic/VisualBasicFormatter.cs:32-146]()

### Key Components

The decompilation system consists of several key components that work together:

#### 1. Decompiler Interface
All decompilers implement the `IDecompiler` interface, providing a common API for the UI and other systems to request decompilation. The `DecompilerBase` abstract class provides common functionality like writing assembly headers, timestamps, and entry point information [dnSpy/dnSpy.Decompiler/DecompilerBase.cs:36-130]().

#### 2. Language-Specific Decompilers
- **C# and VB.NET**: Use the ILSpy-based engine to reconstruct high-level code. For details, see [C# and VB.NET Decompilers](#3.1).
- **IL Disassembler**: Provides a low-level view of the Intermediate Language. For details, see [IL Disassembler](#3.2).

#### 3. Output Pipeline
The system uses `IDecompilerOutput` and `ITextColorWriter` to handle the generated text. This pipeline supports syntax highlighting by associating text segments with `BoxedTextColor` [dnSpy/dnSpy.Decompiler/DecompilerBase.cs:92-103]().

## MSBuild Project Export

dnSpy can export entire assemblies into MSBuild-compatible projects (`.csproj`, `.vbproj`). This involves creating a `Project` object that manages files, resources, and references [dnSpy/dnSpy.Decompiler/MSBuild/Project.cs:33-71]().

- **Solution Writing**: `SolutionWriter` generates `.sln` or `.slnx` files to group multiple exported projects [dnSpy/dnSpy.Decompiler/MSBuild/SolutionWriter.cs:29-63]().
- **SDK Style Projects**: `SdkProjectWriter` handles modern .NET (Core/5+) project formats, including framework monikers and SDK-style references [dnSpy/dnSpy.Decompiler/MSBuild/SdkProjectWriter.cs:31-91]().
- **Resource Handling**: Embedded resources are converted back to `.resx` files using `ResXResourceFileWriter` [dnSpy/dnSpy.Decompiler/MSBuild/ResXResourceFileWriter.cs:35-146]().

Sources: [dnSpy/dnSpy.Decompiler/MSBuild/Project.cs:33-71](), [dnSpy/dnSpy.Decompiler/MSBuild/SolutionWriter.cs:29-63](), [dnSpy/dnSpy.Decompiler/MSBuild/SdkProjectWriter.cs:31-91](), [dnSpy/dnSpy.Decompiler/MSBuild/ResXResourceFileWriter.cs:35-146]()

## Debug Information Mapping

The decompiler generates mappings between the source code and the underlying IL offsets. This is managed by the `IMethodDebugService`, which allows the debugger to find the correct source line for a given instruction pointer [dnSpy/dnSpy/Decompiler/MethodDebugService.cs:53-85]().

- **Source Statements**: `MethodSourceStatement` objects track the `TextSpan` in the decompiled output relative to the `MDToken` of the method [dnSpy/dnSpy/Decompiler/MethodDebugService.cs:78-83]().
- **Position Lookup**: `FindByTextPosition` is used by the UI to resolve breakpoints and current execution points back to code entities [dnSpy/dnSpy/Decompiler/MethodDebugService.cs:87-93]().

Sources: [dnSpy/dnSpy/Decompiler/MethodDebugService.cs:53-93](), [dnSpy/dnSpy.Contracts.DnSpy/Decompiler/IMethodDebugService.cs:32-45]()

## Child Pages
- [C# and VB.NET Decompilers](#3.1) — Detailed view of the ILSpy-based core and AST transformations.
- [IL Disassembler](#3.2) — High-level overview of the IL and BAML decompilation logic.

---

# Page: C# and VB.NET Decompilers

# C# and VB.NET Decompilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [DnSpyCommon.props](DnSpyCommon.props)
- [DnSpyRoslyn.props](DnSpyRoslyn.props)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/BuilderCache.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/BuilderCache.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/CSharpDecompiler.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/CSharpDecompiler.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/IL/ILDecompiler.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/IL/ILDecompiler.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/IL/ILDecompilerUtils.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/IL/ILDecompilerUtils.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/ILAst/ILAstDecompiler.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/ILAst/ILAstDecompiler.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.Designer.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.Designer.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.resx](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.resx)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/CSharpVBDecompilerSettings.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/CSharpVBDecompilerSettings.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILDecompilerSettings.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILDecompilerSettings.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILSettings.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILSettings.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/VisualBasic/VBDecompiler.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/VisualBasic/VBDecompiler.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/IL/SimpleILPrinter.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/IL/SimpleILPrinter.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Settings/CSharpDecompilerSettingsPage.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Settings/CSharpDecompilerSettingsPage.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Settings/DecompilerSettingsImpl.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Settings/DecompilerSettingsImpl.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Settings/ILSettingsImpl.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Settings/ILSettingsImpl.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Themes/wpf.styles.templates.xaml](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Themes/wpf.styles.templates.xaml)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.CanCastTo.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.CanCastTo.cs)
- [build.ps1](build.ps1)
- [dnSpy/Roslyn/dnSpy.Roslyn.CSharp.EditorFeatures/TextStructureNavigation/TextStructureNavigatorProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn.CSharp.EditorFeatures/TextStructureNavigation/TextStructureNavigatorProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/QuickInfo/SemanticQuickInfoProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/QuickInfo/SemanticQuickInfoProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/QuickInfo/SyntacticQuickInfoProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/QuickInfo/SyntacticQuickInfoProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/SmartIndent/CSharpSmartTokenFormatter.cs](dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/SmartIndent/CSharpSmartTokenFormatter.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.EditorFeatures/Extensions/ITextSnapshotLineExtensions.cs](dnSpy/Roslyn/dnSpy.Roslyn.EditorFeatures/Extensions/ITextSnapshotLineExtensions.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.EditorFeatures/SmartIndent/SmartIndent.cs](dnSpy/Roslyn/dnSpy.Roslyn.EditorFeatures/SmartIndent/SmartIndent.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.EditorFeatures/TextStructureNavigation/AbstractTextStructureNavigatorProvider.TextStructureNavigator.cs](dnSpy/Roslyn/dnSpy.Roslyn.EditorFeatures/TextStructureNavigation/AbstractTextStructureNavigatorProvider.TextStructureNavigator.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.EditorFeatures/TextStructureNavigation/AbstractTextStructureNavigatorProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn.EditorFeatures/TextStructureNavigation/AbstractTextStructureNavigatorProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/GlyphExtensions.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/GlyphExtensions.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/QuickInfo/Providers/AbstractSemanticQuickInfoProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/QuickInfo/Providers/AbstractSemanticQuickInfoProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/RoslynGlyph.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/RoslynGlyph.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/SignatureHelp/SignatureHelpItems.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/SignatureHelp/SignatureHelpItems.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/SignatureHelp/SignatureHelpService.Roslyn.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/SignatureHelp/SignatureHelpService.Roslyn.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/SignatureHelp/SignatureHelpService.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/SignatureHelp/SignatureHelpService.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/SmartIndent/IIndentationService.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/SmartIndent/IIndentationService.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/SmartIndent/IndentationOptions.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/SmartIndent/IndentationOptions.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/SmartIndent/IndentationResult.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/SmartIndent/IndentationResult.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.VisualBasic.EditorFeatures/TextStructureNavigation/TextStructureNavigatorProvider.vb](dnSpy/Roslyn/dnSpy.Roslyn.VisualBasic.EditorFeatures/TextStructureNavigation/TextStructureNavigatorProvider.vb)
- [dnSpy/Roslyn/dnSpy.Roslyn.VisualBasic.Internal/SmartIndent/VisualBasicSmartTokenFormatter.vb](dnSpy/Roslyn/dnSpy.Roslyn.VisualBasic.Internal/SmartIndent/VisualBasicSmartTokenFormatter.vb)
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/RoslynLanguageCompiler.cs](dnSpy/Roslyn/dnSpy.Roslyn/Compiler/RoslynLanguageCompiler.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ExpressionCompiler/CSharp/CSharpExpressionCompiler.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ExpressionCompiler/CSharp/CSharpExpressionCompiler.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ExpressionCompiler/LanguageExpressionCompiler.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ExpressionCompiler/LanguageExpressionCompiler.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ExpressionCompiler/VisualBasic/VisualBasicExpressionCompiler.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ExpressionCompiler/VisualBasic/VisualBasicExpressionCompiler.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Glyphs/GlyphHelper.cs](dnSpy/Roslyn/dnSpy.Roslyn/Glyphs/GlyphHelper.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/DecompilerOptionConstants.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/DecompilerOptionConstants.cs)
- [dnSpy/dnSpy/app.config](dnSpy/dnSpy/app.config)

</details>



## Introduction

The C# and VB.NET decompilers form a critical part of the dnSpy toolchain, enabling the reverse-engineering of compiled .NET assemblies into human-readable source code in C# or VB.NET. They are built on top of the ILSpy decompilation core, extending its capabilities with a rich abstract syntax tree (AST) construction, transformation pipeline, and integration with Roslyn-based language services for interactive editing features such as smart indentation, quick info, and signature help. This page details the internal implementation, architecture, data flow, and key classes involved in these decompilers.

---

## Decompiler Architecture

The decompilation system is divided into two language-specific decompilers for C# and Visual Basic .NET, both leveraging a shared foundational core and transformation pipeline provided by ILSpy.

```mermaid
graph TD
    subgraph "Common Foundation"
        DB["DecompilerBase"]
        Settings["CSharpVBDecompilerSettings"]
        BuilderCache["BuilderCache"]
        AstBuilder["AstBuilder"]
        TransformPipeline["Transformation Pipeline"]
    end
    
    subgraph "Language-Specific Decompilers"
        CSharp["CSharpDecompiler"]
        VB["VBDecompiler"]
    end

    subgraph "Output Generation"
        CodeGen["Code Generation"]
        CSOutput["C# Source Code"]
        VBOutput["VB.NET Source Code"]
    end

    DB --> CSharp
    DB --> VB
    Settings --> CSharp
    Settings --> VB
    BuilderCache --> CSharp
    BuilderCache --> VB
    CSharp --> AstBuilder
    VB --> AstBuilder
    AstBuilder --> TransformPipeline
    TransformPipeline --> CodeGen
    CodeGen --> CSOutput
    CodeGen --> VBOutput
```

- **DecompilerBase**: Abstract base class providing common decompilation infrastructure.
- **CSharpVBDecompilerSettings**: Encapsulates shared and language-specific settings.
- **BuilderCache**: Manages pooling and reuse of resources during AST building.
- **AstBuilder**: Constructs the initial syntax tree from IL.
- **Transformation Pipeline**: Series of AST transformations to reconstruct high-level constructs.
- **Code Generation**: Produces language-specific source code output.

Sources:
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/CSharpDecompiler.cs:37-159]().
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/VisualBasic/VBDecompiler.cs:37-179]().
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/BuilderCache.cs:10-90]().

---

## Decompiler Providers and Initialization

Both language decompilers expose `DecompilerProvider` classes which register them into the dnSpy ecosystem, creating configured instances on demand with shared settings:

```mermaid
graph TD
    SettingsService["DecompilerSettingsService"]
    CSharpProvider["CSharp.DecompilerProvider"]
    VBProvider["VisualBasic.DecompilerProvider"]
    CSharpDecompiler["CSharpDecompiler"]
    VBDecompiler["VBDecompiler"]

    SettingsService --> CSharpProvider
    SettingsService --> VBProvider
    CSharpProvider --> CSharpDecompiler
    VBProvider --> VBDecompiler
```

- `DecompilerSettingsService` supplies central access to decompiler options.
- Providers initialize decompiler instances with the settings service.
- The decompilers are then registered as language extensions within dnSpy (e.g., invoked by dnSpy.Console).

Sources:
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/CSharpDecompiler.cs:37-58]().
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/VisualBasic/VBDecompiler.cs:37-54]().

---

## Decompilation Workflow

The core workflow for decompiling any method, type, or assembly is:

```mermaid
sequenceDiagram
    participant User
    participant Decompiler as "CSharpDecompiler/VBDecompiler"
    participant Builder as "AstBuilder"
    participant Transformer as "Transformation Pipeline"
    participant Generator as "Code Generator"
    participant Output as "IDecompilerOutput"

    User->>Decompiler: Decompile(member, Output, context)
    Decompiler->>Builder: Create and Configure AstBuilderState
    Builder->>Builder: Add IL Nodes for member
    Builder->>Transformer: Apply AST transformations
    Transformer->>Generator: Generate language-specific output
    Generator->>Output: Write source code text
```

- The decompiler creates an `AstBuilderState` referencing the IL and user settings.
- AST builder parses IL instructions into an initial syntax tree.
- The transformation pipeline applies multiple passes (e.g., anonymous delegates, async/await, iterators) to convert IL to high-level language constructs.
- The final AST is rendered as formatted source code.

Sources:
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/CSharpDecompiler.cs:112-130]().
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/VisualBasic/VBDecompiler.cs:130-140]().

---

## Key Classes and Their Roles

### `CSharpDecompiler` & `VBDecompiler`

Both inherit from `DecompilerBase` and override methods to decompile various kinds of members:

- `Decompile(MethodDef method, IDecompilerOutput output, DecompilationContext ctx)`
- `Decompile(TypeDef type, IDecompilerOutput output, DecompilationContext ctx)`
- `Decompile(AssemblyDef assembly, IDecompilerOutput output, DecompilationContext ctx)`

They handle code-generation logic specific to C# or VB.NET, manage AST creation, transformation triggering, and output emission.

### `BuilderCache` and `AstBuilderState`

- `BuilderCache` pools `AstBuilderState` instances to reduce garbage collection overhead.
- `AstBuilderState` holds the main state for AST creation, including the AST builder, method caches, and settings.

```mermaid
graph TD
    Context["DecompilationContext"]
    Cache["BuilderCache"]
    State["AstBuilderState"]
    AstBuilder["AstBuilder"]

    Context -->|Stores| Cache
    Cache -->|Provides pooled instances| State
    State -->|Holds| AstBuilder
```

This design ensures efficient reuse during large batch decompilations or interactive editing.

Sources:
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/CSharpDecompiler.cs:310-321]().
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/BuilderCache.cs:10-90]().

---

## Decompiler Settings

### Shared Settings: `CSharpVBDecompilerSettings`

These settings control many aspects of decompilation behaviors, such as:

| Category              | Sample Options                                          | Purpose                                           |
|-----------------------|---------------------------------------------------------|--------------------------------------------------|
| Language Features     | `AnonymousMethods`, `YieldReturn`, `AsyncAwait`          | Enable/Disable detection of specific constructs  |
| Code Style            | `OneCustomAttributePerLine`, `FullyQualifyAllTypes`     | Control formatting and qualification of code     |
| Documentation         | `ShowXmlDocumentation`, `ShowCompilerGeneratedMembers` | Whether to display XML doc comments, generated code |
| Debug Symbols         | `UseDebugSymbols`, `UseDebugSymbolsForMember`           | Use variable names and info from PDB symbols     |
| Optimization          | `RemoveEmptyDefaultConstructors`, `UseSourceCodeOrder`  | AST cleanup and ordering transformations         |

### Settings UI Integration

The settings are exposed to users mainly via the `CSharpDecompilerSettingsPage` UI, using WPF templates from a `.xaml` resource file for consistent binding and presentation.

```mermaid
graph TD
    SettingsUI["CSharpDecompilerSettingsPage"]
    WPFTemplates["wpf.styles.templates.xaml"]
    SettingBackend["CSharpVBDecompilerSettings"]
    Constants["DecompilerOptionConstants"]
    Impl["DecompilerSettingsImpl"]

    SettingsUI -->|Binds| SettingBackend
    SettingBackend -->|Uses| Constants
    SettingBackend <--> Impl
    SettingsUI <--|Uses Styles| WPFTemplates
```

This setup ensures settings persistence, validation, and user-friendly configuration options.

Sources:
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/CSharpVBDecompilerSettings.cs:20-280]().
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Settings/CSharpDecompilerSettingsPage.cs:19-204]().
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Themes/wpf.styles.templates.xaml:1-63]().

---

## AST Transformation Pipeline

An essential part of producing readable code is the multi-stage transformation of the initial AST. The pipeline includes:

- **Anonymous Methods Transform**: Converts compiler-generated delegates back to lambdas or anonymous methods.
- **Yield Return Transform**: Rewrites iterator state machine IL patterns back to `yield return` syntax.
- **Async/Await Transform**: Converts async state machine IL into `async` and `await` keywords.
- **Automatic Properties/Events Transforms**: Replaces explicit backing fields with auto-implemented properties/events.
- **Control Flow and Expression Simplifications**: Lowers IL branching and load/store ops to high-level control constructs and expressions.

```mermaid
graph LR
    ILCode["IL Bytecode"] --> RawAST["Initial AST"]
    
    subgraph "AST Transformations"
        RawAST --> AnonMethods["Anonymous Methods Transform"]
        AnonMethods --> Iterator["Yield Return Transform"]
        Iterator --> AsyncAwait["Async/Await Transform"]
        AsyncAwait --> AutoProps["Automatic Properties Transform"]
        AutoProps --> AutoEvents["Automatic Events Transform"]
        AutoEvents --> ControlFlow["Control Flow Simplifications"]
        ControlFlow --> ExprSimplify["Expression Optimizations"]
    end

    ExprSimplify --> FinalAST["Transformed AST"]
    FinalAST --> SourceCodeGen["Code Generation"]
```

Sources:
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/CSharpDecompiler.cs:240-250]().
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/VisualBasic/VBDecompiler.cs:190-210]().

---

## Roslyn-Based Language Services

dnSpy integrates Roslyn's language services to provide smart editing assistance on the decompiled source code:

- **Smart Indent**: Calculates the correct indentation level based on syntax and block structure.
- **Quick Info**: Shows tooltips with type/method info when hovering or requesting help.
- **Signature Help**: Displays method parameter info while typing call arguments.

These language services are backed by dnSpy's Roslyn integration layers, which compile snippets for debugging and editing purposes.

```mermaid
graph LR
    RoslynCompiler["RoslynLanguageCompiler (C# / VB.NET)"]
    CodeEditor["Code Editor TextView"]
    SmartIndent["SmartIndent Service"]
    QuickInfo["QuickInfo Provider"]
    SigHelp["SignatureHelp Provider"]

    CodeEditor --> SmartIndent
    CodeEditor --> QuickInfo
    CodeEditor --> SigHelp
    SmartIndent --> RoslynCompiler
    QuickInfo --> RoslynCompiler
    SigHelp --> RoslynCompiler
```

This Roslyn infrastructure also handles compilation of code edits and expression evaluations during debugging sessions.

Sources:
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/RoslynLanguageCompiler.cs:40-600]().
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/SmartIndent/SmartIndent.cs:10-200]() (not shown fully above, but referenced).
- [dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/QuickInfo/SemanticQuickInfoProvider.cs]().
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/SignatureHelp/SignatureHelpService.Roslyn.cs]().

---

## Integration with dnSpy Debugger and Assembly Editor

The decompilers generate debug information compatible with dnSpy's debugger to enable stepping through decompiled code:

- `MethodDebugInfo` and `MethodDebugInfoBuilder` classes annotate AST nodes with source spans.
- Debugger uses this metadata for breakpoints and variable inspection.

The decompilers also support specialized editing modes:

| Mode                        | Purpose                                               |
|-----------------------------|-------------------------------------------------------|
| `DecompilePartialType`       | Generate partial class/type definitions for editing   |
| `DecompileTypeMethods`       | Decompile specific methods while stubbing others      |
| `DecompileAssemblyInfo`      | Decompile assembly-level attributes and metadata      |

These modes facilitate direct assembly editing in dnSpy.

Sources:
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/MethodDebugInfo.cs:10-200]() (not fully shown here).
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/DecompilePartialTransform.cs]() (not fully shown).
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/DecompileTypeMethodsTransform.cs]() (not fully shown).

---

## Summary

The C# and VB.NET decompilers in dnSpy are based on a shared ILSpy-driven decompilation core enhanced by robust language-specific implementations and a powerful AST transformation pipeline. They support extensive configuration through shared settings, enable interactive source-level debugging features via detailed debug info generation, and integrate advanced Roslyn language services for smooth editing experiences. This modular architecture allows dnSpy to convert IL code into highly readable C# or VB.NET code suitable for analysis, debugging, and editing.

---

# References and Sources

- `Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/CSharpDecompiler.cs` [37-159](), [112-130](), [310-324]()
- `Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/VisualBasic/VBDecompiler.cs` [37-179](), [130-140](), [91-98]()
- `Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/BuilderCache.cs` [10-90]()
- `Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/CSharpVBDecompilerSettings.cs` [20-280]()
- `Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Settings/CSharpDecompilerSettingsPage.cs` [19-204]()
- `Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Themes/wpf.styles.templates.xaml` [1-63]()
- `dnSpy/Roslyn/dnSpy.Roslyn/Compiler/RoslynLanguageCompiler.cs` [40-600]()
- `dnSpy/Roslyn/dnSpy.Roslyn.Debugger.ExpressionCompiler/LanguageExpressionCompiler.cs` [58-163]()
- `dnSpy/Roslyn/dnSpy.Roslyn.Debugger.ExpressionCompiler/CSharp/CSharpExpressionCompiler.cs` [38-124]()
- `dnSpy/Roslyn/dnSpy.Roslyn.Debugger.ExpressionCompiler/VisualBasic/VisualBasicExpressionCompiler.cs` [38-112]()
- `Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/ILAst/ILAstDecompiler.cs` (for ILAst integration)
- `dnSpy/dnSpy.Contracts.Logic/Decompiler/MethodDebugInfo.cs` and related (conceptual references)

---

# Page: IL Disassembler

# IL Disassembler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extensions/Examples/Example1.Extension/Example1.Extension.csproj](Extensions/Examples/Example1.Extension/Example1.Extension.csproj)
- [Extensions/Examples/Example2.Extension/DocumentViewerToolTipProvider.cs](Extensions/Examples/Example2.Extension/DocumentViewerToolTipProvider.cs)
- [Extensions/Examples/Example2.Extension/Example2.Extension.csproj](Extensions/Examples/Example2.Extension/Example2.Extension.csproj)
- [Extensions/Examples/Example2.Extension/HexColorizer.cs](Extensions/Examples/Example2.Extension/HexColorizer.cs)
- [Extensions/Examples/Example2.Extension/README.md](Extensions/Examples/Example2.Extension/README.md)
- [Extensions/Examples/Example2.Extension/TreeViewNodeColorizer.cs](Extensions/Examples/Example2.Extension/TreeViewNodeColorizer.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/BuilderCache.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/BuilderCache.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/CSharpDecompiler.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/CSharpDecompiler.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/IL/ILDecompiler.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/IL/ILDecompiler.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/IL/ILDecompilerUtils.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/IL/ILDecompilerUtils.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/ILAst/ILAstDecompiler.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/ILAst/ILAstDecompiler.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.Designer.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.Designer.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.resx](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.resx)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/CSharpVBDecompilerSettings.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/CSharpVBDecompilerSettings.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILDecompilerSettings.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILDecompilerSettings.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILSettings.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILSettings.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/VisualBasic/VBDecompiler.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/VisualBasic/VBDecompiler.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/IL/SimpleILPrinter.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/IL/SimpleILPrinter.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Settings/CSharpDecompilerSettingsPage.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Settings/CSharpDecompilerSettingsPage.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Settings/DecompilerSettingsImpl.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Settings/DecompilerSettingsImpl.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Settings/ILSettingsImpl.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Settings/ILSettingsImpl.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Themes/wpf.styles.templates.xaml](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Themes/wpf.styles.templates.xaml)
- [Extensions/dnSpy.BamlDecompiler/Annotations.cs](Extensions/dnSpy.BamlDecompiler/Annotations.cs)
- [Extensions/dnSpy.BamlDecompiler/Baml/BamlUtils.cs](Extensions/dnSpy.BamlDecompiler/Baml/BamlUtils.cs)
- [Extensions/dnSpy.BamlDecompiler/BamlDisassembler.cs](Extensions/dnSpy.BamlDecompiler/BamlDisassembler.cs)
- [Extensions/dnSpy.BamlDecompiler/BamlToolTipProvider.cs](Extensions/dnSpy.BamlDecompiler/BamlToolTipProvider.cs)
- [Extensions/dnSpy.BamlDecompiler/DummyAssemblyRefFinder.cs](Extensions/dnSpy.BamlDecompiler/DummyAssemblyRefFinder.cs)
- [Extensions/dnSpy.BamlDecompiler/Handlers/Records/ConstructorParameterTypeHandler.cs](Extensions/dnSpy.BamlDecompiler/Handlers/Records/ConstructorParameterTypeHandler.cs)
- [Extensions/dnSpy.BamlDecompiler/Handlers/Records/DefAttributeKeyTypeHandler.cs](Extensions/dnSpy.BamlDecompiler/Handlers/Records/DefAttributeKeyTypeHandler.cs)
- [Extensions/dnSpy.BamlDecompiler/Handlers/Records/OptimizedStaticResourceHandler.cs](Extensions/dnSpy.BamlDecompiler/Handlers/Records/OptimizedStaticResourceHandler.cs)
- [Extensions/dnSpy.BamlDecompiler/Handlers/Records/PropertyCustomHandler.cs](Extensions/dnSpy.BamlDecompiler/Handlers/Records/PropertyCustomHandler.cs)
- [Extensions/dnSpy.BamlDecompiler/Handlers/Records/PropertyHandler.cs](Extensions/dnSpy.BamlDecompiler/Handlers/Records/PropertyHandler.cs)
- [Extensions/dnSpy.BamlDecompiler/Handlers/Records/PropertyTypeReferenceHandler.cs](Extensions/dnSpy.BamlDecompiler/Handlers/Records/PropertyTypeReferenceHandler.cs)
- [Extensions/dnSpy.BamlDecompiler/Handlers/Records/PropertyWithExtensionHandler.cs](Extensions/dnSpy.BamlDecompiler/Handlers/Records/PropertyWithExtensionHandler.cs)
- [Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.Designer.cs](Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.Designer.cs)
- [Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.cs.resx](Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.cs.resx)
- [Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.de.resx](Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.de.resx)
- [Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.es-ES.resx](Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.es-ES.resx)
- [Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.fa.resx](Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.fa.resx)
- [Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.fr.resx](Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.fr.resx)
- [Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.hu.resx](Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.hu.resx)
- [Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.it.resx](Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.it.resx)
- [Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.pt-BR.resx](Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.pt-BR.resx)
- [Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.pt-PT.resx](Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.pt-PT.resx)
- [Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.resx](Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.resx)
- [Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.ru.resx](Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.ru.resx)
- [Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.tr.resx](Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.tr.resx)
- [Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.zh-CN.resx](Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.zh-CN.resx)
- [Extensions/dnSpy.BamlDecompiler/Rewrite/ConnectionIdRewritePass.cs](Extensions/dnSpy.BamlDecompiler/Rewrite/ConnectionIdRewritePass.cs)
- [Extensions/dnSpy.BamlDecompiler/Rewrite/MarkupExtensionRewritePass.cs](Extensions/dnSpy.BamlDecompiler/Rewrite/MarkupExtensionRewritePass.cs)
- [Extensions/dnSpy.BamlDecompiler/Rewrite/XClassRewritePass.cs](Extensions/dnSpy.BamlDecompiler/Rewrite/XClassRewritePass.cs)
- [Extensions/dnSpy.BamlDecompiler/Xaml/XamlExtension.cs](Extensions/dnSpy.BamlDecompiler/Xaml/XamlExtension.cs)
- [Extensions/dnSpy.BamlDecompiler/Xaml/XamlMemberName.cs](Extensions/dnSpy.BamlDecompiler/Xaml/XamlMemberName.cs)
- [Extensions/dnSpy.BamlDecompiler/Xaml/XamlProperty.cs](Extensions/dnSpy.BamlDecompiler/Xaml/XamlProperty.cs)
- [Extensions/dnSpy.BamlDecompiler/Xaml/XamlPropertyKind.cs](Extensions/dnSpy.BamlDecompiler/Xaml/XamlPropertyKind.cs)
- [Extensions/dnSpy.BamlDecompiler/Xaml/XamlType.cs](Extensions/dnSpy.BamlDecompiler/Xaml/XamlType.cs)
- [Extensions/dnSpy.BamlDecompiler/Xaml/XamlUtils.cs](Extensions/dnSpy.BamlDecompiler/Xaml/XamlUtils.cs)
- [Extensions/dnSpy.BamlDecompiler/XamlContext.cs](Extensions/dnSpy.BamlDecompiler/XamlContext.cs)
- [Extensions/dnSpy.BamlDecompiler/XamlOutputCreator.cs](Extensions/dnSpy.BamlDecompiler/XamlOutputCreator.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.CanCastTo.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.CanCastTo.cs)
- [Extensions/dnSpy.Scripting.Roslyn/Properties/dnSpy.Scripting.Roslyn.Resources.ru.resx](Extensions/dnSpy.Scripting.Roslyn/Properties/dnSpy.Scripting.Roslyn.Resources.ru.resx)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexSpanSelectionFlags.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/HexSpanSelectionFlags.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/BamlDecompilerOptions.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/BamlDecompilerOptions.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/DecompilerOptionConstants.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/DecompilerOptionConstants.cs)
- [dnSpy/dnSpy/Documents/Tabs/DocViewer/XmlParser.XamlAttributeParser.cs](dnSpy/dnSpy/Documents/Tabs/DocViewer/XmlParser.XamlAttributeParser.cs)
- [dnSpy/dnSpy/Hex/Editor/Search/HexMarkerTagger.cs](dnSpy/dnSpy/Hex/Editor/Search/HexMarkerTagger.cs)

</details>



The IL Disassembler is a core component of dnSpy that provides the ability to view the low-level Intermediate Language (IL) code of .NET assemblies. This component allows developers to examine the compiled IL instructions of methods, analyze assemblies at the bytecode level, and understand how high-level code constructs are translated into IL operations.

For information about higher-level decompilation to C# or Visual Basic, see [C# and VB.NET Decompilers](#3.1).

## Architecture

The IL Disassembler is implemented as a decompiler option within dnSpy's decompilation system. It uses the `ReflectionDisassembler` class to parse and format IL code for display.

### IL Disassembly Component Space
```mermaid
flowchart TB
    subgraph "dnSpy.Decompiler.ILSpy.Core.IL"
        ILDecompiler["ILDecompiler"]
        ReflectionDisassembler["ReflectionDisassembler"]
    end

    subgraph "dnSpy.Decompiler.ILSpy.Core.Settings"
        ILSettings["ILSettings"]
        ILDecompilerSettings["ILDecompilerSettings"]
    end
    
    ILDecompiler --> ReflectionDisassembler
    ILDecompiler --> ILDecompilerSettings
    ILDecompilerSettings --> ILSettings
    
    subgraph "dnSpy.Contracts.Decompiler"
        IDecompiler["IDecompiler interface"]
        DecompilerBase["DecompilerBase"]
    end
    
    ILDecompiler --|> DecompilerBase
    DecompilerBase ..|> IDecompiler
```
Sources: [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/IL/ILDecompiler.cs:33-50](), [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILSettings.cs:25-36](), [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILDecompilerSettings.cs:26-30]()

The main components of the IL Disassembler are:

1.  **ILDecompiler**: The main class implementing the decompiler interface which handles disassembly requests for various .NET elements [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/IL/ILDecompiler.cs:60-65]().
2.  **ILSettings**: Holds the user-configurable settings for the IL decompiler, such as showing IL bytes or comments [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILSettings.cs:38-132]().
3.  **ILDecompilerSettings**: Wraps `ILSettings` and implements the `DecompilerSettingsBase` abstract class [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILDecompilerSettings.cs:26-35]().
4.  **ReflectionDisassembler**: Performs the actual disassembly of IL code from metadata.

## ILAst Debug Pipeline

dnSpy includes a specialized version of the IL disassembler for viewing the **ILAst** (Intermediate Language Abstract Syntax Tree). This is primarily used for debugging the decompiler itself, allowing developers to see the state of the code at various stages of the optimization pipeline.

### ILAst Transformation Pipeline
```mermaid
sequenceDiagram
    participant P as ILAstDecompiler
    participant B as ILAstBuilder
    participant O as ILAstOptimizer
    participant Out as IDecompilerOutput

    P->>B: Build(method, inlineVariables, context)
    B-->>P: Returns ILBlock (Initial ILAst)
    
    alt If abortBeforeStep is set
        P->>O: Optimize(context, ilMethod, ..., abortBeforeStep)
        Note over O: Runs transforms until specified step
        O-->>P: Returns partially optimized ILAst
    end

    P->>Out: node.WriteTo(output, builder)
```
Sources: [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/ILAst/ILAstDecompiler.cs:95-112](), [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/ILAst/ILAstDecompiler.cs:156-160]()

The `ILAstDecompiler` allows for "stepping" through decompilation. In `DEBUG` builds, dnSpy generates multiple decompiler instances, each configured with a `transformAbortCondition` that stops the `TransformationPipeline` at a specific `IAstTransform` [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/CSharpDecompiler.cs:80-101]().

## BAML Decompiler (WPF XAML)

For WPF applications, dnSpy includes a BAML (Binary XAML) decompiler. BAML is the compiled binary format of XAML files stored as resources in .NET assemblies.

### BAML Data Flow
```mermaid
flowchart LR
    subgraph "Input"
        BAMLRecs["BamlRecord Stream"]
    end

    subgraph "Processing Space"
        XamlCtx["XamlContext"]
        NodeMap["BamlBlockNode Map"]
        ConnPass["ConnectionIdRewritePass"]
        MarkupPass["MarkupExtensionRewritePass"]
    end

    subgraph "Output"
        XDoc["XDocument (XAML)"]
    end

    BAMLRecs --> XamlCtx
    XamlCtx --> NodeMap
    NodeMap --> ConnPass
    ConnPass --> MarkupPass
    MarkupPass --> XDoc
```
Sources: [Extensions/dnSpy.BamlDecompiler/XamlContext.cs:55-67](), [Extensions/dnSpy.BamlDecompiler/Rewrite/ConnectionIdRewritePass.cs:50-77]()

### Key BAML Components:
*   **XamlContext**: Manages the mapping between BAML record IDs and .NET types/properties [Extensions/dnSpy.BamlDecompiler/XamlContext.cs:92-151]().
*   **ConnectionIdRewritePass**: Resolves `ConnectionId` attributes back to their original event handlers or field names by analyzing the `IComponentConnector.Connect` method in the code-behind [Extensions/dnSpy.BamlDecompiler/Rewrite/ConnectionIdRewritePass.cs:59-64]().
*   **XamlProperty**: A helper class that attempts to resolve BAML attributes to actual `PropertyDef`, `FieldDef`, or `EventDef` members in the assembly [Extensions/dnSpy.BamlDecompiler/Xaml/XamlProperty.cs:45-64]().

## Settings and Customization

The IL Disassembler behavior is governed by `ILSettings`, which allows toggling various metadata and instruction details.

| Setting | Code Property | Description |
| :--- | :--- | :--- |
| Show IL Bytes | `ShowILBytes` | Displays the raw hex bytes for each opcode [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILSettings.cs:74-84](). |
| Show Tokens/RVA | `ShowTokenAndRvaComments` | Adds comments showing Metadata Tokens and Relative Virtual Addresses [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILSettings.cs:62-72](). |
| Hex Numbers | `HexadecimalNumbers` | Formats numeric operands as hex instead of decimal [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILSettings.cs:122-132](). |
| Sort Members | `SortMembers` | Reorders members alphabetically in the output [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILSettings.cs:86-96](). |

Sources: [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILSettings.cs:38-132]()

## Implementation Details

The disassembler integrates with the `IDecompiler` system, which routes requests based on the selected language in the UI. When `ILDecompiler.Decompile` is called for a method, it:
1.  Initializes a `ReflectionDisassembler`.
2.  Optionally writes XML documentation using `WriteXmlDoc` [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/IL/ILDecompiler.cs:102-120]().
3.  Iterates through the method body instructions, formatting them according to `ILSettings`.

For ILAst disassembly, the `ILAstDecompiler` retrieves all variables from the `ILBlock` and writes their type signatures using `ILNameSyntax.ShortTypeName` [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/ILAst/ILAstDecompiler.cs:125-140]().

Sources: [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/IL/ILDecompiler.cs:82-120](), [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/ILAst/ILAstDecompiler.cs:125-151]()

---

# Page: Debugger System

# Debugger System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdDispatcher.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdDispatcher.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdObject.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdObject.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebugMenuCommands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebugMenuCommands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/Debugger.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/Debugger.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebuggerImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebuggerImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DocumentViewerCommands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DocumentViewerCommands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/KeyboardShortcutCommands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/KeyboardShortcutCommands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/ToolbarButtonCommands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/ToolbarButtonCommands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Disassembly/Commands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Disassembly/Commands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Disassembly/DisassemblyOperations.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Disassembly/DisassemblyOperations.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgAppDomainImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgAppDomainImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgEngineAppDomainImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgEngineAppDomainImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgEngineModuleImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgEngineModuleImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgEngineThreadImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgEngineThreadImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgModuleImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgModuleImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgObjectFactoryImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgObjectFactoryImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgThreadImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgThreadImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/dnSpy.Debugger.Resources.Designer.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/dnSpy.Debugger.Resources.Designer.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/dnSpy.Debugger.Resources.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/dnSpy.Debugger.Resources.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Settings/DebuggerAppSettingsPage.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Settings/DebuggerAppSettingsPage.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Settings/DebuggerSettingsImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Settings/DebuggerSettingsImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/TheExtension.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/TheExtension.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Themes/wpf.styles.templates.xaml](Extensions/dnSpy.Debugger/dnSpy.Debugger/Themes/wpf.styles.templates.xaml)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/FormatterUtils.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/FormatterUtils.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModuleFormatter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModuleFormatter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModulesSaver.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModulesSaver.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/dnSpy.Debugger.csproj](Extensions/dnSpy.Debugger/dnSpy.Debugger/dnSpy.Debugger.csproj)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet.CorDebug/dnSpy.Contracts.Debugger.DotNet.CorDebug.csproj](dnSpy/dnSpy.Contracts.Debugger.DotNet.CorDebug/dnSpy.Contracts.Debugger.DotNet.CorDebug.csproj)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet.Mono/dnSpy.Contracts.Debugger.DotNet.Mono.csproj](dnSpy/dnSpy.Contracts.Debugger.DotNet.Mono/dnSpy.Contracts.Debugger.DotNet.Mono.csproj)
- [dnSpy/dnSpy.Contracts.Debugger/DbgAppDomain.cs](dnSpy/dnSpy.Contracts.Debugger/DbgAppDomain.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs](dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgMessageEventArgs.cs](dnSpy/dnSpy.Contracts.Debugger/DbgMessageEventArgs.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgModule.cs](dnSpy/dnSpy.Contracts.Debugger/DbgModule.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgObject.cs](dnSpy/dnSpy.Contracts.Debugger/DbgObject.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgRuntime.cs](dnSpy/dnSpy.Contracts.Debugger/DbgRuntime.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgThread.cs](dnSpy/dnSpy.Contracts.Debugger/DbgThread.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DebuggerSettings.cs](dnSpy/dnSpy.Contracts.Debugger/DebuggerSettings.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngine.cs](dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngine.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineAppDomain.cs](dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineAppDomain.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineMessage.cs](dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineMessage.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineMessageKind.cs](dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineMessageKind.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineModule.cs](dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineModule.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineThread.cs](dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineThread.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgObjectFactory.cs](dnSpy/dnSpy.Contracts.Debugger/Engine/DbgObjectFactory.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Evaluation/DbgValueNodeEvaluationOptions.cs](dnSpy/dnSpy.Contracts.Debugger/Evaluation/DbgValueNodeEvaluationOptions.cs)
- [dnSpy/dnSpy.Contracts.Debugger/dnSpy.Contracts.Debugger.csproj](dnSpy/dnSpy.Contracts.Debugger/dnSpy.Contracts.Debugger.csproj)
- [dnSpy/dnSpy.Contracts.DnSpy/Bookmarks/BMObject.cs](dnSpy/dnSpy.Contracts.DnSpy/Bookmarks/BMObject.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Bookmarks/Bookmark.cs](dnSpy/dnSpy.Contracts.DnSpy/Bookmarks/Bookmark.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Bookmarks/BookmarkLocationFormatter.cs](dnSpy/dnSpy.Contracts.DnSpy/Bookmarks/BookmarkLocationFormatter.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Bookmarks/BookmarkSettings.cs](dnSpy/dnSpy.Contracts.DnSpy/Bookmarks/BookmarkSettings.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Bookmarks/BookmarksService.cs](dnSpy/dnSpy.Contracts.DnSpy/Bookmarks/BookmarksService.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocViewer/ToolTips/IDocumentViewerToolTipProvider.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocViewer/ToolTips/IDocumentViewerToolTipProvider.cs)
- [dnSpy/dnSpy/Bookmarks/DotNet/BookmarkFormatterService.cs](dnSpy/dnSpy/Bookmarks/DotNet/BookmarkFormatterService.cs)
- [dnSpy/dnSpy/Bookmarks/DotNet/BookmarkLocationFormatterProviderImpl.cs](dnSpy/dnSpy/Bookmarks/DotNet/BookmarkLocationFormatterProviderImpl.cs)
- [dnSpy/dnSpy/Bookmarks/DotNet/BookmarkLocationSerializerImpl.cs](dnSpy/dnSpy/Bookmarks/DotNet/BookmarkLocationSerializerImpl.cs)
- [dnSpy/dnSpy/Bookmarks/DotNet/DotNetBookmarkFactoryImpl.cs](dnSpy/dnSpy/Bookmarks/DotNet/DotNetBookmarkFactoryImpl.cs)
- [dnSpy/dnSpy/Bookmarks/DotNet/DotNetBookmarkLocationFactory.cs](dnSpy/dnSpy/Bookmarks/DotNet/DotNetBookmarkLocationFactory.cs)
- [dnSpy/dnSpy/Bookmarks/DotNet/DotNetBookmarkLocationFormatter.cs](dnSpy/dnSpy/Bookmarks/DotNet/DotNetBookmarkLocationFormatter.cs)
- [dnSpy/dnSpy/Bookmarks/DotNet/DotNetMethodBodyBookmarkLocationImpl.cs](dnSpy/dnSpy/Bookmarks/DotNet/DotNetMethodBodyBookmarkLocationImpl.cs)
- [dnSpy/dnSpy/Bookmarks/DotNet/DotNetTokenBookmarkLocationImpl.cs](dnSpy/dnSpy/Bookmarks/DotNet/DotNetTokenBookmarkLocationImpl.cs)
- [dnSpy/dnSpy/Bookmarks/DotNet/IDotNetBookmarkLocation.cs](dnSpy/dnSpy/Bookmarks/DotNet/IDotNetBookmarkLocation.cs)
- [dnSpy/dnSpy/Bookmarks/DotNet/TextEditor/TextViewDotNetMethodBodyBookmarkLocationProvider.cs](dnSpy/dnSpy/Bookmarks/DotNet/TextEditor/TextViewDotNetMethodBodyBookmarkLocationProvider.cs)
- [dnSpy/dnSpy/Bookmarks/DotNet/TextEditor/TextViewDotNetTokenBookmarkLocationProvider.cs](dnSpy/dnSpy/Bookmarks/DotNet/TextEditor/TextViewDotNetTokenBookmarkLocationProvider.cs)
- [dnSpy/dnSpy/Bookmarks/Impl/BookmarkLocationFormatterService.cs](dnSpy/dnSpy/Bookmarks/Impl/BookmarkLocationFormatterService.cs)
- [dnSpy/dnSpy/Bookmarks/ToolWindows/Bookmarks/BookmarkContext.cs](dnSpy/dnSpy/Bookmarks/ToolWindows/Bookmarks/BookmarkContext.cs)
- [dnSpy/dnSpy/Bookmarks/ToolWindows/Bookmarks/BookmarkFormatter.cs](dnSpy/dnSpy/Bookmarks/ToolWindows/Bookmarks/BookmarkFormatter.cs)
- [dnSpy/dnSpy/Bookmarks/ToolWindows/Bookmarks/TextViewTaggers.cs](dnSpy/dnSpy/Bookmarks/ToolWindows/Bookmarks/TextViewTaggers.cs)

</details>



## Overview

The Debugger System in dnSpy provides comprehensive debugging capabilities for .NET applications, supporting multiple runtimes including .NET Framework, .NET Core, and Mono. This page documents the architecture and key components of the debugging infrastructure, explaining how dnSpy manages debug sessions, processes, runtimes, and threads.

For information about how the debugger is implemented for specific runtimes, see [.NET Framework/Core Debugging](#4.2) and [Mono/.NET Runtime Debugging](#4.3). For information about expression evaluation during debugging, see [Expression Evaluation](#4.4).

## Architecture Overview

The dnSpy debugger follows a multi-layered architecture that separates the core debugging logic from the user interface and runtime-specific implementations.

```mermaid
graph TD
    subgraph "User Interface Layer"
        DebuggerUI["DebuggerImpl"]
        Windows["Debug Windows<br>(Locals, Watch, etc.)"]
        BreakpointUI["TextViewBreakpointService"]
    end
    
    subgraph "Debugger Management Layer"
        DbgManager["DbgManagerImpl<br>(Central Orchestrator)"]
        DbgProcess["DbgProcessImpl<br>(Debugged Process)"]
        DbgRuntime["DbgRuntimeImpl<br>(Runtime Environment)"]
        DbgThread["DbgThreadImpl<br>(Debugged Threads)"]
    end
    
    subgraph "Engine Layer"
        DbgEngine["DbgEngine<br>(Abstract Debug Engine)"]
        CorDebug["CorDebug Engine<br>(.NET Framework/Core)"]
        MonoDebug["Mono Debug Engine<br>(Mono/.NET Runtime)"]
    end
    
    DebuggerUI --> DbgManager
    Windows --> DbgManager
    BreakpointUI --> DbgManager
    
    DbgManager --> DbgProcess
    DbgProcess --> DbgRuntime
    DbgRuntime --> DbgThread
    
    DbgManager --> DbgEngine
    DbgEngine --> CorDebug
    DbgEngine --> MonoDebug
```

Sources:
- [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:29-34]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:34-57]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebuggerImpl.cs:52-89]()
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngine.cs:30-40]()

## Core Components

### DbgManager: Central Orchestration

The `DbgManager` is the core coordinator of the debugging system. It manages processes, runtimes, and debug engines, and routes debug events to appropriate handlers. It follows an event-driven model where all operations occur on a dedicated debugger thread accessed through a dispatcher [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:34-40]().

```mermaid
classDiagram
    class DbgManager {
        +DbgDispatcher Dispatcher
        +event Message
        +event IsDebuggingChanged
        +bool IsDebugging
        +DbgProcess[] Processes
        +string? Start(DebugProgramOptions)
        +void BreakAll()
        +void RunAll()
        +void StopDebuggingAll()
    }
    
    class DbgManagerImpl {
        -List~DbgProcessImpl~ processes
        -List~DbgEngine~ engines
        -void RaiseMessage_DbgThread()
        -void RemoveAppDomain_DbgThread()
    }
    
    DbgManager <|-- DbgManagerImpl
```

The `DbgManager` exposes several important events and properties:

- **Events**: For tracking process creation/exit, runtime creation/exit, thread creation/exit, exceptions, breakpoints, etc. [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:46-148]().
- **State Properties**: `IsDebugging` [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:170-175]() and `Processes` [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:161-167]() to track the overall state.
- **Control Methods**: Methods to start debugging, break, continue, stop, etc. [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:200-232]().

Sources:
- [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:29-232]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:34-175]()

### Debug Engines

The `DbgEngine` abstract class defines the interface for platform-specific debug engines. Each engine is responsible for starting or attaching to a process and reporting debug events via `DbgEngineMessage` [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngine.cs:30-50]().

```mermaid
classDiagram
    class DbgEngine {
        +DbgStartKind StartKind
        +DbgEngineRuntimeInfo RuntimeInfo
        +event Message
        +void Start(DebugProgramOptions)
        +void Break()
        +void Run()
        +void Terminate()
        +DbgInternalRuntime CreateInternalRuntime()
    }
    
    class DbgEngineImplCorDebug {
        +Implementation for .NET Framework/Core
    }
    
    class DbgEngineImplMono {
        +Implementation for Mono/.NET Runtime
    }
    
    DbgEngine <|-- DbgEngineImplCorDebug
    DbgEngine <|-- DbgEngineImplMono
```

The debug engines communicate with `DbgManager` by sending messages through the `Message` event [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngine.cs:52-56](). These messages inform about various events like connection status, breakpoints, and exceptions.

Sources:
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngine.cs:30-106]()
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineMessage.cs:1-10]()
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineMessageKind.cs:1-10]()

### Process, Runtime, and Thread Hierarchy

The debugger system models the debugging target as a hierarchy:

```mermaid
graph TD
    subgraph "Debug Hierarchy"
        DbgManagerImpl["DbgManagerImpl"] --> DbgProcessImpl["DbgProcessImpl"]
        
        DbgProcessImpl --> DbgRuntimeImpl[".NET Runtime"]
        
        DbgRuntimeImpl --> DbgAppDomainImpl["DbgAppDomainImpl"]
        DbgAppDomainImpl --> DbgModuleImpl["DbgModuleImpl"]
        
        DbgRuntimeImpl --> DbgThreadImpl["DbgThreadImpl"]
    end
```

- **DbgProcess**: Represents a debugged process [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:167-168]().
- **DbgRuntime**: Represents a runtime environment (e.g., .NET Framework, Mono) [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs:35-42]().
- **DbgAppDomain**: Represents a .NET AppDomain within a runtime [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs:45-51]().
- **DbgModule**: Represents a loaded assembly [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs:54-60]().
- **DbgThread**: Represents a thread within a runtime [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs:63-69]().

Sources:
- [dnSpy/dnSpy.Contracts.Debugger/DbgRuntime.cs:1-50]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs:35-106]()
- [dnSpy/dnSpy.Contracts.Debugger/DbgThread.cs:1-50]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgThreadImpl.cs:1-50]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgModuleImpl.cs:1-50]()

## Messaging System

The debugger uses a messaging system for communication between components. All messages are routed through the `DbgManager` and delivered on the dispatcher thread [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:30-40]().

### Message Types

The system defines various message types for different events:

| Message Category | Examples | Purpose |
|------------------|----------|---------|
| Process Events | `ProcessCreated`, `ProcessExited` | Track process lifecycle [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:46-52]() |
| Runtime Events | `RuntimeCreated`, `RuntimeExited` | Track runtime lifecycle [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:58-64]() |
| Module Events | `ModuleLoaded`, `ModuleUnloaded` | Track module loading [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:82-88]() |
| Debug Events | `BoundBreakpoint`, `StepComplete` | Track debugging operations [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:124-136]() |

Sources:
- [dnSpy/dnSpy.Contracts.Debugger/DbgMessageEventArgs.cs:28-103]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:59-148]()

## Debug Workflow

### Starting a Debug Session

The process for starting a debugging session flows from the UI through the `DbgManager` to the specific engine:

1. `DebuggerImpl.DebugProgram` is called from the UI [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebuggerImpl.cs:115-121]().
2. `DbgManager.Start` is invoked with `DebugProgramOptions` [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebuggerImpl.cs:129-132]().
3. The `DbgManagerImpl` initializes the engine and raises `MessageProcessCreated` [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:63-65]().

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebuggerImpl.cs:114-132]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:302-365]()

## UI Integration

The debugger system integrates with the dnSpy UI through the `DebuggerImpl` class, which implements the `Debugger` contract [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebuggerImpl.cs:52]().

- **Menu Commands**: Main menu items for Start, Stop, and Continue are exported via `DebugMenuCommands` [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebugMenuCommands.cs:42-132]().
- **Toolbar**: Execution control buttons (Step Into, Over, Out) are provided by `ToolbarButtonCommands` [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/ToolbarButtonCommands.cs:1-50]().
- **Resources**: UI strings and icons are managed via `dnSpy_Debugger_Resources` [Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/dnSpy.Debugger.Resources.Designer.cs:24-180]().

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/Debugger.cs:23-81]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebuggerImpl.cs:50-144]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebugMenuCommands.cs:29-132]()

## Configuration and Settings

The debugger behavior is configured through the `DebuggerSettings` class [dnSpy/dnSpy.Contracts.Debugger/DebuggerSettings.cs:29]().

| Setting | Description |
|---------|-------------|
| `UseHexadecimal` | Display numbers in hexadecimal format [dnSpy/dnSpy.Contracts.Debugger/DebuggerSettings.cs:44]() |
| `PreventManagedDebuggerDetection` | Hide the debugger from detection [dnSpy/dnSpy.Contracts.Debugger/DebuggerSettings.cs:79]() |
| `AntiIsDebuggerPresent` | Patch native detection methods [dnSpy/dnSpy.Contracts.Debugger/DebuggerSettings.cs:84]() |
| `BreakAllProcesses` | Synchronize breaks across all debugged processes [dnSpy/dnSpy.Contracts.Debugger/DebuggerSettings.cs:109]() |

Sources:
- [dnSpy/dnSpy.Contracts.Debugger/DebuggerSettings.cs:29-195]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Settings/DebuggerSettingsImpl.cs:27-268]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Themes/wpf.styles.templates.xaml:67-97]()

## Integration with Other Systems

The debugger system integrates with several other dnSpy systems:

1. **Decompiler System**: Uses `DbgTextViewCodeLocationService` to map execution points to decompiled code [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebuggerImpl.cs:64]().
2. **Metadata System**: Uses the `Dmd` (Debugger Metadata) system for type resolution during evaluation [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdObject.cs:1-10]().
3. **Theming**: Debugger tool windows use the central theming system for syntax highlighting [dnSpy/dnSpy.Contracts.Debugger/DebuggerSettings.cs:54]().

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DebuggerImpl.cs:64-66]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdDispatcher.cs:1-10]()

---

# Page: Core Debugger Architecture

# Core Debugger Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/AntiAntiDebug/IsDebuggerPresentPatcherX86.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/AntiAntiDebug/IsDebuggerPresentPatcherX86.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/CallStack/ILDbgEngineStackFrame.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/CallStack/ILDbgEngineStackFrame.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Breakpoints/Code/TextEditor/DeleteBreakpointsInRemovedModules.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Breakpoints/Code/TextEditor/DeleteBreakpointsInRemovedModules.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/AntiAntiDebug/ApiPatcherX86.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/AntiAntiDebug/ApiPatcherX86.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/AntiAntiDebug/CheckRemoteDebuggerPresentPatcherX86.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/AntiAntiDebug/CheckRemoteDebuggerPresentPatcherX86.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/AntiAntiDebug/IsDebuggerPresentPatcherX86.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/AntiAntiDebug/IsDebuggerPresentPatcherX86.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/BreakpointConditionsFormatter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/BreakpointConditionsFormatter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/BreakpointsSerializer.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/BreakpointsSerializer.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CodeBreakpointsListSettings.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CodeBreakpointsListSettings.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/BreakpointBreakChecker.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/BreakpointBreakChecker.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/DbgCodeBreakpointCheckResult.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/DbgCodeBreakpointCheckResult.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/DbgCodeBreakpointFilterChecker.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/DbgCodeBreakpointFilterChecker.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/DbgCodeBreakpointHitCountChecker.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/DbgCodeBreakpointHitCountChecker.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/DbgFilterExpressionEvaluatorService.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/DbgFilterExpressionEvaluatorService.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/ListCache.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/ListCache.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/ObjectCache.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/ObjectCache.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/ParsedTracepointMessage.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/ParsedTracepointMessage.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/TracepointMessageCreator.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/TracepointMessageCreator.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/TracepointMessageParser.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/TracepointMessageParser.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/DbgBreakpointLocationSerializerService.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/DbgBreakpointLocationSerializerService.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/DbgCodeBreakpointHitCountServiceImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/DbgCodeBreakpointHitCountServiceImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/DbgCodeBreakpointImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/DbgCodeBreakpointImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/DbgCodeBreakpointSerializerService.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/DbgCodeBreakpointSerializerService.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/DbgCodeBreakpointsServiceImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/DbgCodeBreakpointsServiceImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/RemoveTemporaryBreakpoints.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/RemoveTemporaryBreakpoints.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/TextEditor/BreakpointGlyphPopupVM.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/TextEditor/BreakpointGlyphPopupVM.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/TextEditor/BreakpointGlyphTextMarkerHandler.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/TextEditor/BreakpointGlyphTextMarkerHandler.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/TextEditor/GlyphMarginCommands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/TextEditor/GlyphMarginCommands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/TextEditor/GlyphMarginOperations.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/TextEditor/GlyphMarginOperations.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Modules/BreakpointsSerializer.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Modules/BreakpointsSerializer.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Modules/DbgModuleBreakpointImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Modules/DbgModuleBreakpointImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Modules/DbgModuleBreakpointsServiceImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Modules/DbgModuleBreakpointsServiceImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Modules/ModuleBreakpointHitChecker.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Modules/ModuleBreakpointHitChecker.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Modules/ModuleBreakpointsListSettings.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Modules/ModuleBreakpointsListSettings.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/CallStack/DbgCallStackServiceImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/CallStack/DbgCallStackServiceImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/CallStack/DbgStackFrameImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/CallStack/DbgStackFrameImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/CallStack/DbgStackWalkerImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/CallStack/DbgStackWalkerImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/CallStack/SpecialDbgEngineStackFrame.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/CallStack/SpecialDbgEngineStackFrame.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/CallStack/TextEditor/ActiveStatementService.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/CallStack/TextEditor/ActiveStatementService.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/CallStack/TextEditor/CallStackMarker.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/CallStack/TextEditor/CallStackMarker.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Code/GoToInMemoryModuleStatement.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Code/GoToInMemoryModuleStatement.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Dialogs/AttachToProcess/AttachToProcessWindowColumnIds.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Dialogs/AttachToProcess/AttachToProcessWindowColumnIds.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Dialogs/CodeBreakpoints/ShowCodeBreakpointSettingsDlg.xaml](Extensions/dnSpy.Debugger/dnSpy.Debugger/Dialogs/CodeBreakpoints/ShowCodeBreakpointSettingsDlg.xaml)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Dialogs/CodeBreakpoints/ShowCodeBreakpointSettingsService.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Dialogs/CodeBreakpoints/ShowCodeBreakpointSettingsService.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Dialogs/CodeBreakpoints/ShowCodeBreakpointSettingsVM.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Dialogs/CodeBreakpoints/ShowCodeBreakpointSettingsVM.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Exceptions/ExceptionConditionsChecker.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Exceptions/ExceptionConditionsChecker.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgProcessImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgProcessImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgThreadImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgThreadImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Native/NativeMethods.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Native/NativeMethods.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Text/ClassifiedText.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Text/ClassifiedText.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/CallStackColumnConverter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/CallStackColumnConverter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/CallStackContent.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/CallStackContent.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/CallStackContext.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/CallStackContext.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/CallStackControl.xaml](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/CallStackControl.xaml)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/CallStackControl.xaml.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/CallStackControl.xaml.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/CallStackDisplaySettings.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/CallStackDisplaySettings.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/CallStackOperations.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/CallStackOperations.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/CallStackVM.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/CallStackVM.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/CallStackWindowColumnIds.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/CallStackWindowColumnIds.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/Commands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/Commands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/StackFrameVM.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/StackFrameVM.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CodeBreakpoints/CodeBreakpointColumnConverter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CodeBreakpoints/CodeBreakpointColumnConverter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CodeBreakpoints/CodeBreakpointContext.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CodeBreakpoints/CodeBreakpointContext.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CodeBreakpoints/CodeBreakpointFormatter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CodeBreakpoints/CodeBreakpointFormatter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CodeBreakpoints/CodeBreakpointVM.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CodeBreakpoints/CodeBreakpointVM.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CodeBreakpoints/CodeBreakpointsContent.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CodeBreakpoints/CodeBreakpointsContent.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CodeBreakpoints/CodeBreakpointsControl.xaml](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CodeBreakpoints/CodeBreakpointsControl.xaml)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CodeBreakpoints/CodeBreakpointsOperations.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CodeBreakpoints/CodeBreakpointsOperations.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CodeBreakpoints/CodeBreakpointsVM.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CodeBreakpoints/CodeBreakpointsVM.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CodeBreakpoints/Commands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CodeBreakpoints/Commands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Exceptions/ExceptionControl.xaml](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Exceptions/ExceptionControl.xaml)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Exceptions/ExceptionsContent.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Exceptions/ExceptionsContent.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Exceptions/ExceptionsOperations.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Exceptions/ExceptionsOperations.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Exceptions/ExceptionsVM.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Exceptions/ExceptionsVM.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Exceptions/ExceptionsWindowColumnIds.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Exceptions/ExceptionsWindowColumnIds.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/FormatterUtils.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/FormatterUtils.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/LazyToolWindowVMHelper.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/LazyToolWindowVMHelper.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Logger/OutputLogger.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Logger/OutputLogger.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Memory/BufferFileCreator.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Memory/BufferFileCreator.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Memory/MemoryVM.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Memory/MemoryVM.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Memory/ProcessHexBufferProvider.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Memory/ProcessHexBufferProvider.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/ModuleBreakpoints/Commands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/ModuleBreakpoints/Commands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/ModuleBreakpoints/ModuleBreakpointColumnConverter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/ModuleBreakpoints/ModuleBreakpointColumnConverter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/ModuleBreakpoints/ModuleBreakpointContext.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/ModuleBreakpoints/ModuleBreakpointContext.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/ModuleBreakpoints/ModuleBreakpointFormatter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/ModuleBreakpoints/ModuleBreakpointFormatter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/ModuleBreakpoints/ModuleBreakpointVM.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/ModuleBreakpoints/ModuleBreakpointVM.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/ModuleBreakpoints/ModuleBreakpointsContent.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/ModuleBreakpoints/ModuleBreakpointsContent.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/ModuleBreakpoints/ModuleBreakpointsControl.xaml](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/ModuleBreakpoints/ModuleBreakpointsControl.xaml)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/ModuleBreakpoints/ModuleBreakpointsControl.xaml.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/ModuleBreakpoints/ModuleBreakpointsControl.xaml.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/ModuleBreakpoints/ModuleBreakpointsOperations.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/ModuleBreakpoints/ModuleBreakpointsOperations.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/ModuleBreakpoints/ModuleBreakpointsVM.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/ModuleBreakpoints/ModuleBreakpointsVM.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/ModuleBreakpoints/SearchTextClassifierProvider.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/ModuleBreakpoints/SearchTextClassifierProvider.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/Commands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/Commands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModuleColumnConverter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModuleColumnConverter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModuleContext.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModuleContext.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModuleFormatter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModuleFormatter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModuleVM.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModuleVM.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModulesContent.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModulesContent.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModulesControl.xaml](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModulesControl.xaml)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModulesSaver.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModulesSaver.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModulesVM.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModulesVM.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/SearchTextClassifierProvider.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/SearchTextClassifierProvider.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/Commands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/Commands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/ProcessColumnConverter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/ProcessColumnConverter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/ProcessContext.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/ProcessContext.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/ProcessFormatter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/ProcessFormatter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/ProcessVM.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/ProcessVM.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/ProcessesContent.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/ProcessesContent.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/ProcessesControl.xaml](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/ProcessesControl.xaml)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/ProcessesControl.xaml.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/ProcessesControl.xaml.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/ProcessesOperations.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/ProcessesOperations.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/ProcessesVM.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/ProcessesVM.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Threads/Commands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Threads/Commands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Threads/ThreadColumnConverter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Threads/ThreadColumnConverter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Threads/ThreadContext.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Threads/ThreadContext.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Threads/ThreadFormatter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Threads/ThreadFormatter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Threads/ThreadVM.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Threads/ThreadVM.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Threads/ThreadsContent.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Threads/ThreadsContent.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Threads/ThreadsControl.xaml](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Threads/ThreadsControl.xaml)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Threads/ThreadsOperations.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Threads/ThreadsOperations.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Threads/ThreadsVM.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Threads/ThreadsVM.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/UI/UIDispatcher.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/UI/UIDispatcher.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet.CorDebug/dnSpy.Contracts.Debugger.DotNet.CorDebug.csproj](dnSpy/dnSpy.Contracts.Debugger.DotNet.CorDebug/dnSpy.Contracts.Debugger.DotNet.CorDebug.csproj)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet.Mono/dnSpy.Contracts.Debugger.DotNet.Mono.csproj](dnSpy/dnSpy.Contracts.Debugger.DotNet.Mono/dnSpy.Contracts.Debugger.DotNet.Mono.csproj)
- [dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Code/DbgCodeBreakpoint.cs](dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Code/DbgCodeBreakpoint.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Code/DbgCodeBreakpointHitCountService.cs](dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Code/DbgCodeBreakpointHitCountService.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Code/DbgCodeBreakpointOptions.cs](dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Code/DbgCodeBreakpointOptions.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Code/DbgCodeBreakpointSettings.cs](dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Code/DbgCodeBreakpointSettings.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Code/DbgCodeBreakpointsService.cs](dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Code/DbgCodeBreakpointsService.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Code/Dialogs/ShowCodeBreakpointSettingsService.cs](dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Code/Dialogs/ShowCodeBreakpointSettingsService.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Code/FilterExpressionEvaluator/DbgFilterEEVariableProvider.cs](dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Code/FilterExpressionEvaluator/DbgFilterEEVariableProvider.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Code/FilterExpressionEvaluator/DbgFilterExpressionEvaluator.cs](dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Code/FilterExpressionEvaluator/DbgFilterExpressionEvaluator.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Modules/DbgModuleBreakpoint.cs](dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Modules/DbgModuleBreakpoint.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Modules/DbgModuleBreakpointInfo.cs](dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Modules/DbgModuleBreakpointInfo.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Modules/DbgModuleBreakpointSettings.cs](dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Modules/DbgModuleBreakpointSettings.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Modules/DbgModuleBreakpointsService.cs](dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Modules/DbgModuleBreakpointsService.cs)
- [dnSpy/dnSpy.Contracts.Debugger/CallStack/DbgCallStackService.cs](dnSpy/dnSpy.Contracts.Debugger/CallStack/DbgCallStackService.cs)
- [dnSpy/dnSpy.Contracts.Debugger/CallStack/DbgStackFrame.cs](dnSpy/dnSpy.Contracts.Debugger/CallStack/DbgStackFrame.cs)
- [dnSpy/dnSpy.Contracts.Debugger/CallStack/DbgStackWalker.cs](dnSpy/dnSpy.Contracts.Debugger/CallStack/DbgStackWalker.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgAppDomain.cs](dnSpy/dnSpy.Contracts.Debugger/DbgAppDomain.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs](dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgModule.cs](dnSpy/dnSpy.Contracts.Debugger/DbgModule.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgProcess.cs](dnSpy/dnSpy.Contracts.Debugger/DbgProcess.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgRuntime.cs](dnSpy/dnSpy.Contracts.Debugger/DbgRuntime.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgThread.cs](dnSpy/dnSpy.Contracts.Debugger/DbgThread.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Engine/CallStack/DbgEngineStackFrame.cs](dnSpy/dnSpy.Contracts.Debugger/Engine/CallStack/DbgEngineStackFrame.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngine.cs](dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngine.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Evaluation/DbgStackFrameFormatterOptions.cs](dnSpy/dnSpy.Contracts.Debugger/Evaluation/DbgStackFrameFormatterOptions.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Evaluation/DbgValueFormatterOptions.cs](dnSpy/dnSpy.Contracts.Debugger/Evaluation/DbgValueFormatterOptions.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Evaluation/DbgValueFormatterTypeOptions.cs](dnSpy/dnSpy.Contracts.Debugger/Evaluation/DbgValueFormatterTypeOptions.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Evaluation/PredefinedFormatSpecifiers.cs](dnSpy/dnSpy.Contracts.Debugger/Evaluation/PredefinedFormatSpecifiers.cs)
- [dnSpy/dnSpy.Contracts.Debugger/IDbgManagerStartListener.cs](dnSpy/dnSpy.Contracts.Debugger/IDbgManagerStartListener.cs)
- [dnSpy/dnSpy.Contracts.Debugger/dnSpy.Contracts.Debugger.csproj](dnSpy/dnSpy.Contracts.Debugger/dnSpy.Contracts.Debugger.csproj)
- [dnSpy/dnSpy.Contracts.DnSpy/Disassembly/IX86DisassemblySettings.cs](dnSpy/dnSpy.Contracts.DnSpy/Disassembly/IX86DisassemblySettings.cs)
- [dnSpy/dnSpy/Bookmarks/Impl/BookmarkImpl.cs](dnSpy/dnSpy/Bookmarks/Impl/BookmarkImpl.cs)
- [dnSpy/dnSpy/Bookmarks/Impl/BookmarksSerializer.cs](dnSpy/dnSpy/Bookmarks/Impl/BookmarksSerializer.cs)
- [dnSpy/dnSpy/Bookmarks/ToolWindows/Bookmarks/BookmarkVM.cs](dnSpy/dnSpy/Bookmarks/ToolWindows/Bookmarks/BookmarkVM.cs)
- [dnSpy/dnSpy/Bookmarks/ToolWindows/Bookmarks/BookmarksContent.cs](dnSpy/dnSpy/Bookmarks/ToolWindows/Bookmarks/BookmarksContent.cs)
- [dnSpy/dnSpy/Bookmarks/ToolWindows/Bookmarks/BookmarksOperations.cs](dnSpy/dnSpy/Bookmarks/ToolWindows/Bookmarks/BookmarksOperations.cs)
- [dnSpy/dnSpy/Disassembly/Viewer/X86/DisassemblyContentGenerator.cs](dnSpy/dnSpy/Disassembly/Viewer/X86/DisassemblyContentGenerator.cs)
- [dnSpy/dnSpy/Disassembly/Viewer/X86/DisassemblyContentProviderFactory.cs](dnSpy/dnSpy/Disassembly/Viewer/X86/DisassemblyContentProviderFactory.cs)
- [dnSpy/dnSpy/Disassembly/Viewer/X86/DisassemblyContentProviderImpl.cs](dnSpy/dnSpy/Disassembly/Viewer/X86/DisassemblyContentProviderImpl.cs)
- [dnSpy/dnSpy/Disassembly/Viewer/X86/DocumentViewerToolTipProvider.cs](dnSpy/dnSpy/Disassembly/Viewer/X86/DocumentViewerToolTipProvider.cs)
- [dnSpy/dnSpy/Disassembly/Viewer/X86/MnemonicReference.cs](dnSpy/dnSpy/Disassembly/Viewer/X86/MnemonicReference.cs)
- [dnSpy/dnSpy/Disassembly/X86/BlockFactory.cs](dnSpy/dnSpy/Disassembly/X86/BlockFactory.cs)
- [dnSpy/dnSpy/Disassembly/X86/DisassemblyCodeStyleAppSettingsPage.cs](dnSpy/dnSpy/Disassembly/X86/DisassemblyCodeStyleAppSettingsPage.cs)
- [dnSpy/dnSpy/Disassembly/X86/DisassemblySettings.cs](dnSpy/dnSpy/Disassembly/X86/DisassemblySettings.cs)
- [dnSpy/dnSpy/Disassembly/X86/DisassemblySettingsUtils.cs](dnSpy/dnSpy/Disassembly/X86/DisassemblySettingsUtils.cs)
- [dnSpy/dnSpy/Disassembly/X86/MasmDisassemblySettingsImpl.cs](dnSpy/dnSpy/Disassembly/X86/MasmDisassemblySettingsImpl.cs)

</details>



This document describes the core architecture of the dnSpy debugger system, focusing on the fundamental components, their relationships, and how they work together to provide debugging functionality. For specific information about debugging .NET Framework/Core applications, see [.NET Framework/Core Debugging](#4.2), and for Mono/.NET Runtime debugging, see [Mono/.NET Runtime Debugging](#4.3).

## Overview

The dnSpy debugger is designed with a layered architecture that supports debugging multiple processes and runtimes simultaneously. It separates the management layer from the specific debug engine implementations, allowing for a common interface while supporting different runtime environments (.NET Framework, .NET Core, Mono).

```mermaid
graph TD
    subgraph "User Interface"
        UI["User Interface"]
    end
    
    subgraph "Debug Manager Layer"
        DbgManager["DbgManager<br>(Central Orchestrator)"]
    end
    
    subgraph "Engine Layer"
        DbgEngine["DbgEngine<br>(Abstract)"]
        DotNetEngine["DotNet Engine<br>(CorDebug)"]
        MonoEngine["Mono Engine<br>(Mono.Debugger.Soft)"]
    end
    
    subgraph "Debugged Application"
        Process["Process"]
        Runtime["Runtime"]
        AppDomain["AppDomain"]
        Module["Module"]
        Thread["Thread"]
    end
    
    UI --> DbgManager
    DbgManager --> DbgEngine
    DbgEngine --> DotNetEngine
    DbgEngine --> MonoEngine
    DotNetEngine --> Process
    MonoEngine --> Process
    Process --> Runtime
    Runtime --> AppDomain
    AppDomain --> Module
    Runtime --> Thread
```

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:32-35](), [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngine.cs:30-32]()

## Key Components

### DbgManager

The `DbgManager` is the central component of the debugger architecture. It coordinates all the debug engines, maintains the state of debugged processes, and propagates events to listeners. It serves as the main entry point for the debugging system.

Key responsibilities:
- Managing debug engines
- Tracking debugged processes and their state
- Handling debug events and propagating them to listeners
- Coordinating debugging actions (continue, pause, step)

```mermaid
classDiagram
    class DbgManager {
        +Dispatcher: DbgDispatcher
        +Processes: DbgProcess[]
        +IsDebugging: bool
        +IsRunning: bool?
        +DebugTags: string[]
        +Start(options: DebugProgramOptions): string?
        +BreakAll(): void
        +RunAll(): void
        +StopDebuggingAll(): void
        +Message: event EventHandler~DbgMessageEventArgs~
        +MessageProcessCreated: event EventHandler~DbgMessageProcessCreatedEventArgs~
        +MessageProcessExited: event EventHandler~DbgMessageProcessExitedEventArgs~
        +MessageRuntimeCreated: event EventHandler~DbgMessageRuntimeCreatedEventArgs~
        +MessageRuntimeExited: event EventHandler~DbgMessageRuntimeExitedEventArgs~
        +MessageAppDomainLoaded: event EventHandler~DbgMessageAppDomainLoadedEventArgs~
        +MessageAppDomainUnloaded: event EventHandler~DbgMessageAppDomainUnloadedEventArgs~
        +MessageModuleLoaded: event EventHandler~DbgMessageModuleLoadedEventArgs~
        +MessageModuleUnloaded: event EventHandler~DbgMessageModuleUnloadedEventArgs~
        +MessageThreadCreated: event EventHandler~DbgMessageThreadCreatedEventArgs~
        +MessageThreadExited: event EventHandler~DbgMessageThreadExitedEventArgs~
        +MessageExceptionThrown: event EventHandler~DbgMessageExceptionThrownEventArgs~
        +MessageEntryPointBreak: event EventHandler~DbgMessageEntryPointBreakEventArgs~
        +MessageProgramMessage: event EventHandler~DbgMessageProgramMessageEventArgs~
        +MessageBoundBreakpoint: event EventHandler~DbgMessageBoundBreakpointEventArgs~
        +MessageProgramBreak: event EventHandler~DbgMessageProgramBreakEventArgs~
        +MessageStepComplete: event EventHandler~DbgMessageStepCompleteEventArgs~
        +MessageSetIPComplete: event EventHandler~DbgMessageSetIPCompleteEventArgs~
        +MessageUserMessage: event EventHandler~DbgMessageUserMessageEventArgs~
        +MessageBreak: event EventHandler~DbgMessageBreakEventArgs~
        +MessageAsyncProgramMessage: event EventHandler~DbgMessageAsyncProgramMessageEventArgs~
    }
    
    class DbgManagerImpl {
        -engines: List~EngineInfo~
        -processes: List~DbgProcessImpl~
        -breakAllHelper: BreakAllHelper
        -currentProcess: DbgCurrentProcess
        -RaiseMessage_DbgThread(builder: ref DbgBreakInfoCollectionBuilder, e: DbgMessageEventArgs): void
        -RaiseUserMessage_DbgThread(messageKind: UserMessageKind, message: string): void
        -OnConnected_DbgThread(engine: DbgEngine, e: DbgMessageConnected): void
        -OnDisconnected_DbgThread(engine: DbgEngine): void
    }
    
    DbgManager <|-- DbgManagerImpl
```

Sources: [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:29-31](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:33-34](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:37-58](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:59-148]()

### Debug Engines

Debug engines implement the `DbgEngine` abstract class and provide runtime-specific debugging functionality. Each engine is responsible for controlling a specific type of debugged process, such as .NET Framework/Core or Mono applications.

```mermaid
classDiagram
    class DbgEngine {
        +StartKind: DbgStartKind
        +RuntimeInfo: DbgEngineRuntimeInfo
        +DebugTags: string[]
        +Debugging: string[]
        +Start(options: DebugProgramOptions): void
        +Break(): void
        +Run(): void
        +Terminate(): void
        +Message: event EventHandler~DbgEngineMessage~
    }
    
    class DbgEngineMessage {
        +MessageKind: DbgEngineMessageKind
        +MessageFlags: DbgEngineMessageFlags
    }
    
    class DbgMessageConnected
    class DbgMessageBreak
    class DbgMessageDisconnected
    
    DbgEngineMessage <|-- DbgMessageConnected
    DbgEngineMessage <|-- DbgMessageBreak
    DbgEngineMessage <|-- DbgMessageDisconnected
```

Sources: [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngine.cs:30-32](), [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineMessage.cs:27-28]()

### Debug Objects Hierarchy

The debugger maintains a hierarchy of objects representing different elements of the debugged application. These objects are typically implemented as `DbgProcessImpl`, `DbgRuntimeImpl`, `DbgThreadImpl`, and `DbgModuleImpl`.

```mermaid
graph TD
    Process["DbgProcess<br>(Process)"] --> Runtime["DbgRuntime<br>(Runtime Environment)"]
    Runtime --> AppDomain["DbgAppDomain<br>(Application Domain)"]
    Runtime --> Thread["DbgThread<br>(Execution Thread)"]
    AppDomain --> Module["DbgModule<br>(Assembly Module)"]
    
    DbgManager["DbgManager"] --> Process
    DbgEngine["DbgEngine"] --> Runtime
```

Sources: [dnSpy/dnSpy.Contracts.Debugger/DbgRuntime.cs:28-29](), [dnSpy/dnSpy.Contracts.Debugger/DbgThread.cs:29-32](), [dnSpy/dnSpy.Contracts.Debugger/DbgProcess.cs:29-32](), [dnSpy/dnSpy.Contracts.Debugger/DbgModule.cs:29-32]()

#### DbgProcess

The `DbgProcess` represents a debugged operating system process. It holds information such as the process ID, bitness, architecture, and its current state. It also manages the collection of `DbgRuntime` instances within that process.

```mermaid
classDiagram
    class DbgProcess {
        +DbgManager: DbgManager
        +Id: int
        +Bitness: int
        +Architecture: DbgArchitecture
        +OperatingSystem: DbgOperatingSystem
        +Filename: string
        +Name: string
        +State: DbgProcessState
        +IsRunning: bool
        +Debugging: ReadOnlyCollection~string~
        +Runtimes: DbgRuntime[]
        +Threads: DbgThread[]
        +IsRunningChanged: event EventHandler
        +DelayedIsRunningChanged: event EventHandler
        +RuntimesChanged: event EventHandler~DbgCollectionChangedEventArgs~DbgRuntime~~
        +ThreadsChanged: event EventHandler~DbgCollectionChangedEventArgs~DbgThread~~
    }

    class DbgProcessImpl {
        -owner: DbgManagerImpl
        -lockObj: object
        -engineInfos: List~EngineInfo~
        -threads: List~DbgThread~
        -currentRuntime: CurrentObject~DbgRuntimeImpl~
        +SetCurrentRuntime_DbgThread(runtime: DbgRuntimeImpl): void
        +UpdateRuntime_DbgThread(runtime: DbgRuntimeImpl?): void
        +SetPaused_DbgThread(runtime: DbgRuntimeImpl?): void
        +SetRunning_DbgThread(runtime: DbgRuntimeImpl?): void
        +AddEngine_DbgThread(engine: DbgEngine, runtime: DbgRuntimeImpl): void
        +RemoveEngine_DbgThread(engine: DbgEngine, messageFlags: DbgEngineMessageFlags): void
        +AddThread_DbgThread(thread: DbgThread): void
        +RemoveThread_DbgThread(thread: DbgThread, messageFlags: DbgEngineMessageFlags): void
    }

    DbgProcess <|-- DbgProcessImpl
```

Sources: [dnSpy/dnSpy.Contracts.Debugger/DbgProcess.cs:29-32](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgProcessImpl.cs:37-46](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgProcessImpl.cs:165-209](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgProcessImpl.cs:211-220](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgProcessImpl.cs:222-231]()

#### DbgRuntime

The `DbgRuntime` represents a runtime environment (e.g., CLR, Mono) within a debugged process. It manages `DbgAppDomain`s, `DbgModule`s, and `DbgThread`s associated with that runtime.

```mermaid
classDiagram
    class DbgRuntime {
        +Process: DbgProcess
        +Id: RuntimeId
        +Guid: Guid
        +RuntimeKindGuid: Guid
        +Name: string
        +Tags: ReadOnlyCollection~string~
        +InternalRuntime: DbgInternalRuntime
        +AppDomains: DbgAppDomain[]
        +Modules: DbgModule[]
        +Threads: DbgThread[]
        +BreakInfos: ReadOnlyCollection~DbgBreakInfo~
        +AppDomainsChanged: event EventHandler~DbgCollectionChangedEventArgs~DbgAppDomain~~
        +ModulesChanged: event EventHandler~DbgCollectionChangedEventArgs~DbgModule~~
        +ThreadsChanged: event EventHandler~DbgCollectionChangedEventArgs~DbgThread~~
    }
    
    class DbgRuntimeImpl {
        -owner: DbgManagerImpl
        -lockObj: object
        -appDomains: List~DbgAppDomain~
        -modules: List~DbgModule~
        -threads: List~DbgThreadImpl~
        -breakInfos: ReadOnlyCollection~DbgBreakInfo~
        -currentThread: CurrentObject~DbgThreadImpl~
        +Engine: DbgEngine
        +SetBreakInfos_DbgThread(infos: DbgBreakInfo[]): void
        +SetCurrentThread_DbgThread(thread: DbgThreadImpl): void
        +SetBreakThread(thread: DbgThreadImpl?, tryOldCurrentThread: bool): DbgThread?
        +ClearBreakThread(): void
        +Add_DbgThread(appDomain: DbgAppDomainImpl): void
        +Remove_DbgThread(appDomain: DbgAppDomainImpl, messageFlags: DbgEngineMessageFlags): void
        +Add_DbgThread(module: DbgModule): void
        +Remove_DbgThread(module: DbgModule, messageFlags: DbgEngineMessageFlags): void
        +Add_DbgThread(thread: DbgThreadImpl): void
        +Remove_DbgThread(thread: DbgThreadImpl, messageFlags: DbgEngineMessageFlags): void
    }
    
    DbgRuntime <|-- DbgRuntimeImpl
```

Sources: [dnSpy/dnSpy.Contracts.Debugger/DbgRuntime.cs:28-29](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs:35-43](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs:108-111](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs:113-116](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs:118-120](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs:144-149](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs:151-192](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs:194-199](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs:201-206](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs:208-213]()

#### DbgThread

The `DbgThread` represents an execution thread within a `DbgRuntime`. It provides access to thread-specific information like ID, name, and call stack.

```mermaid
classDiagram
    class DbgThread {
        +Runtime: DbgRuntime
        +Id: int
        +ManagedId: int
        +Name: string
        +UIName: string
        +IsMain: bool
        +IsAlive: bool
        +IsUserSuspended: bool
        +IsBackground: bool
        +IsDebuggerHelper: bool
        +IsExternal: bool
        +AppDomain: DbgAppDomain?
        +CreateStackWalker(): DbgStackWalker
        +PropertyChanged: event PropertyChangedEventHandler
    }

    class DbgThreadImpl {
        -owner: DbgRuntimeImpl
        -lockObj: object
        -stackWalker: DbgStackWalker?
        -cachedStackFrames: DbgStackFrame[]?
        +SetIsAlive_DbgThread(isAlive: bool): void
        +SetIsUserSuspended_DbgThread(isUserSuspended: bool): void
        +SetIsBackground_DbgThread(isBackground: bool): void
        +SetIsDebuggerHelper_DbgThread(isDebuggerHelper: bool): void
        +SetIsExternal_DbgThread(isExternal: bool): void
        +SetAppDomain_DbgThread(appDomain: DbgAppDomain?): void
        +SetUIName_DbgThread(name: string): void
        +SetStackWalker_DbgThread(stackWalker: DbgStackWalker?): void
        +SetCachedStackFrames_DbgThread(stackFrames: DbgStackFrame[]?): void
    }

    DbgThread <|-- DbgThreadImpl
```

Sources: [dnSpy/dnSpy.Contracts.Debugger/DbgThread.cs:29-32](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgThreadImpl.cs:35-45](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgThreadImpl.cs:100-103](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgThreadImpl.cs:105-108](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgThreadImpl.cs:110-113](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgThreadImpl.cs:115-118](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgThreadImpl.cs:120-123](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgThreadImpl.cs:125-128](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgThreadImpl.cs:130-133](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgThreadImpl.cs:135-138](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgThreadImpl.cs:140-143]()

#### DbgModule

The `DbgModule` represents a loaded assembly or module within an `DbgAppDomain`. It provides information about the module, such as its name, path, and whether it's optimized or dynamic.

```mermaid
classDiagram
    class DbgModule {
        +Runtime: DbgRuntime
        +AppDomain: DbgAppDomain
        +Id: ModuleId
        +Guid: Guid
        +Name: string
        +Path: string
        +IsOptimized: bool
        +IsDynamic: bool
        +IsInMemory: bool
        +Order: int
        +Version: Version
        +Timestamp: DateTime
        +Address: ulong
        +Size: ulong
        +IsUserCode: bool
        +IsUserCodeChanged: event EventHandler
    }
```

Sources: [dnSpy/dnSpy.Contracts.Debugger/DbgModule.cs:29-32]()

## Message and Event System

The debugger uses a robust message system to communicate events between components. The debug engines send messages to the DbgManager, which then propagates these events to interested listeners.

### Engine Messages

Debug engines communicate with the DbgManager using `DbgEngineMessage` objects. These messages represent significant events in the debugging process:

- **Connected**: The engine has connected to a debugged process
- **Disconnected**: The engine has been disconnected 
- **Break**: The debugged process has been paused
- **Breakpoint**: A breakpoint has been hit
- **ProgramMessage**: A message from the debugged program

Sources: [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineMessageKind.cs:24-25](), [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngineMessage.cs:27-28]()

### Manager Messages

The DbgManager propagates events to listeners using `DbgMessageEventArgs` objects. The `RaiseMessage_DbgThread` method in `DbgManagerImpl` is responsible for invoking the appropriate event handlers based on the `DbgMessageKind`.

```mermaid
sequenceDiagram
    participant Engine as DbgEngine
    participant Manager as DbgManagerImpl
    participant Listeners as Event Listeners
    
    Engine->>Manager: DbgEngineMessage (e.g., DbgMessageBreakpoint)
    Note over Manager: Process message and call RaiseMessage_DbgThread()
    Manager->>Listeners: DbgMessageEventArgs (e.g., DbgMessageBoundBreakpointEventArgs)
    Note over Listeners: Update UI or take action
```

Sources: [dnSpy/dnSpy.Contracts.Debugger/DbgMessageEventArgs.cs:134-139](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:59-148]()

## Debug Engine States

Each debug engine has a state that determines its current activity:

```mermaid
stateDiagram-v2
    [*] --> Starting: Engine created
    Starting --> Paused: Connected
    Paused --> Running: Run called
    Running --> Paused: Breakpoint hit
    Running --> Paused: Exception thrown
    Running --> Paused: Break called
    Paused --> Running: Continue
    Running --> [*]: Terminated/Detached
    Paused --> [*]: Terminated/Detached
```

The `EngineState` enum captures these states:
- **Starting**: Initial state after engine creation, before connection
- **Running**: The debugged program is executing
- **Paused**: The debugged program is paused due to breakpoint, exception, or explicit break

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:223-238]()

## Object Creation Process

The `DbgObjectFactory` is responsible for creating debug objects (processes, runtimes, threads, etc.). When a debug engine connects to a process, it uses the object factory to create the necessary objects that represent the debugged application.

```mermaid
graph TD
    subgraph "Connection Flow"
        Start["Start Debugging"] --> EngineCreate["Create DbgEngine"]
        EngineCreate --> EngineStart["Engine.Start()"]
        EngineStart --> Connected["Engine sends DbgMessageConnected"]
        Connected --> CreateObjects["Create debug objects"]
        CreateObjects --> Initialize["Initialize breakpoints"]
        Initialize --> |"Check pause/continue flags"| Decision{"Should pause?"}
        Decision -->|"Yes"| Pause["Pause debugging"]
        Decision -->|"No"| Run["Run debugging"]
    end
```

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:302-368](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgObjectFactoryImpl.cs:35-37]()

## Dispatcher Model

The debugger uses a dispatcher model to ensure thread safety. All debug events and operations occur on a single thread (the "debugger thread"), managed by the `DbgDispatcher`. This simplifies synchronization and ensures consistent state management.

### Key Dispatcher Usage

- All debug events are raised on the dispatcher thread
- Object creation and disposal happens on the dispatcher thread
- State updates occur on the dispatcher thread
- Debug operations (break, continue, etc.) are queued to run on the dispatcher thread

This pattern is evident throughout the codebase with calls to `Dispatcher.BeginInvoke()`, `DbgThread()`, and `VerifyAccess()` checks. For example, `DbgManagerImpl.RaiseMessage_DbgThread` explicitly calls `Dispatcher.VerifyAccess()` to ensure it's on the correct thread.

Sources: [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:34](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:367-368](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:61]()

## Break and Run Operations

The debugger provides mechanisms for breaking (pausing) and running debugged processes:

### Break Operation

```mermaid
sequenceDiagram
    participant UI as UI
    participant DbgManager as DbgManagerImpl
    participant Engine as DbgEngine
    participant Process as Debugged Process
    
    UI->>DbgManager: BreakAll()
    DbgManager->>DbgManager: Create BreakAllHelper
    DbgManager->>Engine: Break()
    Engine->>Process: Suspend Execution
    Engine->>DbgManager: DbgMessageBreak
    DbgManager->>UI: Notify listeners
```

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:680-690]()

### Run Operation

```mermaid
sequenceDiagram
    participant UI as UI
    participant DbgManager as DbgManagerImpl
    participant Engine as DbgEngine
    participant Process as Debugged Process
    
    UI->>DbgManager: RunAll() or Run(process)
    DbgManager->>DbgManager: Clear break objects
    DbgManager->>Engine: Run()
    Engine->>Process: Resume Execution
```

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:968-987]()

## Breakpoint System

Breakpoints are managed using a combination of:

1.  `DbgCodeBreakpointImpl`: Represents a code breakpoint. [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/DbgCodeBreakpointImpl.cs:30-32]()
2.  `DbgBoundCodeBreakpoint`: Represents a breakpoint that has been bound to a specific location in code. [dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Code/DbgBoundCodeBreakpoint.cs:29-32]()
3.  `DbgCodeBreakpointsService`: Service that manages all code breakpoints. [dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Code/DbgCodeBreakpointsService.cs:29-32]()
4.  `DbgCodeBreakpointsServiceImpl`: The implementation of the code breakpoints service. [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/DbgCodeBreakpointsServiceImpl.cs:32-33]()
5.  `BreakpointBreakChecker`: Checks if a breakpoint should break execution based on conditions. [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/BreakpointBreakChecker.cs:32-33]()
6.  `TracepointMessageCreatorImpl`: Creates tracepoint messages when a tracepoint is hit. [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/TracepointMessageCreator.cs:60-61]()

When a module is loaded, the breakpoint system binds any pending breakpoints to the appropriate locations in the module.

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:850-852](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/DbgCodeBreakpointsServiceImpl.cs:32-33](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/BreakpointBreakChecker.cs:32-33](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/CondChecker/TracepointMessageCreator.cs:60-61]()

## Tool Windows

The debugger provides several tool windows to visualize and interact with the debugging process. These windows typically use ViewModel (VM) patterns to bind to the debugger's state.

### Processes Window

The `ProcessesVM` manages the list of debugged processes. Each process is represented by a `ProcessVM`.

```mermaid
classDiagram
    class ProcessesVM {
        +AllItems: BulkObservableCollection~ProcessVM~
        +SelectedItems: ObservableCollection~ProcessVM~
        +FilterText: string
        +SomethingMatched: bool
        +Descs: GridViewColumnDescs
        +GetSearchHelpText(): string
        +Sort(processes: IEnumerable~ProcessVM~): IEnumerable~ProcessVM~
    }
    class ProcessVM {
        +Process: DbgProcess
        +IsCurrentProcess: bool
        +IsBreakProcess: bool
        +ImageReference: ImageReference
        +NameObject: object
        +IdObject: object
        +TitleObject: object
        +StateObject: object
        +DebuggingObject: object
        +ArchitectureObject: object
        +PathObject: object
    }
    ProcessesVM "1" *-- "0..*" ProcessVM
```

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/ProcessesVM.cs:49-52](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/ProcessesVM.cs:101-102](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/ProcessVM.cs:30-31](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Processes/ProcessVM.cs:66-83]()

### Threads Window

The `ThreadsVM` manages the list of threads in the debugged processes. Each thread is represented by a `ThreadVM`.

```mermaid
classDiagram
    class ThreadsVM {
        +AllItems: BulkObservableCollection~ThreadVM~
        +SelectedItems: ObservableCollection~ThreadVM~
        +FilterText: string
        +SomethingMatched: bool
        +Descs: GridViewColumnDescs
        +GetSearchHelpText(): string
        +Sort(threads: IEnumerable~ThreadVM~): IEnumerable~ThreadVM~
    }
    class ThreadVM {
        +Thread: DbgThread
        +IsCurrentThread: bool
        +IsBreakThread: bool
        +CurrentImageReference: ImageReference
        +IdObject: object
        +ManagedIdObject: object
        +CategoryTextObject: object
        +NameObject: object
        +LocationObject: object
        +PriorityObject: object
        +AffinityMaskObject: object
        +SuspendedCountObject: object
        +ProcessNameObject: object
        +AppDomainObject: object
        +StateObject: object
        +CategoryImageReference: ImageReference
        +CategoryText: string
        +Priority: ThreadPriority
        +AffinityMask: ulong
        +LocationCachedOutput: ClassifiedTextCollection
        +NameEditableValue: IEditableValue
        +NameEditValueProvider: IEditValueProvider
    }
    ThreadsVM "1" *-- "0..*" ThreadVM
```

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Threads/ThreadsVM.cs:51-54](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Threads/ThreadsVM.cs:106-107](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Threads/ThreadVM.cs:48-49](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Threads/ThreadVM.cs:85-148]()

### Modules Window

The `ModulesVM` manages the list of loaded modules in the debugged processes.

```mermaid
classDiagram
    class ModulesVM {
        +AllItems: BulkObservableCollection~ModuleVM~
        +SelectedItems: ObservableCollection~ModuleVM~
        +FilterText: string
        +SomethingMatched: bool
        +Descs: GridViewColumnDescs
        +GetSearchHelpText(): string
        +Sort(modules: IEnumerable~ModuleVM~): IEnumerable~ModuleVM~
    }
    class ModuleVM {
        +Module: DbgModule
        +NameObject: object
        +OptimizedModuleObject: object
        +DynamicModuleObject: object
        +InMemoryModuleObject: object
        +OrderObject: object
        +VersionObject: object
        +TimestampObject: object
        +AddressObject: object
        +ProcessObject: object
        +AppDomainObject: object
        +PathObject: object
        +IsUserCode: bool
    }
    ModulesVM "1" *-- "0..*" ModuleVM
```

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModulesVM.cs:48-51](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModulesVM.cs:103-104](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModuleVM.cs:30-31](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModuleVM.cs:50-62]()

### Call Stack Window

The `CallStackVM` displays the call stack for the current thread.

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CallStack/CallStackVM.cs:48-51]()

### Exceptions Window

The `ExceptionsVM` manages the configuration and display of exceptions.

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Exceptions/ExceptionsVM.cs:48-51]()

### Code Breakpoints Window

The `CodeBreakpointsVM` manages the list of code breakpoints. Each breakpoint is represented by a `CodeBreakpointVM`.

```mermaid
classDiagram
    class CodeBreakpointsVM {
        +AllItems: BulkObservableCollection~CodeBreakpointVM~
        +SelectedItems: ObservableCollection~CodeBreakpointVM~
        +FilterText: string
        +SomethingMatched: bool
        +Descs: GridViewColumnDescs
        +GetSearchHelpText(): string
        +Sort(breakpoints: IEnumerable~CodeBreakpointVM~): IEnumerable~CodeBreakpointVM~
    }
    class CodeBreakpointVM {
        +CodeBreakpoint: DbgCodeBreakpoint
        +IsEnabled: bool
        +IsBound: bool
        +IsVerified: bool
        +IsError: bool
        +ImageReference: ImageReference
        +NameObject: object
        +LabelsObject: object
        +ConditionObject: object
        +HitCountObject: object
        +FilterObject: object
        +WhenHitObject: object
        +ModuleObject: object
        +LabelsEditableValue: IEditableValue
        +LabelsEditValueProvider: IEditValueProvider
        +ConditionEditableValue: IEditableValue
        +ConditionEditValueProvider: IEditValueProvider
        +FilterEditableValue: IEditableValue
        +FilterEditValueProvider: IEditValueProvider
        +WhenHitEditableValue: IEditableValue
        +WhenHitEditValueProvider: IEditValueProvider
    }
    CodeBreakpointsVM "1" *-- "0..*" CodeBreakpointVM
```

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CodeBreakpoints/CodeBreakpointsVM.cs:48-51](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CodeBreakpoints/CodeBreakpointsVM.cs:103-104](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CodeBreakpoints/CodeBreakpointVM.cs:30-31](), [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/CodeBreakpoints/CodeBreakpointVM.cs:50-75]()

## Anti-Anti-Debug Subsystem

dnSpy includes an anti-anti-debug subsystem to help debug applications that try to detect and thwart debuggers. This subsystem can patch certain API calls to prevent the debugged application from detecting the debugger. For example, `ApiPatcherX86` is used for x86 processes.

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger/AntiAntiDebug/ApiPatcherX86.cs:20-22]()

## Current Object Management

The debugger maintains "current" objects that represent the focus of debugging:

- CurrentProcess: The process currently being interacted with
- CurrentRuntime: The runtime currently being debugged
- CurrentThread: The thread currently being examined

These are managed by the `DbgCurrentObject<T>` class and provide context for debugging operations.

Sources: [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:401-411]()

## Conclusion

The core debugger architecture in dnSpy provides a flexible and extensible framework for debugging different types of .NET applications. Its layered design with a central manager, abstract engines, and a comprehensive messaging system allows it to support multiple debugging scenarios while maintaining a consistent interface.

The architecture efficiently handles the complexities of modern debugging, including multi-process debugging, multiple runtimes, and different debugging APIs, all while providing a responsive user experience.

---

# Page: .NET Framework/Core Debugging

# .NET Framework/Core Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Build/AppHostPatcher/AppHostPatcher.csproj](Build/AppHostPatcher/AppHostPatcher.csproj)
- [Build/AppHostPatcher/Program.cs](Build/AppHostPatcher/Program.cs)
- [Extensions/dnSpy.AsmEditor/DnlibDialogs/Converters/BooleanToThicknessConverter.cs](Extensions/dnSpy.AsmEditor/DnlibDialogs/Converters/BooleanToThicknessConverter.cs)
- [Extensions/dnSpy.AsmEditor/SaveModule/DocumentSaver.cs](Extensions/dnSpy.AsmEditor/SaveModule/DocumentSaver.cs)
- [Extensions/dnSpy.AsmEditor/UndoRedo/Commands.cs](Extensions/dnSpy.AsmEditor/UndoRedo/Commands.cs)
- [Extensions/dnSpy.Debugger/AppHostInfoGenerator/AppHostInfoGenerator.csproj](Extensions/dnSpy.Debugger/AppHostInfoGenerator/AppHostInfoGenerator.csproj)
- [Extensions/dnSpy.Debugger/AppHostInfoGenerator/NRT.cs](Extensions/dnSpy.Debugger/AppHostInfoGenerator/NRT.cs)
- [Extensions/dnSpy.Debugger/AppHostInfoGenerator/Program.cs](Extensions/dnSpy.Debugger/AppHostInfoGenerator/Program.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Breakpoints/TextEditor/DbgBreakpointGlyphFormatterImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Breakpoints/TextEditor/DbgBreakpointGlyphFormatterImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Code/DbgBreakpointLocationFormatterImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Code/DbgBreakpointLocationFormatterImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Code/DbgDotNetNativeCodeLocationFactory.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Code/DbgDotNetNativeCodeLocationFactory.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Code/DbgDotNetNativeCodeLocationImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Code/DbgDotNetNativeCodeLocationImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Dialogs/DebugProgram/BreakProcessKindsUtils.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Dialogs/DebugProgram/BreakProcessKindsUtils.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Dialogs/DebugProgram/DotNetFrameworkStartDebuggingOptionsPage.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Dialogs/DebugProgram/DotNetFrameworkStartDebuggingOptionsPage.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfo.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfo.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.g.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.g.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostUtils.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostUtils.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Threads.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Threads.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DebugOptionsProviderImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DebugOptionsProviderImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DotNetFrameworkDbgEngineImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DotNetFrameworkDbgEngineImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgCorDebugInternalRuntimeImpl.NativeCode.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgCorDebugInternalRuntimeImpl.NativeCode.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgDotNetRawValueFactory.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgDotNetRawValueFactory.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgDotNetValueImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgDotNetValueImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/ExeUtils.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/ExeUtils.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/ModuleCreator.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/ModuleCreator.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Metadata/DbgDynamicModuleProviderImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Metadata/DbgDynamicModuleProviderImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Properties/dnSpy.Debugger.DotNet.CorDebug.Resources.Designer.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Properties/dnSpy.Debugger.DotNet.CorDebug.Resources.Designer.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Properties/dnSpy.Debugger.DotNet.CorDebug.Resources.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Properties/dnSpy.Debugger.DotNet.CorDebug.Resources.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Themes/wpf.styles.templates.xaml](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Themes/wpf.styles.templates.xaml)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Utilities/DotNetHelpers.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Utilities/DotNetHelpers.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dnSpy.Debugger.DotNet.CorDebug.csproj](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dnSpy.Debugger.DotNet.CorDebug.csproj)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/COM/CorDebug.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/COM/CorDebug.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/COM/MetaHost.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/COM/MetaHost.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/BreakProcessHelper.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/BreakProcessHelper.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/BreakProcessKind.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/BreakProcessKind.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorAppDomain.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorAppDomain.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorAssembly.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorAssembly.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorChain.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorChain.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorClass.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorClass.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorFrame.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorFrame.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorFunction.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorFunction.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorMDA.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorMDA.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorModule.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorModule.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorProcess.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorProcess.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorThread.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorThread.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorValue.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorValue.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CoreCLRHelper.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CoreCLRHelper.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DebugProcessOptions.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DebugProcessOptions.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DebuggeeVersionDetector.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DebuggeeVersionDetector.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DebuggerPauseState.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DebuggerPauseState.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnAppDomain.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnAppDomain.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnCodeBreakpoint.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnCodeBreakpoint.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnDebugger.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnDebugger.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnEval.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnEval.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnNativeCodeBreakpoint.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnNativeCodeBreakpoint.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnProcess.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnProcess.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnThread.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnThread.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/MDAPI.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/MDAPI.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/ProcessDataReaderFactory.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/ProcessDataReaderFactory.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/StartDebuggerException.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/StartDebuggerException.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdDynamicModuleHelper.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdDynamicModuleHelper.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdLazyMetadataBytes.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdLazyMetadataBytes.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMemberInfoEqualityComparer.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMemberInfoEqualityComparer.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdRuntime.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdRuntime.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdSigComparer.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdSigComparer.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/AssemblyNameEqualityComparer.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/AssemblyNameEqualityComparer.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdConstructorDefCOMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdConstructorDefCOMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdFieldDefCOMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdFieldDefCOMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdGenericParameterTypeCOMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdGenericParameterTypeCOMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdMethodDefCOMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdMethodDefCOMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdParameterDefCOMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdParameterDefCOMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdRuntimeImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdRuntimeImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/DebugProgram/BreakProcessKindsUtils.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/DebugProgram/BreakProcessKindsUtils.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/ModuleCreator.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/ModuleCreator.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/PortableExecutableHelper.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/PortableExecutableHelper.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Breakpoints/Code/TextEditor/DbgBreakpointGlyphFormatterImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Breakpoints/Code/TextEditor/DbgBreakpointGlyphFormatterImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Code/BreakpointFormatterService.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Code/BreakpointFormatterService.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Code/DbgBreakpointLocationFormatterImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Code/DbgBreakpointLocationFormatterImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Code/DbgDotNetCodeLocationImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Code/DbgDotNetCodeLocationImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Dialogs/DebugProgram/DotNetGenericDebugEngineGuidProvider.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Dialogs/DebugProgram/DotNetGenericDebugEngineGuidProvider.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Disassembly/DbgRuntimeNativeCodeProviderImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Disassembly/DbgRuntimeNativeCodeProviderImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/DbgBreakpointLocationFormatterService.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Breakpoints/Code/DbgBreakpointLocationFormatterService.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DbgProcessStarterService.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DbgProcessStarterService.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DefaultDbgProcessStarter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/DbgUI/DefaultDbgProcessStarter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Disassembly/DbgShowNativeCodeServiceImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Disassembly/DbgShowNativeCodeServiceImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModulesWindowColumnIds.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModulesWindowColumnIds.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ExpressionCompiler/RoslynExpressionCompilerMethods.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ExpressionCompiler/RoslynExpressionCompilerMethods.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet.CorDebug/Code/DbgDotNetNativeCodeLocation.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet.CorDebug/Code/DbgDotNetNativeCodeLocation.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet.CorDebug/DotNetFrameworkStartDebuggingOptions.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet.CorDebug/DotNetFrameworkStartDebuggingOptions.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/Code/DbgDotNetCodeLocation.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet/Code/DbgDotNetCodeLocation.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/Code/IDbgDotNetCodeLocation.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet/Code/IDbgDotNetCodeLocation.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/Disassembly/DbgDotNetNativeCode.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet/Disassembly/DbgDotNetNativeCode.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/DbgDotNetValue.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/DbgDotNetValue.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Code/DbgBreakpointLocationFormatter.cs](dnSpy/dnSpy.Contracts.Debugger/Breakpoints/Code/DbgBreakpointLocationFormatter.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Code/DbgCodeLocation.cs](dnSpy/dnSpy.Contracts.Debugger/Code/DbgCodeLocation.cs)
- [dnSpy/dnSpy.Contracts.Debugger/StartDebugging/DbgProcessStarter.cs](dnSpy/dnSpy.Contracts.Debugger/StartDebugging/DbgProcessStarter.cs)
- [dnSpy/dnSpy.Contracts.Debugger/StartDebuggingOptions.cs](dnSpy/dnSpy.Contracts.Debugger/StartDebuggingOptions.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Disassembly/NativeCode.cs](dnSpy/dnSpy.Contracts.DnSpy/Disassembly/NativeCode.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Disassembly/NativeCodeKind.cs](dnSpy/dnSpy.Contracts.DnSpy/Disassembly/NativeCodeKind.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Disassembly/Viewer/DisassemblyContentProvider.cs](dnSpy/dnSpy.Contracts.DnSpy/Disassembly/Viewer/DisassemblyContentProvider.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Disassembly/Viewer/DisassemblyContentProviderFactory.cs](dnSpy/dnSpy.Contracts.DnSpy/Disassembly/Viewer/DisassemblyContentProviderFactory.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Disassembly/Viewer/DisassemblyText.cs](dnSpy/dnSpy.Contracts.DnSpy/Disassembly/Viewer/DisassemblyText.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Disassembly/Viewer/DisassemblyViewerService.cs](dnSpy/dnSpy.Contracts.DnSpy/Disassembly/Viewer/DisassemblyViewerService.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Disassembly/Viewer/DisassemblyViewerServiceSettings.cs](dnSpy/dnSpy.Contracts.DnSpy/Disassembly/Viewer/DisassemblyViewerServiceSettings.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Images/ImageReference.cs](dnSpy/dnSpy.Contracts.DnSpy/Images/ImageReference.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Images/ImageReferenceConverter.cs](dnSpy/dnSpy.Contracts.DnSpy/Images/ImageReferenceConverter.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/MVVM/DataFieldVM.cs](dnSpy/dnSpy.Contracts.DnSpy/MVVM/DataFieldVM.cs)
- [dnSpy/dnSpy.Contracts.Logic/NRT.cs](dnSpy/dnSpy.Contracts.Logic/NRT.cs)
- [dnSpy/dnSpy/Disassembly/Viewer/DisassemblyContentProviderFactoryImpl.cs](dnSpy/dnSpy/Disassembly/Viewer/DisassemblyContentProviderFactoryImpl.cs)
- [dnSpy/dnSpy/Disassembly/Viewer/DisassemblyDocumentTabContent.cs](dnSpy/dnSpy/Disassembly/Viewer/DisassemblyDocumentTabContent.cs)
- [dnSpy/dnSpy/Disassembly/Viewer/DisassemblyViewerServiceImpl.cs](dnSpy/dnSpy/Disassembly/Viewer/DisassemblyViewerServiceImpl.cs)
- [dnSpy/dnSpy/Documents/TreeView/TypeReferencesFolderNodeImpl.cs](dnSpy/dnSpy/Documents/TreeView/TypeReferencesFolderNodeImpl.cs)
- [dnSpy/dnSpy/Images/ImageReferenceHelper.cs](dnSpy/dnSpy/Images/ImageReferenceHelper.cs)
- [dnSpy/dnSpy/Search/BooleanToThicknessConverter.cs](dnSpy/dnSpy/Search/BooleanToThicknessConverter.cs)

</details>



This page explains how dnSpy debugs applications running on the .NET Framework or .NET Core runtimes using Microsoft's CorDebug API. For information about debugging Mono-based applications (including Unity games), see [Mono/.NET Runtime Debugging]().

## Architecture Overview

The .NET Framework/Core debugging system in dnSpy integrates with the CLR's debugging services through a multi-layered architecture.

```mermaid
graph TD
    DbgManager["DbgManager<br>(Central Debugging Coordinator)"] --> DbgEngineImpl["DbgEngineImpl<br>(.NET Framework/Core Debug Engine)"]
    DbgEngineImpl --> DnDebugger["DnDebugger<br>(CorDebug API Wrapper)"]
    DnDebugger --> CorDebug["CorDebugXX<br>COM Interfaces"]
    CorDebug --> CLR["CLR Debugging Services<br>(.NET Runtime)"]
    
    subgraph "Value Representation"
        DbgEngineImpl --> DbgDotNetValueImpl["DbgDotNetValueImpl"]
        DbgDotNetValueImpl --> DbgCorValueHolder["DbgCorValueHolder"]
        DbgCorValueHolder --> CorValue["CorValue"]
    end
    
    subgraph "Expression Evaluation"
        DbgEngineImpl --> EvalSystem["Expression Evaluation"]
        EvalSystem --> DnEval["DnEval"]
        EvalSystem --> FuncEval["Function Evaluation"]
        DnEval --> CorEval["CorEval"]
    end
```

Sources: 
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs:54-919]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnDebugger.cs:34-706]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgDotNetValueImpl.cs:33-424]()

## Core Components

### DbgEngineImpl

The central class in the .NET Framework/Core debugging system is `DbgEngineImpl`, which implements the `DbgEngine` interface to integrate with dnSpy's debugging infrastructure.

```mermaid
graph TD
    DbgEngineImpl["DbgEngineImpl"] --> DbgEngine["DbgEngine<br>(Abstract Base)"]
    DbgEngineImpl -- "Creates" --> ObjectFactory["DbgObjectFactory"]
    DbgEngineImpl -- "Uses" --> DnDebugger["DnDebugger"]
    DbgEngineImpl -- "Manages" --> InternalRuntime["DbgCorDebugInternalRuntimeImpl"]
    DbgEngineImpl -- "Contains" --> CoreComponents["Core Components"]
    
    CoreComponents --> DebuggerThread["DebuggerThread"]
    CoreComponents --> DmdRuntime["DmdRuntime<br>(Reflection)"]
    CoreComponents --> ClrDac["ClrDac<br>(DAC Interface)"]
    
    DbgEngineImpl -- "Tracks" --> ManagedEntities["Managed Entities"]
    ManagedEntities --> AppDomains["AppDomains"]
    ManagedEntities --> Modules["Modules"]
    ManagedEntities --> Threads["Threads"]
    ManagedEntities --> Values["Values"]
```

This class:
- Handles process start/attach [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs:720-884]()
- Manages the lifetime of debugging objects (threads, modules, etc.) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs:101-109]()
- Processes debug events from `DnDebugger` [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs:148-247]()
- Implements evaluation features [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs:130-171]()
- Coordinates module loading, thread creation, and exception handling [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs:160-162]()

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs:55-127]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs:729-884]()

### DnDebugger

The `DnDebugger` class provides a managed wrapper around the unmanaged CorDebug COM interfaces, abstracting away the complexities of the raw API.

```mermaid
graph TD
    DnDebugger["DnDebugger"] -- "Wraps" --> ICorDebug["ICorDebug<br>(COM Interface)"]
    DnDebugger -- "Exposes" --> Events["Debug Events"]
    DnDebugger -- "Manages" --> Collections["Collections"]
    
    Events --> ProcessStateChanged["OnProcessStateChanged"]
    Events --> ThreadAdded["OnThreadAdded"] 
    Events --> AppDomainAdded["OnAppDomainAdded"]
    Events --> ModuleAdded["OnModuleAdded"]
    Events --> DebugCallbackEvent["DebugCallbackEvent"]
    
    Collections --> Processes["Processes"]
    Collections --> Breakpoints["Breakpoints"]
    Collections --> Steppers["Steppers"]
    
    DnDebugger -- "Creates" --> DnEval["DnEval<br>(Evaluation)"]
    DnDebugger -- "Implements" --> ProcessControl["Process Control<br>(Continue, Break, etc.)"]
```

Key responsibilities:
- Wraps the unmanaged CorDebug API [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnDebugger.cs:38]()
- Provides events for debug callbacks [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnDebugger.cs:90-134]()
- Manages object collections (processes, threads, etc.) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnDebugger.cs:39-46]()
- Handles stepping, breakpoints, and evaluation [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnDebugger.cs:43-44]()

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnDebugger.cs:36-185]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnDebugger.cs:359-420]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnDebugger.cs:433-560]()

### Value Representation

Values in the debuggee are represented through a hierarchy of classes:

| Class | Purpose |
|-------|---------|
| `DbgDotNetValueImpl` | High-level representation of .NET values |
| `DbgCorValueHolder` | Manages lifetime of underlying CorValue |
| `CorValue` | Wrapper around ICorDebugValue COM interfaces |

The `DbgDotNetValueImpl` class implements the `DbgDotNetValue` interface and provides access to:
- Type information [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgDotNetValueImpl.cs:34]()
- Raw value data [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgDotNetValueImpl.cs:58]()
- Array elements (for array types) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgDotNetValueImpl.cs:167-191]()
- Memory addresses [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgDotNetValueImpl.cs:200-201]()
- Dereferenced values (for pointers and references) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgDotNetValueImpl.cs:81-99]()

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgDotNetValueImpl.cs:33-73]()
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/DbgDotNetValue.cs:32-144]()

## Debugging Process

### Starting a Debug Session

The debugging process begins with either launching a new application or attaching to an existing one:

```mermaid
sequenceDiagram
    participant UI as UI/DbgManager
    participant Engine as DbgEngineImpl
    participant DnDebugger
    participant CLR as .NET Runtime
    
    UI->>Engine: Start(options)
    alt Starting New Process
        Engine->>Engine: StartCore(options)
        Engine->>DnDebugger: DebugProcess(options)
    else Attaching to Process
        Engine->>Engine: AttachCore(options)
        Engine->>DnDebugger: Attach(options)
    end
    DnDebugger->>CLR: Initialize Debugging
    CLR-->>DnDebugger: Debug Events
    DnDebugger-->>Engine: Events Forwarded
    Engine-->>UI: Send DbgMessage
```

The debugging options differ depending on whether it's .NET Framework or .NET Core:
- .NET Framework: Uses `DesktopCLRTypeDebugInfo` with version information [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DebugProcessOptions.cs:30]()
- .NET Core: Uses `CoreCLRTypeDebugInfo` with dbgshim.dll information [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DebugProcessOptions.cs:38]()

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs:720-884]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DebugProcessOptions.cs:29-46]()

### Debug Event Handling

Debug events from the CLR are processed through a chain of event handlers:

1. CLR raises events through the CorDebug API [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/COM/CorDebug.cs:100-101]()
2. `DnDebugger` receives these via its callback implementation [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnDebugger.cs:303-494]()
3. `DnDebugger` wraps raw events into more manageable objects [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnDebugger.cs:303-494]()
4. `DbgEngineImpl` processes these events and takes appropriate actions [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs:148-247]()
5. Information is sent to the UI through the `DbgManager` [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs:156]()

The main event types include:

| Event | Description |
|-------|-------------|
| CreateProcess | Process has started |
| CreateAppDomain | AppDomain has been created |
| LoadModule | Module has been loaded |
| CreateThread | Thread has been created |
| Exception | Exception has been thrown |
| BreakpointHit | Breakpoint has been hit |
| StepComplete | Step operation has completed |
| EvalComplete | Expression evaluation completed |

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs:148-247]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnDebugger.cs:303-494]()

### Breakpoints and Stepping

Breakpoints are managed through a multi-layered system:

```mermaid
graph TD
    DbgManager["DbgManager<br>(High-level)"] -- "Creates" --> DbgBreakpoint["DbgBreakpoint<br>(User Breakpoint)"]
    DbgBreakpoint -- "Mapped to" --> DbgBoundCodeBreakpoint["DbgBoundCodeBreakpoint<br>(Bound Location)"]
    DbgBoundCodeBreakpoint -- "Implemented by" --> ModuleCodeBreakpoint["ModuleCodeBreakpoint<br>(Engine Level)"]
    ModuleCodeBreakpoint -- "Uses" --> CorFunctionBreakpoint["CorFunctionBreakpoint<br>(CorDebug Level)"]
    
    DbgManager -- "Requests" --> Stepping["Stepping Operation"]
    Stepping -- "Implemented by" --> CorStepper["CorStepper<br>(Stepping Implementation)"]
    CorStepper -- "Types" --> StepTypes["Step Types"]
    StepTypes --> StepIn["Step Into"]
    StepTypes --> StepOver["Step Over"]
    StepTypes --> StepOut["Step Out"]
```

The system supports various breakpoint types:
- IL code breakpoints (in managed code) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnDebugger.cs:143]()
- Native code breakpoints (in JIT-compiled code) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnDebugger.cs:144]()
- Special breakpoints (entry point, module constructor) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/BreakProcessHelper.cs:47-49]()

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnCodeBreakpoint.cs:25-183]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnDebugger.cs:431-560]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/BreakProcessHelper.cs:31-183]()

## Expression Evaluation

Expression evaluation is a core feature that allows inspecting and modifying values during debugging.

```mermaid
graph TD
    ExpressionEvaluation["Expression Evaluation"] --> FuncEval["Function Evaluation<br>(FuncEvalCall_CorDebug)"]
    ExpressionEvaluation --> ValueRetrieval["Value Retrieval<br>(CreateValue_CorDebug)"]
    ExpressionEvaluation --> ValueModification["Value Modification<br>(StoreValue_CorDebug)"]
    
    FuncEval --> CheckFuncEval["Check if evaluation is allowed"]
    CheckFuncEval -- "Allowed" --> DnEvalCreation["Create DnEval"]
    DnEvalCreation --> ArgumentConversion["Convert arguments to CorValues"]
    ArgumentConversion --> FunctionCall["Call function via CorDebug"]
    FunctionCall --> ResultProcessing["Process result/exception"]
    
    CheckFuncEval -- "Not allowed" --> ErrorResult["Return error result"]
    
    ResultProcessing --> CreateDotNetValue["Create DbgDotNetValue"]
    CreateDotNetValue --> ReturnValueResult["Return DbgDotNetValueResult"]
```

The evaluation system handles:
- Calling methods in the debugged process [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs:130-131]()
- Accessing properties and fields [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs:300-301]()
- Creating new objects [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs:130-131]()
- Boxing/unboxing values [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/EvalArgumentConverter.cs:100-101]()
- Handling exceptions during evaluation [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs:230-231]()
- Timeout management [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs:154]()

Key challenges in function evaluation:
- Ensuring the process is in a state where evaluation is possible [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs:118-127]()
- Managing thread execution during evaluation [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs:152-153]()
- Handling timeouts and cancellation [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs:154]()
- Converting between managed and unmanaged value representations [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/EvalArgumentConverter.cs:157-158]()

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs:130-171]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs:172-252]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnEval.cs:69-117]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/EvalArgumentConverter.cs:53-214]()

### Error Handling

Expression evaluation can fail for various reasons. The system uses `DbgDotNetValueResult` to represent success, exceptions, or errors:

| Result Type | Meaning |
|-------------|---------|
| Normal Result | Evaluation succeeded, value available |
| Exception Result | Method threw an exception during evaluation |
| Error Result | Evaluation couldn't be performed |

Common error scenarios include:
- Process not paused [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs:119]()
- Function evaluation disabled [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs:124]()
- Evaluation timeout [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs:123]()
- Unhandled exception has occurred [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs:122]()
- Thread is at an unsafe point [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Properties/dnSpy.Debugger.DotNet.CorDebug.Resources.Designer.cs:100]()
- Cross-thread dependency detected [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Properties/dnSpy.Debugger.DotNet.CorDebug.Resources.Designer.cs:101]()

Sources:
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/DbgDotNetValueResult.cs:26-88]()
- [dnSpy/dnSpy.Contracts.Debugger/Engine/Evaluation/PredefinedEvaluationErrorMessages.cs:26-91]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Properties/dnSpy.Debugger.DotNet.CorDebug.Resources.Designer.cs:100-101]()

## Technical Challenges

### Runtime Support Differences

Debugging .NET Framework vs .NET Core involves different initialization approaches:

| Runtime | Initialization Method | Key Components |
|---------|----------------------|----------------|
| .NET Framework | Uses `DesktopCLRTypeDebugInfo` | Loads through ICLRMetaHost |
| .NET Core | Uses `CoreCLRTypeDebugInfo` | Loads through dbgshim.dll |

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnDebugger.cs:218-255]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DebugProcessOptions.cs:29-64]()

### AppHost Detection

For .NET Core applications, dnSpy needs to detect if the executable is an AppHost and identify the actual managed DLL it hosts. This is crucial for correctly loading symbols and setting breakpoints.

```mermaid
graph TD
    AppHostDetection["AppHost Detection"] --> IsDotNetAppHostV1["IsDotNetAppHostV1 (2.x, older 3.0)"]
    AppHostDetection --> IsDotNetBundleV1["IsDotNetBundleV1 (older 3.0)"]
    AppHostDetection --> IsDotNetBundleV2_or_AppHost["IsDotNetBundleV2_or_AppHost (3.0+)"]
    
    IsDotNetAppHostV1 -- "Checks" --> FileExtension[".exe"]
    FileExtension --> PEFile["PE File & EXE"]
    PEFile --> NoDotNetMetadata["No .NET Metadata"]
    NoDotNetMetadata --> CompanionDLL["Companion .dll exists with .NET Metadata"]
    
    IsDotNetBundleV1 -- "Checks" --> BundleSignature["Bundle Signature (0x0E.NetCoreBundle)"]
    
    IsDotNetBundleV2_or_AppHost -- "Checks" --> AppHostSignatureV2["SHA256(.net core bundle)"]
    
    AppHostDetection -- "If AppHost" --> TryGetAppHostEmbeddedDotNetDllPath["TryGetAppHostEmbeddedDotNetDllPath"]
    TryGetAppHostEmbeddedDotNetDllPath -- "Reads" --> EmbeddedRelPath["Embedded Relative Path"]
    EmbeddedRelPath --> ResolveManagedDLL["Resolve Managed DLL Path"]
```

- **`IsDotNetAppHostV1`**: Detects .NET Core 2.x and older 3.0 preview AppHosts. It checks for an `.exe` file that is a PE executable, has no .NET metadata, and has a companion `.dll` with the same name that *does* have .NET metadata. [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostUtils.cs:45-78]()
- **`IsDotNetBundleV1`**: Detects older .NET Core 3.0 previews that used a specific bundle signature at the end of the executable. [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostUtils.cs:81-105]()
- **`IsDotNetBundleV2_or_AppHost`**: Detects .NET Core 3.0 and later AppHosts/single-file bundles by looking for a specific SHA256 signature. [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostUtils.cs:108-116]()
- **`TryGetAppHostEmbeddedDotNetDllPath`**: If an AppHost is detected, this function attempts to extract the embedded relative path to the actual managed DLL from the executable's patched section. [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostUtils.cs:135-178]() This relies on `AppHostInfoData` which contains known AppHost signatures and offsets. [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.cs:24-53]()

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostUtils.cs:45-178]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.cs:24-53]()
- [Extensions/dnSpy.Debugger/AppHostInfoGenerator/Program.cs:38-91]()

### Dynamic Module Handling

Special handling is required for dynamic modules (generated at runtime):

```mermaid
graph TD
    DynamicModule["Dynamic Module Detection"] --> ModuleAdded["Module Added Event"]
    ModuleAdded --> IsDynamic["Check if IsDynamic"]
    IsDynamic -- "Yes" --> SpecialHandling["Special Handling"]
    SpecialHandling --> UpdateModuleIds["Update ModuleId"]
    UpdateModuleIds --> NotifyRefresh["Notify Module Refreshed"]
    
    ModuleAdded -- "Load Class Events" --> LoadClass["Load Class Event"]
    LoadClass --> UpdateDynamicModuleIds["UpdateDynamicModuleIds"]
    UpdateDynamicModuleIds --> UpdateMetadata["Update Metadata"]
```

Dynamic modules require special consideration because:
- Their names can change after creation [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorModule.cs:30-31]()
- Metadata is populated incrementally as types are defined [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs:129]()
- References to them need to be updated when metadata changes [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs:616-656]()

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs:616-656]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorModule.cs:30-104]()

### Thread Management

Thread management is complex due to:
- The need to detect the main thread [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Threads.cs:47]()
- Handling thread suspension during evaluation [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs:152-153]()
- Managing thread state for stepping operations [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Threads.cs:85]()
- Tracking thread properties (ID, name, kind) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Threads.cs:66-87]()

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Threads.cs:42-204]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Threads.cs:267-325]()

### Performance Optimization

The debugger includes several optimizations:
- Caching of debug information [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs:80-83]()
- Efficient handling of value handles [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs:42-47]()
- Lazy loading of metadata [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdLazyMetadataBytes.cs:20-21]()
- Special handling for primitive values to avoid function evaluation [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs:522-569]()

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineLanguageImpl.cs:114-171]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs:522-569]()

---

# Page: Mono/.NET Runtime Debugging

# Mono/.NET Runtime Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extensions/dnSpy.AsmEditor/Commands/ClipboardDataHolder.cs](Extensions/dnSpy.AsmEditor/Commands/ClipboardDataHolder.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/MDEditor/MDWriter.cs](Extensions/dnSpy.AsmEditor/Compiler/MDEditor/MDWriter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/CallStack/DbgEngineStackWalkerImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/CallStack/DbgEngineStackWalkerImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Dialogs/AttachToProcess/DebuggableProcesses.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Dialogs/AttachToProcess/DebuggableProcesses.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Dialogs/AttachToProcess/DotNetFrameworkAttachProgramOptionsProvider.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Dialogs/AttachToProcess/DotNetFrameworkAttachProgramOptionsProvider.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Attach/CorDebugAttachToProgramOptions.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Attach/CorDebugAttachToProgramOptions.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineProviderImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineProviderImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgCorDebugInternalRuntimeImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgCorDebugInternalRuntimeImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/EvalArgumentConverter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/EvalArgumentConverter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorCode.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorCode.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CordbgErrors.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CordbgErrors.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdDeclSecurityReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdDeclSecurityReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/CallStack/DbgEngineStackWalkerImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/CallStack/DbgEngineStackWalkerImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/CallStack/ILDbgEngineStackFrame.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/CallStack/ILDbgEngineStackFrame.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/AttachToProcess/ProcessUtils.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/AttachToProcess/ProcessUtils.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/AttachToProcess/UnityEditorAttachProgramOptionsProvider.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/AttachToProcess/UnityEditorAttachProgramOptionsProvider.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/AttachToProcess/UnityPlayerAttachProgramOptionsProvider.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/AttachToProcess/UnityPlayerAttachProgramOptionsProvider.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/DebugMenuCommands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/DebugMenuCommands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/DebugProgram/MonoConnectStartDebuggingOptionsPage.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/DebugProgram/MonoConnectStartDebuggingOptionsPage.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/DebugProgram/MonoConnectStartDebuggingOptionsPageBase.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/DebugProgram/MonoConnectStartDebuggingOptionsPageBase.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/DebugProgram/MonoStartDebuggingOptionsPage.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/DebugProgram/MonoStartDebuggingOptionsPage.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/DebugProgram/UnityConnectStartDebuggingOptionsPage.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/DebugProgram/UnityConnectStartDebuggingOptionsPage.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/DebugProgram/UnityStartDebuggingOptionsPage.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/DebugProgram/UnityStartDebuggingOptionsPage.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.Evaluation.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.Evaluation.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.Threads.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.Threads.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineProviderImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineProviderImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/DbgDotNetRawValueFactory.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/DbgDotNetRawValueFactory.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/DbgDotNetValueImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/DbgDotNetValueImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/DbgMonoDebugInternalRuntimeImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/DbgMonoDebugInternalRuntimeImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/EvalArgumentConverter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/EvalArgumentConverter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/MemberMirrorUtils.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/MemberMirrorUtils.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/MethodCache.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/MethodCache.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/MonoDebugTypeCreator.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/MonoDebugTypeCreator.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/MonoValueTypeCreator.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/MonoValueTypeCreator.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/ValueLocations.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/ValueLocations.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/FuncEvalFactory.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/FuncEvalFactory.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/ReflectionTypeCreator.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/ReflectionTypeCreator.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.Designer.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.Designer.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Themes/wpf.styles.templates.xaml](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Themes/wpf.styles.templates.xaml)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/dnSpy.Debugger.DotNet.Mono.csproj](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/dnSpy.Debugger.DotNet.Mono.csproj)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/Interpreter/DebuggerRuntimeImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/Interpreter/DebuggerRuntimeImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Attach/AppCommandLineArgsHandler.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Attach/AppCommandLineArgsHandler.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Attach/AttachableProcessImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Attach/AttachableProcessImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Attach/AttachableProcessInfo.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Attach/AttachableProcessInfo.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Attach/AttachableProcessesServiceImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Attach/AttachableProcessesServiceImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Attach/Win32CommandLineProvider.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Attach/Win32CommandLineProvider.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Dialogs/AttachToProcess/AttachProgramOptionsAggregator.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Dialogs/AttachToProcess/AttachProgramOptionsAggregator.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Dialogs/AttachToProcess/AttachProgramOptionsAggregatorImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Dialogs/AttachToProcess/AttachProgramOptionsAggregatorImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Dialogs/AttachToProcess/AttachToProcessDlg.xaml](Extensions/dnSpy.Debugger/dnSpy.Debugger/Dialogs/AttachToProcess/AttachToProcessDlg.xaml)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Dialogs/AttachToProcess/AttachToProcessVM.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Dialogs/AttachToProcess/AttachToProcessVM.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Dialogs/AttachToProcess/ProgramVM.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Dialogs/AttachToProcess/ProgramVM.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Dialogs/AttachToProcess/ShowAttachToProcessDialogImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Dialogs/AttachToProcess/ShowAttachToProcessDialogImpl.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/EnumInfo.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/EnumInfo.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet.Mono/MonoConnectStartDebuggingOptions.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet.Mono/MonoConnectStartDebuggingOptions.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet.Mono/MonoConnectStartDebuggingOptionsBase.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet.Mono/MonoConnectStartDebuggingOptionsBase.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet.Mono/UnityConnectStartDebuggingOptions.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet.Mono/UnityConnectStartDebuggingOptions.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/IDbgDotNetRuntime.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/IDbgDotNetRuntime.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Attach/AttachProgramOptions.cs](dnSpy/dnSpy.Contracts.Debugger/Attach/AttachProgramOptions.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Attach/AttachProgramOptionsProvider.cs](dnSpy/dnSpy.Contracts.Debugger/Attach/AttachProgramOptionsProvider.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Attach/AttachProgramOptionsProviderFactory.cs](dnSpy/dnSpy.Contracts.Debugger/Attach/AttachProgramOptionsProviderFactory.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Attach/AttachableProcess.cs](dnSpy/dnSpy.Contracts.Debugger/Attach/AttachableProcess.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Attach/AttachableProcessesService.cs](dnSpy/dnSpy.Contracts.Debugger/Attach/AttachableProcessesService.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Attach/Dialogs/ShowAttachToProcessDialogOptions.cs](dnSpy/dnSpy.Contracts.Debugger/Attach/Dialogs/ShowAttachToProcessDialogOptions.cs)
- [dnSpy/dnSpy.Contracts.Debugger/StartDebugging/Dialog/StartDebuggingOptionsPage.cs](dnSpy/dnSpy.Contracts.Debugger/StartDebugging/Dialog/StartDebuggingOptionsPage.cs)
- [dnSpy/dnSpy/Hex/Files/DotNet/StringsHeapImpl.cs](dnSpy/dnSpy/Hex/Files/DotNet/StringsHeapImpl.cs)

</details>



This page details how dnSpy debugs Mono and Unity applications by implementing support for the Mono Soft Debugger protocol. It explains the core class `DbgEngineImpl` used for the Mono debugger engine, the `MonoDebug` thread managing debug events, handling of value and mirror objects, stack walking, method resolution, and Unity-specific options for attaching and launching debugging sessions.

## 1. Overview

dnSpy supports debugging Mono runtime applications—including Unity games—via the Mono Soft Debugger protocol. This remote debugging protocol communicates over TCP/IP with the Mono runtime's debug agent, allowing dnSpy to start or attach to Mono and Unity processes for rich debugging scenarios.

The Mono debugging engine handles connecting to the debugger agent, processing runtime debug events (breakpoints, steps, exceptions), managing threads and stack frames, and evaluating expressions in the target process context.

Key capabilities include:
- Launching or attaching to Mono and Unity processes
- Event-driven debugging with breakpoint, step, and exception handling
- Sophisticated expression evaluation and function invocation
- Runtime feature detection for compatibility with various Mono versions
- Special handling for Unity's modified Mono runtime

Sources:  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.cs:49-81]()  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/dnSpy.Debugger.DotNet.Mono.csproj:1-50]()

---

## 2. Architecture

The architecture centers on the class `DbgEngineImpl`, which integrates with Mono's Soft Debugger API (`Mono.Debugger.Soft.VirtualMachine`) and translates runtime events and data into dnSpy's debugging abstractions. It works in conjunction with the runtime implementation `DbgMonoDebugInternalRuntimeImpl` which provides evaluation and type mapping services.

### Key Components Diagram

```mermaid
graph TB
    subgraph "dnSpy Core"
        DbgManager["DbgManager<br>(Orchestrates Debug Engines)"]
    end
    
    subgraph "Mono Debug Engine"
        DbgEngineImpl["DbgEngineImpl<br>(Mono Debug Engine)"]
        DbgMonoInternalRuntime["DbgMonoDebugInternalRuntimeImpl<br>(Runtime Implementation)"]
    end
    
    subgraph "Mono Runtime Debug Protocol"
        VM["VirtualMachine<br>(Mono Debugger.Soft API)"]
        EventRequests["Event Requests<br>(Breakpoints, Steps, etc.)"]
    end
    
    subgraph "Evaluation & Types"
        FuncEvalFactory["FuncEvalFactory<br>(Function Evaluator)"]
        ValueLocations["ValueLocation Types"]
        DbgDotNetValueImpl["DbgDotNetValueImpl<br>(Value Wrapper)"]
        ReflectionTypeCreator["ReflectionTypeCreator"]
        MonoDebugTypeCreator["MonoDebugTypeCreator"]
        MethodCache["MethodCache"]
    end
    
    DbgManager --> DbgEngineImpl
    DbgEngineImpl --> VM
    DbgEngineImpl --> DbgMonoInternalRuntime
    DbgEngineImpl --> FuncEvalFactory
    DbgMonoInternalRuntime --> ValueLocations
    DbgMonoInternalRuntime --> MethodCache
    ReflectionTypeCreator --> DbgMonoInternalRuntime
    MonoDebugTypeCreator --> DbgMonoInternalRuntime
    DbgDotNetValueImpl --> FuncEvalFactory
```

- **DbgEngineImpl**: The primary Mono debugging engine implementing connection, event handling, and thread/stack management.
- **VirtualMachine**: The Mono.Debugger.Soft VM interface for the debugged target.
- **DbgMonoDebugInternalRuntimeImpl**: Implements the .NET runtime interface for Mono, responsible for expression evaluation, type mapping, and value management.
- **FuncEvalFactory**: Creates and manages function call evaluations inside the debugged process.
- **ValueLocations & DbgDotNetValueImpl**: Represent memory locations and values for expression evaluation.
- **ReflectionTypeCreator / MonoDebugTypeCreator / MethodCache**: Handle bridging Mono debug runtime types and members with dnSpy’s reflection metadata.

Sources:  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.cs:49-164]()  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/DbgMonoDebugInternalRuntimeImpl.cs:42-85]()

---

## 3. Connection Process

dnSpy supports multiple ways to connect to a Mono or Unity runtime:

- **Launching a new Mono process** with debugger agent enabled
- **Launching a Unity game** with special environment variables to enable debugging
- **Attaching to an existing Mono process** with an active debugger agent
- **Connecting to a running Unity game** that exposes a debugger agent

### Connection Workflow Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant dnSpy
    participant MonoRuntime as "Mono Runtime"
    
    User->>dnSpy: Initiate debug session
    alt Launch Mono
        dnSpy->>MonoRuntime: Start process with debugging enabled
        dnSpy->>MonoRuntime: Connect to debugger agent via TCP/IP
    else Launch Unity
        dnSpy->>MonoRuntime: Set environment variables for debugging
        dnSpy->>MonoRuntime: Launch Unity executable
        dnSpy->>MonoRuntime: Connect to debugger agent
    else Attach to Mono
        dnSpy->>MonoRuntime: Connect to running debugger agent
    end
    
    MonoRuntime-->>dnSpy: Establish connection
    dnSpy->>MonoRuntime: Register for events (breakpoints, exceptions, steps)
    dnSpy->>User: Debugging ready
```

- The entry point in code is the `StartCore` method of `DbgEngineImpl`, which handles different debugging options such as `MonoStartDebuggingOptions`, `UnityStartDebuggingOptions`, and `MonoConnectStartDebuggingOptions`.
- The engine initiates connection attempts with configurable timeouts and retries.
- After connection, event handling thread (`MonoDebugThread`) is started for asynchronous event processing.

Sources:  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.cs:269-475]()

---

## 4. Event Handling and Debug Loop

Once connected, the debugger engine operates an event processing thread—the `MonoDebugThread`. This thread continuously receives event sets from the Mono runtime's debugging agent and dispatches them into dnSpy's engine event model.

### Event Processing Flow Diagram

```mermaid
flowchart TB
    Start["Start MonoDebugThread"] --> ConnectVM["Connect & Initialize VirtualMachine"]
    ConnectVM --> EnableEvents["Enable Debugging Events"]
    EnableEvents --> Loop["Event Processing Loop"]
    
    subgraph EventLoop ["MonoDebugThread Main Loop"]
        Loop --> GetEvents["vm.GetNextEventSet()"]
        GetEvents --> OnEvents["OnDebuggerEvents(eventSet)"]
        OnEvents --> ProcessEachEvent["Process Individual Events"]
        ProcessEachEvent --> SendUIUpdates["Send Messages To UI"]
        SendUIUpdates --> Loop
    end
```

- Events handled include:
  - `BreakpointHit`: Handles hitting breakpoints and state transition to paused
  - `StepComplete`: Handles completion of step operations
  - `Exception`: Detects runtime exceptions, including unhandled exceptions
  - `UserBreak`: User-initiated breaks (e.g., pause)
  - `AppDomainCreate/Unload`: Tracks application domains
  - `AssemblyLoad/Unload`: Tracks module assemblies loaded/unloaded
  - `ThreadStart/Death`: Monitors thread lifecycle

- Event processing ensures synchronization with dnSpy's dispatcher thread and updates public debugger interfaces.

Sources:  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.cs:544-990]()

---

## 5. Thread and Stack Frame Management

### Thread Management

dnSpy maintains mappings for Mono threads via `ThreadMirror` objects and maps them to `DbgEngineThread` engine thread instances and `DbgThread` public abstractions.

```mermaid
graph TB
    ThreadMirror["ThreadMirror (Mono Thread Instance)"]
    DbgEngineThread["DbgEngineThread (Engine Thread)"]
    DbgThread["DbgThread (Public Interface)"]
    DbgThreadData["DbgThreadData (Metadata)"]

    ThreadMirror --> DbgEngineThread
    DbgEngineThread --> DbgThread
    DbgThread --- DbgThreadData
```

- `DbgThreadData` caches thread properties such as name, managed ID, thread kind (main, finalizer, pool), and suspended state.
- Thread names and managed thread IDs are refreshed periodically with func-eval calls when appropriate.
- Special handling disables some func-eval calls on buggy Unity runtimes to avoid crashes.

Sources:  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.Threads.cs:40-215]()

### Stack Frames

Stack frames are represented via layering:

```mermaid
graph TD
    MonoStackFrame["StackFrame (Mono Debugger)"]
    ILDbgEngineStackFrame["ILDbgEngineStackFrame (dnSpy IL Frame Wrapper)"]
    DbgStackFrame["DbgStackFrame (Public Stack Frame)"]

    MonoStackFrame --> ILDbgEngineStackFrame
    ILDbgEngineStackFrame --> DbgStackFrame
```

- `ILDbgEngineStackFrame` provides source code location, method tokens, and module references.
- Supports fingerprinting and rehydrating frames for UI call stack presentation and debugging evaluation context.

Sources:  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/CallStack/ILDbgEngineStackFrame.cs:34-142]()  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/CallStack/DbgEngineStackWalkerImpl.cs:31-34]()

---

## 6. Expression Evaluation

### Evaluation Architecture

Expression evaluation relies on wrapping Mono values and memory locations into dnSpy debugger objects.

```mermaid
graph TB
    DbgEvaluationInfo["DbgEvaluationInfo (Context + Frame)"]
    IDbgDotNetRuntime["IDbgDotNetRuntime (Runtime Interface)"]
    DbgMonoDebugRuntime["DbgMonoDebugInternalRuntimeImpl"]
    FuncEvalFactory["FuncEvalFactory"]
    ValueLocation["ValueLocation (Memory Abstraction)"]
    DbgDotNetValueImpl["DbgDotNetValueImpl (Value Wrapper)"]
    RawValueFactory["DbgDotNetRawValueFactory"]

    DbgEvaluationInfo --> DbgMonoDebugRuntime
    DbgMonoDebugRuntime --> FuncEvalFactory
    DbgMonoDebugRuntime --> ValueLocation
    ValueLocation --> DbgDotNetValueImpl
    DbgDotNetValueImpl --> RawValueFactory
```

- `DbgMonoDebugInternalRuntimeImpl` implements `IDbgDotNetRuntime` for Mono, handling:
  - Field loads/stores
  - Method invocations
  - Object allocation
  - Array element access
- `ValueLocation` abstractions represent locations such as static fields, instance fields, array elements.
- `DbgDotNetValueImpl` wraps the native `Mono.Debugger.Soft.Value` objects.
- `DbgDotNetRawValueFactory` converts native Mono values to raw .NET types for UI presentation.

Sources:  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/DbgMonoDebugInternalRuntimeImpl.cs:42-226]()  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/ValueLocations.cs:28-33]()  

### Value Representation

`DbgDotNetValueImpl` encapsulates a Mono `Value` and provides:
- Type information
- Null value detection (including null-by-ref pointers)
- Indirect loading and storing for byrefs/pointers
- Array length and dimension info
- Access to array elements and dereferencing

It manages lifetimes and tracks values to dispose upon continuing execution.

Sources:  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/DbgDotNetValueImpl.cs:30-72]()  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/DbgDotNetRawValueFactory.cs:31-50]()

### Function Evaluation (FuncEval)

Function evaluation allows calling methods inside the debugged process, constructing objects, and evaluating complex expressions.

```mermaid
sequenceDiagram
    participant UI as "Debugger UI"
    participant Engine as "DbgEngineImpl"
    participant FuncEval as "FuncEvalFactory"
    participant VM as "Mono VirtualMachine"
    
    UI->>Engine: Request expression evaluation
    Engine->>FuncEval: Create FuncEval session
    FuncEval->>VM: Suspend threads
    FuncEval->>VM: Invoke method / constructor
    VM-->>FuncEval: Return evaluation result
    FuncEval->>VM: Resume threads
    FuncEval-->>Engine: Return expression value
    Engine-->>UI: Display evaluation result
```

- Managed by `FuncEvalFactory` and individual `FuncEval` instances.
- Supports timeouts and cancellation to avoid deadlocks.
- Suspends other threads during evaluation to maintain debug consistency.
- Converts arguments and return values between Mono values and dnSpy's debugger metadata.

Sources:  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/FuncEvalFactory.cs:28-62]()  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.Evaluation.cs:35-213]()

---

## 7. Special Considerations for Unity

Unity embeds a customized Mono runtime with specific debugging behaviors. dnSpy adapts to these differences:

| Unity Feature                   | Implementation Detail                                                                            |
|-------------------------------|------------------------------------------------------------------------------------------------|
| Enabling Debugging             | Uses environment variables `DNSPY_UNITY_DBG` and `DNSPY_UNITY_DBG2` for debug process launches  |
| Attach Process Options         | Specialized attach options in UI and code to detect Unity games and configure settings          |
| Runtime Identifiers            | Uses dedicated runtime tags and GUIDs for Unity (`DotNetUnity` tag)                            |
| Error Messages                | Localized and specific messages help users fix Unity debugging issues                           |
| Feature Disabling              | Disables features or workarounds older Unity Mono runtime bugs (e.g., no generic methods)       |

Unity connection involves setting special environment variables before launching processes, and identifying Unity runtime via the Mono runtime kind `MonoDebugRuntimeKind.Unity`. This affects debug options and feature sets.

Sources:  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.cs:321-371]()  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.resx:234-236]()

---

## 8. Runtime Feature Detection

The debugger interrogates the Mono runtime version to enable or disable features accordingly.

```mermaid
graph LR
    VMVersion["VirtualMachine.Version"] --> FeatureFlags["Runtime Feature Flags (DbgDotNetRuntimeFeatures)"]
    FeatureFlags --> ObjectIds["ObjectIds (Always Enabled)"]
    VMVersion -->|< 2.24| NoGenericMethods["NoGenericMethods: Disables generic method support"]
    VMVersion -->|< 2.35| NoAsyncStepObjectId["NoAsyncStepObjectId: Disables async step object ids"]
    VMVersion -->|< 2.46| NoDereferencePointers["NoDereferencePointers: Disables pointer dereference support"]
```

- `DbgMonoDebugInternalRuntimeImpl.CalculateFeatures` method reads the runtime version and prepares the feature set flags.
- These flags inform other components which features to enable or disable to avoid runtime errors or bugs.

Sources:  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/DbgMonoDebugInternalRuntimeImpl.cs:74-84]()

---

## 9. Type System Handling

There is an intricate system that bridges Mono debug type representations to dnSpy's Dmd-based reflection types.

### Type System Components Diagram

```mermaid
graph TB
    subgraph "Mono Runtime Types"
        TypeMirror["TypeMirror"]
        MethodMirror["MethodMirror"]
        FieldInfoMirror["FieldInfoMirror"]
    end
    
    subgraph "dnSpy Reflection Types"
        DmdType["DmdType"]
        DmdMethodBase["DmdMethodBase"]
        DmdFieldInfo["DmdFieldInfo"]
    end
    
    subgraph "Bridging Components"
        TypeCache["TypeCache (Caches mappings)"]
        ReflectionTypeCreator["ReflectionTypeCreator<br>(Mono -> Dmd)"]
        MonoDebugTypeCreator["MonoDebugTypeCreator<br>(Dmd -> Mono)"]
        MethodCache["MethodCache<br>(Method mapping)"]
    end
    
    TypeMirror <--> ReflectionTypeCreator --> DmdType
    DmdType <--> MonoDebugTypeCreator --> TypeMirror
    MethodMirror <--> MethodCache --> DmdMethodBase
    TypeCache -- "Caches" --> TypeMirror
    TypeCache -- "Caches" --> DmdType
```

- `ReflectionTypeCreator` converts Mono `TypeMirror` instances into dnSpy reflection `DmdType` objects for debugger metadata usage.
- `MonoDebugTypeCreator` supports the reverse direction, reconstructing Mono types from dnSpy reflection types during evaluation.
- `MethodCache` manages the correspondence between Mono runtime methods (`MethodMirror`) and dnSpy's reflection methods.
- The caching reduces redundant conversions and enhances performance.

The type system enables correct symbol resolution, generic handling, and member lookup.

Sources:  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/MonoDebugTypeCreator.cs:28-49]()  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/ReflectionTypeCreator.cs:28-45]()  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/MethodCache.cs:27-57]()

---

## 10. Comparison with .NET Core/Framework Debugging

| Aspect                  | Mono Debugger                                | .NET Framework/Core Debugger (CorDebug)        |
|-------------------------|---------------------------------------------|-----------------------------------------------|
| Protocol                | Mono Soft Debugger (TCP/IP)                  | CorDebug COM interface                         |
| Process Connection      | Remote TCP/IP, attach and launch supported   | In-process or remote with Win32 COM            |
| Runtime Type System     | Mono `VirtualMachine`, `TypeMirror`, etc.   | `ICorDebugProcess`, `ICorDebugType`, etc.     |
| Platform Support        | Cross-platform (Windows, Linux, macOS)       | Primarily Windows (some .NET Core cross-platform support) |
| Unity Support           | Full, specialized Unity Mono support         | No                                            |
| Main Engine Class       | `DbgEngineImpl` (Mono)                       | `DbgEngineImpl` (CorDebug)                      |
| Runtime Implementation  | `DbgMonoDebugInternalRuntimeImpl`           | `DbgCorDebugInternalRuntimeImpl`               |

- Both implement common interfaces like `IDbgDotNetRuntime` but differ deeply in protocol and runtime semantics.
- Mono debugger works around Mono runtime peculiarities and legacy versions.
- The CorDebug debugger integrates better with Windows and .NET Framework internals.

Sources:  
[dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/IDbgDotNetRuntime.cs:32-72]()  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgCorDebugInternalRuntimeImpl.cs:43-75]()

---

## 11. Error Handling and Limitations

The Mono debugger engine is designed to handle diverse runtime and protocol errors gracefully:

| Error Type               | Handling Strategy                                        |
|--------------------------|---------------------------------------------------------|
| Connection failures      | Display localized user-friendly error messages, retries |
| Func-eval timeouts       | Cancels hanging evaluations and disables further calls  |
| Unity runtime bugs       | Special workarounds and disables some features           |
| Older Mono version issues| Disables unsupported features, e.g., generic methods    |
| Thread/ManagedID fetch   | Avoids func-eval if unsafe; caches partial data           |

Error strings are stored in resource files localized for user interfaces with messages specialized for Unity and Mono.

Sources:  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.Designer.cs:235-276]()  
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.resx:100-104]()

---

## 12. Summary

dnSpy's Mono/.NET Runtime Debugger provides a comprehensive debugging experience for Mono and Unity applications using the Mono Soft Debugger protocol. It handles connections for launching and attaching, processes runtime debug events asynchronously, manages threads and call stacks, evaluates expressions through a complex type and value system, and adapts to the peculiarities of different Mono versions and Unity’s custom runtime.

This robust integration ensures seamless debugging capabilities across multiple platforms and Mono runtime flavors, enabling dnSpy to be an indispensable tool for developers targeting Mono and Unity.

---

# References to Key Files

- `DbgEngineImpl` (Mono Debug Engine and connection/event logic)  
  [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.cs:49-164, 269-990]()

- `DbgMonoDebugInternalRuntimeImpl` (Mono .NET runtime implementation)  
  [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/DbgMonoDebugInternalRuntimeImpl.cs:42-226]()

- `DbgDotNetValueImpl` (Value representation)  
  [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/DbgDotNetValueImpl.cs:30-72]()

- `FuncEvalFactory` (Function evaluation management)  
  [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/FuncEvalFactory.cs:28-62]()

- `DbgEngineImpl.Threads` (Thread management)  
  [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.Threads.cs:40-215]()

- `ILDbgEngineStackFrame` (Stack frame representation)  
  [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/CallStack/ILDbgEngineStackFrame.cs:34-142]()

- `MonoDebugTypeCreator`, `ReflectionTypeCreator`, `MethodCache` (Type system bridging)  
  [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/MonoDebugTypeCreator.cs:28-49]()  
  [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/ReflectionTypeCreator.cs:28-45]()  
  [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/MethodCache.cs:27-57]()

- Unity Attach Options and Resources  
  [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/AttachToProcess/UnityPlayerAttachProgramOptionsProvider.cs]()  
  [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.resx:100-236]()

---

This completes the technical overview of Mono/.NET runtime debugging in dnSpy's codebase.

---

# Page: Expression Evaluation

# Expression Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILAstDecompilerSettings.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILAstDecompilerSettings.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/CompilerAppSettingsPageContainer.cs](Extensions/dnSpy.AsmEditor/Compiler/CompilerAppSettingsPageContainer.cs)
- [Extensions/dnSpy.AsmEditor/DnlibDialogs/GenericParamControl.xaml](Extensions/dnSpy.AsmEditor/DnlibDialogs/GenericParamControl.xaml)
- [Extensions/dnSpy.AsmEditor/DnlibDialogs/GenericParamVM.cs](Extensions/dnSpy.AsmEditor/DnlibDialogs/GenericParamVM.cs)
- [Extensions/dnSpy.AsmEditor/Hex/Nodes/wpf.styles.templates.xaml](Extensions/dnSpy.AsmEditor/Hex/Nodes/wpf.styles.templates.xaml)
- [Extensions/dnSpy.AsmEditor/Hex/PE/MetadataTableRecordVM.cs](Extensions/dnSpy.AsmEditor/Hex/PE/MetadataTableRecordVM.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Breakpoints.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Breakpoints.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DmdDynamicModuleHelperImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DmdDynamicModuleHelperImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DnDebuggerObjectHolder.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DnDebuggerObjectHolder.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Steppers/DbgDotNetEngineStepperImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Steppers/DbgDotNetEngineStepperImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Steppers/DbgDotNetStepperBreakpointImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Steppers/DbgDotNetStepperBreakpointImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Interpreter/DebuggerRuntime.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Interpreter/DebuggerRuntime.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Interpreter/ILValue.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Interpreter/ILValue.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Interpreter/Impl/DebuggerILInterpreter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Interpreter/Impl/DebuggerILInterpreter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Interpreter/Tests/FakeDebuggerRuntime.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Interpreter/Tests/FakeDebuggerRuntime.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Interpreter/Tests/InterpreterTest.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Interpreter/Tests/InterpreterTest.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Interpreter/Tests/dbgintrptest.il](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Interpreter/Tests/dbgintrptest.il)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Interpreter/dnSpy.Debugger.DotNet.Interpreter.csproj](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Interpreter/dnSpy.Debugger.DotNet.Interpreter.csproj)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/CustomAttributesHelper.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/CustomAttributesHelper.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAppDomain.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAppDomain.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAssembly.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAssembly.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAssemblyName.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAssemblyName.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAssemblyNameFormatter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAssemblyNameFormatter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdCustomAttributeData.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdCustomAttributeData.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdEventInfo.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdEventInfo.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdFieldInfo.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdFieldInfo.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdGenericParameterAttributes.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdGenericParameterAttributes.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMemberFormatter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMemberFormatter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMemberInfo.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMemberInfo.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMethodBase.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMethodBase.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMethodImplAttributes.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMethodImplAttributes.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMethodInfo.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMethodInfo.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMethodSignature.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMethodSignature.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdModule.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdModule.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdParameterInfo.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdParameterInfo.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdPropertyInfo.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdPropertyInfo.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdTypeAttributes.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdTypeAttributes.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdWellKnownType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdWellKnownType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdWellKnownTypeUtils.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdWellKnownTypeUtils.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/IDmdCustomAttributeProvider.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/IDmdCustomAttributeProvider.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdComMetadataReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdComMetadataReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAssemblyImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAssemblyImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdByRefType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdByRefType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdCustomAttributeReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdCustomAttributeReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdFunctionPointerType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdFunctionPointerType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericInstanceType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericInstanceType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericInstanceTypeRef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericInstanceTypeRef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericParameterType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericParameterType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdLazyMetadataReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdLazyMetadataReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMDArrayType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMDArrayType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMetadataReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMetadataReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMetadataReaderBase.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMetadataReaderBase.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdModuleImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdModuleImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdNullGlobalType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdNullGlobalType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdNullMetadataReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdNullMetadataReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdPointerType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdPointerType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdSZArrayType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdSZArrayType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeBase.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeBase.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeDef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeDef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeNameParser.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeNameParser.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeRef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeRef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdEcma335MetadataReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdEcma335MetadataReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdGenericParameterTypeMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdGenericParameterTypeMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdTypeDefMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdTypeDefMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/WellKnownMemberResolver.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/WellKnownMemberResolver.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/dnSpy.Debugger.DotNet.Metadata.csproj](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/dnSpy.Debugger.DotNet.Metadata.csproj)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.Breakpoints.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.Breakpoints.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.Steppers.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.Steppers.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Steppers/DbgDotNetEngineStepperImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Steppers/DbgDotNetEngineStepperImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Steppers/DbgDotNetStepperBreakpointImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Steppers/DbgDotNetStepperBreakpointImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Code/DbgDotNetDebugInfoServiceImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Code/DbgDotNetDebugInfoServiceImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Code/DbgMethodDebugInfoProvider.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Code/DbgMethodDebugInfoProvider.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgDotNetEngineValueNodeFactory.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgDotNetEngineValueNodeFactory.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgDotNetEngineValueNodeFactoryService.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgDotNetEngineValueNodeFactoryService.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgDotNetLanguageServiceImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgDotNetLanguageServiceImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgDotNetValueCreator.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgDotNetValueCreator.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineAutosProviderImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineAutosProviderImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineExceptionsProviderImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineExceptionsProviderImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineExpressionEvaluatorImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineExpressionEvaluatorImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineLanguageImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineLanguageImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineLocalsProviderImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineLocalsProviderImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineObjectIdImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineObjectIdImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineReturnValuesProviderImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineReturnValuesProviderImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineTypeVariablesProviderImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineTypeVariablesProviderImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineValueNodeFactoryImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineValueNodeFactoryImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineValueNodeImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineValueNodeImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgModuleReferenceProvider.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgModuleReferenceProvider.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/ExpressionCompilerConstants.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/ExpressionCompilerConstants.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/Interpreter/DbgDotNetILInterpreter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/Interpreter/DbgDotNetILInterpreter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/Interpreter/DebuggerRuntimeFactory.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/Interpreter/DebuggerRuntimeFactory.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/Interpreter/DebuggerRuntimeFactoryImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/Interpreter/DebuggerRuntimeFactoryImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/Interpreter/DotNetClassHook.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/Interpreter/DotNetClassHook.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/Interpreter/Hooks/dnSpy_Roslyn_ExpressionEvaluator_IntrinsicMethods.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/Interpreter/Hooks/dnSpy_Roslyn_ExpressionEvaluator_IntrinsicMethods.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/Interpreter/IDebuggerRuntime.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/Interpreter/IDebuggerRuntime.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/Interpreter/InterpreterLocalsProvider.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/Interpreter/InterpreterLocalsProvider.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/IntrinsicsAssemblyBuilder.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/IntrinsicsAssemblyBuilder.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/LanguageConstants.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/LanguageConstants.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/MetadataFixer.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/MetadataFixer.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Metadata/Internal/DbgRawMetadataImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Metadata/Internal/DbgRawMetadataImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Metadata/Internal/DbgRawMetadataServiceImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Metadata/Internal/DbgRawMetadataServiceImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Steppers/Engine/DbgEngineStepperFactoryImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Steppers/Engine/DbgEngineStepperFactoryImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Steppers/Engine/DbgEngineStepperImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Steppers/Engine/DbgEngineStepperImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/dnSpy.Debugger.DotNet.csproj](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/dnSpy.Debugger.DotNet.csproj)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/DbgExpressionEvaluatorImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/DbgExpressionEvaluatorImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/DbgLanguageImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/DbgLanguageImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/DbgLocalsValueNodeProviderImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/DbgLocalsValueNodeProviderImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/DbgValueNodeFactoryImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/DbgValueNodeFactoryImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/DbgValueNodeImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/DbgValueNodeImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/DbgValueNodeProviderImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/DbgValueNodeProviderImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/DbgValueNodeUtils.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/DbgValueNodeUtils.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/NullDbgEngineLanguage.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/NullDbgEngineLanguage.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/UI/ValueNodesProviderImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/UI/ValueNodesProviderImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/UI/VariablesWindowVM.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/UI/VariablesWindowVM.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/UI/VariablesWindowVMOptions.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/UI/VariablesWindowVMOptions.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/ClipboardFormats.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/ClipboardFormats.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/IValueNodesVM.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/IValueNodesVM.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/DbgValueNodeReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/DbgValueNodeReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/RawNode.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/RawNode.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/ValueNodeFormatter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/ValueNodeFormatter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/ValueNodeImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/ValueNodeImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/ValueNodesContext.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/ValueNodesContext.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/ValueNodesVM.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/ValueNodesVM.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/ValueNodesVMFactoryImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/ValueNodesVMFactoryImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/VariablesWindowOperationsImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/VariablesWindowOperationsImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/VariablesWindowsCommands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/VariablesWindowsCommands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/ValueNode.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/ValueNode.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/ValueNodesProvider.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/ValueNodesProvider.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/ValueNodesVMFactory.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/ValueNodesVMFactory.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/VariablesWindowOperations.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/VariablesWindowOperations.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Autos/AutosContent.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Autos/AutosContent.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Autos/AutosVariablesWindowValueNodesProvider.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Autos/AutosVariablesWindowValueNodesProvider.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Autos/Commands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Autos/Commands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Locals/Commands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Locals/Commands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Locals/LocalsContent.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Locals/LocalsContent.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Locals/LocalsVariablesWindowValueNodesProvider.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Locals/LocalsVariablesWindowValueNodesProvider.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Watch/CommandsLoader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Watch/CommandsLoader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Watch/WatchVariablesWindowValueNodesProvider.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Watch/WatchVariablesWindowValueNodesProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.CSharp.EditorFeatures/TextStructureNavigation/TextStructureNavigatorProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn.CSharp.EditorFeatures/TextStructureNavigation/TextStructureNavigatorProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.EditorFeatures/Extensions/ITextSnapshotLineExtensions.cs](dnSpy/Roslyn/dnSpy.Roslyn.EditorFeatures/Extensions/ITextSnapshotLineExtensions.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.EditorFeatures/SmartIndent/SmartIndent.cs](dnSpy/Roslyn/dnSpy.Roslyn.EditorFeatures/SmartIndent/SmartIndent.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.EditorFeatures/TextStructureNavigation/AbstractTextStructureNavigatorProvider.TextStructureNavigator.cs](dnSpy/Roslyn/dnSpy.Roslyn.EditorFeatures/TextStructureNavigation/AbstractTextStructureNavigatorProvider.TextStructureNavigator.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.EditorFeatures/TextStructureNavigation/AbstractTextStructureNavigatorProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn.EditorFeatures/TextStructureNavigation/AbstractTextStructureNavigatorProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/QuickInfo/Providers/AbstractSemanticQuickInfoProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/QuickInfo/Providers/AbstractSemanticQuickInfoProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/SignatureHelp/SignatureHelpItems.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/SignatureHelp/SignatureHelpItems.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/SignatureHelp/SignatureHelpService.Roslyn.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/SignatureHelp/SignatureHelpService.Roslyn.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/SmartIndent/IIndentationService.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/SmartIndent/IIndentationService.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/SmartIndent/IndentationOptions.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/SmartIndent/IndentationOptions.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/SmartIndent/IndentationResult.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/SmartIndent/IndentationResult.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.VisualBasic.EditorFeatures/TextStructureNavigation/TextStructureNavigatorProvider.vb](dnSpy/Roslyn/dnSpy.Roslyn.VisualBasic.EditorFeatures/TextStructureNavigation/TextStructureNavigatorProvider.vb)
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/CSharp/CSharpCompilerSettingsImpl.cs](dnSpy/Roslyn/dnSpy.Roslyn/Compiler/CSharp/CSharpCompilerSettingsImpl.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/CSharp/CSharpCompilerSettingsPage.cs](dnSpy/Roslyn/dnSpy.Roslyn/Compiler/CSharp/CSharpCompilerSettingsPage.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/CSharp/CSharpCompilerSettingsPageProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn/Compiler/CSharp/CSharpCompilerSettingsPageProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/CSharp/CSharpLanguageCompiler.cs](dnSpy/Roslyn/dnSpy.Roslyn/Compiler/CSharp/CSharpLanguageCompiler.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/VisualBasic/VisualBasicCompilerSettingsImpl.cs](dnSpy/Roslyn/dnSpy.Roslyn/Compiler/VisualBasic/VisualBasicCompilerSettingsImpl.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/VisualBasic/VisualBasicCompilerSettingsPage.cs](dnSpy/Roslyn/dnSpy.Roslyn/Compiler/VisualBasic/VisualBasicCompilerSettingsPage.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/VisualBasic/VisualBasicLanguageCompiler.cs](dnSpy/Roslyn/dnSpy.Roslyn/Compiler/VisualBasic/VisualBasicLanguageCompiler.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ExpressionCompiler/CSharp/CSharpExpressionCompiler.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ExpressionCompiler/CSharp/CSharpExpressionCompiler.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ExpressionCompiler/LanguageExpressionCompiler.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ExpressionCompiler/LanguageExpressionCompiler.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ExpressionCompiler/VisualBasic/VisualBasicExpressionCompiler.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ExpressionCompiler/VisualBasic/VisualBasicExpressionCompiler.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/CSharp/CSharpValueFormatter.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/CSharp/CSharpValueFormatter.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/DebuggerDisplayAttributeFormatter.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/DebuggerDisplayAttributeFormatter.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/DictionaryEntryTypeUtils.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/DictionaryEntryTypeUtils.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/KeyValuePairTypeUtils.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/KeyValuePairTypeUtils.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/VisualBasic/VisualBasicValueFormatter.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/Formatters/VisualBasic/VisualBasicValueFormatter.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/GetLocalsAssemblyBuilder.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/GetLocalsAssemblyBuilder.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/AggregateValueNodeProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/AggregateValueNodeProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/ArrayValueNodeProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/ArrayValueNodeProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/DbgDotNetValueNodeProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/DbgDotNetValueNodeProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/DbgDotNetValueNodeProviderFactory.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/DbgDotNetValueNodeProviderFactory.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/DynamicViewMembersValueNodeProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/DynamicViewMembersValueNodeProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/InstanceMembersValueNodeProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/InstanceMembersValueNodeProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/MemberValueNodeInfo.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/MemberValueNodeInfo.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/MembersValueNodeProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/MembersValueNodeProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/PointerValueNodeProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/PointerValueNodeProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/ResultsViewMembersValueNodeProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/ResultsViewMembersValueNodeProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/StaticMembersValueNodeProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/StaticMembersValueNodeProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/TupleField.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/TupleField.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/TupleValueNodeProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/ValueNodes/TupleValueNodeProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/dnSpy.Roslyn.csproj](dnSpy/Roslyn/dnSpy.Roslyn/dnSpy.Roslyn.csproj)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/DbgLanguageDebugInfo.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/DbgLanguageDebugInfo.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/Engine/DbgDotNetEngineObjectIdFactory.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/Engine/DbgDotNetEngineObjectIdFactory.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/Engine/DbgDotNetLanguageService.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/Engine/DbgDotNetLanguageService.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/ExpressionCompiler/DbgDotNetExpressionCompiler.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/ExpressionCompiler/DbgDotNetExpressionCompiler.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/ExpressionCompiler/DbgModuleReference.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/ExpressionCompiler/DbgModuleReference.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/ValueNodes/DbgDotNetValueNode.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/ValueNodes/DbgDotNetValueNode.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/ValueNodes/DbgDotNetValueNodeFactory.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/ValueNodes/DbgDotNetValueNodeFactory.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/Extensions/DmdModuleExtensions.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet/Extensions/DmdModuleExtensions.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/Metadata/Internal/DbgRawMetadata.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet/Metadata/Internal/DbgRawMetadata.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/Metadata/Internal/DbgRawMetadataService.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet/Metadata/Internal/DbgRawMetadataService.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/Steppers/Engine/DbgDotNetEngineStepper.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet/Steppers/Engine/DbgDotNetEngineStepper.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/Steppers/Engine/DbgDotNetEngineStepperFrameInfo.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet/Steppers/Engine/DbgDotNetEngineStepperFrameInfo.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/dnSpy.Contracts.Debugger.DotNet.csproj](dnSpy/dnSpy.Contracts.Debugger.DotNet/dnSpy.Contracts.Debugger.DotNet.csproj)
- [dnSpy/dnSpy.Contracts.Debugger/Engine/Evaluation/DbgEngineExpressionEvaluator.cs](dnSpy/dnSpy.Contracts.Debugger/Engine/Evaluation/DbgEngineExpressionEvaluator.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Engine/Evaluation/DbgEngineLanguage.cs](dnSpy/dnSpy.Contracts.Debugger/Engine/Evaluation/DbgEngineLanguage.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Engine/Evaluation/DbgEngineValueNode.cs](dnSpy/dnSpy.Contracts.Debugger/Engine/Evaluation/DbgEngineValueNode.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Engine/Evaluation/DbgEngineValueNodeFactory.cs](dnSpy/dnSpy.Contracts.Debugger/Engine/Evaluation/DbgEngineValueNodeFactory.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Engine/Evaluation/DbgEngineValueNodeProvider.cs](dnSpy/dnSpy.Contracts.Debugger/Engine/Evaluation/DbgEngineValueNodeProvider.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Evaluation/DbgExpressionEvaluator.cs](dnSpy/dnSpy.Contracts.Debugger/Evaluation/DbgExpressionEvaluator.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Evaluation/DbgLanguage.cs](dnSpy/dnSpy.Contracts.Debugger/Evaluation/DbgLanguage.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Evaluation/DbgValueNode.cs](dnSpy/dnSpy.Contracts.Debugger/Evaluation/DbgValueNode.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Evaluation/DbgValueNodeFactory.cs](dnSpy/dnSpy.Contracts.Debugger/Evaluation/DbgValueNodeFactory.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Evaluation/DbgValueNodeProvider.cs](dnSpy/dnSpy.Contracts.Debugger/Evaluation/DbgValueNodeProvider.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/DecompilerSettingsBase.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/DecompilerSettingsBase.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/MethodDebugInfo.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/MethodDebugInfo.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/MethodDebugInfoBuilder.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/MethodDebugInfoBuilder.cs)
- [dnSpy/dnSpy/Decompiler/DummyDecompiler.cs](dnSpy/dnSpy/Decompiler/DummyDecompiler.cs)
- [dnSpy/dnSpy/Hex/Files/DotNet/TableRecordDataFactory.cs](dnSpy/dnSpy/Hex/Files/DotNet/TableRecordDataFactory.cs)
- [dnSpy/dnSpy/TreeView/SharpTreeNodeChildrenList.cs](dnSpy/dnSpy/TreeView/SharpTreeNodeChildrenList.cs)

</details>



## Introduction

Expression Evaluation is a core component of dnSpy's debugger system that enables users to inspect variables, evaluate expressions, and invoke methods while debugging .NET applications. The system bridges the gap between the user's expression text and the actual runtime values in the debugged process by utilizing a combination of the Roslyn expression compiler, an IL interpreter, and a specialized metadata system.

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineLanguageImpl.cs:38-186]()

## System Architecture

Expression Evaluation in dnSpy is a multi-layer system that supports different .NET languages with a shared infrastructure. It coordinates between language-specific compilers and runtime-specific execution engines.

### Evaluation Components

The evaluation process is orchestrated by the `DbgEngineLanguageImpl` class, which aggregates the necessary providers for locals, autos, and exceptions.

```mermaid
graph TD
    User["User Interface (Locals/Watch)"] --> |"Expression Text"| Evaluator["DbgEngineExpressionEvaluatorImpl"]
    
    subgraph "Expression Evaluation System"
        Evaluator -->|"Compiles"| Compiler["DbgDotNetExpressionCompiler"]
        Evaluator -->|"Interprets"| Interpreter["DebuggerILInterpreter"]
        Evaluator -->|"Resolves Types"| Dmd["Dmd Metadata System"]
        
        Compiler --> DebugInfo["DbgLanguageDebugInfo"]
        Interpreter --> ILVM["ILVMExecuteStateImpl"]
        
        ValueNodeFactory["DbgEngineValueNodeFactoryImpl"] --> Formatter["DbgEngineFormatterImpl"]
        ValueNodeFactory --> Evaluator
    end
    
    Interpreter -->|"Reads Memory"| Runtime["DebuggerRuntime"]
    Dmd -->|"Parses MD"| Dnlib["dnlib"]
    
    Evaluator --> |"DbgDotNetValueResult"| User
```

Sources: 
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineLanguageImpl.cs:39-87]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Interpreter/Impl/DebuggerILInterpreter.cs:27-44]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs:27-78]()

## Debugger Metadata (Dmd) System

The `Dmd` (Debugger Metadata) system is a specialized version of the .NET metadata model designed for the debugger. Unlike standard `dnlib` structures which represent static files, `Dmd` objects represent types and members as they exist in the debuggee's memory and AppDomains.

### Key Metadata Classes
- **`DmdAppDomainImpl`**: Manages the collection of assemblies and resolved types within a specific AppDomain [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs:27-45]().
- **`DmdMetadataReader`**: An abstraction over different metadata sources.
    - **`DmdEcma335MetadataReader`**: Used for standard PE files on disk or in memory [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdEcma335MetadataReader.cs:30-44]().
    - **`DmdComMetadataReader`**: Interfaces with `IMetaDataImport` for dynamic or complex runtime modules [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdComMetadataReader.cs:29-61]().
- **`DmdType`**: Represents a .NET type in the debugger, supporting operations like `Resolve()` and `MakeGenericType()` [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.cs:31-116]().

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs:79-120]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeBase.cs:29-110]()

## IL Interpreter

When expressions are simple (e.g., constant arithmetic, simple field access) or when the full Roslyn compiler is not required, dnSpy can use its internal IL Interpreter.

The `DebuggerILInterpreter` executes IL instructions in a virtual machine environment. It handles a subset of IL necessary for basic evaluation and object inspection without triggering full function evaluation in the debuggee.

### Interpreter Execution Flow
1. **`Execute()`**: Entry point that initializes the stack and starts the loop [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Interpreter/Impl/DebuggerILInterpreter.cs:38-61]().
2. **Stack Management**: Uses `ilValueStack` (a list of `ILValue` objects) to track evaluation state [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Interpreter/Impl/DebuggerILInterpreter.cs:32-36]().
3. **Type Conversion**: The `Convert()` method handles implicit and explicit casting between metadata types during interpretation [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Interpreter/Impl/DebuggerILInterpreter.cs:108-194]().

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Interpreter/Impl/DebuggerILInterpreter.cs:27-106]()

## UI Representation: Value Nodes

The results of expression evaluation are presented in the UI (Locals, Watch, Autos windows) using a tree-based ViewModel system.

### Value Node Structure

```mermaid
classDiagram
    class ValueNodesVM {
        +ITreeView TreeView
        +ValueNodesContext valueNodesContext
        +RecreateRootChildren_UI()
    }
    class ValueNodeImpl {
        +RawNode RawNode
        +ClassifiedTextCollection CachedValue
        +RefreshExpression()
    }
    class RawNode {
        <<abstract>>
        +Format()
    }
    class DebuggerValueRawNode {
        +DbgValueNode DebuggerValueNode
    }

    ValueNodesVM *-- ValueNodeImpl
    ValueNodeImpl *-- RawNode
    RawNode <|-- DebuggerValueRawNode
    RawNode <|-- EditRawNode
```

- **`ValueNodesVM`**: The main ViewModel for the variables windows. It manages the `ITreeView` and coordinates with `ValueNodesProvider` to update the list of variables [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/ValueNodesVM.cs:40-117]().
- **`ValueNodeImpl`**: Represents a single row in the tree. It lazily initializes its text content via `InitializeCachedText()` which calls the underlying `RawNode.Format()` [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/ValueNodeImpl.cs:46-118]().
- **`RawNode`**: An abstraction that separates the debugger's raw value from its UI presentation. `DebuggerValueRawNode` holds the actual `DbgValueNode` from the engine [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/ValueNodeImpl.cs:182-195]().

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/ValueNodesVM.cs:95-150]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Evaluation/ViewModel/Impl/ValueNodeImpl.cs:101-147]()

## Evaluation Context and Performance

The `DbgEngineLanguageImpl` manages the lifecycle of an evaluation. It initializes the context with `InitializeContext()`, which ensures that method debug info and decompiler state are ready [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineLanguageImpl.cs:122-136]().

### Caching Strategy
To maintain high performance during stepping, dnSpy caches debug information:
- **`RuntimeState`**: Stores `DbgLanguageDebugInfo` objects keyed by module and token [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineLanguageImpl.cs:116-120]().
- **Cache Limits**: The system keeps a maximum of 5 cached debug infos (`MAX_CACHED_DEBUG_INFOS`) to prevent memory leaks [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineLanguageImpl.cs:118-119]().

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineLanguageImpl.cs:89-120]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineLanguageImpl.cs:58-87]()

## Integration with Roslyn

For complex expressions, dnSpy utilizes the Roslyn-based expression compiler. The `DbgDotNetExpressionCompiler` (often implemented by `CSharpExpressionCompiler` or `VisualBasicExpressionCompiler`) takes the source text and the current `DbgLanguageDebugInfo` to produce a compiled blob that can be executed by the debugger engine.

Sources:
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/DbgEngineLanguageImpl.cs:58-76]()
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/dnSpy.Contracts.Debugger.DotNet.csproj:1-40]()

---

# Page: Assembly Editor

# Assembly Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extensions/dnSpy.Analyzer/TreeNodes/Commands.cs](Extensions/dnSpy.Analyzer/TreeNodes/Commands.cs)
- [Extensions/dnSpy.AsmEditor/Assembly/AssemblyCommands.cs](Extensions/dnSpy.AsmEditor/Assembly/AssemblyCommands.cs)
- [Extensions/dnSpy.AsmEditor/Commands/RefFinder.cs](Extensions/dnSpy.AsmEditor/Commands/RefFinder.cs)
- [Extensions/dnSpy.AsmEditor/Commands/TypeNodeCreator.cs](Extensions/dnSpy.AsmEditor/Commands/TypeNodeCreator.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/AddClassCommands.cs](Extensions/dnSpy.AsmEditor/Compiler/AddClassCommands.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/AddClassVM.cs](Extensions/dnSpy.AsmEditor/Compiler/AddClassVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/AddMembersCodeVM.cs](Extensions/dnSpy.AsmEditor/Compiler/AddMembersCodeVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/AddUpdatedNodesHelper.cs](Extensions/dnSpy.AsmEditor/Compiler/AddUpdatedNodesHelper.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/AssemblyReferenceResolver.cs](Extensions/dnSpy.AsmEditor/Compiler/AssemblyReferenceResolver.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyCommands.cs](Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyCommands.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyVM.cs](Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditClassVM.cs](Extensions/dnSpy.AsmEditor/Compiler/EditClassVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeCommandBase.cs](Extensions/dnSpy.AsmEditor/Compiler/EditCodeCommandBase.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs](Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVMCreator.cs](Extensions/dnSpy.AsmEditor/Compiler/EditCodeVMCreator.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditMethodCodeVM.cs](Extensions/dnSpy.AsmEditor/Compiler/EditMethodCodeVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/MergeWithAssemblyCommand.cs](Extensions/dnSpy.AsmEditor/Compiler/MergeWithAssemblyCommand.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs](Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/RawModuleBytes.cs](Extensions/dnSpy.AsmEditor/Compiler/RawModuleBytes.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/RawModuleBytesProvider.cs](Extensions/dnSpy.AsmEditor/Compiler/RawModuleBytesProvider.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/ResourceNodeCreator.cs](Extensions/dnSpy.AsmEditor/Compiler/ResourceNodeCreator.cs)
- [Extensions/dnSpy.AsmEditor/Event/EventDefCommands.cs](Extensions/dnSpy.AsmEditor/Event/EventDefCommands.cs)
- [Extensions/dnSpy.AsmEditor/Field/FieldDefCommands.cs](Extensions/dnSpy.AsmEditor/Field/FieldDefCommands.cs)
- [Extensions/dnSpy.AsmEditor/Hex/Commands.cs](Extensions/dnSpy.AsmEditor/Hex/Commands.cs)
- [Extensions/dnSpy.AsmEditor/Hex/HexBoxDocumentTabContent.cs](Extensions/dnSpy.AsmEditor/Hex/HexBoxDocumentTabContent.cs)
- [Extensions/dnSpy.AsmEditor/Method/MethodDefCommands.cs](Extensions/dnSpy.AsmEditor/Method/MethodDefCommands.cs)
- [Extensions/dnSpy.AsmEditor/Module/ModuleCommands.cs](Extensions/dnSpy.AsmEditor/Module/ModuleCommands.cs)
- [Extensions/dnSpy.AsmEditor/Namespace/NamespaceCommands.cs](Extensions/dnSpy.AsmEditor/Namespace/NamespaceCommands.cs)
- [Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.Designer.cs](Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.Designer.cs)
- [Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.resx](Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.resx)
- [Extensions/dnSpy.AsmEditor/Property/PropertyDefCommands.cs](Extensions/dnSpy.AsmEditor/Property/PropertyDefCommands.cs)
- [Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs](Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs)
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveHexOptionsVM.cs](Extensions/dnSpy.AsmEditor/SaveModule/SaveHexOptionsVM.cs)
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsDlg.xaml](Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsDlg.xaml)
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs](Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs)
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveOptionsVM.cs](Extensions/dnSpy.AsmEditor/SaveModule/SaveOptionsVM.cs)
- [Extensions/dnSpy.AsmEditor/Types/TypeDefCommands.cs](Extensions/dnSpy.AsmEditor/Types/TypeDefCommands.cs)
- [Extensions/dnSpy.AsmEditor/dnSpy.AsmEditor.csproj](Extensions/dnSpy.AsmEditor/dnSpy.AsmEditor.csproj)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Exceptions/ExceptionListSettings.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Exceptions/ExceptionListSettings.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/AsmEditor/Compiler/CompilationKind.cs](dnSpy/dnSpy.Contracts.DnSpy/AsmEditor/Compiler/CompilationKind.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Menus/IMenuItemContext.cs](dnSpy/dnSpy.Contracts.DnSpy/Menus/IMenuItemContext.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Settings/ISettingsSection.cs](dnSpy/dnSpy.Contracts.DnSpy/Settings/ISettingsSection.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Utilities/UIUtilities.cs](dnSpy/dnSpy.Contracts.DnSpy/Utilities/UIUtilities.cs)
- [dnSpy/dnSpy/BackgroundImage/RawSettings.cs](dnSpy/dnSpy/BackgroundImage/RawSettings.cs)
- [dnSpy/dnSpy/Documents/Tabs/DocumentList.cs](dnSpy/dnSpy/Documents/Tabs/DocumentList.cs)
- [dnSpy/dnSpy/Documents/Tabs/DocumentListService.cs](dnSpy/dnSpy/Documents/Tabs/DocumentListService.cs)
- [dnSpy/dnSpy/Documents/Tabs/DocumentTabServiceLoader.cs](dnSpy/dnSpy/Documents/Tabs/DocumentTabServiceLoader.cs)
- [dnSpy/dnSpy/Documents/Tabs/DsDocumentInfoSerializer.cs](dnSpy/dnSpy/Documents/Tabs/DsDocumentInfoSerializer.cs)
- [dnSpy/dnSpy/Documents/Tabs/ResourceCommands.cs](dnSpy/dnSpy/Documents/Tabs/ResourceCommands.cs)
- [dnSpy/dnSpy/Settings/SectionAttributes.cs](dnSpy/dnSpy/Settings/SectionAttributes.cs)
- [dnSpy/dnSpy/Settings/SettingsSection.cs](dnSpy/dnSpy/Settings/SettingsSection.cs)

</details>



The Assembly Editor is a core component of dnSpy that enables runtime modification of .NET assemblies. It provides a powerful code editing interface with compilation capabilities that allows users to edit methods, add new classes, modify entire assemblies, and merge the changes back into the original module.

For information about decompiled code display, see the Decompilation System section (#3).

## System Overview

The Assembly Editor system enables several key editing operations:

1. **Edit Method Bodies** - Modify the implementation of existing methods
2. **Edit Entire Classes** - Change class structure, members, and implementations
3. **Add New Classes** - Create entirely new types in existing assemblies
4. **Add Members** - Add new methods, fields, properties to existing types
5. **Edit Assembly Metadata** - Modify assembly and module attributes
6. **Merge Assemblies** - Combine multiple assemblies together

```mermaid
graph TD
    User["User"]
    Editor["Code Editor Interface"]
    Compiler["Language Compiler"]
    Importer["Module Importer"]
    Saver["Module Saver"]
    
    User -->|"Initiates editing"| Editor
    Editor -->|"Decompiles code"| Editor
    Editor -->|"Edits code"| Editor
    Editor -->|"Compiles code"| Compiler
    Compiler -->|"Raw assembly bytes"| Importer
    Importer -->|"Merges changes"| Importer
    Importer -->|"Updates UI"| Editor
    Editor -->|"Saves changes"| Saver
    Saver -->|"Writes to disk"| Saver
```

Sources:
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:46-659]()
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:62-787]()
- [Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs:56-265]()

## Architecture

The Assembly Editor is structured around several key components that work together to provide a seamless editing experience.

```mermaid
classDiagram
    class EditCodeVM {
        <<abstract>>
        +Documents: ObservableCollection
        +Diagnostics: ObservableCollection
        +CompileCommand
        +StartDecompile()
        +CompileCode()
        #Import(ModuleImporter, CompilationResult)
    }
    
    class EditMethodCodeVM {
        -methodToEdit: MethodDef
        #CreateDecompileCodeState()
        #DecompileAsync()
        #Import()
    }
    
    class EditAssemblyVM {
        #CreateDecompileCodeState()
        #DecompileAsync()
        #Import()
    }
    
    class EditClassVM {
        -defToEdit: IMemberDef
        #CreateDecompileCodeState()
        #DecompileAsync()
        #Import()
    }
    
    class AddClassVM {
        #CreateDecompileCodeState()
        #DecompileAsync()
        #Import()
    }
    
    class AddMembersCodeVM {
        -defToEdit: IMemberDef
        #CreateDecompileCodeState()
        #DecompileAsync()
        #Import()
    }
    
    class ModuleImporter {
        +Import(bytes, debugFile, options)
        +Import(bytes, debugFile, targetType)
        +Import(bytes, debugFile, method)
        +ImportNewMembers(bytes, debugFile, targetType)
        -InitializeTypesAndMethods()
        -MergeEditedTypes()
    }
    
    class SaveModuleOptionsVM {
        +Module: ModuleDef
        +CreateWriterOptions()
        +UseMixedMode: bool
        +WritePdb: bool
    }
    
    class ModuleSaver {
        +SaveAll()
        -Save(SaveModuleOptionsVM)
    }
    
    EditCodeVM <|-- EditMethodCodeVM
    EditCodeVM <|-- EditAssemblyVM
    EditCodeVM <|-- EditClassVM
    EditCodeVM <|-- AddClassVM
    EditCodeVM <|-- AddMembersCodeVM
    
    EditCodeVM --> ModuleImporter : uses
    SaveModuleOptionsVM --> ModuleSaver : used by
```

Sources:
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:47-659]()
- [Extensions/dnSpy.AsmEditor/Compiler/EditMethodCodeVM.cs:27-86]()
- [Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyVM.cs:25-52]()
- [Extensions/dnSpy.AsmEditor/Compiler/EditClassVM.cs:27-74]()
- [Extensions/dnSpy.AsmEditor/Compiler/AddClassVM.cs:24-42]()
- [Extensions/dnSpy.AsmEditor/Compiler/AddMembersCodeVM.cs:26-86]()
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:62-1458]()
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:32-294]()
- [Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs:56-265]()

## Code Editing System

The code editing system is centered around the `EditCodeVM` abstract base class and its specialized implementations for different editing scenarios. For details, see [Code Editing](#5.1).

### EditCodeVM Hierarchy

The `EditCodeVM` class serves as the base for all code editing operations, providing common functionality such as:

- Decompiling code for display
- Managing documents and diagnostics
- Handling compilation
- Adding assembly references
- Processing compiler diagnostics

Each specialized implementation handles a different editing scenario:

1. **EditMethodCodeVM** - Edits a single method body [Extensions/dnSpy.AsmEditor/Compiler/EditMethodCodeVM.cs:27-86]()
2. **EditAssemblyVM** - Edits assembly-level attributes and metadata [Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyVM.cs:25-52]()
3. **EditClassVM** - Edits an entire class [Extensions/dnSpy.AsmEditor/Compiler/EditClassVM.cs:27-74]()
4. **AddClassVM** - Creates a new class [Extensions/dnSpy.AsmEditor/Compiler/AddClassVM.cs:24-42]()
5. **AddMembersCodeVM** - Adds members to an existing class or type [Extensions/dnSpy.AsmEditor/Compiler/AddMembersCodeVM.cs:26-86]()

```mermaid
graph TD
    EditCodeVM["EditCodeVM (Abstract Base)"]
    EditMethodCodeVM["EditMethodCodeVM"]
    EditAssemblyVM["EditAssemblyVM"]
    EditClassVM["EditClassVM"]
    AddClassVM["AddClassVM"]
    AddMembersCodeVM["AddMembersCodeVM"]
    
    EditCodeVM --> EditMethodCodeVM
    EditCodeVM --> EditAssemblyVM
    EditCodeVM --> EditClassVM
    EditCodeVM --> AddClassVM
    EditCodeVM --> AddMembersCodeVM
    
    subgraph "Common functionality"
        StartDecompile["StartDecompile()"]
        CompileCode["CompileCode()"]
        AddReferences["AddAssemblyReference()"]
        ManageDiagnostics["ManageDiagnostics()"]
    end
    
    EditCodeVM --- StartDecompile
    EditCodeVM --- CompileCode
    EditCodeVM --- AddReferences
    EditCodeVM --- ManageDiagnostics
    
    EditMethodCodeVM --> MethodDecompile["Decompiles specific method"]
    EditAssemblyVM --> AssemblyDecompile["Decompiles assembly attributes"]
    EditClassVM --> ClassDecompile["Decompiles entire class"]
    AddClassVM --> EmptyDocument["Creates empty document"]
    AddMembersCodeVM --> TypeDecompile["Decompiles type for member addition"]
```

Sources:
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:47-659]()
- [Extensions/dnSpy.AsmEditor/Compiler/EditMethodCodeVM.cs:27-86]()
- [Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyVM.cs:25-52]()
- [Extensions/dnSpy.AsmEditor/Compiler/EditClassVM.cs:27-74]()
- [Extensions/dnSpy.AsmEditor/Compiler/AddClassVM.cs:24-42]()
- [Extensions/dnSpy.AsmEditor/Compiler/AddMembersCodeVM.cs:26-86]()

### Edit Code Workflow

The general workflow for editing code is:

1. **Decompilation** - The code to be edited is decompiled for display.
2. **User Editing** - The user modifies the code in the editor.
3. **Compilation** - The modified code is compiled.
4. **Importing** - The compiled changes are imported back into the original assembly.
5. **UI Update** - The UI is updated to reflect the changes.

```mermaid
sequenceDiagram
    participant User
    participant EditCodeVM
    participant Decompiler
    participant Compiler
    participant ModuleImporter
    
    User->>EditCodeVM: Select item to edit
    activate EditCodeVM
    EditCodeVM->>Decompiler: Decompile code
    Decompiler-->>EditCodeVM: Decompiled code
    EditCodeVM-->>User: Display code in editor
    deactivate EditCodeVM
    
    User->>EditCodeVM: Edit code
    User->>EditCodeVM: Trigger compilation
    activate EditCodeVM
    EditCodeVM->>Compiler: Compile code
    Compiler-->>EditCodeVM: Compilation result
    
    alt Compilation successful
        EditCodeVM->>ModuleImporter: Import changes
        ModuleImporter-->>EditCodeVM: Updated module
        EditCodeVM-->>User: Show success message
    else Compilation failed
        EditCodeVM-->>User: Display diagnostics
    end
    deactivate EditCodeVM
```

Sources:
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:298-351]() - Decompilation
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:386-488]() - Compilation and import
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:358-407]() - Import process

## Module Importer

The `ModuleImporter` class is responsible for merging compiled code changes back into the original module. It supports several import modes. For details, see [Module Importing](#5.2).

1. **Import entire assembly** - Imports all types and resources from a compiled assembly.
2. **Import specific type** - Imports a specific type and its members.
3. **Import new members** - Imports new members to an existing type.
4. **Import method** - Imports a single method.

```mermaid
graph TD
    ModuleImporter["ModuleImporter"]
    
    ImportAssembly["Import(rawModule, debugFile, options)"]
    ImportType["Import(rawModule, debugFile, targetType)"]
    ImportNewMembers["ImportNewMembers(rawModule, debugFile, targetType)"]
    ImportMethod["Import(rawModule, debugFile, targetMethod)"]
    
    ModuleImporter --> ImportAssembly
    ModuleImporter --> ImportType
    ModuleImporter --> ImportNewMembers
    ModuleImporter --> ImportMethod
    
    ImportAssembly --> ProcessGlobalType["Process global type members"]
    ImportAssembly --> ProcessTypes["Process non-nested types"]
    ImportAssembly --> InitializeTypes["Initialize types and methods"]
    ImportAssembly --> ImportModuleAttrs["Import module attributes"]
    ImportAssembly --> ImportAssemblyAttrs["Import assembly attributes"]
    ImportAssembly --> ImportDeclSecurities["Import security declarations"]
    ImportAssembly --> ImportExportedTypes["Import exported types"]
    ImportAssembly --> ImportResources["Import resources"]
    
    ImportType --> FindSourceType["Find source type"]
    ImportType --> MergeEditedTypes["Merge edited types"]
    
    ImportNewMembers --> FindSourceType
    ImportNewMembers --> AddMergedType["Add merged type"]
    
    ImportMethod --> FindSourceMethod["Find source method"]
    ImportMethod --> AddEditedMethod["Add edited method"]
```

Sources:
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:362-485]() - Import methods
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:562-649]() - Merge edited types
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:766-872]() - Add edited method

### Module Import Process

The module importer performs several key operations:

1. **Type Merging** - Matches types between the compiled assembly and target assembly.
2. **Member Diffing** - Identifies added, modified, and deleted members.
3. **Method Import** - Updates method bodies and implementation flags.
4. **Resource Import** - Imports resources from the compiled assembly.
5. **Metadata Import** - Updates assembly and module metadata.

The importer handles complex cases like:
- Nested types
- Generic types
- State machine types (for async methods)
- Property accessors
- Event accessors

```mermaid
graph TD
    subgraph "ModuleImporter.Import"
        LoadModule["Load compiled module"]
        ProcessGlobalType["Process global type"]
        ProcessNonNestedTypes["Process non-nested types"]
        InitializeTypesAndMethods["Initialize types and methods"]
        ImportResources["Import resources"]
    end
    
    subgraph "MergeEditedTypes"
        CreateMergedType["Create merged type"]
        DiffFields["Diff fields"]
        DiffMethods["Diff methods"]
        DiffProperties["Diff properties"]
        DiffEvents["Diff events"]
        ProcessNestedTypes["Process nested types"]
    end
    
    LoadModule --> ProcessGlobalType
    ProcessGlobalType --> ProcessNonNestedTypes
    ProcessNonNestedTypes --> InitializeTypesAndMethods
    InitializeTypesAndMethods --> ImportResources
    
    ProcessNonNestedTypes --> CreateMergedType
    CreateMergedType --> DiffFields
    CreateMergedType --> DiffMethods
    CreateMergedType --> DiffProperties
    CreateMergedType --> DiffEvents
    CreateMergedType --> ProcessNestedTypes
```

Sources:
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:362-407]() - Import entry point
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:562-649]() - Merge edited types
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:239-270]() - Initialize types and methods

## Module Saving

The module saving system allows users to save modified assemblies to disk with various options. The main components are:

1. **SaveModuleOptionsVM** - View model for module saving options [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:32-294]()
2. **ModuleSaver** - Handles the actual saving of modules [Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs:56-265]()

### Save Options

The `SaveModuleOptionsVM` provides a rich set of options for saving modules:

| Option | Description |
|--------|-------------|
| `ModuleKind` | Type of module (Console, Windows, DLL, NetModule) [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:134-150]() |
| `WritePdb` | Whether to write PDB debugging information [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:56-67]() |
| `UseMixedMode` | Whether to use the mixed-mode writer for native code [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:43-54]() |
| `ShareMethodBodies` | Whether to share method bodies [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:69-80]() |
| `AddCheckSum` | Whether to add PE file checksum [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:82-93]() |
| `PEHeadersOptions` | PE headers options [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:153]() |
| `Cor20HeaderOptions` | .NET header options [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:154]() |
| `MetadataOptions` | Metadata preservation options [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:155]() |

Sources:
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:32-294]()
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsDlg.xaml:19-199]()

### Save Process

The module saving process consists of:

1. **Options Creation** - Creating module writer options [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:200-215]()
2. **Module Writing** - Writing the module to disk [Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs:177-190]()
3. **Progress Tracking** - Tracking and reporting save progress [Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs:141-155]()
4. **Logging** - Logging any errors or warnings [Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs:192-200]()

```mermaid
sequenceDiagram
    participant User
    participant SaveModuleOptionsVM
    participant ModuleSaver
    participant ModuleWriter
    
    User->>SaveModuleOptionsVM: Configure save options
    User->>ModuleSaver: Initiate save
    activate ModuleSaver
    
    ModuleSaver->>SaveModuleOptionsVM: Get writer options
    SaveModuleOptionsVM-->>ModuleSaver: Writer options
    
    alt Mixed Mode Module
        ModuleSaver->>ModuleWriter: Create NativeModuleWriter
    else Standard Module
        ModuleSaver->>ModuleWriter: Create ModuleWriter
    end
    
    ModuleSaver->>ModuleWriter: Write module to disk
    ModuleWriter-->>ModuleSaver: Progress updates
    ModuleSaver-->>User: Display progress
    
    ModuleWriter-->>ModuleSaver: Completion status
    ModuleSaver-->>User: Display completion/errors
    deactivate ModuleSaver
```

Sources:
- [Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs:141-155]() - Save process
- [Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs:177-190]() - Module writing
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:199-221]() - Writer options creation

## Assembly Reference Resolution

The `AssemblyReferenceResolver` handles resolving assembly references during the compilation process. It ensures that all referenced assemblies are available to the compiler.

```mermaid
graph TD
    AssemblyReferenceResolver["AssemblyReferenceResolver"]
    
    Resolve["Resolve(IAssembly)"]
    Create["Create(AssemblyDef)"]
    CreateRef["CreateRef(ModuleDef)"]
    
    AssemblyReferenceResolver --> Resolve
    AssemblyReferenceResolver --> Create
    AssemblyReferenceResolver --> CreateRef
    
    Resolve --> GetReference["Get assembly reference"]
    Create --> GetModuleBytes["Get raw module bytes"]
    CreateRef --> PatchModule["Patch module if needed"]
    CreateRef --> CreateMetadataRef["Create compiler metadata reference"]
```

Sources:
- [Extensions/dnSpy.AsmEditor/Compiler/AssemblyReferenceResolver.cs:26-111]()
- [Extensions/dnSpy.AsmEditor/Compiler/RawModuleBytesProvider.cs:28-120]()

## User Interface Integration

The Assembly Editor integrates with the dnSpy UI through various commands:

1. **EditAssemblyCommand** - Command for editing assembly metadata [Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyCommands.cs:33-127]()
2. **EditMethodCommand** - Command for editing method bodies [Extensions/dnSpy.AsmEditor/Method/MethodDefCommands.cs:33-127]()
3. **AddClassCommand** - Command for adding new classes [Extensions/dnSpy.AsmEditor/Compiler/AddClassCommands.cs:32-126]()
4. **EditClassCommand** - Command for editing existing classes [Extensions/dnSpy.AsmEditor/Types/TypeDefCommands.cs:33-127]()
5. **AddMembersCommand** - Command for adding members to types [Extensions/dnSpy.AsmEditor/Types/TypeDefCommands.cs:129-223]()
6. **MergeWithAssemblyCommand** - Command for merging assemblies [Extensions/dnSpy.AsmEditor/Compiler/MergeWithAssemblyCommand.cs:37-215]()

```mermaid
graph TD
    subgraph "User Interface Commands"
        EditAssemblyCommand["EditAssemblyCommand"]
        EditMethodCommand["EditMethodCommand"]
        AddClassCommand["AddClassCommand"]
        EditClassCommand["EditClassCommand"]
        AddMembersCommand["AddMembersCommand"]
        MergeWithAssemblyCommand["MergeWithAssemblyCommand"]
    end
    
    subgraph "Context Menus"
        DocumentsMenu["Documents Context Menu"]
        CodeMenu["Code Context Menu"]
        EditMenu["Edit Menu"]
    end
    
    subgraph "View Models"
        EditCodeVMCreator["EditCodeVMCreator"]
        EditAssemblyVM["EditAssemblyVM"]
        EditMethodCodeVM["EditMethodCodeVM"]
        AddClassVM["AddClassVM"]
        EditClassVM["EditClassVM"]
        AddMembersCodeVM["AddMembersCodeVM"]
    end
    
    DocumentsMenu --> EditAssemblyCommand
    DocumentsMenu --> EditMethodCommand
    DocumentsMenu --> AddClassCommand
    DocumentsMenu --> EditClassCommand
    DocumentsMenu --> AddMembersCommand
    DocumentsMenu --> MergeWithAssemblyCommand
    
    CodeMenu --> EditAssemblyCommand
    CodeMenu --> EditMethodCommand
    CodeMenu --> AddClassCommand
    CodeMenu --> EditClassCommand
    CodeMenu --> AddMembersCommand
    CodeMenu --> MergeWithAssemblyCommand
    
    EditMenu --> EditAssemblyCommand
    EditMenu --> EditMethodCommand
    EditMenu --> AddClassCommand
    EditMenu --> EditClassCommand
    EditMenu --> AddMembersCommand
    EditMenu --> MergeWithAssemblyCommand
    
    EditAssemblyCommand --> EditCodeVMCreator
    EditMethodCommand --> EditCodeVMCreator
    AddClassCommand --> EditCodeVMCreator
    EditClassCommand --> EditCodeVMCreator
    AddMembersCommand --> EditCodeVMCreator
    
    EditCodeVMCreator --> EditAssemblyVM
    EditCodeVMCreator --> EditMethodCodeVM
    EditCodeVMCreator --> AddClassVM
    EditCodeVMCreator --> EditClassVM
    EditCodeVMCreator --> AddMembersCodeVM
```

Sources:
- [Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyCommands.cs:33-127]()
- [Extensions/dnSpy.AsmEditor/Compiler/AddClassCommands.cs:32-126]()
- [Extensions/dnSpy.AsmEditor/Compiler/MergeWithAssemblyCommand.cs:37-215]()
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVMCreator.cs:35-211]()

## Summary

The Assembly Editor is a sophisticated system that allows users to modify .NET assemblies by:

1. Decompiling existing code
2. Editing the decompiled code
3. Recompiling the modified code
4. Merging the changes back into the original assembly
5. Saving the modified assembly to disk

It supports a wide range of editing operations, from modifying individual methods to adding entire classes or merging assemblies together. The system handles complex operations like maintaining type hierarchies, resolving references, and preserving metadata while providing a seamless editing experience.

---

# Page: Code Editing

# Code Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extensions/dnSpy.AsmEditor/Commands/ListBoxHelperBase.cs](Extensions/dnSpy.AsmEditor/Commands/ListBoxHelperBase.cs)
- [Extensions/dnSpy.AsmEditor/Commands/TypeNodeCreator.cs](Extensions/dnSpy.AsmEditor/Commands/TypeNodeCreator.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/AddClassCommands.cs](Extensions/dnSpy.AsmEditor/Compiler/AddClassCommands.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/AddClassVM.cs](Extensions/dnSpy.AsmEditor/Compiler/AddClassVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/AddMembersCodeVM.cs](Extensions/dnSpy.AsmEditor/Compiler/AddMembersCodeVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/AddUpdatedNodesHelper.cs](Extensions/dnSpy.AsmEditor/Compiler/AddUpdatedNodesHelper.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/AssemblyReferenceResolver.cs](Extensions/dnSpy.AsmEditor/Compiler/AssemblyReferenceResolver.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/CodeEditorCommands.cs](Extensions/dnSpy.AsmEditor/Compiler/CodeEditorCommands.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/Commands.cs](Extensions/dnSpy.AsmEditor/Compiler/Commands.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyCommands.cs](Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyCommands.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyVM.cs](Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditClassCommands.cs](Extensions/dnSpy.AsmEditor/Compiler/EditClassCommands.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditClassVM.cs](Extensions/dnSpy.AsmEditor/Compiler/EditClassVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeCommandBase.cs](Extensions/dnSpy.AsmEditor/Compiler/EditCodeCommandBase.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeCommandConstants.cs](Extensions/dnSpy.AsmEditor/Compiler/EditCodeCommandConstants.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeCommandInfoProvider.cs](Extensions/dnSpy.AsmEditor/Compiler/EditCodeCommandInfoProvider.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeCommandTargetFilter.cs](Extensions/dnSpy.AsmEditor/Compiler/EditCodeCommandTargetFilter.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeDlg.xaml](Extensions/dnSpy.AsmEditor/Compiler/EditCodeDlg.xaml)
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeDlg.xaml.cs](Extensions/dnSpy.AsmEditor/Compiler/EditCodeDlg.xaml.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeIds.cs](Extensions/dnSpy.AsmEditor/Compiler/EditCodeIds.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeIdsExtensions.cs](Extensions/dnSpy.AsmEditor/Compiler/EditCodeIdsExtensions.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs](Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVMCreator.cs](Extensions/dnSpy.AsmEditor/Compiler/EditCodeVMCreator.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVMOptions.cs](Extensions/dnSpy.AsmEditor/Compiler/EditCodeVMOptions.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditMethodCodeVM.cs](Extensions/dnSpy.AsmEditor/Compiler/EditMethodCodeVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/ImportSigComparer.cs](Extensions/dnSpy.AsmEditor/Compiler/ImportSigComparer.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/MDEditor/TableWriter.cs](Extensions/dnSpy.AsmEditor/Compiler/MDEditor/TableWriter.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/MDEditor/TablesHeapWriter.cs](Extensions/dnSpy.AsmEditor/Compiler/MDEditor/TablesHeapWriter.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/MDEditor/TablesMDHeap.cs](Extensions/dnSpy.AsmEditor/Compiler/MDEditor/TablesMDHeap.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/MDEditorPatcher.cs](Extensions/dnSpy.AsmEditor/Compiler/MDEditorPatcher.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/MDPatcherUtils.cs](Extensions/dnSpy.AsmEditor/Compiler/MDPatcherUtils.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/MDSigPatcher.cs](Extensions/dnSpy.AsmEditor/Compiler/MDSigPatcher.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/MergeWithAssemblyCommand.cs](Extensions/dnSpy.AsmEditor/Compiler/MergeWithAssemblyCommand.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs](Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/ModulePatcher.cs](Extensions/dnSpy.AsmEditor/Compiler/ModulePatcher.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/RawModuleBytes.cs](Extensions/dnSpy.AsmEditor/Compiler/RawModuleBytes.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/RawModuleBytesProvider.cs](Extensions/dnSpy.AsmEditor/Compiler/RawModuleBytesProvider.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/RecursionCounter.cs](Extensions/dnSpy.AsmEditor/Compiler/RecursionCounter.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/RemappedTypeTokens.cs](Extensions/dnSpy.AsmEditor/Compiler/RemappedTypeTokens.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/ResourceNodeCreator.cs](Extensions/dnSpy.AsmEditor/Compiler/ResourceNodeCreator.cs)
- [Extensions/dnSpy.AsmEditor/MethodBody/BodyCommandUtils.cs](Extensions/dnSpy.AsmEditor/MethodBody/BodyCommandUtils.cs)
- [Extensions/dnSpy.AsmEditor/MethodBody/CilBodyVM.cs](Extensions/dnSpy.AsmEditor/MethodBody/CilBodyVM.cs)
- [Extensions/dnSpy.AsmEditor/MethodBody/InstructionsListHelper.cs](Extensions/dnSpy.AsmEditor/MethodBody/InstructionsListHelper.cs)
- [Extensions/dnSpy.AsmEditor/MethodBody/MethodBodyCommands.cs](Extensions/dnSpy.AsmEditor/MethodBody/MethodBodyCommands.cs)
- [Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.Designer.cs](Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.Designer.cs)
- [Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.resx](Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.resx)
- [Extensions/dnSpy.AsmEditor/SaveModule/CharacteristicsHelper.cs](Extensions/dnSpy.AsmEditor/SaveModule/CharacteristicsHelper.cs)
- [Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs](Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs)
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveHexOptionsVM.cs](Extensions/dnSpy.AsmEditor/SaveModule/SaveHexOptionsVM.cs)
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsDlg.xaml](Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsDlg.xaml)
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs](Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs)
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveMultiModuleVM.cs](Extensions/dnSpy.AsmEditor/SaveModule/SaveMultiModuleVM.cs)
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveOptionsVM.cs](Extensions/dnSpy.AsmEditor/SaveModule/SaveOptionsVM.cs)
- [Extensions/dnSpy.AsmEditor/dnSpy.AsmEditor.csproj](Extensions/dnSpy.AsmEditor/dnSpy.AsmEditor.csproj)
- [Extensions/dnSpy.BamlDecompiler/RecursionCounter.cs](Extensions/dnSpy.BamlDecompiler/RecursionCounter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/MetadataConstantUtilities.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/MetadataConstantUtilities.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Code/TextEditor/DbgTextViewCodeLocationProviderImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Code/TextEditor/DbgTextViewCodeLocationProviderImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Exceptions/Commands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Exceptions/Commands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Memory/Commands.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Memory/Commands.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Utilities/ProcessProvider.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Utilities/ProcessProvider.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/AsmEditor/Compiler/CompilationKind.cs](dnSpy/dnSpy.Contracts.DnSpy/AsmEditor/Compiler/CompilationKind.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Decompiler/IMethodDebugService.cs](dnSpy/dnSpy.Contracts.DnSpy/Decompiler/IMethodDebugService.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocViewer/DocumentViewerContent.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocViewer/DocumentViewerContent.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/ETW/DnSpyEventSource.cs](dnSpy/dnSpy.Contracts.DnSpy/ETW/DnSpyEventSource.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Images/IDotNetImageService.cs](dnSpy/dnSpy.Contracts.DnSpy/Images/IDotNetImageService.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/CachedTextColorsCollection.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/CachedTextColorsCollection.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/TextViewExtensions.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Editor/TextViewExtensions.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/GenericArgumentResolver.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/GenericArgumentResolver.cs)
- [dnSpy/dnSpy/Decompiler/MethodDebugService.cs](dnSpy/dnSpy/Decompiler/MethodDebugService.cs)
- [dnSpy/dnSpy/Documents/Tabs/DocViewer/Commands.cs](dnSpy/dnSpy/Documents/Tabs/DocViewer/Commands.cs)
- [dnSpy/dnSpy/Text/CachedColorsList.cs](dnSpy/dnSpy/Text/CachedColorsList.cs)
- [dnSpy/dnSpy/Text/OffsetAndCachedColors.cs](dnSpy/dnSpy/Text/OffsetAndCachedColors.cs)

</details>



The Code Editing system in dnSpy enables users to modify .NET assemblies through a source code interface rather than directly editing IL or metadata. This system supports editing method bodies, classes, assemblies, and adding new types or members to existing assemblies using the Roslyn compiler.

## Overview

The Code Editing system follows a four-stage process:

1.  **Decompile**: Decompile the target code to provide an editable representation.
2.  **Edit**: Allow modifications to the decompiled code in a WPF-based code editor.
3.  **Compile**: Compile the modified code using `ILanguageCompiler`.
4.  **Import**: Import the compiled changes back into the original assembly via `ModuleImporter`.

```mermaid
flowchart LR
    A["Decompile Target"] --> B["Edit Code"]
    B --> C["Compile Code"]
    C --> D["Import Changes"]
    D --> E["Update Assembly"]
```
Sources: [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:269-384]()

## Architecture

The Code Editing system is built around a MVVM architecture with a core abstract `EditCodeVM` class that handles common functionality and several specialized implementations for different editing scenarios.

### System Class Diagram

```mermaid
classDiagram
    class EditCodeVM {
        #decompiler: IDecompiler
        -languageCompiler: ILanguageCompiler
        +Documents: ObservableCollection~CodeDocument~
        +Diagnostics: ObservableCollection~CompilerDiagnosticVM~
        +CompileCommand: ICommand
        #StartDecompile()
        #DecompileAsync()
        +CompileCode()
        #Import(ModuleImporter, CompilationResult)
    }
    
    EditCodeVM <|-- EditMethodCodeVM
    EditCodeVM <|-- EditAssemblyVM
    EditCodeVM <|-- AddClassVM
    EditCodeVM <|-- EditClassVM
    EditCodeVM <|-- AddMembersCodeVM
    
    class ModuleImporter {
        +Import(bytes, debugFile, options)
        +Import(bytes, debugFile, targetType)
        +Import(bytes, debugFile, targetMethod)
        +ImportNewMembers(bytes, debugFile, targetType)
    }
    
    EditCodeVM --> ModuleImporter: Creates
    
    class CodeDocument {
        +Name: string
        +TextView: IDsWpfTextView
        +TextViewHost: IDsWpfTextViewHost
    }
    
    EditCodeVM --> CodeDocument: Contains
```
Sources: [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:47-659](), [dnSpy/dnSpy.Contracts.DnSpy/AsmEditor/Compiler/CompilationKind.cs:20-49]()

## Core Components

### EditCodeVM
The `EditCodeVM` is the central class that manages the code editing process. It:
*   Manages `CodeDocument` instances which wrap `IDsWpfTextViewHost` [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:87-118]().
*   Orchestrates asynchronous decompilation via `DecompileAsync` [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:342-350]().
*   Triggers compilation via `CompileCode` and handles the `CompilationResult` [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:386-425]().
*   Manages assembly references using `AssemblyReferenceResolver` [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:175-180]().

### Metadata Patching Pipeline
When code is compiled, it creates a temporary assembly. To integrate this back into the original module, dnSpy uses a patching pipeline to fix metadata tokens and signatures.

*   **MDEditorPatcher**: A low-level utility that patches the PE file directly. It handles deleting existing `TypeDefs` by renaming them and making them private, then remapping `TypeRefs` to point to the new temporary assembly [Extensions/dnSpy.AsmEditor/Compiler/MDEditorPatcher.cs:36-77]().
*   **RemappedTypeTokens**: Tracks the mapping between original metadata tokens and the new tokens in the compiled output [Extensions/dnSpy.AsmEditor/Compiler/RemappedTypeTokens.cs:25-35]().
*   **MDSigPatcher**: Responsible for patching metadata signatures (MethodSig, FieldSig, etc.) to ensure they reference the correct types after remapping [Extensions/dnSpy.AsmEditor/Compiler/MDSigPatcher.cs:25-40]().

### Specialized View Models
| View Model | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `EditMethodCodeVM` | Edit a single method | Uses `ReferenceDecompilerOutput` to track the specific method span [Extensions/dnSpy.AsmEditor/Compiler/EditMethodCodeVM.cs:31-39](). |
| `EditAssemblyVM` | Edit assembly attributes | Decompiles with `DecompilationType.AssemblyInfo` [Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyVM.cs:35-48](). |
| `AddMembersCodeVM` | Add fields/methods to type | Decompiles the type and uses `ImportNewMembers` on the importer [Extensions/dnSpy.AsmEditor/Compiler/AddMembersCodeVM.cs:26-78](). |

Sources: [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:47-189](), [Extensions/dnSpy.AsmEditor/Compiler/MDEditorPatcher.cs:79-113]()

## Editing Workflow

The workflow transitions from the user's source code edits to metadata-level changes.

```mermaid
sequenceDiagram
    participant User
    participant VM as EditCodeVM
    participant Compiler as ILanguageCompiler
    participant Importer as ModuleImporter
    participant Patcher as MDEditorPatcher

    User->>VM: Click Compile
    VM->>Compiler: Compile(Documents, References)
    Compiler-->>VM: CompilationResult (PE Bytes)
    
    VM->>Importer: Import(RawFile, DebugFile)
    activate Importer
    Importer->>Importer: Compare signatures
    Importer->>Patcher: Patch(TargetModule)
    activate Patcher
    Patcher->>Patcher: DeleteTypeDef()
    Patcher->>Patcher: PatchTypeRefsToEditedType()
    deactivate Patcher
    Importer-->>VM: Import Complete
    deactivate Importer
    VM-->>User: Refresh UI
```
Sources: [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:396-486](), [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:355-486](), [Extensions/dnSpy.AsmEditor/Compiler/MDEditorPatcher.cs:68-77]()

## Module Importing and Patching

The `ModuleImporter` performs the heavy lifting of merging the Roslyn-compiled output into the `dnlib` module structure.

### Type Merging
The importer uses `ImportSigComparer` to match members between the source (compiled) and target (original) modules [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:107-118]().

### Signature Patching
During the import, signatures must be updated if they reference types that were moved or renamed. The `MDEditorPatcher` uses `MetadataEditor` to modify the underlying tables heap directly:
*   **TypeDefTable**: Renames deleted types to a random GUID and marks them private [Extensions/dnSpy.AsmEditor/Compiler/MDEditorPatcher.cs:94-96]().
*   **TypeRefTable**: Updates references to point to the temporary assembly rid [Extensions/dnSpy.AsmEditor/Compiler/MDEditorPatcher.cs:156-159]().

Sources: [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:62-162](), [Extensions/dnSpy.AsmEditor/Compiler/MDEditorPatcher.cs:79-113]()

## Saving Modified Modules

Once edits are imported, the user can save the module via `SaveModuleOptionsVM`.

*   **Mixed Mode**: Supports saving native/managed modules if the original was `ModuleDefMD` [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:39-41]().
*   **PDB Generation**: Can write debug information if a `PdbState` exists [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:55-57]().
*   **Metadata Preservation**: Options to preserve heap order or other metadata streams [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:218-221]().

Sources: [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:32-215]()

## UI Integration

The code editor is presented via `EditCodeDlg`, which hosts the `EditCodeVM`.

*   **Command Loader**: Automatically loads commands like `EditBodyCommand` (Ctrl+Shift+E) into the document viewer context [Extensions/dnSpy.AsmEditor/Compiler/Commands.cs:42-55]().
*   **Diagnostics**: Errors from the Roslyn compiler are displayed in a `CompilerDiagnosticVM` collection, allowing users to click an error and navigate to the code line [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:132-143]().

Sources: [Extensions/dnSpy.AsmEditor/Compiler/Commands.cs:58-122](), [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:63-85]()

---

# Page: Module Importing

# Module Importing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extensions/dnSpy.AsmEditor/Commands/TypeNodeCreator.cs](Extensions/dnSpy.AsmEditor/Commands/TypeNodeCreator.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/AddClassCommands.cs](Extensions/dnSpy.AsmEditor/Compiler/AddClassCommands.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/AddClassVM.cs](Extensions/dnSpy.AsmEditor/Compiler/AddClassVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/AddMembersCodeVM.cs](Extensions/dnSpy.AsmEditor/Compiler/AddMembersCodeVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/AddUpdatedNodesHelper.cs](Extensions/dnSpy.AsmEditor/Compiler/AddUpdatedNodesHelper.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/AssemblyReferenceResolver.cs](Extensions/dnSpy.AsmEditor/Compiler/AssemblyReferenceResolver.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyCommands.cs](Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyCommands.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyVM.cs](Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditClassVM.cs](Extensions/dnSpy.AsmEditor/Compiler/EditClassVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeCommandBase.cs](Extensions/dnSpy.AsmEditor/Compiler/EditCodeCommandBase.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs](Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVMCreator.cs](Extensions/dnSpy.AsmEditor/Compiler/EditCodeVMCreator.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/EditMethodCodeVM.cs](Extensions/dnSpy.AsmEditor/Compiler/EditMethodCodeVM.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/MergeWithAssemblyCommand.cs](Extensions/dnSpy.AsmEditor/Compiler/MergeWithAssemblyCommand.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/MetadataReferenceFinder.cs](Extensions/dnSpy.AsmEditor/Compiler/MetadataReferenceFinder.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.MemberLookup.cs](Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.MemberLookup.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs](Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/PlatformHelper.cs](Extensions/dnSpy.AsmEditor/Compiler/PlatformHelper.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/RawModuleBytes.cs](Extensions/dnSpy.AsmEditor/Compiler/RawModuleBytes.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/RawModuleBytesProvider.cs](Extensions/dnSpy.AsmEditor/Compiler/RawModuleBytesProvider.cs)
- [Extensions/dnSpy.AsmEditor/Compiler/ResourceNodeCreator.cs](Extensions/dnSpy.AsmEditor/Compiler/ResourceNodeCreator.cs)
- [Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.Designer.cs](Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.Designer.cs)
- [Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.resx](Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.resx)
- [Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs](Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs)
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveHexOptionsVM.cs](Extensions/dnSpy.AsmEditor/SaveModule/SaveHexOptionsVM.cs)
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsDlg.xaml](Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsDlg.xaml)
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs](Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs)
- [Extensions/dnSpy.AsmEditor/SaveModule/SaveOptionsVM.cs](Extensions/dnSpy.AsmEditor/SaveModule/SaveOptionsVM.cs)
- [Extensions/dnSpy.AsmEditor/ViewHelpers/ISelectItems.cs](Extensions/dnSpy.AsmEditor/ViewHelpers/ISelectItems.cs)
- [Extensions/dnSpy.AsmEditor/dnSpy.AsmEditor.csproj](Extensions/dnSpy.AsmEditor/dnSpy.AsmEditor.csproj)
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/Extensions.cs](dnSpy/Roslyn/dnSpy.Roslyn/Compiler/Extensions.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/AsmEditor/Compiler/CompilationKind.cs](dnSpy/dnSpy.Contracts.DnSpy/AsmEditor/Compiler/CompilationKind.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/AsmEditor/Compiler/TargetPlatform.cs](dnSpy/dnSpy.Contracts.DnSpy/AsmEditor/Compiler/TargetPlatform.cs)
- [dnSpy/dnSpy.Contracts.Logic/Utilities/NuGetPackageLocator.cs](dnSpy/dnSpy.Contracts.Logic/Utilities/NuGetPackageLocator.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/DefaultProjectWriter.cs](dnSpy/dnSpy.Decompiler/MSBuild/DefaultProjectWriter.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/IMSBuildProgressListener.cs](dnSpy/dnSpy.Decompiler/MSBuild/IMSBuildProgressListener.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/IMSBuildProjectWriterLogger.cs](dnSpy/dnSpy.Decompiler/MSBuild/IMSBuildProjectWriterLogger.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/MSBuildProjectCreator.cs](dnSpy/dnSpy.Decompiler/MSBuild/MSBuildProjectCreator.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/Project.cs](dnSpy/dnSpy.Decompiler/MSBuild/Project.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/ProjectCreatorOptions.cs](dnSpy/dnSpy.Decompiler/MSBuild/ProjectCreatorOptions.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/ProjectModuleOptions.cs](dnSpy/dnSpy.Decompiler/MSBuild/ProjectModuleOptions.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/ProjectVersion.cs](dnSpy/dnSpy.Decompiler/MSBuild/ProjectVersion.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/ProjectWriterBase.cs](dnSpy/dnSpy.Decompiler/MSBuild/ProjectWriterBase.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/ResXProjectFile.cs](dnSpy/dnSpy.Decompiler/MSBuild/ResXProjectFile.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/ResXResourceFileWriter.cs](dnSpy/dnSpy.Decompiler/MSBuild/ResXResourceFileWriter.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/SdkProjectWriter.cs](dnSpy/dnSpy.Decompiler/MSBuild/SdkProjectWriter.cs)
- [dnSpy/dnSpy.Decompiler/MSBuild/SolutionWriter.cs](dnSpy/dnSpy.Decompiler/MSBuild/SolutionWriter.cs)
- [dnSpy/dnSpy.Decompiler/Properties/AssemblyInfo.cs](dnSpy/dnSpy.Decompiler/Properties/AssemblyInfo.cs)
- [dnSpy/dnSpy.Decompiler/TargetFrameworkInfo.cs](dnSpy/dnSpy.Decompiler/TargetFrameworkInfo.cs)
- [dnSpy/dnSpy.Decompiler/TargetFrameworkUtils.cs](dnSpy/dnSpy.Decompiler/TargetFrameworkUtils.cs)
- [dnSpy/dnSpy/Documents/Tabs/Dialogs/ExportToProjectDlg.xaml](dnSpy/dnSpy/Documents/Tabs/Dialogs/ExportToProjectDlg.xaml)
- [dnSpy/dnSpy/Documents/Tabs/Dialogs/ExportToProjectVM.cs](dnSpy/dnSpy/Documents/Tabs/Dialogs/ExportToProjectVM.cs)
- [dnSpy/dnSpy/Hex/Commands/LocalSettingsDlg.xaml](dnSpy/dnSpy/Hex/Commands/LocalSettingsDlg.xaml)

</details>



Module importing is the process by which dnSpy takes compiled code (typically from temporary assemblies generated by its code editor) and integrates it back into the target module being edited. The system handles various scenarios including method body edits, class additions/modifications, and full assembly updates while maintaining metadata consistency.

For information about the code editing interface that uses this system, see [Code Editing](#5.1).

## Core Architecture

The module importing subsystem bridges the gap between the code editor/compiler and the actual module modifications. When a user edits code in dnSpy, the changes are first compiled to a temporary assembly, then the module importer analyzes and imports these changes back into the original module.

```mermaid
flowchart TD
    subgraph "Module Import Process"
        A["EditCodeVM"] --> |"1. Compile code"| B["Compiler"]
        B --> |"2. Produce compiled assembly"| C["Compilation Result"]
        C --> |"3. Pass to importer"| D["ModuleImporter"]
        D --> |"4. Analyze differences"| E["Import Changes"]
        E --> |"5. Update target module"| F["Modified Module"]
    end

    subgraph "Support Systems"
        G["AssemblyReferenceResolver"]
        H["RawModuleBytesProvider"]
        I["ModuleSaver"]
    end

    A --> G
    D --> G
    D --> H
    F --> I
```
Sources: [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:479-485](), [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:362-408]()

## Module Importer

The `ModuleImporter` class [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:62]() is the core component that handles the actual import process. It analyzes the compiled assembly and integrates changes back into the target module.

```mermaid
classDiagram
    class ModuleImporter {
        -ModuleDef targetModule
        -IAssemblyResolver assemblyResolver
        -ModuleDef sourceModule
        +Import(byte[] rawGeneratedModule, DebugFileResult debugFile, ModuleImporterOptions options)
        +Import(byte[] rawGeneratedModule, DebugFileResult debugFile, TypeDef targetType)
        +Import(byte[] rawGeneratedModule, DebugFileResult debugFile, MethodDef targetMethod)
        +ImportNewMembers(byte[] rawGeneratedModule, DebugFileResult debugFile, TypeDef targetType)
        -InitializeTypesAndMethods()
        -ImportResources()
    }
```
Sources: [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:62-83](), [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:362-408]()

### Key Features

- **Comprehensive Imports**: Can import everything from methods to entire assemblies [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:362-408]()
- **Merge Support**: Can merge imported content with existing content [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:410-422]()
- **Type and Member Handling**: Manages import of types and their members [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:424-660]()
- **Resource Management**: Handles resource imports [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:759-801]()
- **Custom Attribute Handling**: Imports custom attributes at all levels [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:373-404]()

Sources: [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:139-801]()

## Import Operations

The module importer supports several distinct import operations, each serving a specific editing scenario. These operations are initiated through the UI layer and executed by the module importer.

```mermaid
flowchart TD
    subgraph "Import Operations"
        EA["Edit Assembly"] --> |"Imports"| AA["Assembly Attributes<br>DeclSecurities<br>Exported Types"]
        EM["Edit Method"] --> |"Imports"| MB["Method Body<br>Supporting Types"]
        EC["Edit Class"] --> |"Imports"| CT["Class Structure<br>Methods<br>Fields<br>Properties<br>Events"]
        AC["Add Class"] --> |"Imports"| NT["New Types"]
        AM["Add Members"] --> |"Imports"| NM["New Members<br>without deletions"]
    end

    subgraph "Handler Classes"
        EAV["EditAssemblyVM"]
        EMV["EditMethodCodeVM"]
        ECV["EditClassVM"]
        ACV["AddClassVM"]
        AMV["AddMembersCodeVM"]
    end

    EA --> EAV
    EM --> EMV
    EC --> ECV
    AC --> ACV
    AM --> AMV
```
Sources: [Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyVM.cs:50-51](), [Extensions/dnSpy.AsmEditor/Compiler/EditMethodCodeVM.cs:83-84](), [Extensions/dnSpy.AsmEditor/Compiler/EditClassVM.cs:71-72](), [Extensions/dnSpy.AsmEditor/Compiler/AddClassVM.cs:39-40]()

## Import Options and Behaviors

The `ModuleImporterOptions` enum [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:42]() controls what is imported during a full module import:

| Option | Description |
|--------|-------------|
| `None` | Basic import without special options |
| `ReplaceModuleAssemblyAttributes` | Module and assembly attributes replace target module's attributes |
| `ReplaceAssemblyDeclSecurities` | Assembly security attributes replace target's security attributes |
| `ReplaceExportedTypes` | Exported types replace target's exported types |

Sources: [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:42-59]()

### Import Types

The importer categorizes types into two main groups:

1.  **New Types** - Types that don't exist in the target module
2.  **Merged Types** - Types that exist in both source and target modules

```mermaid
classDiagram
    class ImportedType {
        <<abstract>>
    }
    class NewImportedType {
        +TypeDef TargetType
    }
    class MergedImportedType {
        +TypeDef TargetType
        +MergeKind Kind
        +List~EditedMethod~ EditedMethods
        +List~EditedField~ EditedFields
        +List~TypeDef~ DeletedNestedTypes
        +List~ImportedType~ NewOrExistingNestedTypes
    }
    ImportedType <|-- NewImportedType
    ImportedType <|-- MergedImportedType
```
Sources: [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:339-422](), [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:562-640]()

## Import Process

The import process follows these steps:

1.  **Preparation**:
    -   Load the compiled module [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:239-240]()
    -   Initialize the source module [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:242-243]()

2.  **Type Analysis**:
    -   Identify types in the source module [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:410-422]()
    -   Determine which types are new and which already exist [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:410-422]()
    -   For existing types, determine what members have changed [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:424-660]()

3.  **Type Initialization**:
    -   Initialize all type definitions [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:424-425]()
    -   Import dependencies [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:273-285]()
    -   Initialize methods and members [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:426-427]()

4.  **Attribute and Resource Handling**:
    -   Import module and assembly attributes if specified [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:373-380]()
    -   Import security attributes if specified [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:382-389]()
    -   Import exported types if specified [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:391-398]()
    -   Import resources from the compiled module [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:759-801]()

5.  **Finalization**:
    -   Clean up and prepare for use in the target module [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:286]()

Sources: [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:239-286](), [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:362-408]()

### Special Handling Cases

The module importer includes special handling for:

-   State machine types for async methods (recognized and properly imported) [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:322-354]()
-   Property and event accessors (properly renamed to match original naming) [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:692-757]()
-   VB and C# embedded types (detected and properly merged) [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:692-757]()
-   COM interop types (properly handled during merges) [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:692-757]()

Sources: [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:322-354](), [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:692-757]()

## Integration with the Editor

The module importer is invoked after code compilation by the `EditCodeVM` classes [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:47](), which manage the editing interface.

```mermaid
sequenceDiagram
    participant User
    participant EditCodeVM as "EditCodeVM"
    participant Compiler as "Language Compiler"
    participant Importer as "ModuleImporter"
    participant Module as "Target Module"
    
    User->>EditCodeVM: Edit code
    User->>EditCodeVM: Click "Compile"
    EditCodeVM->>Compiler: CompileAsync()
    Compiler-->>EditCodeVM: Return CompilationResult
    EditCodeVM->>Importer: Create ModuleImporter
    
    alt Edit Method
        EditCodeVM->>Importer: Import(rawFile, debugFile, methodDef)
    else Edit Class
        EditCodeVM->>Importer: Import(rawFile, debugFile, typeDef)
    else Add Class
        EditCodeVM->>Importer: Import(rawFile, debugFile, options)
    else Edit Assembly
        EditCodeVM->>Importer: Import(rawFile, debugFile, options)
    end
    
    Importer-->>Module: Update target module
    EditCodeVM-->>User: Update UI with results
```
Sources: [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:423-486](), [Extensions/dnSpy.AsmEditor/Compiler/EditMethodCodeVM.cs:83-84](), [Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyVM.cs:50-51]()

## Debug Data Handling

The module importer correctly handles debug information during the import process:

-   Supports multiple debug file formats (PDB, portable PDB, embedded) [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:171-192]()
-   Attaches debug information to the imported code when available [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:171-192]()
-   Preserves original debug information where possible [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:171-192]()

This ensures that debugging continues to work properly after code modifications.

Sources: [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:171-192]()

## Handling Errors During Import

The module importer includes comprehensive error handling:

1.  **Compiler Diagnostics**: Compilation errors are captured and displayed to the user [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:454-476]()
2.  **Import Diagnostics**: Issues during import are reported through the `Diagnostics` property [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:74]()
3.  **Error Recovery**: The system can handle partial failures and restore state when needed [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:164-169]()

When an import error occurs, the process is aborted, and error diagnostics are provided to help identify the issue.

Sources: [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:164-169](), [Extensions/dnSpy.AsmEditor/Compiler/EditCodeVM.cs:454-476]()

## Saving Changes

After successful module import, changes need to be saved to disk. This is handled by the `ModuleSaver` class [Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs:20](), which supports:

-   Configurable module writer options [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:200-221]()
-   Preservation of module metadata when desired [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:218-219]()
-   Writing debug information when available [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:228]()

```mermaid
flowchart TD
    subgraph "Save Process"
        A["ModuleImporter"] --> |"Updates"| B["Module in Memory"]
        B --> |"User chooses Save"| C["SaveModuleOptionsVM"]
        C --> |"Configure options"| D["ModuleWriterOptions"]
        D --> |"Pass to"| E["ModuleSaver"]
        E --> |"Write to disk"| F["Updated File"]
    end
```
Sources: [Extensions/dnSpy.AsmEditor/SaveModule/ModuleSaver.cs:177-190](), [Extensions/dnSpy.AsmEditor/SaveModule/SaveModuleOptionsVM.cs:200-221]()

## Common Use Cases

### Editing Method Bodies

When a user edits a method body:
1.  The decompiled method is shown in the editor
2.  User makes code changes
3.  Code is compiled
4.  `ModuleImporter` receives the compiled method and replaces the existing method's body [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:662-873]()
5.  Only the method body and implementation details are updated; method signature remains unchanged

Sources: [Extensions/dnSpy.AsmEditor/Compiler/EditMethodCodeVM.cs:83-84](), [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:662-873]()

### Adding New Classes

When adding a new class:
1.  User is presented with an empty editor
2.  User writes class code
3.  Code is compiled
4.  `ModuleImporter` adds the new class to the target module without removing any existing types [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:339-354]()

Sources: [Extensions/dnSpy.AsmEditor/Compiler/AddClassVM.cs:33-40](), [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:339-354]()

### Editing Assembly-Level Attributes

When editing assembly-level attributes:
1.  User is shown the assembly's attributes
2.  User modifies attribute code
3.  Code is compiled
4.  `ModuleImporter` replaces assembly attributes, security declarations, and exported types as specified [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:373-404]()

Sources: [Extensions/dnSpy.AsmEditor/Compiler/EditAssemblyVM.cs:50-51](), [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:373-404]()

## Future Considerations

The module importer handles many complex scenarios, but there are some limitations:

1.  When merging with external assemblies, dependencies are not automatically updated [Extensions/dnSpy.AsmEditor/Compiler/MergeWithAssemblyCommand.cs:127-151]()
2.  Some resource renaming scenarios may require additional handling [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:273-285]()
3.  The system assumes the source module and target module have compatible frameworks [dnSpy/dnSpy.Decompiler/TargetFrameworkInfo.cs:63-83]()

Understanding these limitations is important for advanced users performing complex module imports.

Sources: [Extensions/dnSpy.AsmEditor/Compiler/MergeWithAssemblyCommand.cs:127-151](), [Extensions/dnSpy.AsmEditor/Compiler/ModuleImporter.cs:273-285]()

---

# Page: Metadata System

# Metadata System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extensions/Examples/Example2.Extension/Colorizer.cs](Extensions/Examples/Example2.Extension/Colorizer.cs)
- [Extensions/dnSpy.Analyzer/AnalyzerService.cs](Extensions/dnSpy.Analyzer/AnalyzerService.cs)
- [Extensions/dnSpy.Analyzer/Commands.cs](Extensions/dnSpy.Analyzer/Commands.cs)
- [Extensions/dnSpy.Analyzer/Properties/dnSpy.Analyzer.Resources.Designer.cs](Extensions/dnSpy.Analyzer/Properties/dnSpy.Analyzer.Resources.Designer.cs)
- [Extensions/dnSpy.Analyzer/Properties/dnSpy.Analyzer.Resources.resx](Extensions/dnSpy.Analyzer/Properties/dnSpy.Analyzer.Resources.resx)
- [Extensions/dnSpy.Analyzer/TreeNodes/AttributeAppliedToNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/AttributeAppliedToNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/EventFiredByNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/EventFiredByNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/EventNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/EventNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/EventOverriddenNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/EventOverriddenNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/FieldAccessNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/FieldAccessNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/FieldNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/FieldNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/InterfaceEventImplementedByNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/InterfaceEventImplementedByNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/InterfaceMethodImplementedByNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/InterfaceMethodImplementedByNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/InterfacePropertyImplementedByNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/InterfacePropertyImplementedByNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/MethodNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/MethodNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/MethodOverriddenNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/MethodOverriddenNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/MethodOverridesNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/MethodOverridesNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/MethodUsedByNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/MethodUsedByNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/PropertyNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/PropertyNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/PropertyOverriddenNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/PropertyOverriddenNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/ScopedWhereUsedAnalyzer.cs](Extensions/dnSpy.Analyzer/TreeNodes/ScopedWhereUsedAnalyzer.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/SearchNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/SearchNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/SubtypesNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/SubtypesNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/TypeExposedByNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/TypeExposedByNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/TypeExtensionMethodsNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/TypeExtensionMethodsNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/TypeInstantiationsNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/TypeInstantiationsNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/TypeNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/TypeNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/TypeUsedByNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/TypeUsedByNode.cs)
- [Extensions/dnSpy.Analyzer/TreeNodes/VirtualMethodUsedByNode.cs](Extensions/dnSpy.Analyzer/TreeNodes/VirtualMethodUsedByNode.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/CustomAttributesHelper.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/CustomAttributesHelper.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAppDomain.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAppDomain.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAssembly.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAssembly.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdCustomAttributeData.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdCustomAttributeData.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMemberInfo.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMemberInfo.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMethodInfo.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMethodInfo.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdModule.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdModule.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdParameterInfo.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdParameterInfo.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/IDmdCustomAttributeProvider.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/IDmdCustomAttributeProvider.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdComMetadataReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdComMetadataReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdEventDefCOMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdEventDefCOMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdExportedTypeCOMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdExportedTypeCOMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdPointerDataStream.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdPointerDataStream.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdPropertyDefCOMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdPropertyDefCOMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdTypeDefCOMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdTypeDefCOMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/LazyList.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/LazyList.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/MDAPI.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/MDAPI.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/MetaData.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/MetaData.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAssemblyImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAssemblyImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdByRefType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdByRefType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdConstructorDef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdConstructorDef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdConstructorRef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdConstructorRef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdCreatedConstructorDef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdCreatedConstructorDef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdCreatedMethodDef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdCreatedMethodDef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdCustomAttributeReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdCustomAttributeReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdFieldRef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdFieldRef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdFunctionPointerType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdFunctionPointerType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericInstanceType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericInstanceType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericInstanceTypeRef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericInstanceTypeRef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericParameterType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericParameterType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdLazyMetadataReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdLazyMetadataReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMDArrayType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMDArrayType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMetadataReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMetadataReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMetadataReaderBase.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMetadataReaderBase.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMethodDef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMethodDef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMethodRef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMethodRef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMethodSpec.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMethodSpec.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMethodSpecRef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMethodSpecRef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdModuleImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdModuleImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdNullGlobalType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdNullGlobalType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdNullMetadataReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdNullMetadataReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdPointerType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdPointerType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdSZArrayType.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdSZArrayType.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeBase.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeBase.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeDef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeDef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeRef.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeRef.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdConstructorDefMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdConstructorDefMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdEcma335MetadataReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdEcma335MetadataReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdEventDefMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdEventDefMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdGenericParameterTypeMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdGenericParameterTypeMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdMethodDefMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdMethodDefMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdPropertyDefMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdPropertyDefMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdTypeDefMD.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdTypeDefMD.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/dnSpy.Debugger.DotNet.Metadata.csproj](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/dnSpy.Debugger.DotNet.Metadata.csproj)
- [Extensions/dnSpy.StringSearcher/Commands.cs](Extensions/dnSpy.StringSearcher/Commands.cs)
- [Extensions/dnSpy.StringSearcher/ConstantStringReference.cs](Extensions/dnSpy.StringSearcher/ConstantStringReference.cs)
- [Extensions/dnSpy.StringSearcher/CustomAttributeStringReference.cs](Extensions/dnSpy.StringSearcher/CustomAttributeStringReference.cs)
- [Extensions/dnSpy.StringSearcher/ILStringReference.cs](Extensions/dnSpy.StringSearcher/ILStringReference.cs)
- [Extensions/dnSpy.StringSearcher/Properties/dnSpy.StringSearcher.Resources.Designer.cs](Extensions/dnSpy.StringSearcher/Properties/dnSpy.StringSearcher.Resources.Designer.cs)
- [Extensions/dnSpy.StringSearcher/Properties/dnSpy.StringSearcher.Resources.resx](Extensions/dnSpy.StringSearcher/Properties/dnSpy.StringSearcher.Resources.resx)
- [Extensions/dnSpy.StringSearcher/StringFormatter.cs](Extensions/dnSpy.StringSearcher/StringFormatter.cs)
- [Extensions/dnSpy.StringSearcher/StringReference.cs](Extensions/dnSpy.StringSearcher/StringReference.cs)
- [Extensions/dnSpy.StringSearcher/StringReferenceKind.cs](Extensions/dnSpy.StringSearcher/StringReferenceKind.cs)
- [Extensions/dnSpy.StringSearcher/StringReferenceKindConverter.cs](Extensions/dnSpy.StringSearcher/StringReferenceKindConverter.cs)
- [Extensions/dnSpy.StringSearcher/StringReferencesService.cs](Extensions/dnSpy.StringSearcher/StringReferencesService.cs)
- [Extensions/dnSpy.StringSearcher/StringReferencesToolWindowContent.cs](Extensions/dnSpy.StringSearcher/StringReferencesToolWindowContent.cs)
- [Extensions/dnSpy.StringSearcher/StringSearcherConstants.cs](Extensions/dnSpy.StringSearcher/StringSearcherConstants.cs)
- [Extensions/dnSpy.StringSearcher/StringsControl.xaml](Extensions/dnSpy.StringSearcher/StringsControl.xaml)
- [Extensions/dnSpy.StringSearcher/StringsControl.xaml.cs](Extensions/dnSpy.StringSearcher/StringsControl.xaml.cs)
- [Extensions/dnSpy.StringSearcher/StringsControlVM.cs](Extensions/dnSpy.StringSearcher/StringsControlVM.cs)
- [Extensions/dnSpy.StringSearcher/StringsWindowColumnIds.cs](Extensions/dnSpy.StringSearcher/StringsWindowColumnIds.cs)
- [Extensions/dnSpy.StringSearcher/TheExtension.cs](Extensions/dnSpy.StringSearcher/TheExtension.cs)
- [Extensions/dnSpy.StringSearcher/dnSpy.StringSearcher.csproj](Extensions/dnSpy.StringSearcher/dnSpy.StringSearcher.csproj)
- [dnSpy/dnSpy.Contracts.DnSpy/Utilities/DelayedAction.cs](dnSpy/dnSpy.Contracts.DnSpy/Utilities/DelayedAction.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/CustomAttributesUtils.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/CustomAttributesUtils.cs)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/TypesHierarchyHelpers.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/TypesHierarchyHelpers.cs)
- [dnSpy/dnSpy.Contracts.Logic/MVVM/ViewModelBase.cs](dnSpy/dnSpy.Contracts.Logic/MVVM/ViewModelBase.cs)
- [dnSpy/dnSpy/Documents/TreeView/AssemblyDocumentNodeImpl.cs](dnSpy/dnSpy/Documents/TreeView/AssemblyDocumentNodeImpl.cs)

</details>



The Metadata System in dnSpy provides a comprehensive representation of .NET metadata for debugging purposes. It's designed to mirror the .NET reflection API but is specialized for debugging scenarios where direct access to the runtime's metadata may not be possible or efficient. This system enables dnSpy to inspect, analyze, and manipulate .NET assemblies without requiring them to be loaded in the debugged process.

For information about the Debugger System that uses this metadata representation, see [Debugger System](#4).

## Core Architecture

The Metadata System is organized in a hierarchical structure similar to .NET's own reflection system:

```mermaid
graph TD
    AppDomain["DmdAppDomain"] --> Assembly["DmdAssembly"]
    Assembly --> Module["DmdModule"]
    Module --> MetadataReader["DmdMetadataReader"]
    Module --> Types["DmdType"]
    Types --> Members["DmdMemberInfo"]
    Members --> Methods["DmdMethodBase"]
    Members --> Fields["DmdFieldInfo"]
    Members --> Properties["DmdPropertyInfo"]
    Members --> Events["DmdEventInfo"]
```

Each component in this hierarchy corresponds to a similar concept in .NET:

- `DmdAppDomain`: Serves as the container for all assemblies in a debugging session [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAppDomain.cs]()
- `DmdAssembly`: Represents a .NET assembly with its modules and types [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAssembly.cs]()
- `DmdModule`: Represents a module within an assembly [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdModule.cs]()
- `DmdMetadataReader`: Responsible for reading metadata from various sources [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMetadataReader.cs]()
- `DmdType`: Represents a .NET type with all its members [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.cs]()
- `DmdMemberInfo`: Base class for all members (methods, fields, properties, events)

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAppDomain.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAssembly.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdModule.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMetadataReader.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.cs]()

## Type System

The type system is one of the most elaborate parts of the Metadata System. It's built around the `DmdType` abstract class, which has various specialized implementations:

```mermaid
graph TD
    DmdType["DmdType"] --> DmdTypeBase["DmdTypeBase"]
    DmdTypeBase --> DmdTypeDef["DmdTypeDef<br>(Type definition)"]
    DmdTypeBase --> DmdTypeRef["DmdTypeRef<br>(Type reference)"]
    DmdTypeBase --> DmdArrayTypes["Array Types"]
    DmdTypeBase --> DmdSpecialTypes["Special Types"]
    
    DmdArrayTypes --> DmdSZArrayType["DmdSZArrayType<br>(T[])"]
    DmdArrayTypes --> DmdMDArrayType["DmdMDArrayType<br>(T[,])"]
    
    DmdSpecialTypes --> DmdPointerType["DmdPointerType<br>(T*)"]
    DmdSpecialTypes --> DmdByRefType["DmdByRefType<br>(ref T)"]
    DmdSpecialTypes --> DmdGenericParameterType["DmdGenericParameterType<br>(T in Class<T>)"]
    DmdSpecialTypes --> DmdGenericInstanceType["DmdGenericInstanceType<br>(List<int>)"]
    DmdSpecialTypes --> DmdGenericInstanceTypeRef["DmdGenericInstanceTypeRef<br>(List<T> where T is TypeRef)"]
    
    DmdTypeDef --> DmdTypeDefMD["DmdTypeDefMD<br>(From metadata)"]
    DmdTypeDef --> DmdNullGlobalType["DmdNullGlobalType<br>(<Module>)"]
    DmdTypeDef --> DmdTypeDefCOMD["DmdTypeDefCOMD<br>(From COM metadata)"]
    
    DmdTypeRef --> DmdTypeRefMD["DmdTypeRefMD<br>(From metadata)"]
    DmdTypeRef --> DmdExportedTypeMD["DmdExportedTypeMD<br>(Forwarded type)"]
```

These specialized types mirror the various ways types can be represented in .NET:

- `DmdTypeDef`: A type definition with complete metadata [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeDef.cs]()
- `DmdTypeRef`: A reference to a type defined elsewhere [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeRef.cs]()
- `DmdSZArrayType`: A single-dimensional zero-based array (e.g., `int[]`) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdSZArrayType.cs]()
- `DmdMDArrayType`: A multi-dimensional array (e.g., `int[,]`) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMDArrayType.cs]()
- `DmdPointerType`: A pointer type (e.g., `int*`) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdPointerType.cs]()
- `DmdByRefType`: A by-reference type (e.g., `ref int`) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdByRefType.cs]()
- `DmdGenericParameterType`: A generic type parameter (e.g., `T` in `List<T>`) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericParameterType.cs]()
- `DmdGenericInstanceType`: A constructed generic type (e.g., `List<int>`) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericInstanceType.cs]()
- `DmdGenericInstanceTypeRef`: A constructed generic type where generic arguments are `DmdTypeRef` [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericInstanceTypeRef.cs]()
- `DmdTypeDefMD`: A `DmdTypeDef` implementation for standard ECMA-335 metadata [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdTypeDefMD.cs]()
- `DmdTypeDefCOMD`: A `DmdTypeDef` implementation for COM metadata [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdTypeDefCOMD.cs]()
- `DmdNullGlobalType`: Represents the global `<Module>` type when no other types are present [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdNullGlobalType.cs]()

Each type provides methods to access its members (methods, fields, properties, events) and type information (attributes, namespace, etc.).

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeBase.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeDef.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeRef.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdSZArrayType.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMDArrayType.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdPointerType.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdByRefType.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericParameterType.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericInstanceType.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdGenericInstanceTypeRef.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdTypeDefMD.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdTypeDefCOMD.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdNullGlobalType.cs]()

## Metadata Readers

The Metadata System can read metadata from various sources through different implementations of `DmdMetadataReader`:

```mermaid
graph TD
    DmdMetadataReader["DmdMetadataReader<br>(Abstract base)"] --> DmdMetadataReaderBase["DmdMetadataReaderBase<br>(Common functionality)"]
    DmdMetadataReaderBase --> DmdEcma335MetadataReader["DmdEcma335MetadataReader<br>(Standard .NET assemblies)"]
    DmdMetadataReaderBase --> DmdComMetadataReader["DmdComMetadataReader<br>(COM metadata)"]
    DmdMetadataReader --> DmdLazyMetadataReader["DmdLazyMetadataReader<br>(Lazy loading)"]
    DmdMetadataReaderBase --> DmdNullMetadataReader["DmdNullMetadataReader<br>(No metadata)"]
```

These different readers handle various sources of metadata:

- `DmdEcma335MetadataReader`: Reads standard .NET metadata from PE files using dnlib [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdEcma335MetadataReader.cs]()
- `DmdComMetadataReader`: Reads metadata from COM interfaces (`IMetaDataImport2`, `IMetaDataAssemblyImport`) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdComMetadataReader.cs:103-119]()
- `DmdLazyMetadataReader`: Defers metadata loading until needed [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdLazyMetadataReader.cs]()
- `DmdNullMetadataReader`: Provides empty metadata when none is available [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdNullMetadataReader.cs]()

The metadata readers are responsible for:
- Reading type definitions and references
- Reading method, field, property, and event metadata
- Reading custom attributes
- Resolving metadata tokens

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdEcma335MetadataReader.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdComMetadataReader.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdLazyMetadataReader.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdNullMetadataReader.cs]()

## Type Resolution

One of the key features of the Metadata System is type resolution - converting type references (`DmdTypeRef`) to type definitions (`DmdTypeDef`). This is essential for navigating through assembly references.

```mermaid
sequenceDiagram
    participant TypeRef as DmdTypeRef
    participant AppDomain as DmdAppDomainImpl
    participant Assembly as DmdAssemblyImpl
    participant Reader as DmdMetadataReader
    
    TypeRef->>TypeRef: Resolve(throwOnError) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.cs:63-68]()
    TypeRef->>AppDomain: Resolve(this, throwOnError, ignoreCase) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeRef.cs:70]()
    AppDomain->>AppDomain: ResolveCore(typeRef) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs:884-932]()
    AppDomain->>Assembly: GetType(typeRef, ignoreCase) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs:900]()
    Note over Assembly,Reader: If not found, check other assemblies
    Assembly->>Reader: ResolveTypeDef(rid) [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAssemblyImpl.cs:300]()
    Reader-->>Assembly: DmdTypeDef
    Assembly-->>AppDomain: Return resolved type
    AppDomain-->>TypeRef: Return resolved type
```

The resolution process typically follows these steps:
1. Check if the type is already resolved (cached)
2. Determine the assembly that should contain the type definition
3. Look up the type in that assembly's metadata
4. If found, return the type definition; otherwise, throw or return null

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs:884-932](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeRef.cs:69-80](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.cs:63-68](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAssemblyImpl.cs:300]()

## Member Information

Types contain members like methods, fields, properties, and events. These are represented by specialized classes:

```mermaid
graph TD
    DmdMemberInfo["DmdMemberInfo<br>(Base class)"] --> DmdFieldInfo["DmdFieldInfo<br>(Fields)"]
    DmdMemberInfo --> DmdMethodBase["DmdMethodBase<br>(Methods)"]
    DmdMemberInfo --> DmdPropertyInfo["DmdPropertyInfo<br>(Properties)"]
    DmdMemberInfo --> DmdEventInfo["DmdEventInfo<br>(Events)"]
    DmdMethodBase --> DmdMethodInfo["DmdMethodInfo<br>(Regular methods)"]
    DmdMethodBase --> DmdConstructorInfo["DmdConstructorInfo<br>(Constructors)"]
    DmdMethodBase --> DmdParameterInfo["DmdParameterInfo<br>(Parameters)"]
```

These classes provide access to:
- Member metadata (name, attributes, etc.)
- Custom attributes [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdCustomAttributeData.cs]()
- For methods: parameters, return type, IL code [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMethodDef.cs]()
- For fields: field type, constant value
- For properties: accessors (get/set methods)
- For events: add/remove methods

Each type in the system can enumerate its members through methods like `GetFields()`, `GetMethods()`, etc.

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdParameterInfo.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdCustomAttributeData.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMethodDef.cs]()

## Implementation Details

### Custom Modifiers

.NET types can have custom modifiers (`modopt` and `modreq`) that affect type behavior but not type identity. The Metadata System represents these with the `DmdCustomModifier` class.

Source: [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeBase.cs:32-44]()

### Caching and Lazy Loading

For performance reasons, the Metadata System employs several optimizations:

- Resolved types are cached to avoid repeated resolution [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs:58-59]()
- Metadata is loaded lazily when possible [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdLazyMetadataReader.cs]()
- Member information is cached after first access [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeBase.cs:500-543]()

This is particularly important for large assemblies where not all metadata will be needed.

Source: [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs:58-59](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeBase.cs:500-543](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdLazyMetadataReader.cs]()

### Thread Safety

The Metadata System includes thread safety mechanisms:

- Locking for critical sections [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs:51-70]()
- Atomic operations via `Interlocked` methods [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeDef.cs:181-182]()
- Volatile fields for shared state

This ensures that multiple threads can safely access the metadata.

Source: [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs:51-70](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdTypeDef.cs:181-182]()

## Relationship to .NET Reflection

The Metadata System closely mirrors the .NET reflection API:

| .NET Reflection | dnSpy Metadata System |
|-----------------|------------------------|
| AppDomain       | DmdAppDomain          |
| Assembly        | DmdAssembly           |
| Module          | DmdModule             |
| Type            | DmdType               |
| FieldInfo       | DmdFieldInfo          |
| MethodInfo      | DmdMethodInfo         |
| PropertyInfo    | DmdPropertyInfo       |
| EventInfo       | DmdEventInfo          |

However, there are important differences:
- The Metadata System can operate without loading assemblies into the debugged process
- It can represent metadata from different .NET runtimes (.NET Framework, .NET Core, Mono)
- It's optimized specifically for debugging scenarios

## Usage in dnSpy

The Metadata System is used extensively throughout dnSpy:

1.  **Assembly Browser**: Displays type hierarchies, members, and attributes
2.  **Decompiler**: Provides type information needed for accurate decompilation
3.  **Debugger**: Evaluates expressions, examines variables, and navigates call stacks
4.  **Assembly Editor**: Allows inspecting and modifying metadata
5.  **Analyzer Extension**: The `dnSpy.StringSearcher` extension, for example, uses the metadata system to analyze string references within modules. It iterates through `ModuleDef` and `TypeDef` objects to find string literals in custom attributes, fields, and methods. [Extensions/dnSpy.StringSearcher/StringReferencesService.cs:163-208]()

This system is central to dnSpy's ability to work with .NET assemblies in a sophisticated manner.

### Analyzer Extension: String Searcher

The `dnSpy.StringSearcher` extension provides functionality to find string references within loaded assemblies. It leverages the `dnlib` library for static analysis of metadata.

```mermaid
graph TD
    User["User Interaction"] --> StringsControl["StringsControl (UI)"]
    StringsControl --> StringsControlVM["StringsControlVM (ViewModel)"]
    StringsControlVM --> StringReferencesService["StringReferencesService (Service)"]
    StringReferencesService --> ModuleDef["dnlib.DotNet.ModuleDef"]
    StringReferencesService --> TypeDef["dnlib.DotNet.TypeDef"]
    StringReferencesService --> MethodDef["dnlib.DotNet.MethodDef"]
    StringReferencesService --> FieldDef["dnlib.DotNet.FieldDef"]
    StringReferencesService --> CustomAttribute["dnlib.DotNet.CustomAttribute"]
    StringReferencesService --> StringReference["StringReference (Result Model)"]
    StringReference --> StringsControlVM
    StringReference --> StringsControl

    subgraph Analysis Process
        StringReferencesService -- "AnalyzeMetadataRoots" --> CustomAttribute
        StringReferencesService -- "AnalyzeModules" --> TypeDef
        TypeDef -- "AnalyzeCustomAttributeProvider" --> CustomAttribute
        TypeDef -- "AnalyzeFields" --> FieldDef
        TypeDef -- "AnalyzeMethods" --> MethodDef
        MethodDef -- "AnalyzeInstructions" --> ILStringReference["ILStringReference"]
        CustomAttribute -- "AnalyzeCustomAttribute" --> CustomAttributeStringReference["CustomAttributeStringReference"]
        FieldDef -- "AnalyzeField" --> ConstantStringReference["ConstantStringReference"]
    end
```

The `StringReferencesService` [Extensions/dnSpy.StringSearcher/StringReferencesService.cs:55-56]() is the core component for analysis. It takes a collection of `ModuleDef` objects and performs the following:
-   **`AnalyzeMetadataRoots`**: Scans module-level and assembly-level custom attributes for string literals [Extensions/dnSpy.StringSearcher/StringReferencesService.cs:163-188]().
-   **`AnalyzeModules`**: Iterates through all types (`TypeDef`) within the selected modules [Extensions/dnSpy.StringSearcher/StringReferencesService.cs:191-194](). For each type, it further analyzes:
    -   **Custom Attributes**: Uses `AnalyzeCustomAttributeProvider` to find strings in custom attributes applied to the type [Extensions/dnSpy.StringSearcher/StringReferencesService.cs:207]().
    -   **Fields**: Uses `AnalyzeFields` to find string literals in field initializers [Extensions/dnSpy.StringSearcher/StringReferencesService.cs:210]().
    -   **Methods**: Uses `AnalyzeMethods` to find string literals in method bodies (IL instructions) [Extensions/dnSpy.StringSearcher/StringReferencesService.cs:211]().

The results are encapsulated in `StringReference` objects, which are then displayed in the `StringsControl` UI. `StringReference` has specialized subclasses like `ILStringReference`, `CustomAttributeStringReference`, and `ConstantStringReference` to represent different origins of the string literal [Extensions/dnSpy.StringSearcher/StringReference.cs:39]().

Sources: [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAppDomain.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAssembly.cs](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdModule.cs](), [Extensions/dnSpy.StringSearcher/StringReferencesService.cs:45-52](), [Extensions/dnSpy.StringSearcher/StringReferencesService.cs:163-208](), [Extensions/dnSpy.StringSearcher/StringReference.cs:39]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitmodules](.gitmodules)
- [Build/AppHostPatcher/AppHostPatcher.csproj](Build/AppHostPatcher/AppHostPatcher.csproj)
- [Build/AppHostPatcher/Program.cs](Build/AppHostPatcher/Program.cs)
- [DnSpyCommon.props](DnSpyCommon.props)
- [DnSpyRoslyn.props](DnSpyRoslyn.props)
- [Extensions/dnSpy.AsmEditor/DnlibDialogs/Converters/BooleanToThicknessConverter.cs](Extensions/dnSpy.AsmEditor/DnlibDialogs/Converters/BooleanToThicknessConverter.cs)
- [Extensions/dnSpy.Debugger/AppHostInfoGenerator/AppHostInfoGenerator.csproj](Extensions/dnSpy.Debugger/AppHostInfoGenerator/AppHostInfoGenerator.csproj)
- [Extensions/dnSpy.Debugger/AppHostInfoGenerator/NRT.cs](Extensions/dnSpy.Debugger/AppHostInfoGenerator/NRT.cs)
- [Extensions/dnSpy.Debugger/AppHostInfoGenerator/Program.cs](Extensions/dnSpy.Debugger/AppHostInfoGenerator/Program.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfo.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfo.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.g.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.g.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostUtils.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostUtils.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/ExeUtils.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/ExeUtils.cs)
- [build.ps1](build.ps1)
- [dnSpy.sln](dnSpy.sln)
- [dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/QuickInfo/SemanticQuickInfoProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/QuickInfo/SemanticQuickInfoProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/QuickInfo/SyntacticQuickInfoProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/QuickInfo/SyntacticQuickInfoProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/SmartIndent/CSharpSmartTokenFormatter.cs](dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/SmartIndent/CSharpSmartTokenFormatter.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/GlyphExtensions.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/GlyphExtensions.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/RoslynGlyph.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/RoslynGlyph.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/SignatureHelp/SignatureHelpService.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/SignatureHelp/SignatureHelpService.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.VisualBasic.Internal/SmartIndent/VisualBasicSmartTokenFormatter.vb](dnSpy/Roslyn/dnSpy.Roslyn.VisualBasic.Internal/SmartIndent/VisualBasicSmartTokenFormatter.vb)
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/RoslynLanguageCompiler.cs](dnSpy/Roslyn/dnSpy.Roslyn/Compiler/RoslynLanguageCompiler.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Glyphs/GlyphHelper.cs](dnSpy/Roslyn/dnSpy.Roslyn/Glyphs/GlyphHelper.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Images/ImageReference.cs](dnSpy/dnSpy.Contracts.DnSpy/Images/ImageReference.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Images/ImageReferenceConverter.cs](dnSpy/dnSpy.Contracts.DnSpy/Images/ImageReferenceConverter.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/MVVM/DataFieldVM.cs](dnSpy/dnSpy.Contracts.DnSpy/MVVM/DataFieldVM.cs)
- [dnSpy/dnSpy.Contracts.Logic/NRT.cs](dnSpy/dnSpy.Contracts.Logic/NRT.cs)
- [dnSpy/dnSpy/Images/ImageReferenceHelper.cs](dnSpy/dnSpy/Images/ImageReferenceHelper.cs)
- [dnSpy/dnSpy/Search/BooleanToThicknessConverter.cs](dnSpy/dnSpy/Search/BooleanToThicknessConverter.cs)
- [dnSpy/dnSpy/app.config](dnSpy/dnSpy/app.config)

</details>



The dnSpy build system orchestrates the compilation process across multiple target frameworks and architectures, combining PowerShell build scripts, custom MSBuild tasks, and GitHub Actions for CI/CD. It handles the complexity of building for both .NET Framework and modern .NET platforms while managing special requirements for debugging and decompilation capabilities.

## Overview of Build Targets

dnSpy supports multiple build targets to ensure compatibility with various .NET environments. The `DnSpyCommon.props` file defines the `TargetFrameworks` property, which currently includes `net48` for .NET Framework and `net10.0-windows` for modern .NET applications [DnSpyCommon.props:9]().

| Target Name | Framework | Architecture | Build Directory |
|-------------|-----------|--------------|----------------|
| netframework | .NET Framework 4.8 | AnyCPU (x86/x64) | net48 |
| net | .NET 10.0-windows | AnyCPU (x86/x64) | net10.0-windows |
| net-x86 | .NET 10.0-windows | x86 | net10.0-windows\win-x86\publish |
| net-x64 | .NET 10.0-windows | x64 | net10.0-windows\win-x64\publish |

Sources: [build.ps1:8-9](), [.github/workflows/build.yml:22-36](), [DnSpyCommon.props:9]()

## Build Script Architecture

The primary build mechanism is powered by `build.ps1`, a PowerShell script that orchestrates the build process.

```mermaid
flowchart TD
    Start["Build Script Entry (build.ps1)"] --> ParseArgs["Parse Arguments\nbuildtfm, NoMsbuild"]
    ParseArgs --> BuildMatrix["Determine Targets to Build\n(e.g., netframework, net, net-x86, net-x64)"]
    
    BuildMatrix -- "if $buildNetFramework" --> CallBuildNetFramework["Call Build-NetFramework"]
    BuildMatrix -- "if $buildNet" --> CallBuildNet["Call Build-Net"]
    BuildMatrix -- "if $buildNetX86" --> CallBuildSelfContainedNetX86["Call Build-SelfContainedNet x86"]
    BuildMatrix -- "if $buildNetX64" --> CallBuildSelfContainedNetX64["Call Build-SelfContainedNet x64"]

    subgraph "Build-NetFramework Function"
        BuildNetFramework["Build .NET Framework x86 and x64 binaries"]
        BuildNetFramework --> FwBuildCmd{"Using MSBuild?"}
        FwBuildCmd -->|Yes| FwMSBuild["msbuild -v:m -m -restore -t:Build -p:Configuration=$configuration"]
        FwBuildCmd -->|No| FwDotNet["dotnet build -v:m -c $configuration"]
        FwMSBuild & FwDotNet --> FwOrganizeOutput["Organize Output Files\n(Rename-Item, New-Item, Move-Item)"]
    end

    subgraph "Build-Net Function"
        BuildNet["Build .NET x86 and x64 binaries"]
        BuildNet --> NetBuildCmd{"Using MSBuild?"}
        NetBuildCmd -->|Yes| NetMSBuild["msbuild -v:m -m -restore -t:Build -p:Configuration=$configuration -p:TargetFramework=$net_tfm"]
        NetBuildCmd -->|No| NetDotNet["dotnet build -v:m -c $configuration -f $net_tfm"]
        NetMSBuild & NetDotNet --> NetOrganizeOutput["Organize Output Files\n(Rename-Item, New-Item, Move-Item)"]
        NetOrganizeOutput --> NetPatchExe["Patch .NET AppHosts\n(& $apphostpatcher_dir\\bin\\...\\AppHostPatcher.exe)"]
    end

    subgraph "Build-SelfContainedNet Function"
        BuildSelfContainedNet["Build self contained .NET binaries\n(for x86 or x64)"]
        BuildSelfContainedNet --> SCNetBuildCmd{"Using MSBuild?"}
        SCNetBuildCmd -->|Yes| SCNetMSBuild["msbuild -v:m -m -restore -t:Publish -p:Configuration=$configuration -p:TargetFramework=$net_tfm -p:RuntimeIdentifier=$rid -p:SelfContained=True"]
        SCNetBuildCmd -->|No| SCNetDotNet["dotnet publish -v:m -c $configuration -f $net_tfm -r $rid --self-contained"]
        SCNetMSBuild & SCNetDotNet --> SCNetOrganizeOutput["Organize Output Files\n(Rename-Item, New-Item, Move-Item)"]
        SCNetOrganizeOutput --> SCNetPatchExe["Patch self contained .NET AppHosts\n(& $apphostpatcher_dir\\bin\\...\\AppHostPatcher.exe)"]
    end

    CallBuildNetFramework --> Complete["Build Complete"]
    CallBuildNet --> Complete
    CallBuildSelfContainedNetX86 --> Complete
    CallBuildSelfContainedNetX64 --> Complete
```

The build script accepts two parameters:
- `buildtfm`: Specifies which target framework to build (`all`, `netframework`, `net`, `net-x86`, or `net-x64`) [build.ps1:3]()
- `NoMsbuild`: Switch to use `dotnet build` instead of `msbuild` command [build.ps1:4]()

Sources: [build.ps1:1-5](), [build.ps1:18-101]()

## Build Process Flow

The build process varies slightly depending on the target framework:

### .NET Framework Build

For .NET Framework builds, the process is straightforward, handled by the `Build-NetFramework` function [build.ps1:18]():

1. Build the solution with MSBuild or dotnet CLI [build.ps1:24-29](). The `msbuild` command is preferred, but `dotnet build` can be used with the `-NoMsbuild` switch.
2. Organize output files, moving most DLLs to a `bin` subdirectory while keeping executable files like `dnSpy-x86.exe`, `dnSpy.exe`, and `dnSpy.Console.exe` in the root output directory [build.ps1:32-40]().

### .NET Core/10 Builds

For modern .NET builds (targeting `net10.0-windows`), additional steps are required.

First, the `AppHostPatcher` utility is built for the `netframework` target [build.ps1:108-116](). This utility is crucial for patching the generated app host executables.

Then, depending on whether it's a framework-dependent deployment (`Build-Net`) or a self-contained deployment (`Build-SelfContainedNet`):

#### Framework-Dependent Deployment (`Build-Net`)
1. The solution is built for the `net10.0-windows` target framework using `msbuild` or `dotnet build` [build.ps1:43-55]().
2. Output files are reorganized, similar to the .NET Framework build, with executables moved to the root and other files into a `bin` subdirectory [build.ps1:59-63]().
3. The `AppHostPatcher.exe` utility is invoked to patch the `dnSpy.exe`, `dnSpy-x86.exe`, and `dnSpy.Console.exe` app hosts. This step modifies the app hosts to correctly locate their managed DLLs within the `bin` subdirectory [build.ps1:64-66]().

#### Self-Contained Deployment (`Build-SelfContainedNet`)
1. The solution is published as a self-contained application for a specific runtime identifier (e.g., `win-x86` or `win-x64`) using `msbuild -t:Publish` or `dotnet publish --self-contained` [build.ps1:70-86]().
2. Output files are reorganized. The `publish` directory is temporarily renamed, a new `publish` directory is created, and the contents are moved back, creating a `bin` subdirectory for most files while keeping the main executables in the root of the `publish` directory [build.ps1:91-96]().
3. The `AppHostPatcher.exe` utility patches the `dnSpy.exe` and `dnSpy.Console.exe` app hosts within the self-contained `publish` directory [build.ps1:97-99]().

Sources: [build.ps1:18-41](), [build.ps1:43-72](), [build.ps1:78-101]()

## Custom MSBuild Tasks

dnSpy uses several custom MSBuild tasks to handle specialized requirements. These tasks are imported via `.props` files, such as `DnSpyCommon.props` [DnSpyCommon.props:66]().

```mermaid
graph TD
    Build["MSBuild Process"] --> ProjectFile["Project File (.csproj/.vbproj)"]
    ProjectFile --> ImportDnSpyCommonProps["Import DnSpyCommon.props"]
    ImportDnSpyCommonProps --> ConditionalImportConvertToNetstandardReferences["Conditional Import: Build\\ConvertToNetstandardReferences\\ConvertToNetstandardReferences.tasks\n(if IsDotNet == true)"]
    
    ConditionalImportConvertToNetstandardReferences --> ConvertToNetstandardReferencesTask["ConvertToNetstandardReferences Task\n(Updates reference assemblies for .NET targets)"]
    
    subgraph "Implicit MSBuild Tasks"
        ResolveAssemblyReferences["ResolveAssemblyReferences"]
        CoreCompile["CoreCompile"]
    end

    ResolveAssemblyReferences --> MakeEverythingPublicTask["MakeEverythingPublic Task\n(Patches InternalsVisibleTo for referenced assemblies)"]
    
    MakeEverythingPublicTask --> UpdateReferencePath["Update ReferencePath\nwith Modified Assemblies"]
    ConvertToNetstandardReferencesTask --> UpdateReferencePath
    
    UpdateReferencePath --> CompileBuild["Continue Build Process"]
```

### MakeEverythingPublic

This MSBuild task modifies referenced assemblies to make internal members accessible to dnSpy. It works by patching the `InternalsVisibleToAttribute` in assemblies, enabling dnSpy to access internal APIs that would otherwise be inaccessible.

The task:
1. Intercepts assembly references after they're resolved.
2. Patches specified assemblies using `IVTPatcher`.
3. Updates reference paths to use the patched assemblies.

Sources: [Build/MakeEverythingPublic/MakeEverythingPublic.tasks:1-22](), [Build/MakeEverythingPublic/IVTPatcher.cs:19-194]()

### ConvertToNetstandardReferences

This task is conditionally imported when building for modern .NET (`IsDotNet == true`) [DnSpyCommon.props:66](). It helps with compatibility by converting assembly references to their netstandard equivalents when needed.

Sources: [Build/ConvertToNetstandardReferences/ConvertToNetstandardReferences.tasks:1-23](), [DnSpyCommon.props:66]()

## Assembly Patching Mechanism

The `IVTPatcher` class is central to dnSpy's ability to access internal APIs. It works by:

1. Searching for `InternalsVisibleToAttribute` in an assembly [Build/MakeEverythingPublic/IVTPatcher.cs:36]().
2. Modifying the attribute's parameters to include dnSpy [Build/MakeEverythingPublic/IVTPatcher.cs:100-104]().
3. Writing the changes back to the assembly in memory [Build/MakeEverythingPublic/IVTPatcher.cs:180-194]().

This approach allows dnSpy to access internal members without recompiling the original assemblies, which is crucial for debugging and decompilation functionality.

Sources: [Build/MakeEverythingPublic/IVTPatcher.cs:19-30](), [Build/MakeEverythingPublic/IVTPatcher.cs:36-194]()

## AppHostPatcher Utility

The `AppHostPatcher` is a standalone utility located in `Build/AppHostPatcher/` that is built as part of the main build process [build.ps1:108-116](). Its purpose is to modify .NET app host executables.

```mermaid
graph TD
    AppHostPatcherExe["AppHostPatcher.exe"] --> InputExe["Input AppHost Executable\n(e.g., dnSpy.exe)"]
    InputExe --> ReadExeData["Read Executable Data\n(AppHostUtils.ReadBytes)"]
    ReadExeData --> FindSignature["Find AppHost Signature\n(AppHostUtils.AppHostExeSignature)"]
    FindSignature --> LocateRelPathOffset["Locate Relative Path Offset\n(AppHostInfoData.KnownAppHostInfos)"]
    LocateRelPathOffset --> WriteNewRelPath["Write New Relative Path\n(e.g., 'bin')"]
    WriteNewRelPath --> OutputExe["Modified AppHost Executable"]
```

The `AppHostPatcher` is invoked by the `build.ps1` script for both framework-dependent and self-contained .NET builds [build.ps1:64-66](), [build.ps1:97-99](). It takes the path to an app host executable and a relative path as arguments. It modifies the app host to look for its managed DLLs in the specified relative path (e.g., `bin`). This is necessary because the build script moves the managed DLLs into a subdirectory to keep the root output cleaner.

The `AppHostInfoGenerator` project [Extensions/dnSpy.Debugger/AppHostInfoGenerator/Program.cs]() is responsible for generating `AppHostInfoData.g.cs` [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.g.cs](). This generated file contains a static array `KnownAppHostInfos` [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.cs:26]() which stores metadata about various .NET app host versions, including offsets for the embedded relative path and hash data. This information is used by `AppHostPatcher` to correctly locate and modify the embedded paths within the app host executables. The `AppHostInfoData` class also defines methods for deserializing this information [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.cs:28-84]().

Sources: [build.ps1:64-66](), [build.ps1:97-99](), [Build/AppHostPatcher/Program.cs:1-100](), [Extensions/dnSpy.Debugger/AppHostInfoGenerator/Program.cs:1-135](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.cs:26](), [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/AppHostInfoData.g.cs:24-223565]()

## DnSpyCommon.props Central Property Sheet

`DnSpyCommon.props` is a central MSBuild property sheet that defines common properties and imports shared build logic across all dnSpy projects [DnSpyCommon.props:1]().

Key properties defined in `DnSpyCommon.props` include:
- `TargetFrameworks`: Specifies the target frameworks for multi-targeting (`net48;net10.0-windows`) [DnSpyCommon.props:9]().
- Conditional properties like `IsDotNetFramework` and `IsDotNet` based on the current `TargetFramework` [DnSpyCommon.props:10-14]().
- Language version (`LangVersion`) [DnSpyCommon.props:17-18]().
- Runtime identifiers (`DnSpyRuntimeIdentifiers`) for self-contained deployments [DnSpyCommon.props:24]().
- Assembly versioning information (`DnSpyAssemblyVersion`, `DnSpyAssemblyInformationalVersion`, `DnSpyAssemblyCopyright`) [DnSpyCommon.props:35-40]().
- Common `NoWarn` codes to suppress specific warnings [DnSpyCommon.props:44-45]().
- Versions for various NuGet packages and third-party libraries (e.g., `DiaSymReaderVersion`, `DnlibVersion`, `RoslynVersion`) [DnSpyCommon.props:47-63]().

It also conditionally imports `ConvertToNetstandardReferences.tasks` when building for modern .NET [DnSpyCommon.props:66](). This central file ensures consistency in build settings and dependencies across the entire solution.

Sources: [DnSpyCommon.props:1-68]()

## GitHub CI/CD Pipeline

dnSpy uses GitHub Actions for continuous integration and delivery, defined in `.github/workflows/build.yml`.

```mermaid
flowchart TD
    Trigger["Trigger Event:\n- Push to master\n- Pull request\n- Release\n- Manual dispatch"] --> Checkout["Checkout Repository\n(actions/checkout@v6.0.2)\nwith submodules: true"]
    
    Checkout --> SetupDotNet["Setup .NET SDK\n(actions/setup-dotnet@v5.2.0)\nversion: 10.0.x"]
    SetupDotNet --> SetupMSBuild["Setup MSBuild\n(microsoft/setup-msbuild@v3.0.0)"]
    
    SetupMSBuild --> BuildMatrix["Build Matrix Strategy:\nplatform: netframework, net, net-x86, net-x64"]
    
    BuildMatrix --> BuildStep["Build dnSpy (${{matrix.platform}})\nRun: .\\build.ps1 ${{matrix.platform}}"]
    BuildStep --> CreateOutputDir["Create Output Directory\nC:\\builtfiles\\dnSpy-${{matrix.platform}}"]
    CreateOutputDir --> CopyReleaseFiles["Copy Release Files\nfrom dnSpy\\dnSpy\\bin\\Release\\${{matrix.build-dir}}"]
    
    CopyReleaseFiles --> UploadArtifacts["Upload Artifacts\n(actions/upload-artifact@v7.0.1)\nname: dnSpy-${{matrix.package-name}}"]
```

The workflow:

1. Is triggered by pushes to master, pull requests, releases, or manual dispatch [build.ps1:2-13]().
2. Uses `actions/checkout@v6.0.2` to clone the repository, including submodules [build.ps1:39-42]().
3. Sets up the .NET 10.0 SDK using `actions/setup-dotnet@v5.2.0` [build.ps1:44-47]() and MSBuild using `microsoft/setup-msbuild@v3.0.0` [build.ps1:49]().
4. Employs a build matrix to compile all target frameworks in parallel, defining `platform`, `package-name`, and `build-dir` for each [build.ps1:22-36]().
5. Runs the `build.ps1` script with appropriate parameters for each target platform [build.ps1:50-51]().
6. Organizes the output by creating a dedicated directory for each platform [build.ps1:53-55]() and copying the built files into it [build.ps1:57-58]().
7. Uploads the built artifacts using `actions/upload-artifact@v7.0.1` [build.ps1:60-64]().

The build matrix maps each platform to its corresponding package name and build directory:

| Platform | Package Name | Build Directory |
|----------|--------------|----------------|
| netframework | netframework | net48 |
| net | net | net10.0-windows |
| net-x86 | net-win32 | net10.0-windows\win-x86\publish |
| net-x64 | net-win64 | net10.0-windows\win-x64\publish |

Sources: [.github/workflows/build.yml:1-64]()

## Building from Source

To build dnSpy from source:

1. Clone the repository with submodules:
   ```
   git clone --recursive https://github.com/dnSpyEx/dnSpy.git
   cd dnSpy
   ```
   The `.gitmodules` file lists all submodules, such as `Extensions/ILSpy.Decompiler/NRefactory` and `Libraries/ICSharpCode.TreeView` [Extensions/ILSpy.Decompiler/NRefactory:1-3](), [Libraries/ICSharpCode.TreeView:4-6]().

2. Run the build script:
   ```powershell
   ./build.ps1
   ```
   
   Or build a specific target:
   ```powershell
   ./build.ps1 netframework
   ./build.ps1 net
   ./build.ps1 net-x86
   ./build.ps1 net-x64
   ```

3. Find the output in `dnSpy\dnSpy\bin\Release\[target]`

The `NoMsbuild` parameter is useful in environments where MSBuild isn't available:
```powershell
./build.ps1 -NoMsbuild
```

Sources: [build.ps1:3](), [build.ps1:4](), [.gitmodules:1-24]()

## Output Cleanup

The build process automatically removes unnecessary files from the output through targets defined in `Directory.Build.targets`. This cleanup removes:

- Unused localization resources
- SQLite-related files
- Unnecessary native files

Sources: [Directory.Build.targets:1-44]()

## Clean Build

For a clean build, you can use:
- The `clean-all.cmd` script on Windows, which cleans all git submodules
- Direct `git clean -xdf` command

Sources: [clean-all.cmd:1-16]()

## Development vs. Release Builds

The `DevBuildWarning` class detects when dnSpy is compiled as a development build and displays a warning. It checks:
- If the output directory is named "Debug" or "Release"
- If .git and .vs directories exist in the expected locations

This helps users identify unofficial development builds that might be missing features.

Sources: [dnSpy/dnSpy/MainApp/DevBuildWarning.cs:27-45]()

---

# Page: Theming System

# Theming System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dnSpy/dnSpy.Contracts.DnSpy/Images/DsImageStrings.cs](dnSpy/dnSpy.Contracts.DnSpy/Images/DsImageStrings.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Images/DsImages.cs](dnSpy/dnSpy.Contracts.DnSpy/Images/DsImages.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Images/DsImagesAttribute.cs](dnSpy/dnSpy.Contracts.DnSpy/Images/DsImagesAttribute.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Classification/ThemeClassificationTypeNameKeys.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Classification/ThemeClassificationTypeNameKeys.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Classification/ThemeClassificationTypeNames.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Classification/ThemeClassificationTypeNames.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Themes/ColorType.cs](dnSpy/dnSpy.Contracts.DnSpy/Themes/ColorType.cs)
- [dnSpy/dnSpy.Contracts.Logic/Text/TextColor.cs](dnSpy/dnSpy.Contracts.Logic/Text/TextColor.cs)
- [dnSpy/dnSpy/Text/Classification/ThemeClassificationFormatDefinitions.cs](dnSpy/dnSpy/Text/Classification/ThemeClassificationFormatDefinitions.cs)
- [dnSpy/dnSpy/Text/Classification/ThemeClassificationTypeService.cs](dnSpy/dnSpy/Text/Classification/ThemeClassificationTypeService.cs)
- [dnSpy/dnSpy/Themes/ColorInfos.cs](dnSpy/dnSpy/Themes/ColorInfos.cs)
- [dnSpy/dnSpy/Themes/blue.dntheme](dnSpy/dnSpy/Themes/blue.dntheme)
- [dnSpy/dnSpy/Themes/dark.dntheme](dnSpy/dnSpy/Themes/dark.dntheme)
- [dnSpy/dnSpy/Themes/hc.dntheme](dnSpy/dnSpy/Themes/hc.dntheme)
- [dnSpy/dnSpy/Themes/light.dntheme](dnSpy/dnSpy/Themes/light.dntheme)

</details>



## Overview

The dnSpy Theming System provides a comprehensive framework for customizing the visual appearance of the application. It controls the colors and styles of all UI elements, text rendering, and syntax highlighting throughout the application. This document describes the architecture of the theming system, its components, and how themes are defined and applied.

Sources:
- [dnSpy/dnSpy/Themes/dark.dntheme:1-3]()
- [dnSpy/dnSpy/Themes/blue.dntheme:1-3]()
- [dnSpy/dnSpy/Themes/light.dntheme:1-3]()

## Theme File Format

Themes in dnSpy are defined using XML files with the `.dntheme` extension. Each theme file contains a root `<theme>` element with metadata attributes and a collection of color definitions.

```xml
<theme guid="64EFBB2C-0ACA-467C-8389-9FA350376F3F" name="dark" menu-name="_Dark" order="200" is-dark="true" is-high-contrast="false">
    <colors>
        <color name="defaulttext" fg="#DCDCDC" bg="#1E1E1E" />
        <color name="operator" fg="#B4B4B4" />
        <!-- Many more color definitions -->
    </colors>
</theme>
```

### Theme Attributes

| Attribute | Description |
| --------- | ----------- |
| `guid` | Unique identifier for the theme |
| `name` | Internal name of the theme |
| `menu-name` | Display name in menus (with optional underscore for access key) |
| `order` | Ordering value for menu display |
| `is-dark` | Boolean indicating if theme is dark (affects contrast calculations) |
| `is-high-contrast` | Boolean indicating if theme is high-contrast |

### Color Definition

Each color is defined with a `<color>` element that has a `name` attribute matching one of the predefined color types, and attributes defining its appearance:

| Attribute | Description |
| --------- | ----------- |
| `fg` | Foreground color (hexadecimal format) |
| `bg` | Background color (hexadecimal format) |
| `bold` | Whether text should be bold (true/false) |
| `italics` | Whether text should be italic (true/false) |

Sources:
- [dnSpy/dnSpy/Themes/dark.dntheme:1-10]()
- [dnSpy/dnSpy/Themes/blue.dntheme:1-10]()
- [dnSpy/dnSpy/Themes/light.dntheme:1-10]()
- [dnSpy/dnSpy/Themes/hc.dntheme:1-10]()

## Theme System Architecture

The theming system consists of several interconnected components that work together to define and apply visual styles.

### Theme System Architecture Diagram

```mermaid
graph TD
    A["Theme Definitions<br>(.dntheme files)"] --> B["ThemeService"]
    B --> C["ColorInfos<br>Default Colors"]
    B --> D["Application UI"]
    B --> E["Text Editor"]
    
    F["ColorType Enum"] --> B
    G["TextColor Enum"] --> E
    H["ThemeClassificationTypeNames"] --> E
    I["ThemeClassificationTypeService"] --> E
    
    J["Theme Selection UI"] --> B
```

Sources:
- [dnSpy/dnSpy/Themes/ColorInfos.cs:24-25]()
- [dnSpy/dnSpy.Contracts.DnSpy/Themes/ColorType.cs:20-25]()
- [dnSpy/dnSpy/Text/Classification/ThemeClassificationTypeService.cs:28-32]()

## Color Type System

dnSpy defines colors using a hierarchical system of enumerations and constants that organize the colors by their purpose.

### Color Type Hierarchy

```mermaid
graph TD
    A["ColorType Enum<br>(All color types)"] --> B["Text Colors<br>(0x00004000-range)"]
    A --> C["UI Colors<br>(0x00100000-range)"]
    
    B --> D["TextColor Enum<br>(Mirrors text color types)"]
    
    D --> E["ThemeClassificationTypeNames<br>(String constants)"]
    E --> F["ThemeClassificationFormatDefinitions<br>(Editor Classifications)"]
```

Sources:
- [dnSpy/dnSpy.Contracts.DnSpy/Themes/ColorType.cs:24-57]()
- [dnSpy/dnSpy.Contracts.Logic/Text/TextColor.cs:26-52]()
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Classification/ThemeClassificationTypeNames.cs:24-83]()

### Color Categories

The color types defined in the system are broadly categorized into:

1.  **Text and Syntax Highlighting Colors**:
    *   Programming language elements (keywords, comments, strings)
    *   Type system elements (classes, methods, properties)
    *   Assembly elements (namespaces, modules)
    *   Editor elements (line numbers, selection)

2.  **UI Element Colors**:
    *   Window backgrounds and borders
    *   Button and control states
    *   Menu items and toolbars
    *   Dialog elements
    *   System colors (used for WPF element styling)

Sources:
- [dnSpy/dnSpy.Contracts.DnSpy/Themes/ColorType.cs:27-346]()
- [dnSpy/dnSpy.Contracts.Logic/Text/TextColor.cs:30-351]()

## Built-in Themes

dnSpy comes with four built-in themes:

| Theme Name | Description | GUID |
| :--------- | :---------- | :--- |
| Dark | Dark theme (black/gray) | `64EFBB2C-0ACA-467C-8389-9FA350376F3F` |
| Blue | Blue-tinted light theme | `61AA341E-281D-4154-985F-C81E9269034B` |
| Light | Standard light theme | `B3D71E74-C353-4206-9AD1-05847BE95CBE` |
| High Contrast | Accessibility theme | `D0EA082A-BF0D-439F-B396-547C29D97E37` |

### Theme Color Mapping

```mermaid
flowchart TD
    A["Theme File<br>(.dntheme)"] --> B["Color Definition<br>name='keyword' fg='#569CD6'"]
    B --> C["ColorType Enum<br>ColorType.Keyword"]
    C --> D["TextColor Enum<br>TextColor.Keyword"]
    D --> E["ThemeClassificationTypeName<br>'Theme-Keyword'"]
    E --> F["Text Classification<br>Applied in Editor"]
```

Sources:
- [dnSpy/dnSpy/Themes/dark.dntheme:1-3]()
- [dnSpy/dnSpy/Themes/blue.dntheme:1-3]()
- [dnSpy/dnSpy/Themes/light.dntheme:1-3]()
- [dnSpy/dnSpy/Themes/hc.dntheme:1-3]()

## Text Classification System

The text classification system maps color types to classification types used by the text editor to apply syntax highlighting.

### Text Classification Architecture

```mermaid
graph TD
    A["TextColor Enum"] --> B["BoxedTextColor<br>Static Class"]
    A --> C["ThemeClassificationTypeService"]
    D["ThemeClassificationTypeNames"] --> C
    C --> E["IClassificationType[]<br>Array of Classification Types"]
    E --> F["Editor Text Formatting"]
    
    G["ThemeClassificationFormatDefinitions"] --> H["IClassificationTypeRegistryService"]
    H --> C
```

The `ThemeClassificationTypeService` is responsible for mapping from `TextColor` values to classification types that are used by the text editor.
The `ThemeClassificationFormatDefinitions` class defines the WPF classification format definitions, which are exported via MEF. These definitions link the `ThemeClassificationTypeNames` (string constants) to actual `IClassificationType` objects managed by the `IClassificationTypeRegistryService`. The `ThemeClassificationTypeService` then uses this registry to retrieve the appropriate `IClassificationType` for each `TextColor` enum member.

Sources:
- [dnSpy/dnSpy/Text/Classification/ThemeClassificationTypeService.cs:28-35]()
- [dnSpy/dnSpy/Text/Classification/ThemeClassificationFormatDefinitions.cs:29-63]()
- [dnSpy/dnSpy.Contracts.Logic/Text/TextColor.cs:358-404]()

## Color Info and Default Colors

Default colors for UI elements are defined in the `ColorInfos` class. These are used when a theme doesn't explicitly define a color for a particular element.

### Default Color Definition Example

```csharp
internal static readonly ColorInfo[] RootColorInfos = new ColorInfo[] {
    new BrushColorInfo(ColorType.SelectedText, "Selected text") {
        DefaultBackground = "#FF3399FF",
    },
    new BrushColorInfo(ColorType.InactiveSelectedText, "Inactive Selected text") {
        DefaultBackground = "#FFBFCDDB",
    },
    // Many more default color definitions
};
```

The `ColorInfos.RootColorInfos` array [dnSpy/dnSpy/Themes/ColorInfos.cs:25-25]() contains `ColorInfo` objects, each representing a specific UI element or text classification. These objects store a `ColorType` enum value, a descriptive name, and default foreground/background colors. For some system colors, `BackgroundResourceKey` and `ForegroundResourceKey` properties are used to link to WPF system resource keys, allowing for dynamic updates based on OS theme settings.

Sources:
- [dnSpy/dnSpy/Themes/ColorInfos.cs:25-35]()

## Creating Custom Themes

Custom themes can be created by:

1.  Creating a copy of an existing `.dntheme` file
2.  Modifying the `guid`, `name`, and other attributes
3.  Changing color definitions as desired
4.  Placing the file in the dnSpy themes directory

A theme file doesn't need to define all possible colors. Any colors not explicitly defined will use either:
-   The default color from the `ColorInfos` class
-   System default colors for certain elements

### Theme Definition Files

The complete set of colors that can be themed is extensive, with hundreds of different elements that can be customized. Each theme file typically contains between 300-600 color definitions covering:

1.  Syntax highlighting for multiple languages
2.  UI elements in different states
3.  Debug and editor features
4.  System control colors

Sources:
- [dnSpy/dnSpy/Themes/dark.dntheme:1-321]()
- [dnSpy/dnSpy/Themes/blue.dntheme:1-321]()
- [dnSpy/dnSpy/Themes/light.dntheme:1-326]()
- [dnSpy/dnSpy/Themes/hc.dntheme:1-189]()

## Theme Application Process

When a theme is applied, the following process occurs:

1.  The theme file is loaded and parsed.
2.  Color definitions are mapped to `ColorType` enum values.
3.  UI elements are updated with new colors from the theme.
4.  Text classification types are updated with new colors.
5.  The editor refreshes its display with the new colors.

Sources:
- [dnSpy/dnSpy/Text/Classification/ThemeClassificationTypeService.cs:33-290]()

## Conclusion

The dnSpy theming system provides a flexible and comprehensive way to customize the appearance of the application. With hundreds of customizable elements and support for different theme types (dark, light, high contrast), it allows for both aesthetic preferences and accessibility needs.

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.de.resx](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.de.resx)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.pt-PT.resx](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.pt-PT.resx)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.ru.resx](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.ru.resx)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.uk.resx](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.uk.resx)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.zh-CN.resx](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.zh-CN.resx)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Properties/dnSpy.Decompiler.ILSpy.Resources.uk.resx](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Properties/dnSpy.Decompiler.ILSpy.Resources.uk.resx)
- [Extensions/dnSpy.Analyzer/Properties/dnSpy.Analyzer.Resources.uk.resx](Extensions/dnSpy.Analyzer/Properties/dnSpy.Analyzer.Resources.uk.resx)
- [Extensions/dnSpy.Analyzer/Properties/dnSpy.Analyzer.Resources.zh-CN.resx](Extensions/dnSpy.Analyzer/Properties/dnSpy.Analyzer.Resources.zh-CN.resx)
- [Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.de.resx](Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.de.resx)
- [Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.pt-PT.resx](Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.pt-PT.resx)
- [Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.ru.resx](Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.ru.resx)
- [Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.uk.resx](Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.uk.resx)
- [Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.zh-CN.resx](Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.zh-CN.resx)
- [Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.uk.resx](Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.uk.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Properties/dnSpy.Debugger.DotNet.CorDebug.Resources.de.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Properties/dnSpy.Debugger.DotNet.CorDebug.Resources.de.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Properties/dnSpy.Debugger.DotNet.CorDebug.Resources.pt-PT.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Properties/dnSpy.Debugger.DotNet.CorDebug.Resources.pt-PT.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Properties/dnSpy.Debugger.DotNet.CorDebug.Resources.ru.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Properties/dnSpy.Debugger.DotNet.CorDebug.Resources.ru.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Properties/dnSpy.Debugger.DotNet.CorDebug.Resources.uk.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Properties/dnSpy.Debugger.DotNet.CorDebug.Resources.uk.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Properties/dnSpy.Debugger.DotNet.CorDebug.Resources.zh-CN.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Properties/dnSpy.Debugger.DotNet.CorDebug.Resources.zh-CN.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.de.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.de.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.es-ES.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.es-ES.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.hu.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.hu.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.pt-PT.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.pt-PT.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.ru.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.ru.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.uk.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.uk.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.zh-CN.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.zh-CN.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Properties/dnSpy.Debugger.DotNet.Resources.de.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Properties/dnSpy.Debugger.DotNet.Resources.de.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Properties/dnSpy.Debugger.DotNet.Resources.es-ES.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Properties/dnSpy.Debugger.DotNet.Resources.es-ES.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Properties/dnSpy.Debugger.DotNet.Resources.pt-PT.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Properties/dnSpy.Debugger.DotNet.Resources.pt-PT.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Properties/dnSpy.Debugger.DotNet.Resources.ru.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Properties/dnSpy.Debugger.DotNet.Resources.ru.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Properties/dnSpy.Debugger.DotNet.Resources.uk.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Properties/dnSpy.Debugger.DotNet.Resources.uk.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Properties/dnSpy.Debugger.DotNet.Resources.zh-CN.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Properties/dnSpy.Debugger.DotNet.Resources.zh-CN.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/dnSpy.Debugger.Resources.de.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/dnSpy.Debugger.Resources.de.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/dnSpy.Debugger.Resources.pt-PT.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/dnSpy.Debugger.Resources.pt-PT.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/dnSpy.Debugger.Resources.ru.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/dnSpy.Debugger.Resources.ru.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/dnSpy.Debugger.Resources.uk.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/dnSpy.Debugger.Resources.uk.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/dnSpy.Debugger.Resources.zh-CN.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/dnSpy.Debugger.Resources.zh-CN.resx)
- [Extensions/dnSpy.Scripting.Roslyn/Properties/dnSpy.Scripting.Roslyn.Resources.uk.resx](Extensions/dnSpy.Scripting.Roslyn/Properties/dnSpy.Scripting.Roslyn.Resources.uk.resx)
- [Extensions/dnSpy.Scripting.Roslyn/Properties/dnSpy.Scripting.Roslyn.Resources.zh-CN.resx](Extensions/dnSpy.Scripting.Roslyn/Properties/dnSpy.Scripting.Roslyn.Resources.zh-CN.resx)
- [dnSpy/Roslyn/dnSpy.Roslyn/Properties/dnSpy.Roslyn.Resources.de.resx](dnSpy/Roslyn/dnSpy.Roslyn/Properties/dnSpy.Roslyn.Resources.de.resx)
- [dnSpy/Roslyn/dnSpy.Roslyn/Properties/dnSpy.Roslyn.Resources.es-ES.resx](dnSpy/Roslyn/dnSpy.Roslyn/Properties/dnSpy.Roslyn.Resources.es-ES.resx)
- [dnSpy/Roslyn/dnSpy.Roslyn/Properties/dnSpy.Roslyn.Resources.pt-PT.resx](dnSpy/Roslyn/dnSpy.Roslyn/Properties/dnSpy.Roslyn.Resources.pt-PT.resx)
- [dnSpy/Roslyn/dnSpy.Roslyn/Properties/dnSpy.Roslyn.Resources.zh-CN.resx](dnSpy/Roslyn/dnSpy.Roslyn/Properties/dnSpy.Roslyn.Resources.zh-CN.resx)
- [dnSpy/dnSpy.Console/Program.cs](dnSpy/dnSpy.Console/Program.cs)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.Designer.cs](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.Designer.cs)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.cs.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.cs.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.de.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.de.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.es-ES.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.es-ES.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.fa.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.fa.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.fr.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.fr.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.hu.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.hu.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.it.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.it.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.pt-BR.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.pt-BR.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.pt-PT.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.pt-PT.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.ru.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.ru.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.tr.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.tr.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.uk.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.uk.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.zh-CN.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.zh-CN.resx)
- [dnSpy/dnSpy/Properties/dnSpy.Resources.de.resx](dnSpy/dnSpy/Properties/dnSpy.Resources.de.resx)
- [dnSpy/dnSpy/Properties/dnSpy.Resources.es-ES.resx](dnSpy/dnSpy/Properties/dnSpy.Resources.es-ES.resx)
- [dnSpy/dnSpy/Properties/dnSpy.Resources.fa.resx](dnSpy/dnSpy/Properties/dnSpy.Resources.fa.resx)
- [dnSpy/dnSpy/Properties/dnSpy.Resources.fr.resx](dnSpy/dnSpy/Properties/dnSpy.Resources.fr.resx)
- [dnSpy/dnSpy/Properties/dnSpy.Resources.hu.resx](dnSpy/dnSpy/Properties/dnSpy.Resources.hu.resx)
- [dnSpy/dnSpy/Properties/dnSpy.Resources.it.resx](dnSpy/dnSpy/Properties/dnSpy.Resources.it.resx)
- [dnSpy/dnSpy/Properties/dnSpy.Resources.pt-PT.resx](dnSpy/dnSpy/Properties/dnSpy.Resources.pt-PT.resx)
- [dnSpy/dnSpy/Properties/dnSpy.Resources.ru.resx](dnSpy/dnSpy/Properties/dnSpy.Resources.ru.resx)
- [dnSpy/dnSpy/Properties/dnSpy.Resources.tr.resx](dnSpy/dnSpy/Properties/dnSpy.Resources.tr.resx)
- [dnSpy/dnSpy/Properties/dnSpy.Resources.uk.resx](dnSpy/dnSpy/Properties/dnSpy.Resources.uk.resx)
- [dnSpy/dnSpy/Properties/dnSpy.Resources.zh-CN.resx](dnSpy/dnSpy/Properties/dnSpy.Resources.zh-CN.resx)

</details>



The internationalization (I18N) system in dnSpy enables the application to present its user interface in multiple languages. This document describes how localization resources are organized, how language selection works, and how the system implements .NET's standard resource-based localization patterns.

## Resource Organization

dnSpy uses .NET's resource file (.resx) approach for internationalization. Each component has its own set of resource files for each supported language, following a standard naming pattern.

```mermaid
graph TD
    A["dnSpy.I18N"] --> B["Main UI Resources"]
    A --> C["Component Resources"]
    
    B --> D["dnSpy.Resources.resx<br>(Default/English)"]
    B --> E["dnSpy.Resources.zh-CN.resx<br>(Chinese)"]
    B --> F["dnSpy.Resources.ru.resx<br>(Russian)"]
    B --> G["dnSpy.Resources.de.resx<br>(German)"]
    B --> H["Other Languages"]
    
    C --> I["Assembly Editor"]
    C --> J["Debugger"]
    C --> K["Analyzer"]
    C --> L["ILSpy Decompiler"]
    C --> M["BAML Decompiler"]
    C --> N["Roslyn Scripting"]
    C --> O["Console Application"]
    
    I --> I1["dnSpy.AsmEditor.Resources.*.resx"]
    J --> J1["dnSpy.Debugger.Resources.*.resx"]
    J --> J2["dnSpy.Debugger.DotNet.Resources.*.resx"]
    J --> J3["dnSpy.Debugger.DotNet.CorDebug.Resources.*.resx"]
    J --> J4["dnSpy.Debugger.DotNet.Mono.Resources.*.resx"]
    K --> K1["dnSpy.Analyzer.Resources.*.resx"]
    L --> L1["dnSpy.Decompiler.ILSpy.Core.Resources.*.resx"]
    M --> M1["dnSpy.BamlDecompiler.Resources.*.resx"]
    N --> N1["dnSpy.Scripting.Roslyn.Resources.*.resx"]
    O --> O1["dnSpy.Console.Resources.*.resx"]
```

Sources: 
- [dnSpy/dnSpy/Properties/dnSpy.Resources.zh-CN.resx]()
- [dnSpy/dnSpy/Properties/dnSpy.Resources.ru.resx]()
- [Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.zh-CN.resx]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/dnSpy.Debugger.Resources.zh-CN.resx]()
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.zh-CN.resx]()
- [Extensions/dnSpy.Analyzer/Properties/dnSpy.Analyzer.Resources.zh-CN.resx]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Properties/dnSpy.Debugger.DotNet.Resources.zh-CN.resx]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.zh-CN.resx]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Properties/dnSpy.Debugger.DotNet.CorDebug.Resources.zh-CN.resx]()
- [Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.uk.resx]()
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.uk.resx]()
- [Extensions/dnSpy.Scripting.Roslyn/Properties/dnSpy.Scripting.Roslyn.Resources.zh-CN.resx]()

## Supported Languages

Based on the resource files in the repository, dnSpy supports the following languages:

| Language | Culture Code | Resource File Example |
|----------|-------------|------------------------|
| English (Default) | (none) | `dnSpy.Resources.resx` |
| Chinese (Simplified) | `zh-CN` | `dnSpy.Resources.zh-CN.resx` |
| Russian | `ru` | `dnSpy.Resources.ru.resx` |
| German | `de` | `dnSpy.Resources.de.resx` |
| Ukrainian | `uk` | `dnSpy.Resources.uk.resx` |
| Portuguese (Portugal) | `pt-PT` | `dnSpy.Resources.pt-PT.resx` |
| Spanish (Spain) | `es-ES` | `dnSpy.Resources.es-ES.resx` |
| Persian | `fa` | `dnSpy.Resources.fa.resx` |
| Hungarian | `hu` | `dnSpy.Resources.hu.resx` |
| Italian | `it` | `dnSpy.Resources.it.resx` |
| French | `fr` | `dnSpy.Resources.fr.resx` |
| Turkish | `tr` | `dnSpy.Resources.tr.resx` |

Sources:
- [dnSpy/dnSpy/Properties/dnSpy.Resources.zh-CN.resx]()
- [dnSpy/dnSpy/Properties/dnSpy.Resources.uk.resx]()
- [dnSpy/dnSpy/Properties/dnSpy.Resources.ru.resx]()
- [dnSpy/dnSpy/Properties/dnSpy.Resources.de.resx]()
- [dnSpy/dnSpy/Properties/dnSpy.Resources.pt-PT.resx]()
- [dnSpy/dnSpy/Properties/dnSpy.Resources.es-ES.resx]()
- [dnSpy/dnSpy/Properties/dnSpy.Resources.fa.resx]()
- [dnSpy/dnSpy/Properties/dnSpy.Resources.hu.resx]()
- [dnSpy/dnSpy/Properties/dnSpy.Resources.it.resx]()
- [dnSpy/dnSpy/Properties/dnSpy.Resources.fr.resx]()
- [dnSpy/dnSpy/Properties/dnSpy.Resources.tr.resx]()

## Resource File Structure

Each resource file contains key-value pairs where:
- The key is a unique identifier for the UI element
- The value is the translated text for that element

Example from the Chinese resource file:

```xml
<data name="About_Menu" xml:space="preserve">
  <value>关于(_A)</value>
</data>
<data name="Menu_File" xml:space="preserve">
  <value>文件(_F)</value>
</data>
<data name="Button_Cancel" xml:space="preserve">
  <value>取消(_C)</value>
</data>
```

Sources:
- [dnSpy/dnSpy/Properties/dnSpy.Resources.zh-CN.resx:129-131]()

The resource files are organized by component:

1.  **Main UI Resources**: Located in `dnSpy/dnSpy/Properties/`
    -   Core UI elements like menus, dialogs, and common messages.
2.  **Assembly Editor Resources**: Located in `Extensions/dnSpy.AsmEditor/Properties/`
    -   Assembly editing functionality text.
3.  **Debugger Resources**: Located in multiple directories:
    -   Basic debugger: `Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/`
    -   .NET Debugger: `Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Properties/`
    -   CorDebug specific: `Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Properties/`
    -   Mono specific: `Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/`
4.  **Analyzer Resources**: Located in `Extensions/dnSpy.Analyzer/Properties/`
    -   Code analysis functionality text.
5.  **ILSpy Decompiler Resources**: Located in `Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/`
    -   Decompiler-specific strings.
6.  **BAML Decompiler Resources**: Located in `Extensions/dnSpy.BamlDecompiler/Properties/`
    -   BAML decompiler strings.
7.  **Roslyn Scripting Resources**: Located in `Extensions/dnSpy.Scripting.Roslyn/Properties/`
    -   Roslyn scripting related strings.
8.  **Console Application Resources**: Located in `dnSpy/dnSpy.Console/Properties/`
    -   Strings for the command-line decompiler.

Sources:
- [dnSpy/dnSpy/Properties/dnSpy.Resources.zh-CN.resx]()
- [Extensions/dnSpy.AsmEditor/Properties/dnSpy.AsmEditor.Resources.zh-CN.resx]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Properties/dnSpy.Debugger.Resources.zh-CN.resx]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Properties/dnSpy.Debugger.DotNet.Resources.zh-CN.resx]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Properties/dnSpy.Debugger.DotNet.CorDebug.Resources.zh-CN.resx]()
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.zh-CN.resx]()
- [Extensions/dnSpy.Analyzer/Properties/dnSpy.Analyzer.Resources.zh-CN.resx]()
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.zh-CN.resx]()
- [Extensions/dnSpy.BamlDecompiler/Properties/dnSpy.BamlDecompiler.Resources.uk.resx]()
- [Extensions/dnSpy.Scripting.Roslyn/Properties/dnSpy.Scripting.Roslyn.Resources.zh-CN.resx]()
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.zh-CN.resx]()

## Language Selection System

```mermaid
graph TD
    A["User Interface"] --> B["Language Menu Item"]
    B --> C["System Default Option"]
    B --> D["Language Options<br>(zh-CN, ru, de, etc)"]
    A -->|"Selection"| E["User Settings Storage"]
    E -->|"On Restart"| F["CultureInfo Selection"]
    F --> G["ResourceManager"]
    G --> H["Appropriate Resource Files"]
    H --> A
```

dnSpy provides a language selection feature in the UI. The following resource entries define the language selection functionality:

```xml
<data name="LanguageCommand" xml:space="preserve">
  <value>Language</value>
</data>
<data name="Language_OperatingSystemLanguage" xml:space="preserve">
  <value>Use system default language</value>
</data>
<data name="LanguageSwitchMessage" xml:space="preserve">
  <value>You must restart dnSpy for the language change to take effect.</value>
</data>
```

Sources:
- [dnSpy/dnSpy/Properties/dnSpy.Resources.zh-CN.resx:753-761]()

This indicates:
1.  There is a "Language" menu item in the UI.
2.  Users can select their system's default language.
3.  Changing the language requires restarting the application.

## Resource Loading Implementation

```mermaid
sequenceDiagram
    participant UI as "UI Component"
    participant Settings as "Language Settings"
    participant RM as "ResourceManager"
    participant SA as "Satellite Assemblies"
    
    UI->>Settings: Get current language
    Settings-->>UI: Return selected culture
    UI->>RM: Request string (resourceKey, culture)
    RM->>SA: Look for culturally appropriate resource
    Note over RM,SA: Falls back to parent culture or default if not found
    SA-->>RM: Return localized string
    RM-->>UI: Return localized string
    UI->>UI: Display localized text
```

Sources:
- Standard .NET resource loading pattern

In the .NET framework that dnSpy uses:

1.  Resource files (`.resx`) are compiled into satellite assemblies during the build process.
2.  At runtime, the `ResourceManager` class loads resources based on the current culture.
3.  If resources for the specific culture aren't found, it falls back to a parent culture or the default resources.
4.  The resource strings are accessed through auto-generated properties in code.

The `dnSpy.Console` application explicitly sets the `Console.OutputEncoding` to `Encoding.UTF8` to ensure correct display of Russian and Chinese characters, demonstrating awareness of character encoding for internationalization [dnSpy/dnSpy.Console/Program.cs:55-56]().

Sources:
- [dnSpy/dnSpy.Console/Program.cs:55-56]()

## Sample Translation Comparison

Here are examples of the same UI elements in different languages:

| Resource Key | English (Default) | Chinese (zh-CN) | Russian (ru) | German (de) | Ukrainian (uk) | Portuguese (pt-PT) |
|--------------|-------------------|-----------------|--------------|-------------|----------------|--------------------|
| `About_Menu` | `_About` | `关于(_A)` | `_О программе` | `_Über` | `_Про програму` | `_Sobre` |
| `AllFiles` | `All Files` | `所有文件` | `Все файлы` | `Alle Dateien` | `Всі файли` | `Todos os Ficheiros` |
| `Button_Cancel` | `_Cancel` | `取消(_C)` | `_Отмена` | `_Abbrechen` | `_Скасувати` | `Cancelar` |

Sources:
- [dnSpy/dnSpy/Properties/dnSpy.Resources.zh-CN.resx:120-167]()
- [dnSpy/dnSpy/Properties/dnSpy.Resources.ru.resx:120-167]()
- [dnSpy/dnSpy/Properties/dnSpy.Resources.de.resx:120-167]()
- [dnSpy/dnSpy/Properties/dnSpy.Resources.uk.resx:120-168]()
- [dnSpy/dnSpy/Properties/dnSpy.Resources.pt-PT.resx:120-167]()

Note: The underscore character (`_`) in these strings defines access keys (keyboard shortcuts) for UI elements in WPF/XAML.

## Adding a New Language

To add support for a new language:

1.  Create copies of all resource files with the new culture code (e.g., `dnSpy.Resources.fr-FR.resx`).
2.  Translate all the string values in the new resource files.
3.  Add the new resource files to the appropriate projects.
4.  Rebuild the application.

After restarting the application, the new language will appear in the language selection menu.

## Resource Access in Code

While the specific code that loads resources isn't visible, dnSpy follows the standard .NET pattern for resource access:

```csharp
// Access resources using generated class
string menuText = Properties.Resources.Menu_File;

// Or using ResourceManager directly
ResourceManager rm = new ResourceManager("dnSpy.Properties.Resources", Assembly.GetExecutingAssembly());
string menuText = rm.GetString("Menu_File", CultureInfo.CurrentUICulture);
```

The `ResourceManager` automatically selects the appropriate resources based on the current UI culture.

---

# Page: Extension API and Scripting

# Extension API and Scripting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extensions/Examples/Example1.Extension/Example1.Extension.csproj](Extensions/Examples/Example1.Extension/Example1.Extension.csproj)
- [Extensions/Examples/Example2.Extension/DocumentViewerToolTipProvider.cs](Extensions/Examples/Example2.Extension/DocumentViewerToolTipProvider.cs)
- [Extensions/Examples/Example2.Extension/Example2.Extension.csproj](Extensions/Examples/Example2.Extension/Example2.Extension.csproj)
- [Extensions/Examples/Example2.Extension/HexColorizer.cs](Extensions/Examples/Example2.Extension/HexColorizer.cs)
- [Extensions/Examples/Example2.Extension/README.md](Extensions/Examples/Example2.Extension/README.md)
- [Extensions/Examples/Example2.Extension/TreeViewNodeColorizer.cs](Extensions/Examples/Example2.Extension/TreeViewNodeColorizer.cs)
- [Extensions/dnSpy.AsmEditor/Hex/Nodes/MetadataTableRecordNode.cs](Extensions/dnSpy.AsmEditor/Hex/Nodes/MetadataTableRecordNode.cs)
- [Extensions/dnSpy.BamlDecompiler/Baml/BamlUtils.cs](Extensions/dnSpy.BamlDecompiler/Baml/BamlUtils.cs)
- [Extensions/dnSpy.BamlDecompiler/BamlDisassembler.cs](Extensions/dnSpy.BamlDecompiler/BamlDisassembler.cs)
- [Extensions/dnSpy.BamlDecompiler/BamlToolTipProvider.cs](Extensions/dnSpy.BamlDecompiler/BamlToolTipProvider.cs)
- [Extensions/dnSpy.BamlDecompiler/DummyAssemblyRefFinder.cs](Extensions/dnSpy.BamlDecompiler/DummyAssemblyRefFinder.cs)
- [Extensions/dnSpy.BamlDecompiler/Handlers/Records/PropertyHandler.cs](Extensions/dnSpy.BamlDecompiler/Handlers/Records/PropertyHandler.cs)
- [Extensions/dnSpy.BamlDecompiler/Xaml/XamlProperty.cs](Extensions/dnSpy.BamlDecompiler/Xaml/XamlProperty.cs)
- [Extensions/dnSpy.BamlDecompiler/Xaml/XamlPropertyKind.cs](Extensions/dnSpy.BamlDecompiler/Xaml/XamlPropertyKind.cs)
- [Extensions/dnSpy.BamlDecompiler/Xaml/XamlType.cs](Extensions/dnSpy.BamlDecompiler/Xaml/XamlType.cs)
- [Extensions/dnSpy.BamlDecompiler/Xaml/XamlUtils.cs](Extensions/dnSpy.BamlDecompiler/Xaml/XamlUtils.cs)
- [Extensions/dnSpy.Scripting.Roslyn/Common/HelpCommand.cs](Extensions/dnSpy.Scripting.Roslyn/Common/HelpCommand.cs)
- [dnSpy/dnSpy.Console/Program.cs](dnSpy/dnSpy.Console/Program.cs)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.Designer.cs](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.Designer.cs)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.cs.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.cs.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.de.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.de.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.es-ES.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.es-ES.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.fa.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.fa.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.fr.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.fr.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.hu.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.hu.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.it.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.it.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.pt-BR.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.pt-BR.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.pt-PT.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.pt-PT.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.ru.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.ru.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.tr.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.tr.resx)
- [dnSpy/dnSpy.Contracts.DnSpy/App/IAppCommandLineArgs.cs](dnSpy/dnSpy.Contracts.DnSpy/App/IAppCommandLineArgs.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexSpanSelectionFlags.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/HexSpanSelectionFlags.cs)
- [dnSpy/dnSpy/Documents/Tabs/RedecompileTabs.cs](dnSpy/dnSpy/Documents/Tabs/RedecompileTabs.cs)
- [dnSpy/dnSpy/Hex/Editor/Search/HexMarkerTagger.cs](dnSpy/dnSpy/Hex/Editor/Search/HexMarkerTagger.cs)
- [dnSpy/dnSpy/MainApp/App.xaml.cs](dnSpy/dnSpy/MainApp/App.xaml.cs)
- [dnSpy/dnSpy/MainApp/AppCommandLineArgs.cs](dnSpy/dnSpy/MainApp/AppCommandLineArgs.cs)
- [dnSpy/dnSpy/MainApp/WineFixes.cs](dnSpy/dnSpy/MainApp/WineFixes.cs)
- [dnSpy/dnSpy/Settings/XmlSettingsWriter.cs](dnSpy/dnSpy/Settings/XmlSettingsWriter.cs)

</details>



dnSpy provides a robust extension API that allows developers to integrate custom functionality, extend existing features, and automate tasks. This extensibility is primarily achieved through the Managed Extensibility Framework (MEF) and includes support for interactive scripting via Roslyn, as well as a command-line interface for batch operations.

This page offers a high-level overview of dnSpy's extension capabilities. For detailed information on developing plugins, refer to the [Plugin Development](#10.1) child page. For specifics on scripting and command-line usage, see [Roslyn Scripting and Console](#10.2).

## Managed Extensibility Framework (MEF)

dnSpy leverages MEF for its plugin architecture, enabling a modular design where components can be discovered and composed at runtime. Extensions can provide new tool windows, modify the appearance of elements, add menu items, and much more. The core application discovers and loads these extensions, allowing for a highly customizable user experience.

The MEF composition process is initialized during application startup by the `App` class [dnSpy/dnSpy/MainApp/App.xaml.cs:104-142](). It scans for assemblies containing MEF exports, which are then used to build the application's functionality.

### MEF Export Patterns

Extensions typically define classes that implement specific dnSpy contract interfaces and are decorated with MEF `Export` attributes. These attributes allow dnSpy to discover and instantiate the extension components. For example, an extension might export a new tool window by implementing `IToolWindow` and marking the class with `[Export(typeof(IToolWindow))]`.

### Example Extensions

The dnSpy codebase includes example extensions that demonstrate how to use the MEF API. These examples serve as practical guides for developers looking to create their own plugins.

- **Example1.Extension**: This project [Extensions/Examples/Example1.Extension/Example1.Extension.csproj]() showcases basic extension points.
- **Example2.Extension**: This project [Extensions/Examples/Example2.Extension/Example2.Extension.csproj]() provides more advanced examples, such as custom colorizers [Extensions/Examples/Example2.Extension/HexColorizer.cs]() and tree view node colorizers [Extensions/Examples/Example2.Extension/TreeViewNodeColorizer.cs]().

For a comprehensive guide on developing plugins, including details on available extension points and how to use the example extensions, see [Plugin Development](#10.1).

Sources:
- [dnSpy/dnSpy/MainApp/App.xaml.cs:104-142]()
- [Extensions/Examples/Example1.Extension/Example1.Extension.csproj]()
- [Extensions/Examples/Example2.Extension/Example2.Extension.csproj]()
- [Extensions/Examples/Example2.Extension/HexColorizer.cs]()
- [Extensions/Examples/Example2.Extension/TreeViewNodeColorizer.cs]()

## Roslyn Scripting REPL

dnSpy integrates a Roslyn-based interactive scripting environment, allowing users to execute C# and VB.NET code directly within the application. This REPL (Read-Eval-Print Loop) is powered by the `dnSpy.Scripting.Roslyn` component and provides a powerful way to interact with dnSpy's internal objects and automate tasks without compiling a full extension.

The scripting environment can be used for:
- Inspecting and manipulating loaded assemblies.
- Automating repetitive analysis tasks.
- Prototyping new features or debugging complex scenarios.

For more information on using the Roslyn scripting REPL, including available commands and how to interact with dnSpy's API from scripts, see [Roslyn Scripting and Console](#10.2).

Sources:
- [Extensions/dnSpy.Scripting.Roslyn/Common/HelpCommand.cs]()

## dnSpy.Console Command-Line Interface

The `dnSpy.Console` application provides a command-line interface for performing batch operations and assembly inspection outside of the main GUI. This tool is particularly useful for automated decompilation, extracting information from assemblies, or integrating dnSpy's capabilities into build pipelines or scripts.

The `dnSpy.Console` program [dnSpy/dnSpy.Console/Program.cs]() processes command-line arguments [dnSpy/dnSpy/MainApp/AppCommandLineArgs.cs:28-93]() to control its behavior, such as specifying input files, output directories, and decompilation options. It supports various options for customizing the decompilation process, including language selection, resource handling, and project file generation.

### Command-Line Argument Structure

The command-line arguments are parsed by the `AppCommandLineArgs` class [dnSpy/dnSpy/MainApp/AppCommandLineArgs.cs:57-222](), which defines a set of recognized options for controlling dnSpy's behavior.

The following diagram illustrates some key command-line arguments and their corresponding properties in the `IAppCommandLineArgs` interface:

```mermaid
classDiagram
    direction LR
    class IAppCommandLineArgs {
        <<interface>>
        +string? SettingsFilename
        +IEnumerable<string> Filenames
        +string Language
        +string SelectMember
        +string? SearchText
        +string ExtraExtensionDirectory
        +bool HasArgument(string argName)
        +string? GetArgumentValue(string argName)
    }
    class AppCommandLineArgs {
        -Dictionary<string, string> userArgs
        -List<string> filenames
        +AppCommandLineArgs(string[] args)
        +string? SettingsFilename
        +IEnumerable<string> Filenames
        +string Language
        +string SelectMember
        +string? SearchText
        +string ExtraExtensionDirectory
        +bool HasArgument(string argName)
        +string? GetArgumentValue(string argName)
    }
    class DnSpyDecompiler {
        -bool colorizeOutput
        -string language
        -List<string> files
        -List<string> asmPaths
        +Run(string[] args) int
    }

    IAppCommandLineArgs <|-- AppCommandLineArgs : "implements"
    AppCommandLineArgs ..> DnSpyDecompiler : "provides args to"
```
**Title: Command-Line Argument Processing**

The `DnSpyDecompiler` class [dnSpy/dnSpy.Console/Program.cs:166-196]() in `dnSpy.Console` is responsible for orchestrating the decompilation process based on the provided command-line arguments.

For a detailed list of available command-line options and examples of their usage, see [Roslyn Scripting and Console](#10.2).

Sources:
- [dnSpy/dnSpy.Console/Program.cs:166-196]()
- [dnSpy/dnSpy.Console/Program.cs:47-67]()
- [dnSpy/dnSpy/MainApp/AppCommandLineArgs.cs:28-93]()
- [dnSpy/dnSpy/MainApp/AppCommandLineArgs.cs:57-222]()
- [dnSpy/dnSpy.Contracts.DnSpy/App/IAppCommandLineArgs.cs:28-115]()

### Decompilation Output

The `dnSpy.Console` application can output decompiled code to the console or to files. It supports colorized output for better readability, which is handled by the `ConsoleColorizerOutput` class [dnSpy/dnSpy.Console/Program.cs:94-164](). This class implements the `IDecompilerOutput` interface [dnSpy/dnSpy.Console/Program.cs:94]() to format the decompiled text with appropriate console colors based on `TextColor` values.

```mermaid
classDiagram
    direction LR
    class IDecompilerOutput {
        <<interface>>
        +void Write(string text, object color)
        +void WriteLine()
        +void IncreaseIndent()
        +void DecreaseIndent()
    }
    class ConsoleColorizerOutput {
        -ColorProvider colorProvider
        -TextWriter writer
        -Indenter indenter
        +ConsoleColorizerOutput(TextWriter writer, ColorProvider colorProvider, Indenter indenter)
        +void Write(string text, object color)
        +void WriteLine()
        +void IncreaseIndent()
        +void DecreaseIndent()
    }
    class ColorProvider {
        -Dictionary<TextColor, ConsoleColorPair> colors
        +void Add(TextColor color, ConsoleColor? foreground, ConsoleColor? background)
        +ConsoleColorPair? GetColor(TextColor? color)
    }
    class TextColor {
        <<enum>>
    }

    IDecompilerOutput <|-- ConsoleColorizerOutput : "implements"
    ConsoleColorizerOutput --> ColorProvider : "uses"
    ColorProvider --> TextColor : "maps to"
```
**Title: Console Decompilation Output Flow**

Sources:
- [dnSpy/dnSpy.Console/Program.cs:94-164]()
- [dnSpy/dnSpy.Console/Program.cs:79-91]()

---

# Page: Plugin Development

# Plugin Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Extensions/Examples/Example1.Extension/Example1.Extension.csproj](Extensions/Examples/Example1.Extension/Example1.Extension.csproj)
- [Extensions/Examples/Example2.Extension/AssemblyChildNodeTabContent.cs](Extensions/Examples/Example2.Extension/AssemblyChildNodeTabContent.cs)
- [Extensions/Examples/Example2.Extension/DocumentViewerToolTipProvider.cs](Extensions/Examples/Example2.Extension/DocumentViewerToolTipProvider.cs)
- [Extensions/Examples/Example2.Extension/Example2.Extension.csproj](Extensions/Examples/Example2.Extension/Example2.Extension.csproj)
- [Extensions/Examples/Example2.Extension/HexColorizer.cs](Extensions/Examples/Example2.Extension/HexColorizer.cs)
- [Extensions/Examples/Example2.Extension/README.md](Extensions/Examples/Example2.Extension/README.md)
- [Extensions/Examples/Example2.Extension/TreeViewNodeColorizer.cs](Extensions/Examples/Example2.Extension/TreeViewNodeColorizer.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/dnSpy.Decompiler.ILSpy.csproj](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/dnSpy.Decompiler.ILSpy.csproj)
- [Extensions/dnSpy.Analyzer/dnSpy.Analyzer.csproj](Extensions/dnSpy.Analyzer/dnSpy.Analyzer.csproj)
- [Extensions/dnSpy.AsmEditor/Hex/Nodes/HexDocumentTabContent.cs](Extensions/dnSpy.AsmEditor/Hex/Nodes/HexDocumentTabContent.cs)
- [Extensions/dnSpy.AsmEditor/Hex/Nodes/TokenReferenceDocumentTabContentProvider.cs](Extensions/dnSpy.AsmEditor/Hex/Nodes/TokenReferenceDocumentTabContentProvider.cs)
- [Extensions/dnSpy.BamlDecompiler/Baml/BamlUtils.cs](Extensions/dnSpy.BamlDecompiler/Baml/BamlUtils.cs)
- [Extensions/dnSpy.BamlDecompiler/BamlDisassembler.cs](Extensions/dnSpy.BamlDecompiler/BamlDisassembler.cs)
- [Extensions/dnSpy.BamlDecompiler/BamlToolTipProvider.cs](Extensions/dnSpy.BamlDecompiler/BamlToolTipProvider.cs)
- [Extensions/dnSpy.BamlDecompiler/DummyAssemblyRefFinder.cs](Extensions/dnSpy.BamlDecompiler/DummyAssemblyRefFinder.cs)
- [Extensions/dnSpy.BamlDecompiler/Handlers/Records/PropertyHandler.cs](Extensions/dnSpy.BamlDecompiler/Handlers/Records/PropertyHandler.cs)
- [Extensions/dnSpy.BamlDecompiler/Xaml/XamlProperty.cs](Extensions/dnSpy.BamlDecompiler/Xaml/XamlProperty.cs)
- [Extensions/dnSpy.BamlDecompiler/Xaml/XamlPropertyKind.cs](Extensions/dnSpy.BamlDecompiler/Xaml/XamlPropertyKind.cs)
- [Extensions/dnSpy.BamlDecompiler/Xaml/XamlType.cs](Extensions/dnSpy.BamlDecompiler/Xaml/XamlType.cs)
- [Extensions/dnSpy.BamlDecompiler/Xaml/XamlUtils.cs](Extensions/dnSpy.BamlDecompiler/Xaml/XamlUtils.cs)
- [Extensions/dnSpy.BamlDecompiler/dnSpy.BamlDecompiler.csproj](Extensions/dnSpy.BamlDecompiler/dnSpy.BamlDecompiler.csproj)
- [Extensions/dnSpy.Scripting.Roslyn/dnSpy.Scripting.Roslyn.csproj](Extensions/dnSpy.Scripting.Roslyn/dnSpy.Scripting.Roslyn.csproj)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/AsyncDocumentTabContent.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/AsyncDocumentTabContent.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocViewer/IDocumentViewer.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocViewer/IDocumentViewer.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocViewer/MoveCaretOptions.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocViewer/MoveCaretOptions.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocumentTabContent.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocumentTabContent.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocumentTabReferenceResult.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocumentTabReferenceResult.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/IAsyncShowContext.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/IAsyncShowContext.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/IAsyncShowResult.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/IAsyncShowResult.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/IDocumentTab.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/IDocumentTab.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/IShowContext.cs](dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/IShowContext.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/HexSpanSelectionFlags.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/HexSpanSelectionFlags.cs)
- [dnSpy/dnSpy.Contracts.Logic/dnSpy.Contracts.Logic.csproj](dnSpy/dnSpy.Contracts.Logic/dnSpy.Contracts.Logic.csproj)
- [dnSpy/dnSpy.Decompiler/dnSpy.Decompiler.csproj](dnSpy/dnSpy.Decompiler/dnSpy.Decompiler.csproj)
- [dnSpy/dnSpy/Documents/Tabs/DocViewer/DecompileDocumentTabContent.cs](dnSpy/dnSpy/Documents/Tabs/DocViewer/DecompileDocumentTabContent.cs)
- [dnSpy/dnSpy/Documents/Tabs/DocViewer/DocumentViewer.cs](dnSpy/dnSpy/Documents/Tabs/DocViewer/DocumentViewer.cs)
- [dnSpy/dnSpy/Documents/Tabs/NullObjects.cs](dnSpy/dnSpy/Documents/Tabs/NullObjects.cs)
- [dnSpy/dnSpy/Documents/Tabs/TabCommands.cs](dnSpy/dnSpy/Documents/Tabs/TabCommands.cs)
- [dnSpy/dnSpy/Documents/Tabs/TabContentImpl.cs](dnSpy/dnSpy/Documents/Tabs/TabContentImpl.cs)
- [dnSpy/dnSpy/Documents/Tabs/TabHistory.cs](dnSpy/dnSpy/Documents/Tabs/TabHistory.cs)
- [dnSpy/dnSpy/Documents/Tabs/TreeNodeReferenceDocumentTabContentProvider.cs](dnSpy/dnSpy/Documents/Tabs/TreeNodeReferenceDocumentTabContentProvider.cs)
- [dnSpy/dnSpy/Hex/Editor/Search/HexMarkerTagger.cs](dnSpy/dnSpy/Hex/Editor/Search/HexMarkerTagger.cs)
- [dnSpy/dnSpy/MainApp/AboutScreen.cs](dnSpy/dnSpy/MainApp/AboutScreen.cs)
- [dnSpy/dnSpy/Text/Operations/TextUndoTransaction.cs](dnSpy/dnSpy/Text/Operations/TextUndoTransaction.cs)

</details>



This page details how to develop plugins for dnSpy, focusing on its MEF (Managed Extensibility Framework) extension model. It covers the essential contracts assemblies, key extension points for integrating custom functionality (such as tool windows, tree nodes, tab content, colorizers, and menu items), and provides an overview of the `Example1.Extension` and `Example2.Extension` reference implementations.

## MEF Extension Model

dnSpy leverages the Managed Extensibility Framework (MEF) for its plugin architecture. Plugins extend dnSpy's functionality by exporting specific types that implement predefined interfaces (contracts). These contracts are defined in dedicated assemblies, allowing plugins to integrate seamlessly without direct dependencies on the main dnSpy application.

### Contracts Assemblies

The core contracts for plugin development are primarily found in two assemblies:

*   `dnSpy.Contracts.Logic.csproj`: This project defines fundamental interfaces and types that are common across various parts of dnSpy, including core logic and data structures. [dnSpy/dnSpy.Contracts.Logic/dnSpy.Contracts.Logic.csproj:1-38]()
*   `dnSpy.Contracts.DnSpy.csproj`: This project contains interfaces and types specific to dnSpy's UI and application-level extensibility, such as document tabs, tool windows, and menu items.

Plugins reference these contract assemblies to implement their extensions. For example, `dnSpy.BamlDecompiler.csproj` references both `dnSpy.Contracts.DnSpy.csproj` and `dnSpy.Contracts.Logic.csproj` [Extensions/dnSpy.BamlDecompiler/dnSpy.BamlDecompiler.csproj:25-26](), as does `dnSpy.Analyzer.csproj` [Extensions/dnSpy.Analyzer/dnSpy.Analyzer.csproj:34-35]().

### Exporting Extensions

Plugins expose their functionality to dnSpy by using the `[Export]` attribute from the `System.ComponentModel.Composition` namespace. This attribute marks a class as an MEF export, making it discoverable by dnSpy's composition container.

For example, the `DecompilerTabContentContext` class is exported using `[Export(typeof(DecompilerTabContentContext))]` [dnSpy/dnSpy/Documents/Tabs/DocViewer/DecompileDocumentTabContent.cs:38](), and the `DecompileDocumentTabContentFactory` is exported with `[Export, ExportDocumentTabContentFactory(...)]` [dnSpy/dnSpy/Documents/Tabs/DocViewer/DecompileDocumentTabContent.cs:50]().

## Key Extension Points

dnSpy provides several key extension points for plugins to integrate custom features.

### 1. Tool Windows

Tool windows are dockable UI panels that can display custom content. Plugins can create their own tool windows to provide additional information or functionality.

### 2. Tree Nodes

The Assembly Explorer (tree view) is a central component of dnSpy. Plugins can extend this tree view by adding custom nodes or modifying the behavior of existing ones. This allows for displaying custom data structures or providing context-specific actions.

### 3. Tab Content

Plugins can define custom tab content to display specialized information. This is particularly useful for viewing or editing data formats not natively supported by dnSpy.

The `IDocumentTabContentFactory` interface is used to create and manage custom tab content. For instance, `DecompileDocumentTabContentFactory` is responsible for creating `DecompileDocumentTabContent` instances [dnSpy/dnSpy/Documents/Tabs/DocViewer/DecompileDocumentTabContent.cs:75-79]().

The `DocumentTabContent` class is the base for all tab content [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocumentTabContent.cs](). Custom tab content typically inherits from `DocumentTabContent` or `AsyncDocumentTabContent` [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/AsyncDocumentTabContent.cs]() and overrides properties like `Title` and `ToolTip`, and methods like `CreateUIContext` and `OnShow`.

The `TabContentImpl` class manages the lifecycle and display of `DocumentTabContent` instances within dnSpy's UI [dnSpy/dnSpy/Documents/Tabs/TabContentImpl.cs:37-50]().

#### Document Tab Content Factory Diagram

```mermaid
graph TD
    A[Plugin Code] --> B{Exports IDocumentTabContentFactory};
    B -- Implements --> C[IDocumentTabContentFactory];
    C -- Creates --> D[DocumentTabContent];
    D -- Provides UI Context --> E[DocumentTabUIContext];
    E -- Displays UI --> F[UIObject (WPF Control)];

    subgraph dnSpy Core
        G[MEF Composition Container] -- Discovers --> B;
        H[DocumentTabService] -- Uses --> C;
        I[TabContentImpl] -- Manages --> D;
        I -- Sets --> E;
        E -- Binds to --> F;
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#ccf,stroke:#333,stroke-width:2px
```
Sources:
- [dnSpy/dnSpy/Documents/Tabs/DocViewer/DecompileDocumentTabContent.cs:38]()
- [dnSpy/dnSpy/Documents/Tabs/DocViewer/DecompileDocumentTabContent.cs:50]()
- [dnSpy/dnSpy/Documents/Tabs/DocViewer/DecompileDocumentTabContent.cs:75-79]()
- [dnSpy/dnSpy/Documents/Tabs/TabContentImpl.cs:37-50]()
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocumentTabContent.cs]()
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/AsyncDocumentTabContent.cs]()

### 4. Colorizers

Colorizers allow plugins to customize the syntax highlighting of text displayed in dnSpy's text editor. This is crucial for improving readability of custom code or data formats.

The `HexColorizer` in `Example2.Extension` demonstrates how to implement a custom colorizer for hexadecimal data [Extensions/Examples/Example2.Extension/HexColorizer.cs](). Similarly, `TreeViewNodeColorizer` shows how to colorize tree view nodes [Extensions/Examples/Example2.Extension/TreeViewNodeColorizer.cs]().

### 5. Menu Items

Plugins can add new menu items to dnSpy's main menu or context menus. This provides a way to expose plugin-specific actions to the user.

The `AboutScreenMenuItem` class demonstrates how to export a menu item using `[ExportMenuItem(...)]` [dnSpy/dnSpy/MainApp/AboutScreen.cs:78](). This menu item, when clicked, opens an "About" screen as a new document tab [dnSpy/dnSpy/MainApp/AboutScreen.cs:98-99]().

### 6. Reference Document Tab Content Providers

The `IReferenceDocumentTabContentProvider` interface allows plugins to define how references (e.g., to members, types) are handled when a user clicks on them. This enables plugins to open custom tab content or navigate to specific locations within existing tabs.

`TreeNodeReferenceDocumentTabContentProvider` is an example of such a provider, which resolves references to `IMemberDef` or `ParamDef` and creates a `DecompileDocumentTabContent` to display the decompiled code [dnSpy/dnSpy/Documents/Tabs/TreeNodeReferenceDocumentTabContentProvider.cs:33-35]().

## Example Implementations

The dnSpy codebase includes example extensions that serve as excellent starting points for plugin development.

### `Example1.Extension`

This example demonstrates basic plugin functionality, such as adding a simple menu item or a tool window. It showcases the fundamental MEF export patterns.

Sources:
- [Extensions/Examples/Example1.Extension/Example1.Extension.csproj]()

### `Example2.Extension`

This example is more comprehensive, illustrating advanced extension points:

*   **Custom Tree Nodes**: `AssemblyChildNodeTabContent` demonstrates how to add custom child nodes to existing tree view nodes [Extensions/Examples/Example2.Extension/AssemblyChildNodeTabContent.cs]().
*   **Custom Tab Content**: It shows how to create and manage custom tab content, potentially displaying unique data formats.
*   **Colorizers**: `HexColorizer` and `TreeViewNodeColorizer` provide examples of custom syntax highlighting for text and tree view nodes, respectively [Extensions/Examples/Example2.Extension/HexColorizer.cs](), [Extensions/Examples/Example2.Extension/TreeViewNodeColorizer.cs]().
*   **Tool Tip Providers**: `DocumentViewerToolTipProvider` illustrates how to provide custom tooltips for elements within the document viewer [Extensions/Examples/Example2.Extension/DocumentViewerToolTipProvider.cs]().

Sources:
- [Extensions/Examples/Example2.Extension/Example2.Extension.csproj]()
- [Extensions/Examples/Example2.Extension/AssemblyChildNodeTabContent.cs]()
- [Extensions/Examples/Example2.Extension/HexColorizer.cs]()
- [Extensions/Examples/Example2.Extension/TreeViewNodeColorizer.cs]()
- [Extensions/Examples/Example2.Extension/DocumentViewerToolTipProvider.cs]()

## Plugin Development Workflow

1.  **Create a new project**: Start with a new .NET project (e.g., a Class Library).
2.  **Reference Contracts**: Add references to `dnSpy.Contracts.Logic.csproj` and `dnSpy.Contracts.DnSpy.csproj`.
3.  **Implement Interfaces**: Implement the relevant interfaces for the desired extension point (e.g., `IDocumentTabContentFactory`, `IMenuItem`).
4.  **Export Components**: Use the `[Export]` attribute to mark your classes for MEF discovery.
5.  **Build and Deploy**: Build your plugin project. The output assembly (e.g., `YourPlugin.dll`) should be placed in dnSpy's `Extensions` directory or a subdirectory thereof.

### Plugin Integration Diagram

```mermaid
graph TD
    A[Plugin Project] --> B[References dnSpy.Contracts.Logic.csproj];
    A --> C[References dnSpy.Contracts.DnSpy.csproj];
    B -- Defines Interfaces --> D[IDocumentTabContentFactory];
    C -- Defines Interfaces --> E[IMenuItem];
    C -- Defines Interfaces --> F[IToolWindow];
    C -- Defines Interfaces --> G[ITreeNodeProvider];
    C -- Defines Interfaces --> H[ITextColorizer];

    I[CustomTabContentFactory] -- Implements --> D;
    J[CustomMenuItem] -- Implements --> E;
    K[CustomToolWindow] -- Implements --> F;
    L[CustomTreeNodeProvider] -- Implements --> G;
    M[CustomTextColorizer] -- Implements --> H;

    I -- Exports with [Export] --> N[MEF Composition Container];
    J -- Exports with [Export] --> N;
    K -- Exports with [Export] --> N;
    L -- Exports with [Export] --> N;
    M -- Exports with [Export] --> N;

    N -- Discovers and Loads --> O[dnSpy Application];

    subgraph Plugin Assembly
        I; J; K; L; M;
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#ccf,stroke:#333,stroke-width:2px
    style O fill:#ccf,stroke:#333,stroke-width:2px
```
Sources:
- [dnSpy/dnSpy.Contracts.Logic/dnSpy.Contracts.Logic.csproj:1-38]()
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/DocumentTabContent.cs]()
- [dnSpy/dnSpy.Contracts.DnSpy/Documents/Tabs/AsyncDocumentTabContent.cs]()
- [dnSpy/dnSpy/MainApp/AboutScreen.cs:78]()
- [dnSpy/dnSpy/MainApp/AboutScreen.cs:98-99]()
- [dnSpy/dnSpy/Documents/Tabs/TreeNodeReferenceDocumentTabContentProvider.cs:33-35]()
- [Extensions/Examples/Example1.Extension/Example1.Extension.csproj]()
- [Extensions/Examples/Example2.Extension/Example2.Extension.csproj]()
- [Extensions/Examples/Example2.Extension/AssemblyChildNodeTabContent.cs]()
- [Extensions/Examples/Example2.Extension/HexColorizer.cs]()
- [Extensions/Examples/Example2.Extension/TreeViewNodeColorizer.cs]()
- [Extensions/Examples/Example2.Extension/DocumentViewerToolTipProvider.cs]()

---

# Page: Roslyn Scripting and Console

# Roslyn Scripting and Console

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [DnSpyCommon.props](DnSpyCommon.props)
- [DnSpyRoslyn.props](DnSpyRoslyn.props)
- [Extensions/dnSpy.AsmEditor/Compiler/CompilerAppSettingsPageContainer.cs](Extensions/dnSpy.AsmEditor/Compiler/CompilerAppSettingsPageContainer.cs)
- [build.ps1](build.ps1)
- [dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/QuickInfo/SemanticQuickInfoProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/QuickInfo/SemanticQuickInfoProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/QuickInfo/SyntacticQuickInfoProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/QuickInfo/SyntacticQuickInfoProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/SmartIndent/CSharpSmartTokenFormatter.cs](dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/SmartIndent/CSharpSmartTokenFormatter.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/GlyphExtensions.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/GlyphExtensions.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/RoslynGlyph.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/RoslynGlyph.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/SignatureHelp/SignatureHelpService.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/SignatureHelp/SignatureHelpService.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.VisualBasic.Internal/SmartIndent/VisualBasicSmartTokenFormatter.vb](dnSpy/Roslyn/dnSpy.Roslyn.VisualBasic.Internal/SmartIndent/VisualBasicSmartTokenFormatter.vb)
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/CSharp/CSharpCompilerSettingsImpl.cs](dnSpy/Roslyn/dnSpy.Roslyn/Compiler/CSharp/CSharpCompilerSettingsImpl.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/CSharp/CSharpCompilerSettingsPage.cs](dnSpy/Roslyn/dnSpy.Roslyn/Compiler/CSharp/CSharpCompilerSettingsPage.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/CSharp/CSharpCompilerSettingsPageProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn/Compiler/CSharp/CSharpCompilerSettingsPageProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/CSharp/CSharpLanguageCompiler.cs](dnSpy/Roslyn/dnSpy.Roslyn/Compiler/CSharp/CSharpLanguageCompiler.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/RoslynLanguageCompiler.cs](dnSpy/Roslyn/dnSpy.Roslyn/Compiler/RoslynLanguageCompiler.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/VisualBasic/VisualBasicCompilerSettingsImpl.cs](dnSpy/Roslyn/dnSpy.Roslyn/Compiler/VisualBasic/VisualBasicCompilerSettingsImpl.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/VisualBasic/VisualBasicCompilerSettingsPage.cs](dnSpy/Roslyn/dnSpy.Roslyn/Compiler/VisualBasic/VisualBasicCompilerSettingsPage.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/VisualBasic/VisualBasicLanguageCompiler.cs](dnSpy/Roslyn/dnSpy.Roslyn/Compiler/VisualBasic/VisualBasicLanguageCompiler.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/GetLocalsAssemblyBuilder.cs](dnSpy/Roslyn/dnSpy.Roslyn/Debugger/GetLocalsAssemblyBuilder.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Glyphs/GlyphHelper.cs](dnSpy/Roslyn/dnSpy.Roslyn/Glyphs/GlyphHelper.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/dnSpy.Roslyn.csproj](dnSpy/Roslyn/dnSpy.Roslyn/dnSpy.Roslyn.csproj)
- [dnSpy/dnSpy.Console/Program.cs](dnSpy/dnSpy.Console/Program.cs)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.Designer.cs](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.Designer.cs)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.cs.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.cs.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.de.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.de.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.es-ES.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.es-ES.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.fa.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.fa.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.fr.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.fr.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.hu.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.hu.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.it.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.it.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.pt-BR.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.pt-BR.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.pt-PT.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.pt-PT.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.ru.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.ru.resx)
- [dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.tr.resx](dnSpy/dnSpy.Console/Properties/dnSpy.Console.Resources.tr.resx)
- [dnSpy/dnSpy/app.config](dnSpy/dnSpy/app.config)

</details>



This page details the Roslyn-based interactive scripting REPL (Read-Eval-Print Loop) available within dnSpy for C# and VB.NET, and the `dnSpy.Console` command-line tool. The scripting environment provides a powerful way to interact with loaded assemblies and the dnSpy environment using C# or VB.NET code, leveraging the Roslyn compiler services. The `dnSpy.Console` tool offers batch decompilation and assembly inspection capabilities from the command line.

## Roslyn Scripting REPL

dnSpy integrates Roslyn scripting to provide an interactive C# and VB.NET REPL. This allows users to write and execute code snippets directly within dnSpy, which can be useful for quick tests, automation, or inspecting runtime states during debugging. The core functionality relies on the `Microsoft.CodeAnalysis.Scripting` and `Microsoft.CodeAnalysis.CSharp.Scripting` (or `Microsoft.CodeAnalysis.VisualBasic.Scripting`) packages.

The Roslyn scripting environment within dnSpy leverages the same Roslyn compiler infrastructure used for the assembly editor's code compilation features. This ensures consistency in language features and compilation behavior.

### Key Components and Data Flow

The Roslyn scripting environment involves several key components:

*   **`dnSpy.Roslyn` project**: This project (`dnSpy/Roslyn/dnSpy.Roslyn/dnSpy.Roslyn.csproj`[]) is central to Roslyn integration, providing common services for C# and VB.NET. It references various Roslyn NuGet packages, including `Microsoft.CodeAnalysis.CSharp.Features` and `Microsoft.CodeAnalysis.VisualBasic.Features` [dnSpy/Roslyn/dnSpy.Roslyn/dnSpy.Roslyn.csproj:52-53]().
*   **`RoslynLanguageCompiler`**: This abstract base class [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/RoslynLanguageCompiler.cs:64]() provides the foundation for language-specific compilers (C# and VB.NET). It manages the `AdhocWorkspace` [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/RoslynLanguageCompiler.cs:81]() and `ProjectId` [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/RoslynLanguageCompiler.cs:80]() for Roslyn compilation.
*   **`CSharpLanguageCompiler` and `VisualBasicLanguageCompiler`**: These concrete implementations [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/CSharp/CSharpLanguageCompiler.cs](), [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/VisualBasic/VisualBasicLanguageCompiler.cs]() extend `RoslynLanguageCompiler` to provide language-specific compilation options and services.
*   **`GetLocalsAssemblyBuilder`**: This struct [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/GetLocalsAssemblyBuilder.cs:35]() is used in the debugger for expression evaluation, generating a dynamic assembly containing methods to retrieve local variables and parameters. This is a specialized use of Roslyn's compilation capabilities.

The scripting environment typically involves:
1.  **Input**: User enters C# or VB.NET code into an interactive window.
2.  **Parsing and Analysis**: The Roslyn compiler parses the input code, builds an Abstract Syntax Tree (AST), and performs semantic analysis.
3.  **Compilation**: The code is compiled into an in-memory assembly or a dynamic method.
4.  **Execution**: The compiled code is executed.
5.  **Output**: Results, including return values, console output, and errors, are displayed to the user.

The `dnSpy.Roslyn` project also defines how Roslyn's `Glyph` enumeration [dnSpy/Roslyn/dnSpy.Roslyn.Internal/RoslynGlyph.cs:7]() maps to dnSpy's internal `Glyph` representation [dnSpy/Roslyn/dnSpy.Roslyn.Internal/GlyphExtensions.cs:25](), ensuring consistent iconography for code elements.

```mermaid
graph TD
    A[User Input Code] --> B{Roslyn Scripting Environment};
    B --> C[Language-Specific Compiler (CSharpLanguageCompiler/VisualBasicLanguageCompiler)];
    C --> D[AdhocWorkspace];
    D --> E[Roslyn Compiler Services (Parsing, Semantic Analysis, Compilation)];
    E --> F[In-Memory Assembly / Dynamic Method];
    F --> G[Execution Engine];
    G --> H[Output Display (REPL Console)];

    subgraph dnSpy.Roslyn
        C; D; E;
    end
    subgraph Roslyn.ExpressionCompiler
        I[GetLocalsAssemblyBuilder] --> E;
    end
```
**Diagram 1: Roslyn Scripting Data Flow**
Sources: [dnSpy/Roslyn/dnSpy.Roslyn/dnSpy.Roslyn.csproj:52-53](), [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/RoslynLanguageCompiler.cs:64](), [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/RoslynLanguageCompiler.cs:80-81](), [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/CSharp/CSharpLanguageCompiler.cs](), [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/VisualBasic/VisualBasicLanguageCompiler.cs](), [dnSpy/Roslyn/dnSpy.Roslyn/Debugger/GetLocalsAssemblyBuilder.cs:35](), [dnSpy/Roslyn/dnSpy.Roslyn.Internal/RoslynGlyph.cs:7](), [dnSpy/Roslyn/dnSpy.Roslyn.Internal/GlyphExtensions.cs:25]()

## dnSpy.Console Command-Line Tool

The `dnSpy.Console` project (`dnSpy/dnSpy.Console/`) provides a command-line interface for batch decompilation and assembly inspection. It's a standalone executable that can be used for automated tasks or scripting.

### Purpose and Capabilities

The primary purpose of `dnSpy.Console` is to decompile .NET assemblies to source code (C#, VB.NET, or IL) and save the output to files or print it to the console. It supports various options for controlling the decompilation process, including:

*   **Specifying input assemblies**: One or more .NET assembly files can be provided.
*   **Output directory**: Decompiled code can be saved to a specified directory.
*   **Language selection**: Choose the target language for decompilation (C#, VB.NET, IL).
*   **Metadata token filtering**: Decompile specific members (types, methods, fields) by their metadata token.
*   **Assembly search paths**: Provide additional directories for resolving assembly dependencies.
*   **GAC usage**: Control whether the Global Assembly Cache (GAC) is used for assembly resolution.
*   **Project generation**: Generate MSBuild projects (`.csproj`, `.vbproj`) and solution files (`.sln`).
*   **Resource handling**: Control unpacking of resources and creation of `.resx` files.
*   **BAML decompilation**: Decompile BAML (Binary Application Markup Language) to XAML.
*   **Colorized output**: Output decompiled code with syntax highlighting to the console.

### Implementation Details

The `dnSpy.Console` application's entry point is `Program.Main` [dnSpy/dnSpy.Console/Program.cs:47](), which instantiates and runs a `DnSpyDecompiler` object [dnSpy/dnSpy.Console/Program.cs:58]().

#### `DnSpyDecompiler` Class

The `DnSpyDecompiler` class [dnSpy/dnSpy.Console/Program.cs:166]() is the core logic handler for the console application. It parses command-line arguments, sets up the decompilation environment, and orchestrates the decompilation process.

**Key fields and their roles**:
*   `files`: A list of input assembly files to be decompiled [dnSpy/dnSpy.Console/Program.cs:184]().
*   `asmPaths`: Additional paths to search for referenced assemblies [dnSpy/dnSpy.Console/Program.cs:185]().
*   `language`: The target decompilation language (e.g., "C#", "VB") [dnSpy/dnSpy.Console/Program.cs:189]().
*   `outputDir`: The directory where decompiled files will be saved [dnSpy/dnSpy.Console/Program.cs:183]().
*   `mdToken`: An optional metadata token to decompile a specific member [dnSpy/dnSpy.Console/Program.cs:178]().
*   `decompilationContext`: Stores decompilation settings and state [dnSpy/dnSpy.Console/Program.cs:209]().
*   `moduleContext`: A `dnlib` `ModuleContext` used for loading and resolving modules [dnSpy/dnSpy.Console/Program.cs:210]().
*   `assemblyResolver`: Handles resolving assembly references during decompilation [dnSpy/dnSpy.Console/Program.cs:211]().
*   `bamlDecompiler`: An optional component for BAML to XAML decompilation [dnSpy/dnSpy.Console/Program.cs:192]().

#### Command-Line Argument Parsing

The `DnSpyDecompiler.Run` method [dnSpy/dnSpy.Console/Program.cs:58]() is responsible for parsing command-line arguments. It iterates through `args` and uses a `switch` statement to handle various options like `--output`, `--language`, `--asm-path`, `--no-gac`, `--md-token`, etc. [dnSpy/dnSpy.Console/Program.cs:229-230]().

#### Decompilation Process

1.  **Assembly Loading**: Assemblies specified by `files` or `gacFiles` are loaded using `dnlib` [dnSpy/dnSpy.Console/Program.cs:390](). The `assemblyResolver` is populated with search paths and GAC information.
2.  **Language Selection**: The `language` string is mapped to an `IDecompiler` instance [dnSpy/dnSpy.Console/Program.cs:429]().
3.  **Output Setup**: If `colorizeOutput` is true, a `ConsoleColorizerOutput` [dnSpy/dnSpy.Console/Program.cs:94]() is used to write to the console with colors. Otherwise, a standard `TextWriter` is used.
4.  **Decompilation**:
    *   If an `mdToken` is specified, only that specific member is decompiled [dnSpy/dnSpy.Console/Program.cs:449]().
    *   Otherwise, the entire assembly or module is decompiled.
    *   The `IDecompiler.Decompile` method is called, which internally uses the ILSpy-based decompilation engine.
5.  **Project Generation**: If project generation options are enabled, `MSBuildProjectWriter` is used to create `.csproj`, `.vbproj`, and `.sln` files [dnSpy/dnSpy.Console/Program.cs:469]().

#### Console Output Colorization

The `ConsoleColorizerOutput` class [dnSpy/dnSpy.Console/Program.cs:94]() implements `IDecompilerOutput` to provide colorized output to the console. It uses a `ColorProvider` [dnSpy/dnSpy.Console/Program.cs:79]() to map `TextColor` values (from `dnSpy.Contracts.Text`) to `ConsoleColor` values. When `Write` is called, it sets `Console.ForegroundColor` and `Console.BackgroundColor` before writing the text, then resets the colors [dnSpy/dnSpy.Console/Program.cs:137-143]().

```mermaid
graph TD
    A[Command Line Arguments] --> B[DnSpyDecompiler.Run()];
    B --> C{Parse Arguments};
    C -- "--output <dir>" --> D[outputDir];
    C -- "--language <lang>" --> E[language];
    C -- "--asm-path <path>" --> F[asmPaths];
    C -- "--md-token <token>" --> G[mdToken];
    C -- "--no-gac" --> H[useGac];
    C -- "--project" --> I[createSlnFile];
    C -- "--no-color" --> J[colorizeOutput];

    B --> K[Load Assemblies (dnlib)];
    K --> L[AssemblyResolver];
    L --> M[ModuleContext];

    B --> N{Select IDecompiler};
    N -- "C#" --> O[CSharpDecompiler];
    N -- "VB" --> P[VisualBasicDecompiler];
    N -- "IL" --> Q[ILDecompiler];

    B --> R{Setup Output};
    R -- "colorizeOutput=true" --> S[ConsoleColorizerOutput];
    R -- "colorizeOutput=false" --> T[Standard TextWriter];

    B --> U{Decompile};
    U -- "mdToken specified" --> V[Decompile specific member];
    U -- "No mdToken" --> W[Decompile entire assembly/module];

    U --> X[IDecompiler.Decompile()];
    X --> S;
    X --> T;

    B --> Y{Generate Projects (Optional)};
    Y -- "createSlnFile=true" --> Z[MSBuildProjectWriter];
    Z --> AA[Output .csproj/.vbproj/.sln files];

    S --> BB[Console.ForegroundColor/BackgroundColor];
    BB --> CC[Console Output];

    T --> CC;
```
**Diagram 2: dnSpy.Console Decompilation Process**
Sources: [dnSpy/dnSpy.Console/Program.cs:47](), [dnSpy/dnSpy.Console/Program.cs:58](), [dnSpy/dnSpy.Console/Program.cs:166](), [dnSpy/dnSpy.Console/Program.cs:184-192](), [dnSpy/dnSpy.Console/Program.cs:209-211](), [dnSpy/dnSpy.Console/Program.cs:229-230](), [dnSpy/dnSpy.Console/Program.cs:390](), [dnSpy/dnSpy.Console/Program.cs:429](), [dnSpy/dnSpy.Console/Program.cs:94](), [dnSpy/dnSpy.Console/Program.cs:79](), [dnSpy/dnSpy.Console/Program.cs:137-143](), [dnSpy/dnSpy.Console/Program.cs:449](), [dnSpy/dnSpy.Console/Program.cs:469]()

### Build Configuration

The `dnSpy.Console` project is built as part of the overall dnSpy build process. The `DnSpyCommon.props` file [DnSpyCommon.props]() defines common properties, including the `RoslynVersion` [DnSpyCommon.props:58]() used for Roslyn NuGet packages. The `build.ps1` script [build.ps1]() handles building `dnSpy.Console` for different target frameworks (e.g., .NET Framework 4.8, .NET 10.0-windows) and architectures (x86, x64), including self-contained deployments [build.ps1:38](). The `app.config` file [dnSpy/dnSpy/app.config]() specifies assembly binding redirects for various Roslyn components, ensuring that the correct versions are loaded at runtime [dnSpy/dnSpy/app.config:55-106]().

Sources: [DnSpyCommon.props:58](), [build.ps1:38](), [dnSpy/dnSpy/app.config:55-106]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [DnSpyCommon.props](DnSpyCommon.props)
- [DnSpyRoslyn.props](DnSpyRoslyn.props)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/BuilderCache.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/BuilderCache.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/CSharpDecompiler.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/CSharp/CSharpDecompiler.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/IL/ILDecompiler.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/IL/ILDecompiler.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/IL/ILDecompilerUtils.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/IL/ILDecompilerUtils.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/ILAst/ILAstDecompiler.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/ILAst/ILAstDecompiler.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.Designer.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.Designer.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.resx](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Properties/dnSpy.Decompiler.ILSpy.Core.Resources.resx)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/CSharpVBDecompilerSettings.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/CSharpVBDecompilerSettings.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILDecompilerSettings.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILDecompilerSettings.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILSettings.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/Settings/ILSettings.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/VisualBasic/VBDecompiler.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy.Core/VisualBasic/VBDecompiler.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/IL/SimpleILPrinter.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/IL/SimpleILPrinter.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Settings/CSharpDecompilerSettingsPage.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Settings/CSharpDecompilerSettingsPage.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Settings/DecompilerSettingsImpl.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Settings/DecompilerSettingsImpl.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Settings/ILSettingsImpl.cs](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Settings/ILSettingsImpl.cs)
- [Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Themes/wpf.styles.templates.xaml](Extensions/ILSpy.Decompiler/dnSpy.Decompiler.ILSpy/Themes/wpf.styles.templates.xaml)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/CallStack/DbgEngineStackWalkerImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/CallStack/DbgEngineStackWalkerImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Dialogs/DebugProgram/BreakProcessKindsUtils.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Dialogs/DebugProgram/BreakProcessKindsUtils.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Evaluation.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Threads.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.Threads.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DebugOptionsProviderImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DebugOptionsProviderImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgCorDebugInternalRuntimeImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgCorDebugInternalRuntimeImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgDotNetValueImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgDotNetValueImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/EvalArgumentConverter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/EvalArgumentConverter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dnSpy.Debugger.DotNet.CorDebug.csproj](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dnSpy.Debugger.DotNet.CorDebug.csproj)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/BreakProcessHelper.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/BreakProcessHelper.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/BreakProcessKind.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/BreakProcessKind.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorFrame.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/CorFrame.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DebugProcessOptions.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DebugProcessOptions.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnAppDomain.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnAppDomain.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnDebugger.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnDebugger.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnEval.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnEval.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnNativeCodeBreakpoint.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnNativeCodeBreakpoint.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnProcess.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/DnProcess.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/ProcessDataReaderFactory.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/dndbg/Engine/ProcessDataReaderFactory.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/CustomAttributesHelper.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/CustomAttributesHelper.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAppDomain.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAppDomain.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAssembly.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAssembly.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdCustomAttributeData.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdCustomAttributeData.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMemberInfo.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMemberInfo.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMethodInfo.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdMethodInfo.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdModule.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdModule.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdParameterInfo.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdParameterInfo.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.CanCastTo.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdType.CanCastTo.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/IDmdCustomAttributeProvider.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/IDmdCustomAttributeProvider.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdComMetadataReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdComMetadataReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAssemblyImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAssemblyImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdCustomAttributeReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdCustomAttributeReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdLazyMetadataReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdLazyMetadataReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMetadataReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMetadataReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMetadataReaderBase.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdMetadataReaderBase.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdModuleImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdModuleImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdNullMetadataReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdNullMetadataReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdEcma335MetadataReader.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdEcma335MetadataReader.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/dnSpy.Debugger.DotNet.Metadata.csproj](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/dnSpy.Debugger.DotNet.Metadata.csproj)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/CallStack/DbgEngineStackWalkerImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/CallStack/DbgEngineStackWalkerImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/CallStack/ILDbgEngineStackFrame.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/CallStack/ILDbgEngineStackFrame.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/DebugProgram/BreakProcessKindsUtils.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Dialogs/DebugProgram/BreakProcessKindsUtils.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.Evaluation.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.Evaluation.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.Threads.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.Threads.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/DbgDotNetRawValueFactory.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/DbgDotNetRawValueFactory.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/DbgDotNetValueImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/DbgDotNetValueImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/DbgMonoDebugInternalRuntimeImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/DbgMonoDebugInternalRuntimeImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/EvalArgumentConverter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/EvalArgumentConverter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/MemberMirrorUtils.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/MemberMirrorUtils.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/MethodCache.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/MethodCache.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/MonoDebugTypeCreator.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/MonoDebugTypeCreator.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/MonoValueTypeCreator.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/MonoValueTypeCreator.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/ValueLocations.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/ValueLocations.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/FuncEvalFactory.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/FuncEvalFactory.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/ReflectionTypeCreator.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/ReflectionTypeCreator.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.Designer.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.Designer.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.resx](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Properties/dnSpy.Debugger.DotNet.Mono.Resources.resx)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/dnSpy.Debugger.DotNet.Mono.csproj](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/dnSpy.Debugger.DotNet.Mono.csproj)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/Interpreter/DebuggerRuntimeImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet/Evaluation/Engine/Interpreter/DebuggerRuntimeImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgThreadImpl.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgThreadImpl.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/FormatterUtils.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/FormatterUtils.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModuleFormatter.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModuleFormatter.cs)
- [Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModulesSaver.cs](Extensions/dnSpy.Debugger/dnSpy.Debugger/ToolWindows/Modules/ModulesSaver.cs)
- [build.ps1](build.ps1)
- [dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/QuickInfo/SemanticQuickInfoProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/QuickInfo/SemanticQuickInfoProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/QuickInfo/SyntacticQuickInfoProvider.cs](dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/QuickInfo/SyntacticQuickInfoProvider.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/SmartIndent/CSharpSmartTokenFormatter.cs](dnSpy/Roslyn/dnSpy.Roslyn.CSharp.Internal/SmartIndent/CSharpSmartTokenFormatter.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/GlyphExtensions.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/GlyphExtensions.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/RoslynGlyph.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/RoslynGlyph.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.Internal/SignatureHelp/SignatureHelpService.cs](dnSpy/Roslyn/dnSpy.Roslyn.Internal/SignatureHelp/SignatureHelpService.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn.VisualBasic.Internal/SmartIndent/VisualBasicSmartTokenFormatter.vb](dnSpy/Roslyn/dnSpy.Roslyn.VisualBasic.Internal/SmartIndent/VisualBasicSmartTokenFormatter.vb)
- [dnSpy/Roslyn/dnSpy.Roslyn/Compiler/RoslynLanguageCompiler.cs](dnSpy/Roslyn/dnSpy.Roslyn/Compiler/RoslynLanguageCompiler.cs)
- [dnSpy/Roslyn/dnSpy.Roslyn/Glyphs/GlyphHelper.cs](dnSpy/Roslyn/dnSpy.Roslyn/Glyphs/GlyphHelper.cs)
- [dnSpy/dnSpy-x86/Program.cs](dnSpy/dnSpy-x86/Program.cs)
- [dnSpy/dnSpy-x86/dnSpy-x86.csproj](dnSpy/dnSpy-x86/dnSpy-x86.csproj)
- [dnSpy/dnSpy.Console/dnSpy.Console.csproj](dnSpy/dnSpy.Console/dnSpy.Console.csproj)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet.CorDebug/dnSpy.Contracts.Debugger.DotNet.CorDebug.csproj](dnSpy/dnSpy.Contracts.Debugger.DotNet.CorDebug/dnSpy.Contracts.Debugger.DotNet.CorDebug.csproj)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet.Mono/dnSpy.Contracts.Debugger.DotNet.Mono.csproj](dnSpy/dnSpy.Contracts.Debugger.DotNet.Mono/dnSpy.Contracts.Debugger.DotNet.Mono.csproj)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/DbgDotNetValue.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/DbgDotNetValue.cs)
- [dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/IDbgDotNetRuntime.cs](dnSpy/dnSpy.Contracts.Debugger.DotNet/Evaluation/IDbgDotNetRuntime.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgAppDomain.cs](dnSpy/dnSpy.Contracts.Debugger/DbgAppDomain.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs](dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgModule.cs](dnSpy/dnSpy.Contracts.Debugger/DbgModule.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgRuntime.cs](dnSpy/dnSpy.Contracts.Debugger/DbgRuntime.cs)
- [dnSpy/dnSpy.Contracts.Debugger/DbgThread.cs](dnSpy/dnSpy.Contracts.Debugger/DbgThread.cs)
- [dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngine.cs](dnSpy/dnSpy.Contracts.Debugger/Engine/DbgEngine.cs)
- [dnSpy/dnSpy.Contracts.Debugger/StartDebuggingOptions.cs](dnSpy/dnSpy.Contracts.Debugger/StartDebuggingOptions.cs)
- [dnSpy/dnSpy.Contracts.Debugger/dnSpy.Contracts.Debugger.csproj](dnSpy/dnSpy.Contracts.Debugger/dnSpy.Contracts.Debugger.csproj)
- [dnSpy/dnSpy.Contracts.DnSpy/Command/HexEditorIds.cs](dnSpy/dnSpy.Contracts.DnSpy/Command/HexEditorIds.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Hex/Operations/HexEditorOperations.cs](dnSpy/dnSpy.Contracts.DnSpy/Hex/Operations/HexEditorOperations.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Menus/MenuConstants.cs](dnSpy/dnSpy.Contracts.DnSpy/Menus/MenuConstants.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Classification/ThemeClassificationTypeNameKeys.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Classification/ThemeClassificationTypeNameKeys.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Text/Classification/ThemeClassificationTypeNames.cs](dnSpy/dnSpy.Contracts.DnSpy/Text/Classification/ThemeClassificationTypeNames.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/Themes/ColorType.cs](dnSpy/dnSpy.Contracts.DnSpy/Themes/ColorType.cs)
- [dnSpy/dnSpy.Contracts.DnSpy/dnSpy.Contracts.DnSpy.csproj](dnSpy/dnSpy.Contracts.DnSpy/dnSpy.Contracts.DnSpy.csproj)
- [dnSpy/dnSpy.Contracts.Logic/Decompiler/DecompilerOptionConstants.cs](dnSpy/dnSpy.Contracts.Logic/Decompiler/DecompilerOptionConstants.cs)
- [dnSpy/dnSpy.Contracts.Logic/Text/TextColor.cs](dnSpy/dnSpy.Contracts.Logic/Text/TextColor.cs)
- [dnSpy/dnSpy/Hex/ContextMenuCommands/Commands.cs](dnSpy/dnSpy/Hex/ContextMenuCommands/Commands.cs)
- [dnSpy/dnSpy/Hex/Editor/DefaultHexEditorCommandInfoProvider.cs](dnSpy/dnSpy/Hex/Editor/DefaultHexEditorCommandInfoProvider.cs)
- [dnSpy/dnSpy/Hex/Editor/DefaultHexViewCommandTarget.cs](dnSpy/dnSpy/Hex/Editor/DefaultHexViewCommandTarget.cs)
- [dnSpy/dnSpy/Hex/Operations/HexEditorOperationsFactoryServiceImpl.cs](dnSpy/dnSpy/Hex/Operations/HexEditorOperationsFactoryServiceImpl.cs)
- [dnSpy/dnSpy/Hex/Operations/HexEditorOperationsImpl.cs](dnSpy/dnSpy/Hex/Operations/HexEditorOperationsImpl.cs)
- [dnSpy/dnSpy/Properties/dnSpy.Resources.Designer.cs](dnSpy/dnSpy/Properties/dnSpy.Resources.Designer.cs)
- [dnSpy/dnSpy/Properties/dnSpy.Resources.resx](dnSpy/dnSpy/Properties/dnSpy.Resources.resx)
- [dnSpy/dnSpy/Text/Classification/ThemeClassificationFormatDefinitions.cs](dnSpy/dnSpy/Text/Classification/ThemeClassificationFormatDefinitions.cs)
- [dnSpy/dnSpy/Text/Classification/ThemeClassificationTypeService.cs](dnSpy/dnSpy/Text/Classification/ThemeClassificationTypeService.cs)
- [dnSpy/dnSpy/Themes/ColorInfos.cs](dnSpy/dnSpy/Themes/ColorInfos.cs)
- [dnSpy/dnSpy/Themes/blue.dntheme](dnSpy/dnSpy/Themes/blue.dntheme)
- [dnSpy/dnSpy/Themes/dark.dntheme](dnSpy/dnSpy/Themes/dark.dntheme)
- [dnSpy/dnSpy/Themes/hc.dntheme](dnSpy/dnSpy/Themes/hc.dntheme)
- [dnSpy/dnSpy/Themes/light.dntheme](dnSpy/dnSpy/Themes/light.dntheme)
- [dnSpy/dnSpy/Themes/wpf.styles.templates.xaml](dnSpy/dnSpy/Themes/wpf.styles.templates.xaml)
- [dnSpy/dnSpy/app.config](dnSpy/dnSpy/app.config)
- [dnSpy/dnSpy/dnSpy.csproj](dnSpy/dnSpy/dnSpy.csproj)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used within the dnSpy project. Understanding these terms is crucial for new engineers onboarding to the codebase. Each definition includes references to relevant files, classes, or enumerations to help locate their implementation and usage.

## Core Concepts

### dnSpyAssemblyVersion
The version number of the dnSpy application. This value is used across various project files and configuration settings to ensure consistency. It's defined in `DnSpyCommon.props` and referenced in `dnSpy.csproj` and `app.config`. [DnSpyCommon.props:35-35]()

### dnSpyAssemblyInformationalVersion
A more descriptive version string for dnSpy, often displayed in the application's title bar or "About" dialog. [DnSpyCommon.props:37-37]()

### TargetFrameworks
Specifies the target .NET frameworks for which dnSpy is built. This property is crucial for multi-targeting and ensuring compatibility across different .NET environments. It's defined in `DnSpyCommon.props` and impacts the build process. [DnSpyCommon.props:9-9]()

### IsDotNetFramework
A boolean property indicating whether the current build target is a .NET Framework version (e.g., `net48`). [DnSpyCommon.props:13-13]()

### IsDotNet
A boolean property indicating whether the current build target is a modern .NET version (e.g., `net10.0-windows`). [DnSpyCommon.props:14-14]()

### IsSelfContainedDotNet
A boolean property indicating whether the .NET application is self-contained, meaning it includes the .NET runtime and libraries. [DnSpyCommon.props:15-15]()

### DnSpyRuntimeIdentifiers
Specifies the runtime identifiers (RIDs) for which dnSpy is built, such as `win-x86` and `win-x64`. This is used for publishing platform-specific builds. [DnSpyCommon.props:24-24]()

### SatelliteResourceLanguages
A list of languages for which satellite resource assemblies are generated, supporting internationalization. [DnSpyCommon.props:25-25]()

### MEF (Managed Extensibility Framework)
A composition layer for building extensible applications. dnSpy heavily relies on MEF for its plugin architecture, allowing components to be discovered and composed at runtime. Many core functionalities and extensions are exposed as MEF exports.
Sources: [dnSpy/dnSpy.Contracts.DnSpy/dnSpy.Contracts.DnSpy.csproj:40-40]()

### DbgManager
The central orchestration layer for the debugger system. It manages debugger engines, processes, and dispatches debugger events to various UI components and services. [dnSpy/dnSpy.Contracts.Debugger/DbgManager.cs:10-10]()
The concrete implementation is `DbgManagerImpl`. [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:33-34]()

#### DbgManager Event Flow
The `DbgManager` acts as a central hub for debugger events. When an event occurs in a debugger engine (like `DbgEngineImpl` for CorDebug or Mono), it sends a message to the `DbgManager`. The `DbgManager` then dispatches these messages to various subscribers, allowing different parts of the UI and other services to react to debugger state changes.

```mermaid
graph TD
    subgraph "Debugger Engine (e.g., CorDebug, Mono)"
        A[DbgEngineImpl] --> B{SendMessage(DbgEngineMessage)};
    end

    subgraph "DbgManager"
        B --> C[DbgManagerImpl.OnEngineMessage];
        C --> D{RaiseMessage_DbgThread};
        D --> E[Message Event];
        D --> F[Specific Message Events (e.g., MessageProcessCreated)];
    end

    subgraph "Subscribers (UI, Services)"
        E --> G[UI Components];
        F --> H[Debugger Tool Windows];
        F --> I[Breakpoint Service];
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
    style G fill:#cfc,stroke:#333,stroke-width:2px
    style H fill:#cfc,stroke:#333,stroke-width:2px
    style I fill:#cfc,stroke:#333,stroke-width:2px
```
Sources:
[Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:33-34]()
[Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:57-148]()

### DbgEngine
An abstract base class representing a debugger engine. Concrete implementations exist for different .NET runtimes, such as `DbgEngineImpl` for CorDebug and `DbgEngineImpl` for Mono. It defines the interface for interacting with a debuggee process. [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs:55-55]()
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.cs:50-50]()

### DbgProcess
Represents a debuggee process. It encapsulates information about the process, its runtimes, and provides methods for controlling its execution. [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgManagerImpl.cs:161-161]()

### DbgRuntime
Represents a .NET runtime within a debuggee process. A single process can have multiple runtimes (e.g., .NET Framework and .NET Core side-by-side). [Extensions/dnSpy.Debugger/dnSpy.Debugger/Impl/DbgRuntimeImpl.cs:10-10]()

### DbgThread
Represents a thread within a debuggee process. [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs:82-82]()
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.cs:77-77]()

### DbgModule
Represents a loaded module (assembly or DLL) within a debuggee process. [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs:81-81]()
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.cs:76-76]()

### CorDebug
The API used by dnSpy to debug .NET Framework and .NET Core applications. It's a COM-based API provided by Microsoft. The `dndbg.COM.CorDebug` namespace contains the interop definitions. [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs:28-28]()

### Mono Soft Debugger
The protocol used by dnSpy to debug Mono and Unity applications. This is a network-based protocol for remote debugging. [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.cs:48-48]()

### Dmd (Debugger Metadata) System
A metadata system used during debugging to represent .NET types, methods, and assemblies. It provides a reflection-like view of the debuggee's metadata. [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAppDomain.cs:10-10]()
The `DmdRuntime` is the entry point for this system. [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgCorDebugInternalRuntimeImpl.cs:45-45]()
The `DmdComMetadataReader` and `DmdEcma335MetadataReader` are implementations for reading metadata. [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdComMetadataReader.cs:10-10()], [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdEcma335MetadataReader.cs:10-10]()

#### Dmd System Overview
The Dmd system provides a consistent way to access and interpret metadata from a debuggee, regardless of the underlying debugger engine (CorDebug or Mono). It abstracts away the low-level details of reading metadata from different runtime environments.

```mermaid
graph TD
    A[DbgEngine (CorDebug/Mono)] --> B[DmdRuntime];
    B --> C[DmdAppDomain];
    C --> D[DmdAssembly];
    D --> E[DmdModule];
    E --> F[Metadata Readers (COM/ECMA-335)];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
```
Sources:
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAppDomain.cs:10-10]()
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/DmdAssembly.cs:10-10]()
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAppDomainImpl.cs:10-10]()
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdAssemblyImpl.cs:10-10]()
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/DmdModuleImpl.cs:10-10]()
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/COMD/DmdComMetadataReader.cs:10-10]()
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Metadata/Impl/MD/DmdEcma335MetadataReader.cs:10-10]()
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgCorDebugInternalRuntimeImpl.cs:45-45]()

### DebuggerThread
A dedicated thread used by debugger engines (CorDebug, Mono) to handle debugger events and operations. This ensures that debugger callbacks don't block the UI thread. [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/DbgEngineImpl.cs:118-118]()
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/DbgEngineImpl.cs:131-131]()

### DbgDotNetValueImpl
An implementation of a debugger value for .NET objects, used in the Locals/Watch/Autos windows. These objects need to be managed carefully, especially when the debugger continues execution. [Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.CorDebug/Impl/Evaluation/DbgDotNetValueImpl.cs:10-10]()
[Extensions/dnSpy.Debugger/dnSpy.Debugger.DotNet.Mono/Impl/Evaluation/DbgDotNetValueImpl.cs:10-10]()

### dnlib
A .NET library used by dnSpy for reading, writing, and modifying .NET assemblies and their metadata. It's a fundamental component for decompilation and assembly editing. [DnSpyCommon.props:49-49]()
[dnSpy/dnSpy/app.config:47-49]()

### Iced
A high-performance x86/x64 disassembler and assembler library used by dnSpy, particularly in the hex editor and native code disassembly features. [DnSpyCommon.props:50-50]()
[dnSpy/dnSpy/app.config:51-53]()

### Roslyn
The .NET Compiler Platform, providing open-source C# and Visual Basic compilers with rich code analysis APIs. dnSpy uses Roslyn for C#/VB.NET decompilation, code editing, and expression evaluation in the debugger. [DnSpyCommon.props:58-58]()
[dnSpy/dnSpy/app.config:55-106]()

### Theme
A collection of color definitions and styles that dictate the visual appearance of dnSpy. Themes are defined in `.dntheme` files (e.g., `dark.dntheme`, `light.dntheme`). [dnSpy/dnSpy/Themes/dark.dntheme:1-1]()
The `ColorType` enumeration defines the various UI elements that can be themed. [dnSpy/dnSpy.Contracts.DnSpy/Themes/ColorType.cs:10-10]()
`TextColor` is used for foreground and background colors. [dnSpy/dnSpy.Contracts.Logic/Text/TextColor.cs:10-10]()
`ColorInfos` is a registry of all color definitions. [dnSpy/dnSpy/Themes/ColorInfos.cs:10-10]()
`ThemeClassificationFormatDefinitions` maps theme colors to WPF text editor classifications. [dnSpy/dnSpy/Text/Classification/ThemeClassificationFormatDefinitions.cs:10-10]()

#### Theme System Overview
The theming system allows users to customize the look and feel of dnSpy. It works by defining a set of named colors in `.dntheme` files. These colors are then mapped to specific UI elements and text classifications within the WPF text editor.

```mermaid
graph TD
    A[User Selects Theme] --> B[Load .dntheme file];
    B --> C[Parse <colors> section];
    C --> D[Map Color Names to ColorType Enum];
    D --> E[Register ColorInfos];
    E --> F[Apply to WPF Styles/Templates];
    E --> G[Apply to Text Editor Classifications];

    subgraph "Theme Files"
        B1[dark.dntheme]
        B2[light.dntheme]
        B3[blue.dntheme]
        B4[hc.dntheme]
    end

    subgraph "Code Entities"
        D1[ColorType Enum]
        E1[ColorInfos Class]
        F1[wpf.styles.templates.xaml]
        G1[ThemeClassificationFormatDefinitions]
        G2[ThemeClassificationTypeNames]
        G3[ThemeClassificationTypeService]
    end

    B --> B1;
    B --> B2;
    B --> B3;
    B --> B4;
    D --> D1;
    E --> E1;
    F --> F1;
    G --> G1;
    G --> G2;
    G --> G3;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style B1 fill:#cfc,stroke:#333,stroke-width:2px
    style B2 fill:#cfc,stroke:#333,stroke-width:2px
    style B3 fill:#cfc,stroke:#333,stroke-width:2px
    style B4 fill:#cfc,stroke:#333,stroke-width:2px
    style D1 fill:#cfc,stroke:#333,stroke-width:2px
    style E1 fill:#cfc,stroke:#333,stroke-width:2px
    style F1 fill:#cfc,stroke:#333,stroke-width:2px
    style G1 fill:#cfc,stroke:#333,stroke-width:2px
    style G2 fill:#cfc,stroke:#333,stroke-width:2px
    style G3 fill:#cfc,stroke:#333,stroke-width:2px
```
Sources:
[dnSpy/dnSpy/Themes/dark.dntheme:1-1]()
[dnSpy/dnSpy/Themes/light.dntheme:1-1]()
[dnSpy/dnSpy/Themes/blue.dntheme:1-1]()
[dnSpy/dnSpy/Themes/hc.dntheme:1-1]()
[dnSpy/dnSpy.Contracts.DnSpy/Themes/ColorType.cs:10-10]()
[dnSpy/dnSpy.Contracts.Logic/Text/TextColor.cs:10-10]()
[dnSpy/dnSpy/Themes/ColorInfos.cs:10-10]()
[dnSpy/dnSpy/Text/Classification/ThemeClassificationFormatDefinitions.cs:10-10]()
[dnSpy/dnSpy/Text/Classification/ThemeClassificationTypeNames.cs:10-10]()
[dnSpy/dnSpy/Text/Classification/ThemeClassificationTypeService.cs:10-10]()
[dnSpy/dnSpy/Themes/wpf.styles.templates.xaml:1-1]()

### .resx files
XML-based resource files used for storing localized strings and other resources. dnSpy uses these files for internationalization. [dnSpy/dnSpy/Properties/dnSpy.Resources.resx:1-1]()
The `dnSpy_Resources` class provides strongly-typed access to these resources. [dnSpy/dnSpy/Properties/dnSpy.Resources.Designer.cs:24-24]()
Sources:
[dnSpy/dnSpy/Properties/dnSpy.Resources.resx:1-1]()
[dnSpy/dnSpy/Properties/dnSpy.Resources.Designer.cs:24-24]()

### build.ps1
The primary PowerShell script used to build dnSpy. It orchestrates the compilation process for different platforms and configurations. [build.ps1:1-1]()
Sources:
[build.ps1:1-1]()

### .github/workflows/build.yml
The GitHub Actions workflow definition for continuous integration (CI). It defines the steps for building and testing dnSpy on GitHub's infrastructure. [.github/workflows/build.yml:1-1]()
Sources:
[.github/workflows/build.yml:1-1]()

### HexBuffer
An abstraction used in the hex editor to manage and manipulate binary data. [dnSpy/dnSpy/Hex/Operations/HexEditorOperationsImpl.cs:10-10]()
Sources:
[dnSpy/dnSpy/Hex/Operations/HexEditorOperationsImpl.cs:10-10]()