<!-- source: DeepWiki mcp.deepwiki.com · repo UE-Explorer/UE-Explorer · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [Setup/Setup.vdproj](Setup/Setup.vdproj)
- [UE Explorer/Native Tables/NativesTableList_SuddenAttack2.NTL](UE Explorer/Native Tables/NativesTableList_SuddenAttack2.NTL)
- [UE Explorer/Properties/AssemblyInfo.cs](UE Explorer/Properties/AssemblyInfo.cs)
- [UE Explorer/UEExplorer.csproj](UE Explorer/UEExplorer.csproj)
- [UE Explorer/app.manifest](UE Explorer/app.manifest)
- [UE Explorer/license.html](UE Explorer/license.html)

</details>



## Purpose and Scope

This document provides a high-level introduction to UE Explorer: what it is, its primary components, and how they work together to enable browsing and decompiling Unreal Engine packages. For detailed information about specific subsystems, refer to:

- Architecture and layered design: [Architecture and Design](#2)
- Main application window and startup: [Application Lifecycle](#3)
- Package browsing and decompilation: [Package Explorer](#4)
- Binary data inspection: [Hex Viewer System](#5)
- Plugin architecture: [Extension System](#9)

## What is UE Explorer?

UE Explorer is a Windows desktop application for browsing and decompiling Unreal Engine packages (`.upk`, `.u` files). It transforms binary package files into human-readable UnrealScript source code, allowing developers and modders to inspect game logic, export classes, view raw binary data, and analyze package structures.

The application is built on .NET Framework 4.8 using a hybrid Windows Forms and WPF architecture. It supports Unreal Engine versions 1, 2, 2.5, and 3 (UE4/5 support is not yet implemented).

**Sources:** [UE Explorer/UEExplorer.csproj:1-66](), [README.md:1-43](), [CHANGELOG.md:1-40]()

## Core Components

```mermaid
graph TB
    subgraph "Main Application: UEExplorer.exe"
        ProgramForm["ProgramForm<br/>Main Window & Menu System"]
        TabsCollection["TabsCollection<br/>Tab Management"]
    end
    
    subgraph "Primary Tab Types"
        UC_PackageExplorer["UC_PackageExplorer<br/>Package Browsing & Decompilation"]
        HexViewerControl["HexViewerControl<br/>Binary Data Inspector"]
        UC_UClassFile["UC_UClassFile<br/>Script Editor"]
        UC_Options["UC_Options<br/>Settings Management"]
    end
    
    subgraph "Core Library: Eliot.UELib.dll"
        UnrealPackage["UnrealPackage<br/>Binary Package Parser"]
        UClass["UClass, UFunction, UProperty<br/>Object Model"]
        IUnrealDecompilable["IUnrealDecompilable<br/>Decompilation Engine"]
        NativeTables["Native Table Lists (.NTL)<br/>Function Name Mapping"]
    end
    
    subgraph "Supporting Libraries"
        AvalonEdit["AvalonEdit<br/>WPF Text Editor"]
        StormTab["Storm.TabControl<br/>Tab UI"]
        AutoUpdater["AutoUpdater.NET<br/>Update System"]
        Utilities["Eliot.Utilities<br/>Common Functions"]
    end
    
    subgraph "Extensions (IExtension)"
        ExecGenerator["ExecGenerator<br/>Code Generation"]
        NTLGenerator["NTLGenerator<br/>NTL File Creation"]
    end
    
    ProgramForm --> TabsCollection
    TabsCollection --> UC_PackageExplorer
    TabsCollection --> HexViewerControl
    TabsCollection --> UC_UClassFile
    TabsCollection --> UC_Options
    
    UC_PackageExplorer --> UnrealPackage
    UC_PackageExplorer --> IUnrealDecompilable
    HexViewerControl --> UnrealPackage
    UC_UClassFile --> AvalonEdit
    
    UnrealPackage --> UClass
    IUnrealDecompilable --> UClass
    IUnrealDecompilable --> NativeTables
    
    TabsCollection --> StormTab
    ProgramForm --> AutoUpdater
    UnrealPackage --> Utilities
    
    ProgramForm -.->|Loads| ExecGenerator
    ProgramForm -.->|Loads| NTLGenerator
```

**Primary Application Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `ProgramForm` | Windows Forms | Main application window, menu bar, and status bar |
| `TabsCollection` | Custom Control | Manages multiple tabs for different file types and tools |
| `UC_PackageExplorer` | User Control | Primary UI for browsing package contents and viewing decompiled code |
| `HexViewerControl` | User Control | Low-level binary data inspection with structure overlays |
| `UC_UClassFile` | WPF User Control | Text editor for `.uc` and `.uci` script files |
| `UC_Options` | User Control | Settings configuration interface |

**Core Libraries:**

| Library | Purpose | License |
|---------|---------|---------|
| `Eliot.UELib.dll` | Binary package parser and decompilation engine | MIT |
| `Eliot.Utilities.dll` | Common utility functions | MIT |
| `AvalonEdit.dll` | WPF-based text editor with syntax highlighting | LGPL 3.0 |
| `Storm.TabControl.dll` | Custom tab control UI | LGPL 2.1 |
| `AutoUpdater.NET.dll` | Automatic update checking and installation | MIT |
| `Microsoft.Web.WebView2.dll` | Embedded browser for homepage | Microsoft |

**Sources:** [UE Explorer/UEExplorer.csproj:95-111](), [license.html:85-145]()

## Primary Workflows

UE Explorer supports three primary user workflows, each with distinct entry points and processing pipelines:

### Workflow 1: Package Decompilation

```mermaid
flowchart LR
    User["User opens .upk/.u file"]
    Load["UC_PackageExplorer.LoadPackage()"]
    Parse["UnrealPackage.Deserialize()"]
    Tables["Import/Export Tables"]
    Objects["UClass, UFunction, UProperty Objects"]
    Decompile["IUnrealDecompilable.Decompile()"]
    NTL["Load .NTL File<br/>Map Native Functions"]
    Display["TextEditorPanel<br/>Display UnrealScript"]
    
    User --> Load
    Load --> Parse
    Parse --> Tables
    Tables --> Objects
    Objects --> Decompile
    NTL --> Decompile
    Decompile --> Display
```

**Steps:**
1. User selects File → Open or drags a package file
2. `UC_PackageExplorer` creates `UnrealPackage` instance via `UELib`
3. Binary package is deserialized into import/export tables and object metadata
4. User navigates class tree and selects a class or function
5. Selected object implements `IUnrealDecompilable` interface
6. Decompiler reads bytecode tokens, maps native functions using `.NTL` files
7. Generated UnrealScript is displayed in `TextEditorPanel` with syntax highlighting

**Sources:** [CHANGELOG.md:364-379](), High-level diagram "Diagram 2: Core User Workflow"

### Workflow 2: Binary Inspection

```mermaid
flowchart LR
    User["User selects 'View Buffer'<br/>context menu"]
    Extract["Extract byte range<br/>from UnrealPackage.Buffer"]
    Create["Create HexViewerForm<br/>with buffer data"]
    Overlay["Apply HexMetaInfo<br/>structure overlay"]
    Display["HexViewerControl<br/>Hex + ASCII display"]
    Edit["User edits bytes<br/>or applies struct patterns"]
    Save["Save modified buffer<br/>back to file"]
    
    User --> Extract
    Extract --> Create
    Create --> Overlay
    Overlay --> Display
    Display --> Edit
    Edit --> Save
```

**Steps:**
1. User right-clicks object in package explorer and selects "View Buffer"
2. Byte range is extracted from `UnrealPackage.Buffer` property
3. `HexViewerForm` is created with buffer data and optional structure metadata
4. `HexMetaInfo` patterns overlay structure definitions on raw bytes
5. User can view, edit, copy, or export binary data
6. Changes can be saved back to the original file

**Sources:** [CHANGELOG.md:355-380](), High-level diagram "Diagram 5: Extension System"

### Workflow 3: Script Editing

```mermaid
flowchart LR
    User["User opens .uc/.uci file"]
    Load["UC_UClassFile.LoadFile()"]
    Editor["TextEditorPanel<br/>AvalonEdit instance"]
    Syntax["UnrealScript.xshd<br/>Syntax highlighting"]
    Edit["User edits source code"]
    Save["Save modified script<br/>to file system"]
    
    User --> Load
    Load --> Editor
    Editor --> Syntax
    Syntax --> Edit
    Edit --> Save
```

**Steps:**
1. User selects File → Open and chooses `.uc` or `.uci` text file
2. `UC_UClassFile` tab is created with `TextEditorPanel` control
3. `AvalonEdit` applies syntax highlighting using `UnrealScript.xshd` definition
4. User edits source code with IDE-like features
5. Changes are saved to file system

**Sources:** [UE Explorer/UEExplorer.csproj:164-167]()

## Application Entry Point and Initialization

```mermaid
flowchart TD
    Main["Program.Main()<br/>Entry Point"]
    Config["LoadConfig()<br/>Read XMLSettings & UserHistory"]
    Form["Initialize ProgramForm<br/>Create main window"]
    Menu["Build menu system<br/>File, View, Tools, Help"]
    Tabs["Initialize TabsCollection<br/>Create UC_Default homepage"]
    Extensions["Lazy load Extensions<br/>Scan Extensions/ directory"]
    Updater["AutoUpdater.Start()<br/>Check for updates"]
    Show["Show main window<br/>Application.Run()"]
    
    Main --> Config
    Config --> Form
    Form --> Menu
    Menu --> Tabs
    Tabs --> Extensions
    Extensions --> Updater
    Updater --> Show
```

The application starts in `Program.Main()` which:
1. Loads configuration from `%AppData%\EliotVU\UE Explorer\UEExplorerConfig.xml`
2. Initializes `ProgramForm` (main window)
3. Sets up menu system (File, Edit, View, Tools, Help)
4. Creates `TabsCollection` with default homepage tab (`UC_Default`)
5. Registers extension loading (deferred until Tools menu is opened)
6. Starts `AutoUpdater.NET` to check for updates
7. Enters Windows Forms message loop with `Application.Run()`

**Sources:** [UE Explorer/UEExplorer.csproj:14](), [CHANGELOG.md:382-392](), High-level diagram "Diagram 2: Core User Workflow"

## Configuration and Data Files

```mermaid
graph TB
    subgraph "Configuration Files"
        AppConfig["App.config<br/>Build-time settings<br/>DPI, Framework version"]
        XMLSettings["UEExplorerConfig.xml<br/>User preferences<br/>NTL path, recent files"]
        UserHistory["UserHistory.xml<br/>Window state<br/>Last opened objects"]
    end
    
    subgraph "Resource Files"
        ResourcesResx["Resources.resx<br/>English strings"]
        ResourcesNL["Resources.nl.resx<br/>Dutch localization"]
        SyntaxDef["UnrealScript.xshd<br/>Syntax highlighting rules"]
    end
    
    subgraph "Native Tables"
        NTL_UT["NativesTableList_UT.NTL<br/>Unreal Tournament functions"]
        NTL_UT2004["NativesTableList_UT2004.NTL<br/>UT2004 functions"]
        NTL_UT3["NativesTableList_UT3.NTL<br/>UT3 functions"]
        NTL_UDK["NativesTableList_UDK-2011-08.NTL<br/>UDK functions"]
    end
    
    ProgramCS["Program.cs<br/>LoadConfig() / SaveConfig()"]
    UC_Options_UI["UC_Options<br/>Settings UI"]
    
    ProgramCS --> AppConfig
    ProgramCS --> XMLSettings
    ProgramCS --> UserHistory
    
    UC_Options_UI -.->|Modify| XMLSettings
    
    ResourcesResx --> ProgramForm_UI["ProgramForm UI"]
    ResourcesNL --> ProgramForm_UI
    
    SyntaxDef --> TextEditorPanel["TextEditorPanel"]
    
    NTL_UT --> UELib["Eliot.UELib<br/>Decompilation Engine"]
    NTL_UT2004 --> UELib
    NTL_UT3 --> UELib
    NTL_UDK --> UELib
```

**Configuration Tiers:**

| File | Purpose | Location |
|------|---------|----------|
| `App.config` | Build-time settings (immutable at runtime) | Application directory |
| `UEExplorerConfig.xml` | User preferences (NTL selection, window size, etc.) | `%AppData%\EliotVU\UE Explorer\` |
| `UserHistory.xml` | Recent files, last opened objects per package | `%AppData%\EliotVU\UE Explorer\` |
| `UnrealScript.xshd` | Syntax highlighting definition | `Config/` subdirectory |
| `*.NTL` files | Native function name mappings for specific games | `Native Tables/` subdirectory |

**Native Table Lists (NTL):** Critical for correct decompilation. Each game/engine version has a unique NTL file that maps numeric function indices in bytecode to actual function names. Without the correct NTL file, decompiled output shows incorrect function names.

**Sources:** [UE Explorer/UEExplorer.csproj:164-209](), [CHANGELOG.md:256-257](), High-level diagram "Diagram 6: Resource and Configuration Management"

## Extension System

UE Explorer supports runtime-loaded extensions that implement the `IExtension` interface. Extensions are discovered via .NET reflection when the Tools menu is first opened:

```mermaid
flowchart LR
    User["User opens Tools menu"]
    Scan["Scan Extensions/ directory<br/>Find *.dll files"]
    Load["Assembly.LoadFrom()<br/>Load each DLL"]
    Reflect["Find types implementing<br/>IExtension interface"]
    Init["Call Initialize(ProgramForm)<br/>Pass main window reference"]
    Display["Add to Tools menu<br/>using ExtensionTitleAttribute"]
    
    User --> Scan
    Scan --> Load
    Load --> Reflect
    Reflect --> Init
    Init --> Display
```

**Built-in Extensions:**

| Extension | Purpose | Output |
|-----------|---------|--------|
| `Eliot.Extensions.ExecGenerator` | Generates C++ `exec` function wrappers from UnrealScript | `.cpp` files |
| `Eliot.Extensions.NativesTableListGenerator` | Creates `.NTL` files from package native function tables | `.NTL` files |

Extensions have full access to:
- `ProgramForm` (UI manipulation)
- `UnrealPackage` objects (data access)
- `TabsCollection` (create custom tabs)
- Full `UELib` API (object model)

**Sources:** [Setup/Setup.vdproj:1546-1601](), [CHANGELOG.md:401-403](), High-level diagram "Diagram 5: Extension System and Plugin Architecture"

## Supported File Types

UE Explorer handles multiple file types through its tab system:

| Extension | Handler | Purpose |
|-----------|---------|---------|
| `.upk`, `.u` | `UC_PackageExplorer` | Unreal Engine binary packages (primary use case) |
| `.uc`, `.uci` | `UC_UClassFile` | UnrealScript source code text files |
| Settings tab | `UC_Options` | Configuration UI (not file-based) |
| Homepage tab | `UC_Default` | Welcome screen with WebView2 browser |

The application registers `.upk` and `.u` file associations during installation, allowing users to double-click package files in Windows Explorer to open them directly in UE Explorer.

**Sources:** [UE Explorer/UEExplorer.csproj:249-261](), [Setup/Setup.vdproj:887-912]()

## Target Platforms and Runtime Requirements

- **Framework:** .NET Framework 4.8
- **Platform:** Windows (x86/x64/AnyCPU)
- **UI Technologies:** Windows Forms (primary) + WPF (text editor and embedded controls)
- **Dependencies:** 
  - Microsoft .NET Framework 4.8 (x86 and x64)
  - Edge WebView2 Runtime
- **Installation:** MSI installer via Visual Studio Deployment Project

The application uses DPI awareness to properly scale on high-DPI displays and runs with `asInvoker` execution level (no administrator privileges required).

**Sources:** [UE Explorer/UEExplorer.csproj:1-66](), [UE Explorer/app.manifest:1-43](), [Setup/Setup.vdproj:310-340]()

---

