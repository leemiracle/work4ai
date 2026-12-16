<!-- source: DeepWiki mcp.deepwiki.com · repo dnSpyEx/dnSpy · page 2 Core Architecture · fetched 2026-11-16 -->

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

